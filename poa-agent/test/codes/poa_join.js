let st = 0, body = "";
try {
  const r = await fetch("https://minepoa.com/api/join-pow");
  st = r.status;
  body = (await r.text()).slice(0, 200);
} catch (e) {
  return { note: "fetch_err" };
}
const prev = input.state && typeof input.state.ok === "number" ? input.state.ok : 0;
if (st === 200 && prev !== 1) {
  return { done: true, state: { ok: 1 }, send: { prompt: "PoA minepoa.com REABRIO las altas nuevas (GET /api/join-pow ahora responde 200). Ejecutar: node poa-agent/poa_agent.js setup (clave pk_ se guarda solo en poa_keys.json local, nunca imprimirla completa). Luego status, forum intro read-first, responder challenge del epoch y attest/mine. Recordar: sin invited_by (honesto)." } };
}
return { state: { ok: st === 200 ? 1 : 0, last_status: st, last_body: body } };
