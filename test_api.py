import requests
import json

base_url = "https://api.elections.kalshi.com/trade-api/v2"

print("Fetching markets to inspect detailed keys...")
try:
    response = requests.get(f"{base_url}/markets", params={"limit": 1})
    if response.status_code == 200:
        data = response.json()
        markets = data.get('markets', [])
        if markets:
            market = markets[0]
            # Check if there are price related keys
            price_keys = [k for k in market.keys() if 'price' in k or 'bid' in k or 'ask' in k or 'yes' in k or 'no' in k]
            print(f"Price related keys: {price_keys}")
            
            # Print full market object to see if we missed anything useful
            # print(f"Market dump: {json.dumps(market, indent=2)}") 
            
            # Just print the price keys values
            for k in price_keys:
                print(f"{k}: {market.get(k)}")
    else:
        print(f"Error: {response.status_code}")
except Exception as e:
    print(e)
