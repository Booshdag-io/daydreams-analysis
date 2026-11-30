const ADDR = "SP15J2EXFDWMTHHE230J8BCMAKQ8K2S7E8MD7PX90";
const DEADLINE = Date.parse("2026-12-02T17:00:00Z");
const GIVEUP = Date.parse("2026-12-04T18:00:00Z");
const now = Date.now();
let j;
try {
  const r = await fetch("https://api.hiro.so/extended/v1/address/" + ADDR + "/transactions_with_transfers?limit=30");
  if (!r.ok) return { state: input.state, note: "hiro_http_" + r.status };
  j = await r.json();
} catch (e) {
  return { state: input.state, note: "fetch_err" };
}
let inc = 0;
for (const t of (j.results || [])) {
  if (t.tx_status !== "success") continue;
  const gotFt = (t.ft_transfers || []).some(f => f.recipient === ADDR && String(f.asset_identifier || "").indexOf("sbtc-token") >= 0);
  const gotStx = (t.stx_transfers || []).some(s => s.recipient === ADDR);
  if (gotFt || gotStx) inc++;
}
const prev = input.state && typeof input.state.seen === "number" ? input.state.seen : 0;
if (inc > prev) {
  return { done: true, state: { seen: inc }, send: { prompt: "PAGO AIBTC DETECTADO en SP15J2EXFDWMTHHE230J8BCMAKQ8K2S7E8MD7PX90 (" + inc + " transferencias entrantes). Verifica monto sBTC/STX via Hiro API, registra en PAGOS.md como COBRADA y actualiza PROGRESO.md, REPORTE.md y OPORTUNIDADES.json (bounty mwvrzr5p05b412c77bfd)." } };
}
if (now > GIVEUP) {
  return { done: true, state: input.state, send: { prompt: "AIBTC bounty mwvrzr5p05b412c77bfd sigue SIN pago mas de 24h tras el deadline 2026-12-02T17:00Z. Revisa el estado del bounty en AIBTC, abre seguimiento/reclamo si procede, marca PAGO_PENDIENTE en OPORTUNIDADES.json y anota en PENDIENTES_HUMANO.md si requiere intervencion." } };
}
return { state: { seen: inc } };
