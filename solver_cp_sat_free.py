#!/usr/bin/env python3
"""
CP-SAT para Mod-7 SIN fijar seed - buscar CUALQUIER conjunto >=368.
Usa el seed como hint inicial.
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

DIFFS = [d for d in product(FORBIDDEN, repeat=5) if d != (0,0,0,0,0)]

conflicts = []
for i, w in enumerate(ALL_WORDS):
    for d in DIFFS:
        w2 = tuple((w[k] + d[k]) % 7 for k in range(5))
        j = WORD_TO_IDX[w2]
        if i < j:
            conflicts.append((i, j))

print(f"Palabras: {len(ALL_WORDS)}, Conflictos: {len(conflicts)}")

model = cp_model.CpModel()
x = [model.NewBoolVar(f"x_{i}") for i in range(len(ALL_WORDS))]

for i, j in conflicts:
    model.Add(x[i] + x[j] <= 1)

# Objetivo: maximizar, pero primero buscamos factibilidad >= 368
# Añadir constraint: suma >= 368
model.Add(sum(x) >= 368)

# Hint: seed
seed_idx = {WORD_TO_IDX[w] for w in seed_words}
for idx in seed_idx:
    model.AddHint(x[idx], 1)

solver = cp_model.CpSolver()
solver.parameters.max_time_in_seconds = 300
solver.parameters.num_search_workers = 8
solver.parameters.log_search_progress = True

print("\nBuscando solución >= 368 (sin seed fijo)...")
start = time.time()
status = solver.Solve(model)
elapsed = time.time() - start

print(f"\nTiempo: {elapsed:.1f}s")
print(f"Status: {solver.StatusName(status)}")

if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    solution = [i for i in range(len(ALL_WORDS)) if solver.Value(x[i]) == 1]
    print(f"Tamaño solución: {len(solution)}")
    print(f"Objetivo: {solver.ObjectiveValue()}")
    
    result = [ALL_WORDS[i] for i in sorted(solution)]
    with open('solution_368.json', 'w') as f:
        json.dump([''.join(str(c) for c in w) for w in result], f)
    print("¡SOLUCIÓN >= 368 GUARDADA!")
    
    # Verificar cuántas del seed original se mantienen
    overlap = len(set(solution) & seed_idx)
    print(f"Palabras del seed original mantenidas: {overlap}/367")
    print(f"Nuevas palabras: {len(solution) - overlap}")
else:
    print("No se encontró solución >= 368 en 300s")
    # Intentar con objective maximize
    print("\n--- Intentando maximizar ---")
    model2 = cp_model.CpModel()
    x2 = [model2.NewBoolVar(f"x_{i}") for i in range(len(ALL_WORDS))]
    for i, j in conflicts:
        model2.Add(x2[i] + x2[j] <= 1)
    model2.Maximize(sum(x2))
    for idx in seed_idx:
        model2.AddHint(x2[idx], 1)
    
    solver2 = cp_model.CpSolver()
    solver2.parameters.max_time_in_seconds = 300
    solver2.parameters.num_search_workers = 8
    solver2.parameters.log_search_progress = True
    
    status2 = solver2.Solve(model2)
    print(f"Status: {solver2.StatusName(status2)}")
    print(f"Objetivo: {solver2.ObjectiveValue()}")
    
    if status2 in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        solution = [i for i in range(len(ALL_WORDS)) if solver2.Value(x2[i]) == 1]
        print(f"Tamaño: {len(solution)}")
        if len(solution) >= 368:
            result = [ALL_WORDS[i] for i in sorted(solution)]
            with open('solution_368.json', 'w') as f:
                json.dump([''.join(str(c) for c in w) for w in result], f)
            print("¡SOLUCIÓN >= 368 GUARDADA!")