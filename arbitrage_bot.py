import kalshi_python
from kalshi_python.rest import ApiException
import time
import os
import sys

def get_active_markets():
    config = kalshi_python.Configuration()
    client = kalshi_python.ApiClient(config)
    markets_api = kalshi_python.MarketsApi(client)
    
    all_markets = []
    cursor = None
    
    print("Fetching active markets...", file=sys.stderr)
    page_count = 0
    while True:
        try:
            response = markets_api.get_markets(limit=200, cursor=cursor)
            
            if response.markets:
                all_markets.extend(response.markets)
            
            cursor = response.cursor
            if not cursor:
                break
            
            # Rate limit prevention
            time.sleep(0.1)
            
        except ApiException as e:
            if e.status == 429:
                print("Rate limit hit. Sleeping for 2 seconds...", file=sys.stderr)
                time.sleep(2)
                continue
            print(f"Error fetching markets: {e}", file=sys.stderr)
            break
        except Exception as e:
            # Catch Pydantic validation errors (e.g. unknown enum values)
            print(f"Unexpected error: {e}", file=sys.stderr)
            break
            
    return all_markets

def find_arbitrage(markets):
    opportunities = []
    markets_with_liquidity = 0
    min_cost = float('inf')
    best_market = None

    for m in markets:
        yes_ask = m.yes_ask
        no_ask = m.no_ask
        
        if not yes_ask or not no_ask:
            continue
            
        markets_with_liquidity += 1
        total_cost = yes_ask + no_ask
        
        if total_cost < min_cost:
            min_cost = total_cost
            best_market = m
        
        if total_cost < 100:
            profit = 100 - total_cost
            roi = (profit / total_cost) * 100
            
            opp = {
                "ticker": m.ticker,
                "event_ticker": m.event_ticker,
                "title": m.title,
                "subtitle": m.subtitle,
                "yes_price": yes_ask,
                "no_price": no_ask,
                "total_cost": total_cost,
                "profit_cents": profit,
                "roi_pct": roi,
                "url": f"https://kalshi.com/markets/{m.event_ticker}" 
            }
            opportunities.append(opp)
            
    if not opportunities:
        print("No arbitrage opportunities found at this moment.")
        print(f"Stats: Checked {len(markets)} markets. {markets_with_liquidity} had liquidity.")
        if best_market:
            print(f"Best spread found: {min_cost} cents")
            print(f"Market: {best_market.title} ({best_market.subtitle})")
            
    return opportunities

def main():
    start_time = time.time()
    markets = get_active_markets()
    print(f"Scanned {len(markets)} active markets in {time.time() - start_time:.2f} seconds.")
    
    opportunities = find_arbitrage(markets)
    
    if opportunities:
        print(f"\nFOUND {len(opportunities)} ARBITRAGE OPPORTUNITIES:\n")
        opportunities.sort(key=lambda x: x['roi_pct'], reverse=True)
        
        for i, opp in enumerate(opportunities, 1):
            print(f"{i}. {opp['title']} ({opp['subtitle']})")
            print(f"   Ticker: {opp['ticker']}")
            print(f"   Buy Yes: {opp['yes_price']}¢ | Buy No: {opp['no_price']}¢")
            print(f"   Total Cost: {opp['total_cost']}¢")
            print(f"   Profit: {opp['profit_cents']}¢ (ROI: {opp['roi_pct']:.2f}%)")
            print(f"   Link: {opp['url']}")
            print("-" * 60)

if __name__ == "__main__":
    main()
