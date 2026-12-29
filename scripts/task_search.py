"""Bounded task-specific Hub searches. Discovery receipts are not capability evidence."""
import json
import time
from urllib.parse import urlencode
from urllib.error import HTTPError
from scripts.hub import Hub, read, write, now

PATH = 'data/sources/supplemental-search.json'


def search():
    groups = read(PATH)
    seen = {r['id'].casefold() for r in read('data/candidates/queue.json') + read('data/models/catalogue.json')}
    seen.update(k.casefold() for k in read('data/sources/external-access.json', {}))
    seen.update(x['id'].casefold() for group in groups.values() for x in group['new_leads'])
    hub = Hub()
    for task, audit in read('data/statistics/task-audit.json')['tasks'].items():
        key = 'task:' + task
        prev = groups.get(key, {})
        if not audit['gap'] or prev.get('restricted') or prev.get('refresh_after', 0) > time.time():
            continue
        query = task.split('/')[-1]
        url = 'https://huggingface.co/api/models?' + urlencode(dict(search=query, limit=100, full='true', sort='lastModified', direction=-1))
        try:
            response = hub.get(url)
        except HTTPError as exc:
            if exc.code not in (401, 403):
                raise
            groups[key] = dict(prev, source=url, checked_at=now(), restricted=True, new_leads=prev.get('new_leads', []))
            write(PATH, groups)
            break
        rows = json.loads(response['text'])
        leads = prev.get('new_leads', [])
        for row in rows:
            ident = row['id'].casefold()
            text = ' '.join([ident, *row.get('tags', [])]).lower()
            if ident in seen or row.get('gated') or row.get('private') or not row.get('sha'):
                continue
            if any(signal in text for signal in ('abliterat', 'heretic', 'refusal-removed')):
                leads.append(dict(id=row['id'], revision=row['sha']))
                seen.add(ident)
        groups[key] = dict(source=url, checked_at=response['retrieved_at'], complete=False,
                           refresh_after=int(time.time())+604800, matches=len(rows), new_leads=leads)
        write(PATH, groups)
        print(task, len(rows), len(leads), flush=True)
        time.sleep(1)


if __name__ == '__main__':
    search()
