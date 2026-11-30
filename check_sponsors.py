#!/usr/bin/env python3
import urllib.request, json
try:
    data = urllib.request.urlopen('https://api.github.com/repos/Ikalus1988/MisakaNet/sponsorships', timeout=15).read().decode()
    sponsors = json.loads(data)
    print(f'Sponsors count: {len(sponsors)}')
    for s in sponsors[:5]:
        sponsor = s.get('sponsor', {}).get('login')
        print(f"Sponsor: {sponsor}")
except Exception as e:
    print(f'Error: {e}')