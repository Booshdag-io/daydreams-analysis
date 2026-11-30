#!/usr/bin/env python3
"""
Detalle de los 7 issues lablab-ai con 💎 Bounty
- Montos exactos
- Comentarios /attempt
- Proceso de entrega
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

def get_comments(repo, issue_num):
    try:
        return gh_api(f"/repos/{repo}/issues/{issue_num}/comments?per_page=100")
    except:
        return []

issues_to_check = [445, 446, 462, 480, 490, 496, 498]

print("=" * 70)
print("DETALLE: lablab-ai/community-content - 7 issues con 💎 Bounty")
print("=" * 70)

for num in issues_to_check:
    print(f"\n{'='*50}")
    print(f"ISSUE #{num}")
    print(f"{'='*50}")
    try:
        issue = gh_api(f"/repos/lablab-ai/community-content/issues/{num}")
        title = issue.get("title", "")
        state = issue.get("state")
        labels = [l.get("name") for l in issue.get("labels", [])]
        body = issue.get("body", "")
        
        print(f"Title: {title}")
        print(f"State: {state}")
        print(f"Labels: {labels}")
        print(f"Created: {issue.get('created_at', '')[:10]}")
        
        # Extract reward
        reward = "?"
        for line in body.split("\n"):
            if "💎" in line and "$" in line:
                reward = line.strip()
                break
        print(f"Reward line: {reward}")
        
        # Show first 1500 chars of body
        print(f"\nBody (first 1500):\n{body[:1500]}")
        
        # Comments
        comments = get_comments("lablab-ai/community-content", num)
        print(f"\nComments ({len(comments)}):")
        attempts = []
        for c in comments:
            user = c.get("user", {}).get("login", "")
            cbody = c.get("body", "")
            cbody_lower = cbody.lower()
            if "/attempt" in cbody_lower or "working on" in cbody_lower or "claim" in cbody_lower:
                attempts.append(f"@{user}: {cbody[:200]}")
            elif len(cbody) > 30:
                print(f"  @{user}: {cbody[:200]}...")
        
        if attempts:
            print(f"  >>> ATTEMPTS ({len(attempts)}):")
            for a in attempts:
                print(f"    {a}")
        else:
            print(f"  >>> SIN INTENTOS DE CLAIM VISIBLES")
            
    except Exception as e:
        print(f"Error: {e}")

print("\n" + "=" * 70)
print("CONTRIBUTING / README - proceso de entrega")
print("=" * 70)

try:
    # Get README
    contents = gh_api("/repos/lablab-ai/community-content/contents?ref=main")
    for item in contents:
        if "readme" in item.get("name", "").lower() or "contribut" in item.get("name", "").lower():
            print(f"Found: {item.get('name')}")
            import base64
            file_content = gh_api(f"/repos/lablab-ai/community-content/contents/{item.get('name')}?ref=main")
            if file_content.get("content"):
                decoded = base64.b64decode(file_content["content"]).decode()
                print(decoded[:5000])
                print("...")
except Exception as e:
    print(f"Error: {e}")

# Check PR #1082 (Vectara merged) - what files changed?
print("\n" + "=" * 70)
print("PR #1082 MERGED (Vectara tutorial) - archivos modificados")
print("=" * 70)
try:
    files = gh_api("/repos/lablab-ai/community-content/pulls/1082/files?per_page=50")
    for f in files:
        print(f"  {f.get('status')}: {f.get('filename')} (+{f.get('additions')}/-{f.get('deletions')})")
except Exception as e:
    print(f"Error: {e}")