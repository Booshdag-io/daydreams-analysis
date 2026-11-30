#!/usr/bin/env python3
import urllib.request, json
try:
    data = urllib.request.urlopen('https://api.github.com/repos/zhangjiayang6835-cyber/bounty-plaza/issues?state=open', timeout=15).read().decode()
    items = json.loads(data)
    print(f'Total open issues: {len(items)}')
    for i in items[:15]:
        title = i.get('title', 'N/A')[:70]
        url = i.get('html_url', 'N/A')
        print(f'{title}')
        print(f'URL: {url}')
        print('='*50)
except Exception as e:
    print(f'Error: {e}')