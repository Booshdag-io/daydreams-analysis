#!/usr/bin/env python3
import urllib.request, json
try:
    data = urllib.request.urlopen('https://api.algora.io/api/projects?chain=ethereum', timeout=15).read().decode()
    projects = json.loads(data).get('results', [])[:5]
    for p in projects:
        print(f"Project: {p.get('name', 'N/A')}")
        print(f"URL: {p.get('website_url', 'N/A')}")
        print(f"Blockchain: {p.get('blockchain', 'N/A')}")
        print('='*50)
except Exception as e:
    print(f'Error Algora: {e}')