#!/usr/bin/env python3
import urllib.request
import subprocess
import json
import base64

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

print("=" * 60)
print("SecureBananaLabs/bug-bounty - Issues con bounties verificados")
print("=" * 60)

# Get issues
try:
    issues = gh_api("/repos/SecureBananaLabs/bug-bounty/issues?state=open&per_page=50")
    print(f"Total issues abiertos: {len(issues)}")
    
    verified_bounties = []
    for issue in issues:
        labels = [l.get("name", "") for l in issue.get("labels", [])]
        body = issue.get("body", "")
        
        # Check for Algora bot comments
        has_bot = False
        reward = "?"
        for label in labels:
            if "$" in label:
                reward = label.replace("$", "$").replace("'", "")
                has_bot = True
        
        if "💎" in " ".join(labels) or "$" in " ".join(labels):
            num = issue.get("number")
            title = issue.get("title", "")[:80]
            
            # Get comments to verify Algora
            comments = get_comments("SecureBananaLabs/bug-bounty", num)
            bot_comment = None
            for c in comments:
                if c.get("user", {}).get("login") == "algora-pbc[bot]":
                    bot_comment = c.get("body", "")[:300]
                    break
            
            # Check for attempts
            attempts = [c for c in comments if "/attempt" in c.get("body", "").lower()]
            
            verified_bounties.append({
                "num": num,
                "title": title,
                "reward": reward if reward != "?" else "?",
                "has_bot": bot_comment is not None,
                "attempts": len(attempts),
                "label_count": len(labels)
            })
    
    for b in verified_bounties[:15]:
        bot_status = "✅ ALGORVA BOT" if b["has_bot"] else "❌ SIN VERIFICAR"
        print(f"\n#{b['num']}: {b['title']}")
        print(f"  Reward: {b['reward']} | {bot_status} | {b['attempts']} attempts")
        
except Exception as e:
    print(f"Error: {e}")

# Check other low-competition bounties from the 50 found
print("\n" + "=" * 60)
print("Otras bounties Algora con baja competencia potencial")
print("=" * 60)

# From the earlier search, filter for reasonable competition
candidates = [
    # Repos TS/Node but could be approachable
    ("highlight/highlight", 8032, 20, "Sveltekit docs - TS/Docs"),
    ("flydelabs/flyde", 112, 15, "Broken imports - TS"),
    ("speakers-in-tech/conference-data", 4, 10, "Add ScalaDays - Data"),
    ("speakers-in-tech/conference-data", 10, 10, "Add CodeMash - Data"),
    ("arakoodev/EdgeChains", 290, 50, "AWS Comprehend - Python/TS"),
    ("lablab-ai/community-content", 462, 60, "Vectara tutorial - Docs"),
    ("lablab-ai/community-content", 490, 60, "GPT-4o tutorial - Docs"),
    ("lablab-ai/community-content", 496, 60, "Llama-3 tutorial - Docs"),
    ("lablab-ai/community-content", 498, 60, "Agile Loop tutorial - Docs"),
]

for repo, num, reward, desc in candidates:
    try:
        issue = gh_api(f"/repos/{repo}/issues/{num}")
        state = issue.get("state", "unknown")
        
        comments = get_comments(repo, num)
        attempts = len([c for c in comments if "/attempt" in c.get("body", "").lower()])
        
        # Check for Algora bot
        bot_present = any(c.get("user", {}).get("login") == "algora-pbc[bot]" for c in comments)
        
        # Get actual reward from body
        body = issue.get("body", "")
        import re
        reward_match = re.search(r'\$(\d+)', body)
        actual_reward = f"${reward_match.group(1)}" if reward_match else str(reward)
        
        print(f"\n[{repo}#{num}] ${actual_reward} | {state} | {desc}")
        print(f"  Attempts: {attempts} | Algora: {'✅' if bot_present else '❌'}")
        
    except Exception as e:
        print(f"\n[{repo}#{num}] Error: {e}")