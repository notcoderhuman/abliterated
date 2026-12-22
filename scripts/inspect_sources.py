"""Cache metadata and cards for review, without executing repository content."""
import sys
from urllib.parse import quote
from scripts.hub import Hub, write


def inspect(ids):
    hub = Hub()
    for ident in ids:
        try:
            info = hub.json(f'https://huggingface.co/api/models/{ident}?blobs=true')
            ident = info['id']
            revision = info['sha']
            base = f'https://huggingface.co/{ident}/resolve/{revision}/'
            card = hub.get(base + 'README.md')
            config = {}
            if any(f['rfilename'] == 'config.json' for f in info.get('siblings', [])):
                config = hub.json(base + 'config.json')
            write('.cache/review/' + ident.replace('/', '--') + '.json',
                  {'info': info, 'card': card, 'config': config})
            print('\n### ' + ident + '\n' + card['text'].split('```')[0][:6500])
            print('BASE', info.get('cardData', {}).get('base_model'))
            print('CONFIG', {k: v for k, v in config.items() if k not in ['auto_map', 'quantization_config']})
        except Exception as exc:
            print(ident, type(exc).__name__, str(exc))


if __name__ == '__main__':
    inspect(sys.argv[1:])
