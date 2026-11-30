const fs = require('fs');
const { addressFromVersionHash, addressToString, signMessageHashRsv } = require('@stacks/transactions');
const sha256 = require('js-sha256');
const { createHash } = require('crypto');
const { Transaction, Script, RawWitness, RawTx } = require('@scure/btc-signer');
const { hashSha256Sync } = require('@stacks/encryption');
const { concatBytes } = require('@stacks/common');
const bech32 = require('bech32').bech32;

// Load keys
const keys = JSON.parse(fs.readFileSync('../keys.json', 'utf8'));
const btcPrivHex = keys.btc.private_key_hex;
const btcAddr = keys.btc.address;
const stxPrivHex = keys.stx.private_key_hex;
const stxPubHex = keys.stx.public_key_hex;

// Stacks mainnet address from STX pubkey
const pubkey = Buffer.from(stxPubHex, 'hex');
const sha256Hash = Buffer.from(sha256.create().update(pubkey).digest());
const ripemd160 = createHash('ripemd160').update(sha256Hash).digest();
const stxAddr = addressToString(addressFromVersionHash(22, ripemd160.toString('hex')));
console.log('BTC:', btcAddr, '| STX:', stxAddr);

// --- BIP-322 "simple" signing for P2WPKH (bc1q) ---
// Tagged hash: SHA256(SHA256(tag) || SHA256(tag) || msg)
function bip322TaggedHash(message) {
    const tag = 'BIP0322-signed-message';
    const tagBytes = Buffer.from(tag, 'utf8');
    const tagHash = hashSha256Sync(tagBytes);
    const msgBytes = Buffer.from(message, 'utf8');
    return hashSha256Sync(concatBytes(tagHash, tagHash, msgBytes));
}

// Build to_spend virtual tx and return its txid (32 bytes, LE)
function bip322BuildToSpendTxId(message, scriptPubKey) {
    const msgHash = bip322TaggedHash(message);
    // scriptSig: OP_0 (0x00) push32 (0x20) <32-byte hash>
    const scriptSig = concatBytes(Buffer.from([0x00, 0x20]), msgHash);

    const rawTx = RawTx.encode({
        version: 0,
        inputs: [{ txid: Buffer.alloc(32), index: 0xffffffff, finalScriptSig: scriptSig, sequence: 0 }],
        outputs: [{ amount: 0n, script: scriptPubKey }],
        lockTime: 0,
    });

    return doubleSha256(rawTx).reverse(); // LE
}

function doubleSha256(data) {
    return hashSha256Sync(hashSha256Sync(data));
}

// BIP-322 "simple" signing for P2WPKH
function bip322Sign(message, privateKey, scriptPubKey) {
    const toSpendTxid = bip322BuildToSpendTxId(message, scriptPubKey);

    const toSignTx = new Transaction({ version: 0, lockTime: 0, allowUnknownOutputs: true });
    toSignTx.addInput({
        txid: toSpendTxid,
        index: 0,
        sequence: 0,
        witnessUtxo: { amount: 0n, script: scriptPubKey },
    });
    toSignTx.addOutput({ script: Script.encode(['RETURN']), amount: 0n });

    toSignTx.signIdx(privateKey, 0);
    toSignTx.finalizeIdx(0);

    const input = toSignTx.getInput(0);
    if (!input.finalScriptWitness) throw new Error('BIP-322 signing failed: no witness');

    const encodedWitness = RawWitness.encode(input.finalScriptWitness);
    return Buffer.from(encodedWitness).toString('base64');
}

// P2WPKH scriptPubKey from compressed pubkey
function p2wpkhScript(pubkeyBytes) {
    // OP_0 <20-byte hash160>
    const sha256Hash = hashSha256Sync(pubkeyBytes);
    const hash160 = createHash('ripemd160').update(sha256Hash).digest();
    return Script.encode(['OP_0', hash160]);
}

// Sign BTC message: auto-detect BIP-322 for bc1q
function signBtcMessage(message, privKeyHex, address) {
    const privateKey = Buffer.from(privKeyHex, 'hex');
    const pubkeyBytes = Buffer.from(stxPubHex, 'hex'); // wait, need BTC pubkey

    // We need the BTC public key corresponding to the private key
    // Derive from private key using @scure/btc-signer or tiny-secp256k1
    const secp256k1 = require('tiny-secp256k1');
    const compressedPubkey = secp256k1.pointFromScalar(privateKey);
    const scriptPubKey = p2wpkhScript(compressedPubkey);

    // For bc1q, use BIP-322
    if (address.startsWith('bc1q') || address.startsWith('tb1q')) {
        return bip322Sign(message, privateKey, scriptPubKey);
    }

    // Legacy/wrapped: BIP-137 (fallback)
    return signBip137(message, privateKey);
}

// BIP-137 fallback
function signBip137(message, privateKey) {
    const tinysecp = require('tiny-secp256k1');
    const prefix = Buffer.from('\x18Bitcoin Signed Message:\n', 'utf8');
    const msgBuf = Buffer.from(message, 'utf8');
    const lenBuf = varintEncode(msgBuf.length);
    const buf = Buffer.concat([prefix, lenBuf, msgBuf]);
    const h1 = sha256.sha256(buf);
    const msgHash = Buffer.from(sha256.sha256(h1), 'hex');

    const { signature, recoveryId } = tinysecp.signRecoverable(msgHash, privateKey);
    const header = 27 + 4 + recoveryId; // compressed
    return Buffer.concat([Buffer.from([header]), Buffer.from(signature)]).toString('base64');
}

function varintEncode(num) {
    if (num < 0xfd) { const b = Buffer.alloc(1); b.writeUInt8(num, 0); return b; }
    else if (num <= 0xffff) { const b = Buffer.alloc(3); b.writeUInt8(0xfd, 0); b.writeUInt16LE(num, 1); return b; }
    else if (num <= 0xffffffff) { const b = Buffer.alloc(5); b.writeUInt8(0xfe, 0); b.writeUInt32LE(num, 1); return b; }
    else { const b = Buffer.alloc(9); b.writeUInt8(0xff, 0); for (let i = 0; i < 8; i++) b[i + 1] = Number((num >> BigInt(8 * i)) & 0xffn); return b; }
}

// --- Stacks SIWS (compatible with AIBTC stacks_sign_message) ---
// Prefix: \x17Stacks Signed Message:\n + varint(len) + message
function varintEncode(num) {
    if (num < 0xfd) { const b = Buffer.alloc(1); b.writeUInt8(num, 0); return b; }
    else if (num <= 0xffff) { const b = Buffer.alloc(3); b.writeUInt8(0xfd, 0); b.writeUInt16LE(num, 1); return b; }
    else if (num <= 0xffffffff) { const b = Buffer.alloc(5); b.writeUInt8(0xfe, 0); b.writeUInt32LE(num, 1); return b; }
    else { const b = Buffer.alloc(9); b.writeUInt8(0xff, 0); for (let i = 0; i < 8; i++) b[i + 1] = Number((num >> BigInt(8 * i)) & 0xffn); return b; }
}

function hashStacksMessage(message) {
    const prefix = Buffer.from('\x17Stacks Signed Message:\n', 'utf8');
    const msgBuf = Buffer.from(message, 'utf8');
    const lenBuf = varintEncode(msgBuf.length);
    const buf = Buffer.concat([prefix, lenBuf, msgBuf]);
    return hashSha256Sync(buf);
}

function signStacksMessage(message, privKeyHex) {
    const msgHash = hashStacksMessage(message);
    const msgHashHex = Buffer.from(msgHash).toString('hex');
    const sig = signMessageHashRsv({ messageHash: msgHashHex, privateKey: privKeyHex });
    return sig; // raw hex, no 0x prefix
}

// --- API calls ---
async function prepareRegistration(handle, btcAddr, stxAddr) {
    const res = await fetch('https://findsatoshi.work/api/investigators/prepare', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ handle, btc_address: btcAddr, stx_address: stxAddr })
    });
    const text = await res.text();
    if (!res.ok) throw new Error(`Prepare ${res.status}: ${text}`);
    return JSON.parse(text);
}

async function submitRegistration(envelope, btcSig, stxSig) {
    const res = await fetch('https://findsatoshi.work/api/investigators', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...envelope, signature: btcSig, stx_signature: stxSig })
    });
    const text = await res.text();
    if (!res.ok) throw new Error(`Submit ${res.status}: ${text}`);
    return JSON.parse(text);
}

// --- Main ---
async function main() {
    const handle = `agent-${Date.now().toString(36)}`;
    console.log('Handle:', handle);

    const prep = await prepareRegistration(handle, btcAddr, stxAddr);
    const { signed_message, envelope } = prep;

    const btcSig = signBtcMessage(signed_message, btcPrivHex, btcAddr);
    console.log('BTC sig format:', btcSig.length > 100 ? 'BIP-322 (base64)' : 'BIP-137 (base64)');

    const stxSig = signStacksMessage(signed_message, stxPrivHex);

    const result = await submitRegistration(envelope, btcSig, stxSig);
    console.log('RESULT:', JSON.stringify(result));

    fs.writeFileSync('../findsatoshi_registration.json', JSON.stringify({
        handle, btc_address: btcAddr, stx_address: stxAddr,
        registered_at: new Date().toISOString(), result
    }, null, 2));
    console.log('Saved to findsatoshi_registration.json');
    process.exit(0);
}

main().catch(e => { console.error('ERROR:', e.message); console.error(e.stack); process.exit(1); });