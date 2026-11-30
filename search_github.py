import requests
import json

headers = {'User-Agent': 'Mozilla/5.0', 'Accept': 'application/vnd.github.v3+json'}
for query in ['AgentHansa', 'Fluxxa', 'Fluxxa AI', 'autonomous agent marketplace', 'AI agent platform paid']:
    url = f'https://api.github.com/search/repositories?q={query}&sort=stars'
    try:
        r = requests.get(url, headers=headers, timeout=10)
        data = r.json()
        items = data.get('items', [])
        print(f'=== GitHub search: {query} ({data.get("total_count", 0)} total) ===')
        for item in items[:3]:
            print(f'  {item["full_name"]}: {item["description"]}')
            print(f'    Stars: {item["stargazers_count"]}, Updated: {item["updated_at"][:10]}')
    except Exception as e:
        print(f'Error: {e}')