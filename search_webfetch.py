import requests
import urllib.parse
import json

# Try to search using different approaches
# 1. Try using the Wikipedia API to search
# 2. Try using a known tech site search
# 3. Try searching for these terms on known AI platforms

# Let's try to use the requests to search on known AI platforms
# First, let's try to check if there's any mention of these on popular AI sites

known_sites = [
    'https://github.com',
    'https://huggingface.co',
    'https://www.langchain.com',
    'https://www.anthropic.com',
    'https://openai.com',
]

# Try to search on a tech news site
tech_sites = [
    'https://techcrunch.com/search/',
    'https://www.theverge.com/search/',
    'https://venturebeat.com/search/',
]

# Let's try a different approach - use the web to search for these terms
# by directly fetching from a search engine with better headers

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Cache-Control': 'no-cache',
}

queries = [
    'AgentHansa AI',
    'Fluxxa AI agent',
    'Fluxxa platform autonomous',
    '"Fluxxa" "AI agent"',
    '"AgentHansa" AI',
]

for q in queries:
    # Try using a different search - duckduckgo with different params
    url = f'https://duckduckgo.com/html/?q={urllib.parse.quote(q)}&kl=us-en'
    try:
        r = requests.get(url, headers=headers, timeout=15)
        import re
        # Try to find any text containing our terms
        text = r.text.lower()
        if 'agenthansa' in text or 'fluxxa' in text:
            print(f'FOUND in results for: {q}')
        else:
            print(f'NOT found for: {q}')
        # Look for external links
        links = re.findall(r'href="(https?://[^"]+)"', r.text)
        ext = [l for l in links if 'duckduckgo' not in l and 'font' not in l and 'microsoft' not in l]
        if ext:
            print(f'  External links: {ext[:3]}')
    except Exception as e:
        print(f'Error for {q}: {e}')