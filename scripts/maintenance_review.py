"""Build an offline review queue. No hardware, runtime or checkpoint is promoted."""
from scripts.hub import read, write


def gaps(models, variants):
    originals = {(v['repository'], v['revision']) for v in variants
                 if v['repository'] == v['checkpoint_id']}
    for model in models:
        missing = [field for field in ('license', 'parameter_count')
                   if model[field]['value'] is None]
        if (model['id'], model['revision']) not in originals:
            missing.append('direct_inventory')
        if missing:
            yield dict(id=model['id'], revision=model['revision'], source=model['source_url'],
                       missing=missing)


def run():
    matrix = read('data/hardware/runtime-matrix.json')
    records = read('data/hardware/components.json')
    report = dict(
        checkpoint_gaps=list(gaps(read('data/models/catalogue.json'),
                                  read('data/quantizations/variants.json'))),
        hardware_sources=sorted({r['source'] for r in records
                                 if r['source_check']['manual_review_required']}),
        runtime_review=[dict(id=r['id'], source=r['source'], limitations=r['limitations'])
                        for r in matrix['runtimes'] if not r['estimator']],
        runtime_checked_at=matrix['checked_at'])
    write('data/sources/maintenance-review.json', report)


if __name__ == '__main__':
    run()
