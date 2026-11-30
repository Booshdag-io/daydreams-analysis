#!/usr/bin/env python3
"""
Verifica los issues ORIGINALES en IES-BoilerRoom (fuente de los mirrors).
Busca enlaces reales de claim/escrow en los issues originales.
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
print("VERIFICACIÓN: IES-BoilerRoom ISSUES ORIGINALES")
print("=" * 60)

# Original issues referenced by the mirrors
original_issues = [
    ("IES-BoilerRoom/wgsl-transcendental-math-core", 2, "$600 USDC"),
    ("IES-BoilerRoom/wgsl-transcendental-math-core", 1, "$450 USDC"),
    ("IES-BoilerRoom/tcp-bbrv3-pacing-verifier", 2, "$600 USDC"),
    ("IES-BoilerRoom/MoveVM-bytecode-ability-checker", 2, "$600 USDC"),
    ("IES-BoilerRoom/Furnace", 2, "$600 USDC"),
    ("IES-BoilerRoom/bgp-med-oscillation-verifier", 1, "$600 USDC"),
]

for repo, num, reward in original_issues:
    print(f"\n{'=' * 50}")
    print(f"[{repo}#{num}] - Esperado: {reward}")
    print(f"{'=' * 50}")
    
    try:
        issue = gh_api(f"/repos/{repo}/issues/{num}")
        print(f"Title: {issue.get('title', '')[:100]}")
        print(f"State: {issue.get('state')}")
        
        label_names = [l.get('name') for l in issue.get('labels', [])]
        print(f"Labels: {label_names}")
        
        body = issue.get('body', '')
        print(f"\n--- BODY ---")
        print(body[:2000])
        
        # Look for polar.sh/claim links
        polar_links = re.findall(r'https?://polar\.sh[^\s]*', body)
        algora_links = re.findall(r'https?://algora\.io[^\s]*', body)
        opire_links = re.findall(r'https?://opire\.dev[^\s]*', body)
        
        print(f"\n--- ESCROW LINKS ---")
        print(f"Polar: {len(polar_links)} links")
        for link in polar_links[:3]:
            print(f"  {link}")
        print(f"Algora: {len(algora_links)} links")
        for link in algora_links[:3]:
            print(f"  {link}")
        print(f"Opire: {len(opire_links)} links")
        for link in opire_links[:3]:
            print(f"  {link}")
        
        # Check comments for claim mechanism
        comments = get_all_comments(repo, num)
        print(f"\n--- COMMENTS ({len(comments)}) ---")
        claim_found = False
        for c in comments[:20]:
            user = c.get("user", {}).get("login", "")
            cbody = c.get("body", "")
            if any(kw in cbody.lower() for kw in ["claim", "polar.sh", "algora.io", "opire", "/attempt"]):
                claim_found = True
                print(f"  @{user}: {cbody[:300]}")
        
        if not claim_found:
            print("  Sin comentarios de claim/escrow visibles")
            
    except Exception as e:
        print(f"ERROR: {e}")

# Also check the "Companion Quorum Suite" links
print("\n" + "=" * 60)
print("VERIFICACIÓN: Companion Quorum Suite issues")
print("=" * 60)

companion_issues = [
    ("IES-BoilerRoom/tokio-ringbuffer-seqcst-matrix", 1),
    ("IES-BoilerRoom/tokio-ringbuffer-seqcst-matrix", 1),
]

for repo, num in companion_issues:
    print(f"\n{'=' * 50}")
    print(f"[{repo}#{num}]")
    print(f"{'=' * 50}")
    
    try:
        issue = gh_api(f"/repos/{repo}/issues/{num}")
        print(f"Title: {issue.get('title', '')[:100]}")
        body = issue.get('body', '')
        print(body[:1500])
        
        comments = get_all_comments(repo, num)
        print(f"\n--- COMMENTS ({len(comments)}) ---")
        for c in comments[:10]:
            user = c.get("user", {}).get("login", "")
            cbody = c.get("body", "")
            if any(kw in cbody.lower() for kw in ["claim", "polar", "algora", "escrow", "funded", "paid"]):
                print(f"  @{user}: {cbody[:300]}")
    except Exception as e:
        print(f"ERROR: {e}")

# Check if the zhangjiayang6835-cyber mirror has a REWARD_POLICY.md
print("\n" + "=" * 60)
print("VERIFICACIÓN: REWARD_POLICY.md en zhangjiayang6835-cyber/bounty-plaza")
print("=" * 60)

try:
    contents = gh_api("/repos/zhangjiayang6835-cyber/bounty-plaza/contents?ref=main")
    for item in contents:
        if "reward" in item.get("name", "").lower() or "policy" in item.get("name", "").lower():
            print(f"Found: {item.get('name')}")
            # Try to get content
            try:
                file_content = gh_api(f"/repos/zhangjiayang6835-cyber/bounty-plaza/contents/{item.get('name')}?ref=main")
                if file_content.get("content"):
                    import base64
                    decoded = base64.b64decode(file_content["content"]).decode()
                    print(f"Content preview:\n{decoded[:2000]}")
            except Exception as e:
                print(f"  Error reading: {e}")
except Exception as e:
    print(f"Error: {e}")