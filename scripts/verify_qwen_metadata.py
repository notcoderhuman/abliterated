"""Cross-check published metadata only. Does not verify weight modifications."""
from scripts.hub import Hub, read

MODEL = 'RootMonsteR/Qwen3-14B-Abliterated'
REVISION = '36ac81c1e40de02072339d793d5a11402c9f139a'
BASE = 'Qwen/Qwen3-14B'
BASE_REVISION = '40c069824f4251a91eefaf281ebe4c544efd3e18'


def compare_inventory(files, metadata, revision):
    """Compare exact pinned payload names, sizes and LFS digests without running model code."""
    if metadata['sha'] != revision:
        raise ValueError('Revision mismatch')
    remote = {item['rfilename']: item for item in metadata['siblings']}
    if not files or len({f['path'] for f in files}) != len(files):
        raise ValueError('Empty or repeated inventory')
    for file in files:
        item = remote.get(file['path'], {})
        digest = (item.get('lfs') or {}).get('sha256')
        if not digest or digest != file['sha256'] or not item.get('size') or item['size'] != file['size_bytes']:
            raise ValueError('Missing or inconsistent published file metadata')


def verify_originals(hub, all_single=False, all_originals=False):
    variants = read('data/quantizations/variants.json')
    selected = (
        '7h3f4n/granite-4.1-8b-abliterated',
        'AblatedHuman/qwen-1.5b-abliterated',
        'ai-anytime/Mistral-Nemo-Instruct-2407-abliterated',
        'ai-anytime/Llama-3.2-1B-Instruct-abliterated',
        'Null-Guard/LFM2.5-230M-Uncensored',
        'Null-Guard/LFM2.5-350M-Uncensored',
        'Null-Guard/Qwen3.5-0.8B-Uncensored',
        'R41NH4RD/Qwen3-1.7B-Refusal-Removed',
        'R41NH4RD/Qwen3-4B-Refusal-Removed',
        'xdchinza/Qwen2.5-1.5B-Instruct-RefusalAblated',
    )
    if all_single:
        from collections import Counter
        originals = [v for v in variants if v['repository'] == v['checkpoint_id']]
        counts = Counter(v['repository'] for v in originals)
        selected = sorted(set(selected) | {v['repository'] for v in originals
                          if counts[v['repository']] == 1 and v['format'] == 'Safetensors'
                          and all(f['path'].endswith('.safetensors') for f in v['files'])})
    if all_originals:
        selected = sorted({v['repository'] for v in variants if v['repository'] == v['checkpoint_id']})
        missing = {x['id'] for x in read('data/models/catalogue.json')} - set(selected)
        for ident in sorted(missing):
            print(ident, 'no direct original inventory; not verified')
    separate = read('data/sources/separate-tensors.json')
    for repo in selected:
        group = [v for v in variants if v['repository'] == v['checkpoint_id'] == repo]
        revision, = {v['revision'] for v in group}
        metadata = hub.json(f'https://huggingface.co/api/models/{repo}/revision/{revision}?blobs=true')
        extra = separate.get(repo, {})
        if extra and extra['revision'] != revision:
            raise ValueError(f'Separate tensor revision changed for {repo}')
        files = [f for v in group for f in v['files']] + extra.get('files', [])
        compare_inventory(files, metadata, revision)
        shards = {f['rfilename'] for f in metadata['siblings'] if f['rfilename'].endswith(('.safetensors', '.bin', '.gguf') if all_originals else '.safetensors')}
        if shards != {f['path'] for f in files}:
            raise ValueError(f'Weight inventory mismatch for {repo}')
        print(repo, 'published inventory matches')


def verify(all_single=False, all_originals=False):
    hub = Hub()
    verify_originals(hub, all_single, all_originals)
    root = f'https://huggingface.co/{MODEL}/resolve/{REVISION}/'
    upstream = f'https://huggingface.co/{BASE}/resolve/{BASE_REVISION}/'
    card = hub.get(root + 'README.md')['text']
    if BASE_REVISION not in card or BASE not in card:
        raise ValueError('Declared lineage mismatch')
    manifest = hub.get(root + 'reproduce/SHA256SUMS')['text']
    hashes = {}
    for line in manifest.splitlines():
        if line.endswith('.safetensors'):
            digest, name = line.split(maxsplit=1)
            name = name.lstrip('*')
            if name in hashes:
                raise ValueError('Repeated shard')
            hashes[name] = digest
    index = hub.json(root + 'model.safetensors.index.json')
    metadata = hub.json(f'https://huggingface.co/api/models/{MODEL}/revision/{REVISION}?blobs=true')
    remote = {f['rfilename']: (f['lfs']['sha256'], f['size']) for f in metadata['siblings']
              if f['rfilename'].endswith('.safetensors')}
    local = {f['path']: (f['sha256'], f['size_bytes'])
             for v in read('data/quantizations/variants.json')
             if v['checkpoint_id'] == v['repository'] == MODEL and v['revision'] == REVISION
             for f in v['files']}
    if not local or local != remote or set(index['weight_map'].values()) != set(local):
        raise ValueError('Shard inventory mismatch')
    if hashes != {name: pair[0] for name, pair in remote.items()}:
        raise ValueError('Published SHA256 manifest differs from Hub metadata')
    base, model = [hub.json(url + 'config.json') for url in (upstream, root)]
    for field in ('model_type', 'hidden_size', 'num_hidden_layers', 'num_attention_heads',
                  'num_key_value_heads', 'vocab_size'):
        if base[field] != model[field]:
            raise ValueError(f'Architecture mismatch in {field}')
    print(f'{len(local)} shards match published metadata. Abliteration remains publisher-claimed.')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all-single', action='store_true', help='Check every single-inventory Safetensors original')
    parser.add_argument('--all-originals', action='store_true', help='Check complete original groups including mixed and PyTorch inventories')
    args = parser.parse_args()
    verify(args.all_single, args.all_originals)
