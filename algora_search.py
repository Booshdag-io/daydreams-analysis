#!/usr/bin/env python3
"""Busca issues con bounty financiado via Algora (escrow real) en GitHub."""
import urllib.request, urllib.parse, json, re, time

def gh_search(q, per_page=30, page=1):
    url = "https://api.github.com/search/issues?" + urllib.parse.urlencode({
        "q": q, "per_page": per_page, "page": page, "sort": "created", "order": "desc"})
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "bounty-scout"})
    # gh CLI tiene auth: usa token del entorno si existe
    try:
        import subprocess
        tok = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10).stdout.strip()
        if tok:
            req.add_header("Authorization", f"Bearer {tok}")
    except Exception:
        pass
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

def reward_from_text(text):
    if not text: return None
    m = re.search(r"\$\s?([\d,]+(?:\.\d+)?)", text)
    return m.group(1) if m else None

def main():
    queries = [
        'label:"\U0001F48E bountied" state:open',
        '"algora" "bounty" in:title state:open',
    ]
    seen = {}
    for q in queries:
        try:
            data = gh_search(q)
        except Exception as e:
            print(f"QUERY '{q}' ERROR: {e}")
            continue
        items = data.get("items", [])
        print(f"=== {q} -> {data.get('total_count')} total (mostrando {len(items)}) ===")
        for it in items:
            url = it.get("html_url", "")
            repo = it.get("repository_url", "").replace("https://api.github.com/repos/", "")
            title = (it.get("title") or "")[:100]
            body = (it.get("body") or "")[:600]
            reward = reward_from_text(title) or reward_from_text(body)
            key = url
            if key in seen: continue
            seen[key] = True
            comments = it.get("comments", 0)
            created = it.get("created_at", "")
            print(f"- [{reward or '?'}$] {repo}#{it.get('number')} | comments={comments} | {created[:10]}")
            print(f"  {title}")
            print(f"  {url}")
        time.sleep(2)

if __name__ == "__main__":
    main()
