#!/usr/bin/env python3
"""
Busca los issues con escrow real que NO tienen claim aún.
Verifica:
1. Issue sin comentario /claim anterior
2. Descripción técnica completa
3. Reproceso posible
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
print("BÚSQUEDA: Issues con escrow SIN CLAIM previo")
print("=" * 60)

# Get the first 20 escrow issues from zhangjiayang6835-cyber/bounty-plaza
# Filter those without /claim in comments (except the one by toddkenner)

target_issues = [
    # Escrowed issues that need verification
    ("zhangjiayang6835-cyber/bounty-plaza", 4369, "$600 USDC", False),  # No comments yet
    ("zhangjiayang6835-cyber/bounty-plaza", 4370, "$450 USDC", None),
    ("zhangjiayang6835-cyber/bounty-plaza", 4365, "$450 USDC", None),
    ("zhangjiayang6835-cyber/bounty-plaza", 4366, "$450 USDC", None),
    ("zhangjiayang6835-cyber/bounty-plaza", 4364, "$600 USDC", None),
    ("zhangjiayang6835-cyber/bounty-plaza", 4363, "$600 USDC", None),
]

for repo, num, reward, has_claim in target_issues:
    print(f"\n{'=' * 50}")
    print(f"[{repo}#{num}]")
    print(f"{'=' * 50}")
    
    try:
        issue = gh_api(f"/repos/{repo}/issues/{num}")
        print(f"Title: {issue.get('title', '')[:100]}")
        print(f"State: {issue.get('state')}")
        
        label_names = [l.get('name') for l in issue.get('labels', [])]
        print(f"Labels: {label_names}")
        
        # Check if claim already exists
        comments = get_all_comments(repo, num)
        claim_count = 0
        for c in comments:
            if "/claim" in c.get("body", "").lower():
                claim_count += 1
        
        print(f"Claim count: {claim_count}")
        
        if claim_count > 0:
            print("  >>> YA TIENE CLAIM - DESCARTADO")
            continue
        
        # Get body
        body = issue.get('body', '')
        print(f"\n--- DESCRIPTION ---")
        print(body[:2000])
        
        # Extract key technical details
        print(f"\n--- TECHNICAL DETAILS ---")
        
        # Look for variable names to implement
        var_pattern = r'`([A-Z_]+(?:_[A-Z_]+)*)`|([a-z][a-zA-Z0-9_]+(?:_[a-zA-Z0-9_]+)*)'
        vars_found = re.findall(var_pattern, body)
        unique_vars = set()
        for v in vars_found:
            for item in v:
                if item and len(item) > 3 and not item.lower() in ['the', 'and', 'for', 'with', 'this']:
                    unique_vars.add(item)
        
        print(f"Variables/functions mentioned: {list(unique_vars)[:15]}")
        
        # Look for test/solver names
        test_pattern = r'python3\s+[\w/]+\.py'
        tests = re.findall(test_pattern, body)
        print(f"Test files mentioned: {tests}")
        
    except Exception as e:
        print(f"ERROR: {e}")

# Now search for other repos with escrow issues
print("\n" + "=" * 60)
print("BÚSQUEDA EN OTROS REPOS CON ESCROW")
print("=" * 60)

# Search for more escrowed issues
q = '"Funding Status: Held in escrow" state:open is:issue'
try:
    data = gh_api(f"/search/issues?q={urllib.parse.quote(q)}&per_page=50&sort=updated&order=desc")
    items = data.get("items", [])
    print(f"\nTotal escrow issues encontrados: {len(items)}")
    
    for item in items[:30]:
        repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
        num = item.get("number")
        title = item.get("title", "")[:80]
        
        # Get body for reward amount
        body = item.get("body", "")
        reward_match = re.search(r'\$([\d,]+)', body)
        reward = f"${reward_match.group(0)}" if reward_match else "Monto no visible"
        
        print(f"\n[{repo}#{num}] {title}")
        print(f"  {reward}")
        
        # Check comments for claim
        try:
            comments = gh_api(f"/repos/{repo}/issues/{num}/comments?per_page=20")
            claim_exists = any("/claim" in c.get("body", "").lower() for c in comments)
            print(f"  Claim exists: {claim_exists}")
        except:
            print(f"  Claim exists: Error al leer")
            
except Exception as e:
    print(f"Search error: {e}")