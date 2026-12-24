"""Schema and relational invariants. Offline and deterministic."""
from urllib.parse import urlparse, unquote
from jsonschema import Draft202012Validator, FormatChecker
from scripts.hub import read


def validate_data(models, variants, categories):
    errors = []
    for name, data in [('models', models), ('variants', variants), ('categories', categories)]:
        schema = read(f'schemas/{name}.schema.json')
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        errors.extend(f'{name}/{"/".join(map(str,e.absolute_path))}: {e.message}' for e in validator.iter_errors(data))
    if errors:
        return errors
    for name, data in [('models', models), ('variants', variants), ('categories', categories)]:
        # Hub repository IDs normalize case; file paths within a repository do not.
        ids = [x['id'] if name == 'variants' else x['id'].casefold() for x in data]
        if len(ids) != len(set(ids)):
            errors.append(f'{name}: duplicate canonical IDs')
    ids = {m['id'] for m in models}
    taxonomy = {c['id']: {s['id'] for s in c['subcategories']} for c in categories}
    for m in models:
        if m['abliteration']['status'] == 'verified' and not m['abliteration']['independent_verification']:
            errors.append(f'{m["id"]}: independent verification source required')
        if '/blob/' + m['revision'] + '/' not in m['abliteration']['evidence_url']:
            errors.append(f'{m["id"]}: evidence must be revision pinned')
        if m['source_url'] != 'https://huggingface.co/' + m['id']:
            errors.append(f'{m["id"]}: source identity mismatch')
        for cap in m['capabilities']:
            if cap['subcategory'] not in taxonomy.get(cap['category'], set()):
                errors.append(f'{m["id"]}: unknown category relationship')
        if not any(v['checkpoint_id'] == m['id'] for v in variants):
            errors.append(f'{m["id"]}: no downloadable variant')
    for v in variants:
        if v['checkpoint_id'] not in ids:
            errors.append(f'{v["id"]}: orphan variant')
        paths = [f['path'] for f in v['files']]
        if len(paths) != len(set(paths)):
            errors.append(f'{v["id"]}: duplicate files')
        sizes = [f['size_bytes'] for f in v['files']]
        total = sum(sizes) if all(s is not None for s in sizes) else None
        if total != v['weight_size_bytes']['value']:
            errors.append(f'{v["id"]}: incomplete or incorrect weight total')
        for f in v['files'] + v['companion_files'] + v['optional_projector_files']:
            u = urlparse(f['url'])
            expected = '/' + v['repository'] + '/resolve/' + v['revision'] + '/' + f['path']
            if u.scheme != 'https' or u.netloc != 'huggingface.co' or unquote(u.path) != expected or u.query or u.fragment:
                errors.append(f'{v["id"]}: unsafe or mismatched download URL')
            if '..' in f['path'].split('/') or f['path'].startswith('/'):
                errors.append(f'{v["id"]}: unsafe path')
        if v['format'] == 'GGUF':
            from scripts.catalogue import group_gguf
            groups = group_gguf(v['files'])
            if len(groups) != 1 or len(groups[0][2]) != len(v['files']):
                errors.append(f'{v["id"]}: incomplete GGUF shard group')
        elif v['format'] in {'Safetensors', 'PyTorch', 'AWQ', 'GPTQ', 'MLX', 'EXL2'}:
            from scripts.catalogue import complete_weight_shards
            if not complete_weight_shards(v['files']):
                errors.append(f'{v["id"]}: incomplete transformer weight shards')
    return errors


def main():
    models = read('data/models/catalogue.json', [])
    variants = read('data/quantizations/variants.json', [])
    cats = read('data/categories/taxonomy.json', [])
    errors = validate_data(models, variants, cats)
    reviews = {r['id']: r for r in read('data/sources/reviews.json', [])}
    model_ids = {m['id'] for m in models}
    for ident in reviews.keys() - model_ids:
        errors.append(ident + ': accepted review has no materialized downloadable checkpoint')
    for m in models:
        review = reviews.get(m['id'])
        if not review or review['revision'] != m['revision'] or review['status'] != m['abliteration']['status']:
            errors.append(m['id'] + ': missing matching review')
    if not models:
        errors.append('Public catalogue cannot be empty')
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f'Validated {len(models)} checkpoints, {len(variants)} variants, {len(cats)} categories.')


if __name__ == '__main__':
    main()
