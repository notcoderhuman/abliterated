"""Generate a private offline evidence desk or validate exported proposals."""
import argparse
import base64
import html
from collections import defaultdict
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re

from scripts.duplicates import weight_key
from scripts.hub import ROOT, read
from scripts.progress import FINAL

ACTIONS = {
    'original': 'Accept qualifying original', 'conversion': 'Confirm conversion',
    'mirror': 'Confirm mirror', 'adapter': 'Identify adapter',
    'auxiliary': 'Identify auxiliary component', 'reject': 'Reject',
    'defer': 'Defer', 'request': 'Request additional evidence',
    'restricted': 'Mark access restricted',
}
SAFE = {'defer', 'request'}
REPO = re.compile(r'[\w.-]+/[\w.-]+')
PIN = re.compile(r'[0-9a-f]{40}')
VERSION = 'forge.review.v1'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def duplicate_groups(variants):
    groups = defaultdict(list)
    for variant in variants:
        key = weight_key(variant)
        if key:
            groups[key].append({k: variant[k] for k in ('id', 'repository', 'revision')})
    return [dict(hashes=list(key), members=members)
            for key, members in groups.items() if len(members) > 1]


def snapshot():
    accepted = {m['id'].casefold(): m['revision'] for m in read('data/models/catalogue.json')}
    latest = {d['id'].casefold(): d for d in read('data/candidates/review-decisions.json')}
    records = {k.casefold(): v for k, v in
               read('data/sources/candidate-progress.json')['records'].items()}
    lineage = read('data/sources/lineage-index.json')
    manifests = read('data/sources/manifest-review.json')
    references = read('data/sources/review-priorities.json')['references']
    groups = duplicate_groups(read('data/quantizations/variants.json'))
    by_repo = defaultdict(set)
    for i, group in enumerate(groups):
        for member in group['members']:
            by_repo[member['repository'].casefold()].add(i)
    items = []
    queue = {x['id'].casefold(): x for x in read('data/candidates/queue.json')}
    for key, candidate in queue.items():
        if key in accepted:
            continue
        prior = latest.get(key, {})
        outcome = prior.get('decision') or prior.get('status') or 'unclassified'
        if outcome in FINAL and outcome not in ('conflicting-evidence', 'insufficient-evidence'):
            continue
        record = records.get(key, {})
        ident = record.get('id', candidate['id'])
        pin = record.get('revision')
        error = record.get('error') or ''
        restricted = error.startswith(('HTTP Error 401:', 'HTTP Error 403:'))
        if not PIN.fullmatch(pin or '') or error or record.get('lane') == 'retry-required':
            pin = None
        source = 'https://huggingface.co/' + ident
        if pin:
            source += '/blob/' + pin + '/README.md'
        fields = ('architecture', 'model_type', 'license', 'parameter_count', 'base_model',
                  'base_model_relation', 'weight_files', 'formats', 'lane', 'evidence_signals',
                  'training_claim', 'inspected_at', 'attempted_at', 'error')
        item = {field: record.get(field) for field in fields}
        item.update(id=ident, revision=pin, source=source, restricted=restricted,
                    pending=outcome not in FINAL, classification=outcome,
                    previous=prior, lineage=lineage.get(ident), manifest=manifests.get(ident),
                    references=references.get(ident, {}).get('sources', []),
                    duplicates=sorted(by_repo[key]))
        parents = item['base_model'] or []
        parents = list(parents) if isinstance(parents, list) else [parents]
        for attempt in (prior, item['lineage'], item['manifest']):
            if attempt and attempt.get('parent'):
                parents.append(attempt['parent'])
        item['parents'] = []
        for parent in dict.fromkeys(parents):
            if not isinstance(parent, str) or not REPO.fullmatch(parent):
                continue
            match = parent.casefold()
            parent_pin = accepted.get(match) or records.get(match, {}).get('revision')
            item['parents'].append(dict(id=parent, accepted=match in accepted,
                                        revision=parent_pin if PIN.fullmatch(parent_pin or '') else None))
        # Reference group content rather than transient positions in the duplicate table.
        receipt = {k: v for k, v in item.items() if k != 'duplicates'}
        item['receipt'] = digest([receipt, [groups[i] for i in item['duplicates']]])
        items.append(item)
    return dict(schema=VERSION, actions=ACTIONS, items=items, groups=groups)


def validate_batch(batch, data):
    if not isinstance(batch, dict) or set(batch) != {'schema', 'decisions'} or batch['schema'] != VERSION:
        raise ValueError('Invalid review schema')
    rows = batch['decisions']
    if not isinstance(rows, list) or not rows:
        raise ValueError('Empty or invalid review batch')
    current = {row['id']: row for row in data['items']}
    seen = set()
    provenance = ('id', 'revision', 'receipt', 'source')
    fields = set(provenance) | {'action', 'parent', 'reviewer', 'reviewed_at', 'confidence', 'evidence', 'notes'}
    for row in rows:
        if not isinstance(row, dict) or set(row) != fields or any(
                not isinstance(row[k], str) for k in fields - {'revision'}):
            raise ValueError('Invalid decision fields')
        ident = row['id']
        item = current.get(ident)
        if ident in seen or not item or any(row[k] != item[k] for k in provenance):
            raise ValueError(f'{ident}: duplicate, unknown or stale evidence')
        seen.add(ident)
        action = row['action']
        if action not in ACTIONS or row['confidence'] not in ('low', 'medium', 'high'):
            raise ValueError(f'{ident}: invalid action or confidence')
        if not all(row[k].strip() for k in ('reviewer', 'notes', 'evidence')):
            raise ValueError(f'{ident}: reviewer, evidence and notes required')
        if datetime.fromisoformat(row['reviewed_at'].replace('Z', '+00:00')).tzinfo is None:
            raise ValueError(f'{ident}: timestamp requires timezone')
        if action == 'restricted' and not item['restricted']:
            raise ValueError(f'{ident}: no access restriction receipt')
        if action not in SAFE | {'restricted'} and not item['revision']:
            raise ValueError(f'{ident}: missing revision')
        parent = row['parent']
        if parent and (not REPO.fullmatch(parent) or parent.casefold() == ident.casefold()
                       or any(part in ('.', '..') for part in parent.split('/'))):
            raise ValueError(f'{ident}: invalid parent')
        if action in ('original', 'conversion', 'mirror'):
            if not parent or not item['weight_files'] or row['confidence'] != 'high':
                raise ValueError(f'{ident}: require parent, weights and high confidence')
            if action == 'mirror' and not any(
                    any(m['repository'] == ident and m['revision'] == item['revision'] for m in group['members'])
                    and any(m['repository'] == parent for m in group['members'])
                    for group in (data['groups'][i] for i in item['duplicates'])):
                raise ValueError(f'{ident}: no shared complete payload group at this revision')
    return len(rows)


def build():
    folder = ROOT / 'tools/review'
    page = (folder / 'index.html').read_text(encoding='utf8')
    for token, path in [('STYLE', folder / 'style.css'), ('SCRIPT', folder / 'review.js'),
                        ('LOGO', ROOT / 'assets/abliterated-forge.svg')]:
        page = page.replace('<!--' + token + '-->', path.read_text(encoding='utf8'))
    # Keep fonts embedded so file:// use needs neither a server nor remote assets.
    fonts = ROOT / 'public/fonts'
    css = (ROOT / 'src/app/fonts.css').read_text(encoding='utf8')
    def embed(match):
        payload = base64.b64encode((fonts / match[1]).read_bytes()).decode()
        return 'url(data:font/woff2;base64,' + payload + ')'
    css = re.sub(r'url\(/fonts/([\w-]+\.woff2)\)', embed, css)
    licenses = ''.join('<pre>' + html.escape(p.read_text(encoding='utf8')) + '</pre>'
                       for p in sorted(fonts.glob('*-OFL.txt')))
    page = page.replace('<!--FONTS-->', css).replace('<!--LICENSES-->', licenses)
    data = json.dumps(snapshot(), separators=(',', ':')).replace('<', r'\u003c')
    target = ROOT / '.cache/review/index.html'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page.replace('<!--DATA-->', data), encoding='utf8')
    print(target.as_uri())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', type=Path, help='Validate proposals against current receipts and catalogue')
    args = parser.parse_args()
    if args.check:
        try:
            count = validate_batch(json.loads(args.check.read_text(encoding='utf8')), snapshot())
        except ValueError as exc:
            parser.error(str(exc))
        from scripts.validate import main
        main()
        print(f'{count} proposal(s) validated. No decisions applied.')
    else:
        build()
