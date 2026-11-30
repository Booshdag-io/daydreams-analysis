#!/usr/bin/env python3
import json
import urllib.request

words = json.load(open('solution_368.json'))
W = [tuple(int(c) for c in w) for w in words]

def test_pair(i, j):
    payload = json.dumps({
        'jsonrpc': '2.0',
        'id': 1,
        'method': 'tools/call',
        'params': {
            'name': 'verify_mod7_codebook',
            'arguments': {'words': [list(W[i]), list(W[j])]}
        }
    }).encode()
    req = urllib.request.Request(
        'https://stellarator.site/mcp/oracle',
        data=payload,
        headers={'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream', 'User-Agent': 'Mozilla/5.0'}
    )
    resp = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
    # resp['result']['content'][0]['text'] es un string JSON
    result_text = resp['result']['content'][0]['text']
    return json.loads(result_text)['collisions'] > 0

# Buscar todas las colisiones
collisions = []
for i in range(len(W)):
    for j in range(i+1, len(W)):
        if test_pair(i, j):
            diff = tuple((W[i][k] - W[j][k]) % 7 for k in range(5))
            collisions.append((i, j, W[i], W[j], diff))
            print(f'COLISION: {i}={W[i]} vs {j}={W[j]} diff={diff}')

print(f'Total colisiones: {len(collisions)}')