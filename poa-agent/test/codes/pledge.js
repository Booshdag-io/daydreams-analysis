let j;
try {
  const r = await fetch("https://findsatoshi.work/api/cases");
  if (!r.ok) return { note: "http_" + r.status };
  j = await r.json();
} catch (e) {
  return { note: "fetch_err" };
}
const cases = Array.isArray(j) ? j : (j.cases || j.data || []);
const pledged = [];
for (const c of cases) {
  if (!c || typeof c !== "object") continue;
  if (c.pledged === true || (c.pledge && c.pledge.pledged === true) || (c.sats_pledged && c.sats_pledged > 0)) {
    pledged.push(c.id || c.case_id || c.slug || "?");
  }
}
const n = pledged.length;
const prev = input.state && typeof input.state.n === "number" ? input.state.n : null;
if (prev === null) return { state: { n, ids: pledged } };
if (n > prev) {
  return { state: { n, ids: pledged }, send: { prompt: "findsatoshi.work: casos CON pledge subieron de " + prev + " a " + n + " (ids: " + pledged.join(",") + "). Consulta https://findsatoshi.work/api/cases, evalua recompensa/dificultad y caza evidencia si aplica (rate limit 1 lead/caso/hora; no reenviar leads ya resueltos)." } };
}
return { state: { n, ids: pledged } };
