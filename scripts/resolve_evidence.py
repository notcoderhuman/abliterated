"""Resolve conversion identity, never checkpoint acceptance, using pinned evidence."""
from collections import Counter, defaultdict
import hashlib
import re

from scripts.hub import read, write, now
from scripts.propose_reviews import single_base
from scripts.progress import FINAL

PATH = 'data/candidates/review-decisions.json'
VERSION = 'pinned-conversion:v1'
SOURCE = re.compile(r'(?im)^\s*(?:weighted/imatrix |static |weighted |GGUF )?quants of https://huggingface\.co/([\w.-]+/[\w.-]+)\s*$')


def evidence(record, inventory, card):
    base = single_base(record.get('base_model'))
    if not base or not record.get('revision') or record.get('training_claim'):
        return None
    if record.get('lane') != 'conversion-lineage-review' or not record.get('weight_files'):
        return None
    if inventory:
        if inventory == {(base, record['revision'])}:
            return base, 'pinned-inventory', 'Published inventory matches the declared parent and inspected revision.'
        return None
    if not card or 'GGUF' not in record.get('formats', []):
        return None
    matches = SOURCE.findall(card)
    if matches == [base] and 'quantized_by: mradermacher' in card and record['id'].startswith('mradermacher/'):
        return base, 'publisher-conversion', f'Publisher identifies quants of https://huggingface.co/{base}'
    return None


def card_text(record):
    url = record['card_url'].replace('/blob/', '/resolve/')
    key = hashlib.sha256(url.encode()).hexdigest()
    for prefix in ('', '.cache/coverage-work/'):
        response = read(f'{prefix}.cache/hub/{key}.json')
        if response and response['url'] == url:
            return response['text']
    return None


def run():
    ledger = read('data/sources/candidate-progress.json')['records']
    decisions = read(PATH)
    latest = {d['id']: d for d in decisions}
    accepted = {m['id'] for m in read('data/models/catalogue.json')}
    inventory = defaultdict(set)
    for v in read('data/quantizations/variants.json'):
        if v['repository'] != v['checkpoint_id']:
            inventory[v['repository']].add((v['checkpoint_id'], v['revision']))
    counts = Counter()
    for ident, record in ledger.items():
        prior = latest.get(ident, {})
        if ident in accepted or prior.get('decision') not in ('conversion-lineage', 'needs-lineage-review'):
            continue
        if not prior.get('decided_by', '').startswith('rule-assisted') or record.get('error'):
            continue
        if prior.get('revision') != record.get('revision') or record['lane'] != 'conversion-lineage-review':
            continue
        if ident not in inventory and not ident.startswith('mradermacher/'):
            continue
        result = evidence(record, inventory.get(ident), None if ident in inventory else card_text(record))
        if not result:
            continue
        base, code, reason = result
        decisions.append(dict(id=ident, revision=record['revision'], decision='confirmed-conversion',
                              status='confirmed-conversion', reason_code=code, parent=base,
                              reason=reason + ' This resolves distribution identity only. Parent acceptance is separate.',
                              source=record['card_url'], decided_by=VERSION, reviewed_at=now()))
        counts[code] += 1
        if sum(counts.values()) % 500 == 0:
            write(PATH, decisions)
    if counts:
        write(PATH, decisions)
    print(dict(counts))


if __name__ == '__main__':
    run()
