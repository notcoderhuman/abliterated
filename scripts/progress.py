"""Derive honest coverage counts without treating inspection as acceptance."""
from collections import Counter
from scripts.hub import read, write

# Decision outcomes that close a candidate at its inspected revision until it changes.
FINAL = {'confirmed-conversion', 'rejected', 'insufficient-evidence', 'conflicting-evidence', 'duplicate-mirror'}
# Outcomes that are recorded but still need a person or another pipeline step.
DEFERRED = {'needs-derivative-review', 'needs-lineage-review', 'needs-modality-review', 'needs-manual-review',
            'needs-adapter-review', 'needs-duplicate-review', 'needs-clarification', 'conversion-lineage'}


def progress():
    queue = read('data/candidates/queue.json', [])
    records = read('data/sources/candidate-progress.json', {'records': {}})['records']
    models = read('data/models/catalogue.json', [])
    variants = read('data/quantizations/variants.json', [])
    decisions = read('data/candidates/review-decisions.json', [])
    hardware = read('data/hardware/components.json', [])
    runtimes = read('data/hardware/runtime-matrix.json', {}).get('runtimes', [])
    accepted = {m['id'].casefold() for m in models}
    latest = {}
    for d in decisions:
        latest[d['id'].casefold()] = d.get('decision') or d.get('status')
    rejected = {i for i, d in latest.items() if d == 'rejected'}
    closed = {i for i, d in latest.items() if d in FINAL}
    deferred = {i for i, d in latest.items() if d in DEFERRED}
    inspected = {ident.casefold() for ident, record in records.items() if not record.get('error')}
    failed = {ident.casefold() for ident, record in records.items() if record.get('error')}
    restricted = {k.casefold() for k, r in records.items()
                  if str(r.get('error', '')).startswith(('HTTP Error 401:', 'HTTP Error 403:'))}
    candidates = {candidate['id'].casefold() for candidate in queue}
    outcome_counts = Counter(latest[i] for i in candidates if i in latest and i not in accepted)
    report = {
        'discovered_candidates': len(candidates),
        'source_inspected_candidates': len(candidates & inspected),
        'remaining_source_inspection': len(candidates - inspected - accepted - rejected),
        'failed_requests_pending_retry': len((candidates & failed) - restricted),
        'access_restricted': len(candidates & restricted),
        'confirmed_conversions': outcome_counts.get('confirmed-conversion', 0),
        'accepted_checkpoints': len(models),
        'independently_verified': sum(m['abliteration']['status'] == 'verified' for m in models),
        'publisher_claimed': sum(m['abliteration']['status'] == 'publisher-claimed' for m in models),
        'rejected_candidates': len(candidates & rejected),
        'conflicting_evidence': outcome_counts.get('conflicting-evidence', 0),
        'insufficient_evidence': outcome_counts.get('insufficient-evidence', 0),
        'deferred_for_review': len((candidates & deferred) - accepted),
        'decision_outcomes': dict(sorted(outcome_counts.items())),
        'pending_without_decision': len(candidates - accepted - closed - deferred),
        'remaining_acceptance_decisions': len(candidates - accepted - closed),
        'weight_configurations': len(variants),
        'conversion_configurations': sum(v['repository'] != v['checkpoint_id'] for v in variants),
        'formats': dict(sorted(Counter(v['format'] for v in variants).items())),
        'categories_populated': len({c['category'] for m in models for c in m['capabilities']}),
        'subcategories_populated': len({(c['category'], c['subcategory']) for m in models for c in m['capabilities']}),
        'model_families': len({m['family']['value'] for m in models if m['family']['value']}),
        'hardware_components': len(hardware),
        'hardware_by_platform': dict(sorted(Counter(h['variant'] for h in hardware).items())),
        'hardware_manual_review_required': sum(bool((h.get('source_check') or {}).get('manual_review_required')) for h in hardware),
        'runtimes_documented': len(runtimes),
        'runtimes_with_estimator': sum(bool(r.get('estimator')) for r in runtimes),
        'inspection_lanes': dict(sorted(Counter(record['lane'] for record in records.values()).items())),
        'limitations': [
            'Source inspection extracts review leads; it does not establish acceptance or independent verification.',
            'Rule-assisted acceptance records a quoted publisher statement at a pinned revision; it is publisher-claimed, not verified.',
            'Discovery covers the configured public Hub queries; it is not proof that every model has been found.',
            'No physical hardware measurements or independently verified task benchmarks are claimed.',
        ],
        'next_action': 'Review unresolved lineage and derivative claims. Leave restricted sources untouched until access changes.',
    }
    write('data/statistics/progress.json', report)
    return report


if __name__ == '__main__':
    import json
    print(json.dumps(progress(), indent=2))
