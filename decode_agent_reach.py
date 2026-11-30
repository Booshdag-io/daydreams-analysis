#!/usr/bin/env python3
import base64
import urllib.request, json
# Get the content
try:
    data = urllib.request.urlopen('https://api.github.com/repos/Ikalus1988/MisakaNet/contents/lessons/contrib/agent-reach-multi-platform-scraper.md', timeout=15).read().decode()
    item = json.loads(data)
    content_b64 = item.get('content', '')
    content = base64.b64decode(content_b64).decode()
    print(content)
except Exception as e:
    print(f'Error: {e}')