"""Validate pinned file availability using metadata, never downloading weights."""
from collections import defaultdict
from scripts.hub import Hub, now, read, write


def audit():
    hub = Hub(ttl=0)
    groups = defaultdict(dict)
    for v in read('data/quantizations/variants.json', []):
        for f in v['files']:
            groups[(v['repository'], v['revision'])][f['path']] = f['size_bytes']
    results = []
    for (repo, revision), expected in sorted(groups.items()):
        try:
            info = hub.json(f'https://huggingface.co/api/models/{repo}/revision/{revision}?blobs=true')
            inventory = {f['rfilename']: f.get('size') for f in info.get('siblings', [])}
            missing = [p for p, size in expected.items() if p not in inventory or inventory[p] != size]
            results.append({'repository': repo, 'revision': revision, 'checked_files': len(expected),
                            'status': 'mismatch' if missing else 'inventory-confirmed', 'mismatches': missing})
        except Exception as exc:
            results.append({'repository': repo, 'revision': revision, 'status': 'unavailable', 'error': str(exc)})
    write('data/sources/link-audit.json', {'at': now(), 'method': 'revision-pinned API inventory; no weight payload downloaded', 'results': results})
    failures = [r for r in results if r['status'] != 'inventory-confirmed']
    print(f'Checked {len(results)} repositories; {len(failures)} unresolved. Existing records preserved.')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    audit()
