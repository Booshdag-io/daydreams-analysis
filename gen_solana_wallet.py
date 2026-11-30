#!/usr/bin/env python3
import json
import base64
from nacl.signing import SigningKey

sk = SigningKey.generate()
pk = sk.verify_key

keypair = {
    'secret_key': base64.b64encode(bytes(sk)).decode(),
    'public_key': base64.b64encode(bytes(pk)).decode(),
    'public_key_hex': bytes(pk).hex()
}

with open('solana_wallet.json', 'w') as f:
    json.dump(keypair, f, indent=2)

print('Wallet Solana generada:')
print(f'  Public key (b64): {keypair["public_key"]}')
print(f'  Public key (hex): {keypair["public_key_hex"]}')
print('Archivo guardado en solana_wallet.json (solo recepción, nunca transmitir secret_key)')