"""Materialize reviewed checkpoints and explicitly linked conversions."""
import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from collections import defaultdict
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from scripts.hub import Hub, ROOT, now, read, write


def fact(value=None, source=None, provenance='publisher-reported'):
    return {'value': value, 'provenance': provenance if value is not None else 'unknown',
            'source': source if value is not None else None}


def file_record(item, ident, revision):
    path = item['rfilename']
    return {'path': path, 'size_bytes': item.get('size'),
            'url': f'https://huggingface.co/{ident}/resolve/{revision}/' + quote(path, safe='/'),
            'sha256': (item.get('lfs') or {}).get('sha256')}


def group_gguf(files):
    groups = defaultdict(list)
    for file_entry in files:
        name = file_entry['path']
        if not name.lower().endswith('.gguf') or re.search(r'mmproj|projector|vision', name, re.I):
            continue
        # Importance matrices are calibration data, even when serialized as GGUF.
        # Keep actual quantized weights whose name merely mentions calibration.
        if re.search(r'(?:^|[./_-])(?:imatrix|importance[-_]matrix|calibration)\.gguf$', name, re.I):
            continue
        key = re.sub(r'-\d{5}-of-\d{5}(?=\.gguf$)', '', name, flags=re.I)
        groups[key].append(file_entry)
    result = []
    for name, members in sorted(groups.items()):
        parts = [re.search(r'-(\d{5})-of-(\d{5})\.gguf$', file_entry['path'], re.I) for file_entry in members]
        if any(parts):
            if not all(parts):
                continue
            total = int(parts[0][2])
            if any(int(p[2]) != total for p in parts) or {int(p[1]) for p in parts} != set(range(1, total + 1)):
                continue
        match = re.search(r'(?i)(?:^|[.\-_])((?:I?Q\d[\w-]*|BF16|F16|F32|FP16|FP32|TQ[\w-]*))\.gguf$', name)
        precision = match[1].upper() if match else None
        result.append((name, precision, members))
    return result


def complete_weight_shards(files):
    """Require every numbered shard; never publish a partial weight set."""
    shards = [re.search(r'-(\d{5})-of-(\d{5})\.(?:safetensors|bin)$', f['path']) for f in files]
    if not any(shards):
        return files
    if not all(shards):
        return []
    total = int(shards[0][2])
    prefixes = {re.sub(r'-\d{5}-of-\d{5}\.', '.', f['path']) for f in files}
    if len(prefixes) != 1 or any(int(shard[2]) != total for shard in shards):
        return []
    return files if len(files) == total and {int(shard[1]) for shard in shards} == set(range(1, total + 1)) else []


AUXILIARY = {'cal_data.safetensors', 'hidden_states.safetensors', 'mtp.safetensors',
             'mtp-bf16.safetensors', 'model-base-aux.safetensors'}


def make_variants(info, checkpoint, source, retrieved, config=None):
    ident, rev = info['id'], info['sha']
    files = [file_record(f, ident, rev) for f in info.get('siblings', [])]
    groups = [('GGUF', name, precision, members) for name, precision, members in group_gguf(files)]
    # Root weights only: nested directories can hold different precisions or unrelated encoders.
    safe_files = [f for f in files if f['path'].endswith('.safetensors') and '/' not in f['path'] and 'adapter' not in f['path'].lower()]
    # A repository may publish both a monolithic precision and a sharded one.
    # They are alternative downloads, not one larger model configuration.
    numbered = [f for f in safe_files if re.search(r'-\d{5}-of-\d{5}\.safetensors$', f['path'])]
    single = [f for f in safe_files if f not in numbered]
    safe_groups = [('weights', complete_weight_shards(single))] if single else []
    if numbered:
        safe_groups.append(('weights-sharded' if single else 'weights', complete_weight_shards(numbered)))
    for group_name, safes in safe_groups:
        safes = [f for f in safes if f['path'] not in AUXILIARY]
        if not safes:
            continue
        qconfig = (config or {}).get('quantization_config') or {}
        method = qconfig.get('quant_method')
        if not method and 'exl2' in info.get('tags', []):
            method = 'exl2'
        if not method and 'mlx' in info.get('tags', []):
            method = 'mlx'
        fmt = {'awq': 'AWQ', 'gptq': 'GPTQ', 'exl2': 'EXL2', 'mlx': 'MLX'}.get(method, 'Safetensors')
        # Use tensor inventory dtype, not a possibly stale config torch_dtype.
        dtypes = list((info.get('safetensors') or {}).get('parameters', {}).keys())
        precision = '/'.join(dtypes) if dtypes else None
        if single and numbered:
            inventory_size = (info.get('safetensors') or {}).get('totalFileSize')
            sizes = [f['size_bytes'] for f in safes]
            if inventory_size is None or any(size is None for size in sizes) or sum(sizes) != inventory_size:
                precision = None
        if method and qconfig.get('bits'):
            precision = str(qconfig['bits']) + '-bit'
        if ident == checkpoint or method:
            groups.append((fmt, group_name, precision, safes))
    # Inventory legacy Transformers weights without deserializing pickle or executing code.
    # Do not mistake optimizer/training-state .bin files for downloadable model weights.
    bins = complete_weight_shards([f for f in files if re.fullmatch(r'pytorch_model(?:-\d{5}-of-\d{5})?\.bin', f['path'])])
    if bins and ident == checkpoint:
        groups.append(('PyTorch', 'pytorch-weights', None, bins))
    companions = [f for f in files if not f['path'].endswith(('.safetensors', '.gguf', '.bin', '.pth', '.pt', '.py', '.ipynb'))]
    projectors = [f for f in files if f['path'].endswith('.gguf') and re.search(r'mmproj|projector|vision', f['path'], re.I)]
    folders = {}
    if 'mlx' in info.get('tags', []):
        paths = {f['path'] for f in files}
        for f in files:
            match = re.fullmatch(r'([2-8])bit/model[.]safetensors', f['path'])
            if not match:
                continue
            folder = match[1] + 'bit/'
            if not all(folder + item in paths for item in ('config.json', 'tokenizer.json')):
                continue
            if sum(path.startswith(folder) and path.endswith('.safetensors') for path in paths) != 1:
                continue
            name = 'mlx-' + match[1] + 'bit'
            folders[name] = [item for item in companions if item['path'].startswith(folder)]
            groups.append(('MLX', name, None, [f]))
    variants = []
    for fmt, name, precision, members in groups:
        size = sum(f['size_bytes'] for f in members) if all(f['size_bytes'] is not None for f in members) else None
        variants.append({'id': ident + ':' + name, 'checkpoint_id': checkpoint, 'repository': ident,
            'revision': rev, 'format': fmt, 'precision': fact(precision, source), 'files': members,
            'weight_size_bytes': fact(size, source), 'companion_files': folders.get(name, companions),
            'optional_projector_files': projectors, 'runtime_support': fact(),
            'lineage_source': source, 'lineage_status': 'publisher-claimed',
            'gated': info.get('gated'), 'license': (info.get('cardData') or {}).get('license'),
            'retrieved_at': retrieved, 'link_validation': 'repository-file-inventory'})
    return variants


def annotate_mlx(variant, hub):
    """Use only the local folder's revision-pinned quantization declaration."""
    if variant['format'] != 'MLX' or len(variant['files']) != 1:
        return
    match = re.fullmatch(r'([2-8])bit/model[.]safetensors', variant['files'][0]['path'])
    if not match:
        return
    path = match[1] + 'bit/config.json'
    url = next(f['url'] for f in variant['companion_files'] if f['path'] == path)
    config = hub.json(url)
    declarations = [config[key] for key in ('quantization', 'quantization_config') if key in config]
    if declarations and all(isinstance(q, dict) and q.get('bits') == int(match[1])
                            and set(q) <= {'bits', 'group_size', 'mode'} for q in declarations):
        variant['precision'] = fact(match[1] + '-bit', url)


def materialize(review, snapshot):
    info, card, config = snapshot['info'], snapshot['card'], snapshot['config']
    if info['sha'] != review['revision']:
        raise ValueError('Review does not match source revision')
    if review['evidence_anchor'] not in card['text']:
        raise ValueError('Reviewed evidence anchor absent')
    ident = info['id']
    api = f'https://huggingface.co/api/models/{ident}/revision/{info["sha"]}'
    config_url = f'https://huggingface.co/{ident}/blob/{info["sha"]}/config.json'
    card_url = f'https://huggingface.co/{ident}/blob/{info["sha"]}/README.md'
    cfg = config.get('text_config', config)
    cdata = info.get('cardData') or {}
    params = (info.get('safetensors') or {}).get('total')
    f = lambda val, source=config_url: fact(val, source)
    languages = cdata.get('language')
    if isinstance(languages, str):
        languages = [languages]
    dims = {k: cfg.get(k) for k in ['num_hidden_layers', 'num_attention_heads', 'num_key_value_heads', 'head_dim', 'hidden_size', 'sliding_window', 'num_experts', 'num_experts_per_tok']}
    # Normalize alternate expert-count names without guessing active parameters.
    if dims['num_experts'] is None:
        dims['num_experts'] = cfg.get('num_local_experts')
    if dims['num_experts_per_tok'] is None:
        dims['num_experts_per_tok'] = cfg.get('experts_per_token')
    model = {'schema_version': 1, 'id': ident, 'name': ident.split('/')[1], 'publisher': ident.split('/')[0],
        'base_model': review['base_model'], 'family': f(config.get('model_type')),
        'architecture': f(config.get('architectures')), 'model_type': f(review['model_type'], card_url),
        'parameter_count': f(params, api), 'active_parameters': fact(),
        'density': f('moe' if dims['num_experts'] else 'dense') if cfg else fact(),
        'published_at': info.get('createdAt'), 'last_modified': info.get('lastModified'),
        'license': f(cdata.get('license'), api), 'license_url': cdata.get('license_link'),
        'gated': info.get('gated'), 'source_url': f'https://huggingface.co/{ident}', 'revision': info['sha'],
        'abliteration': {'status': review['status'], 'method': review['method'], 'evidence_url': card_url,
            'summary': review['summary'], 'evidence_anchor': review['evidence_anchor'],
            'reviewed_at': review['reviewed_at'], 'independent_verification': None},
        'capabilities': review['capabilities'], 'languages': f(languages, card_url),
        'input_modalities': f(review['input_modalities'], card_url), 'output_modalities': f(['text'], card_url),
        'context_length': f(cfg.get('max_position_embeddings')), 'dimensions': f(dims),
        'reasoning': fact(), 'tool_calling': fact(), 'structured_output': fact(),
        'runtime_support': fact(), 'os_support': fact(), 'cpu_support': fact(), 'gpu_support': fact(),
        'memory': {k: fact() for k in ['minimum_ram_bytes', 'recommended_ram_bytes', 'minimum_vram_bytes', 'recommended_vram_bytes', 'runtime_bytes', 'kv_cache_bytes', 'encoder_bytes']},
        'offloading': fact(), 'unified_memory': fact(), 'multi_gpu': fact(),
        'benchmarks': [], 'statistics': statistics(info, card['retrieved_at']),
        'metadata_retrieved_at': card['retrieved_at'], 'notes': review.get('notes', [])}
    variants = make_variants(info, ident, api, card['retrieved_at'], config)
    if not variants:
        raise ValueError('No downloadable complete supported weight inventory')
    evidence = read('data/sources/license-evidence.json', {}).get(ident)
    if evidence and evidence['revision'] == info['sha'] and not model['license']['value']:
        model['license'] = fact(evidence['value'], evidence['source'])
        model['license_url'] = evidence['source']
        for variant in variants:
            variant['license'] = evidence['value']
    return model, variants


def statistics(info, timestamp):
    return {'downloads_30d': info.get('downloads'), 'downloads_all_time': None, 'likes': info.get('likes'),
            'trending_score': info.get('trendingScore'), 'scope': 'repository',
            'source': f'https://huggingface.co/api/models/{info["id"]}', 'retrieved_at': timestamp}


def lineage_eligible(info, checkpoint, explicit=()):
    if {'merge', 'mergekit', 'lora', 'peft'} & set(info.get('tags', [])):
        return False
    if info['id'] in explicit:
        return True
    base = (info.get('cardData') or {}).get('base_model', [])
    if isinstance(base, str):
        base = [base]
    # A matching name is only a contradiction guard, never sufficient evidence.
    # Renamed derivatives require a curated direct-source relationship.
    return base == [checkpoint] and checkpoint.split('/')[1].casefold() in info['id'].split('/')[1].casefold()


def reviewed_conversion(review, info, card):
    """Require a reviewed, revision-bound statement naming both ancestry levels."""
    ident = review['id']
    base = review['base_model']
    record = review.get('conversion_evidence', {}).get(info['id'])
    meta = info.get('cardData') or {}
    if not record or record.get('revision') != info.get('sha') or not info.get('sha'):
        return False
    if info['id'] not in review.get('quantization_repositories', []):
        return False
    if meta.get('base_model_relation') != 'quantized' or meta.get('base_model') not in (base, [base]):
        return False
    anchor = record.get('anchor', '')
    return bool(anchor and anchor in card and
                all(f'https://huggingface.co/{repo})' in anchor for repo in (ident, base)))


def claims_further_training(card):
    """A quantized fine-tune is not a conversion of its unmodified parent."""
    return bool(re.search(
        r'(?im)^\s*(?:A\s+fine[- ]?tune\s+of\b|'
        r'This\s+(?:model|checkpoint)\s+(?:is|was)\s+(?:a\s+)?(?:fine[- ]?tuned|trained)\b)',
        card,
    ))


def collect_one(review, hub, snapshot):
    ident, rev = review['id'], review['revision']
    # Immutable reviewed revision: future main-branch changes do not silently pass review.
    info = hub.json(f'https://huggingface.co/api/models/{ident}/revision/{rev}?blobs=true')
    card = hub.get(f'https://huggingface.co/{ident}/resolve/{rev}/README.md')
    config = hub.json(f'https://huggingface.co/{ident}/resolve/{rev}/config.json')
    model, found = materialize(review, {'info': info, 'card': card, 'config': config})
    observed = snapshot.get(ident)
    if observed and observed.get('observed_at'):
        # The discovery listing already returned current popularity for this repository.
        model['statistics'] = {**statistics({'id': ident, 'downloads': observed.get('downloads_30d'),
                                             'likes': observed.get('likes')}, observed['observed_at'])}
    else:
        live = hub.get(f'https://huggingface.co/api/models/{ident}')
        model['statistics'] = statistics(json.loads(live['text']), live['retrieved_at'])
    return model, found


def collect(refresh=False, workers=4):
    from concurrent.futures import ThreadPoolExecutor, as_completed
    hub = Hub()
    snapshot = read('.cache/snapshot.json', {}) or {}
    models = {m['id']: m for m in read('data/models/catalogue.json', [])}
    variants = {v['id']: v for v in read('data/quantizations/variants.json', [])}
    reviews = read('data/sources/reviews.json', [])
    pending = [r for r in reviews if refresh or models.get(r['id'], {}).get('revision') != r['revision']]
    errors, demoted = [], []

    def save():
        write('data/models/catalogue.json', sorted(models.values(), key=lambda x: x['id']))
        write('data/quantizations/variants.json', sorted(variants.values(), key=lambda x: x['id']))

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(collect_one, review, hub, snapshot): review for review in pending}
        for count, future in enumerate(as_completed(futures), 1):
            review = futures[future]
            try:
                model, found = future.result()
                models[review['id']] = model
                for v in found:
                    variants[v['id']] = v
                print('Collected', review['id'], flush=True)
            except (ValueError, HTTPError) as exc:
                # Deterministic content failures (no complete weights, anchor absent, revision drift,
                # pinned file missing). Rate limits and outages are not demoted.
                restricted = isinstance(exc, HTTPError) and exc.code in (401, 403)
                deterministic = not isinstance(exc, HTTPError) or exc.code == 404 or restricted
                if deterministic and str(review.get('review_method', '')).startswith('rule-assisted'):
                    outcome = 'needs-manual-review' if restricted else 'needs-lineage-review'
                    demoted.append({'id': review['id'], 'revision': review['revision'], 'decision': outcome,
                                    'status': outcome,
                                    'reason_code': 'access-restricted' if restricted else 'materialization-failed',
                                    'reason': ('Gated or authentication-required repository; files are not collected without authorized access.'
                                               if restricted else
                                               'Accepted by rule-assisted review but could not be materialized: ' + str(exc)),
                                    # A collector outcome must survive later rule-assisted re-runs.
                                    'source': f'https://huggingface.co/{review["id"]}', 'decided_by': 'collector:v1',
                                    'reviewed_at': now()})
                else:
                    errors.append({'id': review['id'], 'error': str(exc)})
            except Exception as exc:
                errors.append({'id': review['id'], 'error': str(exc)})
            if count % 25 == 0:
                save()
    if demoted:
        gone = {d['id'] for d in demoted}
        write('data/sources/reviews.json', [r for r in reviews if r['id'] not in gone])
        write('data/candidates/review-decisions.json', read('data/candidates/review-decisions.json', []) + demoted)
    save()
    write('data/sources/collection-audit.json', {'at': now(), 'attempted': len(pending), 'errors': errors,
                                                 'demoted': [d['id'] for d in demoted]})
    save_statistics(models.values())
    print(json.dumps({'attempted': len(pending), 'errors': len(errors), 'demoted': len(demoted),
                      'checkpoints': len(models)}), flush=True)
    if errors:
        raise SystemExit(json.dumps(errors))


def save_statistics(models):
    for m in models:
        stats = m['statistics']
        date = stats['retrieved_at'][:10]
        path = f'data/statistics/{date}.json'
        existing = read(path, {})
        existing[m['id']] = stats
        write(path, existing)


def recent_conversion_receipt(receipt, fallback_time, variants):
    checked_at = receipt.get('checked_at', fallback_time)
    if not checked_at or receipt.get('status') in {None, 'failed', 'search-failed'}:
        return False
    try:
        age = (datetime.now(timezone.utc) - datetime.fromisoformat(checked_at.replace('Z', '+00:00'))).total_seconds()
    except (ValueError, TypeError):
        return False
    if not 0 <= age < 86400:
        return False
    if receipt['status'] == 'inventory-collected':
        found = [v for v in variants if v['repository'] == receipt['id']
                 and v['checkpoint_id'] == receipt['checkpoint_id'] and v['revision'] == receipt['revision']]
        return len(found) == receipt['variants']
    return True


def snapshot_relations():
    """Map accepted-checkpoint IDs to repositories whose card metadata declares them as base."""
    related = defaultdict(set)
    for ident, snap in (read('.cache/snapshot.json', {}) or {}).items():
        base = (snap.get('card') or {}).get('base_model')
        bases = [base] if isinstance(base, str) else [b for b in base or [] if isinstance(b, str)]
        if len(bases) == 1:
            related[bases[0].casefold()].add(ident)
    return related


def conversions(checkpoints=None, resume=False, snapshot_only=False):
    hub = Hub()
    from_snapshot = snapshot_relations() if snapshot_only else None
    reviews = read('data/sources/reviews.json', [])
    models = {m['id']: m for m in read('data/models/catalogue.json', [])}
    variants = {v['id']: v for v in read('data/quantizations/variants.json', [])}
    previous = read('data/sources/conversion-audit.json', {})
    audit = {(entry['checkpoint_id'], entry.get('id', '@search')): entry
             for entry in previous.get('entries', [])}
    def record(entry):
        entry['checked_at'] = now()
        audit[(entry['checkpoint_id'], entry.get('id', '@search'))] = entry
    def save():
        write('data/quantizations/variants.json', sorted(variants.values(), key=lambda x: x['id']))
        write('data/sources/conversion-audit.json', {'at': now(), 'entries': list(audit.values())})
    for review in reviews:
        ident = review['id']
        if checkpoints and ident not in checkpoints:
            continue
        audit.pop((ident, '@search'), None)
        related = set(review.get('quantization_repositories', []))
        if from_snapshot is not None:
            # Discovery already listed these repositories with card metadata; no extra searches.
            related |= from_snapshot.get(ident.casefold(), set())
        for query in ([] if from_snapshot is not None else
                      [{'search': ident.split('/')[1]}, {'filter': 'base_model:quantized:' + ident}]):
            try:
                for page, _ in hub.pages('https://huggingface.co/api/models?' + urlencode({**query, 'limit': 500})):
                    related.update(m['id'] for m in page)
            except Exception as exc:
                record({'checkpoint_id': ident, 'status': 'search-failed', 'error': str(exc)})
        for candidate in sorted(related - {ident}):
            receipt = audit.get((ident, candidate), {})
            # Resume only recent completed observations. Failed requests are retried.
            # Legacy receipts use the enclosing audit time; new receipts keep per-source times.
            if resume and recent_conversion_receipt(receipt, previous.get('at'), variants.values()):
                continue
            try:
                info_response = hub.get(f'https://huggingface.co/api/models/{candidate}?blobs=true')
                info = json.loads(info_response['text'])
                candidate = info['id']
                if candidate == ident or candidate in models:
                    continue
                base = (info.get('cardData') or {}).get('base_model', [])
                if isinstance(base, str):
                    base = [base]
                # Explicit review links or exact publisher metadata lineage only. No fuzzy name acceptance.
                if not lineage_eligible(info, ident, review.get('quantization_repositories', [])):
                    record({'id': candidate, 'checkpoint_id': ident, 'status': 'needs-lineage-review'})
                    continue
                card_response = hub.get(f'https://huggingface.co/{candidate}/resolve/{info["sha"]}/README.md')
                # Copied base_model metadata often describes an ancestor of a merge, not its direct source.
                # Such derivatives need a separate checkpoint review, even if Hub tags say quantized.
                card_text = card_response['text']
                bad_tags = {'merge', 'mergekit', 'lora', 'peft'} & set(info.get('tags', []))
                explicit_source = re.search(r'(?im)^\s*(?:[-*]\s*)?(?:\*\*)?(?:original|source|base)\s+model(?:\*\*)?\s*[:：]\s*(.*)$', card_text)
                mismatch = explicit_source and ident not in explicit_source[1]
                if bad_tags or (mismatch and not reviewed_conversion(review, info, card_text)) or claims_further_training(card_text):
                    record({'id': candidate, 'checkpoint_id': ident, 'status': 'needs-derivative-review'})
                    continue
                source = f'https://huggingface.co/{candidate}/blob/{info["sha"]}/README.md'
                cfg = {}
                if any(f['rfilename'] == 'config.json' for f in info.get('siblings', [])):
                    cfg = hub.json(f'https://huggingface.co/{candidate}/resolve/{info["sha"]}/config.json')
                found = make_variants(info, ident, source, info_response['retrieved_at'], cfg)
                for v in found:
                    annotate_mlx(v, hub)
                    if v['id'] in variants and variants[v['id']]['checkpoint_id'] != ident:
                        raise ValueError('Conflicting checkpoint lineage')
                    variants[v['id']] = v
                record({'id': candidate, 'checkpoint_id': ident, 'status': 'inventory-collected', 'variants': len(found), 'revision': info['sha']})
                print('Conversion', candidate, len(found), flush=True)
            except Exception as exc:
                record({'id': candidate, 'checkpoint_id': ident, 'status': 'failed', 'error': str(exc)})
            finally:
                save()
        save()
    failures = [entry for entry in audit.values() if entry['status'] in {'failed', 'search-failed'}]
    if failures:
        raise SystemExit(json.dumps(failures))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['collect', 'conversions'])
    parser.add_argument('--checkpoint', action='append', help='Refresh specific reviewed checkpoints; repeatable')
    parser.add_argument('--resume', action='store_true', help='Reuse successful conversion observations less than 24 hours old')
    parser.add_argument('--refresh', action='store_true', help='Re-collect checkpoints already materialized at their reviewed revision')
    parser.add_argument('--workers', type=int, default=4, help='Bounded concurrent requests (shared rate limiter)')
    parser.add_argument('--snapshot', action='store_true', help='Find conversions from the discovery snapshot instead of per-checkpoint searches')
    args = parser.parse_args()
    if args.action == 'collect':
        collect(args.refresh, args.workers)
    else:
        conversions(args.checkpoint, args.resume, args.snapshot)
