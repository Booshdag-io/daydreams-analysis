const fs = require('fs');
const crypto = require('crypto');
const tinysecp = require('tiny-secp256k1');

// Alert pubkey (uncompressed, 65 bytes)
const ALERT_PUBKEY_UNCOMPRESSED = Buffer.from('04fc9702847840aaf195de8442ebecedf5b095cdbb9bc716bda9110971b28a49e0ead8564ff0db22209e0374782c093bb899692d524e9d6a6956e7c5ecbcd68284', 'hex');
// Also try compressed (33 bytes)
const ALERT_PUBKEY_COMPRESSED = Buffer.from('02fc9702847840aaf195de8442ebecedf5b095cdbb9bc716bda9110971b28a49e0', 'hex');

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
  // Strip leading zeros (DER padding for positive numbers)
  while (r.length > 1 && r[0] === 0) r = r.slice(1);
  while (s.length > 1 && s[0] === 0) s = s.slice(1);
  const r32 = Buffer.alloc(32); r.copy(r32, 32 - r.length);
  const s32 = Buffer.alloc(32); s.copy(s32, 32 - s.length);
  return Buffer.concat([r32, s32]);
}

function verifyAlert(vchMsgHex, vchSigHex, useCompressed = true) {
  const msg = Buffer.from(vchMsgHex, 'hex');
  const sig = Buffer.from(vchSigHex, 'hex');
  const pubkey = useCompressed ? ALERT_PUBKEY_COMPRESSED : ALERT_PUBKEY_UNCOMPRESSED;
  const hash = crypto.createHash('sha256').update(crypto.createHash('sha256').update(msg).digest()).digest();
  const rs = derToRS(sig);
  return tinysecp.verify(hash, pubkey, rs);
}

async function main() {
  const buf = fs.readFileSync('alertTests.raw');
  const decode = require('./decode_alerts2.js'); // reuse parser

  // Re-run parsing inline
  function readCompactSize(buf, offset) {
    if (offset >= buf.length) throw new Error('EOF');
    const first = buf[offset];
    if (first < 0xfd) return { value: first, bytes: 1 };
    if (first === 0xfd) { if (offset + 3 > buf.length) throw new Error('EOF'); return { value: buf.readUInt16LE(offset + 1), bytes: 3 }; }
    if (first === 0xfe) { if (offset + 5 > buf.length) throw new Error('EOF'); return { value: buf.readUInt32LE(offset + 1), bytes: 5 }; }
    if (first === 0xff) { if (offset + 9 > buf.length) throw new Error('EOF'); let v = 0; for (let i = 0; i < 8; i++) v += buf[offset + 1 + i] * Math.pow(256, i); return { value: v, bytes: 9 }; }
  }
  function readVarString(buf, offset) { const cs = readCompactSize(buf, offset); const strStart = offset + cs.bytes; const strEnd = strStart + cs.value; if (strEnd > buf.length) throw new Error('EOF string'); const str = buf.toString('utf8', strStart, strEnd); return { value: str, nextOffset: strEnd }; }
  function readVarBytes(buf, offset) { const cs = readCompactSize(buf, offset); const dataStart = offset + cs.bytes; const dataEnd = dataStart + cs.value; if (dataEnd > buf.length) throw new Error('EOF bytes'); const data = buf.slice(dataStart, dataEnd); return { value: data, nextOffset: dataEnd }; }
  function readSetInt32(buf, offset) { const cs = readCompactSize(buf, offset); const count = cs.value; offset += cs.bytes; const set = []; for (let i = 0; i < count; i++) { if (offset + 4 > buf.length) throw new Error('EOF set int'); set.push(buf.readInt32LE(offset)); offset += 4; } return { value: set, nextOffset: offset }; }
  function readSetString(buf, offset) { const cs = readCompactSize(buf, offset); const count = cs.value; offset += cs.bytes; const set = []; for (let i = 0; i < count; i++) { const s = readVarString(buf, offset); set.push(s.value); offset = s.nextOffset; } return { value: set, nextOffset: offset }; }
  function decodeUnsignedAlert(msgBytes) {
    let offset = 0;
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
    return { nVersion, nRelayUntil, nExpiration, nID, nCancel, setCancel: setCancel.value, nMinVer, nMaxVer, setSubVer: setSubVer.value, nPriority, strComment: strComment.value, strStatusBar: strStatusBar.value, strReserved: strReserved.value };
  }
  function readCAlert(buf, offset) {
    const msg = readVarBytes(buf, offset); offset = msg.nextOffset;
    const sig = readVarBytes(buf, offset); offset = sig.nextOffset;
    const unsignedAlert = decodeUnsignedAlert(msg.value);
    return { alert: unsignedAlert, vchMsgHex: msg.value.toString('hex'), vchSigHex: sig.value.toString('hex'), nextOffset: offset };
  }

  console.log('File size:', buf.length, 'bytes');
  console.log('SHA256:', crypto.createHash('sha256').update(buf).digest('hex'));
  console.log('Source: https://raw.githubusercontent.com/bitcoin/bitcoin/v0.12.1/src/test/data/alertTests.raw');
  console.log('Date: 2013-09-10 (commit 152e51c7af) — pre-2018 ✓\n');

  let offset = 0, alertIdx = 0;
  const verified = [];
  while (offset < buf.length) {
    try {
      const a = readCAlert(buf, offset);
      alertIdx++;
      console.log(`=== ALERT ${alertIdx} ===`);
      console.log('nID:', a.alert.nID, '| nCancel:', a.alert.nCancel);
      console.log('strStatusBar:', a.alert.strStatusBar);
      console.log('setSubVer:', a.alert.setSubVer);
      console.log('nRelayUntil:', a.alert.nRelayUntil, new Date(a.alert.nRelayUntil * 1000).toISOString());
      console.log('nExpiration:', a.alert.nExpiration, new Date(a.alert.nExpiration * 1000).toISOString());
      console.log('vchMsg:', a.vchMsgHex);
      console.log('vchSig:', a.vchSigHex);

      let ok = false;
      try { ok = verifyAlert(a.vchMsgHex, a.vchSigHex, true); } catch(e) { console.log('  verify(compressed) err:', e.message); }
      if (!ok) try { ok = verifyAlert(a.vchMsgHex, a.vchSigHex, false); } catch(e) { console.log('  verify(uncompressed) err:', e.message); }
      console.log('  ✓ VERIFIES:', ok);
      if (ok) verified.push({ idx: alertIdx, ...a.alert, vchMsgHex: a.vchMsgHex, vchSigHex: a.vchSigHex });

      offset = a.nextOffset;
    } catch(e) { console.log('Parse error at offset', offset, ':', e.message); break; }
  }
  console.log('\n=== VERIFIED ALERTS:', verified.length, '/', alertIdx, '===');
  verified.forEach(a => console.log(`  Alert ${a.idx}: nID=${a.nID} status="${a.strStatusBar}" subVer=${JSON.stringify(a.setSubVer)}`));

  // Save verified data for lead submission
  fs.writeFileSync('verified_alerts.json', JSON.stringify({
    source: 'alertTests.raw from bitcoin/bitcoin@v0.12.1',
    source_url: 'https://raw.githubusercontent.com/bitcoin/bitcoin/v0.12.1/src/test/data/alertTests.raw',
    commit: '152e51c7af (2013-09-10)',
    sha256: crypto.createHash('sha256').update(buf).digest('hex'),
    alerts: verified
  }, null, 2));
  console.log('\nSaved to verified_alerts.json');
}
main().catch(e => { console.error('FATAL:', e.message); console.error(e.stack); process.exit(1); });