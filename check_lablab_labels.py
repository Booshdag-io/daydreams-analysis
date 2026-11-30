#!/usr/bin/env python3
"""
Labels reales de lablab-ai/community-content y issues con 💎 Bounty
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

# Get labels
print("=" * 60)
print("Labels de lablab-ai/community-content")
print("=" * 60)
try:
    labels = gh_api("/repos/lablab-ai/community-content/labels?per_page=100")
    for l in labels:
        print(f"  {l.get('name')} ({l.get('color')})")
except Exception as e:
    print(f"Error: {e}")

# Get open issues with 💎 Bounty label
print("\n" + "=" * 60)
print("Issues abiertos con label '💎 Bounty'")
print("=" * 60)
try:
    issues = gh_api("/repos/lablab-ai/community-content/issues?state=open&labels=%F0%9F%92%8E%20Bounty&per_page=50")
    print(f"Total: {len(issues)}")
    for issue in issues:
        num = issue.get("number")
        title = issue.get("title", "")[:80]
        labels = [l.get("name") for l in issue.get("labels", [])]
        body = issue.get("body", "")
        reward = ""
        for line in body.split("\n"):
            if "💎" in line and "$" in line:
                reward = line.strip()[:120]
                break
        print(f"  #{num}: {title} | {labels}")
        if reward:
            print(f"    {reward}")
except Exception as e:
    print(f"Error: {e}")

# Also check all open issues for any with $ in body
print("\n" + "=" * 60)
print("TODOS los issues abiertos con $ en body (filtrado)")
print("=" * 60)
import re
try:
    for page in range(1, 4):
        issues = gh_api(f"/repos/lablab-ai/community-content/issues?state=open&per_page=100&page={page}")
        if not issues:
            break
        for issue in issues:
            body = issue.get("body", "")
            if "$" in body and ("bounty" in body.lower() or "💎" in body or "reward" in body.lower()):
                num = issue.get("number")
                title = issue.get("title", "")[:80]
                labels = [l.get("name") for l in issue.get("labels", [])]
                reward_match = re.search(r'\$(\d+)', body)
                reward = f"${reward_match.group(1)}" if reward_match else "?"
                print(f"  #{num}: {title} | {labels} | {reward}")
except Exception as e:
    print(f"Error: {e}")

# Check the specific merged tutorial issues
print("\n" + "=" * 60)
print("Issues cerrados que tuvieron bounty (referenciados en PRs merged)")
print("=" * 60)
# PR #1082 references #462 (Vectara)
# PR #1078 - new tutorial, might not reference issue
# Let's check #462, #490, #496, #498, #462
for num in [462, 490, 496, 498]:
    try:
        issue = gh_api(f"/repos/lablab-ai/community-content/issues/{num}")
        print(f"\n  Issue #{num}: {issue.get('title', '')[:80]}")
        print(f"  State: {issue.get('state')}")
        print(f"  Labels: {[l.get('name') for l in issue.get('labels', [])]}")
        body = issue.get("body", "")
        for line in body.split("\n"):
            if "💎" in line and "$" in line:
                print(f"  Reward: {line.strip()[:120]}")
    except Exception as e:
        print(f"  Issue #{num} error: {e}")