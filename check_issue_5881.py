#!/usr/bin/env python3
import urllib.request, json
# Check MisakaNet issue for linked questions
try:
    data = urllib.request.urlopen('https://api.github.com/repos/Ikalus1988/MisakaNet/issues/comments/5881', timeout=15).read().decode()
    comments = json.loads(data)
    for c in comments[:5]:
        author = c.get('user', {}).get('login')
        body = c.get('body', 'N/A')[:500]
        print(f"Author: {author}")
        print(f"Body: {body}")
        print('='*50)
except Exception as e:
    print(f'Error: {e}')