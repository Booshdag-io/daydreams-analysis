#!/usr/bin/env python3
import json
import base64

with open('algora_open.json') as f:
    data = json.load(f)

# Sort by attempts count and show top 20 with lowest attempts
items = data.get('items', [])[:100]
analyzed = []

for item in items:
    repo = item.get('repository_url', '').replace('https://api.github.com/repos/', '')
    num = item.get('number')
    title = item.get('title', '')[:70]
    labels = [l.get('name', '') for l in item.get('labels', [])]
    body = item.get('body', '')
    
    # Extract reward
    reward = '?'
    for l in labels:
        if '$' in l and any(c.isdigit() for c in l):
            reward = l
            break
    
    if reward == '?':
        continue
    
    is_rewarded = '💰 Rewarded' in labels
    
    analyzed.append({
        'repo': repo,
        'num': num,
        'title': title,
        'reward': reward,
        'state': item.get('state'),
        'created': item.get('created_at', '')[:10],
        'rewarded': is_rewarded
    })

# Show all items
for a in analyzed:
    print(f"[{a['repo']}#{a['num']}] {a['title']}")
    print(f"  Reward: {a['reward']} | State: {a['state']} | Created: {a['created']} | Rewarded: {'✅' if a['rewarded'] else '❌'}")
    print()