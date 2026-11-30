#!/usr/bin/env python3
"""Depurar solución ternaria - encontrar los 4 triples colineales"""
import json
import itertools
import urllib.request

with open('solution_513.json') as f:
    vecs = [tuple(int(c) for c in v) for v in json.load(f)]

print(f"Total vectores: {len(vecs)}")
print(f"Únicos: {len(set(vecs))}")

ALL_VECTORS = list(itertools.product(range(3), repeat=8))
VEC_TO_IDX = {v: i for i, v in enumerate(ALL_VECTORS)}

vec_idx = {VEC_TO_IDX[v] for v in vecs}

# Buscar todos los triples colineales
collinear = []
for i in vec_idx:
    u = ALL_VECTORS[i]
    for j in vec_idx:
        if j <= i:
            continue
        v = ALL_VECTORS[j]
        w = tuple((-u[k] - v[k]) % 3 for k in range(8))
        w_idx = VEC_TO_IDX[w]
        if w_idx in vec_idx and w_idx != i and w_idx != j:
            triple = tuple(sorted([i, j, w_idx]))
            if triple not in collinear:
                collinear.append(triple)

print(f"Triples colineales encontrados localmente: {len(collinear)}")
for t in collinear:
    print(f"  {ALL_VECTORS[t[0]]} + {ALL_VECTORS[t[1]]} + {ALL_VECTORS[t[2]]} = 0")