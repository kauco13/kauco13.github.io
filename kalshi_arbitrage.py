"""
Kalshi Arbitrage Detection Algorithm

This script monitors Kalshi prediction markets for arbitrage opportunities
where the combined odds of Yes and No don't equal 100%, allowing for
risk-free profit by betting on both sides.
"""

import requests
import time
import json
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass


@dataclass
class ArbitrageOpportunity:
    """Represents an arbitrage opportunity in a market."""
    market_ticker: str
    market_title: str
    yes_price: float
    no_price: float
    combined_odds: float
    profit_margin: float
    optimal_yes_bet: float
    optimal_no_bet: float
    guaranteed_profit: float
    timestamp: datetime


class KalshiAPI:
    """Client for interacting with Kalshi API."""
    
    BASE_URL = "https://api.kalshi.com/trade-api/v2"
    
    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        """
        Initialize Kalshi API client.
        
        Args:
            api_key: Your Kalshi API key (optional for public endpoints)
            api_secret: Your Kalshi API secret (optional for public endpoints)
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        
        if api_key and api_secret:
            self.session.headers.update({
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            })
    
    def get_markets(self, limit: int = 100, status: str = "open") -> List[Dict]:
        """
        Fetch active markets from Kalshi.
        
        Args:
            limit: Maximum number of markets to return
            status: Market status filter (open, closed, etc.)
            
        Returns:
            List of market dictionaries
        """
        try:
            url = f"{self.BASE_URL}/markets"
            params = {
                'limit': limit,
                'status': status
            }
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get('markets', [])
        except requests.exceptions.RequestException as e:
            print(f"Error fetching markets: {e}")
            return []
    
    def get_market_details(self, market_ticker: str) -> Optional[Dict]:
        """
        Get detailed information about a specific market.
        
        Args:
            market_ticker: The ticker symbol for the market
            
        Returns:
            Market details dictionary or None if error
        """
        try:
            url = f"{self.BASE_URL}/markets/{market_ticker}"
            response = self.session.get(url)
            response.raise_for_status()
            
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching market {market_ticker}: {e}")
            return None
    
    def get_orderbook(self, market_ticker: str) -> Optional[Dict]:
        """
        Get orderbook data for a market showing current bid/ask prices.
        
        Args:
            market_ticker: The ticker symbol for the market
            
        Returns:
            Orderbook dictionary with Yes and No prices
        """
        try:
            url = f"{self.BASE_URL}/markets/{market_ticker}/orderbook"
            response = self.session.get(url)
            response.raise_for_status()
            
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching orderbook for {market_ticker}: {e}")
            return None


class ArbitrageDetector:
    """Detects arbitrage opportunities in Kalshi markets."""
    
    def __init__(self, kalshi_api: KalshiAPI, min_profit_threshold: float = 0.01):
        """
        Initialize arbitrage detector.
        
        Args:
            kalshi_api: KalshiAPI client instance
            min_profit_threshold: Minimum profit margin to consider (default 1%)
        """
        self.api = kalshi_api
        self.min_profit_threshold = min_profit_threshold
    
    def calculate_arbitrage(self, yes_price: float, no_price: float, 
                          total_capital: float = 100.0) -> Optional[ArbitrageOpportunity]:
        """
        Calculate arbitrage opportunity from Yes and No prices.
        
        In Kalshi, prices are typically in cents (0-100 range).
        If Yes price + No price < 100, there's an arbitrage opportunity.
        
        Args:
            yes_price: Current Yes price (0-100)
            no_price: Current No price (0-100)
            total_capital: Total capital to allocate for arbitrage
            
        Returns:
            ArbitrageOpportunity if profitable, None otherwise
        """
        # Convert prices to probabilities (if needed)
        yes_prob = yes_price / 100.0
        no_prob = no_price / 100.0
        combined_odds = yes_prob + no_prob
        
        # Check if arbitrage exists (combined odds < 1.0)
        if combined_odds >= 1.0:
            return None
        
        # Calculate profit margin
        profit_margin = 1.0 - combined_odds
        
        # Only proceed if profit margin meets threshold
        if profit_margin < self.min_profit_threshold:
            return None
        
        # Calculate optimal bet sizes using Kelly Criterion or equal allocation
        # For arbitrage, we want to guarantee equal profit regardless of outcome
        # If Yes wins: profit = (yes_bet / yes_price * 100) - yes_bet - no_bet
        # If No wins: profit = (no_bet / no_price * 100) - yes_bet - no_bet
        # Setting these equal gives us optimal allocation
        
        # Optimal allocation formula for arbitrage:
        # yes_bet = total_capital * (1/no_price) / (1/yes_price + 1/no_price)
        # no_bet = total_capital * (1/yes_price) / (1/yes_price + 1/no_price)
        
        inv_yes = 1.0 / yes_price if yes_price > 0 else 0
        inv_no = 1.0 / no_price if no_price > 0 else 0
        total_inv = inv_yes + inv_no
        
        if total_inv == 0:
            return None
        
        optimal_yes_bet = total_capital * inv_no / total_inv
        optimal_no_bet = total_capital * inv_yes / total_inv
        
        # Calculate guaranteed profit
        # If Yes wins: payout = (optimal_yes_bet / yes_price) * 100
        # Total cost = optimal_yes_bet + optimal_no_bet
        # Profit = payout - total_cost
        
        if yes_price > 0:
            yes_payout = (optimal_yes_bet / yes_price) * 100
            guaranteed_profit_yes = yes_payout - (optimal_yes_bet + optimal_no_bet)
        else:
            guaranteed_profit_yes = 0
        
        if no_price > 0:
            no_payout = (optimal_no_bet / no_price) * 100
            guaranteed_profit_no = no_payout - (optimal_yes_bet + optimal_no_bet)
        else:
            guaranteed_profit_no = 0
        
        # Both should be equal in true arbitrage, take the minimum to be safe
        guaranteed_profit = min(guaranteed_profit_yes, guaranteed_profit_no)
        
        return ArbitrageOpportunity(
            market_ticker="",  # Will be filled by caller
            market_title="",   # Will be filled by caller
            yes_price=yes_price,
            no_price=no_price,
            combined_odds=combined_odds * 100,  # Convert to percentage
            profit_margin=profit_margin * 100,  # Convert to percentage
            optimal_yes_bet=optimal_yes_bet,
            optimal_no_bet=optimal_no_bet,
            guaranteed_profit=guaranteed_profit,
            timestamp=datetime.now()
        )
    
    def scan_markets(self, markets: List[Dict]) -> List[ArbitrageOpportunity]:
        """
        Scan multiple markets for arbitrage opportunities.
        
        Args:
            markets: List of market dictionaries from Kalshi API
            
        Returns:
            List of ArbitrageOpportunity objects
        """
        opportunities = []
        
        for market in markets:
            ticker = market.get('ticker', '')
            title = market.get('title', 'Unknown Market')
            
            # Try to get orderbook for accurate pricing
            orderbook = self.api.get_orderbook(ticker)
            
            if orderbook:
                # Extract best bid/ask prices from orderbook
                yes_data = orderbook.get('yes', {})
                no_data = orderbook.get('no', {})
                
                # Use best ask prices (what you'd pay to buy)
                yes_price = yes_data.get('ask', 0)
                no_price = no_data.get('ask', 0)
                
                # Fallback to market data if orderbook doesn't have prices
                if yes_price == 0 or no_price == 0:
                    yes_price = market.get('yes_bid', 0) or market.get('yes_price', 0)
                    no_price = market.get('no_bid', 0) or market.get('no_price', 0)
            else:
                # Fallback to market data
                yes_price = market.get('yes_bid', 0) or market.get('yes_price', 0)
                no_price = market.get('no_bid', 0) or market.get('no_price', 0)
            
            if yes_price > 0 and no_price > 0:
                opportunity = self.calculate_arbitrage(yes_price, no_price)
                
                if opportunity:
                    opportunity.market_ticker = ticker
                    opportunity.market_title = title
                    opportunities.append(opportunity)
            
            # Rate limiting - be respectful to API
            time.sleep(0.1)
        
        return opportunities
    
    def monitor_continuously(self, scan_interval: int = 60, max_iterations: Optional[int] = None):
        """
        Continuously monitor markets for arbitrage opportunities.
        
        Args:
            scan_interval: Seconds between scans
            max_iterations: Maximum number of scans (None for infinite)
        """
        iteration = 0
        
        print(f"Starting continuous monitoring (scan interval: {scan_interval}s)")
        print(f"Minimum profit threshold: {self.min_profit_threshold * 100:.2f}%")
        print("-" * 80)
        
        while max_iterations is None or iteration < max_iterations:
            iteration += 1
            print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Scan #{iteration}")
            
            markets = self.api.get_markets(limit=100, status="open")
            
            if not markets:
                print("No markets found. Waiting for next scan...")
                time.sleep(scan_interval)
                continue
            
            print(f"Scanning {len(markets)} markets...")
            opportunities = self.scan_markets(markets)
            
            if opportunities:
                print(f"\n🎯 Found {len(opportunities)} arbitrage opportunity(ies)!")
                print("=" * 80)
                
                for opp in opportunities:
                    print(f"\nMarket: {opp.market_title}")
                    print(f"Ticker: {opp.market_ticker}")
                    print(f"Yes Price: ${opp.yes_price:.2f}")
                    print(f"No Price: ${opp.no_price:.2f}")
                    print(f"Combined Odds: {opp.combined_odds:.2f}%")
                    print(f"Profit Margin: {opp.profit_margin:.2f}%")
                    print(f"\nOptimal Bet Allocation (for $100 capital):")
                    print(f"  Yes Bet: ${opp.optimal_yes_bet:.2f}")
                    print(f"  No Bet: ${opp.optimal_no_bet:.2f}")
                    print(f"  Total Investment: ${opp.optimal_yes_bet + opp.optimal_no_bet:.2f}")
                    print(f"  Guaranteed Profit: ${opp.guaranteed_profit:.2f}")
                    print("-" * 80)
            else:
                print("No arbitrage opportunities found in this scan.")
            
            if max_iterations is None or iteration < max_iterations:
                print(f"\nWaiting {scan_interval} seconds until next scan...")
                time.sleep(scan_interval)


def main():
    """Main function to run the arbitrage detector."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Kalshi Arbitrage Detection')
    parser.add_argument('--api-key', type=str, help='Kalshi API key (optional)')
    parser.add_argument('--api-secret', type=str, help='Kalshi API secret (optional)')
    parser.add_argument('--min-profit', type=float, default=0.01, 
                       help='Minimum profit threshold (default: 0.01 = 1%%)')
    parser.add_argument('--scan-interval', type=int, default=60,
                       help='Seconds between scans (default: 60)')
    parser.add_argument('--single-scan', action='store_true',
                       help='Run a single scan instead of continuous monitoring')
    
    args = parser.parse_args()
    
    # Initialize API client
    api = KalshiAPI(api_key=args.api_key, api_secret=args.api_secret)
    
    # Initialize detector
    detector = ArbitrageDetector(api, min_profit_threshold=args.min_profit)
    
    if args.single_scan:
        print("Running single scan...")
        markets = api.get_markets(limit=100, status="open")
        opportunities = detector.scan_markets(markets)
        
        if opportunities:
            print(f"\nFound {len(opportunities)} arbitrage opportunity(ies)!")
            for opp in opportunities:
                print(f"\n{opp.market_title} ({opp.market_ticker})")
                print(f"  Profit Margin: {opp.profit_margin:.2f}%")
                print(f"  Guaranteed Profit: ${opp.guaranteed_profit:.2f}")
        else:
            print("No arbitrage opportunities found.")
    else:
        # Continuous monitoring
        detector.monitor_continuously(scan_interval=args.scan_interval)


if __name__ == "__main__":
    main()
