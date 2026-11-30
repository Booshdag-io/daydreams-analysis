#!/usr/bin/env python3
"""Busca links de claim Algora en comments de issues."""
import urllib.request, urllib.parse, json, subprocess

def gh_api(path):
    url = f"https://api.github.com{path}"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "bounty-scout"})
    try:
        tok = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10).stdout.strip()
        if tok: req.add_header("Authorization", f"Bearer {tok}")
    except: pass
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

# Issues con montos explícitos que están OPEN
targets = [
    ("paraloom-labs/paraloom-core", 1447),  # $400
    ("paraloom-labs/paraloom-core", 1363),  # $150
    ("paraloom-labs/paraloom-core", 1356),  # $150
    ("paraloom-labs/paraloom-prover-wasm", 55),  # sin monto explícito
    ("paraloom-labs/paraloom-core", 1462),  # sin monto explícito
    ("paraloom-labs/paraloom-core", 1460),  # sin monto explícito
]

for repo, num in targets:
    try:
        comments = gh_api(f"/repos/{repo}/issues/{num}/comments")
        algora_claims = []
        for c in comments:
            body = c.get("body", "")
            if "console.algora" in body or "algora.io/claim" in body or "algora.io/bounty" in body:
                algora_claims.append((c.get("user", {}).get("login"), body[:300]))
        print(f"\n{repo}#{num}: {len(algora_claims)} Algora claim links")
        for user, body in algora_claims:
            print(f"  @{user}: {body}")
    except Exception as e:
        print(f"{repo}#{num} ERROR: {e}")

# También buscar en búsqueda general issues con "console.algora.io" en body
print("\n\n=== Búsqueda general: console.algora.io en issues abiertos ===")
try:
    q = urllib.parse.quote('"console.algora.io" in:body state:open')
    data = gh_api(f"/search/issues?q={q}&per_page=30")
    print(f"Total: {data.get('total_count')}")
    for it in data.get("items", [])[:20]:
        repo = it.get("repository_url", "").replace("https://api.github.com/repos/", "")
        print(f"  {repo}#{it.get('number')}: {it.get('title')[:80]}")
except Exception as e:
    print(f"Search error: {e}")