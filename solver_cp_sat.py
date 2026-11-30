#!/usr/bin/env python3
"""
CP-SAT solver para Mod-7 Codebook usando OR-Tools.
Maximizar #palabras sin conflictos (diff en {0,3,4}^5 \ {0}).
Seed fija 367 palabras a 1.
"""
import json
import time
from itertools import product
from ortools.sat.python import cp_model

with open('seed367.json') as f:
    seed_words = [tuple(int(c) for c in w) for w in json.load(f)]

ALPHABET = list(range(7))
FORBIDDEN = {0, 3, 4}
ALL_WORDS = [(a,b,c,d,e) for a in ALPHABET for b in ALPHABET for c in ALPHABET for d in ALPHABET for e in ALPHABET]
WORD_TO_IDX = {w: i for i, w in enumerate(ALL_WORDS)}

# Diferencias prohibidas
DIFFS = [d for d in product(FORBIDDEN, repeat=5) if d != (0,0,0,0,0)]

# Construir conflictos: solo pares con i < j para evitar duplicados
conflicts = []
for i, w in enumerate(ALL_WORDS):
    for d in DIFFS:
        w2 = tuple((w[k] + d[k]) % 7 for k in range(5))
        j = WORD_TO_IDX[w2]
        if i < j:
            conflicts.append((i, j))

print(f"Total palabras: {len(ALL_WORDS)}")
print(f"Total conflictos: {len(conflicts)}")
print(f"Seed size: {len(seed_words)}")

seed_idx = {WORD_TO_IDX[w] for w in seed_words}

# Modelo CP-SAT
model = cp_model.CpModel()

# Variables
x = [model.NewBoolVar(f"x_{i}") for i in range(len(ALL_WORDS))]

# Restricciones de conflicto: x_i + x_j <= 1
for i, j in conflicts:
    model.Add(x[i] + x[j] <= 1)

# Fijar seed a 1
for idx in seed_idx:
    model.Add(x[idx] == 1)

# Objetivo: maximizar suma
model.Maximize(sum(x))

# Resolver con límite de tiempo
solver = cp_model.CpSolver()
solver.parameters.max_time_in_seconds = 300
solver.parameters.num_search_workers = 8
solver.parameters.log_search_progress = True

print("\nResolviendo CP-SAT (300s max)...")
start = time.time()
status = solver.Solve(model)
elapsed = time.time() - start

print(f"\nTiempo: {elapsed:.1f}s")
print(f"Status: {solver.StatusName(status)}")

if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    solution = [i for i in range(len(ALL_WORDS)) if solver.Value(x[i]) == 1]
    print(f"Tamaño solución: {len(solution)}")
    print(f"Objetivo: {solver.ObjectiveValue()}")
    
    if len(solution) >= 368:
        result = [ALL_WORDS[i] for i in sorted(solution)]
        with open('solution_368.json', 'w') as f:
            json.dump([''.join(str(c) for c in w) for w in result], f)
        print("¡SOLUCIÓN >= 368 GUARDADA!")
    else:
        print(f"Mejor encontrado: {len(solution)} (aún < 368)")
else:
    print("No se encontró solución factible")