#!/usr/bin/env python3
"""
Verifica si IES-BoilerRoom y zhangjiayang6835-cyber son repos reales o honeypots.
Busca:
1. History de commits (debe haber actividad)
2. Contributors reales
3. Links de claim/escrow en el issue original
4. Comentarios del bot Polar con "Claim this bounty"
"""

import urllib.request
import subprocess
import json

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
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode())

def check_repo_history(repo):
    """Verifica si el repo tiene historial real de commits"""
    print(f"\n=== {repo} History ===")
    try:
        # Get commits
        commits = gh_api(f"/repos/{repo}/commits?per_page=10")
        if commits:
            oldest = commits[-1]
            print(f"  Commits más antiguos: {oldest.get('commit', {}).get('author', {}).get('date', 'unknown')}")
            print(f"  Último commit: {commits[0].get('commit', {}).get('author', {}).get('date', 'unknown')}")
            print(f"  Primer autor: {commits[-1].get('author', {}).get('login', 'N/A')}")
        return len(commits) > 0
    except Exception as e:
        print(f"  Error: {e}")
        return False

def check_issues_with_polar_bot(repo, issue_num):
    """Busca si hay comentario con enlace de claim polar"""
    print(f"\n=== {repo}#{issue_num} Comments (buscando Polar bot) ===")
    try:
        comments = gh_api(f"/repos/{repo}/issues/{issue_num}/comments")
        found_claim = False
        for c in comments:
            user = c.get("user", {}).get("login", "")
            body = c.get("body", "")
            # Look for polar.sh links or claim instructions
            if "polar.sh" in body.lower() or "claim" in body.lower():
                print(f"  [{user}]: {body[:300]}")
                found_claim = True
        if not found_claim:
            print("  Sin comentarios de claim encontrados")
        return found_claim
    except Exception as e:
        print(f"  Error: {e}")
        return False

# Check IES-BoilerRoom first issue
print("=" * 60)
print("VERIFICACIÓN: IES-BoilerRoom/bounty-plaza")
print("=" * 60)

# Check main repo history
check_repo_history("IES-BoilerRoom/bounty-plaza")

# Check contributors
print("\n=== Contributors ===")
try:
    contribs = gh_api("/repos/IES-BoilerRoom/bounty-plaza/stats/contributors")
    if contribs:
        for c in contribs[:10]:
            print(f"  {c.get('author', {}).get('login')}: {c.get('total', 0)} commits")
    else:
        print("  No contributors data (posiblemente nuevo repo)")
except Exception as e:
    print(f"  Error: {e}")

# Check issue #2 details with full body
print("\n=== Issue #2 Detalle Completo ===")
issue = gh_api("/repos/IES-BoilerRoom/grpc-http2-hpack-framing/issues/2")
print(f"Title: {issue.get('title')}")
print(f"Body:\n{issue.get('body', '')[:1500]}")
print(f"Labels: {[l.get('name') for l in issue.get('labels', [])]}")

# Check all comments for claim links
check_issues_with_polar_bot("IES-BoilerRoom/grpc-http2-hpack-framing", 2)

# Now check zhangjiayang6835-cyber
print("\n" + "=" * 60)
print("VERIFICACIÓN: zhangjiayang6835-cyber/bounty-plaza")
print("=" * 60)

check_repo_history("zhangjiayang6835-cyber/bounty-plaza")

print("\n=== Issue #4379 Detalle Completo ===")
try:
    issue = gh_api("/repos/zhangjiayang6835-cyber/bounty-plaza/issues/4379")
    print(f"Title: {issue.get('title')}")
    print(f"Body:\n{issue.get('body', '')[:1500]}")
    print(f"Labels: {[l.get('name') for l in issue.get('labels', [])]}")
    check_issues_with_polar_bot("zhangjiayang6835-cyber/bounty-plaza", 4379)
except Exception as e:
    print(f"Error: {e}")

# Search for original bounty creation comment (the one that would have claim link)
print("\n" + "=" * 60)
print("BÚSQUEDA: Comentarios iniciales con reward/escrow")
print("=" * 60)

for repo_issue in [
    "IES-BoilerRoom/grpc-http2-hpack-framing",
    "IES-BoilerRoom/ed25519-ct-limb-verifier",
]:
    repo, num = repo_issue.split("#")
    try:
        # Get first few comments to find bounty creator
        comments = gh_api(f"/repos/{repo}/issues/{num}/comments?per_page=20")
        print(f"\n{repo_issue} - Primeros {len(comments)} comentarios:")
        for i, c in enumerate(comments[:5]):
            user = c.get("user", {}).get("login", "")
            body = c.get("body", "")[:200]
            print(f"  [{i+1}] @{user}: {body}")
    except Exception as e:
        print(f"Error: {e}")