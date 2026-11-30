import json, io, sys
sys.stdout.reconfigure(encoding="utf-8")
p = r"C:\Users\dyate\.local\share\opencode\tool-output\tool_228de466c0014X7H6S9h69K1c8"
raw = open(p, encoding="utf-8").read()
i = raw.find('{"cases"')
data = json.loads(raw[i:])
print(f"total cases: {len(data['cases'])}")
for c in data["cases"]:
    r = c.get("reward", {})
    print(json.dumps({
        "id": c.get("id"),
        "file": c.get("file"),
        "tier": c.get("tier"),
        "main_sats": r.get("amount_sats"),
        "followup_sats": r.get("followup_sats"),
        "pledged": r.get("pledged"),
        "leads": c.get("lead_count"),
        "confirmed": c.get("confirmed_count"),
        "claimant": c.get("claimant"),
        "kinds": ",".join(c.get("allowed_kinds", [])),
    }, ensure_ascii=False))
