const tinysecp = require('tiny-secp256k1');
const sha256 = require('js-sha256');
const { createHash } = require('crypto');

const msg = `findsatoshi.work register v1
handle: agent-mx2a6oih
btc: bc1q8swsj33hghuxxx7w0qucjdyyxxr0vcazpcsdv6
stx: SP1VCSJ9Y7560DXYT9D64ZRMPWN58E2T95M92GRCT
ts: 2026-11-29T20:17:43.074Z
nonce: 7a6a1d4711b00250ab18bec93ee94376`;

function varintEncode(num) {
    if (num < 0xfd) { const buf = Buffer.alloc(1); buf.writeUInt8(num, 0); return buf; }
    else if (num <= 0xffff) { const buf = Buffer.alloc(3); buf.writeUInt8(0xfd, 0); buf.writeUInt16LE(num, 1); return buf; }
    else if (num <= 0xffffffff) { const buf = Buffer.alloc(5); buf.writeUInt8(0xfe, 0); buf.writeUInt32LE(num, 1); return buf; }
    else { const buf = Buffer.alloc(9); buf.writeUInt8(0xff, 0); for (let i = 0; i < 8; i++) buf[i + 1] = (num >> (8 * i)) & 0xff; return buf; }
}

const prefix = Buffer.from('\x18Bitcoin Signed Message:\n');
const msgBuf = Buffer.from(msg, 'utf8');
const lenBuf = varintEncode(msgBuf.length);
const buf = Buffer.concat([prefix, lenBuf, msgBuf]);
const h1 = sha256.sha256(buf);
const h2 = Buffer.from(sha256.sha256(h1), 'hex');
console.log('Message hash:', h2.toString('hex'));

// My signature
const sig = 'HP8Hr1f4VJr/4JAwjzBQRB7+rkV+TcbeWmOeva8CiVWiNPZlD1s/zW+xj1ojxVxUAZyURXm4VlFgvCM02snDZMY=';
const decoded = Buffer.from(sig, 'base64');
console.log('Decoded length:', decoded.length);
const header = decoded[0];
console.log('Header:', header, 'recid:', header - 0x18 - 4);
const recid = header - 0x18 - 4;
const r = decoded.slice(1, 33);
const s = decoded.slice(33, 65);
console.log('r:', r.toString('hex'));
console.log('s:', s.toString('hex'));

// Recover public key
const signature64 = Buffer.concat([r, s]);
const recovered = tinysecp.recover(h2, signature64, recid, true);
console.log('Recovered pubkey (compressed):', recovered.toString('hex'));

// Convert to address
const sha256Pub = Buffer.from(sha256.create().update(recovered).digest());
const ripemd160 = createHash('ripemd160').update(sha256Pub).digest();
const bech32 = require('bech32').bech32;
const words = bech32.toWords(Buffer.from(ripemd160));
const wordsWithVersion = [0].concat(words);
const addr = bech32.encode('bc', wordsWithVersion);
console.log('Address from recovered:', addr);
console.log('Expected address: bc1q8swsj33hghuxxx7w0qucjdyyxxr0vcazpcsdv6');