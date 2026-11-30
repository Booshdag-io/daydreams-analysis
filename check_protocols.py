import base64, json, urllib.request

url = 'https://api.github.com/repos/Fractal-Neurons/pacta/contents/bounties/wave-4/docs-changed-protocols.json'
with urllib.request.urlopen(url) as f:
    data = json.load(f)
content = base64.b64decode(data['content']).decode('utf-8')
data = json.loads(content)

protocols = data['protocols']

print(f"Total protocols: {data['count']}")
print(f"Records: {data['records_count']}")
print()

# Print all protocols with their record details
for p in protocols:
    print(f"Protocol: {p['protocol_slug']} ({p['chain']})")
    for r in p['published_doc_records']:
        print(f"  Surface: {r['surface']}")
        print(f"  Target: {r['target_label']}")
        print(f"  Prior ref: {r['retained_documented_reference']}")
        print(f"  Pacta page: {p['pacta_page_url']}")
    print()