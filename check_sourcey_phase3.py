#!/usr/bin/env python3
"""
Fase 3: sourcey/agent-ready-services - VERIFICACION DE PAGO + SCHEMA
- Issue #182 completo (body + 6 comentarios) = evidencia de pago Polar
- CONTRIBUTING.md, AGENTS.md, README.md, DATA-LICENSE.md = reglas
- entities/po/polar.yaml = formato del entregable
- Estructura entities/ = donde va cada archivo
"""

import urllib.request
import subprocess
import json
import base64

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
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

def get_file(path, ref="main"):
    c = gh_api(f"/repos/sourcey/agent-ready-services/contents/{path}?ref={ref}")
    if c.get("content"):
        return base64.b64decode(c["content"]).decode()
    return None

print("=" * 60)
print("1. ISSUE #182 (Polar) - BODY + COMENTARIOS (evidencia pago)")
print("=" * 60)
try:
    issue = gh_api("/repos/sourcey/agent-ready-services/issues/182")
    print(f"Title: {issue.get('title')}")
    print(f"Labels: {[l.get('name') for l in issue.get('labels', [])]}")
    print(f"State: {issue.get('state')}")
    print(f"\n--- BODY ---\n{issue.get('body', '')[:2500]}")
except Exception as e:
    print(f"Error: {e}")

try:
    comments = gh_api("/repos/sourcey/agent-ready-services/issues/182/comments?per_page=50")
    print(f"\n--- COMENTARIOS ISSUE #182 ({len(comments)}) ---")
    for c in comments:
        user = c.get("user", {}).get("login", "")
        cbody = c.get("body", "")
        print(f"\n  @{user} ({c.get('created_at', '')[:10]}):")
        print(f"    {cbody[:700]}")
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("2. ENTREGABLE PAGADO: entities/po/polar.yaml")
print("=" * 60)
try:
    print(get_file("entities/po/polar.yaml"))
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("3. ESTRUCTURA entities/ (dos niveles)")
print("=" * 60)
try:
    cats = gh_api("/repos/sourcey/agent-ready-services/contents/entities?ref=main")
    for cat in cats:
        if cat.get("type") == "dir":
            print(f"\n  DIR: {cat.get('name')}")
            try:
                files = gh_api(f"/repos/sourcey/agent-ready-services/contents/entities/{cat.get('name')}?ref=main")
                for f in files[:12]:
                    print(f"    {f.get('name')}")
                if len(files) > 12:
                    print(f"    ... y {len(files)-12} más")
            except Exception as e2:
                print(f"    err: {e2}")
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("4. CONTRIBUTING.md")
print("=" * 60)
try:
    print(get_file("CONTRIBUTING.md")[:6000])
except Exception as e:
    print(f"Error: {e}")

print()
print("=" * 60)
print("5. AGENTS.md (reglas para agentes)")
print("=" * 60)
try:
    print(get_file("AGENTS.md")[:6000])
except Exception as e:
    print(f"Error: {e}")
