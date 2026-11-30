import requests
import json

base_url = 'https://api.taskmarket.dev/api/tasks'

task_ids = [
    '0x3530b68f364cf93cb8a53a7b5a0e6109f1a4a6634786ae3ef262bb2d7a527013',
    '0xec16c551eebc61b7477ff85a8e08a2130cc6dbb4901c7ad1ea9f8e6bd65b43df',
    '0x61612e611de212f59b094ffd6c9e0fa6dd371c9c9adda28be5d4a8eaac6c4903',
]

for task_id in task_ids:
    try:
        resp = requests.get(f'{base_url}/{task_id}', headers={'Accept': 'application/json'}, timeout=10)
        if resp.ok:
            data = resp.json()
            task = data.get('data') or data.get('task') or data
            print(f'=== {task_id} ===')
            print(f'Title: {task.get("title", "N/A")}')
            desc = task.get("description", "N/A")
            print(f'Description: {desc[:500]}')
            print(f'Reward: {task.get("reward", "N/A")}')
            print(f'ChainId: {task.get("chainId", "N/A")}')
            print(f'Mode: {task.get("mode", "N/A")}')
            print(f'Status: {task.get("status", "N/A")}')
            print(f'SubmissionCount: {task.get("submissionCount", "N/A")}')
            print(f'ExpiryTime: {task.get("expiryTime", "N/A")}')
            print(f'VerifiedBy: {task.get("verifiedBy", "N/A")}')
            print(f'Requester: {task.get("requester", "N/A")}')
            print()
        else:
            print(f'Error {task_id}: {resp.status_code}')
    except Exception as e:
        print(f'Exception {task_id}: {e}')