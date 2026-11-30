import hashlib
import string
import random
import time

# G24 generator matrix B (hex values from the spec)
# rows of B define the parity for each bit position of the message
B = [0xdc5, 0xb8b, 0x717, 0xe2d, 0xc5b, 0x8b7, 0x16f, 0x2dd, 0x5b9, 0xb71, 0x6e3, 0xffe]

def is_g24_code(word):
    """
    A 24-bit word w is in G24 iff:
    w = (m << 12) | p where p = XOR_{i: bit (11-i) of m is 1} B[i]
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

# Generate random witnesses and check
print("=== B3 Solver v2 - Random Search ===")
print()

# My Solana address (Base58)
sol = 'FSM13EFc3Q9ggzSVsjB1grhfbg77jZzku6onh173BTAm'

# Now let's find valid B3 witness
# SHA256("STELLARATOR_B3|" || SOL || "|" || wit) should have first two 24-bit words as non-zero G24 codewords
prefix = 'STELLARATOR_B3|' + sol + '|'
print(f'Prefix: {prefix}')
print()

# Character sets to try
hex_chars = '0123456789abcdef'
printable = string.ascii_letters + string.digits + string.punctuation
printable = printable.replace('"', '').replace("'", '').replace('\\', '').replace('`', '')

# Start with hex-only witnesses (since B3 mentions "2^24_hash" hint)
print("Trying hex-only witnesses (16^witness_length possibilities)...")
print()

start_time = time.time()
found = False
attempts = 0
random.seed(42)

# Try hex witnesses up to length 6 (16^6 = 16M possibilities)
for length in range(1, 7):
    if found:
        break
    
    batch_size = 1000000 if length >= 6 else 500000
    print(f'Trying hex witnesses of length {length}, batch {batch_size}...')
    
    for _ in range(batch_size):
        attempts += 1
        wit = ''.join(random.choice(hex_chars) for _ in range(length))
        h = hashlib.sha256((prefix + wit).encode()).digest()
        w0 = (h[0] << 16) | (h[1] << 8) | h[2]
        w1 = (h[3] << 16) | (h[4] << 8) | h[5]
        
        if w0 != 0 and w1 != 0 and is_g24_code(w0) and is_g24_code(w1):
            print(f'FOUND witness (length {length}): {repr(wit)}')
            print(f'w0 = {w0:#x}, popcount = {popcount(w0)}')
            print(f'w1 = {w1:#x}, popcount = {popcount(w1)}')
            print(f'Total attempts: {attempts}')
            found = True
            break
    
    elapsed = time.time() - start_time
    rate = attempts / elapsed if elapsed > 0 else 0
    print(f'  Progress: {attempts} attempts in {elapsed:.1f}s ({rate:.0f} hashes/s)')

if not found:
    print()
    print(f'No witness found in {attempts} attempts')
    print('Probability of finding a valid witness:')
    # Probability that a random 24-bit word is a G24 codeword
    # G24 has 2^12 codewords out of 2^24 possible words = 1/4096 for each word
    # But we also need popcount >= 1 (non-zero)
    # Probability both w0 and w1 are non-zero G24 codewords:
    # (2^12 - 1) / 2^24 * (2^12 - 1) / 2^24 ≈ (1/4096)^2
    prob = (4095 / 16777216) ** 2
    print(f'  Per witness: ~{prob*100:.6f}%')
    print(f'  Expected attempts: ~{int(1/prob):,}')

elapsed = time.time() - start_time
print()
print(f'Total elapsed: {elapsed:.1f}s')