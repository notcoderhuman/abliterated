"""Validate pinned file availability using metadata, never downloading weights."""
from collections import defaultdict
import argparse
import hashlib
import json
from datetime import datetime, timezone
from scripts.hub import Hub, now, read, write


def audit(resume=False):
    hub = Hub(ttl=0)
    groups = defaultdict(dict)
    for v in read('data/quantizations/variants.json', []):
        for f in v['files']:
            groups[(v['repository'], v['revision'])][f['path']] = f['size_bytes']
    previous = {(r['repository'], r['revision']): r
                for r in read('data/sources/link-audit.json', {}).get('results', [])}
    results = []
    for (repo, revision), expected in sorted(groups.items()):
        signature = hashlib.sha256(json.dumps(expected, sort_keys=True).encode()).hexdigest()
        receipt = previous.get((repo, revision), {})
        checked = receipt.get('checked_at')
        if resume and checked and receipt.get('inventory_signature') == signature and receipt.get('status') == 'inventory-confirmed':
            age = (datetime.now(timezone.utc) - datetime.fromisoformat(checked.replace('Z', '+00:00'))).total_seconds()
            if 0 <= age < 86400:
                results.append(receipt)
                continue
        try:
            info = hub.json(f'https://huggingface.co/api/models/{repo}/revision/{revision}?blobs=true')
            inventory = {f['rfilename']: f.get('size') for f in info.get('siblings', [])}
            missing = [p for p, size in expected.items() if p not in inventory or inventory[p] != size]
            results.append({'repository': repo, 'revision': revision, 'checked_files': len(expected),
                            'status': 'mismatch' if missing else 'inventory-confirmed', 'mismatches': missing,
                            'checked_at': now(), 'inventory_signature': signature})
        except Exception as exc:
            results.append({'repository': repo, 'revision': revision, 'status': 'unavailable', 'error': str(exc)})
        write('data/sources/link-audit.json', {'at': now(), 'method': 'revision-pinned API inventory; no weight payload downloaded', 'results': results})
        print(f'{len(results)}/{len(groups)} {repo}: {results[-1]["status"]}', flush=True)
    write('data/sources/link-audit.json', {'at': now(), 'method': 'revision-pinned API inventory; no weight payload downloaded', 'results': results})
    failures = [r for r in results if r['status'] != 'inventory-confirmed']
    print(f'Checked {len(results)} repositories; {len(failures)} unresolved. Existing records preserved.')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--resume', action='store_true', help='Reuse matching successful inventories checked within 24 hours')
    audit(parser.parse_args().resume)
