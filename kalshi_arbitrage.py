#!/usr/bin/env python3
"""
Kalshi Arbitrage Detection Algorithm

This script monitors Kalshi prediction markets for arbitrage opportunities
where the sum of Yes and No odds is less than 100%, allowing for guaranteed profit.
"""

import requests
import time
import json
from datetime import datetime
from typing import List, Dict, Optional
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('kalshi_arbitrage.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class KalshiArbitrageDetector:
    """
    Detects and optionally executes arbitrage opportunities on Kalshi markets.
    """
    
    def __init__(self, api_key: Optional[str] = None, email: Optional[str] = None, 
                 password: Optional[str] = None, demo_mode: bool = True):
        """
        Initialize the arbitrage detector.
        
        Args:
            api_key: Kalshi API key (optional, for authenticated requests)
            email: Kalshi account email (for login)
            password: Kalshi account password (for login)
            demo_mode: If True, only detects opportunities without executing trades
        """
        self.base_url = "https://api.elections.kalshi.com/trade-api/v2"
        self.demo_url = "https://demo-api.kalshi.co/trade-api/v2"
        self.api_url = self.demo_url if demo_mode else self.base_url
        
        self.api_key = api_key
        self.email = email
        self.password = password
        self.demo_mode = demo_mode
        self.session_token = None
        
        self.session = requests.Session()
        
        # If credentials provided, login
        if email and password:
            self.login()
    
    def login(self) -> bool:
        """
        Login to Kalshi API and get session token.
        
        Returns:
            bool: True if login successful
        """
        try:
            url = f"{self.api_url}/login"
            payload = {
                "email": self.email,
                "password": self.password
            }
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            
            data = response.json()
            self.session_token = data.get('token')
            
            # Set authorization header for future requests
            self.session.headers.update({
                'Authorization': f'Bearer {self.session_token}'
            })
            
            logger.info("Successfully logged in to Kalshi")
            return True
        except Exception as e:
            logger.error(f"Login failed: {e}")
            return False
    
    def get_markets(self, limit: int = 1000, status: str = "open") -> List[Dict]:
        """
        Fetch all available markets from Kalshi.
        
        Args:
            limit: Maximum number of markets to fetch
            status: Market status filter (open, closed, settled)
            
        Returns:
            List of market dictionaries
        """
        try:
            url = f"{self.api_url}/markets"
            params = {
                "limit": limit,
                "status": status
            }
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            markets = data.get('markets', [])
            
            logger.info(f"Fetched {len(markets)} markets from Kalshi")
            return markets
        except Exception as e:
            logger.error(f"Error fetching markets: {e}")
            return []
    
    def get_market_orderbook(self, ticker: str) -> Dict:
        """
        Get orderbook data for a specific market.
        
        Args:
            ticker: Market ticker symbol
            
        Returns:
            Dictionary containing orderbook data
        """
        try:
            url = f"{self.api_url}/markets/{ticker}/orderbook"
            response = self.session.get(url)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            logger.error(f"Error fetching orderbook for {ticker}: {e}")
            return {}
    
    def calculate_arbitrage(self, yes_price: float, no_price: float) -> Dict:
        """
        Calculate arbitrage opportunity details.
        
        Args:
            yes_price: Price (in cents) for Yes outcome
            no_price: Price (in cents) for No outcome
            
        Returns:
            Dictionary containing arbitrage details
        """
        # Prices are in cents (0-100)
        total_cost = yes_price + no_price
        
        # Payout is always 100 cents ($1) for the winning side
        guaranteed_payout = 100
        
        # Profit is the difference between payout and total cost
        profit = guaranteed_payout - total_cost
        profit_percentage = (profit / total_cost) * 100 if total_cost > 0 else 0
        
        return {
            'yes_price': yes_price,
            'no_price': no_price,
            'total_cost': total_cost,
            'guaranteed_payout': guaranteed_payout,
            'profit': profit,
            'profit_percentage': profit_percentage,
            'is_arbitrage': profit > 0
        }
    
    def find_arbitrage_opportunities(self, markets: List[Dict], 
                                    min_profit_percentage: float = 0.5) -> List[Dict]:
        """
        Scan markets for arbitrage opportunities.
        
        Args:
            markets: List of market dictionaries
            min_profit_percentage: Minimum profit percentage to consider (default 0.5%)
            
        Returns:
            List of arbitrage opportunities
        """
        opportunities = []
        
        for market in markets:
            try:
                ticker = market.get('ticker')
                title = market.get('title', 'Unknown')
                
                # Get the best bid and ask prices
                # Note: In Kalshi, we need to look at the orderbook
                # For simplicity, we'll use the last_price if available
                
                # Check if market has yes/no contracts
                if 'yes_sub_title' in market and 'no_sub_title' in market:
                    # Get orderbook data for better pricing
                    orderbook = self.get_market_orderbook(ticker)
                    
                    if orderbook:
                        yes_data = orderbook.get('yes', {})
                        no_data = orderbook.get('no', {})
                        
                        # Get best ask prices (what we would pay to buy)
                        yes_asks = yes_data.get('asks', [])
                        no_asks = no_data.get('asks', [])
                        
                        if yes_asks and no_asks:
                            # Get the best (lowest) ask price for each side
                            yes_price = yes_asks[0][0] if yes_asks else None  # [price, quantity]
                            no_price = no_asks[0][0] if no_asks else None
                            
                            if yes_price is not None and no_price is not None:
                                arb = self.calculate_arbitrage(yes_price, no_price)
                                
                                if arb['is_arbitrage'] and arb['profit_percentage'] >= min_profit_percentage:
                                    opportunity = {
                                        'timestamp': datetime.now().isoformat(),
                                        'ticker': ticker,
                                        'title': title,
                                        **arb
                                    }
                                    opportunities.append(opportunity)
                                    
                                    logger.info(
                                        f"ARBITRAGE FOUND! {ticker}: {title}\n"
                                        f"  Yes: ${yes_price/100:.2f} | No: ${no_price/100:.2f}\n"
                                        f"  Total Cost: ${arb['total_cost']/100:.2f}\n"
                                        f"  Guaranteed Profit: ${arb['profit']/100:.2f} "
                                        f"({arb['profit_percentage']:.2f}%)"
                                    )
                
                # Add small delay to avoid rate limiting
                time.sleep(0.1)
                
            except Exception as e:
                logger.error(f"Error processing market {market.get('ticker', 'unknown')}: {e}")
                continue
        
        return opportunities
    
    def execute_arbitrage(self, opportunity: Dict, amount_cents: int = 100) -> bool:
        """
        Execute an arbitrage trade (buy both Yes and No).
        
        Args:
            opportunity: Arbitrage opportunity dictionary
            amount_cents: Amount to invest in cents (default $1)
            
        Returns:
            bool: True if execution successful
        """
        if self.demo_mode:
            logger.warning("Demo mode enabled - skipping actual trade execution")
            logger.info(f"Would execute: Buy ${amount_cents/100:.2f} of {opportunity['ticker']} YES and NO")
            return False
        
        if not self.session_token:
            logger.error("Not authenticated - cannot execute trades")
            return False
        
        try:
            ticker = opportunity['ticker']
            
            # Place order for Yes
            yes_order = self.place_order(
                ticker=ticker,
                side='yes',
                action='buy',
                count=amount_cents,
                price=opportunity['yes_price']
            )
            
            # Place order for No
            no_order = self.place_order(
                ticker=ticker,
                side='no',
                action='buy',
                count=amount_cents,
                price=opportunity['no_price']
            )
            
            if yes_order and no_order:
                logger.info(f"Successfully executed arbitrage on {ticker}")
                return True
            else:
                logger.error(f"Failed to execute complete arbitrage on {ticker}")
                return False
                
        except Exception as e:
            logger.error(f"Error executing arbitrage: {e}")
            return False
    
    def place_order(self, ticker: str, side: str, action: str, 
                   count: int, price: int) -> Optional[Dict]:
        """
        Place an order on Kalshi.
        
        Args:
            ticker: Market ticker
            side: 'yes' or 'no'
            action: 'buy' or 'sell'
            count: Number of contracts
            price: Price per contract in cents
            
        Returns:
            Order response dictionary or None
        """
        try:
            url = f"{self.api_url}/portfolio/orders"
            payload = {
                "ticker": ticker,
                "client_order_id": f"{ticker}_{side}_{int(time.time())}",
                "side": side,
                "action": action,
                "count": count,
                "type": "limit",
                "yes_price": price if side == 'yes' else None,
                "no_price": price if side == 'no' else None
            }
            
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return None
    
    def monitor_continuously(self, interval_seconds: int = 60, 
                           min_profit_percentage: float = 0.5,
                           auto_execute: bool = False):
        """
        Continuously monitor markets for arbitrage opportunities.
        
        Args:
            interval_seconds: Time between scans in seconds
            min_profit_percentage: Minimum profit percentage threshold
            auto_execute: Whether to automatically execute trades
        """
        logger.info(f"Starting continuous monitoring (interval: {interval_seconds}s, "
                   f"min profit: {min_profit_percentage}%)")
        
        try:
            while True:
                logger.info("Scanning markets for arbitrage opportunities...")
                
                # Fetch current markets
                markets = self.get_markets()
                
                # Find opportunities
                opportunities = self.find_arbitrage_opportunities(
                    markets, 
                    min_profit_percentage=min_profit_percentage
                )
                
                if opportunities:
                    logger.info(f"Found {len(opportunities)} arbitrage opportunities!")
                    
                    # Save opportunities to file
                    self.save_opportunities(opportunities)
                    
                    # Execute if auto_execute is enabled
                    if auto_execute and not self.demo_mode:
                        for opp in opportunities:
                            self.execute_arbitrage(opp)
                else:
                    logger.info("No arbitrage opportunities found at this time.")
                
                # Wait before next scan
                logger.info(f"Waiting {interval_seconds} seconds before next scan...")
                time.sleep(interval_seconds)
                
        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")
        except Exception as e:
            logger.error(f"Error in continuous monitoring: {e}")
    
    def save_opportunities(self, opportunities: List[Dict], 
                          filename: str = "arbitrage_opportunities.json"):
        """
        Save arbitrage opportunities to a JSON file.
        
        Args:
            opportunities: List of opportunity dictionaries
            filename: Output filename
        """
        try:
            # Load existing opportunities
            try:
                with open(filename, 'r') as f:
                    existing = json.load(f)
            except FileNotFoundError:
                existing = []
            
            # Append new opportunities
            existing.extend(opportunities)
            
            # Save updated list
            with open(filename, 'w') as f:
                json.dump(existing, f, indent=2)
            
            logger.info(f"Saved {len(opportunities)} opportunities to {filename}")
        except Exception as e:
            logger.error(f"Error saving opportunities: {e}")


def main():
    """
    Main function to run the arbitrage detector.
    """
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Kalshi Arbitrage Detection Algorithm'
    )
    parser.add_argument(
        '--email',
        help='Kalshi account email (optional)'
    )
    parser.add_argument(
        '--password',
        help='Kalshi account password (optional)'
    )
    parser.add_argument(
        '--demo-mode',
        action='store_true',
        default=True,
        help='Run in demo mode (no actual trades)'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=60,
        help='Scan interval in seconds (default: 60)'
    )
    parser.add_argument(
        '--min-profit',
        type=float,
        default=0.5,
        help='Minimum profit percentage threshold (default: 0.5%%)'
    )
    parser.add_argument(
        '--auto-execute',
        action='store_true',
        help='Automatically execute arbitrage trades (requires auth)'
    )
    parser.add_argument(
        '--scan-once',
        action='store_true',
        help='Scan once and exit (don\'t monitor continuously)'
    )
    
    args = parser.parse_args()
    
    # Initialize detector
    detector = KalshiArbitrageDetector(
        email=args.email,
        password=args.password,
        demo_mode=args.demo_mode
    )
    
    if args.scan_once:
        # Single scan
        logger.info("Performing single scan...")
        markets = detector.get_markets()
        opportunities = detector.find_arbitrage_opportunities(
            markets,
            min_profit_percentage=args.min_profit
        )
        
        if opportunities:
            logger.info(f"\nFound {len(opportunities)} arbitrage opportunities:")
            for opp in opportunities:
                print(f"\n{opp['ticker']}: {opp['title']}")
                print(f"  Yes: ${opp['yes_price']/100:.2f} | No: ${opp['no_price']/100:.2f}")
                print(f"  Total Cost: ${opp['total_cost']/100:.2f}")
                print(f"  Profit: ${opp['profit']/100:.2f} ({opp['profit_percentage']:.2f}%)")
            
            detector.save_opportunities(opportunities)
        else:
            logger.info("No arbitrage opportunities found.")
    else:
        # Continuous monitoring
        detector.monitor_continuously(
            interval_seconds=args.interval,
            min_profit_percentage=args.min_profit,
            auto_execute=args.auto_execute
        )


if __name__ == "__main__":
    main()
