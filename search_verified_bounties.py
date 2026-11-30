#!/usr/bin/env python3
"""
Search for VERIFIED bounties with explicit escrow comments.
Look for:
1. "Funding Status: Held in escrow" (Polar pattern)
2. "Claim this bounty" with USDC amount
3. Comments from official bots with claim links
4. Issues with actual PR submissions that got accepted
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

def search_github(query, max_items=50):
    q = urllib.parse.quote(query)
    try:
        data = gh_api(f"/search/issues?q={q}&per_page={max_items}&sort=updated&order=desc")
        return data.get("items", [])
    except Exception as e:
        return []

print("=" * 60)
print("BÚSQUEDA DE BOUNTIES VERIFICADOS CON ESCROW")
print("=" * 60)

# 1. Search for "Funding Status: Held in escrow" (Polar pattern)
print("\n1. Buscando 'Funding Status: Held in escrow'...")
q = '"Funding Status: Held in escrow" state:open is:issue'
items = search_github(q, 50)
print(f"   Encontrados: {len(items)}")
for item in items[:15]:
    repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
    title = item.get("title", "")[:100]
    print(f"   [{repo}#{item.get('number')}] {title}")

# 2. Search for "Claim this bounty" with amount
print("\n2. Buscando 'Claim this bounty'...")
q = '"Claim this bounty" state:open is:issue'
items = search_github(q, 50)
print(f"   Encontrados: {len(items)}")
for item in items[:15]:
    repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
    title = item.get("title", "")[:100]
    body = item.get("body", "")
    
    # Extract reward amount
    reward_match = re.search(r'\$([\d,]+(?:\.\d+)?)\s*(?:USDC|USD)?', body, re.I)
    reward = f"${reward_match.group(1)}" if reward_match else "Monto no visible"
    
    print(f"   [{repo}#{item.get('number')}] {title}")
    print(f"     {reward}")

# 3. Search for issues with Polar bounty pattern and actual claim comment
print("\n3. Buscando issues con claim real (polar.sh o Algora)...")
q = '"bounty" state:open is:issue'
items = search_github(q, 80)

verified_bounties = []
for item in items[:40]:
    repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
    num = item.get("number")
    title = item.get("title", "")
    body = item.get("body", "")
    
    # Check if it's a real bounty pattern
    reward_match = re.search(r'\$([\d,]+(?:\.\d+)?)\s*(?:USDC|USD)?', body, re.I)
    if not reward_match:
        continue
        
    reward = reward_match.group(0)
    
    # Get comments to find claim
    try:
        comments = gh_api(f"/repos/{repo}/issues/{num}/comments?per_page=50")
        # Look for claim comments FROM OTHER USERS (not the bounty creator)
        claim_comments = []
        for c in comments:
            user = c.get("user", {}).get("login", "")
            cbody = c.get("body", "")
            if "/claim" in cbody.lower() or "claim this bounty" in cbody.lower():
                claim_comments.append((user, cbody[:200]))
        
        if claim_comments:
            verified_bounties.append({
                "repo": repo,
                "number": num,
                "title": title[:80],
                "reward": reward,
                "claims": claim_comments[:3]  # First 3 claims
            })
    except:
        pass

print(f"   Encontrados {len(verified_bounties)} bounties con claims verificables:")
for b in verified_bounties[:15]:
    print(f"   [{b['repo']}#{b['number']}] {b['title']}")
    print(f"     Recompensa: {b['reward']}")
    print(f"     Claims: {len(b['claims'])} usuarios han claimado")
    for user, cbody in b['claims'][:2]:
        print(f"       - @{user}: {cbody}...")

# 4. Look for completed bounties (merged PRs) with reward
print("\n4. Buscando PRs merged con bounties...")
try:
    # Search for merged PRs with bounty
    q = '"bounty" "merged" state:closed is:pr'
    data = gh_api(f"/search/issues?q={urllib.parse.quote(q)}&per_page=30&sort=updated&order=desc")
    items = data.get("items", [])
    print(f"   Encontrados PRs merged con 'bounty': {len(items)}")
    for item in items[:10]:
        repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
        title = item.get("title", "")[:80]
        html_url = item.get("html_url")
        print(f"   [{repo}#{item.get('number')}] {title}")
        print(f"     {html_url}")
except Exception as e:
    print(f"   Error: {e}")

# 5. Look for "Reward:" or "$" in issue body with specific tools
print("\n5. Buscando en repos con herramientas específicas...")
# GitHub Copilot, Cursor, etc.
orgs_to_check = ["github", "cursor", "copilot", "anthropics"]
for org in orgs_to_check:
    try:
        repos = gh_api(f"/orgs/{org}/repos?per_page=30&type=public")
        for repo in repos[:5]:
            name = repo.get("name")
            # Check for bounty issues
            try:
                issues = gh_api(f"/repos/{org}/{name}/issues?state=open&labels=bounty&per_page=10")
                for issue in issues:
                    title = issue.get("title", "")[:80]
                    body = issue.get("body", "")
                    reward = re.search(r'\$([\d,]+)', body)
                    if reward:
                        print(f"   [{org}/{name}#{issue.get('number')}] {title}")
                        print(f"     Recompensa: ${reward.group(0)}")
            except:
                pass
    except:
        pass

print("\n" + "=" * 60)
print("BÚSQUEDA ADICIONAL: Bounties con descripción técnica clara")
print("=" * 60)

# Search for specific technical keywords that indicate real issues
tech_searches = [
    ('"fix bug" "$" state:open is:issue python', 'Python bugs'),
    ('"bug fix" reward state:open is:issue', 'Bug fixes with reward'),
    ('"hackerone" "bounty" state:open is:issue', 'HackerOne'),
]

for query, desc in tech_searches:
    print(f"\n{desc}:")
    items = search_github(query, 20)
    for item in items[:5]:
        repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
        print(f"  [{repo}#{item.get('number')}] {item.get('title', '')[:70]}")