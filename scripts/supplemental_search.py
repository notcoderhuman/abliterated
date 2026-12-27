"""Supplemental discovery only. Never change the primary queue during inspection."""
from urllib.parse import urlencode
from scripts.hub import Hub, read, write, now

QUERIES = ('directionally-ablated', 'orthogonalised', 'ablated', 'abliterant', 'unrefusable',
           'abliteration-free', 'refusal-vector', 'abliterados', 'ablationkit', 'weight-ablated',
           'abliterix', 'abliterationkit', 'directional-ablation', 'weight-orthogonalization',
           'refusal-ablated', 'refusal-removed', 'coder-abliterated', 'math-abliterated',
           'science-abliterated', 'research-abliterated', 'vision-abliterated', 'audio-abliterated',
           'speech-abliterated', 'security-abliterated', 'smollm-abliterated', 'lfm2-abliterated',
           'author:ai-anytime', 'author:Null-Guard', 'author:abliterant')


def task_queries(tasks):
    """Use public task names as search leads only. Keep security searches defensive."""
    for key, task in sorted(tasks.items()):
        if not task.get("gap"):
            continue
        category, name = key.split("/")
        if category == "cybersecurity" and name not in {
            "secure-code-review", "incident-response", "log-analysis",
            "digital-forensics", "threat-intelligence", "defensive-security-scripting"
        }:
            name = "defensive-security"
        yield name + "-abliterated"


def scan():
    hub = Hub()
    known = {x['id'].casefold() for x in read('data/candidates/queue.json')}
    path = 'data/sources/supplemental-search.json'
    report = read(path, {})
    tasks = read('data/statistics/task-audit.json')['tasks']
    for term in dict.fromkeys((*QUERIES, *task_queries(tasks), 'author:R41NH4RD',
                               'author:xdchinza', 'ablit-math', 'ablit-coder', 'ablit-vl')):
        if report.get(term, {}).get('complete') and 'full=true' in report[term]['source']:
            continue
        query = {'author': term.split(':', 1)[1]} if term.startswith('author:') else {'search': term}
        url = 'https://huggingface.co/api/models?' + urlencode({**query, 'limit': 500, 'full': 'true'})
        matches = {}
        for page, _ in hub.pages(url):
            for item in page:
                matches[item['id']] = item.get('sha')
        new = [{'id': key, 'revision': value} for key, value in sorted(matches.items())
               if key.casefold() not in known]
        report[term] = dict(source=url, checked_at=now(), complete=True, matches=len(matches), new_leads=new)
        write(path, report)
        print(term, len(matches), len(new), flush=True)


if __name__ == '__main__':
    scan()
