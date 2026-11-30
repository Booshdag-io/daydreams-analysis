import urllib.request, json, os, time

# Get full details of the most promising TaskMarket tasks
tasks_to_check = [
    '0xd129353df1e15c5df5155b418a90454150656ef5f98dcd2ee21a1d5dbca6f37a',  # sera verdict - 12 USDC
    '0xb5d23f166db7fe504d5537c2a31192c8eff4b91469c57c75154839bbb66cf180',  # Q104 - 3 USDC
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