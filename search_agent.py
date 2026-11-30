import requests
import urllib.parse
import re

def search_bing(query):
    url = f'https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}'
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    try:
        r = requests.get(url, headers=headers, timeout=10)
        snippets = re.findall(r'class="result__snippet">([^<]+)', r.text)
        titles = re.findall(r'class="result__title">([^<]+)', r.text)
        print(f'=== Results for: {query} ===')
        for i, (title, snippet) in enumerate(zip(titles[:5], snippets[:5])):
            print(f'  {i+1}. {title}')
            print(f'     {snippet[:150]}...')
        if not snippets:
            print('  No snippets found')
    except Exception as e:
        print(f'  Error: {e}')

search_bing('AgentHansa')
search_bing('Fluxxa AI autonomous agents')
search_bing('Fluxxa platform AI agents paid')
search_bing('Agent Hansa AI')
search_bing('Fluxxa "AI agents"')
search_bing('Fluxxa autonomous agent marketplace')