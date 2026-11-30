// Dry-run harness for the 3 automation code snippets.
// Wraps each file's code in an async(input) sandbox and executes it with real fetch.
// Safe: none of the snippets have side effects (baseline/observational paths return state only).
const fs = require("fs");
const path = require("path");

const files = ["aibtc.js", "pledge.js", "poa_join.js"];
const dir = path.join(__dirname, "codes");

(async () => {
  for (const f of files) {
    const code = fs.readFileSync(path.join(dir, f), "utf8");
    let fn;
    try {
      fn = new Function("input", `"use strict";\nreturn (async () => {\n${code}\n})();`);
    } catch (e) {
      console.log(f, "=> SYNTAX ERROR:", e.message);
      continue;
    }
    try {
      const t0 = Date.now();
      const out = await fn({ state: null, now: Date.now(), runs: 0, args: null });
      console.log(f, "=> OK in", Date.now() - t0, "ms:", JSON.stringify(out).slice(0, 300));
    } catch (e) {
      console.log(f, "=> RUNTIME ERROR:", e.message);
    }
  }
})();
