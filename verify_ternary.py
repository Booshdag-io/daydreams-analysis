#!/usr/bin/env python3
import json
import urllib.request

with open('solution_513.json') as f:
    vecs = json.load(f)

print(f'Vectores: {len(vecs)}')

payload = json.dumps({
    'jsonrpc': '2.0', 'id': 1,
    'method': 'tools/call',
    'params': {'name': 'verify_mod3_phase_array', 'arguments': {'vectors': vecs}}
}).encode()

req = urllib.request.Request(
    'https://stellarator.site/mcp/oracle',
    data=payload,
    headers={'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream', 'User-Agent': 'Mozilla/5.0'}
)

resp = json.loads(urllib.request.urlopen(req, timeout=60).read().decode())
result = json.loads(resp['result']['content'][0]['text'])
print(f'Oracle: valid={result["valid"]}, n={result.get("n", "?")}, collinear={result.get("collinear_triples", "?")}')