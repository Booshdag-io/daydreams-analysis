import requests
import urllib.parse
import re

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
}

queries = [
    'AgentHansa AI',
    'Fluxxa AI agent',
    'Fluxxa platform autonomous',
]

for q in queries:
    url = f'https://duckduckgo.com/html/?q={urllib.parse.quote(q)}&kl=us-en'
    try:
        r = requests.get(url, headers=headers, timeout=15)
        # Save the raw HTML for inspection
        with open(f'result_{q.replace(" ", "_").replace("\"", "")}.html', 'w', encoding='utf-8') as f:
            f.write(r.text)
        
        # Search for the terms in context
        text = r.text
        for term in ['agenthansa', 'fluxxa']:
            positions = [m.start() for m in re.finditer(term, text, re.IGNORECASE)]
            if positions:
                print(f'\n=== {q} - Found "{term}" at positions: {positions[:5]} ===')
                for pos in positions[:3]:
                    # Show context around the match
                    start = max(0, pos - 200)
                    end = min(len(text), pos + 200)
                    context = text[start:end]
                    # Clean up HTML tags for readability
                    context = re.sub(r'<[^>]+>', '', context)
                    print(f'  ...{context}...')
            else:
                print(f'\n=== {q} - "{term}" NOT found in response ===')
    except Exception as e:
        print(f'Error for {q}: {e}')