#!/usr/bin/env python3
import itertools
import json
from operator import ge, le

def build_512_phase_array():
    V = list(itertools.product(range(3), repeat=8))
    supp = lambda v: tuple(i for i in range(8) if v[i] != 0)
    refl = lambda v: sum(1 for i in range(1, 4) if v[i] == v[-i])
    w8 = [v for v in V if len(supp(v)) == 8 and ge(refl(v), 2)]
    s16 = {(0,1,2,3),(0,1,2,5),(0,3,6,7),(0,5,6,7),(1,3,4,6),(1,4,5,6),(2,3,4,7),(2,4,5,7)}
    w4a = [v for v in V if supp(v) in s16]
    s8 = {(0,1,2,7),(0,1,2,6),(0,1,3,7),(0,1,6,7),(0,1,5,7),(0,2,3,6),(0,2,6,7),(0,2,5,6),
          (1,2,4,7),(1,2,4,6),(1,3,4,7),(1,4,6,7),(1,4,5,7),(2,3,4,6),(2,4,6,7),(2,4,5,6)}
    w4b = [v for v in V if supp(v) in s8 and refl(v) == 1]
    az = {(0,4,7),(0,2,4),(0,1,4),(0,4,6),(1,2,6),(2,6,7),(1,2,7),(1,6,7)}
    w5 = [v for v in V if tuple(i for i in range(8) if v[i] == 0) in az and le(refl(v), 1)
          and (v[1]*v[7]) % 3 != 1 and (v[2]*v[6]) % 3 != 1]
    return ["".join(str(x) for x in v) for v in (w8 + w4a + w4b + w5)]

if __name__ == "__main__":
    vecs = build_512_phase_array()
    assert len(vecs) == 512 and len(set(vecs)) == 512
    with open('seed512.json', 'w') as f:
        json.dump(vecs, f)
    print(f'Generados {len(vecs)} vectores')
    
    # Verificar con oráculo
    import urllib.request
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
    print(f'Oráculo: valid={result["valid"]}, n={result.get("n", "?")}, collinear={result.get("collinear_triples", "?")}')