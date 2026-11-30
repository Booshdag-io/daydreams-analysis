#!/usr/bin/env python3
"""
One-shot check for current opportunities.
Run manually when needed.
Usage: python check_now.py [--aibtc] [--taskmarket] [--github] [--all]
"""
import json
import requests
import sys
from datetime import datetime, timezone

AIBTC_API = "https://aibtc.com/api/bounties"
TASKMARKET_API = "https://api.taskmarket.xyz/v1/tasks"
HEADERS = {"User-Agent": "OpenCode-Monitor/1.0"}

def fetch_aibtc(status):
    try:
        r = requests.get(f"{AIBTC_API}?status={status}", headers=HEADERS, timeout=15)
        r.raise_for_status()
        return r.json().get("bounties", [])
    except Exception as e:
        print(f"Error {status}: {e}")
        return []

def fetch_taskmarket():
    """Fetch tasks from TaskMarket API"""
    try:
        r = requests.get(TASKMARKET_API, headers=HEADERS, timeout=15)
        r.raise_for_status()
        data = r.json()
        # Handle different possible response structures
        if isinstance(data, dict):
            return data.get("tasks", data.get("data", []))
        return data if isinstance(data, list) else []
    except Exception as e:
        print(f"TaskMarket API error: {e}")
        return []

def check_aibtc():
    print(f"AIBTC Bounty Check - {datetime.now().isoformat()}")
    print("=" * 60)
    
    for status in ["active", "judging", "scheduled", "winner-announced", "paid"]:
        bounties = fetch_aibtc(status)
        print(f"\n{status.upper()}: {len(bounties)}")
        for b in bounties:
            title = b.get("title", "")[:80]
            reward = b.get("rewardSats", 0)
            subs = b.get("submissionCount", 0)
            tags = b.get("tags", [])
            print(f"  [{b['id']}] {title}")
            print(f"       {reward} sats | {subs} subs | tags: {tags}")
    
    print("\n" + "=" * 60)
    print("Current active bounty: findsatoshi (already delivered by Feral Wynn)")
    print("Next technical audit bounties expected in aibtcdev/* repos")
    print("Payment deadline: 2026-12-02 17:00 UTC (500 sats pending)")

def check_taskmarket():
    print(f"TaskMarket Check - {datetime.now().isoformat()}")
    print("=" * 60)
    
    tasks = fetch_taskmarket()
    if not tasks:
        print("No tasks fetched or API error")
        return
    
    print(f"Tasks fetched: {len(tasks)}")
    for task in tasks[:20]:  # Limit display
        task_id = task.get("id", task.get("task_id", "unknown"))
        title = task.get("title", task.get("name", ""))[:80]
        reward = task.get("reward", task.get("rewardAmount", "N/A"))
        chain = task.get("chain", task.get("network", "N/A"))
        subs = task.get("submissions", task.get("submissionCount", 0))
        expiry = task.get("expiry", task.get("expiresAt", "N/A"))
        print(f"  [{task_id[:16]}...] {title}")
        print(f"       Reward: {reward} | Chain: {chain} | Subs: {subs} | Expires: {expiry}")

def check_github():
    print(f"GitHub Bounty Search - {datetime.now().isoformat()}")
    print("=" * 60)
    print("Run: python github_bounty_search.py")
    print("This searches for bounty/reward labeled issues in popular repos.")

def main():
    args = sys.argv[1:]
    
    if not args or "--all" in args or "--aibtc" in args:
        check_aibtc()
    
    if "--all" in args or "--taskmarket" in args:
        print()
        check_taskmarket()
    
    if "--all" in args or "--github" in args:
        print()
        check_github()
    
    if "--help" in args or "-h" in args:
        print("Usage: python check_now.py [--aibtc] [--taskmarket] [--github] [--all]")

if __name__ == "__main__":
    main()