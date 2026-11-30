#!/usr/bin/env python3
"""
Búsqueda de oportunidades REALES con historial de pagos verificable:
1. Repos con PRs merged que mencionan bounty/payment
2. Organizaciones con programas de bounty activos
3. Polar.sh / Algora bounties reales
4. GitHub Sponsors / Bounties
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

def search_issues(query, max_items=50):
    q = urllib.parse.quote(query)
    try:
        data = gh_api(f"/search/issues?q={q}&per_page={max_items}&sort=updated&order=desc")
        return data.get("items", [])
    except Exception as e:
        return []

print("=" * 60)
print("BÚSQUEDA: OPORTUNIDADES REALES CON PAGOS VERIFICABLES")
print("=" * 60)

# 1. Search for repos with "bounty" label AND merged PRs
print("\n1. Buscar repos con label 'bounty' y PRs merged...")
# Known orgs with real bounty programs
real_bounty_orgs = [
    "ethereum", "solana-labs", "near", "cosmos", "polkadot",
    "uniswap", "aave", "compound", "makerdao",
    "grafana", "prometheus", "kubernetes", "cncf",
    "vercel", "netlify", "supabase", "planetscale",
    "temporalio", "dagster", "prefecthq",
]

for org in real_bounty_orgs[:10]:
    try:
        repos = gh_api(f"/orgs/{org}/repos?per_page=20&type=public")
        for repo in repos[:5]:
            name = repo.get("name")
            # Check for bounty issues with merged PRs
            try:
                issues = gh_api(f"/repos/{org}/{name}/issues?state=all&labels=bounty&per_page=10")
                bounty_issues = [i for i in issues if i.get("state") == "open"]
                if bounty_issues:
                    # Check for merged PRs in this repo
                    prs = gh_api(f"/repos/{org}/{name}/pulls?state=closed&per_page=20")
                    merged = [p for p in prs if p.get("merged_at")]
                    if merged:
                        print(f"\n  ✅ {org}/{name}: {len(bounty_issues)} open bounties, {len(merged)} merged PRs")
                        for issue in bounty_issues[:3]:
                            body = issue.get("body", "")
                            reward = re.search(r'\$([\d,]+)', body)
                            if reward:
                                print(f"    #{issue.get('number')}: {issue.get('title', '')[:60]} - ${reward.group(0)}")
            except:
                pass
    except:
        pass

# 2. Search for "good first issue" with reward mentions in active repos
print("\n\n2. Buscar 'good first issue' con recompensa en repos activos...")
q = '"good first issue" "$" state:open is:issue'
items = search_issues(q, 50)
print(f"Encontrados: {len(items)}")
for item in items[:15]:
    repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
    title = item.get("title", "")[:80]
    body = item.get("body", "")
    reward = re.search(r'\$([\d,]+)', body)
    if reward:
        print(f"  [{repo}#{item.get('number')}] {title} - ${reward.group(0)}")

# 3. Search for "bounty" in repos with recent merged PRs (active maintainers)
print("\n\n3. Buscar issues 'bounty' en repos con actividad reciente...")
# Get trending/popular repos with bounty issues
q = 'label:bounty state:open is:issue'
items = search_issues(q, 80)
active_bounties = []
for item in items[:40]:
    repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
    # Check if repo has recent activity
    try:
        repo_info = gh_api(f"/repos/{repo}")
        pushed = repo_info.get("pushed_at", "")
        stars = repo_info.get("stargazers_count", 0)
        if stars > 100:  # Only somewhat established repos
            # Check for recent merged PRs
            prs = gh_api(f"/repos/{repo}/pulls?state=closed&per_page=10")
            recent_merged = [p for p in prs if p.get("merged_at") and p.get("merged_at", "") > "2026-09-01"]
            if recent_merged:
                body = item.get("body", "")
                reward = re.search(r'\$([\d,]+)', body)
                active_bounties.append({
                    "repo": repo,
                    "issue": item.get("number"),
                    "title": item.get("title", "")[:70],
                    "reward": f"${reward.group(0)}" if reward else "No amount",
                    "stars": stars,
                    "merged_count": len(recent_merged)
                })
    except:
        pass

print(f"Bounties en repos activos: {len(active_bounties)}")
for b in sorted(active_bounties, key=lambda x: -x["stars"])[:20]:
    print(f"  [{b['repo']}#{b['issue']}] ⭐{b['stars']} {b['merged_count']} merged - {b['title']} ({b['reward']})")

# 4. Search for specific platforms: Polar.sh, Algora with claim links
print("\n\n4. Buscar issues con links REALES de claim (polar.sh/bounty/...)")
q = 'polar.sh/bounty state:open is:issue'
items = search_issues(q, 30)
print(f"polar.sh/bounty issues: {len(items)}")
for item in items[:10]:
    repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
    print(f"  [{repo}#{item.get('number')}] {item.get('title', '')[:80]}")

# 5. Search for GitHub Security Advisory / Bug Bounty programs
print("\n\n5. Buscar programas de bug bounty oficiales...")
# Many companies have SECURITY.md with bounty info
q = '"bug bounty" OR "security bounty" in:readme'
items = search_issues(q, 30)
print(f"Repos con bug bounty en README: {len(items)}")
for item in items[:10]:
    repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
    print(f"  [{repo}] {item.get('title', '')[:80]}")

# 6. Search for specific tech stacks I can work with (Python, JS, TS)
print("\n\n6. Bounties en Python/JS/TS con recompensa explícita...")
tech_queries = [
    'language:python "$" state:open is:issue label:bounty',
    'language:typescript "$" state:open is:issue label:bounty',
    'language:javascript "$" state:open is:issue label:bounty',
]
for q in tech_queries:
    items = search_issues(q, 30)
    print(f"\n  {q}: {len(items)} resultados")
    for item in items[:5]:
        repo = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
        body = item.get("body", "")
        reward = re.search(r'\$([\d,]+)', body)
        print(f"    [{repo}#{item.get('number')}] {item.get('title', '')[:70]} - ${reward.group(0) if reward else '?'}")