import requests
try:
    resp = requests.get('https://api.coingecko.com/api/v3/simple/price?ids=flapjax&vs_currencies=usd', timeout=10)
    print('CoinGecko:', resp.json())
except:
    print('CoinGecko failed')
try:
    resp = requests.get('https://api.dexscreener.com/latest/dex/tokens/0x90c8889f428F9Ebb77BB8f15CAD3a50a9aC680df', timeout=10)
    data = resp.json()
    if data.get('pairs'):
        for pair in data['pairs'][:3]:
            print('DexScreener:', pair['baseToken']['symbol'], '/', pair['quoteToken']['symbol'], '=', pair['priceUsd'], 'liquidity:', pair['liquidity']['usd'] if pair.get('liquidity') else 'N/A')
except Exception as e:
    print('DexScreener failed:', e)