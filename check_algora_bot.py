#!/usr/bin/env python3
"""Busca issues con comentarios de bots oficiales Algora/Polar (escrow real)."""
import urllib.request, urllib.parse, json, subprocess, re

def gh_api(path):
    url = f"https://api.github.com{path}"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "bounty-scout"})
    try:
        tok = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10).stdout.strip()
        if tok: req.add_header("Authorization", f"Bearer {tok}")
    except: pass
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

# Buscar comments de bots oficiales en issues con bounty
# Bots conocidos: algora-pbc[bot], drips-wave[bot], polar-sh[bot], opire[bot]
bot_logins = ["algora-pbc[bot]", "drips-wave[bot]", "polar-sh[bot]", "polar[bot]", "opire[bot]", "opire-bot[bot]"]

# Buscar en search: issues con bounty + comment de bot
print("=== Buscar issues con 'bounty' Y comment de bot oficial ===")
try:
    # Primero busca issues con bounty abiertos, luego filtra por comments de bots
    q = urllib.parse.quote('bounty state:open is:issue')
    data = gh_api(f"/search/issues?q={q}&per_page=100&sort=updated&order=desc")
    items = data.get("items", [])
    print(f"Total issues 'bounty' open: {data.get('total_count')} (analizando últimos 100)")
    
    real_escrow = []
    for it in items:
        repo_url = it.get("repository_url", "").replace("https://api.github.com/repos/", "")
        num = it.get("number")
        title = it.get("title", "")[:80]
        # Check comments for bot
        try:
            comments = gh_api(f"/repos/{repo_url}/issues/{num}/comments")
            for c in comments:
                user = c.get("user", {}).get("login", "")
                body = c.get("body", "")
                if user in bot_logins or any(bot in body for bot in ["console.algora.io", "polar.sh/bounty", "claim your bounty", "escrow", "funded"]):
                    real_escrow.append((repo_url, num, title, user, body[:300]))
        except: pass
    
    if real_escrow:
        print(f"\n✅ ENCONTRADOS {len(real_escrow)} issues con escrow real:")
        for repo, num, title, user, body in real_escrow[:20]:
            print(f"  {repo}#{num}: {title}")
            print(f"    bot: {user}")
            print(f"    comment: {body}")
    else:
        print("\n❌ Ningún issue con bot oficial en últimos 100")
        
except Exception as e:
    print(f"Search error: {e}")

# Buscar específicamente "algora-pbc[bot]" en comments
print("\n\n=== Buscar comments de algora-pbc[bot] ===")
try:
    # No hay search de comments directo, usar search issues con mention
    q = urllib.parse.quote('"algora-pbc[bot]" in:comments state:open')
    data = gh_api(f"/search/issues?q={q}&per_page=20")
    print(f"Total: {data.get('total_count')}")
    for it in data.get("items", []):
        repo = it.get("repository_url", "").replace("https://api.github.com/repos/", "")
        print(f"  {repo}#{it.get('number')}: {it.get('title')[:100]}")
except Exception as e:
    print(f"Search error: {e}")

# Buscar "polar.sh" + "escrow" en body
print("\n\n=== Buscar 'polar.sh' + 'escrow' ===")
try:
    q = urllib.parse.quote('"polar.sh" "escrow" state:open')
    data = gh_api(f"/search/issues?q={q}&per_page=20")
    print(f"Total: {data.get('total_count')}")
    for it in data.get("items", []):
        repo = it.get("repository_url", "").replace("https://api.github.com/repos/", "")
        print(f"  {repo}#{it.get('number')}: {it.get('title')[:100]}")
except Exception as e:
    print(f"Search error: {e}")

# Buscar "Funding Status: Held in escrow" (patrón WholeTroutMedia)
print("\n\n=== Buscar 'Funding Status: Held in escrow' ===")
try:
    q = urllib.parse.quote('"Funding Status: Held in escrow" state:open')
    data = gh_api(f"/search/issues?q={q}&per_page=20")
    print(f"Total: {data.get('total_count')}")
    for it in data.get("items", []):
        repo = it.get("repository_url", "").replace("https://api.github.com/repos/", "")
        print(f"  {repo}#{it.get('number')}: {it.get('title')[:100]}")
except Exception as e:
    print(f"Search error: {e}")

# Verificar WholeTroutMedia comments para bots
print("\n\n=== WholeTroutMedia comments check ===")
for num in [1, 2]:
    try:
        comments = gh_api(f"/repos/WholeTroutMedia/agent-conformance-quarantine/issues/{num}/comments")
        for c in comments:
            user = c.get("user", {}).get("login", "")
            body = c.get("body", "")
            print(f"  #{num} @{user}: {body[:300]}")
    except: pass