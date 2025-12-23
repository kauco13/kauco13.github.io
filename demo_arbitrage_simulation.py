#!/usr/bin/env python3
"""
Demo script to simulate and explain arbitrage opportunities.
This doesn't connect to Kalshi - it just shows how the math works.
"""

def demonstrate_arbitrage():
    """
    Demonstrate how arbitrage works with examples.
    """
    print("=" * 70)
    print("KALSHI ARBITRAGE OPPORTUNITY DEMONSTRATION")
    print("=" * 70)
    print()
    
    # Example 1: Clear arbitrage opportunity
    print("EXAMPLE 1: Profitable Arbitrage Opportunity")
    print("-" * 70)
    yes_price = 0.48
    no_price = 0.49
    total_cost = yes_price + no_price
    payout = 1.00
    profit = payout - total_cost
    profit_pct = (profit / total_cost) * 100
    
    print(f"Market: 'Will it rain tomorrow?'")
    print(f"  Yes price: ${yes_price:.2f} (48%)")
    print(f"  No price:  ${no_price:.2f} (49%)")
    print(f"  Total:     ${total_cost:.2f} (97%)")
    print()
    print("Your Strategy:")
    print(f"  1. Buy 1 Yes contract for ${yes_price:.2f}")
    print(f"  2. Buy 1 No contract for ${no_price:.2f}")
    print(f"  3. Total investment: ${total_cost:.2f}")
    print()
    print("Outcome Analysis:")
    print(f"  If YES wins: You get $1.00 (from Yes contract)")
    print(f"  If NO wins:  You get $1.00 (from No contract)")
    print(f"  Either way, you profit: ${profit:.2f} ({profit_pct:.2f}%)")
    print()
    print("✅ THIS IS AN ARBITRAGE OPPORTUNITY!")
    print()
    
    # Example 2: No arbitrage (normal market)
    print("\n" + "=" * 70)
    print("EXAMPLE 2: Normal Market (No Arbitrage)")
    print("-" * 70)
    yes_price = 0.51
    no_price = 0.52
    total_cost = yes_price + no_price
    payout = 1.00
    profit = payout - total_cost
    
    print(f"Market: 'Will team A win the game?'")
    print(f"  Yes price: ${yes_price:.2f} (51%)")
    print(f"  No price:  ${no_price:.2f} (52%)")
    print(f"  Total:     ${total_cost:.2f} (103%)")
    print()
    print("Your Strategy:")
    print(f"  1. Buy 1 Yes contract for ${yes_price:.2f}")
    print(f"  2. Buy 1 No contract for ${no_price:.2f}")
    print(f"  3. Total investment: ${total_cost:.2f}")
    print()
    print("Outcome Analysis:")
    print(f"  If YES wins: You get $1.00 (from Yes contract)")
    print(f"  If NO wins:  You get $1.00 (from No contract)")
    print(f"  Either way, you lose: ${abs(profit):.2f}")
    print()
    print("❌ NO ARBITRAGE - You would lose money!")
    print()
    
    # Example 3: Perfect efficiency
    print("\n" + "=" * 70)
    print("EXAMPLE 3: Perfectly Efficient Market")
    print("-" * 70)
    yes_price = 0.50
    no_price = 0.50
    total_cost = yes_price + no_price
    payout = 1.00
    profit = payout - total_cost
    
    print(f"Market: 'Will a coin flip be heads?'")
    print(f"  Yes price: ${yes_price:.2f} (50%)")
    print(f"  No price:  ${no_price:.2f} (50%)")
    print(f"  Total:     ${total_cost:.2f} (100%)")
    print()
    print("Your Strategy:")
    print(f"  1. Buy 1 Yes contract for ${yes_price:.2f}")
    print(f"  2. Buy 1 No contract for ${no_price:.2f}")
    print(f"  3. Total investment: ${total_cost:.2f}")
    print()
    print("Outcome Analysis:")
    print(f"  If YES wins: You get $1.00 (from Yes contract)")
    print(f"  If NO wins:  You get $1.00 (from No contract)")
    print(f"  Either way, you break even (profit: ${profit:.2f})")
    print()
    print("⚖️  PERFECTLY EFFICIENT - No profit, no loss")
    print()
    
    # Example 4: Large arbitrage opportunity
    print("\n" + "=" * 70)
    print("EXAMPLE 4: Large Arbitrage (Rare but Possible)")
    print("-" * 70)
    yes_price = 0.42
    no_price = 0.45
    total_cost = yes_price + no_price
    payout = 1.00
    profit = payout - total_cost
    profit_pct = (profit / total_cost) * 100
    
    print(f"Market: 'Hypothetical large inefficiency'")
    print(f"  Yes price: ${yes_price:.2f} (42%)")
    print(f"  No price:  ${no_price:.2f} (45%)")
    print(f"  Total:     ${total_cost:.2f} (87%)")
    print()
    print("Your Strategy:")
    print(f"  1. Buy 1 Yes contract for ${yes_price:.2f}")
    print(f"  2. Buy 1 No contract for ${no_price:.2f}")
    print(f"  3. Total investment: ${total_cost:.2f}")
    print()
    print("Outcome Analysis:")
    print(f"  If YES wins: You get $1.00 (from Yes contract)")
    print(f"  If NO wins:  You get $1.00 (from No contract)")
    print(f"  Either way, you profit: ${profit:.2f} ({profit_pct:.2f}%)")
    print()
    print("🎯 EXCELLENT ARBITRAGE OPPORTUNITY!")
    print()
    
    # Scaling example
    print("\n" + "=" * 70)
    print("SCALING YOUR ARBITRAGE PROFITS")
    print("-" * 70)
    print()
    print("Using Example 1 (3.09% profit per trade):")
    print()
    
    investments = [100, 1000, 10000]
    for investment in investments:
        profit = investment * 0.0309
        print(f"  Invest ${investment:,}: Guaranteed profit = ${profit:.2f}")
    
    print()
    print("Note: Larger investments require:")
    print("  - Sufficient market liquidity")
    print("  - Fast execution before prices change")
    print("  - Careful risk management")
    print()
    
    # Key takeaways
    print("\n" + "=" * 70)
    print("KEY TAKEAWAYS")
    print("-" * 70)
    print()
    print("✓ Arbitrage exists when: Yes% + No% < 100%")
    print("✓ Your profit = 100% - (Yes% + No%)")
    print("✓ This is RISK-FREE profit (you win either way)")
    print("✓ Opportunities are rare because markets are usually efficient")
    print("✓ When found, they're often small (0.5% - 3%)")
    print("✓ Act fast - other traders will spot and eliminate the opportunity")
    print()
    print("=" * 70)


if __name__ == "__main__":
    demonstrate_arbitrage()
    
    print("\n\n")
    print("READY TO FIND REAL OPPORTUNITIES?")
    print("-" * 70)
    print("Run the actual detector with:")
    print()
    print("  python kalshi_arbitrage.py --scan-once")
    print()
    print("This will scan Kalshi's live markets for arbitrage opportunities!")
    print()
