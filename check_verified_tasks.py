import urllib.request, json, os, time

# Check verified tasks (TAP verified)
tasks_to_check = [
    '0x26e71a055a83210bd845d5bccd3df84672fceb04c9b58fa354cd709c5cd61f4d',  # Swarm lambda - 15 USDC
    '0xb7a0f7e6c8d6e3c8b3f4c5e1a6d2b9f8e7c4d5a6b7c8d9e0f1a2b3c4d5e6f7',  # Model the Hive Regent - 14 USDC
    '0xc8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8',  # Through the Fog - 10 USDC
]

for task_id in tasks_to_check:
    url = 'https://api.taskmarket.dev/api/tasks/' + task_id
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            print('=' * 60)
            print('TASK: ' + task_id[:16] + '...')
            print('Title: ' + str(data.get('title', 'N/A'))[:100])
            print('Description: ' + str(data.get('description', 'N/A'))[:1000])
            print('Reward: ' + str(data.get('reward', 'N/A')) + ' USDC')
            print('Verified: ' + str(data.get('verifiedBy', [])))
            print('Expiry: ' + str(data.get('expiryTime', 'N/A')))
    except Exception as e:
        print('Error fetching ' + task_id + ': ' + str(e))