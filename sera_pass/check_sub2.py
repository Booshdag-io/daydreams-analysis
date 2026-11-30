import urllib.request, json
url = 'https://api.taskmarket.dev/api/tasks/0xd129353df1e15c5df5155b418a90454150656ef5f98dcd2ee21a1d5dbca6f37a/submissions?limit=200'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode())
for s in data:
    if '0xb95e' in s["workerAddress"]:
        print("FOUND:", s["referenceCode"], "worker=", s["workerAddress"], "status=", "rejected" if s["rejectedAt"] else "pending", "at=", s["submittedAt"])
        break
else:
    print("Not found in 200 latest submissions")