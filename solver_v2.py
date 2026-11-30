#!/usr/bin/env python3
"""
Solver corregido: destroy-and-repair con verificación estricta
"""
import json
import random
import time
from itertools import product

with open('seed367.json') as f:
    seed_words = [tuple(int(c) for c in w) for w in json.load(f)]

ALPHABET = list(range(7))
FORBIDDEN = {0, 3, 4}
ALL_WORDS = [(a,b,c,d,e) for a in ALPHABET for b in ALPHABET for c in ALPHABET for d in ALPHABET for e in ALPHABET]
WORD_TO_IDX = {w: i for i, w in enumerate(ALL_WORDS)}

# Precomputar conflictos: para cada palabra, set de palabras que colisionan
DIFFS = [d for d in product(FORBIDDEN, repeat=5) if d != (0,0,0,0,0)]
print(f"Diferencias prohibidas: {len(DIFFS)}")  # 3^5 - 1 = 242

CONFLICT = [set() for _ in range(len(ALL_WORDS))]
for i, w in enumerate(ALL_WORDS):
    for d in DIFFS:
        w2 = tuple((w[k] + d[k]) % 7 for k in range(5))
        CONFLICT[i].add(WORD_TO_IDX[w2])

print("Grafo construido")

seed_idx = {WORD_TO_IDX[w] for w in seed_words}

def is_valid(words_set):
    for i in words_set:
        if words_set & CONFLICT[i]:
            return False
    return True

print(f"Seed válido: {is_valid(seed_idx)}")

def get_addable(words_set):
    blocked = set(words_set)
    for i in words_set:
        blocked.update(CONFLICT[i])
    return [i for i in range(len(ALL_WORDS)) if i not in blocked]

# Destroy and repair corregido
def destroy_repair(base_set, destroy_k=12, iterations=500):
    base_list = list(base_set)
    best = set(base_set)
    best_size = len(best)
    
    for it in range(iterations):
        # Destruir
        to_remove = random.sample(base_list, min(destroy_k, len(base_list)))
        current = set(base_set) - set(to_remove)
        
        # Reparar: greedy con verificación
        while True:
            addable = get_addable(current)
            if not addable:
                break
            # Elegir candidato que bloquee menos
            best_cand = None
            min_block = float('inf')
            for cand in random.sample(addable, min(50, len(addable))):
                new_blocked = len((CONFLICT[cand] | {cand}) - set(current))
                if new_blocked < min_block:
                    min_block = new_blocked
                    best_cand = cand
            if best_cand is None:
                best_cand = random.choice(addable)
            current.add(best_cand)
        
        if len(current) > best_size:
            best = set(current)
            best_size = len(best)
            print(f"Iter {it}: Nuevo mejor = {best_size} (quitadas {len(to_remove)})")
            if best_size >= 368:
                print("¡OBJETIVO ALCANZADO!")
                return best
    
    return best

# Tabu search
def tabu_search(base_set, max_iter=3000, tabu_tenure=80):
    current = set(base_set)
    best = set(current)
    tabu = {}
    
    for it in range(max_iter):
        addable = get_addable(current)
        
        if not addable:
            # Forzar intercambio
            for rem in random.sample(list(current), min(5, len(current))):
                new_c = current - {rem}
                new_a = get_addable(new_c)
                if new_a:
                    current = new_c
                    addable = new_a
                    break
            if not addable:
                continue
        
        # Evaluar candidatos no tabú
        best_cand = None
        best_score = -1
        for cand in random.sample(addable, min(80, len(addable))):
            if tabu.get(cand, -1) > it:
                continue
            # Score: - (palabras que bloquea que están en addable)
            blocked_new = CONFLICT[cand] | {cand}
            score = -sum(1 for a in addable if a in blocked_new)
            if score > best_score:
                best_score = score
                best_cand = cand
        
        if best_cand is None:
            best_cand = random.choice(addable)
        
        current.add(best_cand)
        tabu[best_cand] = it + tabu_tenure
        
        if len(current) > len(best):
            best = set(current)
            print(f"Tabu Iter {it}: Mejor = {len(best)}")
            if len(best) >= 368:
                return best
        
        # Diversificación
        if it % 300 == 0 and len(current) > 350:
            rem = random.choice(list(current))
            current.remove(rem)
    
    return best

if __name__ == "__main__":
    print("=== Búsqueda v2 ===")
    
    # D&R
    print("\n--- Destroy and Repair ---")
    best = destroy_repair(seed_idx, destroy_k=15, iterations=300)
    print(f"Mejor D&R: {len(best)}")
    
    if len(best) >= 368:
        result = [ALL_WORDS[i] for i in sorted(best)]
        with open('solution_368.json', 'w') as f:
            json.dump([''.join(str(c) for c in w) for w in result], f)
        print("Solución guardada")
    else:
        print("\n--- Tabu Search ---")
        best = tabu_search(best, max_iter=2000)
        print(f"Mejor Tabu: {len(best)}")
        
        if len(best) >= 368:
            result = [ALL_WORDS[i] for i in sorted(best)]
            with open('solution_368.json', 'w') as f:
                json.dump([''.join(str(c) for c in w) for w in result], f)
            print("Solución guardada")