#!/usr/bin/env python3
import json
import urllib.request
import time

tests = [
    ([0,0,0,0,0], [3,0,0,0,0], 'diff=(3,0,0,0,0)'),
    ([0,0,0,0,0], [4,0,0,0,0], 'diff=(4,0,0,0,0)'),
    ([0,0,0,0,0], [3,3,0,0,0], 'diff=(3,3,0,0,0)'),
    ([0,0,0,0,0], [3,4,0,0,0], 'diff=(3,4,0,0,0)'),
    ([0,0,0,0,0], [4,4,0,0,0], 'diff=(4,4,0,0,0)'),
    ([0,0,0,0,0], [3,3,3,0,0], 'diff=(3,3,3,0,0)'),
    ([0,0,0,0,0], [3,3,3,3,0], 'diff=(3,3,3,3,0)'),
    ([0,0,0,0,0], [3,3,3,3,3], 'diff=(3,3,3,3,3)'),
    ([0,0,0,0,0], [0,0,0,0,0], 'diff=(0,0,0,0,0) dup'),
    ([0,0,0,0,0], [1,0,0,0,0], 'diff=(1,0,0,0,0)'),
    ([0,0,0,0,0], [2,0,0,0,0], 'diff=(2,0,0,0,0)'),
    ([0,0,0,0,0], [5,0,0,0,0], 'diff=(5,0,0,0,0)'),
    ([0,0,0,0,0], [6,0,0,0,0], 'diff=(6,0,0,0,0)'),
]

for w1, w2, desc in tests:
    payload = json.dumps({
        'jsonrpc': '2.0', 'id': 1,
        'method': 'tools/call',
        'params': {'name': 'verify_mod7_codebook', 'arguments': {'words': [w1, w2]}}
    }).encode()
    req = urllib.request.Request(
        'https://stellarator.site/mcp/oracle',
        data=payload,
        headers={'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream', 'User-Agent': 'Mozilla/5.0'}
    )
    try:
        resp = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
        result = json.loads(resp['result']['content'][0]['text'])
        print(f'{desc}: collisions={result["collisions"]}, valid={result["valid"]}')
    except Exception as e:
        print(f'{desc}: ERR {e}')
    time.sleep(1.5)