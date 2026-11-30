const { signMessageHashRsv } = require('@stacks/transactions');
const { verifyMessageSignatureRsv, hashMessage, hashSha256Sync } = require('@stacks/encryption');
const { getAddressFromPublicKey, publicKeyFromSignatureRsv } = require('@stacks/transactions');
const { createHash } = require('crypto');
const keys = JSON.parse(require('fs').readFileSync('../keys.json', 'utf8'));
const stxPrivHex = keys.stx.private_key_hex;
const stxPubHex = keys.stx.public_key_hex;
const stxAddr = keys.stx.address;

const msg = `findsatoshi.work register v1\nhandle: test\ndata...`;

// My signing
const prefix = Buffer.from('\x17Stacks Signed Message:\n', 'utf8');
const msgBuf = Buffer.from(msg, 'utf8');
const buf = Buffer.concat([prefix, msgBuf]);
const msgHash = hashSha256Sync(buf);
const msgHashHex = Buffer.from(msgHash).toString('hex');
console.log('msgHashHex:', msgHashHex);

const sig = signMessageHashRsv({ messageHash: msgHashHex, privateKey: stxPrivHex });
console.log('sig (RSV):', sig);

// Verify with AIBTC's verifyMessageSignatureRsv
const pubkeyBytes = Buffer.from(stxPubHex, 'hex');
const valid = verifyMessageSignatureRsv({ signature: sig, message: msg, publicKey: pubkeyBytes });
console.log('verifyMessageSignatureRsv with my pubkey:', valid);

// Recover public key from signature
const recoveredPub = publicKeyFromSignatureRsv(msgHashHex, sig);
console.log('recoveredPub:', Buffer.from(recoveredPub).toString('hex'));
console.log('originalPub:', stxPubHex);

// Derive address from recovered pubkey
const recoveredAddr = getAddressFromPublicKey(recoveredPub, 'mainnet');
console.log('recoveredAddr:', recoveredAddr);
console.log('expectedAddr:', stxAddr);

// Also test hashMessage function
const theirHash = hashMessage(msg);
console.log('hashMessage result:', Buffer.from(theirHash).toString('hex'));
console.log('my hash:', msgHashHex);