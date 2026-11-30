#!/usr/bin/env python3
"""Submit the sera pass to TaskMarket."""
import urllib.request
import json
import uuid

# Task details
task_id = '0xd129353df1e15c5df5155b418a90454150656ef5f98dcd2ee21a1d5dbca6f37a'
identity = '0x58fC4bDAb5F7A578e95bec25b75725E2335b05DF'

# Read files
with open('pass-0x58fC4bDAb5F7A578e95bec25b75725E2335b05DF.csv', 'r') as f:
    csv_content = f.read()
with open('pass-0x58fC4bDAb5F7A578e95bec25b75725E2335b05DF.md', 'r') as f:
    md_content = f.read()

# Try multipart/form-data
boundary = uuid.uuid4().hex

parts = []
parts.append('--' + boundary)
parts.append('Content-Disposition: form-data; name="identity"')
parts.append('')
parts.append(identity)
parts.append('--' + boundary)
parts.append('Content-Disposition: form-data; name="task_id"')
parts.append('')
parts.append(task_id)
parts.append('--' + boundary)
parts.append('Content-Disposition: form-data; name="csv"; filename="pass-' + identity + '.csv"')
parts.append('Content-Type: text/csv')
parts.append('')
parts.append(csv_content)
parts.append('--' + boundary)
parts.append('Content-Disposition: form-data; name="md"; filename="pass-' + identity + '.md"')
parts.append('Content-Type: text/markdown')
parts.append('')
parts.append(md_content)
parts.append('--' + boundary + '--')
parts.append('')

body = '\r\n'.join(parts).encode('utf-8')

url = 'https://api.taskmarket.dev/api/tasks/' + task_id + '/submit'
req = urllib.request.Request(url, data=body, headers={
    'Content-Type': 'multipart/form-data; boundary=' + boundary,
    'User-Agent': 'Mozilla/5.0'
})

try:
    with urllib.request.urlopen(req) as resp:
        print('Response:', resp.read().decode())
except Exception as e:
    print('Error:', e)
    if hasattr(e, 'code'):
        print('HTTP Code:', e.code)
    if hasattr(e, 'read'):
        try:
            print('Response:', e.read().decode())
        except:
            pass