"""Read-only production checks after a local build."""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

BASE = 'https://abliterated-forge.vercel.app'
ROOT = Path(__file__).resolve().parents[1]


def check(path):
    try:
        with urlopen(BASE + path, timeout=30) as response:
            return path, response.status
    except HTTPError as error:
        return path, error.code


def main():
    paths = ['/' + p.relative_to(ROOT / 'out').as_posix().removesuffix('index.html')
             for p in (ROOT / 'out').rglob('index.html')]
    assert paths, 'Run npm run build before deployment validation'
    paths.append('/__deployment-validation-missing__/')
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(check, paths))
    failures = [(path, status) for path, status in results
                if status != (404 if path in ('/404/', paths[-1]) else 200)]
    with urlopen(BASE + '/assets/abliterated-forge.svg', timeout=30) as response:
        assert hashlib.sha256(response.read()).digest() == hashlib.sha256(
            (ROOT / 'assets/abliterated-forge.svg').read_bytes()).digest(), 'Logo differs'
    with urlopen(BASE + '/data/variants.json', timeout=30) as response:
        assert json.load(response) == json.loads(
            (ROOT / 'data/quantizations/variants.json').read_text(encoding='utf-8')), 'Inventory differs'
    print(json.dumps({'url': BASE, 'routes_checked': len(results), 'failures': failures,
                      'original_logo': 'matched', 'variant_inventory': 'matched'}, indent=2))
    assert not failures, 'Unexpected production route responses'


if __name__ == '__main__':
    main()
