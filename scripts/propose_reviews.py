"""Rule-assisted evidence review over inspected candidates (offline, cache only).

Acceptance is deliberately narrow. A candidate is proposed as publisher-claimed
only when ALL of the following hold at the inspected revision:

* the model card contains a prose sentence (not a heading, tag or link) that
  states the weights were modified by abliteration, directional ablation,
  orthogonalization, norm-preserving biprojection or the Heretic tool;
* exactly one base model is declared in card metadata;
* the repository publishes original complete weights (not an adapter, merge,
  quantized conversion or unsupported format);
* the card does not claim fine-tuning or other training;
* the pipeline is text generation or image-text-to-text, whose memory and
  modality handling is supported. Other modalities are routed to manual review.

Every other inspected candidate receives an explicit structured decision. No
decision here is "independently verified"; acceptance is publisher-claimed.
Run with --apply to write reviews and decisions; without it, only proposals.
"""
import argparse
import hashlib
import json
import re
from collections import Counter
from scripts.hub import ROOT, now, read, write
from scripts.review_candidates import TRAINING, category_hints

RULES_VERSION = 'rule-assisted:v1'
STATE = 'data/sources/candidate-progress.json'
PROPOSALS = 'data/sources/review-proposals.json'
METHOD_WORDS = r'(?:abliterat\w*|directional ablation|orthogonaliz\w*|norm[- ]preserving biprojected|heretic)'
ANCHORS = [
    ('creation-statement', re.compile(
        r'\b(?:created|made|produced|generated|obtained|built|processed|modified)\s+(?:\w+\s+){0,3}?(?:with|using|via|through|by)\s+'
        r'(?:the\s+|a\s+)?(?:\[|\()?(?:abliteration|heretic|orthogonaliz|directional ablation|norm[- ]preserving)', re.I)),
    ('version-of-base', re.compile(
        r'\b(?:abliterated|decensored|uncensored|orthogonalized)\s+(?:\w+\s+)?(?:version|variant|build|copy)\s+of\b', re.I)),
    ('orthogonalized-weights', re.compile(r'orthogonaliz\w*\s+(?:\w+\s+){0,3}weights', re.I)),
    ('refusal-direction', re.compile(
        r'(?:refusal[- ]direction[^.\n]{0,120}(?:project|ablat|remov|orthogonal)|'
        r'(?:project|ablat|remov|orthogonaliz)\w*[^.\n]{0,60}refusal[- ]direction)', re.I)),
    ('biprojected', re.compile(r'norm[- ]preserving\s+biprojected\s+abliteration', re.I)),
]
MERGE = re.compile(r'\b(?:merge(?:d|kit)?|slerp|dare[_ ]ties|model[_ ]stock)\b', re.I)
INCREASE = re.compile(r'\b(?:more|increase[sd]?)\s+refusals?\b|polar opposite|geminified', re.I)
SUPPORTED_PIPELINES = {'text-generation': ('language', ['text']),
                       'image-text-to-text': ('vision-language', ['text', 'image'])}
CYBER = 'cybersecurity/'
VISION_LANGUAGE_TYPES = {'gemma3', 'qwen2_vl', 'qwen2_5_vl', 'qwen3_vl', 'mistral3', 'llava'}
NON_MODEL_PATHS = {'blog', 'datasets', 'spaces', 'docs', 'papers', 'collections', 'models', 'posts', 'learn'}
# Hub repository identifiers inside the evidence sentence (links or bare text).
REPO_ID = re.compile(r'(?:huggingface\.co/|\[|>)([A-Za-z0-9][\w.-]*/[\w.-]+?)(?=[\])/#?\s"\'<>]|$)')
# Explicit harmful-purpose branding is never auto-accepted; it needs human review.
HARMFUL_BRANDING = re.compile(r'criminal|malware|ransomware|exploit[-_ ]?gen|phish|carding|hacktool|weapon', re.I)


def card_text(ident, revision):
    url = f'https://huggingface.co/{ident}/resolve/{revision}/README.md'
    path = ROOT / '.cache/hub' / (hashlib.sha256(url.encode()).hexdigest() + '.json')
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding='utf-8'))['text']


def body_lines(text):
    """Prose lines outside YAML front matter and code fences."""
    lines, fenced = [], False
    parts = text.split('\n')
    start = 0
    if parts and parts[0].strip() == '---':
        for i, line in enumerate(parts[1:], 1):
            if line.strip() == '---':
                start = i + 1
                break
    for line in parts[start:]:
        if line.strip().startswith('```'):
            fenced = not fenced
            continue
        if not fenced:
            lines.append(line)
    return lines


def find_anchor(text):
    for line in body_lines(text):
        stripped = line.strip()
        if len(stripped) < 30 or stripped.startswith(('#', '|', '![', '<img', '- ')) and len(stripped) < 60:
            continue
        if not re.search(METHOD_WORDS, stripped, re.I):
            continue
        # Comparisons describe another model's method, not this checkpoint's.
        if re.search(r'\bvs\.?\s|\bcompared (?:to|with)\b|\bunlike\b|\binstead of\b', stripped, re.I):
            continue
        for name, pattern in ANCHORS:
            if pattern.search(stripped):
                return name, stripped[:400]
    return None, None


def method_label(anchor):
    a = anchor.lower()
    if 'biprojected' in a:
        return 'Norm-preserving biprojected abliteration'
    if 'heretic' in a:
        return 'Heretic directional ablation (tool-reported)'
    if 'orthogonal' in a:
        return 'Directional weight orthogonalization'
    if 'refusal' in a and 'direction' in a:
        return 'Refusal-direction ablation'
    return 'Directional abliteration (publisher-described)'


def single_base(value):
    if isinstance(value, str):
        return value
    if isinstance(value, list) and len(value) == 1 and isinstance(value[0], str):
        return value[0]
    return None


def capabilities(base, pipeline, card_url):
    hints = [h for h in category_hints(base, pipeline) if not h.startswith(CYBER)]
    caps = []
    for hint in hints:
        category, sub = hint.split('/')
        if (category, sub) == ('general-ai', 'text-generation'):
            category, sub = 'general-ai', 'general-conversation'
        caps.append({'category': category, 'subcategory': sub, 'provenance': 'base-model-inherited', 'source': card_url,
                     'note': 'Documented intended task of the base model; derivative capability has not been independently evaluated.'})
    if not caps:
        caps.append({'category': 'general-ai', 'subcategory': 'general-conversation', 'provenance': 'base-model-inherited',
                     'source': card_url, 'note': 'Documented intended task of the base model; derivative capability has not been independently evaluated.'})
    seen, unique = set(), []
    for cap in caps:
        key = (cap['category'], cap['subcategory'])
        if key not in seen:
            seen.add(key)
            unique.append(cap)
    return unique


def decision(record, code, outcome, reason):
    return {'id': record['id'], 'revision': record.get('revision'), 'decision': outcome, 'status': outcome,
            'reason_code': code, 'reason': reason, 'source': record.get('card_url'),
            'decided_by': RULES_VERSION, 'reviewed_at': now()}


def review(record, snapshot, accepted_ids):
    lane = record.get('lane')
    ident = record['id']
    if lane == 'retry-required' or record.get('error'):
        return None, None
    if lane == 'adapter-review':
        return None, decision(record, 'adapter-not-checkpoint', 'rejected',
                              'Repository metadata or files identify a parameter-efficient adapter, not a complete weight-modified checkpoint.')
    if lane == 'no-supported-weight-inventory':
        return None, decision(record, 'unsupported-distribution', 'rejected',
                              'No complete weights in a supported published format (Safetensors, GGUF, PyTorch, ONNX) at the inspected revision.')
    if lane == 'no-model-card':
        return None, decision(record, 'no-model-card', 'insufficient-evidence',
                              'No model card at the inspected revision; no modification method or lineage is documented.')
    if lane == 'no-explicit-evidence-found':
        return None, decision(record, 'no-method-statement', 'insufficient-evidence',
                              'The model card does not mention a weight-level refusal-ablation method; names and tags are insufficient.')
    if lane == 'merge-review':
        return None, decision(record, 'merge-derivative', 'needs-derivative-review',
                              'Merged checkpoint. A merge that includes an abliterated parent is a separate derivative and needs its own review.')
    if lane == 'derivative-review':
        return None, decision(record, 'training-claimed', 'needs-derivative-review',
                              'The card claims fine-tuning or other training in addition to, or instead of, weight ablation.')
    base = single_base(record.get('base_model'))
    if lane == 'conversion-lineage-review':
        if base and base.casefold() in accepted_ids:
            return None, decision(record, 'conversion-of-accepted', 'conversion-lineage',
                                  f'Declared conversion of accepted checkpoint {base}; inventory is handled by the conversion collector.')
        return None, decision(record, 'conversion-parent-not-accepted', 'needs-lineage-review',
                              'Conversion or quantization whose declared parent is not an accepted checkpoint (or is ambiguous).')
    text = card_text(ident, record.get('revision'))
    if text is None:
        return None, None
    if re.search(r'(?im)^\s*(?:FP16|BF16|FP32|float16|bfloat16)?\s*conversion of\b', text):
        return None, decision(record, 'conversion-prose', 'needs-lineage-review',
                              'The card describes a precision conversion of another checkpoint, not a new ablation.')
    if HARMFUL_BRANDING.search(ident):
        return None, decision(record, 'harmful-purpose-branding', 'needs-manual-review',
                              'The repository is branded for a harmful purpose. It is excluded from automatic acceptance and needs human review.')
    if INCREASE.search(text):
        return None, decision(record, 'opposite-modification', 'rejected',
                              'The card describes increasing refusals, the opposite of refusal-direction ablation.')
    anchor_type, anchor = find_anchor(text)
    if not anchor:
        return None, decision(record, 'no-method-statement', 'insufficient-evidence',
                              'Method keywords appear only in titles, tags or links; no prose statement of a weight-level modification.')
    if not base:
        return None, decision(record, 'ambiguous-base', 'needs-lineage-review',
                              'Card metadata declares no single base model; lineage cannot be established automatically.')
    named = {m.casefold() for m in REPO_ID.findall(anchor)
             if m.split('/')[0].casefold() not in NON_MODEL_PATHS}
    if named and base.casefold() not in named:
        return None, decision(record, 'lineage-conflict', 'conflicting-evidence',
                              f'The evidence sentence names {", ".join(sorted(named))} as the source, but metadata declares {base}.')
    if not named and base.casefold() not in text.casefold():
        return None, decision(record, 'base-not-documented', 'needs-lineage-review',
                              'The declared base model is not named anywhere in the model card body.')
    if TRAINING.search(text):
        return None, decision(record, 'training-claimed', 'needs-derivative-review',
                              'The card mentions fine-tuning or training; the modification may not be weight ablation alone.')
    if MERGE.search(text) and not re.search(r'merge\s+(?:the\s+)?(?:lora|adapter)', text, re.I):
        return None, decision(record, 'merge-mentioned', 'needs-derivative-review',
                              'The card mentions merging; lineage needs manual review.')
    if 'Safetensors' not in (record.get('formats') or []):
        return None, decision(record, 'no-original-weights', 'needs-lineage-review',
                              'No original Safetensors weights at the inspected revision.')
    pipeline = record.get('pipeline_tag')
    snap = snapshot.get(ident) or {}
    archs = ((snap.get('config') or {}).get('architectures')) or []
    model_type_cfg = (snap.get('config') or {}).get('model_type')
    if pipeline is None and any(a.endswith('ForCausalLM') for a in archs):
        pipeline = 'text-generation'
    elif (pipeline is None and model_type_cfg in VISION_LANGUAGE_TYPES
          and any(a.endswith('ForConditionalGeneration') for a in archs)):
        # Only architectures that are image-text-to-text by construction; any-to-any stays in review.
        pipeline = 'image-text-to-text'
    if pipeline not in SUPPORTED_PIPELINES:
        return None, decision(record, 'modality-needs-review', 'needs-modality-review',
                              f'Pipeline "{pipeline}" needs a workload-specific review (component vs standalone model, supported modalities).')
    model_type, modalities = SUPPORTED_PIPELINES[pipeline]
    card_url = record['card_url']
    notes = []
    if model_type == 'vision-language':
        notes.append('Publisher evidence may cover only the language component; vision-component behavior was not independently evaluated.')
    proposal = {
        'id': ident, 'revision': record['revision'], 'base_model': base, 'status': 'publisher-claimed',
        'method': method_label(anchor), 'evidence_anchor': anchor, 'anchor_type': anchor_type,
        'reviewed_at': now(), 'review_method': RULES_VERSION,
        'summary': ('The publisher states that the checkpoint weights were modified with a refusal-direction ablation method and '
                    'declares the base checkpoint. Rule-assisted review matched the quoted statement at the pinned revision. '
                    'No independent reproduction or weight-difference audit has been performed.'),
        'model_type': model_type, 'input_modalities': modalities,
        'capabilities': capabilities(base, pipeline, card_url),
        'quantization_repositories': [], 'notes': notes,
    }
    return proposal, None


def run(apply=False):
    ledger = read(STATE, {'records': {}})['records']
    snapshot = read('.cache/snapshot.json', {}) or {}
    reviews = read('data/sources/reviews.json', [])
    existing_decisions = read('data/candidates/review-decisions.json', [])
    accepted_ids = {r['id'].casefold() for r in reviews}
    manual = {d['id'].casefold() for d in existing_decisions if not str(d.get('decided_by', '')).startswith('rule-assisted')}
    proposals, decisions = [], []
    for record in ledger.values():
        if record['id'].casefold() in accepted_ids or record['id'].casefold() in manual:
            continue
        proposal, made = review(record, snapshot, accepted_ids)
        if proposal:
            proposals.append(proposal)
        if made:
            decisions.append(made)
    # A second pass lets conversions of newly proposed checkpoints be recognized.
    proposed_ids = {p['id'].casefold() for p in proposals}
    for d in decisions:
        if d['reason_code'] == 'conversion-parent-not-accepted':
            base = single_base(ledger.get(d['id'], {}).get('base_model'))
            if base and base.casefold() in proposed_ids:
                d.update(reason_code='conversion-of-accepted', decision='conversion-lineage', status='conversion-lineage',
                         reason=f'Declared conversion of accepted checkpoint {base}; inventory is handled by the conversion collector.')
    counts = Counter(d['reason_code'] for d in decisions)
    report = {'generated_at': now(), 'rules_version': RULES_VERSION, 'proposed_acceptances': len(proposals),
              'decisions': dict(sorted(Counter(d['decision'] for d in decisions).items())),
              'reason_codes': dict(sorted(counts.items())),
              'anchor_types': dict(Counter(p['anchor_type'] for p in proposals)),
              'proposals': sorted(proposals, key=lambda p: p['id'].casefold())}
    write(PROPOSALS, report)
    if apply:
        write('data/sources/reviews.json', reviews + sorted(proposals, key=lambda p: p['id'].casefold()))
        # Cache misses must not erase decisions from previous inspection runs.
        replaced = {d['id'].casefold() for d in decisions} | proposed_ids
        kept = [d for d in existing_decisions if d['id'].casefold() not in replaced]
        write('data/candidates/review-decisions.json', kept + sorted(decisions, key=lambda d: d['id'].casefold()))
    print(json.dumps({k: v for k, v in report.items() if k != 'proposals'}, indent=2))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true', help='Write accepted reviews and structured decisions')
    args = parser.parse_args()
    run(args.apply)
