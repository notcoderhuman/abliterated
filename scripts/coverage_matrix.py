"""Generate reproducible discovery and evidence coverage from the local ledgers."""
from collections import Counter, defaultdict
from urllib.parse import urlsplit
from scripts.hub import read, write


def band(n):
    if not n:
        return 'unknown'
    for limit in (1, 4, 8, 16, 32, 70):
        if n < limit * 10**9:
            return f'under-{limit}B'
    return '70B+'


def classify_reference(row):
    if row['kind'] in ('paper', 'research-reference'):
        return 'research-reference'
    if row.get('matching_payloads'):
        return 'possible-mirror'
    if row['kind'] == 'release':
        return 'unreviewed-assets' if row.get('assets') else 'no-listed-assets'
    return 'insufficient-evidence'


def run():
    models = read('data/models/catalogue.json')
    variants = read('data/quantizations/variants.json')
    sources = read('data/sources/external-discovery.json')
    search = read('data/sources/supplemental-search.json')
    tasks = read('data/statistics/task-audit.json')['tasks']
    inspected = read('data/sources/supplemental-inspections.json')
    direct = {v['repository'] for v in variants if v['repository'] == v['checkpoint_id']}
    formats = defaultdict(set)
    for v in variants:
        formats[v['checkpoint_id']].add(v['format'])
    matrix = {}
    gaps = {}
    architectures = Counter()
    for m in models:
        k = m['id']
        arch = m['architecture']['value'] or []
        architectures.update(set(arch or ['unknown']))
        matrix[k] = dict(platform='huggingface.co', family=m['family']['value'], architecture=arch,
                         publisher=m['publisher'], published=m['published_at'], revision=m['revision'],
                         modality=m['input_modalities']['value'], parameter_band=band(m['parameter_count']['value']),
                         direct_inventory=k in direct, formats=sorted(formats[k]), status=m['abliteration']['status'],
                         tasks=[(c['category']+'/'+c['subcategory'],c['provenance']) for c in m['capabilities']])
        issues = []
        if not m['license']['value']:
            issues.append('No confirmed derivative license in reviewed metadata. Do not inherit parent terms.')
        if not m['parameter_count']['value']:
            issues.append('Pinned tensor count unavailable. Packed or serialized byte size cannot establish logical parameter count.')
        if k not in direct:
            issues.append('No directly verified original inventory. Distribution checks do not verify original files.')
        if issues:
            base = 'https://huggingface.co/' + k
            api = 'https://huggingface.co/api/models/' + k + '/revision/' + m['revision'] + '?blobs=true'
            card = base + '/blob/' + m['revision'] + '/README.md'
            fields = {}
            if not m['license']['value']:
                fields['license'] = dict(sources=[api,card], evidence='No confirmed derivative license declaration.',
                    required='Publisher license declaration or applicable license file for this revision.')
            if not m['parameter_count']['value']:
                fields['parameter_count'] = dict(sources=[api], formats=sorted(formats[k]),
                    evidence='No confirmed logical parameter total in pinned inventory.',
                    required='Complete logical tensor shapes or authoritative checkpoint-specific count.')
            if k not in direct:
                fields['original_inventory'] = dict(sources=[api], evidence='No direct weight group.',
                    required='Authorized pinned original inventory with sizes and payload digests.')
            gaps[k] = dict(revision=m['revision'], issues=issues, fields=fields,
                           access='Previously restricted (HTTP 401), no retry' if k=='huihui-ai/Qwen2.5-32B-Instruct-abliterated' else 'Public metadata',
                           conflict='No confirmed conflicting field values recorded')
    external = {}
    for url, page in sorted(sources.items()):
        for row in page.get('records', []):
            external[row['source']] = dict(platform=urlsplit(url).hostname, kind=row['kind'],
                revision=row.get('revision'), evidence=classify_reference(row), references=row['references'])
    missing = {}
    for task, info in tasks.items():
        if not info['gap']:
            continue
        q = search.get('task:'+task, {})
        leads = {x['id']:inspected.get(x['id'], {}).get('lane','uninspected') for x in q.get('new_leads', [])}
        missing[task] = dict(query=q.get('source'), sampled=q.get('matches'), leads=leads,
            result='not searched' if 'matches' not in q else 'review required' if leads else 'no new signal in sample')
    write('data/sources/coverage-matrix.json', dict(
        scope='Accepted architecture counts overlap. Task queries sample up to 100 recent Hub hits. No result establishes absence.',
        architectures=dict(sorted(architectures.items())), checkpoints=matrix, metadata_gaps=gaps,
        external=external, unsupported_tasks=missing))
    print(len(matrix), len(architectures), Counter(x['platform'] for x in external.values()), len(missing))


if __name__ == '__main__':
    run()
