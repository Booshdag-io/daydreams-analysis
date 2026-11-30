#!/usr/bin/env python3
"""
Solver local para Mod-7 Codebook: encontrar >=368 palabras en {0..6}^5
sin conflictos bajo diff en {0,3,4}^5.
Usa oráculo MCP solo para verificación final.
"""
import json
import random
import time
from itertools import product

# Cargar seed
with open('C:\\Users\\dyate\\Pictures\\Open Code $$\\seed367.json') as f:
    seed_words = [tuple(int(c) for c in w) for w in json.load(f)]

# Constantes
ALPHABET = list(range(7))
FORBIDDEN = {0, 3, 4}
ALL_WORDS = list(product(ALPHABET, repeat=5))  # 16807
WORD_TO_IDX = {w: i for i, w in enumerate(ALL_WORDS)}

# Precomputar vecinos de conflicto (diferencias en {0,3,4}^5 \ {0})
# Para cada palabra, qué otras palabras colisionan con ella
CONFLICT_MASK = [set() for _ in range(len(ALL_WORDS))]
DIFFS = [d for d in product(FORBIDDEN, repeat=5) if d != (0,0,0,0,0)]

print(f"Diferencias prohibidas: {len(DIFFS)}")

for i, w in enumerate(ALL_WORDS):
    for d in DIFFS:
        w2 = tuple((w[k] + d[k]) % 7 for k in range(5))
        CONFLICT_MASK[i].add(WORD_TO_IDX[w2])

print("Grafo de conflictos construido")

# Verificar que el seed es válido
def check_set(words_set):
    """words_set es set de indices"""
    for i in words_set:
        for j in words_set:
            if i != j and j in CONFLICT_MASK[i]:
                return False, (i, j)
    return True, None

seed_idx = {WORD_TO_IDX[w] for w in seed_words}
valid, conflict = check_set(seed_idx)
print(f"Seed válido: {valid}, tamaño: {len(seed_idx)}")

# Función para encontrar candidatos que se pueden agregar
def find_addable(words_set):
    """Retorna palabras que no colisionan con ninguna en words_set"""
    blocked = set()
    for i in words_set:
        blocked.update(CONFLICT_MASK[i])
    blocked.update(words_set)
    return [i for i in range(len(ALL_WORDS)) if i not in blocked]

# Greedy extend: intentar agregar palabras aleatoriamente
def greedy_extend(base_set, iterations=1000):
    best = set(base_set)
    for _ in range(iterations):
        current = set(base_set)
        addable = find_addable(current)
        random.shuffle(addable)
        for w in addable:
            current.add(w)
            addable = find_addable(current)
        if len(current) > len(best):
            best = current
            print(f"Nuevo mejor: {len(best)}")
    return best

# Destroy and repair
def destroy_repair(base_set, destroy_k=10, repair_iterations=100):
    """Quita k palabras, intenta reconstruir mejor"""
    base_list = list(base_set)
    best = set(base_set)
    
    for iter_num in range(repair_iterations):
        # Destruir: quitar k palabras aleatorias
        to_remove = random.sample(base_list, min(destroy_k, len(base_list)))
        current = set(base_set) - set(to_remove)
        
        # Reparar: greedy
        addable = find_addable(current)
        random.shuffle(addable)
        for w in addable:
            current.add(w)
            addable = find_addable(current)
        
        if len(current) > len(best):
            best = current
            print(f"Iter {iter_num}: Nuevo mejor {len(best)} (quitadas {len(to_remove)})")
            if len(best) >= 368:
                print("¡OBJETIVO ALCANZADO!")
                return best
    
    return best

# Tabu search
def tabu_search(base_set, max_iter=5000, tabu_tenure=50):
    current = set(base_set)
    best = set(current)
    tabu = {}  # palabra -> iteración hasta la que es tabú
    
    for it in range(max_iter):
        addable = find_addable(current)
        if not addable:
            # No se puede agregar nada: forzar intercambio
            # Quitar una palabra aleatoria y volver a intentar
            remove_candidates = list(current)
            random.shuffle(remove_candidates)
            for rem in remove_candidates[:10]:
                new_current = current - {rem}
                new_addable = find_addable(new_current)
                if new_addable:
                    addable = new_addable
                    current = new_current
                    break
            if not addable:
                continue
        
        # Evaluar candidatos: el que deje más opciones futuras
        best_candidate = None
        best_score = -1
        
        for cand in addable[:100]:  # limitar evaluación
            if tabu.get(cand, -1) > it:
                continue
            # Score: cuántas palabras quedarían addable tras agregarlo
            new_blocked = CONFLICT_MASK[cand] | {cand}
            remaining_addable = len([w for w in addable if w not in new_blocked])
            if remaining_addable > best_score:
                best_score = remaining_addable
                best_candidate = cand
        
        if best_candidate is None:
            # Todos tabú, elegir al azar
            best_candidate = random.choice(addable)
        
        current.add(best_candidate)
        tabu[best_candidate] = it + tabu_tenure
        
        if len(current) > len(best):
            best = set(current)
            print(f"Iter {it}: Mejor = {len(best)}")
            if len(best) >= 368:
                print("¡OBJETIVO ALCANZADO!")
                return best
        
        # Ocasionalmente quitar palabra aleatoria para escapar óptimos locales
        if it % 200 == 0 and len(current) > 350:
            rem = random.choice(list(current))
            current.remove(rem)
    
    return best

# Simulated annealing
def simulated_annealing(base_set, max_iter=10000, start_temp=1.0, end_temp=0.001):
    current = set(base_set)
    best = set(current)
    
    for it in range(max_iter):
        temp = start_temp * (end_temp / start_temp) ** (it / max_iter)
        addable = find_addable(current)
        
        if addable and (not current or random.random() < 0.7):
            # Intentar agregar
            cand = random.choice(addable)
            current.add(cand)
            if len(current) > len(best):
                best = set(current)
                print(f"SA Iter {it}: Mejor = {len(best)}, temp={temp:.4f}")
                if len(best) >= 368:
                    return best
        elif current:
            # Intentar quitar y agregar (intercambio)
            rem = random.choice(list(current))
            new_current = current - {rem}
            new_addable = find_addable(new_current)
            if new_addable:
                cand = random.choice(new_addable)
                new_current.add(cand)
                # Aceptar si mejora o con prob. de Boltzmann
                delta = len(new_current) - len(current)
                if delta >= 0 or random.random() < 2.718 ** (delta / temp):
                    current = new_current
                    if len(current) > len(best):
                        best = set(current)
                        print(f"SA Iter {it}: Mejor = {len(best)} (swap)")
                        if len(best) >= 368:
                            return best
    
    return best

if __name__ == "__main__":
    print("=== Iniciando búsqueda ===")
    
    # 1. Greedy extend desde seed
    print("\n--- Greedy extend ---")
    best = greedy_extend(seed_idx, 100)
    print(f"Mejor tras greedy: {len(best)}")
    
    # 2. Destroy and repair
    print("\n--- Destroy and Repair ---")
    best = destroy_repair(best, destroy_k=15, repair_iterations=200)
    print(f"Mejor tras D&R: {len(best)}")
    
    if len(best) >= 368:
        # Exportar
        result_words = [ALL_WORDS[i] for i in sorted(best)]
        with open('solution_368.json', 'w') as f:
            json.dump([''.join(str(c) for c in w) for w in result_words], f)
        print("Solución guardada en solution_368.json")
    else:
        # 3. Tabu search
        print("\n--- Tabu Search ---")
        best = tabu_search(best, max_iter=2000)
        print(f"Mejor tras Tabu: {len(best)}")
        
        if len(best) >= 368:
            result_words = [ALL_WORDS[i] for i in sorted(best)]
            with open('solution_368.json', 'w') as f:
                json.dump([''.join(str(c) for c in w) for w in result_words], f)
            print("Solución guardada en solution_368.json")
        else:
            # 4. Simulated annealing
            print("\n--- Simulated Annealing ---")
            best = simulated_annealing(best, max_iter=5000)
            print(f"Mejor tras SA: {len(best)}")
            
            if len(best) >= 368:
                result_words = [ALL_WORDS[i] for i in sorted(best)]
                with open('solution_368.json', 'w') as f:
                    json.dump([''.join(str(c) for c in w) for w in result_words], f)
                print("Solución guardada en solution_368.json")