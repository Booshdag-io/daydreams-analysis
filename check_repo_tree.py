#!/usr/bin/env python3
import urllib.request, json
try:
    data = urllib.request.urlopen('https://api.github.com/repos/IES-BoilerRoom/ed25519-ct-limb-verifier/contents/', timeout=15).read().decode()
    items = json.loads(data)
    for i in items[:15]:
        name = i.get('name')
        type_ = i.get('type')
        print(f"{name} - {type_}")
except Exception as e:
    print(f'Error: {e}')