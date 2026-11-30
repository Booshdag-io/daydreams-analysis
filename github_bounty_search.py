#!/usr/bin/env python3
"""
Search GitHub for legitimate bounty programs and reward opportunities.
Uses GitHub API via gh CLI.
"""
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

PROJECT_DIR = Path(__file__).parent
OPORTUNIDADES_FILE = PROJECT_DIR / "OPORTUNIDADES.json"

RATE_LIMIT_DELAY = 2  # seconds between API calls
MAX_REPOS_PER_ORG = 3
MAX_ORGS = 10

def load_oportunidades():
    if OPORTUNIDADES_FILE.exists():
        with open(OPORTUNIDADES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"version": "1.0", "updated": "", "oportunidades": []}

def save_oportunidades(data):
    data["updated"] = datetime.now(timezone.utc).isoformat()
    with open(OPORTUNIDADES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def gh_api(endpoint, jq_filter=""):
    cmd = ["gh", "api", endpoint]
    if jq_filter:
        cmd.extend(["--jq", jq_filter])
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            return True, result.stdout.strip()
        return False, result.stderr
    except Exception as e:
        return False, str(e)

def search_bounty_issues():
    """Search for issues labeled 'bounty' or 'reward' in popular repos"""
    queries = [
        'label:bounty state:open',
        'label:reward state:open',
        '"bounty" in:title state:open',
        '"reward" in:title state:open',
        '"paid" "bounty" in:title state:closed',
    ]
    
    jq_filter = (
        '.items[] '
        '| select(.repository and .repository.stargazers_count > 100) '
        '| {title: .title, url: .html_url, repo: .repository.full_name, '
        'labels: [.labels[].name // empty], created: .created_at, state: .state, '
        'comments: .comments, repo_stars: .repository.stargazers_count}'
    )
    
    opportunities = []
    for query in queries:
        encoded_query = quote(query)
        endpoint = f"/search/issues?q={encoded_query}&sort=updated&order=desc&per_page=30"
        
        success, output = gh_api(endpoint, jq_filter)
        if not success:
            print(f"Query failed: {query} - {output}")
            time.sleep(RATE_LIMIT_DELAY)
            continue
        
        if output:
            for line in output.strip().split('\n'):
                if line:
                    try:
                        item = json.loads(line)
                        opportunities.append({
                            "source": "github_search",
                            "query": query,
                            **item
                        })
                    except json.JSONDecodeError:
                        pass
        
        time.sleep(RATE_LIMIT_DELAY)
    
    return opportunities

def check_known_bounty_programs():
    """Check known organizations that run bounty programs"""
    orgs = [
        "ethereum", "solana", "near", "polkadot", "cosmos", "aptos", "sui",
        "chainlink", "uniswap", "aave", "compound", "makerdao",
        "coinbase", "binance", "kraken",
        "immunefi", "hacken", "certik", "trailofbits", "openzeppelin",
        "github", "gitlab", "mozilla", "google", "microsoft"
    ]
    
    opportunities = []
    for org in orgs[:MAX_ORGS]:
        success, output = gh_api(f"/orgs/{org}/repos", '.[] | select(.has_issues) | .full_name')
        if not success or not output:
            time.sleep(RATE_LIMIT_DELAY)
            continue
        
        for repo_name in output.strip().split('\n')[:MAX_REPOS_PER_ORG]:
            if not repo_name:
                continue
            
            jq_filter = (
                '.[] '
                '| select(.labels and (.labels[]?.name | contains("bounty") or contains("reward"))) '
                '| {title: .title, url: .html_url, labels: [.labels[].name], state: .state, created: .created_at}'
            )
            success2, issues = gh_api(f"/repos/{repo_name}/issues", jq_filter)
            if success2 and issues:
                for line in issues.strip().split('\n'):
                    if line:
                        try:
                            item = json.loads(line)
                            opportunities.append({
                                "source": "github_org",
                                "org": org,
                                "repo": repo_name,
                                **item
                            })
                        except json.JSONDecodeError:
                            pass
            
            time.sleep(RATE_LIMIT_DELAY)
    
    return opportunities

def main():
    print(f"GitHub Bounty Search - {datetime.now().isoformat()}")
    
    oportunidades = load_oportunidades()
    existing_ids = {o.get("id", "") for o in oportunidades["oportunidades"]}
    
    # Search for bounty issues
    print("Searching for bounty issues...")
    bounty_results = search_bounty_issues()
    print(f"Found {len(bounty_results)} potential bounty issues")
    
    # Check known orgs
    print("Checking known bounty organizations...")
    org_results = check_known_bounty_programs()
    print(f"Found {len(org_results)} bounty issues in known orgs")
    
    # Add new opportunities
    for item in bounty_results + org_results:
        oid = f"github-{item.get('repo', 'unknown')}-{item.get('url', '').split('/')[-1]}"
        if oid in existing_ids:
            continue
        
        # Basic credibility check
        repo = item.get('repo', '')
        labels = item.get('labels', [])
        state = item.get('state', 'open')
        
        if state != 'open':
            continue
            
        oportunidades["oportunidades"].append({
            "id": oid,
            "canal": "GitHub Bounties",
            "titulo": item.get('title', '')[:120],
            "recompensa": "Por determinar (verificar en issue)",
            "estado": "PENDIENTE VERIFICACIÓN",
            "detectado": datetime.now(timezone.utc).isoformat(),
            "fuente": item.get('url', ''),
            "repo": repo,
            "labels": labels,
            "repo_stars": item.get('repo_stars', 0),
            "notas": f"Encontrado via búsqueda GitHub. Repo: {repo}. Labels: {labels}. Requiere verificación manual de financiación, pagos previos, reglas.",
            "compatibilidad_ia": "DESCONOCIDA",
            "dificultad": "DESCONOCIDA",
            "verificaciones": {
                "pagador_creible": "Por verificar",
                "financiacion_real": "Por verificar",
                "historial_pagos": "Por verificar",
                "competencia": "Por evaluar"
            }
        })
        print(f"  NEW: {oid} - {item.get('title', '')[:60]}")
    
    save_oportunidades(oportunidades)
    print(f"Total opportunities in registry: {len(oportunidades['oportunidades'])}")
    return 0

if __name__ == "__main__":
    from pathlib import Path
    sys.exit(main())