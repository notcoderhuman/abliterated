"""Read-only, bounded metadata transport. Never imports model repository code."""
import hashlib
import json
import re
import threading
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


IMMUTABLE = re.compile(r'/(?:resolve|blob|revision)/[0-9a-f]{40}(?:/|$|\?)')

# Published anonymous Hub windows (RateLimit-Policy headers): 500 API and 3,000
# resolver requests per 300 seconds. Pace below both and honor live counters.
BUCKET_INTERVAL = {'api': 0.65, 'resolvers': 0.11}


def bucket(url):
    return 'api' if urlparse(url).path.startswith('/api/') else 'resolvers'


class Limiter:
    """Thread-safe pacing shared by every worker that uses one Hub instance."""

    def __init__(self):
        self.lock = threading.Lock()
        self.next_at = {}
        self.blocked_until = {}

    def wait(self, name, interval):
        with self.lock:
            moment = time.monotonic()
            start = max(moment, self.next_at.get(name, 0), self.blocked_until.get(name, 0))
            self.next_at[name] = start + interval
        if start > moment:
            time.sleep(start - moment)

    def block(self, name, seconds):
        """A 429 pauses every worker in the bucket, not only the one that saw it."""
        with self.lock:
            self.blocked_until[name] = max(self.blocked_until.get(name, 0), time.monotonic() + seconds)

    def observe(self, name, header):
        # RateLimit: "api";r=<remaining>;t=<seconds until reset>
        match = re.search(r'r=(\d+);\s*t=(\d+)', header or '')
        if match and int(match[1]) <= 3:
            with self.lock:
                self.blocked_until[name] = max(self.blocked_until.get(name, 0),
                                               time.monotonic() + int(match[2]) + 1)


class Hub:
    def __init__(self, ttl=86400, delay=None):
        self.ttl, self.delay = ttl, delay
        self.limiter = Limiter()
        self.requests = {'api': 0, 'resolvers': 0, 'cached': 0}

    def get(self, url, ttl=None):
        safe_url(url)
        key = hashlib.sha256(url.encode()).hexdigest()
        cached = read(f'.cache/hub/{key}.json')
        # Revision-pinned content never changes, so it is never re-requested.
        limit = float('inf') if IMMUTABLE.search(url) else (self.ttl if ttl is None else ttl)
        if cached and time.time() - cached['cached_at'] < limit:
            self.requests['cached'] += 1
            return cached
        name = bucket(url)
        for attempt in range(6):
            try:
                if self.delay is None:
                    self.limiter.wait(name, BUCKET_INTERVAL[name])
                else:
                    time.sleep(self.delay)
                self.requests[name] += 1
                request = Request(url, headers={'User-Agent': 'AbliteratedForge/0.2 metadata-catalogue', 'Accept': '*/*'})
                with urlopen(request, timeout=45) as response:
                    # Only tiny metadata files are fetched; weights never pass this limit.
                    body = response.read(16 * 1024 * 1024 + 1)
                    if len(body) > 16 * 1024 * 1024:
                        raise ValueError('Metadata response exceeds 16 MiB')
                    self.limiter.observe(name, response.headers.get('RateLimit', ''))
                    result = {'url': url, 'retrieved_at': now(), 'cached_at': time.time(),
                              'text': body.decode('utf-8', errors='replace'), 'link': response.headers.get('Link', '')}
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
                if status == 429:
                    self.limiter.block(name, pause)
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
