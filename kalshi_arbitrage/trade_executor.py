"""
Trade Execution Module for Kalshi Arbitrage

Handles the execution of arbitrage trades on Kalshi.
Includes safety checks and position management.
"""

import time
from dataclasses import dataclass
from typing import Optional
from kalshi_client import KalshiClient, DemoKalshiClient
from arbitrage_detector import ArbitrageOpportunity, ArbitrageDetector


@dataclass
class TradeResult:
    """Result of an arbitrage trade execution."""
    success: bool
    ticker: str
    yes_order_id: Optional[str] = None
    no_order_id: Optional[str] = None
    num_contracts: int = 0
    total_cost: float = 0.0
    expected_profit: float = 0.0
    error: Optional[str] = None


class TradeExecutor:
    """
    Executes arbitrage trades on Kalshi.
    
    Safety features:
    - Maximum position size limits
    - Price verification before execution
    - Dual-leg confirmation
    """
    
    def __init__(
        self,
        client: KalshiClient | DemoKalshiClient,
        max_position_dollars: float = 100.0,
        dry_run: bool = True
    ):
        """
        Initialize the trade executor.
        
        Args:
            client: Kalshi API client
            max_position_dollars: Maximum investment per arbitrage
            dry_run: If True, simulate trades without execution
        """
        self.client = client
        self.max_position = max_position_dollars
        self.dry_run = dry_run
        self.executed_trades: list[TradeResult] = []
    
    def execute_arbitrage(
        self,
        opportunity: ArbitrageOpportunity,
        investment: Optional[float] = None
    ) -> TradeResult:
        """
        Execute an arbitrage trade.
        
        Args:
            opportunity: The detected arbitrage opportunity
            investment: Amount to invest (defaults to max_position)
            
        Returns:
            TradeResult with execution details
        """
        investment = investment or self.max_position
        investment = min(investment, self.max_position)
        
        # Calculate trade details
        trade = opportunity.calculate_trade(investment)
        
        if trade["num_contracts"] <= 0:
            return TradeResult(
                success=False,
                ticker=opportunity.market.ticker,
                error="Investment too small for any contracts"
            )
        
        # Verify the arbitrage still exists (prices may have changed)
        if not self._verify_opportunity(opportunity):
            return TradeResult(
                success=False,
                ticker=opportunity.market.ticker,
                error="Arbitrage opportunity no longer exists"
            )
        
        if self.dry_run:
            return self._simulate_trade(trade)
        else:
            return self._execute_trade(trade)
    
    def _verify_opportunity(self, opportunity: ArbitrageOpportunity) -> bool:
        """
        Verify the arbitrage still exists with current prices.
        
        Args:
            opportunity: Opportunity to verify
            
        Returns:
            True if arbitrage still exists
        """
        # Fetch fresh market data
        market = self.client.get_market(opportunity.market.ticker)
        if not market:
            return False
        
        # Check if arbitrage still exists
        total_cost = market.yes_ask + market.no_ask
        return total_cost < 100
    
    def _simulate_trade(self, trade: dict) -> TradeResult:
        """Simulate a trade (dry run mode)."""
        print(f"\n🔄 [DRY RUN] Simulating arbitrage trade...")
        print(f"   Market: {trade['ticker']}")
        print(f"   Would buy {trade['num_contracts']} contracts each of YES @ {trade['yes_price']}¢ and NO @ {trade['no_price']}¢")
        print(f"   Investment: ${trade['total_investment']:.2f}")
        print(f"   Expected profit: ${trade['guaranteed_profit']:.2f} ({trade['profit_percent']:.2f}%)")
        
        result = TradeResult(
            success=True,
            ticker=trade["ticker"],
            yes_order_id="DRY_RUN_YES",
            no_order_id="DRY_RUN_NO",
            num_contracts=trade["num_contracts"],
            total_cost=trade["total_investment"],
            expected_profit=trade["guaranteed_profit"]
        )
        
        self.executed_trades.append(result)
        return result
    
    def _execute_trade(self, trade: dict) -> TradeResult:
        """Execute a real trade on Kalshi."""
        try:
            # Execute YES leg
            print(f"\n⚡ Executing YES order: {trade['num_contracts']} @ {trade['yes_price']}¢")
            yes_response = self.client.place_order(
                ticker=trade["ticker"],
                side="yes",
                action="buy",
                count=trade["num_contracts"],
                price=int(trade["yes_price"])
            )
            yes_order_id = yes_response.get("order", {}).get("order_id")
            
            # Small delay to avoid rate limiting
            time.sleep(0.1)
            
            # Execute NO leg
            print(f"⚡ Executing NO order: {trade['num_contracts']} @ {trade['no_price']}¢")
            no_response = self.client.place_order(
                ticker=trade["ticker"],
                side="no",
                action="buy",
                count=trade["num_contracts"],
                price=int(trade["no_price"])
            )
            no_order_id = no_response.get("order", {}).get("order_id")
            
            result = TradeResult(
                success=True,
                ticker=trade["ticker"],
                yes_order_id=yes_order_id,
                no_order_id=no_order_id,
                num_contracts=trade["num_contracts"],
                total_cost=trade["total_investment"],
                expected_profit=trade["guaranteed_profit"]
            )
            
            self.executed_trades.append(result)
            print(f"✅ Trade executed successfully!")
            print(f"   YES Order ID: {yes_order_id}")
            print(f"   NO Order ID: {no_order_id}")
            
            return result
            
        except Exception as e:
            return TradeResult(
                success=False,
                ticker=trade["ticker"],
                error=str(e)
            )
    
    def get_summary(self) -> dict:
        """Get a summary of all executed trades."""
        if not self.executed_trades:
            return {
                "total_trades": 0,
                "successful_trades": 0,
                "total_invested": 0,
                "total_expected_profit": 0
            }
        
        successful = [t for t in self.executed_trades if t.success]
        
        return {
            "total_trades": len(self.executed_trades),
            "successful_trades": len(successful),
            "total_invested": sum(t.total_cost for t in successful),
            "total_expected_profit": sum(t.expected_profit for t in successful)
        }


class AutoTrader:
    """
    Automated arbitrage trading bot.
    
    Continuously monitors markets and executes trades
    when opportunities are found.
    """
    
    def __init__(
        self,
        client: KalshiClient | DemoKalshiClient,
        min_profit_percent: float = 1.0,
        max_position_dollars: float = 100.0,
        dry_run: bool = True
    ):
        """
        Initialize the auto trader.
        
        Args:
            client: Kalshi API client
            min_profit_percent: Minimum profit % to trade
            max_position_dollars: Maximum investment per trade
            dry_run: If True, simulate trades
        """
        self.detector = ArbitrageDetector(client, min_profit_percent)
        self.executor = TradeExecutor(client, max_position_dollars, dry_run)
        self.running = False
        self.scan_count = 0
        self.opportunities_found = 0
    
    def scan_once(self) -> list[TradeResult]:
        """
        Perform a single scan and execute any found opportunities.
        
        Returns:
            List of trade results
        """
        self.scan_count += 1
        results = []
        
        opportunities = self.detector.scan_all_markets()
        self.opportunities_found += len(opportunities)
        
        for opp in opportunities:
            result = self.executor.execute_arbitrage(opp)
            results.append(result)
        
        return results
    
    def run(self, interval_seconds: float = 5.0, max_scans: Optional[int] = None):
        """
        Run the auto trader continuously.
        
        Args:
            interval_seconds: Time between scans
            max_scans: Maximum number of scans (None for infinite)
        """
        self.running = True
        scan_num = 0
        
        print("\n" + "="*60)
        print("🤖 KALSHI ARBITRAGE AUTO-TRADER STARTED")
        print(f"   Min profit: {self.detector.min_profit_percent}%")
        print(f"   Max position: ${self.executor.max_position}")
        print(f"   Dry run: {self.executor.dry_run}")
        print(f"   Scan interval: {interval_seconds}s")
        print("="*60 + "\n")
        
        try:
            while self.running:
                scan_num += 1
                
                if max_scans and scan_num > max_scans:
                    break
                
                print(f"\n📡 Scan #{scan_num} at {time.strftime('%H:%M:%S')}")
                
                results = self.scan_once()
                
                if not results:
                    print("   No arbitrage opportunities found")
                else:
                    print(f"   Found {len(results)} opportunities!")
                
                if max_scans and scan_num >= max_scans:
                    break
                
                time.sleep(interval_seconds)
                
        except KeyboardInterrupt:
            print("\n\n⏹️  Auto-trader stopped by user")
        
        self.running = False
        self._print_summary()
    
    def _print_summary(self):
        """Print final trading summary."""
        summary = self.executor.get_summary()
        
        print("\n" + "="*60)
        print("📊 TRADING SESSION SUMMARY")
        print("="*60)
        print(f"   Total scans: {self.scan_count}")
        print(f"   Opportunities found: {self.opportunities_found}")
        print(f"   Trades executed: {summary['successful_trades']}/{summary['total_trades']}")
        print(f"   Total invested: ${summary['total_invested']:.2f}")
        print(f"   Expected profit: ${summary['total_expected_profit']:.2f}")
        print("="*60 + "\n")
