#!/usr/bin/env python3
"""
Verificar competencia (/attempt) en los mejores candidatos Algora
y evaluar dificultad técnica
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
        return gh_api(f"/repos/{repo}/issues/{issue_num}/comments?per_page=50")
    except:
        return []

candidates = [
    ("coollabsio/coolify", 7655, 75, "Env var isolation - TS/Node"),
    ("coollabsio/coolify", 7596, 50, "New deployment page - TS/React"),
    ("outerbase/starbasedb", 71, 250, "Vitest test coverage - TS"),
    ("revertinc/revert", 372, 100, "Workday Integration - Python/TS"),
    ("revertinc/revert", 551, 100, "Workable Integration - Python/TS"),
    ("highlight/highlight", 8032, 20, "Sveltekit docs - TS/Docs"),
    ("flydelabs/flyde", 112, 15, "Broken imports - TS"),
    ("speakers-in-tech/conference-data", 10, 10, "Add CodeMash - Data/JSON"),
    ("speakers-in-tech/conference-data", 4, 10, "Add ScalaDays - Data/JSON"),
    ("lablab-ai/community-content", 496, 60, "Llama-3 tutorial - Docs"),
    ("lablab-ai/community-content", 490, 60, "GPT-4o tutorial - Docs"),
    ("lablab-ai/community-content", 462, 60, "Vectara tutorial - Docs"),
    ("lablab-ai/community-content", 498, 60, "Agile Loop tutorial - Docs"),
    ("arakoodev/EdgeChains", 290, 50, "AWS Comprehend - Python/TS"),
    ("agenticgigs/skills", 12, 40, "Source verification - Python"),
    ("onyx-dot-app/onyx", 2281, 250, "Jira connector - Python/TS"),
    ("tryabby/abby", 68, 40, "Vue Integration - TS/Vue"),
    ("revertinc/revert", 372, 100, "Workday - Python/TS"),
    ("BAWES-Universe/workadventure-universe", 1, 150, "Mobile app - Flutter/React Native (SKIP)"),
    ("SecureBananaLabs/bug-bounty", 80, 780, "Pixel art - Creative (SKIP)"),
    ("SecureBananaLabs/bug-bounty", 76, 430, "Poem generation - Creative (SKIP)"),
    ("SecureBananaLabs/bug-bounty", 743, 700, "Low hanging fruit - ?"),
    ("UnsafeLabs/Bounty-Hunters", 916, 800, "MultiSigWallet - Solidity/Rust (SKIP)"),
    ("UnsafeLabs/Bounty-Hunters", 913, 300, "SimpleSwap slippage - Solidity (SKIP)"),
    ("UnsafeLabs/Bounty-Hunters", 915, 200, "PriceOracle - Solidity (SKIP)"),
    ("kolotikwoan/robot-001", 9, 10, "Unknown - ?"),
    ("calcom/cal.diy", 15627, None, "BigBlueButton - TS (CLOSED)"),
    ("calcom/cal.diy", 16378, 200, "Guest availability - TS (CLOSED)"),
]

print("=" * 70)
print("VERIFICACION DE COMPETENCIA: /attempt comments en candidatos TOP")
print("=" * 70)

for repo, num, reward, desc in candidates:
    if reward is None:
        continue
    if "SKIP" in desc:
        continue
    comments = get_comments(repo, num)
    attempts = []
    for c in comments:
        user = c.get("user", {}).get("login", "")
        body = c.get("body", "").lower()
        if "/attempt" in body or "working on" in body or "claim" in body or "pr " in body or "pull request" in body:
            attempts.append(f"@{user}: {c.get('body', '')[:150]}")
    
    # Get issue details for state and labels
    try:
        issue = gh_api(f"/repos/{repo}/issues/{num}")
        state = issue.get("state", "unknown")
        labels = [l.get("name") for l in issue.get("labels", [])]
    except:
        state = "?"
        labels = []
    
    status = "✅ SIN COMPETENCIA" if not attempts else f"⚠️ {len(attempts)} INTENTO(S)"
    print(f"\n[{repo}#{num}] ${reward} | {state} | {labels}")
    print(f"  {desc} | {status}")
    if attempts:
        for a in attempts[:3]:
            print(f"    {a}")

print("\n" + "=" * 70)
print("RESUMEN: MEJORES CANDIDATOS SIN COMPETENCIA VISIBLE")
print("=" * 70)

# Quick summary
best = []
for repo, num, reward, desc in candidates:
    if reward is None or "SKIP" in desc or reward < 20:
        continue
    comments = get_comments(repo, num)
    attempts = [c for c in comments if "/attempt" in c.get("body", "").lower() or "working on" in c.get("body", "").lower()]
    if not attempts:
        best.append((reward, repo, num, desc))

for reward, repo, num, desc in sorted(best, key=lambda x: -x[0]):
    print(f"  ${reward:>4} | {repo}#{num} | {desc}")