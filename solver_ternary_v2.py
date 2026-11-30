#!/usr/bin/env python3
"""
Solver optimizado para Ternary Phase Array - verificación on-the-fly O(n)
"""
import json
import itertools
import random
import time

with open('seed512.json') as f:
    seed_vecs = [tuple(int(c) for c in v) for v in json.load(f)]

ALL_VECTORS = list(itertools.product(range(3), repeat=8))
VEC_TO_IDX = {v: i for i, v in enumerate(ALL_VECTORS)}

seed_idx = {VEC_TO_IDX[v] for v in seed_vecs}
print(f"Seed: {len(seed_idx)}")

# Verificación on-the-fly: agregar x a words_set crea triple colineal?
def creates_collinear(x_idx, words_set):
    x = ALL_VECTORS[x_idx]
    for u_idx in words_set:
        u = ALL_VECTORS[u_idx]
        # v = -u - x mod 3
        v = tuple((-u[k] - x[k]) % 3 for k in range(8))
        v_idx = VEC_TO_IDX[v]
        if v_idx in words_set and v_idx != u_idx:
            return True
    return False

def get_addable(words_set):
    addable = []
    for v_idx in range(len(ALL_VECTORS)):
        if v_idx in words_set:
            continue
        if not creates_collinear(v_idx, words_set):
            addable.append(v_idx)
    return addable

# Verificar seed
def verify_set(words_set):
    for u_idx in words_set:
        u = ALL_VECTORS[u_idx]
        for v_idx in words_set:
            if v_idx <= u_idx:
                continue
            v = ALL_VECTORS[v_idx]
            w = tuple((-u[k] - v[k]) % 3 for k in range(8))
            w_idx = VEC_TO_IDX[w]
            if w_idx in words_set and w_idx != u_idx and w_idx != v_idx:
                return False, (u_idx, v_idx, w_idx)
    return True, None

valid, _ = verify_set(seed_idx)
print(f"Seed válido: {valid}")

addable = get_addable(seed_idx)
print(f"Vectores agregables directos: {len(addable)}")

if addable:
    for cand_idx in addable[:3]:
        test = seed_idx | {cand_idx}
        print(f"  {ALL_VECTORS[cand_idx]}: ok local")

# Destroy and Repair optimizado
def destroy_repair(base_set, destroy_k=20, iterations=300):
    base_list = list(base_set)
    best = set(base_set)
    best_size = len(best)
    
    for it in range(iterations):
        to_remove = random.sample(base_list, min(destroy_k, len(base_list)))
        current = base_set - set(to_remove)
        
        # Reconstrucción greedy con orden aleatorio
        addable = get_addable(current)
        random.shuffle(addable)
        for cand in addable:
            current.add(cand)
            addable = get_addable(current)  # Recalcular
        
        if len(current) > best_size:
            best = set(current)
            best_size = len(best)
            print(f"D&R {it}: {best_size} (rm={len(to_remove)})")
            if best_size >= 513:
                return best
    
    return best

# SA con vecindad de intercambio
def simulated_annealing(base_set, max_iter=15000):
    current = set(base_set)
    best = set(current)
    
    for it in range(max_iter):
        temp = 2.0 * (0.001 / 2.0) ** (it / max_iter)
        addable = get_addable(current)
        
        if addable and random.random() < 0.6:
            cand = random.choice(addable)
            current.add(cand)
            if len(current) > len(best):
                best = set(current)
                print(f"SA {it}: +1 -> {len(best)}")
                if len(best) >= 513:
                    return best
        elif current:
            k = random.randint(1, 3)
            to_remove = random.sample(list(current), min(k, len(current)))
            new_current = current - set(to_remove)
            
            # Rebuild
            while True:
                new_addable = get_addable(new_current)
                if not new_addable:
                    break
                # Elegir el que maximice opciones futuras
                best_cand = max(new_addable[:25], 
                    key=lambda c: -len(get_addable(new_current | {c})))
                new_current.add(best_cand)
            
            delta = len(new_current) - len(current)
            if delta >= 0 or random.random() < 2.718 ** (delta / temp):
                current = new_current
                if len(current) > len(best):
                    best = set(current)
                    print(f"SA {it}: swap -> {len(best)} (d={delta})")
                    if len(best) >= 513:
                        return best
        
        # Kick periódico
        if it % 3000 == 0 and it > 0 and len(current) < 500:
            keep = random.sample(list(current), min(400, len(current)))
            current = set(keep)
            print(f"SA {it}: KICK -> {len(current)}")
    
    return best

if __name__ == "__main__":
    print("\n=== Destroy and Repair ===")
    best = destroy_repair(seed_idx, destroy_k=30, iterations=200)
    print(f"Mejor D&R: {len(best)}")
    
    if len(best) >= 513:
        result = [ALL_VECTORS[i] for i in sorted(best)]
        with open('solution_513.json', 'w') as f:
            json.dump([''.join(str(c) for c in v) for v in result], f)
        print("Solución guardada")
    else:
        print("\n=== Simulated Annealing ===")
        best = simulated_annealing(best, max_iter=10000)
        print(f"Mejor SA: {len(best)}")
        
        if len(best) >= 513:
            result = [ALL_VECTORS[i] for i in sorted(best)]
            with open('solution_513.json', 'w') as f:
                json.dump([''.join(str(c) for c in v) for v in result], f)
            print("Solución guardada")