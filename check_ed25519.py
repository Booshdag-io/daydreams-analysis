#!/usr/bin/env python3
import urllib.request, json
try:
    data = urllib.request.urlopen('https://api.github.com/repos/IES-BoilerRoom/ed25519-ct-limb-verifier/issues/2', timeout=15).read().decode()
    item = json.loads(data)
    print(f'Title: {item.get("title")}')
    print(f'Body: {item.get("body", "N/A")[:2500]}')
except Exception as e:
    print(f'Error: {e}')