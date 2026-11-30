import requests
import urllib.parse
import re

# Try bing search via duckduckgo's lite version
queries = ['AgentHansa', 'Fluxxa AI', 'Fluxxa platform', 'autonomous AI agents paid', 'AI agent marketplace paid']
for q in queries:
    url = f'https://lite.duckduckgo.com/lite/?q={urllib.parse.quote(q)}'
    r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
    # Parse the table-based lite results
    links = re.findall(r'href="([^"]+)"', r.text)
    print(f'=== {q} ===')
    for link in links[:5]:
        print(f'  {link}')
    if not links:
        print('  No links found')