import urllib.request
import json
from datetime import datetime, timezone

print('=== VERIFICACION DE CASOS ABIERTOS ===')
print(f'Current time: {datetime.now(timezone.utc).isoformat()}')
print()

# Check open cases - full output
try:
    req = urllib.request.Request(
        'https://findsatoshi.work/api/cases',
        headers={'User-Agent': 'Mozilla/5.0'}
    )
    body = urllib.request.urlopen(req, timeout=30).read().decode()
    data = json.loads(body)
    
    # Handle if it's a dict with 'cases' key or a list
    if isinstance(data, dict):
        cases = data.get('cases', data)
    else:
        cases = data
    
    for case in cases:
        rid = case['id']
        title = case['title']
        rew = case.get('reward', {})
        amt = rew.get('amount_sats', 0)
        ple = rew.get('pledged', False)
        tname = case.get('tier_name', '')
        st = case.get('status', '')
        lc = case.get('lead_count', 0)
        confc = case.get('confirmed_count', 0)
        
        pledge_str = "pledged" if ple else "no pledge"
        
        print('Case: ' + str(rid))
        print('  Title: ' + str(title))
        print('  Reward: ' + str(amt) + ' sats (' + pledge_str + ')')
        print('  Tier: ' + str(tname))
        print('  Status: ' + str(st))
        print('  Leads: ' + str(lc) + ', Confirmed: ' + str(confc))
        print()
except Exception as e:
    import traceback
    print('Error fetching cases:', e)
    traceback.print_exc()