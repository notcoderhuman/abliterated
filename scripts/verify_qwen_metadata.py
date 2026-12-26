"""Cross-check published metadata only. Does not verify weight modifications."""
from scripts.hub import Hub, read

MODEL = 'RootMonsteR/Qwen3-14B-Abliterated'
REVISION = '36ac81c1e40de02072339d793d5a11402c9f139a'
BASE = 'Qwen/Qwen3-14B'
BASE_REVISION = '40c069824f4251a91eefaf281ebe4c544efd3e18'


def verify():
    hub = Hub()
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
    verify()
