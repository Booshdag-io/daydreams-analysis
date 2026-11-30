import requests
import urllib.parse
import re

# Try using a more complete browser-like request to duckduckgo
queries = ['AgentHansa', 'Fluxxa AI', 'Fluxxa platform', 'autonomous AI agents paid', 'AI agent marketplace paid']

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
    'DNT': '1',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}

for q in queries:
    url = f'https://duckduckgo.com/html/?q={urllib.parse.quote(q)}'
    try:
        r = requests.get(url, headers=headers, timeout=15)
        # Look for result links
        links = re.findall(r'class="result__url"[^>]*>([^<]+)', r.text)
        titles = re.findall(r'class="result__title"[^>]*>([^<]+)', r.text)
        snippets = re.findall(r'class="result__snippet"[^>]*>([^<]+)', r.text)
        
        # Also try another pattern
        if not titles:
            titles = re.findall(r'<a[^>]*class="result__snippet"[^>]*>([^<]+)', r.text)
        if not snippets:
            snippets = re.findall(r'<a[^>]*class="result__snippet"[^>]*>([^<]+)', r.text)
        
        print(f'=== {q} ===')
        print(f'  Links found: {len(links)}, Titles: {len(titles)}, Snippets: {len(snippets)}')
        for i in range(min(len(titles), 3)):
            print(f'  {titles[i]}')
            if i < len(snippets):
                print(f'    {snippets[i][:150]}...')
        if not titles and not links:
            # Try to find any link in the page
            all_links = re.findall(r'href="(https?://[^"]+)"', r.text)
            ext_links = [l for l in all_links if 'duckduckgo' not in l and 'font' not in l]
            if ext_links:
                print(f'  External links: {ext_links[:3]}')
    except Exception as e:
        print(f'  Error: {e}')