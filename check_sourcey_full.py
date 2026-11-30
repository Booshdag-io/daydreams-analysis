#!/usr/bin/env python3
"""
Investigación completa de sourcey/agent-ready-services
- Issues abiertos con bounty
- Proceso de pago verificado
- Requisitos de contribución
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

def get_all_comments(repo, issue_num):
    all_comments = []
    for page in range(1, 10):
        try:
            comments = gh_api(f"/repos/{repo}/issues/{issue_num}/comments?per_page=100&page={page}")
            if not comments:
                break
            all_comments.extend(comments)
        except:
            break
    return all_comments

print("=" * 60)
print("ANÁLISIS COMPLETO: sourcey/agent-ready-services")
print("=" * 60)

# Get all open issues
print("\n1. TODOS LOS ISSUES ABIERTOS")
try:
    issues = gh_api("/repos/sourcey/agent-ready-services/issues?state=open&per_page=50")
    for issue in issues:
        num = issue.get("number")
        title = issue.get("title", "")[:80]
        labels = [l.get("name") for l in issue.get("labels", [])]
        body = issue.get("body", "")
        reward = re.search(r'\$([\d,]+)', body)
        print(f"  #{num}: {title}")
        print(f"    Labels: {labels}")
        if reward:
            print(f"    REWARD: ${reward.group(0)}")
        # Check for "scope-candidate" pattern
        if "scope-candidate" in labels:
            print(f"    >> SCOPE CANDIDATE (like #182)")
except Exception as e:
    print(f"Error: {e}")

# Get merged PRs to see payment pattern
print("\n\n2. PRs MERGED (patrón de pago)")
try:
    prs = gh_api("/repos/sourcey/agent-ready-services/pulls?state=closed&per_page=30")
    merged = [p for p in prs if p.get("merged_at")]
    for pr in merged:
        num = pr.get("number")
        title = pr.get("title", "")[:80]
        author = pr.get("user", {}).get("login", "")
        merged_at = pr.get("merged_at")
        body = pr.get("body", "")[:300] if pr.get("body") else ""
        print(f"  PR #{num} by @{author} [MERGED {merged_at[:10]}]: {title}")
        if "bounty" in body.lower() or "polar" in body.lower() or "reward" in body.lower() or "$" in body:
            print(f"    Bounty-related: {body}")
except Exception as e:
    print(f"Error: {e}")

# Check CONTRIBUTING.md
print("\n\n3. CONTRIBUTING.md")
try:
    content = gh_api("/repos/sourcey/agent-ready-services/contents/CONTRIBUTING.md?ref=main")
    if content.get("content"):
        import base64
        decoded = base64.b64decode(content["content"]).decode()
        print(decoded[:5000])
except Exception as e:
    print(f"Error: {e}")

# Check the merged PR #426 that got paid
print("\n\n4. PR #426 - PAGADO (ademolaaa)")
try:
    pr = gh_api("/repos/sourcey/agent-ready-services/pulls/426")
    print(f"Title: {pr.get('title', '')}")
    print(f"State: {pr.get('state')}")
    print(f"Author: {pr.get('user', {}).get('login', '')}")
    print(f"Merged: {pr.get('merged_at', 'Not merged')}")
    print(f"Body:\n{pr.get('body', '')[:2000]}")
except Exception as e:
    print(f"Error: {e}")

# Check PR #413 (Dungsky)
print("\n\n5. PR #413 (Dungsky)")
try:
    pr = gh_api("/repos/sourcey/agent-ready-services/pulls/413")
    print(f"Title: {pr.get('title', '')}")
    print(f"State: {pr.get('state')}")
    print(f"Author: {pr.get('user', {}).get('login', '')}")
    print(f"Merged: {pr.get('merged_at', 'Not merged')}")
    print(f"Body:\n{pr.get('body', '')[:1500]}")
except Exception as e:
    print(f"Error: {e}")

# Check for "catalog-seed" or "scope-candidate" issues with rewards
print("\n\n6. ISSUES 'scope-candidate' DETALLADOS")
try:
    issues = gh_api("/repos/sourcey/agent-ready-services/issues?state=open&labels=scope-candidate&per_page=30")
    for issue in issues:
        num = issue.get("number")
        title = issue.get("title", "")
        body = issue.get("body", "")
        print(f"\n  === #{num}: {title} ===")
        print(body[:1500])
        
        # Check comments for reward/claim
        comments = get_all_comments("sourcey/agent-ready-services", num)
        for c in comments[:10]:
            user = c.get("user", {}).get("login", "")
            cbody = c.get("body", "")
            if any(kw in cbody.lower() for kw in ["$", "reward", "bounty", "claim", "attempt", "polar", "paid", "wallet"]):
                print(f"    @{user}: {cbody[:300]}")
except Exception as e:
    print(f"Error: {e}")

# Check if there's a bounty label
print("\n\n7. ISSUES CON LABEL 'bounty'")
try:
    issues = gh_api("/repos/sourcey/agent-ready-services/issues?state=open&labels=bounty&per_page=30")
    for issue in issues:
        num = issue.get("number")
        title = issue.get("title", "")[:80]
        body = issue.get("body", "")
        reward = re.search(r'\$([\d,]+)', body)
        print(f"  #{num}: {title} - Reward: ${reward.group(0) if reward else 'No explícito'}")
except Exception as e:
    print(f"Error: {e}")