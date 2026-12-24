"""Read-only, bounded metadata transport. Never imports model repository code."""
import hashlib
import json
import re
import time
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def now():
    return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')


def read(path, default=None):
    path = ROOT / path
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else default


def write(path, value):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    # Windows readers/indexers can briefly hold the destination open. Keep the
    # old complete file until replacement succeeds; never fall back to truncation.
    for attempt in range(6):
        try:
            temp.replace(path)
            break
        except PermissionError:
            if attempt == 5:
                raise
            time.sleep(0.05 * (attempt + 1))


def safe_url(url):
    p = urlparse(url)
    if p.scheme != 'https' or p.hostname != 'huggingface.co' or p.username or p.password or p.port:
        raise ValueError('Only public HTTPS Hugging Face metadata URLs are allowed')
    return url


class Hub:
    def __init__(self, ttl=86400, delay=0.12):
        self.ttl, self.delay = ttl, delay

    def get(self, url):
        safe_url(url)
        key = hashlib.sha256(url.encode()).hexdigest()
        cached = read(f'.cache/hub/{key}.json')
        if cached and time.time() - cached['cached_at'] < self.ttl:
            return cached
        for attempt in range(6):
            try:
                time.sleep(self.delay)
                request = Request(url, headers={'User-Agent': 'AbliteratedForge/0.1 metadata-catalogue', 'Accept': '*/*'})
                with urlopen(request, timeout=45) as response:
                    # Only tiny metadata files are fetched; weights never pass this limit.
                    body = response.read(16 * 1024 * 1024 + 1)
                    if len(body) > 16 * 1024 * 1024:
                        raise ValueError('Metadata response exceeds 16 MiB')
                    result = {'url': url, 'retrieved_at': now(), 'cached_at': time.time(),
                              'text': body.decode('utf-8'), 'link': response.headers.get('Link', '')}
                write(f'.cache/hub/{key}.json', result)
                return result
            except (HTTPError, URLError, TimeoutError) as exc:
                status = getattr(exc, 'code', None)
                if status and status != 429 and status < 500:
                    raise
                if attempt == 5:
                    raise
                retry = getattr(exc, 'headers', {}).get('Retry-After', '')
                pause = 2 ** attempt
                if str(retry).isdigit():
                    pause = float(retry)
                elif retry:
                    try:
                        pause = max(0, parsedate_to_datetime(retry).timestamp() - time.time())
                    except (ValueError, TypeError):
                        pass
                if pause > 900:
                    raise RuntimeError(f'Server requested {pause:.0f}s cooldown; retry the job later without deleting prior data') from exc
                # Respect Hub rate-limit windows without one long, silent sleep.
                # A metadata refresh can exceed the anonymous request allowance.
                while pause > 0:
                    if pause > 30:
                        print(f'Hub cooldown: {pause:.0f}s remaining before retry', flush=True)
                    interval = min(pause, 30)
                    time.sleep(interval)
                    pause -= interval

    def json(self, url):
        return json.loads(self.get(url)['text'])

    def pages(self, url):
        seen = set()
        while url:
            safe_url(url)
            if url in seen:
                raise ValueError('Pagination cycle')
            seen.add(url)
            response = self.get(url)
            data = json.loads(response['text'])
            if not isinstance(data, list):
                raise ValueError('Expected paginated list')
            yield data, response['retrieved_at']
            match = re.search(r'<([^>]+)>;\s*rel="next"', response['link'])
            url = match.group(1) if match else None
