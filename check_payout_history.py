#!/usr/bin/env python3
"""
Busca evidencia de pagos reales en zhangjiayang6835-cyber/bounty-plaza
- Issues cerrados con PRs merged
- Comentarios de "paid" o "payout"
- Verifica si JOJOBUDDHAMAN313 u otros recibieron pago
"""

import urllib.request
import subprocess
import json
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

print("=" * 60)
print("BÚSQUEDA: EVIDENCIA DE PAGOS REALES EN BOUNTY-PLAZA")
print("=" * 60)

# Check closed issues in bounty-plaza
print("\n1. Issues CERRADOS en zhangjiayang6835-cyber/bounty-plaza")
try:
    issues = gh_api("/repos/zhangjiayang6835-cyber/bounty-plaza/issues?state=closed&per_page=50")
    for issue in issues[:20]:
        num = issue.get("number")
        title = issue.get("title", "")[:80]
        body = issue.get("body", "")
        
        # Look for payment keywords
        if any(kw in body.lower() for kw in ["paid", "payout", "reward", "claimed", "completed", "merged"]):
            print(f"\n  #{num}: {title}")
            # Get comments
            try:
                comments = gh_api(f"/repos/zhangjiayang6835-cyber/bounty-plaza/issues/{num}/comments")
                for c in comments[:10]:
                    user = c.get("user", {}).get("login", "")
                    cbody = c.get("body", "")
                    if any(kw in cbody.lower() for kw in ["paid", "payout", "reward", "sent", "tx", "transaction", "hash", "0x"]):
                        print(f"    @{user}: {cbody[:300]}")
            except:
                pass
except Exception as e:
    print(f"Error: {e}")

# Check PRs in bounty-plaza
print("\n\n2. Pull Requests en zhangjiayang6835-cyber/bounty-plaza")
try:
    prs = gh_api("/repos/zhangjiayang6835-cyber/bounty-plaza/pulls?state=all&per_page=50")
    for pr in prs[:20]:
        num = pr.get("number")
        title = pr.get("title", "")[:80]
        state = pr.get("state")
        merged = pr.get("merged_at")
        if merged:
            print(f"\n  PR #{num} [MERGED]: {title}")
            print(f"    Merged: {merged}")
            # Check if bounty-related
            if pr.get("body"):
                body = pr.get("body", "")[:300]
                if "bounty" in body.lower() or "claim" in body.lower():
                    print(f"    Bounty-related: {body}")
except Exception as e:
    print(f"Error: {e}")

# Check JOJOBUDDHAMAN313 activity - they claimed Furnace#2
print("\n\n3. Verificar si JOJOBUDDHAMAN313 recibió pago en Furnace")
print("   (claimed IES-BoilerRoom/Furnace#2 with wallet)")

# Search for this user's PRs
try:
    # Search for PRs by this user
    q = urllib.parse.quote('author:JOJOBUDDHAMAN313 is:pr')
    data = gh_api(f"/search/issues?q={q}&per_page=20")
    items = data.get("items", [])
    print(f"   PRs por JOJOBUDDHAMAN313: {len(items)}")
    for item in items[:10]:
        repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
        title = item.get("title", "")[:80]
        state = item.get("state")
        print(f"     [{repo}#{item.get('number')}] {title} ({state})")
except Exception as e:
    print(f"   Error: {e}")

# Search for "payout" or "paid" in all bounty-plaza issues
print("\n\n4. Buscar 'payout' o 'paid' en TODOS los issues bounty-plaza")
try:
    q = urllib.parse.quote('repo:zhangjiayang6835-cyber/bounty-plaza (payout OR paid OR "tx hash" OR transaction)')
    data = gh_api(f"/search/issues?q={q}&per_page=30")
    items = data.get("items", [])
    print(f"   Encontrados: {len(items)}")
    for item in items[:15]:
        print(f"     #{item.get('number')}: {item.get('title', '')[:80]}")
except Exception as e:
    print(f"   Error: {e}")

# Check if there are any "merged" PRs in the IES-BoilerRoom repos that were bounty claims
print("\n\n5. Buscar PRs merged en IES-BoilerRoom/wgsl-transcendental-math-core")
try:
    prs = gh_api("/repos/IES-BoilerRoom/wgsl-transcendental-math-core/pulls?state=closed&per_page=30")
    for pr in prs:
        if pr.get("merged_at"):
            num = pr.get("number")
            title = pr.get("title", "")[:80]
            author = pr.get("user", {}).get("login", "")
            merged = pr.get("merged_at")
            print(f"   PR #{num} by @{author} [MERGED {merged[:10]}]: {title}")
            # Check body for bounty reference
            body = pr.get("body", "")[:200] if pr.get("body") else ""
            if body:
                print(f"     Body: {body}")
except Exception as e:
    print(f"Error: {e}")

print("\n\n6. Buscar PRs merged en IES-BoilerRoom/Furnace")
try:
    prs = gh_api("/repos/IES-BoilerRoom/Furnace/pulls?state=closed&per_page=30")
    for pr in prs:
        if pr.get("merged_at"):
            num = pr.get("number")
            title = pr.get("title", "")[:80]
            author = pr.get("user", {}).get("login", "")
            merged = pr.get("merged_at")
            print(f"   PR #{num} by @{author} [MERGED {merged[:10]}]: {title}")
            body = pr.get("body", "")[:200] if pr.get("body") else ""
            if body:
                print(f"     Body: {body}")
except Exception as e:
    print(f"Error: {e}")

# Check the user who claimed: hoangnamtaichua-prog, JOJOBUDDHAMAN313, piaoshuweb3
print("\n\n7. Verificar usuarios activos en claims")
for user in ["JOJOBUDDHAMAN313", "hoangnamtaichua-prog", "piaoshuweb3", "toddkenner502-sys"]:
    try:
        q = urllib.parse.quote(f'author:{user} repo:IES-BoilerRoom/Furnace is:pr')
        data = gh_api(f"/search/issues?q={q}&per_page=10")
        items = data.get("items", [])
        if items:
            print(f"\n   @{user} PRs en Furnace:")
            for item in items:
                print(f"     #{item.get('number')}: {item.get('title', '')[:60]} ({item.get('state')})")
    except:
        pass