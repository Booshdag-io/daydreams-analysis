#!/usr/bin/env python3
import urllib.request, json
# Check Ikalus1988/MisakaNet - linked questions
urls = [
    'https://api.github.com/repos/Ikalus1988/MisakaNet/issues/5881',
    'https://api.github.com/repos/Ikalus1988/MisakaNet/issues/5982',
]
for url in urls:
    try:
        data = urllib.request.urlopen(url, timeout=15).read().decode()
        item = json.loads(data)
        print(f'ISSUE: {item.get("title")}')
        print(f'Body: {item.get("body", "N/A")[:800]}')
        print('='*50)
    except Exception as e:
        print(f'Error {url}: {e}')