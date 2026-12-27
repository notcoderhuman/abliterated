"""Resumable source inspection. Evidence signals never automatically accept a model.

Metadata comes from the bulk discovery snapshot (one API request per 500
candidates). Each candidate then needs only its revision-pinned model card,
fetched from the resolver bucket with bounded concurrency and shared pacing.
Unchanged candidates (same revision, tags and modification time) are skipped.
"""
import argparse
import hashlib
import json
import re
import time
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from urllib.error import HTTPError
from scripts.hub import Hub, now, read, write

STATE = 'data/sources/candidate-progress.json'
SNAPSHOT = '.cache/snapshot.json'

SIGNAL = re.compile(r'orthogonaliz|abliterat|directional ablat|heretic|refusal[ -]direction|'
                    r'norm[- ]preserving|biprojected|refusal[- ]ablat', re.I)
# A weight-level claim links the method to weights, directions or the refusal mechanism.
STRONG = re.compile(r'(?:orthogonaliz\w*|abliterat\w*|ablat\w*|biprojected)[^\n]{0,200}?'
                    r'(?:weights?|direction|refusal|layers?|tensor)|'
                    r'(?:weights?|direction)[^\n]{0,80}?(?:orthogonaliz|abliterat)', re.I)
TRAINING = re.compile(r'\b(?:fine[- ]?tun(?:e|ed|ing)|SFT|DPO|ORPO|GRPO|LoRA\s+(?:trained|fine)|'
                      r'trained\s+(?:on|with)|continued\s+pre[- ]?training)\b', re.I)
CONVERSION_TAGS = {'gguf', 'mlx', 'exl2', 'exl3', 'awq', 'gptq', 'bnb', '4-bit', '8-bit', 'onnx', 'openvino', 'llamafile'}
WEIGHT_EXT = ('.safetensors', '.gguf', '.bin', '.onnx', '.pt', '.pth', '.npz')

# Pipeline tags map to taxonomy hints. Hints are review leads, never accepted capabilities.
PIPELINE_HINTS = {
    'text-generation': ('general-ai', 'text-generation'),
    'image-text-to-text': ('image-ai', 'image-understanding'),
    'visual-question-answering': ('image-ai', 'image-understanding'),
    'image-to-text': ('image-ai', 'image-captioning'),
    'text-to-image': ('image-ai', 'text-to-image'),
    'image-text-to-image': ('image-ai', 'image-editing'),
    'image-to-image': ('image-ai', 'image-to-image'),
    'text-to-video': ('video-ai', 'text-to-video'),
    'image-text-to-video': ('video-ai', 'image-to-video'),
    'image-to-video': ('video-ai', 'image-to-video'),
    'video-text-to-text': ('video-ai', 'video-understanding'),
    'automatic-speech-recognition': ('audio-ai', 'speech-to-text'),
    'text-to-speech': ('audio-ai', 'text-to-speech'),
    'text-to-audio': ('audio-ai', 'audio-generation'),
    'audio-text-to-text': ('audio-ai', 'audio-understanding'),
    'any-to-any': ('other-ai-tasks', 'multimodal-understanding'),
    'feature-extraction': ('other-ai-tasks', 'embeddings'),
    'sentence-similarity': ('other-ai-tasks', 'semantic-search'),
    'text-ranking': ('other-ai-tasks', 'reranking'),
    'text-classification': ('other-ai-tasks', 'classification'),
}
NAME_HINTS = [
    # Word-start anchor so "encoder" is not mistaken for "coder".
    (re.compile(r'(?<![a-z])cod(?:er|e|estral|ing)|devstral|starcoder', re.I), ('coding', 'code-generation')),
    (re.compile(r'math|mathstral|numina', re.I), ('reasoning', 'mathematical-reasoning')),
    (re.compile(r'(?<![a-z])r1(?![a-z0-9])|reason|thinking|qwq|magistral', re.I), ('reasoning', 'general-reasoning')),
    (re.compile(r'(?<![a-z])vl(?![a-z])|vision|llava|pixtral', re.I), ('image-ai', 'image-understanding')),
    (re.compile(r'agent|function[- ]?call|tool[- ]?(?:use|call)', re.I), ('agentic-ai', 'tool-calling')),
    (re.compile(r'(?<![a-z])sec(?:urity)?(?![a-z])|cyber|pentest', re.I), ('cybersecurity', 'defensive-cybersecurity')),
    (re.compile(r'embed', re.I), ('other-ai-tasks', 'embeddings')),
    (re.compile(r'whisper|(?<![a-z])asr(?![a-z])', re.I), ('audio-ai', 'speech-to-text')),
    (re.compile(r'(?<![a-z])tts(?![a-z])', re.I), ('audio-ai', 'text-to-speech')),
    (re.compile(r'text[-_]?encoder|(?<![a-z])te(?![a-z])|clip[-_]?l|t5xxl|umt5', re.I), ('other-ai-tasks', 'pipeline-component')),
]


def category_hints(ident, pipeline_tag):
    hints = []
    if pipeline_tag in PIPELINE_HINTS:
        hints.append(PIPELINE_HINTS[pipeline_tag])
    name = ident.split('/')[-1]
    hints += [hint for pattern, hint in NAME_HINTS if pattern.search(name)]
    unique = []
    for hint in hints:
        if hint not in unique:
            unique.append(hint)
    return ['/'.join(h) for h in unique]


def summarize(queue, records, reviews):
    candidates = {candidate['id'].casefold() for candidate in queue}
    successful = {key.casefold() for key, value in records.items() if not value.get('error')}
    accepted = {review['id'].casefold() for review in reviews}
    return {'discovered': len(candidates),
            'source_inspected': len(candidates & successful),
            'accepted': len(accepted),
            'remaining_source_inspection': len(candidates - successful - accepted),
            'lanes': dict(sorted(Counter(record['lane'] for record in records.values()).items())),
            'note': 'Source inspection is not acceptance. All signals require evidence review.'}


def fingerprint(candidate):
    observed = {key: candidate.get(key) for key in ('id', 'last_modified', 'tags', 'pipeline_tag', 'revision')}
    return hashlib.sha256(json.dumps(observed, sort_keys=True).encode()).hexdigest()


def as_list(value):
    if value is None:
        return []
    return [value] if isinstance(value, str) else [v for v in value if isinstance(v, str)]


def formats(files, tags):
    found = set()
    for name in files:
        lower = name.lower()
        if lower.endswith('.gguf'):
            found.add('GGUF')
        elif lower.endswith('.safetensors'):
            found.add('Safetensors')
        elif lower.endswith('.onnx'):
            found.add('ONNX')
        elif re.fullmatch(r'(?:.*/)?pytorch_model(?:-\d{5}-of-\d{5})?\.bin', lower):
            found.add('PyTorch')
    for tag, label in (('mlx', 'MLX'), ('exl2', 'EXL2'), ('exl3', 'EXL3'), ('awq', 'AWQ'), ('gptq', 'GPTQ'), ('openvino', 'OpenVINO')):
        if tag in tags:
            found.add(label)
    return sorted(found)


def classify(files, tags, relation, text, signals):
    weights = [f for f in files if f.lower().endswith(WEIGHT_EXT)]
    if relation == 'adapter' or {'peft', 'lora'} & tags or any('adapter_model' in f for f in files):
        return 'adapter-review'
    if relation == 'merge' or {'merge', 'mergekit'} & tags:
        return 'merge-review'
    if relation == 'quantized' or CONVERSION_TAGS & tags or any(f.lower().endswith('.gguf') for f in files):
        return 'conversion-lineage-review'
    if not weights:
        return 'no-supported-weight-inventory'
    strong = any(STRONG.search(line) for line in signals)
    if strong and (relation == 'finetune' and TRAINING.search(text)):
        return 'derivative-review'
    if strong:
        return 'needs-evidence-review'
    if signals:
        return 'weak-signal-review'
    return 'no-explicit-evidence-found'


def inspect(candidate, hub, snap=None, *, pinned=False):
    ident = candidate['id']
    if snap and snap.get('sha'):
        info = {'id': snap['id'], 'sha': snap['sha'], 'tags': snap.get('tags', []),
                'siblings': [{'rfilename': f} for f in snap.get('files', [])],
                'cardData': snap.get('card', {}), 'pipeline_tag': snap.get('pipeline_tag'),
                'config': snap.get('config') or {}, 'safetensors': snap.get('safetensors'), 'gguf': snap.get('gguf')}
    else:
        suffix = '/revision/' + candidate['revision'] if pinned else ''
        info = hub.json(f'https://huggingface.co/api/models/{ident}{suffix}?blobs=true')
        if pinned and (info['sha'] != candidate['revision'] or info['id'].casefold() != ident.casefold()):
            raise ValueError('Pinned identity changed')
    ident = info.get('id', ident)
    revision = info['sha']
    tags = set(info.get('tags', []))
    files = [f['rfilename'] for f in info.get('siblings', [])]
    card_data = info.get('cardData') or {}
    relation = card_data.get('base_model_relation')
    try:
        text = hub.get(f'https://huggingface.co/{ident}/resolve/{revision}/README.md')['text']
        has_card = True
    except HTTPError as exc:
        if exc.code != 404:
            raise
        text, has_card = '', False
    signals = [line.strip()[:240] for line in text.splitlines() if SIGNAL.search(line)]
    lane = classify(files, tags, relation, text, signals) if has_card else 'no-model-card'
    config = info.get('config') or {}
    params = (info.get('safetensors') or {}).get('total') or (info.get('gguf') or {}).get('total')
    pipeline_tag = info.get('pipeline_tag')
    return {'id': ident, 'revision': revision, 'fingerprint': fingerprint(candidate),
            'inspected_at': now(), 'status': 'unverified', 'lane': lane,
            'card_url': f'https://huggingface.co/{ident}/blob/{revision}/README.md',
            'base_model': card_data.get('base_model'), 'base_model_relation': relation,
            'pipeline_tag': pipeline_tag,
            'architecture': (config.get('architectures') or [None])[0] if isinstance(config.get('architectures'), list) else None,
            'model_type': config.get('model_type') or (info.get('gguf') or {}).get('architecture'),
            'parameter_count': params, 'formats': formats(files, tags),
            'license': card_data.get('license'),
            'category_hints': category_hints(ident, pipeline_tag),
            'training_claim': bool(TRAINING.search(text)),
            'evidence_signals': signals[:3], 'evidence_signal_count': len(signals),
            'weight_files': sum(f.lower().endswith(WEIGHT_EXT) for f in files), 'error': None}


def priority(candidate, snap):
    """Credible lineage and original weights first; popularity breaks ties."""
    if not snap:
        # A fresh checkout has no bulk snapshot. Queue tags still distinguish
        # likely original weights from conversions, adapters and merges.
        tags = set(candidate.get('tags') or [])
        derived = bool(tags & (CONVERSION_TAGS | {'peft', 'lora', 'merge', 'mergekit'}))
        return (2 if derived else 1, -(candidate.get('downloads_30d') or 0))
    card = snap.get('card') or {}
    tags = set(snap.get('tags', []))
    original = card.get('base_model_relation') not in {'quantized', 'adapter', 'merge'} and not (CONVERSION_TAGS & tags)
    return (0 if original and card.get('base_model') else 1 if original else 2, -(snap.get('downloads_30d') or 0))


def process(publishers=None, seconds=None, hub=None, workers=1, save_every=30.0, limit=None):
    hub = hub or Hub()
    ledger = read(STATE, {'records': {}})
    records = ledger['records']
    queue = read('data/candidates/queue.json', [])
    reviews = read('data/sources/reviews.json', [])
    snapshot = read(SNAPSHOT, {}) or {}
    accepted = {review['id'].casefold() for review in reviews}
    pending = []
    for candidate in queue:
        ident = candidate['id']
        if publishers and ident.split('/')[0] not in publishers:
            continue
        if ident.casefold() in accepted:
            continue
        previous = records.get(ident, {})
        if str(previous.get('error', '')).startswith(('HTTP Error 401:', 'HTTP Error 403:')):
            continue
        if previous.get('fingerprint') == fingerprint(candidate) and not previous.get('error'):
            continue
        pending.append(candidate)
    pending.sort(key=lambda c: priority(c, snapshot.get(c['id'])))
    if limit is not None:
        pending = pending[:limit]
    start = last_save = time.monotonic()
    done = Counter()

    def save():
        ledger.update(updated_at=now(), records=records, summary=summarize(queue, records, reviews))
        write(STATE, ledger)

    def finish(candidate, result=None, error=None):
        ident = candidate['id']
        if error is None:
            records[ident] = result
            done[result['lane']] += 1
        else:
            records[ident] = {**records.get(ident, {}), 'id': ident, 'status': 'unverified',
                              'lane': 'retry-required', 'error': str(error), 'attempted_at': now()}
            done['retry-required'] += 1
        print(ident, records[ident]['lane'], flush=True)

    items = iter(pending)
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        running = {}
        while True:
            while len(running) < max(1, workers):
                if seconds is not None and time.monotonic() - start >= seconds:
                    break
                candidate = next(items, None)
                if candidate is None:
                    break
                snap = snapshot.get(candidate['id'])
                args = (candidate, hub, snap) if snap else (candidate, hub)
                running[pool.submit(inspect, *args)] = candidate
            if not running:
                break
            finished, _ = wait(running, return_when=FIRST_COMPLETED)
            for future in finished:
                candidate = running.pop(future)
                try:
                    finish(candidate, future.result())
                except Exception as error:
                    finish(candidate, error=error)
            if workers == 1 or time.monotonic() - last_save >= save_every:
                save()
                last_save = time.monotonic()
                total = sum(done.values())
                if workers > 1:
                    print(f'progress: {total}/{len(pending)} this run; {dict(done)}', flush=True)
    save()
    print(json.dumps(ledger['summary'], indent=2))
    return ledger['summary']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--publisher', action='append', help='Process a complete publisher inventory; repeatable')
    parser.add_argument('--seconds', type=float, help='Time budget for scheduled runs; next run resumes. No model-count cap.')
    parser.add_argument('--workers', type=int, default=8, help='Bounded concurrent card requests (shared rate limiter)')
    parser.add_argument('--limit', type=int, help='Inspect at most this many pending candidates')
    args = parser.parse_args()
    process(args.publisher, args.seconds, workers=args.workers, limit=args.limit)
