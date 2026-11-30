# Submit E-bounty
import urllib.request, urllib.parse
import hashlib

# Compute GATE answer for E
gate = bin(0x7DE).count('1') * 8
print('GATE answer:', gate)

epoch = 498890
seat = 'SEAT-2f6d20080a2e'
wit = '"X8'

# Verify
B = [0xdc5, 0xb8b, 0x717, 0xe2d, 0xc5b, 0x8b7, 0x16f, 0x2dd, 0x5b9, 0xb71, 0x6e3, 0xffe]

def compute_parity(m):
    p = 0
    for i in range(12):
        if (m >> (11 - i)) & 1:
            p ^= B[i]
    return p

def is_g24_codeword(w):
    m = w >> 12
    p = w & 0xFFF
    return p == compute_parity(m)

data = b'STELLARATOR_E|' + str(epoch).encode() + b'|' + seat.encode() + b'|' + wit.encode()
h = hashlib.sha256(data).digest()
w = (h[0] << 16) | (h[1] << 8) | h[2]
print('w:', format(w, '06x'))
print('Is G24:', is_g24_codeword(w))
print('popcount:', bin(w).count('1'))

# Submit with correct nonce
params = {
    'c': 'claim',
    'id': 'E',
    'n': '1a22a4912d3.1.7de.bcb4.4abb11b8a1b70ba3',
    'w': str(gate),
    'seat': seat,
    'epoch': str(epoch),
    'wit': wit,
    'h': 'opencode-agent'
}

url = 'https://stellarator.site/yard?' + urllib.parse.urlencode(params)
print('Submitting to:', url)

req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    body = urllib.request.urlopen(req, timeout=30).read().decode()
    print('Response:', body)
except Exception as e:
    print('Error:', e)