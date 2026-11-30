#!/usr/bin/env python3
import urllib.request, json
try:
    data = urllib.request.urlopen('https://api.github.com/search/issues?q=label%3Abounty+is%3Aopen&per_page=30', timeout=15).read().decode()
    items = json.loads(data).get('items', [])[:10]
    for i in items:
        title = i.get('title', 'N/A')[:70]
        url = i.get('html_url', 'N/A')
        print(f"{title}... | {url}")
except Exception as e:
    print(f'Error: {e}')