#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kalshi Arbitrage Detection & Trading Tool

A command-line tool for detecting and trading arbitrage opportunities
on Kalshi prediction markets.

Usage:
    python main.py scan          # Scan for opportunities once
    python main.py monitor       # Continuously monitor for opportunities
    python main.py auto          # Auto-trade opportunities (dry run by default)
    python main.py demo          # Run with demo data (no API credentials needed)
"""

import os
import sys
import argparse
from dotenv import load_dotenv

# Add color support
try:
    from colorama import init, Fore, Style
    init()
    HAS_COLOR = True
except ImportError:
    HAS_COLOR = False
    class Fore:
        GREEN = RED = YELLOW = CYAN = MAGENTA = WHITE = RESET = ""
    class Style:
        BRIGHT = RESET_ALL = ""

from kalshi_client import KalshiClient, DemoKalshiClient
from arbitrage_detector import ArbitrageDetector, format_opportunity, format_trade_plan
from trade_executor import TradeExecutor, AutoTrader


def print_banner():
    """Print the application banner."""
    banner = f"""
{Fore.CYAN}{Style.BRIGHT}
╔═══════════════════════════════════════════════════════════════════════╗
║                                                                       ║
║   ██╗  ██╗ █████╗ ██╗     ███████╗██╗  ██╗██╗                        ║
║   ██║ ██╔╝██╔══██╗██║     ██╔════╝██║  ██║██║                        ║
║   █████╔╝ ███████║██║     ███████╗███████║██║                        ║
║   ██╔═██╗ ██╔══██║██║     ╚════██║██╔══██║██║                        ║
║   ██║  ██╗██║  ██║███████╗███████║██║  ██║██║                        ║
║   ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝╚═╝  ╚═╝╚═╝                        ║
║                                                                       ║
║   {Fore.WHITE}ARBITRAGE DETECTION SYSTEM{Fore.CYAN}                                       ║
║   {Fore.YELLOW}Find & Profit from Market Inefficiencies{Fore.CYAN}                          ║
║                                                                       ║
╚═══════════════════════════════════════════════════════════════════════╝
{Style.RESET_ALL}
"""
    print(banner)


def print_explanation():
    """Print explanation of how arbitrage works."""
    print(f"""
{Fore.WHITE}{Style.BRIGHT}📚 HOW KALSHI ARBITRAGE WORKS{Style.RESET_ALL}
{Fore.WHITE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{Style.RESET_ALL}

{Fore.CYAN}In a prediction market:{Style.RESET_ALL}
  • You can bet on {Fore.GREEN}YES{Style.RESET_ALL} (event happens) or {Fore.RED}NO{Style.RESET_ALL} (event doesn't happen)
  • Prices are in cents (1¢ to 99¢) representing probability
  • Winner receives {Fore.YELLOW}$1.00 (100¢){Style.RESET_ALL} per contract

{Fore.CYAN}Normal market (no arbitrage):{Style.RESET_ALL}
  • YES costs 55¢ + NO costs 48¢ = {Fore.RED}103¢{Style.RESET_ALL} (> 100¢)
  • House edge of 3%

{Fore.CYAN}Arbitrage opportunity:{Style.RESET_ALL}
  • YES costs 48¢ + NO costs 49¢ = {Fore.GREEN}97¢{Style.RESET_ALL} (< 100¢)
  • Buy BOTH sides for 97¢
  • One MUST win, paying you 100¢
  • {Fore.GREEN}{Style.BRIGHT}GUARANTEED PROFIT: 3¢ (3.09%){Style.RESET_ALL}

{Fore.WHITE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{Style.RESET_ALL}
""")


def get_client(use_demo: bool = False) -> KalshiClient | DemoKalshiClient:
    """
    Create and return a Kalshi client.
    
    Args:
        use_demo: Use demo client with fake data
        
    Returns:
        Configured client
    """
    if use_demo:
        print(f"{Fore.YELLOW}📊 Using DEMO mode with sample data{Style.RESET_ALL}\n")
        return DemoKalshiClient()
    
    # Load environment variables
    load_dotenv()
    
    email = os.getenv("KALSHI_EMAIL")
    password = os.getenv("KALSHI_PASSWORD")
    
    if not email or not password:
        print(f"{Fore.RED}❌ Error: Kalshi credentials not found!{Style.RESET_ALL}")
        print(f"\n   Please set KALSHI_EMAIL and KALSHI_PASSWORD in your .env file")
        print(f"   Or copy .env.example to .env and fill in your credentials")
        print(f"\n   Alternatively, use --demo flag to test with sample data")
        sys.exit(1)
    
    # Check if using production API
    api_base = os.getenv("KALSHI_API_BASE", "")
    use_demo_api = "elections" not in api_base.lower()
    
    if use_demo_api:
        print(f"{Fore.YELLOW}🔧 Using Kalshi DEMO API{Style.RESET_ALL}")
    else:
        print(f"{Fore.GREEN}🔴 Using Kalshi PRODUCTION API{Style.RESET_ALL}")
    
    client = KalshiClient(email, password, use_demo=use_demo_api)
    return client


def cmd_scan(args):
    """Scan for arbitrage opportunities once."""
    print(f"\n{Fore.CYAN}🔍 Scanning for arbitrage opportunities...{Style.RESET_ALL}\n")
    
    client = get_client(args.demo)
    detector = ArbitrageDetector(client, min_profit_percent=args.min_profit)
    
    opportunities = detector.scan_all_markets(limit=args.limit)
    
    if not opportunities:
        print(f"{Fore.YELLOW}No arbitrage opportunities found at this time.{Style.RESET_ALL}")
        print(f"\nThis is normal - arbitrage opportunities are rare and fleeting.")
        print(f"Try running the monitor command to watch for opportunities over time.")
        return
    
    print(f"{Fore.GREEN}{Style.BRIGHT}🎯 Found {len(opportunities)} arbitrage opportunities!{Style.RESET_ALL}\n")
    
    for opp in opportunities:
        print(format_opportunity(opp))
        
        if args.calculate:
            trade = opp.calculate_trade(args.investment)
            print(format_trade_plan(trade))


def cmd_monitor(args):
    """Continuously monitor for arbitrage opportunities."""
    print(f"\n{Fore.CYAN}👀 Starting continuous monitoring...{Style.RESET_ALL}")
    print(f"   Press Ctrl+C to stop\n")
    
    client = get_client(args.demo)
    detector = ArbitrageDetector(client, min_profit_percent=args.min_profit)
    
    import time
    scan_count = 0
    total_opportunities = 0
    
    try:
        while True:
            scan_count += 1
            print(f"\n{Fore.WHITE}━━━ Scan #{scan_count} at {time.strftime('%H:%M:%S')} ━━━{Style.RESET_ALL}")
            
            opportunities = detector.scan_all_markets(limit=args.limit)
            
            if opportunities:
                total_opportunities += len(opportunities)
                print(f"{Fore.GREEN}🎯 Found {len(opportunities)} opportunities!{Style.RESET_ALL}")
                
                for opp in opportunities:
                    print(f"\n  {Fore.YELLOW}• {opp.market.ticker}{Style.RESET_ALL}")
                    print(f"    {opp.market.title}")
                    print(f"    YES: {opp.yes_cost}¢ + NO: {opp.no_cost}¢ = {opp.total_cost}¢")
                    print(f"    {Fore.GREEN}Profit: {opp.profit_percent:.2f}%{Style.RESET_ALL}")
            else:
                print(f"{Fore.WHITE}   No opportunities found{Style.RESET_ALL}")
            
            time.sleep(args.interval)
            
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}⏹️  Monitoring stopped{Style.RESET_ALL}")
        print(f"   Total scans: {scan_count}")
        print(f"   Opportunities found: {total_opportunities}")


def cmd_auto(args):
    """Run automatic arbitrage trading."""
    print(f"\n{Fore.MAGENTA}🤖 Starting Auto-Trader...{Style.RESET_ALL}")
    
    if not args.execute:
        print(f"{Fore.YELLOW}   Running in DRY RUN mode (no real trades){Style.RESET_ALL}")
        print(f"   Use --execute flag to enable real trading")
    else:
        print(f"{Fore.RED}{Style.BRIGHT}   ⚠️  LIVE TRADING ENABLED!{Style.RESET_ALL}")
        response = input(f"\n   Are you sure you want to trade with real money? (yes/no): ")
        if response.lower() != "yes":
            print(f"\n{Fore.YELLOW}Cancelled.{Style.RESET_ALL}")
            return
    
    client = get_client(args.demo)
    
    trader = AutoTrader(
        client=client,
        min_profit_percent=args.min_profit,
        max_position_dollars=args.max_position,
        dry_run=not args.execute
    )
    
    trader.run(
        interval_seconds=args.interval,
        max_scans=args.max_scans
    )


def cmd_demo(args):
    """Run demo with sample data to show how it works."""
    print_explanation()
    
    print(f"{Fore.CYAN}Running demo with sample market data...{Style.RESET_ALL}\n")
    
    # Use demo client
    client = DemoKalshiClient()
    detector = ArbitrageDetector(client, min_profit_percent=0.5)
    
    opportunities = detector.scan_all_markets()
    
    print(f"{Fore.WHITE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{Style.RESET_ALL}")
    print(f"{Fore.WHITE}SAMPLE MARKETS (Demo Data){Style.RESET_ALL}")
    print(f"{Fore.WHITE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{Style.RESET_ALL}\n")
    
    all_markets = client.get_markets()
    
    from tabulate import tabulate
    
    table_data = []
    for m in all_markets:
        total = m.yes_ask + m.no_ask
        is_arb = "✅ YES" if total < 100 else "❌ NO"
        profit = f"{100 - total}¢" if total < 100 else "-"
        
        table_data.append([
            m.ticker[:25],
            f"{m.yes_ask}¢",
            f"{m.no_ask}¢",
            f"{total}¢",
            is_arb,
            profit
        ])
    
    print(tabulate(
        table_data,
        headers=["Market", "YES Ask", "NO Ask", "Total", "Arbitrage?", "Profit"],
        tablefmt="rounded_grid"
    ))
    
    if opportunities:
        print(f"\n{Fore.GREEN}{Style.BRIGHT}🎯 DETECTED ARBITRAGE OPPORTUNITIES:{Style.RESET_ALL}\n")
        
        for opp in opportunities:
            print(format_opportunity(opp))
            trade = opp.calculate_trade(100)  # $100 investment example
            print(format_trade_plan(trade))
    
    print(f"\n{Fore.CYAN}To use with real Kalshi data:{Style.RESET_ALL}")
    print(f"  1. Create a .env file with your Kalshi credentials")
    print(f"  2. Run: python main.py scan")
    print(f"\n")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Kalshi Arbitrage Detection & Trading Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py demo              Run demo with sample data
  python main.py scan              Scan for opportunities once
  python main.py scan --calculate  Show trade calculations
  python main.py monitor           Continuously monitor markets
  python main.py auto --dry-run    Auto-trade in simulation mode
        """
    )
    
    # Global arguments
    parser.add_argument("--demo", action="store_true",
                        help="Use demo data instead of real API")
    parser.add_argument("--min-profit", type=float, default=0.5,
                        help="Minimum profit percentage to report (default: 0.5)")
    parser.add_argument("--limit", type=int, default=500,
                        help="Maximum markets to scan (default: 500)")
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Scan command
    scan_parser = subparsers.add_parser("scan", help="Scan for opportunities once")
    scan_parser.add_argument("--calculate", "-c", action="store_true",
                             help="Show trade calculations for each opportunity")
    scan_parser.add_argument("--investment", "-i", type=float, default=100,
                             help="Investment amount for calculations (default: $100)")
    
    # Monitor command
    monitor_parser = subparsers.add_parser("monitor", help="Continuously monitor for opportunities")
    monitor_parser.add_argument("--interval", "-n", type=float, default=10,
                                help="Seconds between scans (default: 10)")
    
    # Auto command
    auto_parser = subparsers.add_parser("auto", help="Automatic arbitrage trading")
    auto_parser.add_argument("--execute", action="store_true",
                             help="Execute real trades (default is dry run)")
    auto_parser.add_argument("--max-position", type=float, default=100,
                             help="Maximum investment per trade (default: $100)")
    auto_parser.add_argument("--interval", type=float, default=5,
                             help="Seconds between scans (default: 5)")
    auto_parser.add_argument("--max-scans", type=int, default=None,
                             help="Maximum number of scans before stopping")
    
    # Demo command
    demo_parser = subparsers.add_parser("demo", help="Run demo with sample data")
    
    args = parser.parse_args()
    
    print_banner()
    
    if args.command == "scan":
        cmd_scan(args)
    elif args.command == "monitor":
        cmd_monitor(args)
    elif args.command == "auto":
        cmd_auto(args)
    elif args.command == "demo" or args.command is None:
        cmd_demo(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
