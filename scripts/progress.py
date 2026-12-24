"""Derive honest coverage counts without treating inspection as acceptance."""
from collections import Counter
from scripts.hub import read, write


def progress():
    queue = read('data/candidates/queue.json', [])
    records = read('data/sources/candidate-progress.json', {'records': {}})['records']
    models = read('data/models/catalogue.json', [])
    variants = read('data/quantizations/variants.json', [])
    decisions = read('data/candidates/review-decisions.json', [])
    accepted = {m['id'].casefold() for m in models}
    rejected = {d['id'].casefold() for d in decisions if d.get('decision') == 'rejected'}
    inspected = {ident.casefold() for ident, record in records.items() if not record.get('error')}
    candidates = {candidate['id'].casefold() for candidate in queue}
    report = {
        'discovered_candidates': len(candidates),
        'source_inspected_candidates': len(candidates & inspected),
        'remaining_source_inspection': len(candidates - inspected - accepted - rejected),
        'accepted_checkpoints': len(models),
        'rejected_candidates': len(rejected),
        'remaining_acceptance_decisions': len(candidates - accepted - rejected),
        'independently_verified': sum(m['abliteration']['status'] == 'verified' for m in models),
        'publisher_claimed': sum(m['abliteration']['status'] == 'publisher-claimed' for m in models),
        'weight_configurations': len(variants),
        'conversion_configurations': sum(v['repository'] != v['checkpoint_id'] for v in variants),
        'categories_populated': len({c['category'] for m in models for c in m['capabilities']}),
        'subcategories_populated': len({(c['category'], c['subcategory']) for m in models for c in m['capabilities']}),
        'hardware_components': len(read('data/hardware/components.json', [])),
        'inspection_lanes': dict(sorted(Counter(record['lane'] for record in records.values()).items())),
        'limitations': [
            'Source inspection extracts review leads; it does not establish acceptance or independent verification.',
            'Discovery includes conversions, adapters, unrelated publisher uploads and unavailable repositories.',
            'Remaining acceptance decisions include conversion-lineage review, not only original checkpoints.',
            'No physical hardware measurements or independently verified task benchmarks are claimed.',
        ],
        'next_action': 'Resume source inspection; review pinned evidence and lineage; materialize accepted checkpoints and validate complete file inventories.',
    }
    write('data/statistics/progress.json', report)
    return report


if __name__ == '__main__':
    import json
    print(json.dumps(progress(), indent=2))
