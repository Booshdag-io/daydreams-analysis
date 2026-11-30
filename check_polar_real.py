#!/usr/bin/env python3
"""Verifica issues Polar con escrow real."""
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

# PhanKhoa95/oss-bot-trap-benchmark - issues con bounty
issues_phan = [22, 38, 42, 43, 62, 63, 64, 66, 77, 84]
print("=== PhanKhoa95/oss-bot-trap-benchmark ===")
for num in issues_phan:
    try:
        issue = gh_api(f"/repos/PhanKhoa95/oss-bot-trap-benchmark/issues/{num}")
        title = issue.get("title", "")[:120]
        body = issue.get("body", "")[:800]
        state = issue.get("state", "?")
        labels = [l.get("name", "") for l in issue.get("labels", [])]
        assignees = [a.get("login") for a in issue.get("assignees", [])]
        closed_by = issue.get("closed_by", {})
        reward = None
        for text in [title, body]:
            m = re.search(r"\$[\d,]+", text)
            if m: reward = m.group(0); break
        print(f"\n#{num} | state={state} | reward={reward or '?'}")
        print(f"  title: {title}")
        if labels: print(f"  labels: {labels}")
        if assignees: print(f"  assignees: {assignees}")
        if closed_by: print(f"  CLOSED BY: {closed_by.get('login')}")
        # Check for Polar links in body/comments
        if "polar.sh" in body.lower() or "polar.sh" in title.lower():
            print(f"  >>> POLAR MENTION IN BODY")
        try:
            comments = gh_api(f"/repos/PhanKhoa95/oss-bot-trap-benchmark/issues/{num}/comments")
            for c in comments[:3]:
                if "polar" in c.get("body", "").lower():
                    print(f"  >>> POLAR in comment by @{c.get('user',{}).get('login')}: {c.get('body','')[:200]}")
        except: pass
    except Exception as e:
        print(f"  #{num} ERROR: {e}")

# WholeTroutMedia/agent-conformance-quarantine
print("\n\n=== WholeTroutMedia/agent-conformance-quarantine ===")
for num in [1, 2]:
    try:
        issue = gh_api(f"/repos/WholeTroutMedia/agent-conformance-quarantine/issues/{num}")
        title = issue.get("title", "")[:120]
        body = issue.get("body", "")[:1000]
        state = issue.get("state", "?")
        labels = [l.get("name", "") for l in issue.get("labels", [])]
        print(f"\n#{num} | state={state}")
        print(f"  title: {title}")
        print(f"  labels: {labels}")
        print(f"  body preview: {body[:500]}")
    except Exception as e:
        print(f"  #{num} ERROR: {e}")

# xpex-systems-ai/GXEON-Wallet-Command-Center
print("\n\n=== xpex-systems-ai/GXEON-Wallet-Command-Center ===")
for num in [73, 80, 86]:
    try:
        issue = gh_api(f"/repos/xpex-systems-ai/GXEON-Wallet-Command-Center/issues/{num}")
        title = issue.get("title", "")[:120]
        body = issue.get("body", "")[:800]
        state = issue.get("state", "?")
        labels = [l.get("name", "") for l in issue.get("labels", [])]
        assignees = [a.get("login") for a in issue.get("assignees", [])]
        reward = None
        for text in [title, body]:
            m = re.search(r"\$[\d,]+", text)
            if m: reward = m.group(0); break
        print(f"\n#{num} | state={state} | reward={reward or '?'}")
        print(f"  title: {title}")
        if labels: print(f"  labels: {labels}")
        if assignees: print(f"  assignees: {assignees}")
    except Exception as e:
        print(f"  #{num} ERROR: {e}")