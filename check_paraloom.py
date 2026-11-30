#!/usr/bin/env python3
"""Verifica issues originales de paraloom con bounty Algora."""
import urllib.request, urllib.parse, json, re, subprocess

def gh_api(path):
    url = f"https://api.github.com{path}"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "bounty-scout"})
    try:
        tok = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10).stdout.strip()
        if tok: req.add_header("Authorization", f"Bearer {tok}")
    except: pass
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

def reward_from_text(text):
    if not text: return None
    m = re.search(r"(\$[\d,]+(?:\.\d+)?|\d+\s*(?:USD|USDC))", text, re.I)
    return m.group(1) if m else None

# Issues originales referenciados en PRs
issues_to_check = [
    ("paraloom-labs/paraloom-prover-wasm", 55),
    ("paraloom-labs/paraloom-core", 1512),
    ("paraloom-labs/paraloom-core", 1499),
    ("paraloom-labs/paraloom-core", 1462),
    ("paraloom-labs/paraloom-core", 1460),
    ("paraloom-labs/paraloom-core", 1447),
    ("paraloom-labs/paraloom-core", 1443),
    ("paraloom-labs/paraloom-core", 1430),
    ("paraloom-labs/paraloom-core", 1428),
    ("paraloom-labs/paraloom-core", 1416),
    ("paraloom-labs/paraloom-core", 1410),
    ("paraloom-labs/paraloom-core", 1369),
    ("paraloom-labs/paraloom-core", 1363),
    ("paraloom-labs/paraloom-core", 1356),
]

print("=== Paraloom Issues con Bounties Algora ===")
for repo, num in issues_to_check:
    try:
        issue = gh_api(f"/repos/{repo}/issues/{num}")
        title = issue.get("title", "")[:120]
        body = issue.get("body", "")[:800]
        state = issue.get("state", "?")
        reward = reward_from_text(title) or reward_from_text(body)
        labels = [l.get("name", "") for l in issue.get("labels", [])]
        # Check if already has linked PR that closed it
        closed_by = issue.get("closed_by", {})
        assignees = [a.get("login") for a in issue.get("assignees", [])]
        print(f"\n{repo}#{num} | state={state} | reward={reward or '?'}")
        print(f"  title: {title}")
        print(f"  labels: {labels}")
        if assignees: print(f"  assignees: {assignees}")
        if closed_by: print(f"  closed_by: {closed_by.get('login')}")
        # Check for Algora claim link in comments
        try:
            comments = gh_api(f"/repos/{repo}/issues/{num}/comments")
            algora_links = [c.get("body", "") for c in comments if "algora" in c.get("body", "").lower() or "console.algora" in c.get("body", "").lower()]
            if algora_links:
                print(f"  >>> Algora mention in comments ({len(algora_links)})")
                for a in algora_links[:2]:
                    print(f"     {a[:200]}")
        except: pass
    except Exception as e:
        print(f"\n{repo}#{num} ERROR: {e}")