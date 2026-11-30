#!/usr/bin/env python3
"""Diagnostico: descubrir la relacion real de colision del seed de 367 palabras."""
import json
from itertools import product

words = json.load(open('seed367.json'))
W = [tuple(int(c) for c in w) for w in words]
print(f"Palabras: {len(W)}, unicas: {len(set(W))}")

# Todas las diferencias por pares (dirigidas, u-v mod 7)
diffs = set()
n_pairs = 0
for i in range(len(W)):
    for j in range(i+1, len(W)):
        n_pairs += 1
        d = tuple((W[i][k] - W[j][k]) % 7 for k in range(5))
        diffs.add(d)
print(f"Pares: {n_pairs}, diferencias distintas realizadas: {len(diffs)}")

# Interseccion con el modelo A: {0,3,4}^5
FA = set(product([0,3,4], repeat=5))
interA = diffs & FA
print(f"Interseccion con {{0,3,4}}^5 (modelo A): {len(interA)}")
if interA:
    print("  ejemplos:", sorted(interA)[:10])

# Interseccion con modelo B: {3,4}^5 (todos los canales difieren)
FB = set(product([3,4], repeat=5))
interB = diffs & FB
print(f"Interseccion con {{3,4}}^5 (modelo B): {len(interB)}")

# Interseccion con modelo C: {0,3,4}^5 excluyendo vectores con algun 0 en canal... 
# Modelo D: diff con TODOS los canales en {0,3,4} y AL MENOS un canal en {3,4} -> igual a A menos cero
FD = FA - {(0,0,0,0,0)}
interD = diffs & FD
print(f"Interseccion con {{0,3,4}}^5\\{{0}} (modelo D): {len(interD)}")
if interD:
    print("  ejemplos:", sorted(interD)[:10])

# Conteo de diferencias con coordenadas en {0,3,4} por canal - histograma de patrones
# Ver si las diferencias realizadas evitan 3,4 en TODOS los canales simultaneamente
# Estadistica: cuantas diferencias tienen >=1 canal con diff en {1,2,5,6}
allowed_spec = set(product(range(7), repeat=5)) - FA  # todo menos FA
print(f"Diferencias fuera de FA (validas bajo modelo A): {len(diffs - FA)} de {len(diffs)}")

# La verdadera pregunta: que diferencias NO aparecen que si podrian aparecer bajo cada modelo
# Rango de Hoffman para modelo A: ~92 -> imposible. Para modelo B (32-regular): ~6469.
# Conjetura: la relacion real es B o algo intermedio. Verificar: pares con diff de un solo canal en {3,4}
single = [d for d in diffs if sum(1 for c in d if c != 0) == 1]
print(f"Diferencias de un solo canal no cero realizadas: {len(single)}")
print("  ejemplos:", sorted(single)[:15])
