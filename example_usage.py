"""
Example usage of the Kalshi arbitrage detector.

This script demonstrates how to use the arbitrage detection algorithm
with different configurations and scenarios.
"""

from kalshi_arbitrage import KalshiAPI, ArbitrageDetector, ArbitrageOpportunity


def example_single_market_check():
    """Example: Check a specific market for arbitrage."""
    print("=" * 80)
    print("Example 1: Checking a specific market")
    print("=" * 80)
    
    api = KalshiAPI()
    detector = ArbitrageDetector(api, min_profit_threshold=0.01)
    
    # Example market ticker (replace with actual ticker)
    ticker = "EXAMPLE-TICKER"
    market = api.get_market_details(ticker)
    
    if market:
        orderbook = api.get_orderbook(ticker)
        if orderbook:
            yes_price = orderbook.get('yes', {}).get('ask', 0)
            no_price = orderbook.get('no', {}).get('ask', 0)
            
            opportunity = detector.calculate_arbitrage(yes_price, no_price)
            
            if opportunity:
                print(f"Arbitrage found in {ticker}!")
                print(f"Profit margin: {opportunity.profit_margin:.2f}%")
            else:
                print(f"No arbitrage opportunity in {ticker}")


def example_manual_calculation():
    """Example: Manual arbitrage calculation with example prices."""
    print("\n" + "=" * 80)
    print("Example 2: Manual calculation with example prices")
    print("=" * 80)
    
    api = KalshiAPI()
    detector = ArbitrageDetector(api, min_profit_threshold=0.01)
    
    # Example: Yes at 48 cents, No at 49 cents = 97% combined
    yes_price = 48.0
    no_price = 49.0
    
    print(f"\nInput prices:")
    print(f"  Yes: ${yes_price:.2f}")
    print(f"  No: ${no_price:.2f}")
    print(f"  Combined: ${yes_price + no_price:.2f}")
    
    opportunity = detector.calculate_arbitrage(yes_price, no_price, total_capital=100.0)
    
    if opportunity:
        print(f"\n✅ Arbitrage Opportunity Detected!")
        print(f"  Combined Odds: {opportunity.combined_odds:.2f}%")
        print(f"  Profit Margin: {opportunity.profit_margin:.2f}%")
        print(f"\n  Optimal Bet Allocation (for $100):")
        print(f"    Yes Bet: ${opportunity.optimal_yes_bet:.2f}")
        print(f"    No Bet: ${opportunity.optimal_no_bet:.2f}")
        print(f"    Total Investment: ${opportunity.optimal_yes_bet + opportunity.optimal_no_bet:.2f}")
        print(f"    Guaranteed Profit: ${opportunity.guaranteed_profit:.2f}")
        
        # Calculate returns
        yes_payout = (opportunity.optimal_yes_bet / yes_price) * 100
        no_payout = (opportunity.optimal_no_bet / no_price) * 100
        
        print(f"\n  Scenario Analysis:")
        print(f"    If Yes wins: Payout = ${yes_payout:.2f}, Profit = ${yes_payout - (opportunity.optimal_yes_bet + opportunity.optimal_no_bet):.2f}")
        print(f"    If No wins: Payout = ${no_payout:.2f}, Profit = ${no_payout - (opportunity.optimal_yes_bet + opportunity.optimal_no_bet):.2f}")
    else:
        print("\n❌ No arbitrage opportunity (combined odds >= 100%)")


def example_scan_markets():
    """Example: Scan multiple markets for opportunities."""
    print("\n" + "=" * 80)
    print("Example 3: Scanning multiple markets")
    print("=" * 80)
    
    api = KalshiAPI()
    detector = ArbitrageDetector(api, min_profit_threshold=0.01)
    
    print("\nFetching markets...")
    markets = api.get_markets(limit=10, status="open")
    
    if markets:
        print(f"Found {len(markets)} markets. Scanning for arbitrage...")
        opportunities = detector.scan_markets(markets)
        
        if opportunities:
            print(f"\n🎯 Found {len(opportunities)} arbitrage opportunity(ies)!")
            for opp in opportunities:
                print(f"\n  {opp.market_title}")
                print(f"  Ticker: {opp.market_ticker}")
                print(f"  Profit Margin: {opp.profit_margin:.2f}%")
                print(f"  Guaranteed Profit: ${opp.guaranteed_profit:.2f}")
        else:
            print("\nNo arbitrage opportunities found in scanned markets.")
    else:
        print("No markets found. Check API connection.")


def example_different_profit_thresholds():
    """Example: Testing different profit thresholds."""
    print("\n" + "=" * 80)
    print("Example 4: Testing different profit thresholds")
    print("=" * 80)
    
    api = KalshiAPI()
    
    # Example prices with small arbitrage
    yes_price = 49.5
    no_price = 49.5  # Combined = 99%
    
    print(f"\nTesting with Yes=${yes_price:.2f}, No=${no_price:.2f} (combined=99%)")
    
    thresholds = [0.005, 0.01, 0.02, 0.03]  # 0.5%, 1%, 2%, 3%
    
    for threshold in thresholds:
        detector = ArbitrageDetector(api, min_profit_threshold=threshold)
        opportunity = detector.calculate_arbitrage(yes_price, no_price)
        
        if opportunity:
            print(f"\n  Threshold {threshold*100:.1f}%: ✅ Opportunity detected")
            print(f"    Profit: {opportunity.profit_margin:.2f}%")
        else:
            print(f"\n  Threshold {threshold*100:.1f}%: ❌ Below threshold")


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("Kalshi Arbitrage Detection - Example Usage")
    print("=" * 80)
    
    # Run examples
    example_manual_calculation()
    example_different_profit_thresholds()
    
    # Uncomment to test with actual API (requires internet connection)
    # example_scan_markets()
    # example_single_market_check()
    
    print("\n" + "=" * 80)
    print("Examples completed!")
    print("=" * 80)
