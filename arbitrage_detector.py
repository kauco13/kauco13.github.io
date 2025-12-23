import requests
import time
import getpass
import json
import os

BASE_URL = "https://trading-api.kalshi.com/trade-api/v2"

class KalshiClient:
    def __init__(self, email=None, password=None, mock=False):
        self.token = None
        self.member_id = None
        self.mock = mock
        if not mock and email and password:
            self.login(email, password)

    def login(self, email, password):
        if self.mock:
            self.token = "mock_token"
            self.member_id = "mock_member"
            print("Mock login successful.")
            return

        url = f"{BASE_URL}/login"
        payload = {"email": email, "password": password}
        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            self.token = data.get("token")
            self.member_id = data.get("member_id")
            print("Logged in successfully.")
        except requests.exceptions.RequestException as e:
            print(f"Login failed: {e}")
            raise

    def get_markets(self):
        if self.mock:
            return self._get_mock_markets()

        url = f"{BASE_URL}/markets"
        headers = {"Authorization": f"Bearer {self.token}"}
        params = {"limit": 100, "status": "active"} 
        
        try:
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get("markets", [])
        except requests.exceptions.RequestException as e:
            print(f"Error fetching markets: {e}")
            return []

    def _get_mock_markets(self):
        return [
            {
                "ticker": "MARKET-A",
                "yes_ask": 60,
                "no_ask": 45, # Total 105, no arb
                "status": "active"
            },
            {
                "ticker": "MARKET-B",
                "yes_ask": 50,
                "no_ask": 47, # Total 97, ARBITRAGE!
                "status": "active"
            },
            {
                "ticker": "MARKET-C",
                "yes_ask": 0.99, # Float representation
                "no_ask": 0.02, 
                "status": "active"
            }
        ]

    def place_order(self, ticker, side, count, price):
        """
        Place a limit order.
        side: 'yes' or 'no'
        count: number of contracts
        price: price in cents
        """
        if self.mock:
            print(f"  [MOCK] Placing order: Buy {count} {side.upper()} on {ticker} @ {price}¢")
            return {"status": "executed"}

        url = f"{BASE_URL}/portfolio/orders"
        headers = {"Authorization": f"Bearer {self.token}"}
        payload = {
            "ticker": ticker,
            "action": "buy",
            "side": side,
            "count": count,
            "type": "limit",
            "price": price, 
            "expiration_ts": None # GTC
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error placing order on {ticker}: {e}")
            return None

    def execute_arbitrage(self, opportunity, contract_count=1):
        ticker = opportunity['ticker']
        yes_price = opportunity['yes_ask']
        no_price = opportunity['no_ask']
        
        print(f"Executing arbitrage on {ticker}...")
        
        # In a real scenario, you might want to send these asynchronously
        res_yes = self.place_order(ticker, 'yes', contract_count, yes_price)
        res_no = self.place_order(ticker, 'no', contract_count, no_price)
        
        if res_yes and res_no:
            print(f"Successfully executed arbitrage trade on {ticker}!")
        else:
            print(f"Partial or failed execution on {ticker}. Check positions.")

    def find_arbitrage(self):
        markets = self.get_markets()
        opportunities = []
        
        if not markets:
            print("No markets fetched.")
            return []
        
        for market in markets:
            ticker = market.get("ticker")
            yes_ask = market.get("yes_ask")
            no_ask = market.get("no_ask")
            
            if yes_ask is None or no_ask is None:
                continue

            # Normalize prices to cents (integers)
            try:
                # If floats and small, likely dollars -> convert to cents
                if isinstance(yes_ask, float) and yes_ask <= 1.0:
                    yes_ask = int(yes_ask * 100)
                else:
                    yes_ask = int(yes_ask)
                    
                if isinstance(no_ask, float) and no_ask <= 1.0:
                    no_ask = int(no_ask * 100)
                else:
                    no_ask = int(no_ask)
            except (ValueError, TypeError):
                continue

            cost = yes_ask + no_ask
            
            # Arbitrage condition: Cost < 100 cents
            if cost < 100: 
                profit = 100 - cost
                roi = (profit / cost) * 100
                opportunities.append({
                    "ticker": ticker,
                    "yes_ask": yes_ask,
                    "no_ask": no_ask,
                    "cost": cost,
                    "profit": profit,
                    "roi": roi
                })
        
        return opportunities

def main():
    print("Starting Kalshi Arbitrage Detector...")
    
    email = os.environ.get("KALSHI_EMAIL")
    password = os.environ.get("KALSHI_PASSWORD")
    
    use_mock = False
    auto_trade = False
    
    if not email or not password:
        print("Credentials not found in environment variables.")
        choice = input("Enter 'm' for mock mode, 'l' to login: ").strip().lower()
        if choice == 'm':
            use_mock = True
        else:
            email = input("Enter Email: ")
            password = getpass.getpass("Enter Password: ")
            
    if use_mock:
         trade_choice = input("Enable auto-trading (mock)? (y/n): ").strip().lower()
         if trade_choice == 'y':
             auto_trade = True
    else:
        # Ask for auto-trade confirmation in real mode for safety
        trade_choice = input("Enable REAL auto-trading? (y/n): ").strip().lower()
        if trade_choice == 'y':
            auto_trade = True

    try:
        client = KalshiClient(email, password, mock=use_mock)
        
        while True:
            print(f"[{time.strftime('%H:%M:%S')}] Checking for arbitrage...")
            opps = client.find_arbitrage()
            
            if opps:
                print(f"\033[92mFOUND {len(opps)} OPPORTUNITIES!\033[0m")
                for opp in opps:
                    print(f"  Ticker: {opp['ticker']}")
                    print(f"  Buy Yes: {opp['yes_ask']}¢")
                    print(f"  Buy No:  {opp['no_ask']}¢")
                    print(f"  Total Cost: {opp['cost']}¢")
                    print(f"  Guaranteed Profit: {opp['profit']}¢ ({opp['roi']:.2f}%)")
                    
                    if auto_trade:
                        client.execute_arbitrage(opp, contract_count=10) # Default 10 contracts
                    
                    print("-" * 30)
            else:
                print("No arbitrage found.")
            
            if use_mock:
                break 
            
            time.sleep(10)

    except KeyboardInterrupt:
        print("\nStopping...")
    except Exception as e:
        print(f"\nAn error occurred: {e}")

if __name__ == "__main__":
    main()
