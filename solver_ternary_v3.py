#!/usr/bin/env python3
"""
Solver ternario corregido: verificación completa tras cada rebuild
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

def is_valid_set(words_set):
    """Verificación completa O(n^2)"""
    for u_idx in words_set:
        u = ALL_VECTORS[u_idx]
        for v_idx in words_set:
            if v_idx <= u_idx:
                continue
            v = ALL_VECTORS[v_idx]
            w = tuple((-u[k] - v[k]) % 3 for k in range(8))
            w_idx = VEC_TO_IDX[w]
            if w_idx in words_set and w_idx != u_idx and w_idx != v_idx:
                return False
    return True

def get_addable(words_set):
    """Vectores que se pueden agregar SIN crear triples con words_set"""
    addable = []
    for v_idx in range(len(ALL_VECTORS)):
        if v_idx in words_set:
            continue
        # Verificar que v_idx no forma triple con NINGÚN par en words_set
        v = ALL_VECTORS[v_idx]
        ok = True
        for u_idx in words_set:
            u = ALL_VECTORS[u_idx]
            w = tuple((-u[k] - v[k]) % 3 for k in range(8))
            w_idx = VEC_TO_IDX[w]
            if w_idx in words_set and w_idx != u_idx:
                ok = False
                break
        if ok:
            addable.append(v_idx)
    return addable

# Verificar seed
print(f"Seed válido: {is_valid_set(seed_idx)}")

# Destroy and Repair con verificación completa
def destroy_repair(base_set, destroy_k=25, iterations=500):
    base_list = list(base_set)
    best = set(base_set)
    best_size = len(best)
    
    for it in range(iterations):
        to_remove = random.sample(base_list, min(destroy_k, len(base_list)))
        current = base_set - set(to_remove)
        
        # Rebuild greedy con verificación tras cada adición
        while True:
            addable = get_addable(current)
            if not addable:
                break
            
            # Probar candidatos: el que deje más opciones futuras
            best_cand = None
            best_future = -1
            for cand in random.sample(addable, min(30, len(addable))):
                test_set = current | {cand}
                if is_valid_set(test_set):
                    future = len(get_addable(test_set))
                    if future > best_future:
                        best_future = future
                        best_cand = cand
            
            if best_cand is None:
                # Fallback: primer válido
                for cand in addable:
                    test_set = current | {cand}
                    if is_valid_set(test_set):
                        best_cand = cand
                        break
            
            if best_cand is None:
                break
            
            current.add(best_cand)
        
        if len(current) > best_size:
            if is_valid_set(current):
                best = set(current)
                best_size = len(best)
                print(f"D&R {it}: {best_size} (rm={len(to_remove)})")
                if best_size >= 513:
                    return best
            else:
                print(f"  WARN: conjunto inválido descartado")
    
    return best

# SA con verificación completa
def simulated_annealing(base_set, max_iter=10000):
    current = set(base_set)
    best = set(current)
    
    for it in range(max_iter):
        temp = 2.0 * (0.001 / 2.0) ** (it / max_iter)
        addable = get_addable(current)
        
        if addable and random.random() < 0.6:
            cand = random.choice(addable)
            test = current | {cand}
            if is_valid_set(test):
                current = test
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
                best_cand = max(new_addable[:20], 
                    key=lambda c: -len(get_addable(new_current | {c})) if is_valid_set(new_current | {c}) else -999)
                test = new_current | {best_cand}
                if not is_valid_set(test):
                    new_addable.remove(best_cand)
                    continue
                new_current = test
            
            delta = len(new_current) - len(current)
            if delta >= 0 or random.random() < 2.718 ** (delta / temp):
                current = new_current
                if len(current) > len(best):
                    best = set(current)
                    print(f"SA {it}: swap -> {len(best)} (d={delta})")
                    if len(best) >= 513:
                        return best
        
        if it % 3000 == 0 and it > 0 and len(current) < 500:
            keep = random.sample(list(current), min(400, len(current)))
            current = set(keep)
            print(f"SA {it}: KICK -> {len(current)}")
    
    return best

if __name__ == "__main__":
    print("\n=== Destroy and Repair (verificado) ===")
    best = destroy_repair(seed_idx, destroy_k=30, iterations=300)
    print(f"Mejor D&R: {len(best)}, válido: {is_valid_set(best)}")
    
    if len(best) >= 513:
        result = [ALL_VECTORS[i] for i in sorted(best)]
        with open('solution_513.json', 'w') as f:
            json.dump([''.join(str(c) for c in v) for v in result], f)
        print("Solución guardada")
    else:
        print("\n=== Simulated Annealing ===")
        best = simulated_annealing(best, max_iter=8000)
        print(f"Mejor SA: {len(best)}, válido: {is_valid_set(best)}")
        
        if len(best) >= 513:
            result = [ALL_VECTORS[i] for i in sorted(best)]
            with open('solution_513.json', 'w') as f:
                json.dump([''.join(str(c) for c in v) for v in result], f)
            print("Solución guardada")