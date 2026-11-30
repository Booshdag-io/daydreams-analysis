import hashlib
import string
import time
import sys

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

# My Solana address
sol = 'FSM13EFc3Q9ggzSVsjB1grhfbg77jZzku6onh173BTAm'
prefix = 'STELLARATOR_B3|' + sol + '|'

print(f'=== B3 INTENSIVE SOLVER ===')
print(f'Prefix: {prefix}')
print(f'Prefix length: {len(prefix)} chars')
print()

# Pre-compute all valid G24 codewords for faster lookup
print('Pre-computing G24 codewords...')
valid_codewords = set()
for m in range(4096):
    p = 0
    for i in range(12):
        if (m >> (11 - i)) & 1:
            p ^= B[i]
    word = (m << 12) | p
    if word != 0:
        valid_codewords.add(word)
print(f'Valid non-zero codewords: {len(valid_codewords)}')
print()

# Character sets to try - focus on printable ASCII and hex
# The witness can be any string, so let's try all printable chars
printable_chars = string.ascii_letters + string.digits + string.punctuation
printable_chars = printable_chars.replace('\"', '').replace("'", '').replace('\\', '').replace('`', '')
print(f'Printable char set size: {len(printable_chars)}')

hex_chars = '0123456789abcdef'
print(f'Hex char set size: {len(hex_chars)}')
print()

start_time = time.time()
found = False
attempts = 0
report_interval = 1000000

# Try multiple strategies in parallel-like fashion by cycling through them
strategies = [
    ('hex', hex_chars, 1, 8),      # hex witnesses length 1-8
    ('printable', printable_chars, 1, 6),  # printable length 1-6
]

for strategy_name, charset, min_len, max_len in strategies:
    if found:
        break
    
    for length in range(min_len, max_len + 1):
        if found:
            break
            
        print(f'Strategy: {strategy_name}, length {length}, charset size {len(charset)}')
        print(f'  Total possibilities: {len(charset)**length:,}')
        
        # For longer lengths, we can't exhaust - do random sampling
        if len(charset)**length > 50000000:
            batch_size = 5000000  # 5M random samples
            print(f'  Too large for exhaustive, random sampling {batch_size:,}...')
            
            import random
            random.seed(42 + length)
            
            for _ in range(batch_size):
                attempts += 1
                wit = ''.join(random.choice(charset) for _ in range(length))
                h = hashlib.sha256((prefix + wit).encode()).digest()
                w0 = (h[0] << 16) | (h[1] << 8) | h[2]
                w1 = (h[3] << 16) | (h[4] << 8) | h[5]
                
                if w0 in valid_codewords and w1 in valid_codewords:
                    print(f'FOUND witness: {repr(wit)}')
                    print(f'w0 = {w0:#x}, popcount = {popcount(w0)}')
                    print(f'w1 = {w1:#x}, popcount = {popcount(w1)}')
                    print(f'Total attempts: {attempts}')
                    found = True
                    break
        else:
            # Exhaustive search for small spaces
            from itertools import product
            count = 0
            for wit_tuple in product(charset, repeat=length):
                count += 1
                attempts += 1
                wit = ''.join(wit_tuple)
                h = hashlib.sha256((prefix + wit).encode()).digest()
                w0 = (h[0] << 16) | (h[1] << 8) | h[2]
                w1 = (h[3] << 16) | (h[4] << 8) | h[5]
                
                if w0 in valid_codewords and w1 in valid_codewords:
                    print(f'FOUND witness: {repr(wit)}')
                    print(f'w0 = {w0:#x}, popcount = {popcount(w0)}')
                    print(f'w1 = {w1:#x}, popcount = {popcount(w1)}')
                    print(f'Total attempts: {attempts}')
                    found = True
                    break
                
                if count % report_interval == 0:
                    elapsed = time.time() - start_time
                    rate = attempts / elapsed if elapsed > 0 else 0
                    print(f'  Progress: {attempts:,} attempts in {elapsed:.1f}s ({rate:.0f} hashes/s)')
            
            if found:
                break

elapsed = time.time() - start_time
rate = attempts / elapsed if elapsed > 0 else 0
print()
print(f'Total elapsed: {elapsed:.1f}s')
print(f'Total attempts: {attempts:,}')
print(f'Rate: {rate:.0f} hashes/s')

if not found:
    print()
    print('No witness found in this search.')
    print(f'Expected attempts needed: ~16,785,411')
    print(f'At current rate, estimated time: {16785411/rate/60:.1f} minutes')