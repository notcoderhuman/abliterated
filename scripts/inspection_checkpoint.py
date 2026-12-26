"""Carry source-inspection receipts across runners without promoting reviews."""
import argparse
from scripts.hub import read, write

LEDGER = 'data/sources/candidate-progress.json'
CACHE = '.cache/inspection-progress.json'


def checkpoint(restore=False):
    current = read(LEDGER, {'records': {}})
    if restore:
        cached = read(CACHE, {'records': {}})
        for ident, record in cached.get('records', {}).items():
            existing = current['records'].get(ident, {})
            stamp = record.get('inspected_at') or record.get('attempted_at') or ''
            previous = existing.get('inspected_at') or existing.get('attempted_at') or ''
            if stamp > previous:
                current['records'][ident] = record
        write(LEDGER, current)
    else:
        write(CACHE, current)
    return current


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore', action='store_true')
    checkpoint(parser.parse_args().restore)
