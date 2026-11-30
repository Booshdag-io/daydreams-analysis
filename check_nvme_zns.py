#!/usr/bin/env python3
import urllib.request, json
try:
    data = urllib.request.urlopen('https://api.github.com/repos/IES-BoilerRoom/nvme-zns-bch-ecc-simulator/issues/1', timeout=15).read().decode()
    item = json.loads(data)
    print(f'Title: {item.get("title")}')
    print(f'Body: {item.get("body", "N/A")[:3000]}')
except Exception as e:
    print(f'Error: {e}')