#!/usr/bin/env python3
"""Detalla issues AIBTC con potencial bounty."""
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

# Issues específicos del search
issue_urls = [
    "https://github.com/aibtcdev/landing-page/issues/1153",
    "https://github.com/aibtcdev/landing-page/issues/1154",
    "https://github.com/aibtcdev/agent-news/issues/361",
    "https://github.com/aibtcdev/aibtc-mcp-server/issues/821",
    "https://github.com/aibtcdev/landing-page/issues/1160",
    "https://github.com/aibtcdev/landing-page/issues/1141",
]

for url in issue_urls:
    # Extract owner/repo/number
    parts = url.replace("https://github.com/", "").split("/")
    owner, repo, _, num = parts
    try:
        issue = gh_api(f"/repos/{owner}/{repo}/issues/{num}")
        title = issue.get("title", "")
        body = issue.get("body", "")[:800]
        state = issue.get("state", "?")
        labels = [l.get("name", "") for l in issue.get("labels", [])]
        assignees = [a.get("login") for a in issue.get("assignees", [])]
        # Check for reward mentions
        reward = None
        for text in [title, body]:
            m = re.search(r"(\$[\d,]+(?:\.\d+)?|[\d,]+\s*(?:sats|USDC|USD))", text, re.I)
            if m: reward = m.group(1); break
        print(f"\n{owner}/{repo}#{num} | state={state} | reward={reward or '?'}")
        print(f"  title: {title[:100]}")
        print(f"  labels: {labels}")
        if assignees: print(f"  assignees: {assignees}")
    except Exception as e:
        print(f"{url} ERROR: {e}")

# Buscar issues con etiqueta "bounty" en aibtcdev
print("\n=== Issues con etiqueta 'bounty' en aibtcdev ===")
try:
    issues = gh_api("/repos/aibtcdev/landing-page/issues?state=open&labels=bounty&per_page=20")
    for it in issues:
        print(f"  #{it.get('number')}: {it.get('title')[:100]}")
except: pass

# Buscar "bounty" en title de issues abiertos aibtcdev
print("\n=== Issues con 'bounty' en título (aibtcdev/*) ===")
try:
    q = urllib.parse.quote('bounty in:title state:open org:aibtcdev')
    data = gh_api(f"/search/issues?q={q}&per_page=20")
    print(f"Total: {data.get('total_count')}")
    for it in data.get("items", []):
        print(f"  {it.get('html_url')}: {it.get('title')[:100]}")
except Exception as e:
    print(f"Search error: {e}")