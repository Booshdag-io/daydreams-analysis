#!/usr/bin/env python3
"""
Simulated Annealing agresivo con reinicios y movimientos grandes
"""
import json
import random
import math
import time
from itertools import product

with open('seed367.json') as f:
    seed_words = [tuple(int(c) for c in w) for w in json.load(f)]

ALPHABET = list(range(7))
FORBIDDEN = {0, 3, 4}
ALL_WORDS = [(a,b,c,d,e) for a in ALPHABET for b in ALPHABET for c in ALPHABET for d in ALPHABET for e in ALPHABET]
WORD_TO_IDX = {w: i for i, w in enumerate(ALL_WORDS)}

DIFFS = [d for d in product(FORBIDDEN, repeat=5) if d != (0,0,0,0,0)]
CONFLICT = [set() for _ in range(len(ALL_WORDS))]
for i, w in enumerate(ALL_WORDS):
    for d in DIFFS:
        w2 = tuple((w[k] + d[k]) % 7 for k in range(5))
        CONFLICT[i].add(WORD_TO_IDX[w2])

seed_idx = {WORD_TO_IDX[w] for w in seed_words}

def get_addable(words_set):
    blocked = set(words_set)
    for i in words_set:
        blocked.update(CONFLICT[i])
    return [i for i in range(len(ALL_WORDS)) if i not in blocked]

def count_conflicts(words_set):
    """Contar pares en conflicto (para debugging)"""
    count = 0
    for i in words_set:
        for j in words_set:
            if i < j and j in CONFLICT[i]:
                count += 1
    return count

# Simulated Annealing con "kick" fuerte
def sa_strong(base_set, max_iter=20000):
    current = set(base_set)
    best = set(current)
    best_size = len(best)
    
    for it in range(max_iter):
        temp = 2.0 * (0.001 / 2.0) ** (it / max_iter)
        addable = get_addable(current)
        
        if addable and random.random() < 0.6:
            # Agregar
            cand = random.choice(addable)
            current.add(cand)
            if len(current) > best_size:
                best = set(current)
                best_size = len(best)
                print(f"SA {it}: +1 -> {best_size} (temp={temp:.4f})")
                if best_size >= 368:
                    return best
        elif current:
            # Intercambio masivo: quitar k, agregar hasta no poder
            k = random.randint(1, 5)
            to_remove = random.sample(list(current), min(k, len(current)))
            new_current = current - set(to_remove)
            
            # Greedy rebuild
            while True:
                new_addable = get_addable(new_current)
                if not new_addable:
                    break
                # Elegir el que deja más opciones
                best_cand = max(new_addable[:30], key=lambda c: -len(CONFLICT[c] & set(get_addable(new_current | {c}))))
                new_current.add(best_cand)
            
            delta = len(new_current) - len(current)
            if delta >= 0 or random.random() < math.exp(delta / temp):
                current = new_current
                if len(current) > best_size:
                    best = set(current)
                    best_size = len(best)
                    print(f"SA {it}: swap -> {best_size} (delta={delta})")
                    if best_size >= 368:
                        return best
        
        # "Kick" periódico: reinicio parcial
        if it % 2000 == 0 and it > 0 and len(current) < 360:
            # Mantener solo un subconjunto grande aleatorio
            keep = random.sample(list(current), min(300, len(current)))
            current = set(keep)
            print(f"SA {it}: KICK, tamaño={len(current)}")
    
    return best

# Búsqueda por componentes conexas
def find_components(words_set):
    """Encontrar componentes conexas en el grafo de conflictos inducido"""
    visited = set()
    components = []
    for v in words_set:
        if v not in visited:
            comp = set()
            stack = [v]
            while stack:
                u = stack.pop()
                if u in visited:
                    continue
                visited.add(u)
                comp.add(u)
                for w in CONFLICT[u]:
                    if w in words_set and w not in visited:
                        stack.append(w)
            components.append(comp)
    return components

# Estrategia: expandir en subespacios
def subspace_search(base_set):
    """Buscar en subespacios afines"""
    base_list = list(base_set)
    best = set(base_set)
    
    # Probar agregar palabras que son "ortogonales" a clusters
    for attempt in range(10000):
        # Pick random dirección
        dir_vec = tuple(random.choice([1,2,5,6]) for _ in range(5))
        # Pick random base word
        base = random.choice(base_list)
        # Generate line
        candidates = []
        for t in range(1, 7):
            w = tuple((base[k] + t * dir_vec[k]) % 7 for k in range(5))
            if WORD_TO_IDX[w] not in base_set:
                candidates.append(WORD_TO_IDX[w])
        
        # Ver cuáles se pueden agregar
        for cand in candidates:
            if cand not in base_set:
                conflicts = CONFLICT[cand] & base_set
                if not conflicts:
                    # Agregarlo y hacer greedy extend
                    test_set = set(base_set) | {cand}
                    while True:
                        addable = get_addable(test_set)
                        if not addable:
                            break
                        best_cand = max(addable[:20], key=lambda c: -len(CONFLICT[c] & set(get_addable(test_set | {c}))))
                        test_set.add(best_cand)
                    
                    if len(test_set) > len(best):
                        best = test_set
                        print(f"Subspace {attempt}: {len(best)}")
                        if len(best) >= 368:
                            return best
    
    return best

if __name__ == "__main__":
    print("=== SA Fuerte ===")
    best = sa_strong(seed_idx, 15000)
    print(f"Mejor SA: {len(best)}")
    
    if len(best) >= 368:
        result = [ALL_WORDS[i] for i in sorted(best)]
        with open('solution_368.json', 'w') as f:
            json.dump([''.join(str(c) for c in w) for w in result], f)
        print("Solución guardada")
    else:
        print("\n=== Subspace Search ===")
        best = subspace_search(best)
        print(f"Mejor Subspace: {len(best)}")
        
        if len(best) >= 368:
            result = [ALL_WORDS[i] for i in sorted(best)]
            with open('solution_368.json', 'w') as f:
                json.dump([''.join(str(c) for c in w) for w in result], f)
            print("Solución guardada")