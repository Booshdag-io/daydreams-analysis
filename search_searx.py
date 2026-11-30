import requests
import urllib.parse

# Try Searx instances
searx_instances = [
    'https://searx.be/search',
    'https://search.bus-hit.me/search',
    'https://searx.tiekoetter.com/search',
]

queries = ['AgentHansa', 'Fluxxa AI', 'Fluxxa platform', 'autonomous AI agents paid', 'AI agent marketplace paid']

for instance in searx_instances:
    print(f'\n=== Trying {instance} ===')
    for q in queries:
        try:
            url = f'{instance}?q={urllib.parse.quote(q)}&format=json'
            r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
            if r.status_code == 200:
                data = r.json()
                results = data.get('results', [])
                print(f'  {q}: {len(results)} results')
                for res in results[:2]:
                    print(f'    {res.get("title")}: {res.get("url")}')
                    print(f'      {res.get("content", "")[:100]}...')
            else:
                print(f'  {q}: HTTP {r.status_code}')
        except Exception as e:
            print(f'  {q}: Error - {e}')
    # If we got results, break
    # break