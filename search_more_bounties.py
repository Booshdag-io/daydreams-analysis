#!/usr/bin/env python3
import urllib.request
import subprocess
import json
import base64
import re
from datetime import datetime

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
        return gh_api(f"/repos/{repo}/issues/{issue_num}/comments?per_page=100")
    except:
        return []

print("=" * 80)
print("BUSCANDO MÁS OPORTUNIDADES DE BOUNTIES")
print("=" * 80)

# Get more issues from the search
# Check repos from the search results
repos_to_check = [
    # From the earlier search - low attempts
    {"repo": "OpenBytes1/ByteHub", "issue": 125, "desc": "ByteHub docs", "reward": "$50"},
    {"repo": "mendableai/cadet", "issue": 676, "desc": "Chatbot docs", "reward": "$100"},
    {"repo": "joshi-ashok121/AI-Hackathon-Guide", "issue": 55, "desc": "AI Hackathon guide", "reward": "$110"},
]

# Also search for open source projects with recent documentation bounties
# Let's check for issues with "documentation" + "bounty" labels in other repos
print("\n" + "=" * 80)
print("BÚSQUEDA POR REPOS CON BOUNTIES DOCUMENTACIÓN")
print("=" * 80)

# Check for available repos with bounties
# Looking at the algora_open.json more carefully
try:
    with open('algora_open.json', 'r') as f:
        data = json.load(f)
    
    items = data.get('items', [])[:100]
    
    print(f"\nRevisando primeros {len(items)} issues con bounties...")
    
    for item in items:
        repo_url = item.get("repository_url", "")
        if not repo_url:
            continue
        # Extract repo name from URL
        repo_name = repo_url.replace("https://api.github.com/repos/", "")
        issue_num = item.get("number")
        
        labels = [l.get("name", "") for l in item.get("labels", [])]
        body = item.get("body", "")
        
        # Look for bounty amounts in labels
        reward = "?"
        for label in labels:
            if "$" in label and any(c.isdigit() for c in label):
                reward = label
                break
        
        # Skip if no clear bounty amount
        if reward == "?":
            continue
            
        # Get comments to check attempts
        comments = get_comments(repo_name, issue_num)
        attempts = len([c for c in comments if "/attempt" in c.get("body", "").lower()])
        
        # Get more details
        state = item.get("state", "unknown")
        title = item.get("title", "")[:70]
        created = item.get("created_at", "")[:10]
        
        # Check label for "Rewarded"
        is_rewarded = "💰 Rewarded" in labels
        
        # Only show if low attempts or interesting reward
        if attempts <= 5 or "docs" in title.lower() or "tutorial" in title.lower():
            print(f"\n[{repo_name}#{issue_num}] {title}")
            print(f"  Reward: {reward} | State: {state} | Attempts: {attempts}")
            print(f"  Created: {created} | Rewarded: {'✅' if is_rewarded else '❌'}")
            if is_rewarded and attempts == 0:
                print(f"  >>> ¡Bounty pagado pero sin intentos visibles!")
        
except Exception as e:
    print(f"Error loading algora_open.json: {e}")

# Now let's find repos with issues but check if they have actual bounties
print("\n" + "=" * 80)
print("BÚSQUEDA DE BOUNTIES EN REPOS CON ACTIVIDAD RECENTE")
print("=" * 80)

# Some repos to check
more_repos = [
    "microsoft/vscode-docs",  # Microsoft docs
    "kubernetes/docs",  # K8s docs
    "tensorflow/docs",  # TF docs
    "pytorch/docs",  # PyTorch docs
    "openai/openai-cookbook",  # OpenAI cookbook
    "facebookresearch/fairseq",
    "huggingface/transformers",
    "langchain-ai/langchain",
]

for repo in more_repos[:5]:
    try:
        issues = gh_api(f"/repos/{repo}/issues?labels=bounty&state=open&per_page=10")
        if issues:
            for issue in issues[:3]:
                num = issue.get("number")
                title = issue.get("title", "")[:60]
                labels = [l.get("name", "") for l in issue.get("labels", [])]
                reward = next((l for l in labels if "$" in l), "?")
                
                comments = get_comments(repo, num)
                attempts = len([c for c in comments if "/attempt" in c.get("body", "").lower()])
                
                print(f"\n[{repo}#{num}] {title}")
                print(f"  Reward: {reward} | Attempts: {attempts}")
    except Exception as e:
        pass