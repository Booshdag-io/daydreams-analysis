#!/usr/bin/env python3
"""
Verifica oven-sh/bun#13656 (WebTransport) y sourcey/agent-ready-services#182 (Polar)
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
print("VERIFICACIÓN: oven-sh/bun#13656 - WebTransport support")
print("=" * 60)

try:
    issue = gh_api("/repos/oven-sh/bun/issues/13656")
    print(f"Title: {issue.get('title', '')}")
    print(f"State: {issue.get('state')}")
    print(f"Labels: {[l.get('name') for l in issue.get('labels', [])]}")
    print(f"Assignees: {[a.get('login') for a in issue.get('assignees', [])]}")
    
    body = issue.get('body', '')
    print(f"\n--- BODY ---")
    print(body[:3000])
    
    # Look for reward/payment info
    reward = re.search(r'\$([\d,]+)', body)
    if reward:
        print(f"\n>>> REWARD FOUND: ${reward.group(0)}")
    else:
        print("\n>>> NO EXPLICIT REWARD IN BODY")
    
    # Check comments
    comments = get_all_comments("oven-sh/bun", 13656)
    print(f"\n--- COMMENTS ({len(comments)}) ---")
    for c in comments[:15]:
        user = c.get("user", {}).get("login", "")
        cbody = c.get("body", "")
        if any(kw in cbody.lower() for kw in ["bounty", "reward", "pay", "$", "polar", "algora", "claim"]):
            print(f"  @{user}: {cbody[:400]}")
        elif len(cbody) > 50:
            print(f"  @{user}: {cbody[:200]}...")
    
    # Check repo
    print("\n--- REPO INFO ---")
    repo = gh_api("/repos/oven-sh/bun")
    print(f"Description: {repo.get('description', 'N/A')[:200]}")
    print(f"Stars: {repo.get('stargazers_count')}")
    print(f"Language: {repo.get('language')}")
    print(f"Pushed: {repo.get('pushed_at')}")
    
    # Check if they have a bounty program
    print("\n--- BOUNTY PROGRAM CHECK ---")
    # Look for SECURITY.md or bounty docs
    try:
        contents = gh_api("/repos/oven-sh/bun/contents?ref=main")
        for item in contents:
            name = item.get("name", "").lower()
            if any(kw in name for kw in ["bounty", "security", "contribut", "sponsor", "funding"]):
                print(f"  Found: {item.get('name')}")
    except:
        pass
        
except Exception as e:
    print(f"ERROR: {e}")

print("\n" + "=" * 60)
print("VERIFICACIÓN: sourcey/agent-ready-services#182 - Scope candidate: Polar")
print("=" * 60)

try:
    issue = gh_api("/repos/sourcey/agent-ready-services/issues/182")
    print(f"Title: {issue.get('title', '')}")
    print(f"State: {issue.get('state')}")
    print(f"Labels: {[l.get('name') for l in issue.get('labels', [])]}")
    
    body = issue.get('body', '')
    print(f"\n--- BODY ---")
    print(body[:3000])
    
    # Look for reward
    reward = re.search(r'\$([\d,]+)', body)
    if reward:
        print(f"\n>>> REWARD FOUND: ${reward.group(0)}")
    
    comments = get_all_comments("sourcey/agent-ready-services", 182)
    print(f"\n--- COMMENTS ({len(comments)}) ---")
    for c in comments[:15]:
        user = c.get("user", {}).get("login", "")
        cbody = c.get("body", "")
        print(f"  @{user}: {cbody[:400]}")
        
    # Check repo
    print("\n--- REPO INFO ---")
    repo = gh_api("/repos/sourcey/agent-ready-services")
    print(f"Description: {repo.get('description', 'N/A')[:200]}")
    print(f"Stars: {repo.get('stargazers_count')}")
    print(f"Language: {repo.get('language')}")
    
except Exception as e:
    print(f"ERROR: {e}")

# Search for Polar.sh bounties with explicit amounts
print("\n" + "=" * 60)
print("BÚSQUEDA: Polar.sh bounties con montos explícitos (no honeypot)")
print("=" * 60)

try:
    # Search for polar.sh issues with explicit dollar amounts
    q = urllib.parse.quote('"polar.sh" "$" state:open is:issue')
    data = gh_api(f"/search/issues?q={q}&per_page=50&sort=updated&order=desc")
    items = data.get("items", [])
    print(f"Total: {len(items)}")
    
    real_polar = []
    for item in items[:30]:
        repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
        num = item.get("number")
        title = item.get("title", "")[:80]
        body = item.get("body", "")
        
        # Skip known honeypots
        if any(hp in repo for hp in ["zhangjiayang6835-cyber", "IES-BoilerRoom", "WholeTroutMedia"]):
            continue
            
        reward = re.search(r'\$([\d,]+)', body)
        if reward:
            # Get comments to check for claim mechanism
            try:
                comments = gh_api(f"/repos/{repo}/issues/{num}/comments?per_page=20")
                has_claim = any("claim" in c.get("body", "").lower() for c in comments)
                real_polar.append({
                    "repo": repo,
                    "num": num,
                    "title": title,
                    "reward": f"${reward.group(0)}",
                    "has_claim_mechanism": has_claim,
                    "comments": len(comments)
                })
            except:
                pass
    
    print(f"Candidatos Polar reales (excluyendo honeypots): {len(real_polar)}")
    for p in real_polar[:15]:
        print(f"  [{p['repo']}#{p['num']}] {p['reward']} - {p['title']}")
        print(f"    Claim mechanism: {p['has_claim_mechanism']}, Comments: {p['comments']}")
        
except Exception as e:
    print(f"Error: {e}")