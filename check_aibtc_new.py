#!/usr/bin/env python3
"""Busca bounties AIBTC activos y abiertos."""
import urllib.request, json, subprocess, time

def gh_api(path):
    url = f"https://api.github.com{path}"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "bounty-scout"})
    try:
        tok = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10).stdout.strip()
        if tok: req.add_header("Authorization", f"Bearer {tok}")
    except: pass
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

# 1. Verificar bounties en aibtc.com/api/bounties (si hay API pública)
# 2. Buscar issues en orgs aibtcdev, aibtc con etiquetas bounty
# 3. Buscar repos aibtcdev con issues "good first issue" o "bounty"

orgs = ["aibtcdev", "aibtc"]
for org in orgs:
    print(f"\n=== Repos en org {org} ===")
    try:
        repos = gh_api(f"/orgs/{org}/repos?per_page=50&type=public")
        for repo in repos:
            name = repo.get("name")
            # Buscar issues con bounty o good-first-issue
            for label in ["bounty", "good first issue", "help wanted"]:
                try:
                    issues = gh_api(f"/repos/{org}/{name}/issues?state=open&labels={urllib.parse.quote(label)}&per_page=10")
                    for issue in issues:
                        title = issue.get("title", "")[:100]
                        url = issue.get("html_url", "")
                        num = issue.get("number")
                        print(f"  {org}/{name}#{num} [{label}]: {title}")
                        print(f"    {url}")
                except: pass
    except Exception as e:
        print(f"Org {org} error: {e}")

# Buscar issues con "AIBTC" en título o body en repos de aibtcdev
print("\n=== Búsqueda global 'AIBTC bounty' en issues abiertos ===")
try:
    q = urllib.parse.quote('AIBTC bounty state:open org:aibtcdev')
    data = gh_api(f"/search/issues?q={q}&per_page=20")
    print(f"Total: {data.get('total_count')}")
    for it in data.get("items", []):
        print(f"  {it.get('html_url')}: {it.get('title')[:100]}")
except Exception as e:
    print(f"Search error: {e}")