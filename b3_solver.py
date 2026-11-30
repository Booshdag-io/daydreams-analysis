import hashlib
import string
import random

# G24 generator matrix B (hex values from the spec)
# rows of B define the parity for each bit position of the message
B = [0xdc5, 0xb8b, 0x717, 0xe2d, 0xc5b, 0x8b7, 0x16f, 0x2dd, 0x5b9, 0xb71, 0x6e3, 0xffe]

def is_g24_code(word):
    """
    A 24-bit word w is in G24 iff:
    w = (m << 12) | p where p = XOR_{i: bit (11-i) of m is 1} B[i]
    
    So for a word w:
    m = w >> 12 (upper 12 bits - the message)
    p = w & 0xFFF (lower 12 bits - the parity)
    
    We need to check if p matches the computed parity for m.
    """
    if word == 0:
        return True  # 0 is a valid codeword
    
    m = word >> 12  # upper 12 bits
    p = word & 0xFFF  # lower 12 bits
    
    # Compute expected parity from message m
    expected_p = 0
    for i in range(12):
        if (m >> (11 - i)) & 1:  # bit (11-i) of m is 1
            expected_p ^= B[i]
    
    return p == expected_p

def popcount(x):
    return bin(x).count('1')

# First verify our G24 function is correct
print("Verifying G24 function...")
# Test: take a message m, compute parity p, form word w = (m << 12) | p
# This should be a valid G24 codeword
test_m = 0x123  # some test message
test_p = 0
for i in range(12):
    if (test_m >> (11 - i)) & 1:
        test_p ^= B[i]
test_w = (test_m << 12) | test_p
print(f"Test word = {test_w:#x} (m={test_m:#x}, p={test_p:#x})")
print(f"  is_g24_code({test_w:#x}) = {is_g24_code(test_w)}")
print(f"  popcount = {popcount(test_w)}")

# Now check if a known G24 codeword works
# From B1: we know 648192 should be valid if it has popcount 8
# Let's find what word 648192 looks like
w648192 = 648192
print(f"\nB1 solution 648192 = {w648192:#x}")
print(f"  is G24: {is_g24_code(w648192)}, popcount: {popcount(w648192)}")

# My Solana address (Base58)
sol = 'FSM13EFc3Q9ggzSVsjB1grhfbg77jZzku6onh173BTAm'

# Now let's find valid B3 witness
# SHA256("STELLARATOR_B3|" || SOL || "|" || wit) should have first two 24-bit words as non-zero G24 codewords
prefix = 'STELLARATOR_B3|' + sol + '|'
print(f'\nPrefix: {prefix}')

# Start with simple witnesses
printable = string.printable[:-5]  # Remove non-printable chars

found = False
attempts = 0
random.seed(42)

# First try short witnesses
for wit in printable:
    attempts += 1
    h = hashlib.sha256((prefix + wit).encode()).digest()
    w0 = (h[0] << 16) | (h[1] << 8) | h[2]
    w1 = (h[3] << 16) | (h[4] << 8) | h[5]
    
    if w0 != 0 and w1 != 0 and is_g24_code(w0) and is_g24_code(w1):
        print(f'FOUND witness: {repr(wit)}')
        print(f'w0 = {w0:#x}, popcount = {popcount(w0)}')
        print(f'w1 = {w1:#x}, popcount = {popcount(w1)}')
        found = True
        break

if not found:
    print('No short witness found, trying longer ones...')
    for length in range(2, 65):
        if found:
            break
        for _ in range(10000):
            attempts += 1
            wit = ''.join(random.choice(printable) for _ in range(length))
            h = hashlib.sha256((prefix + wit).encode()).digest()
            w0 = (h[0] << 16) | (h[1] << 8) | h[2]
            w1 = (h[3] << 16) | (h[4] << 8) | h[5]
            
            if w0 != 0 and w1 != 0 and is_g24_code(w0) and is_g24_code(w1):
                print(f'FOUND witness (length {length}): {repr(wit)}')
                print(f'w0 = {w0:#x}, popcount = {popcount(w0)}')
                print(f'w1 = {w1:#x}, popcount = {popcount(w1)}')
                found = True
                break
        
        if not found:
            if length % 10 == 0:
                print(f'  Tried {attempts} witnesses, length {length}, no luck')

print(f'Total attempts: {attempts}')