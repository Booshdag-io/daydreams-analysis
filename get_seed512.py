#!/usr/bin/env python3
import json
import urllib.request
import re

req = urllib.request.Request('https://stellarator.site/yard/w/spec-mod3-seed', headers={'User-Agent': 'Mozilla/5.0'})
body = urllib.request.urlopen(req, timeout=30).read().decode()

match = re.search(r'\{.*\}', body, re.DOTALL)
if match:
    data = json.loads(match.group())
    with open('seed512.json', 'w') as f:
        json.dump(data['vectors'], f)
    print(f'Guardado seed 512 vectores: {len(data["vectors"])}')
else:
    print('No se encontró JSON')
    print(body[-2000:])