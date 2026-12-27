"""Record pinned alternative parents for the Granite and Qwen search receipts."""
from collections import Counter
import hashlib
import json

from scripts.hub import Hub, read, write

TARGETS = {'7h3f4n/granite-4.1-8b-abliterated', 'AblatedHuman/qwen-1.5b-abliterated'}
REPORT = 'data/sources/lineage-review.json'


def classify(repository, checkpoint, info, inventory, accepted):
    if info['id'] != repository or not info.get('sha'):
        raise ValueError(repository)
    card = info.get('cardData') or {}
    parents = card.get('base_model') or []
    if isinstance(parents, str):
        parents = [parents]
    known = inventory.get(repository, set())
    if known:
        status = 'already-catalogued'
    elif not parents:
        status = 'missing-parent'
    elif len(parents) != 1:
        status = 'multiple-parents'
    elif parents[0] == checkpoint:
        status = 'check-derivative'
    elif parents[0] in accepted:
        status = 'other-accepted-parent'
    else:
        status = 'different-parent'
    return dict(repository=repository, searched_parent=checkpoint, revision=info['sha'],
                source=f"https://huggingface.co/{repository}/blob/{info['sha']}/README.md",
                declared_parents=parents, inventory_parents=sorted(known), outcome=status)


def run():
    hub = Hub()
    inventory = {}
    for variant in read('data/quantizations/variants.json'):
        inventory.setdefault(variant['repository'], set()).add(variant['checkpoint_id'])
    accepted = {x['id'] for x in read('data/models/catalogue.json')}
    results = []
    revisions = {(r['repository'], r['searched_parent']): r['revision']
                 for r in read(REPORT, {}).get('records', [])}
    for entry in read('data/sources/conversion-audit.json')['entries']:
        target = entry['checkpoint_id']
        if target not in TARGETS or entry['status'] != 'needs-lineage-review':
            continue
        repo = entry['id']
        url = f'https://huggingface.co/api/models/{repo}'
        key = hashlib.sha256((url + '?blobs=true').encode()).hexdigest()
        cached = read(f'.cache/hub/{key}.json')
        revision = revisions.get((repo, target))
        info = json.loads(cached['text']) if cached else None
        if not info or (revision and info['sha'] != revision):
            info = hub.json(url + ('/revision/' + revision if revision else ''))
        if revision and info['sha'] != revision:
            raise ValueError('Unexpected revision for ' + repo)
        results.append(classify(repo, target, info, inventory, accepted))
    counts = dict(sorted(Counter(r['outcome'] for r in results).items()))
    print(counts)
    write(REPORT, dict(counts=counts, records=results))


if __name__ == '__main__':
    run()
