#!/usr/bin/env python3
"""
Verifica los issues con "Funding Status: Held in escrow" o "[Escrowed $X USDC]"
Busca:
1. Comentario con "Claim this bounty" o link a polar.sh
2. Verifica el monto y plazo
3. Checa si el issue tiene descripción técnica completa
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
    for page in range(1, 6):
        try:
            comments = gh_api(f"/repos/{repo}/issues/{issue_num}/comments?per_page=100&page={page}")
            if not comments:
                break
            all_comments.extend(comments)
        except:
            break
    return all_comments

print("=" * 60)
print("VERIFICACIÓN DETALLADA: Escrowed USDC Issues")
print("=" * 60)

# Focus on zhangjiayang6835-cyber/bounty-plaza issues with Escrowed
escrowed_issues = [
    # From previous search - issues with [Escrowed $X USDC]
    ("zhangjiayang6835-cyber/bounty-plaza", 4369, "$600 USDC"),
    ("zhangjiayang6835-cyber/bounty-plaza", 4370, "$450 USDC"),
    ("zhangjiayang6835-cyber/bounty-plaza", 4221, "$600 USDC"),
    ("WholeTroutMedia/agent-conformance-quarantine", 1, "$450 USDC"),
]

for repo, num, expected_reward in escrowed_issues:
    print(f"\n{'=' * 50}")
    print(f"[{repo}#{num}]")
    print(f"{'=' * 50}")
    
    try:
        issue = gh_api(f"/repos/{repo}/issues/{num}")
        print(f"Title: {issue.get('title', '')[:100]}")
        print(f"State: {issue.get('state')}")
        print(f"Labels: {[l.get('name') for l in issue.get('labels', [])]}")
        
        print(f"\n--- BODY ---")
        body = issue.get('body', '')
        print(body[:2000])
        
        # Look for claim link
        polar_link = re.search(r'https?://polar\.sh[^\s]*', body)
        algora_link = re.search(r'https?://algora\.io[^\s]*', body)
        claim_instructions = re.search(r'(?i)/claim|claim.*bounty', body)
        
        print(f"\n--- ANALYSIS ---")
        print(f"Polar link in body: {polar_link.group(0) if polar_link else 'None'}")
        print(f"Algora link in body: {algora_link.group(0) if algora_link else 'None'}")
        print(f"Claim instructions: {'Found' if claim_instructions else 'Not found'}")
        
        # Check comments for claim mechanism
        comments = get_all_comments(repo, num)
        print(f"\n--- COMMENTS ({len(comments)} total) ---")
        
        claim_comments = []
        for c in comments:
            user = c.get("user", {}).get("login", "")
            cbody = c.get("body", "")
            
            if "claim" in cbody.lower():
                claim_comments.append((user, cbody[:300]))
        
        print(f"Comments with 'claim': {len(claim_comments)}")
        for user, cbody in claim_comments[:5]:
            print(f"\n  @{user}: {cbody}")
        
        # Check if bounty creator has a claim comment
        creator_comment = None
        for c in reversed(comments):  # Check newest first
            user = c.get("user", {}).get("login", "")
            cbody = c.get("body", "")
            if "bounty" in cbody.lower() or "reward" in cbody.lower():
                creator_comment = (user, cbody[:300])
                break
        
        if creator_comment:
            print(f"\n  Creator bounty comment: @{creator_comment[0]}: {creator_comment[1]}")
            
    except Exception as e:
        print(f"  ERROR: {e}")

# Now search for the ORIGINAL issue that would have created the escrow
print("\n" + "=" * 60)
print("BÚSQUEDA DEL ISSUE ORIGINAL CON ESCROW")
print("=" * 60)

# These issues reference "Companion Quorum Suite" or other links
# Let's follow those links

# Check if there's a PR or issue that shows the bounty was actually funded
print("\nChecking WholeTroutMedia/issue #1 for funding proof...")
try:
    issue = gh_api("/repos/WholeTroutMedia/agent-conformance-quarantine/issues/1")
    print(f"Body: {issue.get('body', '')[:1500]}")
    
    # Check comments
    comments = get_all_comments("WholeTroutMedia/agent-conformance-quarantine", 1)
    for c in comments[:10]:
        user = c.get("user", {}).get("login", "")
        cbody = c.get("body", "")
        if any(kw in cbody.lower() for kw in ["funded", "escrow", "claimed", "paid", "polar", "algora", "claim"]):
            print(f"\n  Funding-related comment by @{user}: {cbody[:300]}")
except Exception as e:
    print(f"Error: {e}")

# Let's also check the "bounty-plaza" repo structure
print("\n" + "=" * 60)
print("CHECK: zhangjiayang6835-cyber repo structure")
print("=" * 60)
try:
    contents = gh_api("/repos/zhangjiayang6835-cyber")
    print(f"Description: {contents.get('description', 'N/A')}")
    print(f"Stars: {contents.get('stargazers_count', 'N/A')}")
    print(f"Forks: {contents.get('forks_count', 'N/A')}")
except Exception as e:
    print(f"Error: {e}")

# Check issue #4221 more closely (has "💎" emoji)
print("\n" + "=" * 60)
print("CHECK: Issue #4221 (💎 Escrowed $600)")
print("=" * 60)
try:
    issue = gh_api("/repos/zhangjiayang6835-cyber/bounty-plaza/issues/4221")
    print(f"Title: {issue.get('title', '')}")
    print(f"Body: {issue.get('body', '')}")
except Exception as e:
    print(f"Error: {e}")