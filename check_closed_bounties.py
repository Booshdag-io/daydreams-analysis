#!/usr/bin/env python3
"""
Verifica los issues cerrados en bounty-plaza que parecen bounties completados.
Busca evidencia de pago en los comentarios.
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

closed_bounties = [
    4328,  # Fix: [Bounty] [Escrowed $450 USDC] Fix signature-base line wrapping ceiling
    4327,  # Fix: [Bounty] [Escrowed $450 USDC] Fix BGP attribute chunk boundary
    4326,  # Fix: [Bounty] [Escrowed $450 USDC] Fix BGP attribute chunk boundary
    4335,  # feat: resolve issue #6019191244 - [Bounty] [STEAM VAULT] 
]

print("=" * 60)
print("ANÁLISIS: BOUNTIES CERRADOS EN BOUNTY-PLAZA")
print("=" * 60)

for num in closed_bounties:
    print(f"\n{'=' * 50}")
    print(f"[bounty-plaza#{num}]")
    print(f"{'=' * 50}")
    
    try:
        issue = gh_api(f"/repos/zhangjiayang6835-cyber/bounty-plaza/issues/{num}")
        print(f"Title: {issue.get('title', '')}")
        print(f"State: {issue.get('state')}")
        
        body = issue.get('body', '')
        print(f"Body:\n{body[:1500]}")
        
        comments = get_all_comments("zhangjiayang6835-cyber/bounty-plaza", num)
        print(f"\nComments ({len(comments)}):")
        for c in comments[:15]:
            user = c.get("user", {}).get("login", "")
            cbody = c.get("body", "")
            # Look for payment keywords
            if any(kw in cbody.lower() for kw in ["paid", "payout", "sent", "tx", "hash", "0x", "usdc", "claim", "reward", "merged", "complete"]):
                print(f"  @{user}: {cbody[:400]}")
            elif len(cbody) > 50:
                print(f"  @{user}: {cbody[:200]}...")
                
    except Exception as e:
        print(f"ERROR: {e}")

# Check original IES-BoilerRoom repos for merged PRs
print("\n" + "=" * 60)
print("PRs MERGED EN IES-BOILERROOM REPOS (bounty claims)")
print("=" * 60)

original_repos = [
    "IES-BoilerRoom/wgsl-transcendental-math-core",
    "IES-BoilerRoom/Furnace",
    "IES-BoilerRoom/ed25519-ct-limb-verifier",
    "IES-BoilerRoom/bgp-med-oscillation-verifier",
    "IES-BoilerRoom/grpc-http2-hpack-framing",
    "IES-BoilerRoom/tcp-bbrv3-pacing-verifier",
]

for repo in original_repos:
    print(f"\n--- {repo} ---")
    try:
        prs = gh_api(f"/repos/{repo}/pulls?state=closed&per_page=30")
        merged_prs = [pr for pr in prs if pr.get("merged_at")]
        if merged_prs:
            for pr in merged_prs[:5]:
                num = pr.get("number")
                title = pr.get("title", "")[:80]
                author = pr.get("user", {}).get("login", "")
                merged = pr.get("merged_at")
                body = pr.get("body", "")[:200] if pr.get("body") else ""
                bounty_ref = "BOUNTY" if "bounty" in body.lower() or "claim" in body.lower() else ""
                print(f"  PR #{num} by @{author} [MERGED {merged[:10]}] {bounty_ref}: {title}")
                if bounty_ref:
                    print(f"    Body: {body}")
        else:
            print("  No merged PRs found")
    except Exception as e:
        print(f"  Error: {e}")

# Check if the mirror issues reference PRs from original repos
print("\n" + "=" * 60)
print("VERIFICAR: Issue #4328 original source")
print("=" * 60)
try:
    issue = gh_api("/repos/zhangjiayang6835-cyber/bounty-plaza/issues/4328")
    body = issue.get('body', '')
    print(f"Body:\n{body[:2000]}")
    
    # Look for source URL
    import re
    source_urls = re.findall(r'https?://github\.com/[^\s)]+', body)
    for url in source_urls:
        print(f"Source URL: {url}")
        
    comments = get_all_comments("zhangjiayang6835-cyber/bounty-plaza", 4328)
    for c in comments:
        user = c.get("user", {}).get("login", "")
        cbody = c.get("body", "")
        print(f"  @{user}: {cbody[:500]}")
except Exception as e:
    print(f"Error: {e}")