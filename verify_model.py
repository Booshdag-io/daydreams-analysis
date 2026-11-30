#!/usr/bin/env python3
"""Verificar que mi modelo de conflictos coincide con el oráculo"""
import json
import random
import urllib.request

# Cargar seed
with open('C:\\Users\\dyate\\Pictures\\Open Code $$\\seed367.json') as f:
    seed_words = [tuple(int(c) for c in w) for w in json.load(f)]

# Modelo local
ALPHABET = list(range(7))
FORBIDDEN = {0, 3, 4}
ALL_WORDS = [(a,b,c,d,e) for a in ALPHABET for b in ALPHABET for c in ALPHABET for d in ALPHABET for e in ALPHABET]
WORD_TO_IDX = {w: i for i, w in enumerate(ALL_WORDS)}
DIFFS = [d for d in [(a,b,c,d,e) for a in FORBIDDEN for b in FORBIDDEN for c in FORBIDDEN for d in FORBIDDEN for e in FORBIDDEN] if d != (0,0,0,0,0)]

def local_conflict(w1, w2):
    diff = tuple((w1[k] - w2[k]) % 7 for k in range(5))
    return all(c in FORBIDDEN for c in diff) and diff != (0,0,0,0,0)

def oracle_conflict(w1, w2):
    payload = json.dumps({
        'jsonrpc': '2.0', 'id': 1,
        'method': 'tools/call',
        'params': {'name': 'verify_mod7_codebook', 'arguments': {'words': [list(w1), list(w2)]}}
    }).encode()
    req = urllib.request.Request(
        'https://stellarator.site/mcp/oracle',
        data=payload,
        headers={'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream', 'User-Agent': 'Mozilla/5.0'}
    )
    resp = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
    return json.loads(resp['result']['content'][0]['text'])['collisions'] > 0

# Test pares aleatorios del seed
print("Verificando modelo local vs oráculo en pares del seed...")
mismatches = 0
for _ in range(30):
    i, j = random.sample(range(367), 2)
    w1, w2 = seed_words[i], seed_words[j]
    local = local_conflict(w1, w2)
    oracle = oracle_conflict(w1, w2)
    if local != oracle:
        mismatches += 1
        diff = tuple((w1[k] - w2[k]) % 7 for k in range(5))
        print(f"MISMATCH: {w1} vs {w2} diff={diff} local={local} oracle={oracle}")
    else:
        diff = tuple((w1[k] - w2[k]) % 7 for k in range(5))
        if local:  # solo mostrar conflictos
            print(f"  Conflict: {w1} vs {w2} diff={diff}")

print(f"Mismatches: {mismatches}/30")

# Test pares específicos que mi solver pudo haber agregado
print("\nTestando candidatos típicos...")
# El seed tiene diferencias de un solo canal en {1,6} (equivale a 1,6 mod 7 = 1,-1)
# Ver qué palabras podrían agregarse sin conflicto local
candidate = (0,0,0,0,1)
conflicts_with_seed = sum(1 for w in seed_words if local_conflict(candidate, w))
print(f"Candidato (0,0,0,0,1) conflictos con seed: {conflicts_with_seed}")