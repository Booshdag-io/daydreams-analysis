#!/usr/bin/env python3
"""
Destroy-and-Repair / Tabu Search for VAULT-MATH-04
Starting from the 367-word seed, try to repack into 368+ valid codewords.
"""

import random
import time
from collections import defaultdict

# Load the 367-word seed
SEED_TEXT = """00046
00106
00166
00235
00310
00525
00651
01003
01063
01123
01133
01344
01422
01552
01615
02050
02114
02262
02321
02331
02416
02543
02602
03011
03141
03226
03236
03440
03500
03560
04045
04105
04253
04404
04464
04524
04534
05002
05214
05362
05461
05643
06201
06261
06356
06542
06620
06630
10010
10140
10222
10351
10446
10506
10563
10635
11044
11104
11161
11256
11315
11403
11460
11520
11533
12025
12031
12243
12454
12514
12602
12666
13200
13264
13352
13411
13541
13623
13636
14162
14221
14234
14316
14445
14505
14650
15002
15066
15126
15255
15303
15614
16053
16113
16324
16330
16412
16542
16601
16665
20055
20115
20203
20260
20414
20544
20626
20632
21224
21230
21312
21441
21442
21501
21565
21653
22022
22152
22211
22306
22363
22435
22640
23056
23116
23245
23320
23333
23604
23661
24013
24143
24354
24502
24566
24625
24631
25000
25100
25164
25252
25311
25423
25436
25523
25536
26021
26034
26151
26246
26305
26450
26510
26662
30052
30112
30241
30323
30336
30600
30664
31016
31146
31205
31350
31562
31621
31634
32003
32060
32120
32132
32133
32344
32426
32556
32615
33024
33030
33154
33301
33365
33453
33513
33642
34051
34111
34206
34263
34335
34410
34540
34622
35015
35145
35220
35233
35404
35504
35561
35656
36002
36214
36366
36425
36431
36555
36643
40023
40036
40153
40300
40364
40452
40512
40641
41050
41110
41262
41321
41334
41416
41546
41605
42044
42104
42256
42315
42403
42460
42520
42533
43001
43065
43131
43213
43424
43430
43554
43642
44035
44240
44322
44451
44511
44606
44663
45132
45204
45261
45356
45415
45545
45620
46002
46066
46125
46126
46132
46255
46343
46614
50004
50061
50121
50134
50216
50345
50420
50433
50550
51025
51031
51155
51243
51454
51514
51602
51666
52224
52230
52312
52441
52501
52565
52653
53062
53122
53251
53346
53405
53535
53610
54026
54032
54156
54215
54303
54360
54644
55013
55113
55324
55542
55601
55665
56040
56100
56164
56252
56311
56406
56463
56523
56536
60042
60254
60401
60465
60525
60531
60613
61022
61152
61211
61306
61363
61435
61640
62016
62146
62205
62350
62621
62634
63043
63103
63160
63314
63466
63526
63532
63655
64000
64064
64124
64130
64212
64341
64423
64436
64553
65021
65151
65246
65305
65410
65510
65662
66015
66145
66220
66233
66444
66504
66561
66656"""

# Parse seed
seed_words = []
for line in SEED_TEXT.strip().split('\n'):
    line = line.strip()
    if line:
        seed_words.append(tuple(int(c) for c in line))

print(f"Loaded {len(seed_words)} seed words")

# Build all words
all_words = [(a,b,c,d,e) for a in range(7) for b in range(7) for c in range(7) for d in range(7) for e in range(7)]
word_to_idx = {w: i for i, w in enumerate(all_words)}
idx_to_word = {i: w for i, w in enumerate(all_words)}

# Forbidden diffs mod 7
FORBIDDEN = {0, 3, 4}
ALLOWED = {1, 2, 5, 6}

def conflicts(u, v):
    """Return True if u and v conflict (all 5 diffs in {0,3,4})"""
    for k in range(5):
        diff = (u[k] - v[k]) % 7
        if diff not in FORBIDDEN:
            return False
    return True

def is_valid_word(word, word_set):
    """Check if word can be added to word_set without conflicts"""
    for w in word_set:
        if conflicts(word, w):
            return False
    return True

# Build conflict graph
print("Building conflict graph...")
n = len(all_words)
conflict_lists = [[] for _ in range(n)]
for i, u in enumerate(all_words):
    for j, v in enumerate(all_words):
        if i >= j:
            continue
        if conflicts(u, v):
            conflict_lists[i].append(j)
            conflict_lists[j].append(i)

print(f"Graph: {n} vertices, {sum(len(c) for c in conflict_lists)//2} edges")

# Seed indices
seed_indices = {word_to_idx[w] for w in seed_words}
print(f"Seed indices: {len(seed_indices)}")

# Verify seed is valid
for i in seed_indices:
    for j in seed_indices:
        if i < j and j in conflict_lists[i]:
            print(f"ERROR: Seed has conflict between {i} and {j}")
            exit(1)
print("Seed verified: zero internal conflicts")

# Find all words that DON'T conflict with the seed
print("Finding candidates that don't conflict with seed...")
non_conflicting_candidates = []
for i in range(n):
    if i in seed_indices:
        continue
    # Check if i conflicts with any seed word
    conflict_with_seed = False
    for s in seed_indices:
        if s in conflict_lists[i]:
            conflict_with_seed = True
            break
    if not conflict_with_seed:
        non_conflicting_candidates.append(i)

print(f"Words that don't conflict with ANY seed word: {len(non_conflicting_candidates)}")

# These are the only words we could potentially add to the seed
# But seed is 367 and maximal, so this list should be empty (or very small)
# Let's check

if len(non_conflicting_candidates) == 0:
    print("Seed is locally maximal - no single word can be added!")
    print("Need destroy-and-repair: remove some seed words, add more.")
else:
    print(f"Found {len(non_conflicting_candidates)} candidates")
    for idx in non_conflicting_candidates[:10]:
        w = idx_to_word[idx]
        print(f"  {w[0]}{w[1]}{w[2]}{w[3]}{w[4]}")

# ============================================================
# DESTROY-AND-REPAIR STRATEGY
# ============================================================

# Precompute for each word: which seed words it conflicts with
word_conflicts_with_seed = {}
for i in range(n):
    if i in seed_indices:
        continue
    conflicts = [s for s in conflict_lists[i] if s in seed_indices]
    word_conflicts_with_seed[i] = conflicts

# Sort candidates by number of conflicts with seed (fewer is better for removal)
candidates_by_conflicts = sorted(word_conflicts_with_seed.items(), key=lambda x: len(x[1]))
print(f"\nTop candidates by fewest conflicts with seed:")
for idx, conf in candidates_by_conflicts[:20]:
    w = idx_to_word[idx]
    print(f"  {w[0]}{w[1]}{w[2]}{w[3]}{w[4]} conflicts with {len(conf)} seed words")

# The idea: remove k seed words that conflict with a candidate, add the candidate, 
# then try to add more words to reach 368

def try_destroy_repair(remove_k, add_k, seed_set, max_iterations=1000):
    """Try removing 'remove_k' seed words and adding 'add_k' new words"""
    best_solution = set(seed_set)
    best_size = len(best_solution)
    
    # Get candidates that conflict with exactly remove_k seed words
    candidates = [(idx, conf) for idx, conf in word_conflicts_with_seed.items() if len(conf) <= remove_k]
    
    for iteration in range(max_iterations):
        # Randomly select a candidate
        idx, conf = random.choice(candidates)
        
        # Create new set: remove conflicting seed words, add candidate
        new_set = set(seed_set) - set(conf)
        new_set.add(idx)
        
        # Now try to add more words that don't conflict with new_set
        # Greedy: add words that don't conflict
        current_set = set(new_set)
        # Get all non-conflicting words
        available = []
        for c_idx in range(n):
            if c_idx in current_set:
                continue
            # Check conflicts
            conflict = False
            for s in current_set:
                if s in conflict_lists[c_idx]:
                    conflict = True
                    break
            if not conflict:
                available.append(c_idx)
        
        # Add as many as possible (greedy, random order)
        random.shuffle(available)
        for c_idx in available:
            conflict = False
            for s in current_set:
                if s in conflict_lists[c_idx]:
                    conflict = True
                    break
            if not conflict:
                current_set.add(c_idx)
        
        if len(current_set) > best_size:
            best_size = len(current_set)
            best_solution = set(current_set)
            print(f"Iteration {iteration}: Found size {best_size} (target 368)")
            if best_size >= 368:
                print(f"SUCCESS! Found {best_size} words")
                return best_solution
    
    return best_solution

# Try different remove/add strategies
print("\n=== DESTROY-AND-REPAIR SEARCH ===")

# Strategy 1: Remove 5, try to add 6
print("\n--- Strategy: Remove 5, Add 6 ---")
for k in [5, 6, 7, 8, 9, 10]:
    print(f"\nTrying remove={k}, add={k+1}...")
    sol = try_destroy_repair(k, k+1, seed_indices, max_iterations=5000)
    if len(sol) >= 368:
        break

# If that doesn't work, try a more sophisticated Tabu Search
print("\n=== TABU SEARCH ===")

def tabu_search(seed_set, max_iterations=50000, tabu_tenure=50):
    """Tabu search with destroy-and-repair moves"""
    current_set = set(seed_set)
    best_set = set(current_set)
    best_size = len(best_set)
    
    tabu_list = []
    tabu_set = set()
    
    for iteration in range(max_iterations):
        current_size = len(current_set)
        
        # Generate neighborhood: destroy k words, repair by adding words
        k = random.randint(3, 8)
        
        # Pick k random words from current set to remove
        remove_candidates = list(current_set)
        if len(remove_candidates) < k:
            continue
        to_remove = set(random.sample(remove_candidates, k))
        
        # Create temporary set
        temp_set = current_set - to_remove
        
        # Try to add k+1 words that don't conflict with temp_set
        # Find all words that don't conflict with temp_set
        available = []
        for c_idx in range(n):
            if c_idx in temp_set:
                continue
            conflict = False
            for s in temp_set:
                if s in conflict_lists[c_idx]:
                    conflict = True
                    break
            if not conflict:
                available.append(c_idx)
        
        if len(available) < k + 1:
            continue
        
        # Randomly select k+1 to add
        to_add = set(random.sample(available, k + 1))
        
        # Check if this move is tabu
        move_signature = (frozenset(to_remove), frozenset(to_add))
        if move_signature in tabu_set:
            continue
        
        # Make the move
        new_set = temp_set | to_add
        
        # Add to tabu list
        tabu_list.append(move_signature)
        tabu_set.add(move_signature)
        if len(tabu_list) > tabu_tenure:
            old = tabu_list.pop(0)
            tabu_set.discard(old)
        
        current_set = new_set
        
        if len(current_set) > best_size:
            best_size = len(current_set)
            best_set = set(current_set)
            print(f"Iteration {iteration}: New best = {best_size}")
            if best_size >= 368:
                print(f"SUCCESS! Found {best_size} words")
                return best_set
        
        # Occasionally restart from best
        if iteration % 5000 == 0 and iteration > 0:
            if random.random() < 0.1:
                current_set = set(best_set)
                print(f"Iteration {iteration}: Restarting from best ({best_size})")
    
    return best_set

# Run Tabu search
print("Starting Tabu search...")
best = tabu_search(seed_indices, max_iterations=20000)
print(f"Best found: {len(best)} words")

if len(best) >= 368:
    # Output solution
    solution_words = [idx_to_word[i] for i in sorted(best)]
    print("\n=== SOLUTION (368+ words) ===")
    for w in solution_words:
        print(f"{w[0]}{w[1]}{w[2]}{w[3]}{w[4]}")
else:
    print(f"\nBest was {len(best)} words. Need more sophisticated approach.")
    
    # Try CP-SAT on reduced problem: only consider words that conflict with <= 10 seed words
    print("\n=== CP-SAT on Reduced Problem ===")
    # Build a reduced graph with promising candidates
    promising = [i for i in range(n) if i in seed_indices or len(word_conflicts_with_seed.get(i, [])) <= 10]
    print(f"Reduced problem: {len(promising)} vertices")
    
    # Map to reduced indices
    reduced_to_original = {i: v for i, v in enumerate(promising)}
    original_to_reduced = {v: i for i, v in reduced_to_original.items()}
    m = len(promising)
    
    # Build reduced conflicts
    reduced_conflicts = [[] for _ in range(m)]
    for i in range(m):
        for j in range(i+1, m):
            oi = reduced_to_original[i]
            oj = reduced_to_original[j]
            if oj in conflict_lists[oi]:
                reduced_conflicts[i].append(j)
                reduced_conflicts[j].append(i)
    
    # Run CP-SAT on reduced
    from ortools.sat.python import cp_model
    
    model = cp_model.CpModel()
    x = [model.NewBoolVar(f'x{i}') for i in range(m)]
    
    for i in range(m):
        for j in reduced_conflicts[i]:
            if i < j:
                model.Add(x[i] + x[j] <= 1)
    
    # Hint: seed words should be 1
    for idx in seed_indices:
        if idx in original_to_reduced:
            model.AddHint(x[original_to_reduced[idx]], 1)
    
    model.Maximize(sum(x))
    
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 300
    solver.parameters.num_search_workers = 8
    solver.parameters.log_search_progress = True
    
    print("Running CP-SAT on reduced problem...")
    status = solver.Solve(model)
    
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        selected = [reduced_to_original[i] for i in range(m) if solver.Value(x[i]) == 1]
        print(f"Reduced CP-SAT found: {len(selected)} words")
        if len(selected) >= 368:
            solution_words = [idx_to_word[i] for i in sorted(selected)]
            print("\n=== SOLUTION (368+ words) ===")
            for w in solution_words:
                print(f"{w[0]}{w[1]}{w[2]}{w[3]}{w[4]}")
        else:
            print(f"Best: {len(selected)}")
    else:
        print("No solution found in reduced problem")