import requests
import urllib.parse
import re

queries = ['AgentHansa', 'Fluxxa AI', 'Fluxxa platform', 'autonomous AI agents paid', 'AI agent marketplace paid']
for q in queries:
    url = f'https://html.duckduckgo.com/html/?q={urllib.parse.quote(q)}'
    r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
    links = re.findall(r'href="([^"]+)" class="result__url"', r.text)
    titles = re.findall(r'class="result__title">([^<]+)', r.text)
    snippets = re.findall(r'class="result__snippet">([^<]+)', r.text)
    print(f'=== {q} ===')
    for i in range(min(len(titles), 3)):
        print(f'  {titles[i]}')
        if i < len(snippets):
            print(f'    {snippets[i][:120]}...')
    if not titles:
        print('  No results found')