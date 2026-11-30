import requests
import urllib.parse
import re

# Try Bing search directly
queries = ['AgentHansa', 'Fluxxa AI', 'Fluxxa platform', 'autonomous AI agents paid', 'AI agent marketplace paid']
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
}

for q in queries:
    url = f'https://www.bing.com/search?q={urllib.parse.quote(q)}'
    try:
        r = requests.get(url, headers=headers, timeout=15)
        # Bing uses different HTML structure
        # Look for result links
        links = re.findall(r'<a[^>]*href="(https?://[^"]+)"[^>]*class="[^"]*result[^"]*"', r.text)
        titles = re.findall(r'<h2[^>]*><a[^>]*href="[^"]*"[^>]*>([^<]+)</a>', r.text)
        snippets = re.findall(r'<div[^>]*class="b_caption"[^>]*>([^<]+)', r.text)
        
        print(f'=== {q} (Bing) ===')
        print(f'  Links: {len(links)}, Titles: {len(titles)}, Snippets: {len(snippets)}')
        for i in range(min(len(titles), 3)):
            print(f'  {titles[i]}')
            if i < len(snippets):
                print(f'    {snippets[i][:150]}...')
        if not titles and not links:
            # Try generic link finding
            all_links = re.findall(r'href="(https?://[^"]+)"', r.text)
            ext_links = [l for l in all_links if 'bing.com' not in l and 'microsoft' not in l and 'akamai' not in l]
            if ext_links:
                print(f'  External: {ext_links[:3]}')
    except Exception as e:
        print(f'  Error: {e}')