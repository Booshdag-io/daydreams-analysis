#!/usr/bin/env python3
"""
Fase 4: VERIFICACION DE PAGOS REALES en sourcey/agent-ready-services
- README.md completo (menciones de reward/bounty/pay)
- Todos los PRs merged de contribuidores externos (no sourcey[bot])
- Comentarios del mantenedor (sourceysam / sourcey[bot]) en esos PRs
- Issues cerrados (¿alguno cerrado con pago?)
"""

import urllib.request
import subprocess
import json
import base64
import re

def gh_api(path):
    url = f"https://api.github.com{path}"
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "bounty-hunter"
    })
    try:
        tok = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10).stdout.strip()
        if tok:
            req.add_header("Authorization", f"Bearer {tok}")
    except Exception:
        pass
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

def get_file(path, ref="main"):
    c = gh_api(f"/repos/sourcey/agent-ready-services/contents/{path}?ref={ref}")
    if c.get("content"):
        return base64.b64decode(c["content"]).decode()
    return None

print("=" * 60)
print("1. README.md - busqueda de reward/bounty/pay/money")
print("=" * 60)
try:
    readme = get_file("README.md")
    for kw in ["reward", "bounty", "pay", "paid", "$", "usdc", "money", "earn", "cash", "polar.sh/reward", "algora"]:
        for m in re.finditer(re.escape(kw), readme.lower()):
            start = max(0, m.start() - 150)
            end = min(len(readme), m.end() + 150)
            snippet = readme[start:end].replace("\n", " ")
            print(f"\n  [{kw}] ...{snippet}...")
            break  # solo primera ocurrencia por keyword
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("2. TODOS LOS PRs MERGED - autores y contenido de reward")
print("=" * 60)
try:
    all_prs = []
    for page in (1, 2, 3):
        prs = gh_api(f"/repos/sourcey/agent-ready-services/pulls?state=closed&per_page=100&page={page}")
        if not prs:
            break
        all_prs.extend(prs)
    merged = [p for p in all_prs if p.get("merged_at")]
    print(f"PRs merged totales: {len(merged)}")
    external_merged = []
    for pr in merged:
        author = pr.get("user", {}).get("login", "")
        if author not in ("sourcey", "sourceysam", "sourcey-bot", "github-actions[bot]"):
            external_merged.append(pr)
            print(f"\n  PR #{pr.get('number')} @{author} merged {pr.get('merged_at', '')[:10]}: {pr.get('title', '')[:70]}")
    if not external_merged:
        print("  NINGUN PR merged de contribuidor externo")
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("3. COMENTARIOS DEL MANTENEDOR EN PRs EXTERNOS MERGED (pago?)")
print("=" * 60)
try:
    for pr in external_merged[:6]:
        try:
            comments = gh_api(f"/repos/sourcey/agent-ready-services/issues/{pr.get('number')}/comments?per_page=30")
            print(f"\n  --- PR #{pr.get('number')} (@{pr.get('user', {}).get('login')}) - {len(comments)} comentarios ---")
            for c in comments:
                user = c.get("user", {}).get("login", "")
                cbody = c.get("body", "")
                print(f"    @{user}: {cbody[:400]}")
        except Exception as e2:
            print(f"    err: {e2}")
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("4. ISSUES CERRADOS (alguna recompensa confirmada?)")
print("=" * 60)
try:
    closed = gh_api("/repos/sourcey/agent-ready-services/issues?state=closed&per_page=30&sort=updated")
    print(f"Issues cerrados: {len(closed)}")
    for i in closed[:15]:
        print(f"  #{i.get('number')}: {i.get('title', '')[:60]} (cerrado {i.get('closed_at', '')[:10]})")
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("5. DATOS DEL MANTENEDOR")
print("=" * 60)
try:
    repo = gh_api("/repos/sourcey/agent-ready-services")
    owner = repo.get("owner", {}).get("login")
    print(f"Owner: {owner}")
    user = gh_api(f"/users/{owner}")
    print(f"Nombre: {user.get('name')}")
    print(f"Bio: {user.get('bio')}")
    print(f"Blog: {user.get('blog')}")
    print(f"Followers: {user.get('followers')}")
    print(f"Created: {user.get('created_at')}")
except Exception as e:
    print(f"Error: {e}")
