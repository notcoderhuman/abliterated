"""Join platform references to review queues without assuming model equivalence."""
from collections import defaultdict
from scripts.hub import read, write
from scripts.progress import FINAL


def run():
    accepted = {x['id'] for x in read('data/models/catalogue.json')}
    queue = {x['id'] for x in read('data/candidates/queue.json')}
    decisions = {x['id']: x['decision'] for x in read('data/candidates/review-decisions.json')}
    ledger = read('data/sources/candidate-progress.json')['records']
    lineage = read('data/sources/lineage-index.json')
    supplemental = read('data/sources/supplemental-inspections.json')
    external = read('data/sources/external-discovery.json')
    blocks = read('data/sources/external-access.json', {})
    references = defaultdict(list)
    for page in external.values():
        for row in page.get('records', []):
            for ref in row['references']:
                if not ref.startswith(('blog/', 'docs/')):
                    references[ref].append(row['source'])
    reviewed = read('data/sources/external-review.json', {})
    links = {}
    for ref, sources in sorted(references.items()):
        status = ('access-restricted' if ref in blocks else
                  'references-accepted' if ref in accepted else
                  'known-candidate' if ref in queue or ref in supplemental else reviewed.get(ref, {}).get('status','unreviewed-reference'))
        links[ref] = dict(status=status, sources=sorted(set(sources)))
    # Text hints in identifiers are retrieval aids only. Never assign a capability.
    tasks = read('data/statistics/task-audit.json')['tasks']
    leads = {row['source'] for page in external.values() for row in page.get('records', [])}
    leads.update(row['card_url'] for row in supplemental.values() if row.get('card_url'))
    import re
    normalized = {url: ' ' + re.sub('[^a-z0-9]+', ' ', url.lower()) + ' ' for url in leads}
    gaps = {}
    for task, info in tasks.items():
        if not info.get('gap'):
            continue
        term = task.split('/')[1].replace('-', ' ')
        if task.startswith('cybersecurity/') and term not in {
                'secure code review', 'incident response', 'log analysis', 'digital forensics',
                'threat intelligence', 'defensive security scripting'}:
            term = 'defensive security'
        gaps[task] = dict(term=term, references=sorted(url for url, text in normalized.items()
                                                      if ' ' + term + ' ' in text))
    write('data/sources/external-task-gaps.json', dict(
        scope='Exact phrase in discovery URLs only. Not capability evidence or a search of full papers.',
        urls=len(leads), tasks=gaps))
    groups = defaultdict(list)
    for ident in sorted(queue - accepted):
        if decisions.get(ident) in FINAL:
            continue
        r = ledger.get(ident, {})
        item = lineage.get(ident, {})
        lane = ('restricted' if '401' in str(r.get('error')) or '403' in str(r.get('error')) else
                'declaration-conflict' if item.get('outcome') == 'conflict' else
                'external-reference' if ident in references else
                'declared-parent-in-catalogue' if item.get('parent') in accepted else
                decisions.get(ident, 'pending'))
        groups[lane].append(ident)
    import collections
    dimensions = collections.defaultdict(collections.Counter)
    queue_rows = {x['id']: x for x in read('data/candidates/queue.json')}
    for lane, ids in groups.items():
        for ident in ids:
            r = ledger.get(ident, {})
            item = lineage.get(ident, {})
            tags = set(queue_rows[ident].get('tags') or [])
            dimensions['publisher'][ident.split('/')[0]] += 1
            dimensions['suffix'][next((s for s in ('gguf','mlx','awq','gptq','exl2','adapter')
                                       if s in ident.split('/')[-1].lower()), 'other')] += 1
            dimensions['tool_tag'][','.join(sorted(tags & {'llama.cpp','mlx','mlx-lm','bitsandbytes','awq','gptq','exl2'})) or 'unknown'] += 1
            dimensions['architecture'][str(r.get('architecture') or 'unknown')] += 1
            dimensions['format'][','.join(sorted(r.get('formats') or [])) or 'unknown'] += 1
            dimensions['parent'][r.get('base_model_relation') or ('unspecified relation' if r.get('base_model') else 'none')] += 1
            dimensions['missing_evidence'][item.get('reason',lane)] += 1
            dimensions['declared_weights']['listed' if r.get('weight_files') else 'unconfirmed'] += 1
            dimensions['external_reference']['linked' if ident in references else 'none'] += 1
            dimensions['possible_duplicate']['review' if 'duplicate' in lane else 'unknown'] += 1
    write('data/sources/backlog-profile.json', {k:dict(v.most_common()) for k,v in sorted(dimensions.items())})
    write('data/sources/review-priorities.json',dict(references=links, counts={k:len(v) for k,v in groups.items()}, groups=groups))


if __name__ == '__main__':
    run()
