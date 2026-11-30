#!/usr/bin/env python3
"""
Solver para Ternary Phase Array: ≥513 vectores en {0,1,2}^8 sin triples colineales.
Aprovecha estructura algebraica del seed 512.
"""
import json
import itertools
import random
import time
from collections import defaultdict

# Cargar seed
with open('seed512.json') as f:
    seed_vecs = [tuple(int(c) for c in v) for v in json.load(f)]

print(f"Seed cargado: {len(seed_vecs)} vectores")

ALL_VECTORS = list(itertools.product(range(3), repeat=8))
VEC_TO_IDX = {v: i for i, v in enumerate(ALL_VECTORS)}

# Precomputar: para cada par (u,v), el w que completa la línea colineal: u+v+w ≡ 0 => w ≡ -u-v ≡ 2u+2v mod 3
# En F_3, -1 ≡ 2, así que w[k] = (2*u[k] + 2*v[k]) % 3 = (-u[k] - v[k]) % 3
# Triple colineal = {u, v, w} con u+v+w ≡ 0 en cada coordenada

# Para verificación rápida: dado un set S, checkear si agregando x crea triple
def creates_collinear(x, words_set, pair_to_third):
    """words_set es set de indices. pair_to_third[(i,j)] = k tal que i,j,k colineales"""
    for i in words_set:
        # ordenar para lookup
        a, b = (i, VEC_TO_IDX[x]) if i < VEC_TO_IDX[x] else (VEC_TO_IDX[x], i)
        if (a, b) in pair_to_third:
            third = pair_to_third[(a, b)]
            if third in words_set:
                return True
    return False

# Construir mapa par -> tercer elemento
print("Construyendo mapa de colinealidad...")
pair_to_third = {}
for i in range(len(ALL_VECTORS)):
    for j in range(i+1, len(ALL_VECTORS)):
        u = ALL_VECTORS[i]
        v = ALL_VECTORS[j]
        w = tuple((-u[k] - v[k]) % 3 for k in range(8))
        k = VEC_TO_IDX[w]
        if k != i and k != j:
            a, b, c = sorted([i, j, k])
            pair_to_third[(a, b)] = c
            pair_to_third[(a, c)] = b
            pair_to_third[(b, c)] = a

print(f"Mapa construido: {len(pair_to_third)} pares")

seed_idx = {VEC_TO_IDX[v] for v in seed_vecs}
print(f"Seed indices: {len(seed_idx)}")

# Verificar seed
def verify_set(words_set):
    for (a, b), c in pair_to_third.items():
        if a in words_set and b in words_set and c in words_set:
            return False, (a, b, c)
    return True, None

valid, conflict = verify_set(seed_idx)
print(f"Seed válido: {valid}")

# Función para encontrar vectores agregables
def get_addable(words_set):
    addable = []
    for v_idx in range(len(ALL_VECTORS)):
        if v_idx in words_set:
            continue
        if not creates_collinear(ALL_VECTORS[v_idx], words_set, pair_to_third):
            addable.append(v_idx)
    return addable

addable = get_addable(seed_idx)
print(f"Vectores agregables al seed: {len(addable)}")

if addable:
    print("¡Hay vectores agregables directos!")
    # Probar agregar uno y verificar con oráculo
    for cand_idx in addable[:5]:
        test_set = seed_idx | {cand_idx}
        valid, _ = verify_set(test_set)
        print(f"  Candidato {ALL_VECTORS[cand_idx]}: válido local = {valid}")
else:
    print("No hay vectores agregables directos. Necesita destroy-and-repair.")

# Destroy and Repair
def destroy_repair(base_set, destroy_k=20, iterations=200):
    base_list = list(base_set)
    best = set(base_set)
    best_size = len(best)
    
    for it in range(iterations):
        # Destruir k aleatorios
        to_remove = random.sample(base_list, min(destroy_k, len(base_list)))
        current = base_set - set(to_remove)
        
        # Reconstruir greedy
        while True:
            addable = get_addable(current)
            if not addable:
                break
            # Elegir candidato que bloquee menos futuros
            best_cand = None
            min_future_block = float('inf')
            for cand in random.sample(addable, min(30, len(addable))):
                # Simular agregar y ver cuántos quedan agregables
                test_set = current | {cand}
                future_addable = get_addable(test_set)
                if len(future_addable) < min_future_block:
                    min_future_block = len(future_addable)
                    best_cand = cand
            if best_cand is None:
                best_cand = random.choice(addable)
            current.add(best_cand)
        
        if len(current) > best_size:
            best = set(current)
            best_size = len(best)
            print(f"Iter {it}: Nuevo mejor = {best_size} (quitados {len(to_remove)})")
            if best_size >= 513:
                print("¡OBJETIVO ALCANZADO!")
                return best
    
    return best

# Simulated Annealing
def simulated_annealing(base_set, max_iter=10000):
    current = set(base_set)
    best = set(current)
    
    for it in range(max_iter):
        temp = 2.0 * (0.001 / 2.0) ** (it / max_iter)
        addable = get_addable(current)
        
        if addable and random.random() < 0.7:
            cand = random.choice(addable)
            current.add(cand)
            if len(current) > len(best):
                best = set(current)
                print(f"SA {it}: +1 -> {len(best)}")
                if len(best) >= 513:
                    return best
        elif current:
            # Intercambio: quitar 1-3, reconstruir
            k = random.randint(1, 3)
            to_remove = random.sample(list(current), min(k, len(current)))
            new_current = current - set(to_remove)
            
            # Greedy rebuild
            while True:
                new_addable = get_addable(new_current)
                if not new_addable:
                    break
                best_cand = max(new_addable[:20], 
                    key=lambda c: -len(get_addable(new_current | {c})))
                new_current.add(best_cand)
            
            delta = len(new_current) - len(current)
            if delta >= 0 or random.random() < 2.718 ** (delta / temp):
                current = new_current
                if len(current) > len(best):
                    best = set(current)
                    print(f"SA {it}: swap -> {len(best)} (delta={delta})")
                    if len(best) >= 513:
                        return best
    
    return best

if __name__ == "__main__":
    print("\n=== Destroy and Repair ===")
    best = destroy_repair(seed_idx, destroy_k=25, iterations=150)
    print(f"Mejor D&R: {len(best)}")
    
    if len(best) >= 513:
        result = [ALL_VECTORS[i] for i in sorted(best)]
        with open('solution_513.json', 'w') as f:
            json.dump([''.join(str(c) for c in v) for v in result], f)
        print("Solución guardada")
    else:
        print("\n=== Simulated Annealing ===")
        best = simulated_annealing(best, max_iter=8000)
        print(f"Mejor SA: {len(best)}")
        
        if len(best) >= 513:
            result = [ALL_VECTORS[i] for i in sorted(best)]
            with open('solution_513.json', 'w') as f:
                json.dump([''.join(str(c) for c in v) for v in result], f)
            print("Solución guardada")