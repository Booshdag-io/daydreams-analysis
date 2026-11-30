import urllib.request
import json
from datetime import datetime, timezone

print('=== VERIFICACION DE INVESTIGATORS ===')
print('Current time: ' + datetime.now(timezone.utc).isoformat())
print()

# Check my investigator status
try:
    req = urllib.request.Request(
        'https://findsatoshi.work/api/investigators',
        headers={'User-Agent': 'Mozilla/5.0'}
    )
    body = urllib.request.urlopen(req, timeout=30).read().decode()
    data = json.loads(body)
    
    print('Raw data:')
    print(json.dumps(data, indent=2))
except Exception as e:
    import traceback
    print('Error fetching investigators: ' + str(e))
    traceback.print_exc()