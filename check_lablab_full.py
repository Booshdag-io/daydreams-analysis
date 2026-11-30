#!/usr/bin/env python3
"""
Análisis COMPLETO de lablab-ai/community-content
- Issues abiertos con label "💰 Rewarded" (pago confirmado)
- Tutoriales merged recientes = patrón ganador
- Competencia real (PRs merged vs /attempts)
"""

import urllib.request
import subprocess
import json
import urllib.parse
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

def get_comments(repo, issue_num):
    try:
        return gh_api(f"/repos/{repo}/issues/{issue_num}/comments?per_page=50")
    except:
        return []

print("=" * 60)
print("lablab-ai/community-content: TODOS los issues con bounty")
print("=" * 60)

# Get all open issues with bounty label
try:
    issues = gh_api("/repos/lablab-ai/community-content/issues?state=open&labels=bounty&per_page=50")
    print(f"Total bounty issues abiertos: {len(issues)}")
    
    rewarded_issues = []
    for issue in issues:
        num = issue.get("number")
        title = issue.get("title", "")
        labels = [l.get("name") for l in issue.get("labels", [])]
        body = issue.get("body", "")
        
        # Check for Rewarded label
        is_rewarded = "💰 Rewarded" in labels
        
        # Extract reward amount
        reward_match = re.search(r'\$(\d+)', body)
        reward = int(reward_match.group(1)) if reward_match else 0
        
        # Check /attempt comments
        comments = get_comments("lablab-ai/community-content", num)
        attempts = []
        for c in comments:
            user = c.get("user", {}).get("login", "")
            cbody = c.get("body", "").lower()
            if "/attempt" in cbody or "working on" in cbody:
                attempts.append(user)
        
        rewarded_issues.append({
            "num": num,
            "title": title[:80],
            "reward": reward,
            "rewarded": is_rewarded,
            "attempts": len(attempts),
            "attempt_users": attempts[:3],
            "labels": labels
        })
    
    # Sort: rewarded first, then by reward, then by attempts
    rewarded_issues.sort(key=lambda x: (-x["rewarded"], -x["reward"], x["attempts"]))
    
    for issue in rewarded_issues:
        status = "💰 REWARDED" if issue["rewarded"] else "💎 bounty"
        attempts_str = f"{issue['attempts']} attempts: {issue['attempt_users']}" if issue['attempts'] else "SIN INTENTOS"
        print(f"  #{issue['num']:>4} | ${issue['reward']:>3} | {status} | {attempts_str}")
        print(f"         {issue['title']}")
        print(f"         Labels: {issue['labels']}")

except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("PRs MERGED de tutoriales (patrón ganador)")
print("=" * 60)

try:
    prs = gh_api("/repos/lablab-ai/community-content/pulls?state=closed&per_page=50")
    merged = [p for p in prs if p.get("merged_at")]
    tutorial_prs = [p for p in merged if any(kw in p.get("title", "").lower() for kw in ["tutorial", "guide", "walkthrough", "how to"])]
    print(f"Tutorial PRs merged (últimos 50 PRs cerrados): {len(tutorial_prs)}")
    for pr in tutorial_prs[:15]:
        print(f"  PR #{pr.get('number')} @{pr.get('user', {}).get('login')} | {pr.get('merged_at', '')[:10]}: {pr.get('title', '')[:90]}")
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("agenticgigs/skills#12 - detalle ($40 Python)")
print("=" * 60)

try:
    issue = gh_api("/repos/agenticgigs/skills/issues/12")
    print(f"Title: {issue.get('title')}")
    print(f"State: {issue.get('state')}")
    print(f"Labels: {[l.get('name') for l in issue.get('labels', [])]}")
    body = issue.get('body', '')
    print(f"Body:\n{body[:3000]}")
    comments = get_comments("agenticgigs/skills", 12)
    print(f"\nComments ({len(comments)}):")
    for c in comments:
        user = c.get("user", {}).get("login", "")
        cbody = c.get("body", "")
        print(f"  @{user}: {cbody[:400]}")
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("SecureBananaLabs/bug-bounty - issues REALMENTE pagados?")
print("=" * 60)

try:
    issues = gh_api("/repos/SecureBananaLabs/bug-bounty/issues?state=closed&per_page=20")
    for i in issues:
        num = i.get("number")
        title = i.get("title", "")[:80]
        labels = [l.get("name") for l in i.get("labels", [])]
        if "💰 Rewarded" in labels or "bounty" in " ".join(labels).lower():
            print(f"  #{num}: {title} [{', '.join(labels)}]")
except Exception as e:
    print(f"Error: {e}")