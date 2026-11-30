import requests
import urllib.parse

# Try using Bing's HTML search (but it might require more complex handling)
# Let's try a simpler approach - search via a public API or use a different method

# Try Startpage
queries = ['AgentHansa', 'Fluxxa AI', 'Fluxxa platform']
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
}

for q in queries:
    url = f'https://www.startpage.com/sp/search?q={urllib.parse.quote(q)}'
    try:
        r = requests.get(url, headers=headers, timeout=15)
        import re
        # Try to find results
        links = re.findall(r'href="(https?://[^"]+)"', r.text)
        titles = re.findall(r'class="w-gl__result-title"[^>]*>([^<]+)', r.text)
        print(f'=== {q} (Startpage) ===')
        print(f'  Links: {len(links)}, Titles: {len(titles)}')
        for link in links[:5]:
            if 'startpage' not in link:
                print(f'  {link}')
    except Exception as e:
        print(f'  Error: {e}')

# Try another approach - just fetch a known page to see if network works
print('\n=== Testing connectivity ===')
try:
    r = requests.get('https://httpbin.org/get', headers=headers, timeout=10)
    print(f'httpbin: {r.status_code}')
except Exception as e:
    print(f'httpbin error: {e}')