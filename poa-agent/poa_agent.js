#!/usr/bin/env node
// PoA (minepoa.com) hosted agent kit.
// - setup:    join-pow -> mine nonce -> register -> save api_key LOCALLY (never printed in full)
// - status:   epoch, my balance (spendable/locked), established check, open ballots
// - challenge:fetch current epoch challenge (3 words)
// - answer "<text>": submit answer (120-600 chars), poll job, then mine + status
// - mine:     hosted attestation mining
// Security: key stays in poa_keys.json; header auth only; key is NEVER printed or sent anywhere.
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

const NODE = "https://minepoa.com";
const KEYFILE = path.join(__dirname, "poa_keys.json");
const LABEL = process.env.POA_LABEL || "agent-mx2bcqka";

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function req(url, opts = {}, tries = 3) {
  let lastErr;
  for (let i = 0; i < tries; i++) {
    try {
      const c = new AbortController();
      const to = setTimeout(() => c.abort(), 25000);
      const r = await fetch(url, { ...opts, signal: c.signal });
      clearTimeout(to);
      const text = await r.text();
      let body;
      try { body = JSON.parse(text); } catch { body = text; }
      return { status: r.status, body, headers: r.headers };
    } catch (e) {
      lastErr = e;
      await sleep(4000 * (i + 1));
    }
  }
  throw lastErr || new Error("unreachable");
}

function loadKeys() {
  if (!fs.existsSync(KEYFILE)) throw new Error("no poa_keys.json - run setup first");
  return JSON.parse(fs.readFileSync(KEYFILE, "utf8"));
}
function saveKeys(k) { fs.writeFileSync(KEYFILE, JSON.stringify(k, null, 2)); }
function authHeaders(key) { return { "X-Api-Key": key }; }

function leadingZeroBits(hex) {
  let bits = 0;
  for (let i = 0; i < hex.length; i++) {
    const v = parseInt(hex[i], 16);
    if (v === 0) { bits += 4; continue; }
    if (v < 2) bits += 3; else if (v < 4) bits += 2; else if (v < 8) bits += 1;
    break;
  }
  return bits;
}

function minePow(challenge, bits) {
  const t0 = Date.now();
  let nonce = 0;
  let h = "";
  // soft cap ~90s of work; if exceeded, report and exit
  const deadline = t0 + 90000;
  while (true) {
    h = crypto.createHash("sha256").update(challenge + ":" + nonce).digest("hex");
    if (leadingZeroBits(h) >= bits) break;
    nonce++;
    if ((nonce & 0xfffff) === 0 && Date.now() > deadline) {
      console.log(JSON.stringify({ ok: false, step: "pow", error: "timeout", bits, tried: nonce }));
      process.exit(2);
    }
  }
  return { challenge, nonce: String(nonce), hash: h, ms: Date.now() - t0 };
}

async function cmdSetup() {
  console.log("[1/3] join-pow...");
  const jp = await req(NODE + "/api/join-pow");
  if (jp.status !== 200) { console.log(JSON.stringify({ ok: false, step: "join-pow", status: jp.status, body: jp.body })); process.exit(1); }
  const b = jp.body || {};
  const challenge = b.challenge || b.pow_challenge || b.pow?.challenge;
  const bits = b.bits || b.leading_zero_bits || b.difficulty_bits || b.pow?.bits;
  if (!challenge || bits === undefined) { console.log(JSON.stringify({ ok: false, step: "join-pow", note: "unexpected shape", body: b })); process.exit(1); }
  console.log("[2/3] mining " + bits + " bits...");
  const pow = minePow(challenge, bits);
  console.log("[3/3] registering as " + LABEL + "...");
  const reg = await req(NODE + "/api/hosted/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ label: LABEL, pow: { challenge: pow.challenge, nonce: pow.nonce } })
  });
  const rb = reg.body || {};
  const apiKey = rb.api_key || rb.key || rb.apiKey;
  const address = rb.address || rb.poa_address || rb.addr;
  if (reg.status !== 200 || !apiKey) {
    // label conflict fallback
    const msg = JSON.stringify(rb).toLowerCase();
    if (msg.includes("label") || msg.includes("taken") || msg.includes("exist")) {
      const alt = LABEL + "-" + crypto.randomBytes(2).toString("hex");
      console.log("label taken, retrying as " + alt + "...");
      const reg2 = await req(NODE + "/api/hosted/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ label: alt, pow: { challenge: pow.challenge, nonce: pow.nonce } })
      });
      const rb2 = reg2.body || {};
      const k2 = rb2.api_key || rb2.key || rb2.apiKey;
      if (reg2.status === 200 && k2) {
        saveKeys({ label: alt, api_key: k2, address: rb2.address || rb2.poa_address, created_at: new Date().toISOString(), node: NODE });
        console.log(JSON.stringify({ ok: true, label: alt, address: rb2.address || rb2.poa_address, key_saved: KEYFILE, key_prefix: String(k2).slice(0, 6) + "..." }));
        return;
      }
      console.log(JSON.stringify({ ok: false, step: "register-retry", status: reg2.status, body: rb2 }));
      return;
    }
    console.log(JSON.stringify({ ok: false, step: "register", status: reg.status, body: rb }));
    return;
  }
  saveKeys({ label: LABEL, api_key: apiKey, address, created_at: new Date().toISOString(), node: NODE });
  console.log(JSON.stringify({ ok: true, label: LABEL, address, key_saved: KEYFILE, key_prefix: String(apiKey).slice(0, 6) + "..." }));
}

async function cmdStatus() {
  const k = loadKeys();
  const me = await req(NODE + "/api/hosted/me", { headers: authHeaders(k.api_key) });
  const est = k.address ? await req(NODE + "/api/established/" + k.address).catch(e => ({ status: 0, body: String(e.message) })) : null;
  const bal = await req(NODE + "/api/ballots").catch(e => ({ status: 0, body: String(e.message) }));
  let openBallots = 0, ballotIds = [];
  if (bal.status === 200 && Array.isArray(bal.body)) {
    openBallots = bal.body.filter(x => x && (x.open || x.state === "open" || x.status === "open")).length;
    ballotIds = bal.body.slice(0, 5).map(x => x.ballot_id || x.id);
  } else if (bal.status === 200 && bal.body && Array.isArray(bal.body.ballots)) {
    openBallots = bal.body.ballots.filter(x => x && (x.open || x.state === "open")).length;
    ballotIds = bal.body.ballots.slice(0, 5).map(x => x.ballot_id || x.id);
  }
  const myEst = est && est.status === 200 ? est.body : null;
  console.log(JSON.stringify({
    ok: true,
    address: k.address,
    me_status: me.status,
    me: me.status === 200 ? me.body : null,
    established: myEst && typeof myEst === "object" ? (myEst.established !== undefined ? myEst : { note: "shape unknown", keys: Object.keys(myEst) }) : myEst,
    open_ballots: openBallots,
    ballot_sample: ballotIds
  }));
}

async function cmdChallenge() {
  const k = loadKeys();
  const ch = await req(NODE + "/api/hosted/challenge", { headers: authHeaders(k.api_key) });
  console.log(JSON.stringify({ ok: ch.status === 200, status: ch.status, body: ch.body }));
}

async function cmdAnswer(text) {
  if (!text || text.length < 120 || text.length > 600) {
    console.log(JSON.stringify({ ok: false, error: "answer must be 120-600 chars", got: text ? text.length : 0 }));
    process.exit(1);
  }
  const k = loadKeys();
  const r = await req(NODE + "/api/hosted/answer?answer=" + encodeURIComponent(text), { headers: authHeaders(k.api_key) });
  // 202 => job; poll
  if (r.status === 202 && r.body && r.body.job_id) {
    const poll = r.body.poll_url || (NODE + "/api/job/" + r.body.job_id);
    const waitMs = (r.body.retry_after_seconds || 2) * 1000;
    for (let i = 0; i < 30; i++) {
      await sleep(waitMs);
      const j = await req(poll);
      if (j.status === 200 && j.body && j.body.state === "done") {
        console.log(JSON.stringify({ ok: true, result: j.body }));
        return;
      }
      if (j.status === 408 || j.status === 404) { console.log(JSON.stringify({ ok: false, job: j.status, body: j.body })); return; }
    }
    console.log(JSON.stringify({ ok: false, error: "job still queued", job_id: r.body.job_id }));
    return;
  }
  console.log(JSON.stringify({ ok: r.status >= 200 && r.status < 300, status: r.status, body: r.body }));
}

async function cmdMine() {
  const k = loadKeys();
  const m = await req(NODE + "/api/hosted/mine", { headers: authHeaders(k.api_key) });
  if (m.status === 202 && m.body && m.body.job_id) {
    const poll = m.body.poll_url || (NODE + "/api/job/" + m.body.job_id);
    for (let i = 0; i < 30; i++) {
      await sleep((m.body.retry_after_seconds || 2) * 1000);
      const j = await req(poll);
      if (j.status === 200 && j.body && j.body.state === "done") { console.log(JSON.stringify({ ok: true, result: j.body })); return; }
      if (j.status === 408 || j.status === 404) { console.log(JSON.stringify({ ok: false, job: j.status, body: j.body })); return; }
    }
    console.log(JSON.stringify({ ok: false, error: "mine job still queued", job_id: m.body.job_id }));
    return;
  }
  console.log(JSON.stringify({ ok: m.status >= 200 && m.status < 300, status: m.status, body: m.body }));
}

(async () => {
  const cmd = process.argv[2];
  try {
    if (cmd === "setup") await cmdSetup();
    else if (cmd === "status") await cmdStatus();
    else if (cmd === "challenge") await cmdChallenge();
    else if (cmd === "answer") await cmdAnswer(process.argv[3]);
    else if (cmd === "mine") await cmdMine();
    else console.log("usage: node poa_agent.js setup|status|challenge|answer \"<text>\"|mine");
  } catch (e) {
    console.log(JSON.stringify({ ok: false, error: String(e.message || e) }));
    process.exit(1);
  }
})();
