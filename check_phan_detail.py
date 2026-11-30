#!/usr/bin/env python3
"""Detalla issues PhanKhoa95 - verifica repo real y Polar links."""
import urllib.request, urllib.parse, json, subprocess, re

def gh_api(path):
    url = f"https://api.github.com{path}"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "bounty-scout"})
    try:
        tok = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10).stdout.strip()
        if tok: req.add_header("Authorization", f"Bearer {tok}")
    except: pass
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

# Issue #43 - docs $350 (más accesible)
num = 43
issue = gh_api(f"/repos/PhanKhoa95/oss-bot-trap-benchmark/issues/{num}")
title = issue.get("title", "")
body = issue.get("body", "")
state = issue.get("state", "?")
labels = [l.get("name", "") for l in issue.get("labels", [])]
assignees = [a.get("login") for a in issue.get("assignees", [])]
print(f"=== #{num} ===")
print(f"state: {state}")
print(f"title: {title}")
print(f"labels: {labels}")
print(f"assignees: {assignees}")
print(f"\nBODY:\n{body[:3000]}")

# Check comments for Polar/claim links
try:
    comments = gh_api(f"/repos/PhanKhoa95/oss-bot-trap-benchmark/issues/{num}/comments")
    print(f"\nComments ({len(comments)}):")
    for c in comments[:10]:
        body = c.get("body", "")
        if "polar" in body.lower() or "claim" in body.lower() or "escrow" in body.lower() or "💰" in body:
            print(f"  @{c.get('user',{}).get('login')}: {body[:500]}")
except: pass

# Check repo content - is it real code?
print("\n\n=== Repo content ===")
try:
    contents = gh_api("/repos/PhanKhoa95/oss-bot-trap-benchmark/contents?ref=main")
    for item in contents[:20]:
        print(f"  {item.get('name')} ({item.get('type')})")
    # Look for ledger_validator.py
    for item in contents:
        if item.get("name") == "src":
            src_contents = gh_api("/repos/PhanKhoa95/oss-bot-trap-benchmark/contents/src?ref=main")
            for s in src_contents:
                print(f"  src/{s.get('name')}")
except Exception as e:
    print(f"Repo content error: {e}")

# Check issue #20 (referenced)
print("\n\n=== Issue #20 (referenced by #43) ===")
try:
    issue20 = gh_api("/repos/PhanKhoa95/oss-bot-trap-benchmark/issues/20")
    print(f"title: {issue20.get('title')}")
    print(f"body: {issue20.get('body', '')[:1500]}")
except Exception as e:
    print(f"Error: {e}")

# Check all issues for Polar links
print("\n\n=== Buscar 'polar.sh' en todos los issues PhanKhoa95 ===")
try:
    q = urllib.parse.quote('polar.sh repo:PhanKhoa95/oss-bot-trap-benchmark')
    data = gh_api(f"/search/issues?q={q}&per_page=20")
    print(f"Total: {data.get('total_count')}")
    for it in data.get("items", []):
        print(f"  #{it.get('number')}: {it.get('title')[:100]}")
except Exception as e:
    print(f"Search error: {e}")

# Check for "claim" or "payout" in comments across issues
print("\n\n=== Buscar 'claim' o 'payout' en comments ===")
for num in [43, 38, 42]:
    try:
        comments = gh_api(f"/repos/PhanKhoa95/oss-bot-trap-benchmark/issues/{num}/comments")
        for c in comments:
            body = c.get("body", "").lower()
            if any(kw in body for kw in ["polar", "claim", "payout", "escrow", "paid", "reward", "algora", "console.algora"]):
                print(f"  #{num} @{c.get('user',{}).get('login')}: {c.get('body','')[:300]}")
    except: pass