"""
Kalshi API Client
Handles authentication and market data fetching from Kalshi's API.
"""

import requests
import time
from typing import Optional
from dataclasses import dataclass


@dataclass
class Market:
    """Represents a Kalshi market with its current pricing."""
    ticker: str
    title: str
    subtitle: str
    yes_ask: float  # Price to buy Yes (in cents)
    yes_bid: float  # Price to sell Yes (in cents)
    no_ask: float   # Price to buy No (in cents)
    no_bid: float   # Price to sell No (in cents)
    volume: int
    status: str
    event_ticker: str
    
    @property
    def combined_ask_cost(self) -> float:
        """Cost to buy both Yes and No at ask prices (worst case)."""
        return self.yes_ask + self.no_ask
    
    @property
    def arbitrage_profit(self) -> float:
        """Profit per $1 wagered if arbitrage exists (in cents)."""
        # If you buy Yes at yes_ask and No at no_ask
        # You pay: yes_ask + no_ask
        # You always get back: 100 (one of them will hit)
        return 100 - self.combined_ask_cost
    
    @property
    def arbitrage_percent(self) -> float:
        """Profit percentage if arbitrage exists."""
        if self.combined_ask_cost <= 0:
            return 0
        return (self.arbitrage_profit / self.combined_ask_cost) * 100
    
    @property
    def has_arbitrage(self) -> bool:
        """Returns True if there's an arbitrage opportunity."""
        return self.combined_ask_cost < 100


class KalshiClient:
    """
    Client for interacting with Kalshi's API.
    
    Kalshi uses a REST API with token-based authentication.
    Prices are in cents (1-99 representing probability in %).
    """
    
    # API endpoints
    DEMO_API_BASE = "https://demo-api.kalshi.co/trade-api/v2"
    PROD_API_BASE = "https://api.elections.kalshi.com/trade-api/v2"
    
    def __init__(self, email: str, password: str, use_demo: bool = True):
        """
        Initialize the Kalshi client.
        
        Args:
            email: Kalshi account email
            password: Kalshi account password
            use_demo: Use demo API (True) or production API (False)
        """
        self.email = email
        self.password = password
        self.base_url = self.DEMO_API_BASE if use_demo else self.PROD_API_BASE
        self.token: Optional[str] = None
        self.token_expiry: float = 0
        self.session = requests.Session()
        
    def _ensure_authenticated(self):
        """Ensure we have a valid authentication token."""
        if self.token and time.time() < self.token_expiry:
            return
        
        self._login()
    
    def _login(self):
        """Authenticate with Kalshi and get access token."""
        url = f"{self.base_url}/login"
        payload = {
            "email": self.email,
            "password": self.password
        }
        
        try:
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            
            self.token = data.get("token")
            # Token typically valid for 24 hours, refresh after 23 hours
            self.token_expiry = time.time() + (23 * 60 * 60)
            
            self.session.headers.update({
                "Authorization": f"Bearer {self.token}"
            })
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to authenticate with Kalshi: {e}")
    
    def get_markets(self, limit: int = 200, status: str = "open") -> list[Market]:
        """
        Fetch markets from Kalshi.
        
        Args:
            limit: Maximum number of markets to fetch
            status: Market status filter ('open', 'closed', etc.)
            
        Returns:
            List of Market objects
        """
        self._ensure_authenticated()
        
        url = f"{self.base_url}/markets"
        params = {
            "limit": limit,
            "status": status
        }
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            markets = []
            for m in data.get("markets", []):
                # Kalshi prices are in cents (1-99)
                # yes_ask/no_ask are what you pay to buy
                # yes_bid/no_bid are what you get if you sell
                market = Market(
                    ticker=m.get("ticker", ""),
                    title=m.get("title", ""),
                    subtitle=m.get("subtitle", ""),
                    yes_ask=m.get("yes_ask", 0) or 0,
                    yes_bid=m.get("yes_bid", 0) or 0,
                    no_ask=m.get("no_ask", 0) or 0,
                    no_bid=m.get("no_bid", 0) or 0,
                    volume=m.get("volume", 0) or 0,
                    status=m.get("status", ""),
                    event_ticker=m.get("event_ticker", "")
                )
                markets.append(market)
            
            return markets
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to fetch markets: {e}")
    
    def get_market(self, ticker: str) -> Optional[Market]:
        """
        Fetch a specific market by ticker.
        
        Args:
            ticker: The market ticker (e.g., "INXD-24DEC31-B6750")
            
        Returns:
            Market object or None if not found
        """
        self._ensure_authenticated()
        
        url = f"{self.base_url}/markets/{ticker}"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            m = response.json().get("market", {})
            
            return Market(
                ticker=m.get("ticker", ""),
                title=m.get("title", ""),
                subtitle=m.get("subtitle", ""),
                yes_ask=m.get("yes_ask", 0) or 0,
                yes_bid=m.get("yes_bid", 0) or 0,
                no_ask=m.get("no_ask", 0) or 0,
                no_bid=m.get("no_bid", 0) or 0,
                volume=m.get("volume", 0) or 0,
                status=m.get("status", ""),
                event_ticker=m.get("event_ticker", "")
            )
            
        except requests.exceptions.RequestException as e:
            print(f"Failed to fetch market {ticker}: {e}")
            return None
    
    def get_orderbook(self, ticker: str) -> dict:
        """
        Fetch the order book for a specific market.
        
        Args:
            ticker: The market ticker
            
        Returns:
            Order book data with bids and asks
        """
        self._ensure_authenticated()
        
        url = f"{self.base_url}/markets/{ticker}/orderbook"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            return response.json().get("orderbook", {})
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to fetch orderbook for {ticker}: {e}")
    
    def place_order(
        self,
        ticker: str,
        side: str,  # "yes" or "no"
        action: str,  # "buy" or "sell"
        count: int,  # Number of contracts
        price: int,  # Price in cents (1-99)
        order_type: str = "limit"
    ) -> dict:
        """
        Place an order on a market.
        
        Args:
            ticker: Market ticker
            side: "yes" or "no"
            action: "buy" or "sell"
            count: Number of contracts
            price: Limit price in cents
            order_type: "limit" or "market"
            
        Returns:
            Order response data
        """
        self._ensure_authenticated()
        
        url = f"{self.base_url}/portfolio/orders"
        payload = {
            "ticker": ticker,
            "side": side,
            "action": action,
            "count": count,
            "type": order_type,
        }
        
        if order_type == "limit":
            payload["yes_price"] = price if side == "yes" else None
            payload["no_price"] = price if side == "no" else None
        
        try:
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to place order: {e}")
    
    def get_balance(self) -> float:
        """
        Get account balance in dollars.
        
        Returns:
            Account balance
        """
        self._ensure_authenticated()
        
        url = f"{self.base_url}/portfolio/balance"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            data = response.json()
            # Balance is returned in cents
            return data.get("balance", 0) / 100
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to fetch balance: {e}")


# Demo mode for testing without API credentials
class DemoKalshiClient:
    """
    Demo client that generates sample market data for testing.
    Use this to test the arbitrage detection without API credentials.
    """
    
    def __init__(self):
        self.token = "demo_token"
    
    def get_markets(self, limit: int = 200, status: str = "open") -> list[Market]:
        """Generate sample markets with some arbitrage opportunities."""
        import random
        
        sample_markets = [
            # Normal markets (no arbitrage - sum > 100)
            Market(
                ticker="BTC-100K-24DEC31",
                title="Will Bitcoin reach $100K?",
                subtitle="By December 31, 2024",
                yes_ask=52, yes_bid=50,
                no_ask=51, no_bid=49,
                volume=15000,
                status="open",
                event_ticker="BTC-100K"
            ),
            Market(
                ticker="FED-RATE-25JAN",
                title="Will Fed cut rates in January?",
                subtitle="FOMC January 2025 Meeting",
                yes_ask=35, yes_bid=33,
                no_ask=68, no_bid=66,
                volume=8500,
                status="open",
                event_ticker="FED-RATE"
            ),
            # ARBITRAGE OPPORTUNITY! (sum = 97, 3% profit)
            Market(
                ticker="SNOW-NYC-24DEC25",
                title="Will it snow in NYC on Christmas?",
                subtitle="December 25, 2024",
                yes_ask=48, yes_bid=46,
                no_ask=49, no_bid=47,
                volume=3200,
                status="open",
                event_ticker="SNOW-NYC"
            ),
            # Normal market
            Market(
                ticker="SP500-4800-24DEC31",
                title="S&P 500 above 4800?",
                subtitle="End of Year 2024",
                yes_ask=65, yes_bid=63,
                no_ask=38, no_bid=36,
                volume=22000,
                status="open",
                event_ticker="SP500"
            ),
            # ARBITRAGE OPPORTUNITY! (sum = 96, 4% profit)
            Market(
                ticker="RAIN-LA-25JAN01",
                title="Rain in Los Angeles on New Year's Day?",
                subtitle="January 1, 2025",
                yes_ask=22, yes_bid=20,
                no_ask=74, no_bid=72,
                volume=1800,
                status="open",
                event_ticker="RAIN-LA"
            ),
            # Normal markets
            Market(
                ticker="GDP-Q4-3PCT",
                title="Q4 GDP growth above 3%?",
                subtitle="Q4 2024",
                yes_ask=45, yes_bid=43,
                no_ask=58, no_bid=56,
                volume=9800,
                status="open",
                event_ticker="GDP-Q4"
            ),
            Market(
                ticker="AAPL-200-25MAR31",
                title="Apple stock above $200?",
                subtitle="By March 31, 2025",
                yes_ask=55, yes_bid=53,
                no_ask=48, no_bid=46,
                volume=18500,
                status="open",
                event_ticker="AAPL"
            ),
            # MARGINAL ARBITRAGE (sum = 99, 1% profit)
            Market(
                ticker="TEMP-NYC-40F-25JAN15",
                title="NYC temperature above 40°F?",
                subtitle="January 15, 2025",
                yes_ask=60, yes_bid=58,
                no_ask=39, no_bid=37,
                volume=2100,
                status="open",
                event_ticker="TEMP-NYC"
            ),
        ]
        
        return sample_markets[:limit]
    
    def get_market(self, ticker: str) -> Optional[Market]:
        """Get a specific market from demo data."""
        markets = self.get_markets()
        for m in markets:
            if m.ticker == ticker:
                return m
        return None
    
    def get_balance(self) -> float:
        """Return demo balance."""
        return 10000.00
    
    def place_order(self, *args, **kwargs) -> dict:
        """Simulate order placement."""
        return {"order_id": "demo_order_123", "status": "filled"}
