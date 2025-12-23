# Quick Start Guide

## Installation

```bash
pip install -r requirements.txt
```

## Basic Usage

### 1. Test with Example Data (No API needed)

```bash
python3 example_usage.py
```

This will show you how the arbitrage detection works with example prices.

### 2. Single Scan of Real Markets

```bash
python3 kalshi_arbitrage.py --single-scan
```

### 3. Continuous Monitoring

```bash
python3 kalshi_arbitrage.py
```

This will scan markets every 60 seconds and alert you to arbitrage opportunities.

## Example Output

When an arbitrage opportunity is found, you'll see:

```
🎯 Found 1 arbitrage opportunity(ies)!
================================================================================

Market: Will Bitcoin reach $100k by end of 2024?
Ticker: BTC-100K-2024
Yes Price: $48.00
No Price: $49.00
Combined Odds: 97.00%
Profit Margin: 3.00%

Optimal Bet Allocation (for $100 capital):
  Yes Bet: $49.48
  No Bet: $50.52
  Total Investment: $100.00
  Guaranteed Profit: $3.09
```

## How Arbitrage Works

When **Yes price + No price < 100%**, you can:

1. Bet on both sides with calculated amounts
2. Guarantee profit regardless of outcome
3. The profit margin = 100% - (Yes% + No%)

Example: Yes=48%, No=49% → 3% guaranteed profit

## Next Steps

1. Get Kalshi API credentials from your account settings
2. Add credentials via `--api-key` and `--api-secret` flags
3. Adjust `--min-profit` threshold based on your risk tolerance
4. Consider implementing automatic order execution (requires additional API integration)

## Important Notes

- Arbitrage opportunities are rare and may disappear quickly
- Always verify prices before placing bets
- Consider transaction fees and execution delays
- Test thoroughly before using real money
