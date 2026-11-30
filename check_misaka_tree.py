#!/usr/bin/env python3
import urllib.request, json
try:
    data = urllib.request.urlopen('https://api.github.com/repos/Ikalus1988/MisakaNet/contents/docs', timeout=15).read().decode()
    items = json.loads(data)
    for item in items[:15]:
        print(f"{item.get('name', 'N/A')} - {item.get('type', 'N/A')}")
except Exception as e:
    print(f'Error: {e}')