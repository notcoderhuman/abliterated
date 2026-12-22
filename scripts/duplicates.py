"""Report byte-identical weight groups without discarding alternative sources."""
from collections import defaultdict
from scripts.hub import read, write


def report():
    groups = defaultdict(list)
    for v in read('data/quantizations/variants.json', []):
        hashes = [f['sha256'] for f in v['files']]
        if hashes and all(hashes):
            groups[tuple(sorted(hashes))].append(v['id'])
    duplicates = [ids for ids in groups.values() if len(ids) > 1]
    write('data/sources/duplicate-audit.json', {'method': 'Matching complete groups of published LFS SHA-256 values; payloads not downloaded',
        'duplicate_groups': duplicates, 'alternative_records': sum(len(ids) - 1 for ids in duplicates)})
    print(len(duplicates), 'duplicate content groups; alternative download sources retained.')


if __name__ == '__main__':
    report()
