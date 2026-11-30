#!/usr/bin/env python3
"""
Verificar estado REAL de bounties Algora:
- PRs merged vs solo /attempt
- Issues CERRADOS con label Rewarded = pagados
- Buscar bounties Python/Docs/Data con menos barrera técnica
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
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

# Check speakers-in-tech: PRs merged?
print("=" * 60)
print("speakers-in-tech/conference-data - PRs merged?")
print("=" * 60)
try:
    prs = gh_api("/repos/speakers-in-tech/conference-data/pulls?state=closed&per_page=30")
    merged = [p for p in prs if p.get("merged_at")]
    for pr in merged:
        print(f"  PR #{pr.get('number')} @{pr.get('user', {}).get('login')} MERGED {pr.get('merged_at', '')[:10]}: {pr.get('title', '')[:80]}")
    # Check issue #4 and #10
    for num in [4, 10]:
        issue = gh_api(f"/repos/speakers-in-tech/conference-data/issues/{num}")
        print(f"\n  Issue #{num}: {issue.get('title')} [{issue.get('state')}]")
        labels = [l.get('name') for l in issue.get('labels', [])]
        print(f"    Labels: {labels}")
except Exception as e:
    print(f"Error: {e}")

# Check lablab-ai: PRs merged for tutorials?
print("\n" + "=" * 60)
print("lablab-ai/community-content - PRs merged?")
print("=" * 60)
try:
    prs = gh_api("/repos/lablab-ai/community-content/pulls?state=closed&per_page=30")
    merged = [p for p in prs if p.get("merged_at")]
    tutorial_merged = [p for p in merged if "tutorial" in p.get("title", "").lower() or "guide" in p.get("title", "").lower()]
    for pr in tutorial_merged[:10]:
        print(f"  PR #{pr.get('number')} @{pr.get('user', {}).get('login')} MERGED {pr.get('merged_at', '')[:10]}: {pr.get('title', '')[:80]}")
    # Check issues with Rewarded label
    issues = gh_api("/repos/lablab-ai/community-content/issues?state=all&labels=💰 Rewarded&per_page=20")
    for i in issues:
        print(f"  Issue #{i.get('number')}: {i.get('title', '')[:60]} [{i.get('state')}]")
except Exception as e:
    print(f"Error: {e}")

# Search for Python-specific Algora bounties
print("\n" + "=" * 60)
print("Buscar bounties Algora en repos Python")
print("=" * 60)
try:
    q = urllib.parse.quote('language:python "algora-pbc[bot]" state:open is:issue')
    data = gh_api(f"/search/issues?q={q}&per_page=40&sort=updated&order=desc")
    items = data.get("items", [])
    print(f"Python Algora issues: {len(items)}")
    for item in items[:15]:
        repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
        num = item.get("number")
        title = item.get("title", "")[:80]
        body = item.get("body", "")
        reward = ""
        for line in body.split("\n"):
            if "💎" in line and "$" in line:
                reward = line.strip()[:100]
                break
        print(f"  [{repo}#{num}] {title}")
        if reward:
            print(f"    {reward}")
except Exception as e:
    print(f"Error: {e}")

# Check onyx-dot-app (Python/TS) - PRs?
print("\n" + "=" * 60)
print("onyx-dot-app/onyx - merged PRs?")
print("=" * 60)
try:
    prs = gh_api("/repos/onyx-dot-app/onyx/pulls?state=closed&per_page=30")
    merged = [p for p in prs if p.get("merged_at")]
    for pr in merged[:10]:
        print(f"  PR #{pr.get('number')} @{pr.get('user', {}).get('login')} MERGED {pr.get('merged_at', '')[:10]}: {pr.get('title', '')[:80]}")
except Exception as e:
    print(f"Error: {e}")

# Check coollabsio/coolify - what language?
print("\n" + "=" * 60)
print("coollabsio/coolify - repo info + merged PRs")
print("=" * 60)
try:
    repo = gh_api("/repos/coollabsio/coolify")
    print(f"  Language: {repo.get('language')}")
    print(f"  Stars: {repo.get('stargazers_count')}")
    prs = gh_api("/repos/coollabsio/coolify/pulls?state=closed&per_page=20")
    merged = [p for p in prs if p.get("merged_at")]
    print(f"  Recent merged PRs: {len(merged)}")
    for pr in merged[:5]:
        print(f"    PR #{pr.get('number')} @{pr.get('user', {}).get('login')} {pr.get('merged_at', '')[:10]}: {pr.get('title', '')[:70]}")
except Exception as e:
    print(f"Error: {e}")

# Check SecureBananaLabs/bug-bounty - what's the actual work?
print("\n" + "=" * 60)
print("SecureBananaLabs/bug-bounty - issue #743 detail ($700)")
print("=" * 60)
try:
    issue = gh_api("/repos/SecureBananaLabs/bug-bounty/issues/743")
    print(f"  Title: {issue.get('title')}")
    print(f"  State: {issue.get('state')}")
    print(f"  Labels: {[l.get('name') for l in issue.get('labels', [])]}")
    body = issue.get('body', '')
    print(f"  Body:\n{body[:2000]}")
except Exception as e:
    print(f"Error: {e}")

# Search for low-reward Python/doc bounties
print("\n" + "=" * 60)
print("Buscar bounties Algora $10-$50 con trabajo de docs/data (no code)")
print("=" * 60)
try:
    q = urllib.parse.quote('"💎" "bounty" "documentation" OR "tutorial" OR "data" OR "json" state:open is:issue')
    data = gh_api(f"/search/issues?q={q}&per_page=30&sort=updated&order=desc")
    items = data.get("items", [])
    for item in items:
        repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
        num = item.get("number")
        title = item.get("title", "")[:80]
        body = item.get("body", "")
        # Skip non-algora
        if "algora.io" not in body and "algora-pbc[bot]" not in body:
            continue
        print(f"\n  [{repo}#{num}] {title}")
        # Extract reward
        for line in body.split("\n"):
            if "💎" in line and "$" in line:
                print(f"    {line.strip()[:120]}")
                break
except Exception as e:
    print(f"Error: {e}")