"""Resumable source inspection. Evidence signals never automatically accept a model."""
import argparse
import hashlib
import json
import re
import time
from collections import Counter
from scripts.hub import Hub, now, read, write

STATE = 'data/sources/candidate-progress.json'


def summarize(queue, records, reviews):
    candidates = {candidate['id'].casefold() for candidate in queue}
    successful = {key.casefold() for key, value in records.items() if not value.get('error')}
    accepted = {review['id'].casefold() for review in reviews}
    return {'discovered': len(candidates),
            'source_inspected': len(candidates & successful),
            'accepted': len(accepted),
            'remaining_source_inspection': len(candidates - successful - accepted),
            'lanes': dict(Counter(record['lane'] for record in records.values())),
            'note': 'Source inspection is not acceptance. All signals require evidence review.'}


def fingerprint(candidate):
    observed = {key: candidate.get(key) for key in ('id', 'last_modified', 'tags', 'pipeline_tag')}
    return hashlib.sha256(json.dumps(observed, sort_keys=True).encode()).hexdigest()


def inspect(candidate, hub):
    ident = candidate['id']
    info = hub.json(f'https://huggingface.co/api/models/{ident}?blobs=true')
    revision = info['sha']
    card = hub.get(f'https://huggingface.co/{ident}/resolve/{revision}/README.md')
    tags = set(info.get('tags', []))
    files = info.get('siblings', [])
    text = card['text']
    signals = [line.strip()[:400] for line in text.splitlines()
               if re.search(r'orthogonaliz|abliterat|directional ablat|heretic', line, re.I)]
    weights = [f for f in files if f['rfilename'].endswith(('.safetensors', '.gguf', '.bin'))]
    adapter = bool(tags & {'peft', 'lora'}) or any('adapter_model' in f['rfilename'] for f in files)
    conversion = 'gguf' in tags or any(f['rfilename'].endswith('.gguf') for f in files)
    lane = 'needs-evidence-review' if signals else 'no-explicit-evidence-found'
    if adapter: lane = 'adapter-review'
    elif conversion: lane = 'conversion-lineage-review'
    elif not weights: lane = 'no-supported-weight-inventory'
    record = {'id': ident, 'revision': revision, 'fingerprint': fingerprint(candidate),
              'inspected_at': now(), 'status': 'unverified', 'lane': lane,
              'card_url': f'https://huggingface.co/{ident}/blob/{revision}/README.md',
              'base_model': (info.get('cardData') or {}).get('base_model'),
              'pipeline_tag': info.get('pipeline_tag'), 'evidence_signals': signals[:6],
              'evidence_signal_count': len(signals),
              'weight_files': len(weights), 'error': None}
    return record


def process(publishers=None, seconds=None, hub=None):
    hub = hub or Hub()
    ledger = read(STATE, {'records': {}})
    records = ledger['records']
    queue = read('data/candidates/queue.json', [])
    reviews = read('data/sources/reviews.json', [])
    accepted = {review['id'].casefold() for review in reviews}
    start = time.monotonic()
    for candidate in queue:
        ident = candidate['id']
        if publishers and ident.split('/')[0] not in publishers:
            continue
        if ident.casefold() in accepted:
            continue
        previous = records.get(ident, {})
        if previous.get('fingerprint') == fingerprint(candidate) and not previous.get('error'):
            continue
        if seconds is not None and time.monotonic() - start >= seconds:
            break
        try:
            records[ident] = inspect(candidate, hub)
            print(ident, records[ident]['lane'], flush=True)
        except Exception as error:
            records[ident] = {**previous, 'id': ident, 'status': 'unverified',
                             'lane': 'retry-required', 'error': str(error), 'attempted_at': now()}
            print(ident, 'retry-required', flush=True)
        ledger.update(updated_at=now(), records=records,
                      summary=summarize(queue, records, reviews))
        write(STATE, ledger)
    ledger['summary'] = summarize(queue, records, reviews)
    write(STATE, ledger)
    print(json.dumps(ledger['summary'], indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--publisher', action='append', help='Process a complete publisher inventory; repeatable')
    parser.add_argument('--seconds', type=float, help='Time budget for scheduled runs; next run resumes. No model-count cap.')
    args = parser.parse_args()
    process(args.publisher, args.seconds)
