"""Index revision-specific conversion evidence. Never approve a parent checkpoint."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError, URLError
import re
from collections import Counter
from scripts.hub import Hub, now, read, write
from scripts.propose_reviews import single_base
from scripts.resolve_evidence import PATH, card_text
from scripts.review_candidates import TRAINING

INDEX = 'data/sources/lineage-index.json'
VERSION = 'publisher-sections:v2'
LINK = r'https://huggingface\.co/([\w.-]+/[\w.-]+)/?'
QUANTS = re.compile(r'(?im)^(?:static|weighted/imatrix) quants of ' + LINK + r'[ \t]*$')
ORIGINAL = re.compile(r'(?im)^- Original model: ' + LINK + r'[ \t]*$')


CONVERTED = re.compile(
    r'(?i)was\s+converted to (MLX|GGUF)(?: format)? from\s+\[`?([\w.-]+/[\w.-]+)`?\]\('
    + LINK + r'\)\s+using\s+`?(mlx-lm|mlx-vlm|llama\.cpp)\b'
)


DIRECT = re.compile(
    r'(?im)^(Quantized version of:|GGUF quantizations of|converted to MLX format from) '
    r'\[([\w.-]+/[\w.-]+)\]\(' + LINK + r'\)\.?[ \t]*$'
)


def classify(record, text):
    base = single_base(record.get('base_model'))
    result = dict(revision=record['revision'], parent=base, outcome='manual', confidence='insufficient',
                  reason='no-supported-declaration', source=record['card_url'])
    if record.get('lane') != 'conversion-lineage-review' or not record.get('weight_files'):
        return dict(result, reason='missing-conversion-inventory')
    formats = set(record.get('formats', []))
    if text and record['id'].startswith('RichardErkhov/') and formats in (
            {'Safetensors'}, {'AWQ', 'Safetensors'}):
        head, marker, inherited = text.replace('\r\n', '\n').partition('Original model description:')
        refs = ORIGINAL.findall(head)
        awq = 'AWQ' in formats
        suffix = 'AWQ' if awq else r'bnb (?:4|8)bits'
        # Only attribute a training signal to inherited prose when every line
        # before the boundary belongs to the fixed publisher template.
        lines = [line.strip() for line in head.splitlines() if line.strip()]
        if (marker and len(refs) == 1 and refs[0].casefold() != record['id'].casefold()
                and record.get('base_model_relation') in (None, 'quantized')
                and (not record.get('base_model') or base == refs[0])):
            owner, name = refs[0].split('/')
            if (len(lines) == 7 and lines[:4] == [
                    'Quantization made by Richard Erkhov.',
                    '[Github](https://github.com/RichardErkhov)',
                    '[Discord](https://discord.gg/pvy7H8DZMG)',
                    '[Request more models](https://github.com/RichardErkhov/quant_request)']
                    and re.fullmatch(re.escape(name) + ' - ' + suffix, lines[4])
                    and lines[5].rstrip('/') == '- Model creator: https://huggingface.co/' + owner
                    and lines[6].rstrip('/') == '- Original model: https://huggingface.co/' + refs[0]
                    and (not record.get('training_claim') or TRAINING.search(inherited))):
                return dict(result, parent=refs[0], outcome='confirmed-conversion',
                            confidence='explicit-publisher',
                            reason='publisher-awq-header' if awq else 'publisher-bnb-header')
    if text and formats == {'Safetensors'} and record['id'].startswith('RichardErkhov/'):
        head, marker, _ = text.replace('\r\n', '\n').partition('Original model description:')
        refs = ORIGINAL.findall(head)
        creators = re.findall(r'(?m)^- Model creator: https://huggingface[.]co/([\w.-]+)/?[ \t]*$', head)
        if (marker and head.startswith('Quantization made by Richard Erkhov.\n')
                and re.search(r'(?m)^.+ - bnb (?:4|8)bits[ \t]*$', head)
                and len(refs) == 1 and creators == [refs[0].split('/')[0]]
                and refs[0] != record['id'] and not record.get('training_claim')
                and not TRAINING.search(head) and not CONVERTED.search(head)
                and record.get('base_model_relation') in (None, 'quantized')
                and (not record.get('base_model') or base == refs[0])):
            return dict(result, parent=refs[0], outcome='confirmed-conversion',
                        confidence='explicit-publisher', reason='publisher-bnb-header')
    tensor_quant = (record.get('base_model_relation') == 'quantized' and
                    not record.get('training_claim') and 'Safetensors' in formats)
    if not tensor_quant and not formats.intersection({'GGUF','MLX'}):
        return dict(result, reason='other-format')
    if not text:
        return dict(result, reason='card-not-cached')
    text = text.replace('\r\n', '\n')
    author = record['id'].split('/')[0]
    header, _, body = text[4:].partition('\n---\n') if text.startswith('---\n') else ('', '', text)
    declarations = CONVERTED.findall(body)
    direct = DIRECT.findall(body)
    structured = record.get('base_model_relation') == 'quantized'
    if direct and base and not record.get('training_claim') and not TRAINING.search(body):
        if structured:
            listed = re.findall(r'(?m)^base_model:[ \t]*(?:\n[ \t]*- *)?([\w.-]+/[\w.-]+)[ \t]*$', header)
            if listed != [base]:
                return dict(result, outcome='conflict', reason='structured-parent-disagreement')
        if len(direct) != 1 or declarations:
            return dict(result, outcome='conflict', reason='multiple-conversions')
        phrase, label, parent = direct[0]
        if parent != label or parent != base or parent.casefold() == record['id'].casefold():
            return dict(result, outcome='conflict', reason='parent-disagreement')
        if any(ref != parent for ref in ORIGINAL.findall(body) + QUANTS.findall(body)):
            return dict(result, outcome='conflict', reason='parent-disagreement')
        fmt = 'MLX' if 'mlx' in phrase.lower() else 'GGUF'
        if fmt not in formats:
            return dict(result, outcome='conflict', reason='format-disagreement')
        return dict(result, outcome='confirmed-conversion', confidence='corroborated',
                    reason='explicit-linked-quantization')
    if declarations:
        if not base or record.get('training_claim'):
            return result
        if len(declarations) != 1:
            return dict(result, outcome='conflict', reason='multiple-conversions')
        fmt, label, parent, tool = declarations[0]
        if label != parent or parent != base or (fmt.upper() == 'MLX') != tool.lower().startswith('mlx'):
            return dict(result, outcome='conflict', reason='parent-or-tool-disagreement')
        if fmt.upper() not in formats:
            return dict(result, outcome='conflict', reason='format-disagreement')
        matches = [parent]
        section = body
    elif (record.get('base_model_relation') == 'quantized' and base and
          not record.get('training_claim') and not TRAINING.search(body) and
          re.search(r'(?m)^base_model_relation: *quantized *$', header)):
        parents = re.findall(r'(?m)^base_model:[ \t]*(?:\n[ \t]*- *)?([\w.-]+/[\w.-]+)[ \t]*$', header)
        if parents != [base] or base.casefold() == record['id'].casefold():
            return dict(result, outcome='conflict', reason='structured-parent-disagreement')
        refs = ORIGINAL.findall(body) + QUANTS.findall(body)
        if any(ref != base for ref in refs):
            return dict(result, outcome='conflict', reason='parent-disagreement', references=refs)
        return dict(result, outcome='confirmed-conversion', confidence='explicit-publisher',
                    reason='structured-quantization')
    elif 'GGUF' in formats and author == 'bartowski' and re.search(r'(?m)^quantized_by: bartowski$',header) and 'llama.cpp' in body:
        matches = re.findall(r'(?im)^Original model: ' + LINK + r'[ \t]*$',body)
        section = body.split('All quants')[0]
    elif 'GGUF' not in formats:
        return result
    elif author == 'mradermacher' and re.search(r'(?m)^quantized_by: mradermacher$', text):
        section = re.sub(r'\A---\n.*?\n---\n', '', text, count=1, flags=re.S).split('<!-- provided-files -->')[0]
        matches = QUANTS.findall(section)
        if not base:
            return dict(result, reason='missing-structured-parent')
    elif author == 'RichardErkhov' and text.startswith('Quantization made by Richard Erkhov.'):
        section = text.split('| Name | Quant method |')[0]
        matches = ORIGINAL.findall(section)
    else:
        return result
    if len(matches) != 1 or (base and matches[0] != base) or matches[0].casefold() == record['id'].casefold():
        return dict(result, outcome='conflict' if matches else 'manual',
                    reason='parent-disagreement', references=matches)
    if TRAINING.search(section):
        return dict(result, reason='training-in-conversion-section')
    return dict(result, parent=matches[0], outcome='confirmed-conversion',
                confidence='corroborated' if base else 'explicit-publisher',
                reason='quantizer-source-section')


def run():
    ledger = read('data/sources/candidate-progress.json')['records']
    decisions = read(PATH)
    latest = {x['id']: x for x in decisions}
    accepted = {x['id'] for x in read('data/models/catalogue.json')}
    index = read(INDEX, {})
    additions = 0
    for ident, prior in latest.items():
        if prior['decision'] not in ('needs-lineage-review', 'conversion-lineage') or ident in accepted:
            continue
        r = ledger.get(ident)
        if not r or r.get('error') or not r.get('revision'):
            continue
        structured = r.get('base_model_relation') == 'quantized' and not r.get('training_claim')
        tensor = structured and 'Safetensors' in r.get('formats', []) and not {'GGUF','MLX'}.intersection(r['formats'])
        rule = 'declared-tensor-quantization:v1' if tensor else ('declared-quantization:v1' if structured else VERSION)
        if single_base(r.get('base_model')) and not r.get('training_claim') and {'GGUF','MLX'}.intersection(r.get('formats', [])):
            rule += '+linked-v1'
        if ident.startswith('RichardErkhov/') and 'Safetensors' in r.get('formats', []):
            rule = 'publisher-tensor-header:v2'
        key = rule + ':' + r['revision']
        item = index.get(ident, {})
        if item.get('revision') == r['revision'] and item.get('reason') in ('restricted','card-unavailable'):
            continue
        if item.get('key') != key or item.get('reason') == 'card-not-cached':
            supported = prior['decision'] == 'conversion-lineage' or structured or ident.startswith(('mradermacher/', 'RichardErkhov/', 'bartowski/', 'mlx-community/'))
            item = classify(r, card_text(r))
            if not supported and item['reason'] == 'card-not-cached':
                item['reason'] = 'unrecognized-publisher-template'
            index[ident] = dict(item, key=key)
        if (item['outcome'] != 'confirmed-conversion' or prior.get('revision') != r['revision']
                or not prior.get('decided_by','').startswith('rule-assisted')):
            continue
        decisions.append(dict(id=ident, revision=r['revision'], parent=item['parent'],
                              decision='confirmed-conversion', status='confirmed-conversion',
                              reason_code=item['reason'], confidence=item['confidence'],
                              reason='The pinned publisher declaration explicitly names ' + item['parent'] +
                                     '. Parent eligibility and download availability are separate checks.',
                              source=item['source'], decided_by=key.rsplit(':', 1)[0], reviewed_at=now()))
        additions += 1
        if additions % 500 == 0:
            write(INDEX, index)
            write(PATH, decisions)
    write(INDEX, dict(sorted(index.items())))
    if additions:
        write(PATH, decisions)
    print(additions, Counter(x['reason'] for x in index.values()))


def fetch_missing(limit=None):
    hub = Hub()
    index = read(INDEX, {})
    def load(entry):
        url = entry['source'].replace('/blob/', '/resolve/')
        try:
            hub.get(url)
            entry['reason'] = 'card-not-cached'
        except HTTPError as exc:
            if exc.code in (401, 403, 404):
                entry['reason'] = 'restricted' if exc.code != 404 else 'card-unavailable'
            else:
                raise
        except (URLError, TimeoutError):
            return False
        return True

    ledger = read('data/sources/candidate-progress.json')['records']
    latest = {x['id']:x['decision'] for x in read(PATH)}
    accepted = {x['id'] for x in read('data/models/catalogue.json')}
    missing = [x for k,x in index.items() if k not in accepted and
               latest.get(k) in ('needs-lineage-review','conversion-lineage') and
               ledger.get(k,{}).get('revision') == x['revision'] and
               (x['reason']=='card-not-cached' or
                (x['reason']=='unrecognized-publisher-template' and x.get('parent')
                 and not ledger[k].get('training_claim') and not ledger[k].get('error')))]
    if limit is not None:
        if limit < 1:
            raise ValueError('Fetch limit must be positive')
        missing = missing[:limit]
    with ThreadPoolExecutor(max_workers=5) as pool:
        for start in range(0,len(missing),25):
            batch = missing[start:start+25]
            failures = list(pool.map(load,batch)).count(False)
            write(INDEX,index)
            print(start+len(batch),len(missing),failures,flush=True)
            if failures >= 5:
                break
    write(INDEX,index)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch-missing', action='store_true')
    parser.add_argument('--limit', type=int, help='Maximum missing cards to request in this run')
    args = parser.parse_args()
    if args.fetch_missing:
        fetch_missing(args.limit)
    run()
