import base64, json, urllib.request

url = 'https://api.github.com/repos/Fractal-Neurons/pacta/contents/bounties/wave-4/docs-changed-protocols.json'
with urllib.request.urlopen(url) as f:
    data = json.load(f)
content = base64.b64decode(data['content']).decode('utf-8')
d = json.loads(content)

for i, p in enumerate(d['protocols']):
    print(f"[{i}] {p['protocol_slug']} ({p['chain']}) - {len(p['published_doc_records'])} records")
    for r in p['published_doc_records']:
        print(f"    Surface: {r['surface'][:80]}")
