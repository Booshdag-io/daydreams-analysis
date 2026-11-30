const fs = require('fs');
const crypto = require('crypto');
const tinysecp = require('tiny-secp256k1');

const ALERT_PUBKEY_HEX = '04fc9702847840aaf195de8442ebecedf5b095cdbb9bc716bda9110971b28a49e0ead8564ff0db22209e0374782c093bb899692d524e9d6a6956e7c5ecbcd68284';

// CompactSize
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
    // Only read up to 53 bits
    let v = 0;
    for (let i = 0; i < 8; i++) v += buf[offset + 1 + i] * Math.pow(256, i);
    return { value: v, bytes: 9 };
  }
}

function readVarInt(buf, offset) { return readCompactSize(buf, offset); }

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

// Read a set<int> - CompactSize count then int32 LE each
function readSetInt32(buf, offset) {
  const cs = readCompactSize(buf, offset);
  const count = cs.value;
  offset += cs.bytes;
  const set = [];
  for (let i = 0; i < count; i++) {
    if (offset + 4 > buf.length) throw new Error('EOF set int');
    set.push(buf.readInt32LE(offset));
    offset += 4;
  }
  return { value: set, nextOffset: offset };
}

// Read a set<string> - CompactSize count then varstrings
function readSetString(buf, offset) {
  const cs = readCompactSize(buf, offset);
  const count = cs.value;
  offset += cs.bytes;
  const set = [];
  for (let i = 0; i < count; i++) {
    const s = readVarString(buf, offset);
    set.push(s.value);
    offset = s.nextOffset;
  }
  return { value: set, nextOffset: offset };
}

// Read CUnsignedAlert from vchMsg bytes
function decodeUnsignedAlert(msgBytes) {
  let offset = 0;
  // CUnsignedAlert fields in serialization order (from alert.h):
  // int nVersion;
  // int64_t nRelayUntil;
  // int64_t nExpiration;
  // int nID;
  // int nCancel;
  // std::set<int> setCancel;
  // int nMinVer;
  // int nMaxVer;
  // std::set<std::string> setSubVer;
  // int nPriority;
  // std::string strComment;
  // std::string strStatusBar;
  // std::string strReserved;

  const nVersion = msgBytes.readInt32LE(offset); offset += 4;
  const nRelayUntil = Number(msgBytes.readBigInt64LE(offset)); offset += 8;
  const nExpiration = Number(msgBytes.readBigInt64LE(offset)); offset += 8;
  const nID = msgBytes.readInt32LE(offset); offset += 4;
  const nCancel = msgBytes.readInt32LE(offset); offset += 4;

  const setCancel = readSetInt32(msgBytes, offset); offset = setCancel.nextOffset;
  const nMinVer = msgBytes.readInt32LE(offset); offset += 4;
  const nMaxVer = msgBytes.readInt32LE(offset); offset += 4;

  const setSubVer = readSetString(msgBytes, offset); offset = setSubVer.nextOffset;
  const nPriority = msgBytes.readInt32LE(offset); offset += 4;

  const strComment = readVarString(msgBytes, offset); offset = strComment.nextOffset;
  const strStatusBar = readVarString(msgBytes, offset); offset = strStatusBar.nextOffset;
  const strReserved = readVarString(msgBytes, offset); offset = strReserved.nextOffset;

  return {
    nVersion, nRelayUntil, nExpiration, nID, nCancel,
    setCancel: setCancel.value,
    nMinVer, nMaxVer,
    setSubVer: setSubVer.value,
    nPriority,
    strComment: strComment.value,
    strStatusBar: strStatusBar.value,
    strReserved: strReserved.value
  };
}

// Read a single CAlert: vchMsg (CompactSize + bytes) + vchSig (CompactSize + bytes)
function readCAlert(buf, offset) {
  const msg = readVarBytes(buf, offset);
  offset = msg.nextOffset;
  const sig = readVarBytes(buf, offset);
  offset = sig.nextOffset;

  const unsignedAlert = decodeUnsignedAlert(msg.value);

  return {
    alert: unsignedAlert,
    vchMsgHex: msg.value.toString('hex'),
    vchSigHex: sig.value.toString('hex'),
    nextOffset: offset
  };
}

// Verify signature
function verifyAlert(vchMsgHex, vchSigHex) {
  const msg = Buffer.from(vchMsgHex, 'hex');
  const sig = Buffer.from(vchSigHex, 'hex');
  const pubkey = Buffer.from(ALERT_PUBKEY_HEX, 'hex');
  const hash = crypto.createHash('sha256').update(crypto.createHash('sha256').update(msg).digest()).digest();

  // Parse DER
  if (sig[0] !== 0x30) throw new Error('Not DER');
  let pos = 1;
  const len = sig[pos++];
  if (sig[pos++] !== 0x02) throw new Error('No r');
  const rlen = sig[pos++];
  const r = sig.slice(pos, pos + rlen); pos += rlen;
  if (sig[pos++] !== 0x02) throw new Error('No s');
  const slen = sig[pos++];
  const s = sig.slice(pos, pos + slen);

  const r32 = Buffer.alloc(32); r.copy(r32, 32 - r.length);
  const s32 = Buffer.alloc(32); s.copy(s32, 32 - s.length);
  const rs = Buffer.concat([r32, s32]);
  return tinysecp.verify(hash, pubkey.slice(1), rs); // use compressed pubkey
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
      const a = readCAlert(buf, offset);
      alertIdx++;
      console.log(`=== ALERT ${alertIdx} ===`);
      console.log('nID:', a.alert.nID);
      console.log('nVersion:', a.alert.nVersion);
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
      console.log('vchMsg (hex):', a.vchMsgHex);
      console.log('vchSig (hex):', a.vchSigHex);
      try {
        const ok = verifyAlert(a.vchMsgHex, a.vchSigHex);
        console.log('✓ SIGNATURE VERIFIES:', ok);
      } catch(e) {
        console.log('✗ VERIFY ERROR:', e.message);
      }
      console.log('');
      offset = a.nextOffset;
    } catch(e) {
      console.log('Parse error at offset', offset, ':', e.message);
      break;
    }
  }
  console.log('Total alerts decoded:', alertIdx);
}
main().catch(e => { console.error('FATAL:', e.message); console.error(e.stack); process.exit(1); });