#!/usr/bin/env python3
"""Verifica tscircuit y ubiquity - bounties Algora reales."""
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

# 1. tscircuit/schematic-trace-solver#376
print("=== tscircuit/schematic-trace-solver#376 ===")
try:
    issue = gh_api("/repos/tscircuit/schematic-trace-solver/issues/376")
    print(f"title: {issue.get('title')}")
    print(f"state: {issue.get('state')}")
    print(f"labels: {[l.get('name') for l in issue.get('labels', [])]}")
    print(f"assignees: {[a.get('login') for a in issue.get('assignees', [])]}")
    print(f"\nBODY:\n{issue.get('body', '')[:1500]}")
    comments = gh_api("/repos/tscircuit/schematic-trace-solver/issues/376/comments")
    for c in comments:
        user = c.get("user", {}).get("login", "")
        if "algora" in user or "bot" in user:
            print(f"\nBOT COMMENT @{user}:\n{c.get('body', '')[:500]}")
except Exception as e:
    print(f"Error: {e}")

# Issue original #29
print("\n\n=== tscircuit/schematic-trace-solver#29 ===")
try:
    issue29 = gh_api("/repos/tscircuit/schematic-trace-solver/issues/29")
    print(f"title: {issue29.get('title')}")
    print(f"state: {issue29.get('state')}")
    labels = [l.get('name') for l in issue29.get('labels', [])]
    print(f"labels: {labels}")
    print(f"assignees: {[a.get('login') for a in issue29.get('assignees', [])]}")
    print(f"\nBODY:\n{issue29.get('body', '')[:1000]}")
    comments = gh_api("/repos/tscircuit/schematic-trace-solver/issues/29/comments")
    for c in comments:
        user = c.get("user", {}).get("login", "")
        if "algora" in user.lower():
            print(f"\nALGORA BOT @{user}:\n{c.get('body', '')[:600]}")
except Exception as e:
    print(f"Error: {e}")

# 2. ubiquity/ts-template#106
print("\n\n=== ubiquity/ts-template#106 ===")
try:
    issue = gh_api("/repos/ubiquity/ts-template/issues/106")
    print(f"title: {issue.get('title')}")
    print(f"state: {issue.get('state')}")
    print(f"labels: {[l.get('name') for l in issue.get('labels', [])]}")
    print(f"assignees: {[a.get('login') for a in issue.get('assignees', [])]}")
    print(f"\nBODY:\n{issue.get('body', '')[:1500]}")
    comments = gh_api("/repos/ubiquity/ts-template/issues/106/comments")
    for c in comments[:8]:
        print(f"\n@{c.get('user',{}).get('login')}:\n{c.get('body', '')[:400]}")
except Exception as e:
    print(f"Error: {e}")

# 3. Buscar bounties abiertos en tscircuit (org real que paga via Algora)
print("\n\n=== Bounties abiertos tscircuit (label Price o algora) ===")
try:
    q = urllib.parse.quote('org:tscircuit label:"Price: 200 USD+" state:open', safe='')
    data = gh_api(f"/search/issues?q={q}&per_page=20")
    print(f"Total: {data.get('total_count')}")
    for it in data.get("items", []):
        print(f"  {it.get('html_url')}: {it.get('title')[:90]}")
except Exception as e:
    print(f"Search error: {e}")