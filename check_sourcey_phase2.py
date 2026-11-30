#!/usr/bin/env python3
"""
Fase 2: sourcey/agent-ready-services
- Lista completa de issues scope-candidate abiertos y su estado de reclamo
- PR #426 (PAGADO $10): archivos modificados = formato del entregable
- Estructura del repo y validador
- Mecanismo de pago (comentarios del PR pagado)
"""

import urllib.request
import subprocess
import json
import base64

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
print("1. PR #426 (PAGADO $10 a ademolaaa) - DETALLE DEL ENTREGABLE")
print("=" * 60)
try:
    pr = gh_api("/repos/sourcey/agent-ready-services/pulls/426")
    print(f"Title: {pr.get('title')}")
    print(f"Author: @{pr.get('user', {}).get('login')}")
    print(f"Merged: {pr.get('merged_at')}")
    print(f"Base: {pr.get('base', {}).get('ref')}")
    print(f"Changed files: {pr.get('changed_files')}, +{pr.get('additions')}/-{pr.get('deletions')}")
    print(f"Body:\n{pr.get('body', '')[:1200]}")
except Exception as e:
    print(f"Error: {e}")

try:
    files = gh_api("/repos/sourcey/agent-ready-services/pulls/426/files?per_page=50")
    print(f"\n--- ARCHIVOS MODIFICADOS ({len(files)}) ---")
    for f in files:
        print(f"  {f.get('status')}: {f.get('filename')} (+{f.get('additions')}/-{f.get('deletions')})")
except Exception as e:
    print(f"Error files: {e}")

try:
    comments = gh_api("/repos/sourcey/agent-ready-services/issues/426/comments?per_page=50")
    print(f"\n--- COMENTARIOS PR #426 ({len(comments)}) - BUSCAR MECANISMO DE PAGO ---")
    for c in comments:
        user = c.get("user", {}).get("login", "")
        cbody = c.get("body", "")
        print(f"\n  @{user} ({c.get('created_at', '')[:10]}):")
        print(f"    {cbody[:600]}")
except Exception as e:
    print(f"Error comments: {e}")

print()
print("=" * 60)
print("2. ESTRUCTURA DEL REPO (raíz y docs)")
print("=" * 60)
try:
    contents = gh_api("/repos/sourcey/agent-ready-services/contents?ref=main")
    for item in contents:
        print(f"  [{item.get('type')}] {item.get('name')}")
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("3. ISSUES SCOPE-CANDIDATE ABIERTOS + ESTADO DE RECLAMO")
print("=" * 60)
all_candidates = []
try:
    for page in (1, 2):
        issues = gh_api(f"/repos/sourcey/agent-ready-services/issues?state=open&labels=scope-candidate&per_page=100&page={page}")
        if not issues:
            break
        all_candidates.extend(issues)
    print(f"Total scope-candidates abiertos: {len(all_candidates)}\n")
    for issue in all_candidates:
        num = issue.get("number")
        title = issue.get("title", "")
        # comentarios = posible reclamo
        try:
            comments = gh_api(f"/repos/sourcey/agent-ready-services/issues/{num}/comments?per_page=20")
        except Exception:
            comments = []
        claimers = []
        for c in comments:
            u = c.get("user", {}).get("login", "")
            b = c.get("body", "").lower()
            if u and u not in ("sourceysam", "sourcey-bot") and any(k in b for k in ["attempt", "claim", "working on", "pr:", "pull request", "i'll", "assigned"]):
                claimers.append(u)
        print(f"  #{num}: {title[:70]} | comentarios={len(comments)} | posibles claims: {sorted(set(claimers)) if claimers else 'NINGUNO'}")
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("4. PRS ABIERTOS QUE REFERENCIAN SCOPE-CANDIDATES (competencia)")
print("=" * 60)
try:
    prs = gh_api("/repos/sourcey/agent-ready-services/pulls?state=open&per_page=100")
    print(f"PRs abiertos: {len(prs)}")
    for pr in prs:
        print(f"  PR #{pr.get('number')} @{pr.get('user', {}).get('login')}: {pr.get('title', '')[:80]}")
except Exception as e:
    print(f"Error: {e}")
