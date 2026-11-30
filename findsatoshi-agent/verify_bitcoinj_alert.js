const crypto = require('crypto');
const tinysecp = require('tiny-secp256k1');

// Payload from bitcoinj AlertMessageTest.java ("A CAlert taken from the reference implementation")
const PAYLOAD_HEX = '5c010000004544eb4e000000004192ec4e00000000eb030000e9030000000000000048ee00000088130000002f43416c6572742073797374656d20746573743a2020202020202020207665722e302e352e3120617661696c61626c6500473045022100ec799908c008b272d5e5cd5a824abaaac53d210cc1fa517d8e22a701ecdb9e7002206fa1e7e7c251d5ba0d7c1fe428fc1870662f2927531d1cad8d4581b45bc4f8a7';

const REAL_PUBKEY = Buffer.from('04fc9702847840aaf195de8442ebecedf5b095cdbb9bc716bda9110971b28a49e0ead8564ff0db22209e0374782c093bb899692d524e9d6a6956e7c5ecbcd68284', 'hex');
// bitcoinj test key (private) from the same file
const TEST_KEY_PRIV = Buffer.from('6421e091445ade4b24658e96aa60959ce800d8ea9e7bd8613335aa65ba8d840b', 'hex');

function derToRS(sig) {
  if (sig[0] !== 0x30) throw new Error('Not DER');
  let pos = 1;
  const len = sig[pos++];
  if (sig[pos++] !== 0x02) throw new Error('No r');
  const rlen = sig[pos++];
  let r = sig.slice(pos, pos + rlen); pos += rlen;
  if (sig[pos++] !== 0x02) throw new Error('No s');
  const slen = sig[pos++];
  let s = sig.slice(pos, pos + slen);
  while (r.length > 1 && r[0] === 0) r = r.slice(1);
  while (s.length > 1 && s[0] === 0) s = s.slice(1);
  const r32 = Buffer.alloc(32); r.copy(r32, 32 - r.length);
  const s32 = Buffer.alloc(32); s.copy(s32, 32 - s.length);
  return Buffer.concat([r32, s32]);
}

function readCompactSize(buf, offset) {
  const first = buf[offset];
  if (first < 0xfd) return { value: first, bytes: 1 };
  if (first === 0xfd) return { value: buf.readUInt16LE(offset + 1), bytes: 3 };
  if (first === 0xfe) return { value: buf.readUInt32LE(offset + 1), bytes: 5 };
  let v = 0; for (let i = 0; i < 8; i++) v += buf[offset + 1 + i] * Math.pow(256, i);
  return { value: v, bytes: 9 };
}
function readVarBytes(buf, offset) {
  const cs = readCompactSize(buf, offset);
  const start = offset + cs.bytes, end = start + cs.value;
  if (end > buf.length) throw new Error('EOF bytes');
  return { value: buf.slice(start, end), nextOffset: end };
}
function readVarString(buf, offset) {
  const vb = readVarBytes(buf, offset);
  return { value: vb.value.toString('utf8'), nextOffset: vb.nextOffset };
}
function readSetInt32(buf, offset) {
  const cs = readCompactSize(buf, offset); let off = offset + cs.bytes;
  const set = [];
  for (let i = 0; i < cs.value; i++) { set.push(buf.readInt32LE(off)); off += 4; }
  return { value: set, nextOffset: off };
}
function readSetString(buf, offset) {
  const cs = readCompactSize(buf, offset); let off = offset + cs.bytes;
  const set = [];
  for (let i = 0; i < cs.value; i++) { const s = readVarString(buf, off); set.push(s.value); off = s.nextOffset; }
  return { value: set, nextOffset: off };
}

const buf = Buffer.from(PAYLOAD_HEX, 'hex');
console.log('payload bytes:', buf.length);
console.log('payload sha256:', crypto.createHash('sha256').update(buf).digest('hex'));

const msg = readVarBytes(buf, 0);
const sig = readVarBytes(buf, msg.nextOffset);
console.log('consumed after sig:', sig.nextOffset, '(file len', buf.length + ')');

const m = msg.value;
let off = 0;
const nVersion = m.readInt32LE(off); off += 4;
const nRelayUntil = Number(m.readBigInt64LE(off)); off += 8;
const nExpiration = Number(m.readBigInt64LE(off)); off += 8;
const nID = m.readInt32LE(off); off += 4;
const nCancel = m.readInt32LE(off); off += 4;
const setCancel = readSetInt32(m, off); off = setCancel.nextOffset;
const nMinVer = m.readInt32LE(off); off += 4;
const nMaxVer = m.readInt32LE(off); off += 4;
const setSubVer = readSetString(m, off); off = setSubVer.nextOffset;
const nPriority = m.readInt32LE(off); off += 4;
const strComment = readVarString(m, off); off = strComment.nextOffset;
const strStatusBar = readVarString(m, off); off = strStatusBar.nextOffset;

console.log('\n=== DECODED FIELDS ===');
console.log('nVersion:', nVersion);
console.log('nRelayUntil:', nRelayUntil, new Date(nRelayUntil * 1000).toISOString());
console.log('nExpiration:', nExpiration, new Date(nExpiration * 1000).toISOString());
console.log('nID:', nID);
console.log('nCancel:', nCancel);
console.log('setCancel:', JSON.stringify(setCancel.value));
console.log('nMinVer:', nMinVer);
console.log('nMaxVer:', nMaxVer);
console.log('setSubVer:', JSON.stringify(setSubVer.value));
console.log('nPriority:', nPriority);
console.log('strComment:', JSON.stringify(strComment.value));
console.log('strStatusBar:', JSON.stringify(strStatusBar.value));

const hash = crypto.createHash('sha256').update(crypto.createHash('sha256').update(m).digest()).digest();
console.log('\ndouble-SHA256(vchMsg):', hash.toString('hex'));
console.log('vchMsg hex:', m.toString('hex'));
console.log('vchSig hex:', sig.value.toString('hex'));

const rs = derToRS(sig.value);
// real alert pubkey (uncompressed) and compressed variant
const compReal = tinysecp.pointCompress(REAL_PUBKEY, true);
console.log('\n=== VERIFICATION ===');
console.log('vs REAL alert pubkey (uncompressed 04fc9702...):', tinysecp.verify(hash, REAL_PUBKEY, rs));
console.log('vs REAL alert pubkey (compressed):', tinysecp.verify(hash, compReal, rs));
// bitcoinj TEST_KEY pubkey
try {
  const testPub = tinysecp.pointFromScalar(TEST_KEY_PRIV, false);
  console.log('vs bitcoinj TEST_KEY_PRIV pubkey:', tinysecp.verify(hash, testPub, rs));
  console.log('TEST_KEY pubkey (uncompressed):', Buffer.from(testPub).toString('hex'));
  console.log('TEST_KEY == alert pubkey?', Buffer.from(testPub).equals(REAL_PUBKEY));
} catch (e) {
  console.log('TEST_KEY check err:', e.message);
}
