"""Enumerate every page of configured queries; results remain unverified candidates."""
import json
from urllib.parse import urlencode
from scripts.hub import Hub, now, read, write


def discover(hub=None):
    hub = hub or Hub()
    candidates = {m['id']: m for m in read('data/candidates/queue.json', [])}
    coverage = {'started_at': now(), 'queries': [], 'scope': 'Configured public Hub searches, tags and publishers; not exhaustive.'}
    observations = 0
    observed_ids = set()
    for query in read('data/sources/discovery-queries.json'):
        label = json.dumps(query, sort_keys=True)
        report = {'query': query, 'pages': 0, 'observations': 0, 'complete': False, 'error': None}
        try:
            for page, fetched in hub.pages('https://huggingface.co/api/models?' + urlencode({**query, 'limit': 500, 'full': 'true'})):
                report['pages'] += 1
                report['observations'] += len(page)
                observations += len(page)
                for item in page:
                    ident = item.get('id') or item['modelId']
                    observed_ids.add(ident)
                    old = candidates.get(ident, {})
                    candidates[ident] = {'id': ident, 'status': old.get('status', 'unverified'),
                        'first_seen': old.get('first_seen', fetched), 'last_seen': fetched,
                        'queries': sorted(set(old.get('queries', []) + [label])),
                        'pipeline_tag': item.get('pipeline_tag'), 'tags': item.get('tags', []),
                        'downloads_30d': item.get('downloads'), 'likes': item.get('likes'),
                        'last_modified': item.get('lastModified'),
                        'source': 'https://huggingface.co/' + ident}
                write('data/candidates/queue.json', sorted(candidates.values(), key=lambda m: m['id'].casefold()))
                print(f'{label}: page {report["pages"]}, {report["observations"]} observations', flush=True)
            report['complete'] = True
        except Exception as exc:
            report['error'] = str(exc)
        coverage['queries'].append(report)
        write('data/sources/discovery-coverage.json', coverage)
    coverage.update(finished_at=now(), unique_candidates=len(candidates), observations=observations,
                    unique_candidates_observed=len(observed_ids),
                    overlapping_observations=observations - len(observed_ids))
    write('data/sources/discovery-coverage.json', coverage)
    print(json.dumps({k: v for k, v in coverage.items() if k != 'queries'}, indent=2))
    if any(not q['complete'] for q in coverage['queries']):
        raise SystemExit('Discovery incomplete: inspect coverage; existing candidates preserved.')


if __name__ == '__main__':
    discover()
