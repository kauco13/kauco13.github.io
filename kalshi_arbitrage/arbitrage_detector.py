"""
Arbitrage Detection Engine for Kalshi Markets

This module scans Kalshi markets for arbitrage opportunities where
the sum of Yes and No ask prices is less than 100 cents ($1.00).

Example:
    If Yes costs 48¢ and No costs 49¢ (total 97¢)
    You pay 97¢ to hold both positions
    One MUST win, paying you $1.00 (100¢)
    Guaranteed profit: 3¢ per contract (3.09% return)
"""

from dataclasses import dataclass
from typing import Optional
from kalshi_client import Market, KalshiClient, DemoKalshiClient


@dataclass
class ArbitrageOpportunity:
    """Represents a detected arbitrage opportunity."""
    market: Market
    yes_cost: float      # Cost to buy Yes (in cents)
    no_cost: float       # Cost to buy No (in cents)
    total_cost: float    # Total cost for both positions
    profit_cents: float  # Profit per contract in cents
    profit_percent: float  # Profit as a percentage
    
    def calculate_trade(self, investment: float) -> dict:
        """
        Calculate the optimal trade for a given investment amount.
        
        Args:
            investment: Amount to invest in dollars
            
        Returns:
            Trade details including contracts and expected profit
        """
        investment_cents = investment * 100
        
        # Number of complete sets we can buy
        num_contracts = int(investment_cents / self.total_cost)
        
        # Actual cost and profit
        actual_cost = num_contracts * self.total_cost
        actual_profit = num_contracts * self.profit_cents
        
        return {
            "ticker": self.market.ticker,
            "num_contracts": num_contracts,
            "yes_price": self.yes_cost,
            "no_price": self.no_cost,
            "total_investment": actual_cost / 100,  # In dollars
            "guaranteed_payout": num_contracts,  # $1 per contract
            "guaranteed_profit": actual_profit / 100,  # In dollars
            "profit_percent": self.profit_percent
        }


class ArbitrageDetector:
    """
    Scans Kalshi markets for arbitrage opportunities.
    
    An arbitrage exists when: yes_ask + no_ask < 100
    
    This can happen due to:
    - Market inefficiencies
    - Rapid price movements
    - Low liquidity periods
    - Cross-market discrepancies
    """
    
    def __init__(self, client: KalshiClient | DemoKalshiClient, min_profit_percent: float = 0.5):
        """
        Initialize the arbitrage detector.
        
        Args:
            client: Kalshi API client
            min_profit_percent: Minimum profit % to report (default 0.5%)
        """
        self.client = client
        self.min_profit_percent = min_profit_percent
    
    def scan_all_markets(self, limit: int = 500) -> list[ArbitrageOpportunity]:
        """
        Scan all open markets for arbitrage opportunities.
        
        Args:
            limit: Maximum number of markets to scan
            
        Returns:
            List of arbitrage opportunities, sorted by profit percentage
        """
        markets = self.client.get_markets(limit=limit, status="open")
        opportunities = []
        
        for market in markets:
            opportunity = self.check_market(market)
            if opportunity:
                opportunities.append(opportunity)
        
        # Sort by profit percentage (highest first)
        opportunities.sort(key=lambda x: x.profit_percent, reverse=True)
        
        return opportunities
    
    def check_market(self, market: Market) -> Optional[ArbitrageOpportunity]:
        """
        Check if a single market has an arbitrage opportunity.
        
        Args:
            market: Market to check
            
        Returns:
            ArbitrageOpportunity if exists, None otherwise
        """
        # Skip if prices aren't available
        if market.yes_ask <= 0 or market.no_ask <= 0:
            return None
        
        total_cost = market.yes_ask + market.no_ask
        
        # Arbitrage exists if total cost < 100 (the guaranteed payout)
        if total_cost >= 100:
            return None
        
        profit_cents = 100 - total_cost
        profit_percent = (profit_cents / total_cost) * 100
        
        # Only report if meets minimum threshold
        if profit_percent < self.min_profit_percent:
            return None
        
        return ArbitrageOpportunity(
            market=market,
            yes_cost=market.yes_ask,
            no_cost=market.no_ask,
            total_cost=total_cost,
            profit_cents=profit_cents,
            profit_percent=profit_percent
        )
    
    def check_ticker(self, ticker: str) -> Optional[ArbitrageOpportunity]:
        """
        Check a specific market by ticker.
        
        Args:
            ticker: Market ticker to check
            
        Returns:
            ArbitrageOpportunity if exists, None otherwise
        """
        market = self.client.get_market(ticker)
        if market:
            return self.check_market(market)
        return None


def format_opportunity(opp: ArbitrageOpportunity) -> str:
    """Format an arbitrage opportunity for display."""
    return f"""
╔══════════════════════════════════════════════════════════════════╗
║  🎯 ARBITRAGE OPPORTUNITY DETECTED!                              ║
╠══════════════════════════════════════════════════════════════════╣
║  Market: {opp.market.ticker:<54} ║
║  Title:  {opp.market.title[:54]:<54} ║
╠══════════════════════════════════════════════════════════════════╣
║  💰 PRICING                                                       ║
║  ├── Yes Ask: {opp.yes_cost:>5.0f}¢                                          ║
║  ├── No Ask:  {opp.no_cost:>5.0f}¢                                          ║
║  └── Total:   {opp.total_cost:>5.0f}¢  (< 100¢ = ARBITRAGE!)                 ║
╠══════════════════════════════════════════════════════════════════╣
║  📈 PROFIT                                                        ║
║  ├── Per Contract: {opp.profit_cents:>5.1f}¢                                     ║
║  └── ROI: {opp.profit_percent:>6.2f}%                                           ║
╠══════════════════════════════════════════════════════════════════╣
║  Volume: {opp.market.volume:>10,}  |  Status: {opp.market.status:<18} ║
╚══════════════════════════════════════════════════════════════════╝
"""


def format_trade_plan(trade: dict) -> str:
    """Format a trade plan for display."""
    return f"""
┌──────────────────────────────────────────────────────────────────┐
│  📋 TRADE PLAN                                                    │
├──────────────────────────────────────────────────────────────────┤
│  Market: {trade['ticker']:<54} │
│  Contracts: {trade['num_contracts']:>10,}                                       │
├──────────────────────────────────────────────────────────────────┤
│  BUY {trade['num_contracts']:,} YES @ {trade['yes_price']:.0f}¢                                             │
│  BUY {trade['num_contracts']:,} NO  @ {trade['no_price']:.0f}¢                                             │
├──────────────────────────────────────────────────────────────────┤
│  Investment:      ${trade['total_investment']:>10,.2f}                              │
│  Guaranteed Back: ${trade['guaranteed_payout']:>10,.2f}                              │
│  PROFIT:          ${trade['guaranteed_profit']:>10,.2f} ({trade['profit_percent']:.2f}%)                    │
└──────────────────────────────────────────────────────────────────┘
"""
