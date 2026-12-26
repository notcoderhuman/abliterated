"""Enumerate every page of configured queries; results remain unverified candidates.

Each listing page requests bulk metadata (revision, file inventory, card metadata,
parameter summaries). One API request therefore covers up to 500 candidates and
source inspection only needs revision-pinned model cards from the resolver bucket.
Snapshots are cached locally (.cache/) and are rebuilt by the next discovery run.
"""
import argparse
import json
from urllib.parse import urlencode
from scripts.hub import Hub, now, read, write

SNAPSHOT = '.cache/snapshot.json'
EXPAND = ['sha', 'siblings', 'cardData', 'tags', 'pipeline_tag', 'lastModified', 'downloads',
          'likes', 'createdAt', 'gated', 'safetensors', 'gguf', 'config', 'library_name']
CARD_KEYS = ('base_model', 'base_model_relation', 'license', 'license_name', 'license_link',
             'pipeline_tag', 'library_name', 'language')


def compact(item):
    """Keep only metadata needed for inspection; never repository code or weights."""
    card = item.get('cardData') or {}
    config = item.get('config') or {}
    safetensors = item.get('safetensors') or {}
    gguf = item.get('gguf') or {}
    return {
        'id': item.get('id') or item.get('modelId'), 'sha': item.get('sha'),
        'files': [s['rfilename'] for s in item.get('siblings') or [] if s.get('rfilename')],
        'card': {k: card[k] for k in CARD_KEYS if k in card},
        'tags': item.get('tags', []), 'pipeline_tag': item.get('pipeline_tag'),
        'library_name': item.get('library_name'), 'gated': item.get('gated'),
        'created_at': item.get('createdAt'), 'last_modified': item.get('lastModified'),
        'downloads_30d': item.get('downloads'), 'likes': item.get('likes'),
        'safetensors': {'total': safetensors.get('total'),
                        'dtypes': sorted((safetensors.get('parameters') or {}).keys())} if safetensors else None,
        'gguf': {k: gguf.get(k) for k in ('architecture', 'total', 'context_length')} if gguf else None,
        'config': {'model_type': config.get('model_type'), 'architectures': config.get('architectures'),
                   'quant_method': (config.get('quantization_config') or {}).get('quant_method')} if config else None,
    }


def discover(hub=None, only=None):
    hub = hub or Hub()
    candidates = {m['id']: m for m in read('data/candidates/queue.json', [])}
    snapshot = read(SNAPSHOT, {})
    previous = {json.dumps(q['query'], sort_keys=True): q
                for q in read('data/sources/discovery-coverage.json', {}).get('queries', [])}
    coverage = {'started_at': now(), 'queries': [], 'scope': 'Configured public Hub searches, tags and publishers; not exhaustive.'}
    observations = 0
    observed_ids = set()
    for query in read('data/sources/discovery-queries.json'):
        label = json.dumps(query, sort_keys=True)
        if only and label not in only:
            if label in previous:
                coverage['queries'].append(previous[label])
            continue
        report = {'query': query, 'pages': 0, 'observations': 0, 'new_candidates': 0,
                  'complete': False, 'error': None, 'checked_at': now()}
        try:
            params = urlencode({**query, 'limit': 500}) + ''.join('&expand[]=' + e for e in EXPAND)
            # A short cache window lets an interrupted run resume pages it already fetched.
            for page, fetched in hub.pages('https://huggingface.co/api/models?' + params):
                report['pages'] += 1
                report['observations'] += len(page)
                observations += len(page)
                for item in page:
                    ident = item.get('id') or item['modelId']
                    observed_ids.add(ident)
                    old = candidates.get(ident)
                    if old is None:
                        report['new_candidates'] += 1
                        old = {}
                    snapshot[ident] = {**compact(item), 'observed_at': fetched}
                    candidates[ident] = {'id': ident, 'status': old.get('status', 'unverified'),
                        'first_seen': old.get('first_seen', fetched), 'last_seen': fetched,
                        'queries': sorted(set(old.get('queries', []) + [label])),
                        'pipeline_tag': item.get('pipeline_tag'), 'tags': item.get('tags', []),
                        'downloads_30d': item.get('downloads'), 'likes': item.get('likes'),
                        'last_modified': item.get('lastModified'), 'revision': item.get('sha'),
                        'source': 'https://huggingface.co/' + ident}
                print(f'{label}: page {report["pages"]}, {report["observations"]} observations', flush=True)
            report['complete'] = True
        except Exception as exc:
            report['error'] = str(exc)
        coverage['queries'].append(report)
        # Persist after each query so an interrupted run keeps completed work.
        write('data/candidates/queue.json', sorted(candidates.values(), key=lambda m: m['id'].casefold()))
        write(SNAPSHOT, snapshot)
        write('data/sources/discovery-coverage.json', coverage)
    coverage.update(finished_at=now(), unique_candidates=len(candidates), observations=observations,
                    unique_candidates_observed=len(observed_ids),
                    overlapping_observations=observations - len(observed_ids),
                    api_requests=hub.requests.get('api') if isinstance(getattr(hub, 'requests', None), dict) else None)
    write('data/sources/discovery-coverage.json', coverage)
    print(json.dumps({k: v for k, v in coverage.items() if k != 'queries'}, indent=2))
    if any(not q['complete'] for q in coverage['queries']):
        raise SystemExit('Discovery incomplete: inspect coverage; existing candidates preserved.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--query', action='append', help='Refresh only this JSON query label; repeatable')
    args = parser.parse_args()
    discover(only=set(args.query) if args.query else None)
