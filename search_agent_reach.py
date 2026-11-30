#!/usr/bin/env python3
import urllib.request, json
# Search for agent-reach in MisakaNet
try:
    data = urllib.request.urlopen('https://api.github.com/search/code?q=agent-reach+repo:Ikalus1988/MisakaNet', timeout=15).read().decode()
    items = json.loads(data).get('items', [])[:10]
    for i in items:
        print(f"Path: {i.get('path', 'N/A')}")
except Exception as e:
    print(f'Error: {e}')