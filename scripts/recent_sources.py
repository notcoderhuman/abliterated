"""Incremental public Hub feed. Queue leads only, without changing accepted revisions."""
import json
from scripts.hub import Hub, read, write, now


def scan():
    hub = Hub()
    path = 'data/sources/supplemental-search.json'
    report = read(path)
    known = {x['id'].casefold() for x in read('data/candidates/queue.json')}
    known.update(x['id'].casefold() for x in read('data/models/catalogue.json'))
    known.update(k.casefold() for k in read('data/sources/external-access.json', {}))
    for term in ('abliterated', 'heretic', 'abliteration'):
        key = 'recent:' + term
        url = 'https://huggingface.co/api/models?search=' + term + '&limit=500&full=true&sort=lastModified&direction=-1'
        previous = report.get(key, {})
        response = hub.get(url)
        rows = json.loads(response['text'])
        if previous.get('head') == [x['sha'] for x in rows]:
            continue
        leads = {x['id']: x for x in previous.get('new_leads', [])}
        for x in rows:
            if x['id'].casefold() not in known and x.get('sha') and not x.get('gated'):
                leads[x['id']] = dict(id=x['id'], revision=x['sha'])
        report[key] = dict(source=url, checked_at=now(), complete=False, matches=len(rows),
                           head=[x['sha'] for x in rows], new_leads=list(leads.values()))
        write(path, report)
        print(key, len(leads), flush=True)


if __name__ == '__main__':
    scan()
