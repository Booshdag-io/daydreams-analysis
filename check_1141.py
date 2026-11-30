#!/usr/bin/env python3
"""Detalla issue #1141 y busca Polar.sh bounties."""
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

# Issue 1141 detalle
issue = gh_api("/repos/aibtcdev/landing-page/issues/1141")
title = issue.get("title", "")
body = issue.get("body", "")
state = issue.get("state", "?")
labels = [l.get("name", "") for l in issue.get("labels", [])]
print(f"=== aibtcdev/landing-page#1141 ===")
print(f"state: {state}")
print(f"title: {title}")
print(f"labels: {labels}")
print(f"\nBODY:\n{body[:2000]}")

# Check comments for payment info
try:
    comments = gh_api("/repos/aibtcdev/landing-page/issues/1141/comments")
    print(f"\nComments ({len(comments)}):")
    for c in comments[:5]:
        print(f"  @{c.get('user',{}).get('login')}: {c.get('body','')[:300]}")
except: pass

# Buscar Polar.sh bounties en GitHub
print("\n\n=== Búsqueda Polar.sh bounties ===")
try:
    q = urllib.parse.quote('polar.sh bounty state:open')
    data = gh_api(f"/search/issues?q={q}&per_page=20")
    print(f"Total: {data.get('total_count')}")
    for it in data.get("items", []):
        print(f"  {it.get('html_url')}: {it.get('title')[:100]}")
except Exception as e:
    print(f"Search error: {e}")

# Buscar "💰" en issues (Polar usa emoji)
print("\n=== Búsqueda 💰 en issues abiertos ===")
try:
    q = urllib.parse.quote('"💰" in:body state:open')
    data = gh_api(f"/search/issues?q={q}&per_page=30")
    print(f"Total: {data.get('total_count')}")
    for it in data.get("items", [])[:20]:
        repo = it.get("repository_url", "").replace("https://api.github.com/repos/", "")
        print(f"  {repo}#{it.get('number')}: {it.get('title')[:80]}")
except Exception as e:
    print(f"Search error: {e}")

# Buscar "Polar" en issues abiertos
print("\n=== Búsqueda 'Polar' en issues ===")
try:
    q = urllib.parse.quote('Polar bounty state:open')
    data = gh_api(f"/search/issues?q={q}&per_page=20")
    print(f"Total: {data.get('total_count')}")
    for it in data.get("items", []):
        repo = it.get("repository_url", "").replace("https://api.github.com/repos/", "")
        print(f"  {repo}#{it.get('number')}: {it.get('title')[:100]}")
except Exception as e:
    print(f"Search error: {e}")