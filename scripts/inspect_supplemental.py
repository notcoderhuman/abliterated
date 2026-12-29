"""Inspect pinned supplemental leads without changing the main queue or accepting models."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.error import HTTPError

from scripts.hub import Hub, read, write, now
from scripts.review_candidates import inspect

OUTPUT = 'data/sources/supplemental-inspections.json'


def run():
    leads = {x['id']: x for group in read('data/sources/supplemental-search.json').values()
             for x in group['new_leads']}
    records = read(OUTPUT, {})
    hub = Hub()
    pending = [x for k, x in leads.items()
               if records.get(k, {}).get('lane') != 'access-restricted'
               and (records.get(k, {}).get('revision') != x['revision']
                    or records[k].get('lane') == 'retry-required')]
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = {pool.submit(inspect, x, hub, pinned=True): x for x in pending}
        for job in as_completed(jobs):
            lead = jobs[job]
            try:
                result = job.result()
            except Exception as exc:
                lane = 'retry-required'
                if isinstance(exc, HTTPError) and exc.code in (401, 403):
                    lane = 'access-restricted'
                elif isinstance(exc, HTTPError) and exc.code == 404:
                    lane = 'revision-unavailable'
                result = dict(lead, inspected_at=now(), lane=lane, error=str(exc))
            records[lead['id']] = result
            write(OUTPUT, dict(sorted(records.items())))
            print(len(records), result['lane'], flush=True)


if __name__ == '__main__':
    run()
