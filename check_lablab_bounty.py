#!/usr/bin/env python3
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

# Check all 4 low-competition lablab-ai issues
issues_to_check = [496, 490, 498, 462]

print("=" * 70)
print("DETALLE COMPLETO: lablab-ai/community-content - 4 issues con menos competencia")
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
        print(f"Reward: {reward}")
        
        # Show full body
        print(f"\nBody (full):\n{body[:3000]}")
        print("..." if len(body) > 3000 else "")
        
        # Comments
        comments = get_comments("lablab-ai/community-content", num)
        print(f"\nTotal Comments: {len(comments)}")
        attempts = []
        for c in comments:
            user = c.get("user", {}).get("login", "")
            cbody = c.get("body", "")
            cbody_lower = cbody.lower()
            if "/attempt" in cbody_lower or "working on" in cbody_lower:
                attempts.append(f"@{user}: {cbody[:300]}")
            elif len(cbody) > 50:
                print(f"  @{user}: {cbody[:300]}...")
        
        if attempts:
            print(f"\n  >>> ATTEMPTS ({len(attempts)}):")
            for a in attempts:
                print(f"    {a}")
        else:
            print(f"  >>> SIN INTENTOS VISIBLES")
            
    except Exception as e:
        print(f"Error: {e}")

# Also check what the merged PRs look like - format
print("\n" + "=" * 70)
print("EJEMPLO: PR #1082 (Vectara tutorial MERGED) - archivos cambiados")
print("=" * 70)

try:
    files = gh_api("/repos/lablab-ai/community-content/pulls/1082/files?per_page=50")
    for f in files:
        print(f"  {f.get('status')}: {f.get('filename')} (+{f.get('additions')}/-{f.get('deletions')}")
except Exception as e:
    print(f"Error: {e}")

# Check CONTRIBUTING or template
print("\n" + "=" * 70)
print("CONTRIBUTING / templates del repo")
print("=" * 70)

try:
    contents = gh_api("/repos/lablab-ai/community-content/contents?ref=main")
    for item in contents:
        name = item.get("name", "").lower()
        if "contribut" in name or "readme" in name or "template" in name:
            print(f"Found: {item.get('name')}")
            file_content = gh_api(f"/repos/lablab-ai/community-content/contents/{item.get('name')}?ref=main")
            if file_content.get("content"):
                import base64
                decoded = base64.b64decode(file_content["content"]).decode()
                print(decoded[:4000])
                print("...")
except Exception as e:
    print(f"Error: {e}")