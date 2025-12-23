#!/usr/bin/env python3
"""
Interactive Arbitrage Calculator

Test different price scenarios to see if they represent arbitrage opportunities.
"""

def calculate_arbitrage(yes_price, no_price):
    """Calculate arbitrage details from Yes and No prices."""
    total_cost = yes_price + no_price
    payout = 100  # cents
    profit = payout - total_cost
    profit_pct = (profit / total_cost) * 100 if total_cost > 0 else 0
    
    return {
        'total_cost': total_cost,
        'profit': profit,
        'profit_pct': profit_pct,
        'is_arbitrage': profit > 0
    }


def format_result(yes_price, no_price):
    """Format and display arbitrage calculation results."""
    result = calculate_arbitrage(yes_price, no_price)
    
    print(f"\n{'='*60}")
    print(f"Yes Price: {yes_price}¢ (${yes_price/100:.2f})")
    print(f"No Price:  {no_price}¢ (${no_price/100:.2f})")
    print(f"Total:     {result['total_cost']}¢ (${result['total_cost']/100:.2f})")
    print(f"{'-'*60}")
    
    if result['is_arbitrage']:
        print(f"✅ ARBITRAGE OPPORTUNITY!")
        print(f"   Profit: {result['profit']}¢ (${result['profit']/100:.2f})")
        print(f"   Return: {result['profit_pct']:.2f}%")
        print(f"\n   Strategy: Buy both Yes and No")
        print(f"   Investment: ${result['total_cost']/100:.2f}")
        print(f"   Guaranteed payout: $1.00")
        print(f"   Guaranteed profit: ${result['profit']/100:.2f}")
    elif result['profit'] == 0:
        print(f"⚖️  BREAK EVEN - No profit, no loss")
        print(f"   Total cost equals payout (100¢)")
    else:
        print(f"❌ NO ARBITRAGE - Would lose money")
        print(f"   Loss: {abs(result['profit'])}¢ (${abs(result['profit'])/100:.2f})")
        print(f"   Total cost > payout")
    
    print(f"{'='*60}\n")


def test_scenarios():
    """Test various price scenarios."""
    print("\n" + "="*60)
    print("TESTING VARIOUS PRICE SCENARIOS")
    print("="*60)
    
    scenarios = [
        (48, 49, "Small arbitrage (typical)"),
        (45, 50, "Moderate arbitrage"),
        (40, 45, "Large arbitrage (rare)"),
        (50, 50, "Perfect efficiency"),
        (51, 52, "Overpriced (no arbitrage)"),
        (30, 65, "Highly imbalanced market"),
    ]
    
    for yes_price, no_price, description in scenarios:
        print(f"\nScenario: {description}")
        format_result(yes_price, no_price)
        input("Press Enter to continue...")


def interactive_mode():
    """Interactive calculator mode."""
    print("\n" + "="*60)
    print("INTERACTIVE ARBITRAGE CALCULATOR")
    print("="*60)
    print("\nEnter Yes and No prices to check for arbitrage opportunities.")
    print("Prices should be in cents (0-100).")
    print("Type 'quit' to exit.\n")
    
    while True:
        try:
            yes_input = input("Enter Yes price (in cents, 0-100): ").strip()
            if yes_input.lower() in ['quit', 'exit', 'q']:
                break
            
            no_input = input("Enter No price (in cents, 0-100): ").strip()
            if no_input.lower() in ['quit', 'exit', 'q']:
                break
            
            yes_price = float(yes_input)
            no_price = float(no_input)
            
            if not (0 <= yes_price <= 100) or not (0 <= no_price <= 100):
                print("⚠️  Prices must be between 0 and 100 cents!")
                continue
            
            format_result(yes_price, no_price)
            
            # Show scaling
            result = calculate_arbitrage(yes_price, no_price)
            if result['is_arbitrage']:
                print("Profit at different investment levels:")
                for investment in [100, 1000, 10000]:
                    contracts = investment / result['total_cost']
                    profit = contracts * result['profit']
                    print(f"  ${investment:,} → ${profit:.2f} profit")
                print()
        
        except ValueError:
            print("⚠️  Please enter valid numbers!\n")
        except KeyboardInterrupt:
            print("\nExiting...")
            break


def main():
    """Main function."""
    import sys
    
    print("\n" + "="*60)
    print("KALSHI ARBITRAGE CALCULATOR")
    print("="*60)
    print("\nWhat would you like to do?\n")
    print("1. Test example scenarios")
    print("2. Interactive calculator")
    print("3. Both")
    print("\n0. Exit")
    
    choice = input("\nEnter choice (0-3): ").strip()
    
    if choice == '1':
        test_scenarios()
    elif choice == '2':
        interactive_mode()
    elif choice == '3':
        test_scenarios()
        interactive_mode()
    elif choice == '0':
        print("Goodbye!")
        sys.exit(0)
    else:
        print("Invalid choice!")
        sys.exit(1)
    
    print("\nThank you for using the Kalshi Arbitrage Calculator!")


if __name__ == "__main__":
    main()
