#!/usr/bin/env python3
"""
Verifica los Terms of Service del programa HHS bounty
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

print("=" * 60)
print("VERIFICACIÓN: HHS Terms of Service")
print("=" * 60)

try:
    # Get the TOS file
    content = gh_api("/repos/HHS/simpler-grants-gov/contents/documentation/bounties/paid-contributor-TOS.md?ref=main")
    if content.get("content"):
        import base64
        decoded = base64.b64decode(content["content"]).decode()
        print(decoded[:5000])
except Exception as e:
    print(f"Error: {e}")

# Also check the related issue #6832
print("\n" + "=" * 60)
print("ISSUE #6832 - Related ($150)")
print("=" * 60)
try:
    issue = gh_api("/repos/HHS/simpler-grants-gov/issues/6832")
    print(f"Title: {issue.get('title', '')}")
    print(f"State: {issue.get('state')}")
    print(f"Labels: {[l.get('name') for l in issue.get('labels', [])]}")
    print(f"Assignees: {[a.get('login') for a in issue.get('assignees', [])]}")
    print(f"\n--- BODY ---")
    print(issue.get('body', '')[:2000])
except Exception as e:
    print(f"Error: {e}")

# Check PR #13560 mentioned in comments
print("\n" + "=" * 60)
print("PR #13560 - Submitted by Dungsky")
print("=" * 60)
try:
    pr = gh_api("/repos/HHS/simpler-grants-gov/pulls/13560")
    print(f"Title: {pr.get('title', '')}")
    print(f"State: {pr.get('state')}")
    print(f"Author: {pr.get('user', {}).get('login', '')}")
    print(f"Merged: {pr.get('merged_at', 'Not merged')}")
    print(f"Body:\n{pr.get('body', '')[:1500]}")
except Exception as e:
    print(f"Error: {e}")

# Search for other HHS bounty issues without citizenship requirement
print("\n" + "=" * 60)
print("BUSCAR: Otros issues bounty en HHS sin ciudadanía US")
print("=" * 60)
try:
    issues = gh_api("/repos/HHS/simpler-grants-gov/issues?state=open&labels=bounty&per_page=30")
    for issue in issues:
        num = issue.get("number")
        title = issue.get("title", "")[:80]
        body = issue.get("body", "")
        if "citizen" not in body.lower() and "w-9" not in body.lower():
            print(f"  #{num}: {title} - Sin requisito obvio de ciudadanía")
        else:
            print(f"  #{num}: {title} - REQUIERE CIUDADANÍA US / W-9")
except Exception as e:
    print(f"Error: {e}")