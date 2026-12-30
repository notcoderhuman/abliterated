"""Reconcile pinned publisher conversion manifests across inspection lanes."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError, URLError
import re
from scripts.hub import Hub, read, write, now
from scripts.resolve_evidence import PATH, SOURCE, card_text
from scripts.propose_reviews import single_base
from scripts.review_candidates import TRAINING

CACHE = 'data/sources/manifest-review.json'
RULE = 'gguf-manifest:v2'


def manifest(record, text):
    parent = single_base(record.get('base_model'))
    if (not parent or record['id'].casefold() == parent.casefold()
            or not record['id'].startswith('mradermacher/')
            or not record.get('weight_files') or set(record['formats']) != {'GGUF'}
            or record.get('base_model_relation') not in (None, 'quantized')):
        return 'unsupported'
    text = text.replace('\r\n', '\n')
    header, sep, body = text[4:].partition('\n---\n')
    section, boundary, _ = body.partition('<!-- provided-files -->')
    if not text.startswith('---\n') or not sep or not boundary:
        return 'no-manifest'
    if re.findall(r'(?m)^quantized_by: *(.*)$', header) != ['mradermacher']:
        return 'no-publisher'
    if re.findall(r'(?m)^base_model: *(.*)$', header) != [parent] or SOURCE.findall(text) != [parent]:
        return 'parent-conflict'
    if not SOURCE.search(section) or not re.search(
            r'<!-- ### (?:quants: [^>]+|quantize_version: [0-9]+ )-->', section):
        return 'no-manifest'
    # Ignore inherited tags only when the conversion section itself is unambiguous.
    claims = re.sub(r'<!--[^>]*-->', '', section)
    remaining = SOURCE.sub('', claims).replace('## About','').strip()
    if TRAINING.search(remaining) or remaining:
        return 'additional-claims'
    return 'publisher-manifest'


def run():
    records = read('data/sources/candidate-progress.json')['records']
    decisions = read(PATH)
    latest = {r['id']:r for r in decisions}
    accepted = {r['id'] for r in read('data/models/catalogue.json')}
    index = read('data/sources/lineage-index.json')
    cache = read(CACHE,{})
    hub = Hub()
    pending = []
    for k, d in latest.items():
        r = records.get(k)
        if not r or k in accepted or not k.startswith('mradermacher/') or r.get('error'):
            continue
        if d['decision'] not in ('needs-derivative-review','needs-lineage-review','conversion-lineage'):
            continue
        if not d.get('decided_by','').startswith('rule-assisted') or not r.get('revision') or d.get('revision') != r['revision']:
            continue
        if not r.get('weight_files') or set(r['formats']) != {'GGUF'} or not single_base(r.get('base_model')):
            continue
        if index.get(k,{}).get('reason') in ('restricted','card-unavailable') or index.get(k,{}).get('outcome')=='conflict':
            continue
        prior = cache.get(k,{})
        if prior.get('revision') == r['revision'] and prior.get('result') in ('restricted','unavailable'):
            continue
        if prior.get('revision') == r['revision'] and prior.get('rule') == RULE and prior['result'] not in ('retry','publisher-manifest'):
            continue
        pending.append(r)

    def check(r):
        try:
            card = card_text(r) or hub.get(r['card_url'].replace('/blob/', '/resolve/'))['text']
            return manifest(r,card)
        except HTTPError as exc:
            return {401:'restricted',403:'restricted',404:'unavailable'}.get(exc.code,'retry')
        except (URLError, TimeoutError):
            return 'retry'

    counts = Counter()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for start in range(0,len(pending),24):
            group = pending[start:start+24]
            for r, result in zip(group,pool.map(check,group)):
                k = r['id']
                parent = single_base(r['base_model'])
                counts[result] += 1
                cache[k] = dict(rule=RULE,revision=r['revision'],source=r['card_url'],parent=parent,result=result)
                if result == 'publisher-manifest':
                    decisions.append(dict(id=k,revision=r['revision'],decision='confirmed-conversion',
                        status='confirmed-conversion',parent=parent,source=r['card_url'],confidence='corroborated',
                        reason_code=result,decided_by=RULE,reviewed_at=now(),
                        reason='GGUF inventory and pinned publisher manifest agree with the declared parent. Parent eligibility remains separate.'))
            write(CACHE,cache)
            if 'publisher-manifest' in counts:
                write(PATH,decisions)
            print(start+len(group),len(pending),counts,flush=True)
            if counts['retry']>=8:
                break

    # Rebuild from durable receipts even if a previous process stopped after writing decisions.
    outcomes = {d['id']:d for d in decisions}
    for k, receipt in cache.items():
        d = outcomes.get(k, {})
        if d.get('reason_code') == 'publisher-manifest' and d.get('revision') == receipt['revision']:
            index[k] = dict(revision=d['revision'], parent=d['parent'], source=d['source'],
                            key=d['decided_by']+':'+d['revision'], reason=d['reason_code'],
                            outcome=d['decision'], confidence=d['confidence'])
    write('data/sources/lineage-index.json', dict(sorted(index.items())))


if __name__ == '__main__':
    run()
