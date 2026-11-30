#!/usr/bin/env python3
"""
Búsqueda REAL de bounties Algora: issues con comentarios DE algora-pbc[bot]
(no solo labels, sino el bot comentando con claim link real)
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

def search_issues(query, max_items=80):
    q = urllib.parse.quote(query)
    try:
        data = gh_api(f"/search/issues?q={q}&per_page={max_items}&sort=updated&order=desc")
        return data.get("items", [])
    except Exception as e:
        return []

print("=" * 60)
print("1. Buscar issues con 'algora-pbc[bot]' EN COMENTARIOS (no solo labels)")
print("=" * 60)

# Search for comments by algora-pbc[bot]
try:
    # Search issues where algora-pbc[bot] commented
    q = urllib.parse.quote('commenter:algora-pbc[bot]')
    data = gh_api(f"/search/issues?q={q}&per_page=50&sort=updated&order=desc")
    items = data.get("items", [])
    print(f"Total issues con comentarios de algora-pbc[bot]: {len(items)}")
    
    real_algora = []
    for item in items:
        repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
        num = item.get("number")
        title = item.get("title", "")[:80]
        state = item.get("state")
        
        # Get comments to see the bot's message
        try:
            comments = gh_api(f"/repos/{repo}/issues/{num}/comments?per_page=20")
            bot_comment = None
            for c in comments:
                if c.get("user", {}).get("login") == "algora-pbc[bot]":
                    bot_comment = c.get("body", "")[:500]
                    break
            if bot_comment:
                # Look for escrow amount
                reward_match = re.search(r'\$([\d,]+)', bot_comment)
                claim_link = re.search(r'(https://algora\.io/[^\s\)]+)', bot_comment)
                real_algora.append({
                    "repo": repo,
                    "num": num,
                    "title": title,
                    "state": state,
                    "reward": f"${reward_match.group(1)}" if reward_match else "?",
                    "claim_link": claim_link.group(1) if claim_link else "no link",
                    "bot_msg": bot_comment[:200]
                })
        except:
            pass
    
    for r in real_algora:
        print(f"\n  [{r['repo']}#{r['num']}] {r['state']} - {r['reward']} - {r['title']}")
        print(f"    Claim: {r['claim_link']}")
        print(f"    Bot: {r['bot_msg']}")
        
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("2. Buscar 'algora.io' en issues abiertos (claim links directos)")
print("=" * 60)

try:
    q = urllib.parse.quote('"algora.io" state:open is:issue')
    data = gh_api(f"/search/issues?q={q}&per_page=60&sort=updated&order=desc")
    items = data.get("items", [])
    print(f"Issues con algora.io: {len(items)}")
    
    for item in items[:20]:
        repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
        num = item.get("number")
        title = item.get("title", "")[:80]
        body = item.get("body", "")
        
        # Skip known honeypots
        if any(hp in repo for hp in ["zhangjiayang6835-cyber", "IES-BoilerRoom", "WholeTroutMedia"]):
            continue
            
        reward = re.search(r'\$([\d,]+)', body)
        algora_links = re.findall(r'https://algora\.io/[^\s\)]+', body)
        
        if algora_links:
            print(f"\n  [{repo}#{num}] {title}")
            print(f"    Reward: ${reward.group(1) if reward else '?'}")
            for link in algora_links[:2]:
                print(f"    Algora: {link}")
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("3. Verificar tscircuit (confirmado real) - issues Algora abiertos")
print("=" * 60)

try:
    issues = gh_api("/repos/tscircuit/tscircuit/issues?state=open&labels=bounty&per_page=30")
    print(f"tscircuit bounty issues: {len(issues)}")
    for i in issues:
        num = i.get("number")
        title = i.get("title", "")[:80]
        body = i.get("body", "")
        reward = re.search(r'\$([\d,]+)', body)
        algora_links = re.findall(r'https://algora\.io/[^\s\)]+', body)
        print(f"\n  #{num}: {title}")
        print(f"    Reward: ${reward.group(1) if reward else '?'}")
        for link in algora_links:
            print(f"    Algora: {link}")
        # Check if claimed
        try:
            comments = gh_api(f"/repos/tscircuit/tscircuit/issues/{num}/comments?per_page=10")
            claimed = any("algora-pbc[bot]" in c.get("user", {}).get("login", "") for c in comments)
            if claimed:
                print(f"    >>> ALGORA BOT PRESENTE (escrow activo)")
            elif any("/attempt" in c.get("body", "").lower() for c in comments):
                print(f"    >>> Intentos de claim previos")
        except:
            pass
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("4. Otros repos que podrían usar Algora (buscar en orgs populares)")
print("=" * 60)

# Check some orgs known to use Algora
orgs_to_check = [
    "ethereum", "solana-labs", "near", "cosmos", "polkadot",
    "uniswap", "aave", "compound", "makerdao",
    "vercel", "supabase", "planetscale",
    "temporalio", "dagster", "prefecthq",
    "graphprotocol", "chainlink", "layerzero-labs"
]

for org in orgs_to_check:
    try:
        repos = gh_api(f"/orgs/{org}/repos?per_page=20&type=public")
        for repo in repos[:5]:
            name = repo.get("name")
            try:
                issues = gh_api(f"/repos/{org}/{name}/issues?state=open&labels=bounty&per_page=5")
                for i in issues:
                    body = i.get("body", "")
                    if "algora.io" in body:
                        reward = re.search(r'\$([\d,]+)', body)
                        print(f"  FOUND: {org}/{name}#{i.get('number')} - ${reward.group(1) if reward else '?'}: {i.get('title', '')[:60]}")
            except:
                pass
    except:
        pass