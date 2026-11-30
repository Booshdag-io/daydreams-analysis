#!/usr/bin/env python3
"""Verifica escrow real en console.algora.io para issues específicos."""
import urllib.request, json, re

# Algora console GraphQL endpoint - público
ALGORA_GQL = "https://console.algora.io/api/trpc/bounty.list?input=%7B%22json%22%3A%7B%22status%22%3A%22OPEN%22%2C%22limit%22%3A100%7D%7D"

def fetch_algora_bounties():
    req = urllib.request.Request(ALGORA_GQL, headers={"Accept": "application/json", "User-Agent": "bounty-scout"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        print(f"Algora fetch error: {e}")
        return None

def search_algora_by_repo_issue(repo, issue_num):
    """Busca en Algora si existe bounty para este repo/issue"""
    # Algora usa formato: org/repo#issue
    # La API expone bounties con metadata incluyendo github_url
    data = fetch_algora_bounties()
    if not data or "result" not in data or "data" not in data["result"]:
        return None
    bounties = data["result"]["data"]["json"]
    for b in bounties:
        gh_url = b.get("githubUrl", "")
        if repo in gh_url and f"#{issue_num}" in gh_url:
            return b
    return None

# Verificar los 3 issues con montos explícitos
targets = [
    ("paraloom-labs/paraloom-core", 1447),  # $400
    ("paraloom-labs/paraloom-core", 1363),  # $150
    ("paraloom-labs/paraloom-core", 1356),  # $150
]

print("=== Verificando escrow Algora ===")
data = fetch_algora_bounties()
if data and "result" in data and "data" in data["result"]:
    bounties = data["result"]["data"]["json"]
    print(f"Total bounties OPEN en Algora: {len(bounties)}")
    for repo, num in targets:
        found = None
        for b in bounties:
            if repo in b.get("githubUrl", "") and f"#{num}" in b.get("githubUrl", ""):
                found = b
                break
        if found:
            amount = found.get("amountUsd", "?")
            status = found.get("status", "?")
            claim_url = found.get("claimUrl", "")
            print(f"\n✅ {repo}#{num}: ${amount} | status={status}")
            print(f"   githubUrl: {found.get('githubUrl')}")
            print(f"   claimUrl: {claim_url}")
        else:
            print(f"\n❌ {repo}#{num}: NO ENCONTRADO en Algora (posiblemente sin escrow o ya reclamado)")
else:
    print("No se pudo obtener lista de Algora")

# También buscar todos los bounties de paraloom-labs
print("\n=== Todos los bounties paraloom-labs en Algora ===")
if data and "result" in data and "data" in data["result"]:
    for b in bounties:
        if "paraloom-labs" in b.get("githubUrl", ""):
            print(f"  ${b.get('amountUsd')} | {b.get('githubUrl')} | status={b.get('status')}")