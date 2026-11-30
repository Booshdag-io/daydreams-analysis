#!/usr/bin/env python3
import urllib.request, json
try:
    data = urllib.request.urlopen('https://api.github.com/repos/IES-BoilerRoom/axi4-crossbar-qos-arbiter/issues?state=open', timeout=15).read().decode()
    items = json.loads(data)
    for i in items[:5]:
        title = i.get('title', 'N/A')
        body = i.get('body', '')[:600]
        print(f'Title: {title}')
        print(f'URL: {i.get("html_url")}')
        print(f'Body: {body}')
        print('='*50)
except Exception as e:
    print(f'Error: {e}')