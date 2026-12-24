"""Report byte-identical weight groups without discarding alternative sources.

With --resolve-checkpoints, accepted checkpoints whose complete published weight
hashes are identical to an earlier accepted checkpoint become mirrors: the
earliest-published repository stays the canonical checkpoint, the mirror's
variants are kept as alternative downloads of it, and the mirror receives a
structured `duplicate-mirror` decision. Payloads are never downloaded.
"""
import argparse
from collections import defaultdict
from scripts.hub import now, read, write


def weight_key(variant):
    hashes = [f['sha256'] for f in variant['files']]
    return tuple(sorted(hashes)) if hashes and all(hashes) else None


def report():
    groups = defaultdict(list)
    for v in read('data/quantizations/variants.json', []):
        key = weight_key(v)
        if key:
            groups[key].append(v['id'])
    duplicates = [ids for ids in groups.values() if len(ids) > 1]
    write('data/sources/duplicate-audit.json', {'method': 'Matching complete groups of published LFS SHA-256 values; payloads not downloaded',
        'duplicate_groups': duplicates, 'alternative_records': sum(len(ids) - 1 for ids in duplicates)})
    print(len(duplicates), 'duplicate content groups; alternative download sources retained.')
    return duplicates


def resolve_checkpoints():
    models = {m['id']: m for m in read('data/models/catalogue.json', [])}
    variants = read('data/quantizations/variants.json', [])
    reviews = read('data/sources/reviews.json', [])
    decisions = read('data/candidates/review-decisions.json', [])
    manual = {r['id'] for r in reviews if not str(r.get('review_method', '')).startswith('rule-assisted')}
    by_hash = defaultdict(set)
    for v in variants:
        key = weight_key(v)
        # Only a checkpoint's own original weights identify the checkpoint.
        if key and v['repository'] == v['checkpoint_id'] and v['checkpoint_id'] in models:
            by_hash[key].add(v['checkpoint_id'])
    mirror_of = {}
    for ids in by_hash.values():
        if len(ids) < 2:
            continue
        # Manually reviewed records win, then the earliest publication, then the ID for determinism.
        ordered = sorted(ids, key=lambda i: (i not in manual, models[i].get('published_at') or '9999', i.casefold()))
        for mirror in ordered[1:]:
            if mirror not in manual:
                mirror_of.setdefault(mirror, ordered[0])
    # Follow chains so every mirror points at a canonical, non-mirror checkpoint.
    for mirror in list(mirror_of):
        target = mirror_of[mirror]
        while target in mirror_of:
            target = mirror_of[target]
        mirror_of[mirror] = target
    for v in variants:
        if v['checkpoint_id'] in mirror_of:
            v['checkpoint_id'] = mirror_of[v['checkpoint_id']]
    for mirror, canonical in sorted(mirror_of.items()):
        models.pop(mirror, None)
        decisions.append({'id': mirror, 'revision': None, 'decision': 'duplicate-mirror', 'status': 'duplicate-mirror',
                          'reason_code': 'identical-weights', 'mirror_of': canonical,
                          'reason': f'Every published weight file hash is identical to {canonical}; kept as an alternative download source.',
                          'source': f'https://huggingface.co/{mirror}', 'decided_by': 'duplicates:v1', 'reviewed_at': now()})
    write('data/models/catalogue.json', sorted(models.values(), key=lambda m: m['id']))
    write('data/quantizations/variants.json', sorted(variants, key=lambda v: v['id']))
    write('data/sources/reviews.json', [r for r in reviews if r['id'] not in mirror_of])
    write('data/candidates/review-decisions.json', decisions)
    print(len(mirror_of), 'mirror checkpoints folded into their canonical sources.')
    return mirror_of


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resolve-checkpoints', action='store_true', help='Fold byte-identical accepted checkpoints into the earliest source')
    args = parser.parse_args()
    if args.resolve_checkpoints:
        resolve_checkpoints()
    report()
