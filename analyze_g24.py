import hashlib
import string
import time

# G24 generator matrix B
B = [0xdc5, 0xb8b, 0x717, 0xe2d, 0xc5b, 0x8b7, 0x16f, 0x2dd, 0x5b9, 0xb71, 0x6e3, 0xffe]

def is_g24_code(word):
    if word == 0:
        return True
    m = word >> 12
    p = word & 0xFFF
    expected_p = 0
    for i in range(12):
        if (m >> (11 - i)) & 1:
            expected_p ^= B[i]
    return p == expected_p

def popcount(x):
    return bin(x).count('1')

# Test all 2^12 = 4096 G24 codewords
print('=== ALL G24 CODEWORDS ===')
codewords = []
for m in range(4096):
    p = 0
    for i in range(12):
        if (m >> (11 - i)) & 1:
            p ^= B[i]
    word = (m << 12) | p
    codewords.append(word)

print(f'Total G24 codewords: {len(codewords)}')
print(f'Non-zero: {len([c for c in codewords if c != 0])}')
print(f'First 10: {[f"{c:#06x}" for c in codewords[:10]]}')
print()

# Analyze popcount distribution
print('Popcount distribution:')
pc_counts = {}
for c in codewords:
    pc = popcount(c)
    pc_counts[pc] = pc_counts.get(pc, 0) + 1
for pc in sorted(pc_counts.keys()):
    print(f'  popcount {pc}: {pc_counts[pc]}')
print()

# Show the prefix we need to hash
sol = 'FSM13EFc3Q9ggzSVsjB1grhfbg77jZzku6onh173BTAm'
prefix = 'STELLARATOR_B3|' + sol + '|'
print(f'Prefix: {prefix}')
print(f'Prefix bytes: {prefix.encode().hex()}')