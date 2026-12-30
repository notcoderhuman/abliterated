"""Public discovery receipts. No source adapter promotes a checkpoint."""
import argparse
from datetime import datetime
import json
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree
from scripts.hub import now, read, write

PATH = 'data/sources/external-discovery.json'
AGENT = 'AbliteratedForge/1.0 (+https://github.com/notcoderhuman/abliterated)'
HF = re.compile(r'https://huggingface\.co/([\w.-]+/[\w.-]+)')
LIMIT = 8_000_000


def lead(ident, url, publisher, revision, license_name, text, kind):
    refs = sorted({k.rstrip('.') for k in HF.findall(text or '') if not k.startswith(('datasets/', 'spaces/', 'docs/', 'blog/'))})
    return dict(id=str(ident), source=url, publisher=publisher, revision=revision,
                license=license_name, references=refs, kind=kind, status='manual-review')


def github(body):
    data = json.loads(body)
    if data['incomplete_results']:
        raise ValueError('Incomplete GitHub search')
    for x in data['items']:
        yield lead(x['id'], x['html_url'], x['owner']['login'], None,
                   (x.get('license') or {}).get('spdx_id'), x.get('description'),
                   'fork' if x['fork'] else 'project')


def kaggle(body):
    for x in json.loads(body)['models']:
        if x['isPrivate']:
            continue
        for version in x['instances']:
            yield lead(version['id'], version['url'], x['ref'].split('/')[0],
                       version.get('versionId'), version.get('licenseName'),
                       ' '.join(filter(None, [x.get('description'), version.get('externalBaseModelUrl'),
                                              version.get('overview')])), 'model-instance')


def arxiv(body):
    if b'<!DOCTYPE' in body:
        raise ValueError('Unexpected XML declaration')
    for entry in ElementTree.fromstring(body).findall('{*}entry'):
        url = entry.findtext('{*}id').replace('http://arxiv.org/', 'https://arxiv.org/')
        yield lead(url.split('/')[-1], url, entry.findtext('{*}author/{*}name'),
                   entry.findtext('{*}updated'), None, entry.findtext('{*}summary'), 'paper')


def payload_index(variants):
    """Match full multisets, including repeated shards. Ignore incomplete manifests."""
    result = {}
    for v in variants:
        key = signature(v['files'])
        if key:
            result.setdefault(key, set()).add(v['checkpoint_id'])
    return result


def signature(files):
    if not files or any(not re.fullmatch('[a-fA-F0-9]{64}', f.get('sha256') or '')
                        or not isinstance(f.get('size_bytes'), int) or f['size_bytes'] <= 0 for f in files):
        return None
    return tuple(sorted((f['sha256'].lower(), f['size_bytes']) for f in files))


def releases(body):
    for release in json.loads(body):
        url = release['html_url']
        row = lead(release['id'], url, url.split('/')[3], release['tag_name'], None,
                   release.get('body'), 'release')
        row['assets'] = [dict(url=a['browser_download_url'], size_bytes=a['size'],
                               sha256=(a.get('digest') or '').removeprefix('sha256:'))
                         for a in release['assets'] if a['name'].lower().endswith(('.gguf','.safetensors','.bin'))]
        yield row


def fetch(url):
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={'User-Agent': AGENT}), timeout=25) as response:
                body = response.read(LIMIT + 1)
                if len(body) > LIMIT:
                    raise ValueError('Metadata response exceeds limit')
                return body
        except HTTPError as exc:
            if exc.code < 500 or attempt == 2:
                raise
        except URLError:
            if attempt == 2:
                raise
        time.sleep(4 * (attempt + 1))


def modelscope(body):
    response = json.loads(body)
    if not response.get('success'):
        raise ValueError('ModelScope search unavailable')
    for item in response['data']['models']:
        ident = item['id']
        if item.get('private') or not re.fullmatch(r'[\w.-]+/[\w.-]+', ident):
            continue
        row = lead(ident, 'https://modelscope.cn/models/' + ident, ident.split('/')[0],
                   None, item.get('license'), item.get('description'), 'registry-reference')
        yield dict(row, modified=item.get('last_modified'))


def zenodo(body):
    for hit in json.loads(body)['hits']['hits']:
        meta = hit['metadata']
        creators = [x['name'] for x in meta.get('creators', []) if x.get('name')]
        yield lead(hit['id'], 'https://zenodo.org/records/' + str(hit['id']),
                   ', '.join(creators) or None, hit.get('doi'), (meta.get('license') or {}).get('id'),
                   meta.get('description'), 'research-reference')


def scan(platform, pages, term='abliterated'):
    cache = read(PATH, {})
    targets = {
        'modelscope': ('https://modelscope.cn/openapi/v1/models?', modelscope),
        'zenodo': ('https://zenodo.org/api/records?', zenodo),
        'github': ('https://api.github.com/search/repositories?', github),
        'kaggle': ('https://www.kaggle.com/api/v1/models/list?', kaggle),
        'arxiv': ('https://export.arxiv.org/api/query?', arxiv),
    }
    token = ''
    for page in range(1, pages + 1):
        root, parse = targets[platform]
        query = {'modelscope':dict(search=term,page_number=page,page_size=50),
                 'zenodo':dict(q=term,size=10,page=page),
                 'github':dict(q='abliterated',per_page=100,page=page),
                 'kaggle':dict(search='abliterated',pageToken=token),
                 'arxiv':dict(search_query='all:abliteration',start=(page-1)*50,max_results=50)}[platform]
        url = root + urlencode({k:v for k,v in query.items() if v != ''})
        row = cache.get(url, {})
        if row.get('status') == 'restricted':
            break
        cooldown = 900 if row.get('error') in ('TimeoutError', 'URLError') else 3600
        if row.get('status') == 'retry-later' and time.time()-datetime.fromisoformat(row['attempted']).timestamp()<cooldown:
            return False
        if not row or row.get('status') != 'ok' or time.time()-datetime.fromisoformat(row['checked']).timestamp()>604800:
            if page > 1 or platform in ('modelscope','zenodo'):
                time.sleep(7 if platform == 'github' else 4)
            try:
                body = fetch(url)
                records = list(parse(body))
                token = json.loads(body).get('nextPageToken') if platform == 'kaggle' else ''
                row = dict(checked=now(), status='ok', records=records, next_token=token)
            except (URLError, ValueError, KeyError, TimeoutError) as exc:
                code = getattr(exc, 'code', None)
                status = 'restricted' if code in (401,403) else 'retry-later'
                cache[url] = dict(row,status=status,error=code or type(exc).__name__,attempted=now())
                write(PATH,cache)
                return False
            cache[url] = row
            write(PATH,cache)
        token = row.get('next_token')
        print(platform,page,len(row['records']),flush=True)
        if (platform == 'kaggle' and not token) or (platform != 'kaggle' and len(row['records']) < ({'github':100,'zenodo':10}.get(platform,50))):
            break


def release_scan():
    cache = read(PATH, {})
    index = payload_index(read('data/quantizations/variants.json'))
    projects = {x['source'] for page in cache.values() for x in page.get('records', [])
                if x['kind'] == 'project' and (x['references'] or 'gguf' in x['source'].lower())}
    remaining = 12
    for project in sorted(projects):
        if not re.fullmatch(r'https://github[.]com/[\w.-]+/[\w.-]+', project):
            continue
        url = project.replace('github.com/', 'api.github.com/repos/') + '/releases?per_page=100'
        entry = cache.get(url, {})
        if entry.get('status') == 'restricted':
            continue
        if entry.get('checked') and time.time()-datetime.fromisoformat(entry['checked']).timestamp()<604800:
            rows = entry['records']
        else:
            try:
                if not remaining:
                    break
                remaining -= 1
                rows = list(releases(fetch(url)))
                entry = dict(status='ok', checked=now(), records=rows)
            except (URLError, ValueError) as exc:
                code = getattr(exc,'code',None)
                cache[url] = dict(entry,status='restricted' if code in (401,403) else 'retry-later',
                                  error=code or type(exc).__name__,attempted=now())
                write(PATH,cache)
                return False
            time.sleep(2)
        for row in rows:
            row['matching_payloads'] = sorted(index.get(signature(row['assets']), set()))
        cache[url] = entry
        write(PATH,cache)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pages',type=int,default=10,choices=range(1,11))
    args=parser.parse_args()
    for platform in ('kaggle','arxiv','github'):
        scan(platform,args.pages)
    release_scan()
    for platform in ('modelscope','zenodo'):
        for term in ('abliterated','abliteration','heretic AI','refusal-removed','huihui-ai'):
            if scan(platform,args.pages,term) is False:
                break
