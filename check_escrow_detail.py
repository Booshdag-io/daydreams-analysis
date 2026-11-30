#!/usr/bin/env python3
"""
Verifica detalles de escrow para IES-BoilerRoom issues.
Busca:
1. Comentario anterior con /claim o polar.sh/claim
2. Verifica el wallet address en payout
3. Busca en Algora/Polar si el bounty está realmente financiado
"""

import urllib.request
import subprocess
import json
import re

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
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode())

def get_all_comments(repo, issue_num):
    """Obtener TODOS los comentarios paginados"""
    all_comments = []
    page = 1
    while True:
        try:
            comments = gh_api(f"/repos/{repo}/issues/{issue_num}/comments?per_page=100&page={page}")
            if not comments:
                break
            all_comments.extend(comments)
            page += 1
            if page > 10:  # Safety limit
                break
        except:
            break
    return all_comments

print("=== ANÁLISIS DETALLADO: IES-BoilerRoom/grpc-http2-hpack-framing#2 ===")
print("(Bounty $350 USDC)")

# Get all comments in reverse chronological order to find bounty creator
comments = get_all_comments("IES-BoilerRoom/grpc-http2-hpack-framing", 2)
print(f"\nTotal comentarios: {len(comments)}")

# Find the bounty creator/creator comment
print("\n--- COMENTARIOS RECIENTES ---")
for c in reversed(comments[:15]):
    user = c.get("user", {}).get("login", "")
    body = c.get("body", "")
    created_at = c.get("created_at", "")[:19]
    
    # Extract wallet address if present
    wallet_match = re.search(r'0x[a-fA-F0-9]{40}', body)
    wallet = wallet_match.group(0) if wallet_match else "N/A"
    
    # Look for polar.sh links
    polar_links = re.findall(r'https?://polar\.sh[^\s]*', body)
    
    print(f"\n[{created_at}] @{user}:")
    print(f"  Wallet en payout: {wallet}")
    print(f"  Polar links: {len(polar_links)}")
    for link in polar_links[:3]:
        print(f"    {link}")
    if not polar_links:
        print(f"  Body preview: {body[:200]}...")
    
    if "algora" in body.lower() or "polar" in body.lower() or "claim" in body.lower():
        print("  >>> POSIBLE ESCROW BOT/INSTRUCCIONES DE CLAIM")

# Get issue #2 body full
print("\n\n=== BODY COMPLETO DEL ISSUE #2 ===")
issue = gh_api("/repos/IES-BoilerRoom/grpc-http2-hpack-framing/issues/2")
print(f"Body:\n{issue.get('body', '')}")

# Get issue timeline/events
print("\n\n=== TIMELINE DEL ISSUE #2 ===")
try:
    events = gh_api("/repos/IES-BoilerRoom/grpc-http2-hpack-framing/issues/2/events")
    for e in events[:15]:
        event_type = e.get("event", "")
        actor = e.get("actor", {}).get("login", "N/A")
        created = e.get("created_at", "")[:19]
        print(f"[{created}] {event_type} by @{actor}")
except Exception as ex:
    print(f"Error en timeline: {ex}")

# Now check if there's a PR linked
print("\n\n=== PULL REQUESTS RELACIONADOS ===")
try:
    # Search for PRs in repo with "hpack" or related
    prs = gh_api("/repos/IES-BoilerRoom/grpc-http2-hpack-framing/pulls?state=open&per_page=20")
    for pr in prs[:10]:
        pr_num = pr.get("number")
        pr_title = pr.get("title", "")[:100]
        print(f"  PR #{pr_num}: {pr_title}")
        # Check if bounty-related
        pr_body = pr.get("body", "")[:300] if pr.get("body") else ""
        if "bounty" in pr_body.lower() or "claim" in pr_body.lower():
            print(f"    >> Bounty-related: {pr_body}")
except Exception as ex:
    print(f"Error: {ex}")

# Check issue #1 for comparison
print("\n\n=== ISSUE #1 (comprobación cruzada) ===")
issue1 = gh_api("/repos/IES-BoilerRoom/grpc-http2-hpack-framing/issues/1")
print(f"Title: {issue1.get('title')}")
comments1 = get_all_comments("IES-BoilerRoom/grpc-http2-hpack-framing", 1)
print(f"Comentarios: {len(comments1)}")
for c in comments1[:8]:
    user = c.get("user", {}).get("login", "")
    body = c.get("body", "")[:200]
    print(f"  @{user}: {body}...")

# Now let's try to access the polar.sh link if it exists
print("\n\n=== BÚSQUEDA DE ENLACES ALGORGA/POLAR ===")
# Look for any comment with a claim link
for c in comments:
    body = c.get("body", "")
    if "polar.sh" in body.lower():
        print(f"\n>>> ENCONTRADO POLAR EN COMENTARIO:")
        print(f"Usuario: {c.get('user', {}).get('login')}")
        print(f"Body: {body[:500]}")
        break

# Check if there are any Algora comments
for c in comments:
    body = c.get("body", "")
    if "console.algora.io" in body:
        print(f"\n>>> ENCONTRADO ALGORGA EN COMENTARIO:")
        print(f"Usuario: {c.get('user', {}).get('login')}")
        print(f"Body: {body[:500]}")
        break