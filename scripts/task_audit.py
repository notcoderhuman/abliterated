"""Generate task evidence and metadata gaps without inferring skills from names."""
from collections import Counter
from scripts.hub import read, write
from scripts.duplicates import weight_key


def audit(models, variants, categories):
    supplemental = read('data/sources/supplemental-inspections.json', {})
    records = read('data/sources/candidate-progress.json', {}).get('records', {})
    hints = Counter(hint for x in [*records.values(), *supplemental.values()]
                    for hint in x.get('category_hints', []))
    tasks = {}
    for category in categories:
        for sub in category['subcategories']:
            key = category['id'] + '/' + sub['id']
            sources = Counter(c['provenance'] for m in models for c in m['capabilities']
                              if c['category'] == category['id'] and c['subcategory'] == sub['id'])
            tasks[key] = {'documented_assignments': dict(sorted(sources.items())),
                          'inspection_hints_only': hints[key],
                          'gap': None if sources else 'No reviewed checkpoint evidence for this task.'}
    inventory = {}
    for model in models:
        missing = [key for key in ('parameter_count', 'architecture', 'license')
                   if not model[key].get('value')]
        originals = [v for v in variants if v['checkpoint_id'] == v['repository'] == model['id']]
        if not originals:
            missing.append('original-inventory')
        elif any(v['revision'] != model['revision'] for v in originals):
            missing.append('revision-alignment')
        if missing:
            inventory[model['id']] = missing
    hashes = {weight_key(v) for v in variants if weight_key(v)}
    report = {'tasks': tasks, 'represented': sum(bool(t['documented_assignments']) for t in tasks.values()),
              'supplemental_lanes': dict(sorted(Counter(x['lane'] for x in supplemental.values()).items())),
              'distinct_published_weight_groups': len(hashes),
              'missing_metadata_or_inventory': inventory}
    write('data/statistics/task-audit.json', report)
    return report
