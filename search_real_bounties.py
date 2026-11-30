#!/usr/bin/env python3
"""
search_real_bounties.py
Busca exhaustivamente en GitHub issues abiertos con escrow verificado:
1. Comments de algora-pbc[bot]
2. Comments de polar-sh[bot] o links a polar.sh/bounty
3. Comments de opire-bot[bot] o opire
4. Bounties con recompensas explícitas y mantenedores activos
"""

import urllib.request
import urllib.parse
import json
import subprocess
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
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode())

def search_issues(query, max_items=50):
    q_encoded = urllib.parse.quote(query)
    path = f"/search/issues?q={q_encoded}&per_page={max_items}&sort=updated&order=desc"
    try:
        data = gh_api(path)
        return data.get("items", [])
    except Exception as e:
        print(f"Error en búsqueda '{query}': {e}")
        return []

print("=== 1. Búsqueda Algora (`algora-pbc[bot]` o `/attempt`) ===")
algora_items = search_issues('"/attempt" state:open is:issue')
print(f"Encontrados {len(algora_items)} issues con '/attempt'")

verified_algora = []
for item in algora_items[:30]:
    repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
    num = item.get("number")
    title = item.get("title", "")
    html_url = item.get("html_url")
    
    # Check comments for algora-pbc[bot]
    try:
        comments = gh_api(f"/repos/{repo}/issues/{num}/comments")
        bot_comment = None
        for c in comments:
            user = c.get("user", {}).get("login", "")
            body = c.get("body", "")
            if user == "algora-pbc[bot]" or "console.algora.io" in body or "/claim" in body or "bounty of $" in body.lower():
                bot_comment = (user, body[:300])
                break
        if bot_comment:
            verified_algora.append({
                "repo": repo,
                "number": num,
                "title": title,
                "url": html_url,
                "bot_user": bot_comment[0],
                "comment_snippet": bot_comment[1]
            })
    except Exception as e:
        pass

print(f"\nAlgora Verificados: {len(verified_algora)}")
for item in verified_algora:
    print(f"  [{item['repo']}#{item['number']}] {item['title']}")
    print(f"    URL: {item['url']}")
    print(f"    Snippet: {item['comment_snippet']}\n")

print("\n=== 2. Búsqueda Polar.sh (`polar.sh` o `polar-sh[bot]`) ===")
polar_items = search_issues('"polar.sh" state:open is:issue')
print(f"Encontrados {len(polar_items)} issues con 'polar.sh'")

verified_polar = []
for item in polar_items[:30]:
    repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
    num = item.get("number")
    title = item.get("title", "")
    html_url = item.get("html_url")
    body = item.get("body", "")
    
    if "polar.sh" in body or "polar.sh" in title:
        verified_polar.append({
            "repo": repo,
            "number": num,
            "title": title,
            "url": html_url,
            "body_snippet": body[:200]
        })

print(f"\nPolar Verificados: {len(verified_polar)}")
for item in verified_polar[:10]:
    print(f"  [{item['repo']}#{item['number']}] {item['title']}")
    print(f"    URL: {item['url']}\n")

print("\n=== 3. Búsqueda Opire (`opire` o `opire-bot[bot]`) ===")
opire_items = search_issues('"opire" state:open is:issue')
print(f"Encontrados {len(opire_items)} issues con 'opire'")
for item in opire_items[:10]:
    repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
    print(f"  [{repo}#{item.get('number')}] {item.get('title')}")
    print(f"    URL: {item.get('html_url')}\n")
