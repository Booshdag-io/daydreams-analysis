#!/usr/bin/env python3
"""Busca bounties Algora frescos (creados en ultimas 72h) con pocos intentos.
Filtra: repos con descripcion real, issues con label 💎 Bounty o comentario algora bot.
"""
import urllib.request
import urllib.parse
import json
import time

GH_TOKEN = None
import subprocess
try:
    GH_TOKEN = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
except Exception:
    pass


def gh_api(url, params=None):
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "bounty-hunter",
    })
    if GH_TOKEN:
        req.add_header("Authorization", f"Bearer {GH_TOKEN}")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        return {"error": str(e)}


def main():
    # 1. Buscar issues con comentario algora bounty de las ultimas 48h
    # El bot comenta "## 💎 $X bounty" cuando se fija un bounty.
    # Buscamos via search API (busca en comentarios tambien)
    results = []
    queries = [
        'type:issue created:>=2026-11-27 "💎 $"',
    ]
    for q in queries:
        data = gh_api("https://api.github.com/search/issues", {"q": q, "sort": "created", "order": "desc", "per_page": 50})
        if "error" in data:
            print(f"SEARCH ERROR: {data['error']}")
            continue
        print(f"Total: {data.get('total_count')}")
        for item in data.get("items", []):
            repo_url = item["repository_url"].replace("https://api.github.com/repos/", "")
            results.append({
                "repo": repo_url,
                "num": item["number"],
                "title": item["title"][:100],
                "created": item["created_at"],
                "state": item["state"],
                "comments": item.get("comments", 0),
                "labels": [l["name"] for l in item.get("labels", [])],
                "is_pr": "pull_request" in item,
            })
    with open("fresh_bounties.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    # Mostrar resumen
    for r in results:
        kind = "PR" if r["is_pr"] else "ISSUE"
        print(f"[{kind}] {r['repo']}#{r['num']} | {r['title']} | creado {r['created']} | comentarios {r['comments']} | labels {r['labels']}")


if __name__ == "__main__":
    main()
