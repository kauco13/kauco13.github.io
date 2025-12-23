import requests
import time
import json
import uuid
from datetime import datetime

class KalshiArbitrageBot:
    def __init__(self, api_key=None):
        self.base_url = "https://api.elections.kalshi.com/trade-api/v2"
        self.session = requests.Session()
        self.api_key = api_key
        # Note: For execution, you would need to authenticate.
        # This script focuses on detection as per the environment constraints.
        
    def get_all_active_markets(self):
        """
        Fetches all active markets using pagination.
        """
        markets = []
        cursor = None
        limit = 100
        
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Fetching active markets...")
        
        while True:
            params = {"limit": limit}
            if cursor:
                params["cursor"] = cursor
            
            try:
                # We use the elections URL as primary, but code can be adapted for api.kalshi.com
                response = self.session.get(f"{self.base_url}/markets", params=params, timeout=10)
                
                if response.status_code == 429:
                    print("Rate limit reached. Waiting 5 seconds...")
                    time.sleep(5)
                    continue
                    
                if response.status_code != 200:
                    print(f"Error fetching markets: {response.status_code} - {response.text}")
                    break
                
                data = response.json()
                batch = data.get('markets', [])
                markets.extend(batch)
                
                cursor = data.get('cursor')
                if not cursor:
                    break
                
                # Polite delay
                time.sleep(0.2)
                
            except Exception as e:
                print(f"Exception fetching markets: {e}")
                break
                
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Total active markets fetched: {len(markets)}")
        return markets

    def execute_arbitrage(self, opportunity):
        """
        Placeholder for execution logic.
        Requires authenticated session and API keys.
        """
        print(f"!!! EXECUTING ARBITRAGE ON {opportunity['ticker']} !!!")
        # Logic would be:
        # 1. Place Limit Buy Order for Yes @ yes_ask
        # 2. Place Limit Buy Order for No @ no_ask
        # 3. Ensure atomicity or handle partial fills
        
        # Example payload:
        # order_yes = {
        #     "ticker": opportunity['ticker'],
        #     "action": "buy",
        #     "side": "yes",
        #     "count": 1,
        #     "price": int(opportunity['yes_ask'] * 100), # Convert to cents
        #     "client_order_id": str(uuid.uuid4())
        # }
        # requests.post(..., json=order_yes)
        pass

    def find_opportunities(self, target_profit_percent=3.0):
        markets = self.get_all_active_markets()
        opportunities = []
        
        print(f"Scanning {len(markets)} markets for arbitrage (Target: {target_profit_percent}% profit)...")
        
        for market in markets:
            ticker = market.get('ticker')
            
            # Use 'dollars' fields for higher precision
            yes_ask = market.get('yes_ask_dollars')
            no_ask = market.get('no_ask_dollars')
            
            # Fallback to cents if dollars missing
            if yes_ask is None:
                c = market.get('yes_ask')
                yes_ask = c / 100.0 if c is not None else None
            
            if no_ask is None:
                c = market.get('no_ask')
                no_ask = c / 100.0 if c is not None else None

            # Type conversion and validation
            try:
                if yes_ask is None or no_ask is None:
                    continue
                yes_ask = float(yes_ask)
                no_ask = float(no_ask)
            except (ValueError, TypeError):
                continue

            # Need valid asks on both sides to buy
            # 0 usually means no sellers, or if it is valid, it's free money (unlikely)
            if yes_ask <= 0 or no_ask <= 0:
                continue

            # Calculate total cost to buy both sides
            total_cost = yes_ask + no_ask
            
            # We want cost < 1.00
            if total_cost < 1.00:
                profit_percent = ((1.00 - total_cost) / total_cost) * 100
                
                if profit_percent >= target_profit_percent:
                    opp = {
                        "ticker": ticker,
                        "title": market.get('title', 'Unknown'),
                        "yes_ask": yes_ask,
                        "no_ask": no_ask,
                        "total_cost": total_cost,
                        "profit_percent": profit_percent,
                        "timestamp": datetime.now().isoformat()
                    }
                    opportunities.append(opp)
                    
                    print(f"[OPPORTUNITY] {ticker}: Buy Yes @ {yes_ask:.4f}, Buy No @ {no_ask:.4f} "
                          f"| Cost: {total_cost:.4f} | Profit: {profit_percent:.2f}%")
                    
                    # self.execute_arbitrage(opp)

        return opportunities

if __name__ == "__main__":
    bot = KalshiArbitrageBot()
    opportunities = bot.find_opportunities()
    
    if opportunities:
        print(f"\nFound {len(opportunities)} arbitrage opportunities.")
        with open("opportunities.json", "w") as f:
            json.dump(opportunities, f, indent=2)
        print("Saved to opportunities.json")
    else:
        print("\nNo arbitrage opportunities found meeting the criteria.")
