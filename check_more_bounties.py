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
print("CHECKING ALGORVA BOUNTIES FROM SEARCH RESULTS")
print("=" * 80)

# Get the full search results
try:
    with open('algora_open.json', 'r') as f:
        data = json.load(f)
    
    items = data.get('items', [])[:150]
    
    print(f"\nAnalyzing {len(items)} issues from search...")
    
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
        
        # Check for Algora bot
        bot_present = any(c.get("user", {}).get("login") == "algora-pbc[bot]" for c in comments)
        
        # Show only promising ones
        if bot_present and attempts <= 5 and not is_rewarded:
            print(f"\n*** POTENCIALMENTE VIABLE [{repo_name}#{issue_num}] ***")
            print(f"  Title: {title}")
            print(f"  Reward: {reward} | State: {state} | Attempts: {attempts}")
            print(f"  Created: {created}")
            print(f"  Algora bot: ✅ | Rewarded: {'✅' if is_rewarded else '❌'}")
        
except Exception as e:
    print(f"Error: {e}")

# Also check for issues without bounty labels that might still be payed
print("\n" + "=" * 80)
print("CHECKING OTHER REPOS WITH DOCUMENTATION NEEDS")
print("=" * 80)

other_repos = [
    # AI/ML documentation repos
    {"repo": "microsoft/semantic-kernel", "issue": None, "search": "bounty documentation"},
    {"repo": "google-ai/generative-ai", "issue": None, "search": "bounty docs"},
    {"repo": "nomic-io/gpt4all", "issue": None, "search": "bounty docs"},
    {"repo": "berkeley-nest/nano", "issue": None, "search": "bounty tutorial"},
]

# Let's also search for issues mentioning bounties in recent repos
print("\nSearching for bounty labels in documentation-focused repos...")

doc_repos = [
    "microsoft/semantic-kernel",
    "openai/openai-cookbook", 
    "googlecolab/notebooks",
    "microsoft/ML-For-Beginners",
    "google/exposure-notetaking-android",
]

for repo in doc_repos:
    try:
        issues = gh_api(f"/repos/{repo}/issues?labels=bounty&state=open&per_page=5")
        if issues:
            for issue in issues[:3]:
                num = issue.get("number")
                title = issue.get("title", "")[:60]
                labels = [l.get("name", "") for l in issue.get("labels", [])]
                
                # Find reward
                reward = next((l for l in labels if "$" in l), "?")
                
                comments = get_comments(repo, num)
                attempts = len([c for c in comments if "/attempt" in c.get("body", "").lower()])
                
                bot_present = any(c.get("user", {}).get("login") == "algora-pbc[bot]" for c in comments)
                
                print(f"\n[{repo}#{num}] {title}")
                print(f"  Reward: {reward} | Attempts: {attempts} | Algora: {'✅' if bot_present else '❌'}")
    except Exception as e:
        pass