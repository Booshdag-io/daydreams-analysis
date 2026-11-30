import requests
import urllib.parse
import re

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
url = 'https://www.bing.com/search?q=github+Fluxxa'
r = requests.get(url, headers=headers, timeout=10)
titles = re.findall(r'<h2[^>]*><a[^>]*href="[^"]*"[^>]*>([^<]+)</a>', r.text)
print('Titles:', titles[:5])
links = re.findall(r'<a[^>]*href="(https?://github[^"]*)"', r.text)
print('GitHub links:', links[:5])

# Also try a simpler query
url2 = 'https://www.bing.com/search?q=Fluxxa+AI+agent'
r2 = requests.get(url2, headers=headers, timeout=10)
titles2 = re.findall(r'<h2[^>]*><a[^>]*href="[^"]*"[^>]*>([^<]+)</a>', r2.text)
print('\nFluxxa AI agent titles:', titles2[:5])

# Try to search for "Fluxxa" with quotes
url3 = 'https://www.bing.com/search?q="Fluxxa"+AI'
r3 = requests.get(url3, headers=headers, timeout=10)
titles3 = re.findall(r'<h2[^>]*><a[^>]*href="[^"]*"[^>]*>([^<]+)</a>', r3.text)
print('\n"Fluxxa" AI titles:', titles3[:5])