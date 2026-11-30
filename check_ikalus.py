#!/usr/bin/env python3
import urllib.request, json
try:
    data = urllib.request.urlopen('https://api.github.com/repos/Ikalus1988/MisakaNet/issues?state=open', timeout=15).read().decode()
    items = json.loads(data)
    bounty_items = [i for i in items if 'Bounty' in i.get('title', '')]
    for i in bounty_items[:3]:
        print(f'Title: {i.get("title")}')
        print(f'Number: {i.get("number")}')
        print(f'URL: {i.get("html_url")}')
        body = i.get('body','')[:500]
        print(f'Body: {body}')
        print('='*50)
except Exception as e:
    print(f'Error: {e}')