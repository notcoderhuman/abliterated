"""Validate pinned file availability using metadata, never downloading weights."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import argparse
import hashlib
import json
from datetime import datetime, timezone
from scripts.hub import Hub, now, read, write


def audit(resume=False, workers=4):
    hub = Hub(ttl=0)
    groups = defaultdict(dict)
    for v in read('data/quantizations/variants.json', []):
        for f in v['files']:
            groups[(v['repository'], v['revision'])][f['path']] = (f['size_bytes'], f.get('sha256'))
    previous = {(r['repository'], r['revision']): r
                for r in read('data/sources/link-audit.json', {}).get('results', [])}
    results = []
    def check(item):
        (repo, revision), expected = item
        signature = hashlib.sha256(json.dumps(expected, sort_keys=True).encode()).hexdigest()
        receipt = previous.get((repo, revision), {})
        checked = receipt.get('checked_at')
        if resume and checked and receipt.get('inventory_signature') == signature and receipt.get('status') == 'inventory-confirmed':
            age = (datetime.now(timezone.utc) - datetime.fromisoformat(checked.replace('Z', '+00:00'))).total_seconds()
            if 0 <= age < 86400:
                return receipt
        try:
            info = hub.json(f'https://huggingface.co/api/models/{repo}/revision/{revision}?blobs=true')
            inventory = {f['rfilename']: (f.get('size'), (f.get('lfs') or {}).get('sha256')) for f in info.get('siblings', [])}
            missing = [p for p, (size, digest) in expected.items()
                       if p not in inventory or inventory[p][0] != size or (digest and inventory[p][1] != digest)]
            return {'repository': repo, 'revision': revision, 'checked_files': len(expected),
                            'status': 'mismatch' if missing else 'inventory-confirmed', 'mismatches': missing,
                            'checked_at': now(), 'inventory_signature': signature}
        except Exception as exc:
            return {'repository': repo, 'revision': revision, 'status': 'unavailable', 'error': str(exc)}
    # One Hub instance shares pacing/cooldowns across bounded workers. Only the
    # coordinator writes receipts, in deterministic repository order.
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for result in pool.map(check, sorted(groups.items())):
            results.append(result)
            previous[(result['repository'], result['revision'])] = result
            if len(results) % 20 == 0:
                write('data/sources/link-audit.json', {'at': now(), 'method': 'Pinned size and LFS digest review in progress',
                                                      'results': list(previous.values())})
            print(f"{len(results)}/{len(groups)} {result['repository']}: {result['status']}", flush=True)
    write('data/sources/link-audit.json', {'at': now(), 'method': 'Pinned API size and published LFS digest comparison. No payload downloaded.', 'results': results})
    failures = [r for r in results if r['status'] != 'inventory-confirmed']
    print(f'Checked {len(results)} repositories; {len(failures)} unresolved. Existing records preserved.')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--resume', action='store_true', help='Reuse matching successful inventories checked within 24 hours')
    parser.add_argument('--workers', type=int, default=4, help='Bounded requests sharing Hub pacing')
    args = parser.parse_args()
    audit(args.resume, args.workers)
