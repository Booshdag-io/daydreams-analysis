#!/usr/bin/env python3
"""Intenta acceder a Algora via web para verificar bounties."""
import urllib.request, re

# Algora web pages for each bounty
urls = [
    "https://algora.io/paraloom-labs/paraloom-core/issues/1447",
    "https://algora.io/paraloom-labs/paraloom-core/issues/1363",
    "https://algora.io/paraloom-labs/paraloom-core/issues/1356",
    "https://algora.io/bounties?status=open&q=paraloom",
]

for url in urls:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 bounty-scout"})
        html = urllib.request.urlopen(req, timeout=15).read().decode()
        # Look for amount patterns
        amounts = re.findall(r'\$[\d,]+(?:\.\d+)?', html)
        status_match = re.search(r'(OPEN|CLOSED|CLAIMED|PENDING|ESCROW)', html, re.I)
        print(f"\n{url}")
        print(f"  Amounts found: {amounts[:10]}")
        print(f"  Status match: {status_match.group(1) if status_match else 'none'}")
        # Check for "Funded" or "Escrow" indicators
        if 'funded' in html.lower() or 'escrow' in html.lower():
            print(f"  >>> FUNDED/ESCROW indicator found!")
        if 'claim' in html.lower() and 'button' in html.lower():
            print(f"  >>> CLAIM BUTTON likely present")
    except Exception as e:
        print(f"\n{url} ERROR: {e}")