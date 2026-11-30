#!/usr/bin/env python3
"""
Verifica HHS/simpler-grants-gov#8011 - $500 PaginatedTable component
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

print("=" * 60)
print("VERIFICACIÓN: HHS/simpler-grants-gov#8011 ($500)")
print("=" * 60)

try:
    issue = gh_api("/repos/HHS/simpler-grants-gov/issues/8011")
    print(f"Title: {issue.get('title', '')}")
    print(f"State: {issue.get('state')}")
    print(f"Labels: {[l.get('name') for l in issue.get('labels', [])]}")
    print(f"Assignees: {[a.get('login') for a in issue.get('assignees', [])]}")
    
    print(f"\n--- BODY ---")
    print(issue.get('body', '')[:3000])
    
    # Check comments
    comments = get_all_comments("HHS/simpler-grants-gov", 8011)
    print(f"\n--- COMMENTS ({len(comments)}) ---")
    for c in comments[:20]:
        user = c.get("user", {}).get("login", "")
        cbody = c.get("body", "")
        print(f"  @{user}: {cbody[:400]}")
    
    # Check repo info
    print("\n--- REPO INFO ---")
    repo = gh_api("/repos/HHS/simpler-grants-gov")
    print(f"Description: {repo.get('description', 'N/A')}")
    print(f"Stars: {repo.get('stargazers_count')}")
    print(f"Language: {repo.get('language')}")
    print(f"Pushed: {repo.get('pushed_at')}")
    
    # Check recent merged PRs to see payment pattern
    print("\n--- RECENT MERGED PRS ---")
    prs = gh_api("/repos/HHS/simpler-grants-gov/pulls?state=closed&per_page=15")
    merged = [p for p in prs if p.get("merged_at")]
    for pr in merged[:10]:
        num = pr.get("number")
        title = pr.get("title", "")[:80]
        author = pr.get("user", {}).get("login", "")
        merged_at = pr.get("merged_at")
        print(f"  PR #{num} by @{author} [{merged_at[:10]}]: {title}")
    
    # Check if there are other bounty issues
    print("\n--- OTHER BOUNTY ISSUES ---")
    issues = gh_api("/repos/HHS/simpler-grants-gov/issues?state=open&labels=bounty&per_page=20")
    for i in issues:
        print(f"  #{i.get('number')}: {i.get('title', '')[:80]}")
        body = i.get("body", "")
        import re
        reward = re.search(r'\$([\d,]+)', body)
        if reward:
            print(f"    Reward: ${reward.group(0)}")
    
    # Check for "help wanted" or "good first issue" with rewards
    print("\n--- HELP WANTED / GOOD FIRST ISSUE ---")
    for label in ["help wanted", "good first issue"]:
        try:
            issues = gh_api(f"/repos/HHS/simpler-grants-gov/issues?state=open&labels={urllib.parse.quote(label)}&per_page=10")
            for i in issues:
                body = i.get("body", "")
                reward = re.search(r'\$([\d,]+)', body)
                if reward:
                    print(f"  #{i.get('number')}: {i.get('title', '')[:80]} - ${reward.group(0)}")
        except:
            pass
            
except Exception as e:
    print(f"ERROR: {e}")