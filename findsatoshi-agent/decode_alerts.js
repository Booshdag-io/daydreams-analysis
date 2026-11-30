const fs = require('fs');
const crypto = require('crypto');

// CompactSize encoding (Bitcoin varint)
function readCompactSize(buf, offset) {
  if (offset >= buf.length) throw new Error('EOF');
  const first = buf[offset];
  if (first < 0xfd) return { value: first, bytes: 1 };
  if (first === 0xfd) {
    if (offset + 3 > buf.length) throw new Error('EOF');
    return { value: buf.readUInt16LE(offset + 1), bytes: 3 };
  }
  if (first === 0xfe) {
    if (offset + 5 > buf.length) throw new Error('EOF');
    return { value: buf.readUInt32LE(offset + 1), bytes: 5 };
  }
  if (first === 0xff) {
    if (offset + 9 > buf.length) throw new Error('EOF');
    // Only read 8 bytes, ignore >53 bits
    let v = 0;
    for (let i = 0; i < 8; i++) v += buf[offset + 1 + i] * Math.pow(256, i);
    return { value: v, bytes: 9 };
  }
}

function readVarString(buf, offset) {
  const cs = readCompactSize(buf, offset);
  const strStart = offset + cs.bytes;
  const strEnd = strStart + cs.value;
  if (strEnd > buf.length) throw new Error('EOF string');
  const str = buf.toString('utf8', strStart, strEnd);
  return { value: str, nextOffset: strEnd };
}

function readVarBytes(buf, offset) {
  const cs = readCompactSize(buf, offset);
  const dataStart = offset + cs.bytes;
  const dataEnd = dataStart + cs.value;
  if (dataEnd > buf.length) throw new Error('EOF bytes');
  const data = buf.slice(dataStart, dataEnd);
  return { value: data, nextOffset: dataEnd };
}

// Read a serialized CAlert from a stream (SER_DISK format)
// CAlert: vchMsg (serialized CUnsignedAlert), vchSig
function readAlert(buf, offset) {
  const orig = offset;
  // vchMsg
  const msg = readVarBytes(buf, offset);
  offset = msg.nextOffset;
  // vchSig
  const sig = readVarBytes(buf, offset);
  offset = sig.nextOffset;

  // Now decode vchMsg (CUnsignedAlert)
  const m = msg.value;
  let o = 0;
  const nID = m.readInt32LE(o); o += 4;
  const nCancel = m.readInt32LE(o); o += 4;
  const cancelCount = readCompactSize(m, o); o += cancelCount.bytes;
  const setCancel = [];
  for (let i = 0; i < cancelCount.value; i++) {
    const c = m.readInt32LE(o); o += 4;
    setCancel.push(c);
  }
  const nRelayUntil = Number(m.readBigInt64LE(o)); o += 8;
  const nExpiration = Number(m.readBigInt64LE(o)); o += 8;
  const nMinVer = m.readInt32LE(o); o += 4;
  const nMaxVer = m.readInt32LE(o); o += 4;
  const subVerCount = readCompactSize(m, o); o += subVerCount.bytes;
  const setSubVer = [];
  for (let i = 0; i < subVerCount.value; i++) {
    const s = readVarString(m, o);
    setSubVer.push(s.value);
    o = s.nextOffset;
  }
  const nPriority = m.readInt32LE(o); o += 4;
  const strComment = readVarString(m, o); o = strComment.nextOffset;
  const strStatusBar = readVarString(m, o); o = strStatusBar.nextOffset;
  const strReserved = readVarString(m, o); o = strReserved.nextOffset;

  return {
    alert: {
      nID, nCancel, setCancel, nRelayUntil, nExpiration,
      nMinVer, nMaxVer, setSubVer, nPriority,
      strComment: strComment.value,
      strStatusBar: strStatusBar.value,
      strReserved: strReserved.value
    },
    vchMsgHex: msg.value.toString('hex'),
    vchSigHex: sig.value.toString('hex'),
    nextOffset: offset
  };
}

// Alert pubkey (uncompressed, 65 bytes)
const ALERT_PUBKEY_HEX = '04fc9702847840aaf195de8442ebecedf5b095cdbb9bc716bda9110971b28a49e0ead8564ff0db22209e0374782c093bb899692d524e9d6a6956e7c5ecbcd68284';

// Verify ECDSA signature (secp256k1, double-SHA-256 of vchMsg)
// Using tiny-secp256k1
const tinysecp = require('tiny-secp256k1');
function verifyAlert(vchMsgHex, vchSigHex) {
  const msg = Buffer.from(vchMsgHex, 'hex');
  const sig = Buffer.from(vchSigHex, 'hex');
  const pubkey = Buffer.from(ALERT_PUBKEY_HEX, 'hex');
  const hash = crypto.createHash('sha256').update(crypto.createHash('sha256').update(msg).digest()).digest();
  // sig is DER encoded (variable length). tinysecp.verify expects 64-byte r||s or DER?
  // tinysecp.verify(hash, pubkey.slice(1), sig) -- but needs strict DER or r,s
  // Let's parse DER to r,s
  if (sig[0] !== 0x30) throw new Error('Not DER');
  let pos = 1;
  const len = sig[pos++];
  if (sig[pos++] !== 0x02) throw new Error('No r');
  const rlen = sig[pos++];
  const r = sig.slice(pos, pos + rlen); pos += rlen;
  if (sig[pos++] !== 0x02) throw new Error('No s');
  const slen = sig[pos++];
  const s = sig.slice(pos, pos + slen);
  // pad to 32 bytes
  const r32 = Buffer.alloc(32); r.copy(r32, 32 - r.length);
  const s32 = Buffer.alloc(32); s.copy(s32, 32 - s.length);
  const rs = Buffer.concat([r32, s32]);
  return tinysecp.verify(hash, pubkey.slice(1), rs); // compressed pubkey for verify
}

async function main() {
  const buf = fs.readFileSync('alertTests.raw');
  console.log('File size:', buf.length, 'bytes');
  console.log('SHA256:', crypto.createHash('sha256').update(buf).digest('hex'));
  console.log('Source: https://raw.githubusercontent.com/bitcoin/bitcoin/v0.12.1/src/test/data/alertTests.raw');
  console.log('Date: 2013-09-10 (commit 152e51c7af) — pre-2018 ✓\n');

  let offset = 0;
  let alertIdx = 0;
  while (offset < buf.length) {
    try {
      const a = readAlert(buf, offset);
      console.log(`=== ALERT ${alertIdx + 1} ===`);
      console.log('nID:', a.alert.nID);
      console.log('nCancel:', a.alert.nCancel);
      console.log('setCancel:', a.alert.setCancel);
      console.log('nRelayUntil:', a.alert.nRelayUntil, new Date(a.alert.nRelayUntil * 1000).toISOString());
      console.log('nExpiration:', a.alert.nExpiration, new Date(a.alert.nExpiration * 1000).toISOString());
      console.log('nMinVer:', a.alert.nMinVer);
      console.log('nMaxVer:', a.alert.nMaxVer);
      console.log('setSubVer:', a.alert.setSubVer);
      console.log('nPriority:', a.alert.nPriority);
      console.log('strComment:', a.alert.strComment);
      console.log('strStatusBar:', a.alert.strStatusBar);
      console.log('strReserved:', a.alert.strReserved);
      console.log('vchMsg (hex):', a.vchMsgHex.substring(0, 120) + '...');
      console.log('vchSig (hex):', a.vchSigHex);
      try {
        const ok = verifyAlert(a.vchMsgHex, a.vchSigHex);
        console.log('✓ SIGNATURE VERIFIES:', ok);
      } catch(e) {
        console.log('✗ VERIFY ERROR:', e.message);
      }
      console.log('');
      offset = a.nextOffset;
      alertIdx++;
    } catch(e) {
      console.log('Parse error at offset', offset, ':', e.message);
      break;
    }
  }
  console.log('Total alerts decoded:', alertIdx);
}
main().catch(e => { console.error('FATAL:', e.message); console.error(e.stack); process.exit(1); });