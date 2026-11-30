#!/usr/bin/env python3
import urllib.request, json
try:
    data = urllib.request.urlopen('https://api.github.com/repos/Ikalus1988/MisakaNet/issues/comments/5984', timeout=15).read().decode()
except Exception as e:
    print(f'Comments endpoint: {e}')
# Check issue 5984 for any funded rewards
try:
    data = urllib.request.urlopen('https://api.github.com/repos/Ikalus1988/MisakaNet/issues/5984/lock', timeout=15).read().decode()
    print(f'Locked check: {data}')
except Exception as e:
    print(f'Error: {e}')