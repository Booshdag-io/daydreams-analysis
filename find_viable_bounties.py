#!/usr/bin/env python3
import urllib.request
import subprocess
import json
import base64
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
        return gh_api(f"/repos/{repo}/issues/{issue_num}/comments?per_page=100")
    except:
        return []

print("=" * 80)
print("BANNES ALGORVA VERIFICADOS CON BAJA COMPETENCIA")
print("=" * 80)

# List of opportunities to check with their details
# Priority: less attempts, reasonable reward, AI-friendly
candidates = [
    # High priority - low attempts
    {"repo": "highlight/highlight", "issue": 8032, "desc": "SvelteKit docs", "max_attempts": 5, "reward": "$20"},
    {"repo": "lablab-ai/community-content", "issue": 490, "desc": "GPT-4o tutorial", "max_attempts": 10, "reward": "$60"},
    {"repo": "lablab-ai/community-content", "issue": 496, "desc": "Llama-3 tutorial", "max_attempts": 10, "reward": "$60"},
    {"repo": "lablab-ai/community-content", "issue": 498, "desc": "Agile Loop tutorial", "max_attempts": 10, "reward": "$60"},
    {"repo": "arakoodev/EdgeChains", "issue": 290, "desc": "AWS Comprehend", "max_attempts": 10, "reward": "$50"},
    {"repo": "flydelabs/flyde", "issue": 112, "desc": "Broken imports", "max_attempts": 10, "reward": "$15"},
    # Check recently merged PRs for similar patterns
]

viable = []
for c in candidates:
    try:
        issue = gh_api(f"/repos/{c['repo']}/issues/{c['issue']}")
        state = issue.get("state", "unknown")
        
        comments = get_comments(c['repo'], c['issue'])
        bot_comment = None
        for comment in comments:
            if comment.get("user", {}).get("login") == "algora-pbc[bot]":
                bot_comment = comment.get("body", "")
                break
        
        attempts = len([c for c in comments if "/attempt" in c.get("body", "").lower()])
        
        # Check if bounty is still active (not rewarded/merged)
        title = issue.get("title", "")
        
        # Check labels for "Rewarded" 
        labels = [l.get("name", "") for l in issue.get("labels", [])]
        is_rewarded = "💰 Rewarded" in labels
        
        print(f"\n[{c['repo']}#{c['issue']}] {c['desc']}")
        print(f"  Reward: {c['reward']} | State: {state} | Attempts: {attempts}")
        print(f"  Algora bot: {'✅' if bot_comment else '❌'} | Rewarded: {'✅' if is_rewarded else '❌'}")
        
        if bot_comment and attempts == 0 and not is_rewarded:
            print(f"  >>> VIABLE - No competition, verified bounty!")
            viable.append(c)
        
    except Exception as e:
        print(f"\n[{c['repo']}#{c['issue']}] Error: {e}")

print("\n" + "=" * 80)
print("VIABLE OPTIONS (verified bounty, no competition):")
for v in viable:
    print(f"  - {v['repo']}#{v['issue']}: {v['desc']} (${v['reward']})")

# Also check for recently closed issues that were merged
print("\n" + "=" * 80)
print("CHECKING RECENTLY MERGED PRs for pattern:")
print("=" * 80)

# Try to find a merged PR that was paid
merged_prs = []
for repo in ["lablab-ai/community-content", "highlight/highlight", "SecureBananaLabs/bug-bounty"]:
    try:
        prs = gh_api(f"/repos/{repo}/pulls?state=closed&sort=updated&direction=desc&per_page=20")
        for pr in prs[:5]:
            if pr.get("merged_at"):
                merged_prs.append({
                    "repo": repo,
                    "pr": pr.get("number"),
                    "title": pr.get("title", "")[:60],
                    "merged": pr.get("merged_at", "")[:10]
                })
    except:
        pass

for m in merged_prs[:10]:
    print(f"  {m['repo']}#{m['pr']}: {m['title']} (merged: {m['merged']})")