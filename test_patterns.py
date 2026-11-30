import re

patterns = [
    r'\bgit\s+push\b.*\s--force\b',
    r'\bgit\s+push\b.*\s-f\b',
    r'\bgit\s+push\b.*--force-with-lease\b',
    r'\bgit\s+push\b\s+-f\b',
]

tests = ['git push --force', 'git push -f', 'git push --force-with-lease', 'git push origin main --force', 'git push origin main -f']

for p in patterns:
    compiled = re.compile(p)
    print('Pattern: ' + p)
    for t in tests:
        m = compiled.search(t)
        print('  ' + t + ': ' + ('MATCH' if m else 'NO MATCH'))