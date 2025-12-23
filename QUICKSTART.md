# Quick Start Guide

Welcome to the Kalshi Arbitrage Detector! This guide will get you up and running in minutes.

## What You Need to Know

This algorithm finds "arbitrage opportunities" on Kalshi - situations where you can bet on BOTH sides of a market and guarantee a profit no matter what happens.

**Example**: If Yes is 48¢ and No is 49¢ (total 97¢), you can buy both for 97¢ and win $1.00 either way = 3¢ guaranteed profit!

## Step 1: Understand How It Works (2 minutes)

Run the demo to see examples of arbitrage:

```bash
python3 demo_arbitrage_simulation.py
```

This shows you exactly how the math works with different scenarios.

## Step 2: Scan for Real Opportunities (1 minute)

Run a single scan to see if there are any current arbitrage opportunities:

```bash
python3 kalshi_arbitrage.py --scan-once
```

This will:
- Connect to Kalshi's public API
- Scan all open markets
- Identify any arbitrage opportunities
- Save results to `arbitrage_opportunities.json`
- Create a log file `kalshi_arbitrage.log`

## Step 3: Monitor Continuously (Optional)

To continuously monitor for opportunities every 60 seconds:

```bash
python3 kalshi_arbitrage.py
```

Press `Ctrl+C` to stop monitoring.

## Customizing Your Search

### Adjust the scan interval
```bash
python3 kalshi_arbitrage.py --interval 30
```
Scans every 30 seconds instead of 60.

### Set a higher minimum profit threshold
```bash
python3 kalshi_arbitrage.py --min-profit 2.0
```
Only shows opportunities with at least 2% profit.

### Scan once with custom settings
```bash
python3 kalshi_arbitrage.py --scan-once --min-profit 1.0
```

## Reading the Results

When an opportunity is found, you'll see output like this:

```
ARBITRAGE FOUND! MARKET-TICKER: Market Title
  Yes: $0.48 | No: $0.49
  Total Cost: $0.97
  Guaranteed Profit: $0.03 (3.09%)
```

All opportunities are also saved to `arbitrage_opportunities.json` with timestamps.

## Important Notes

### About Arbitrage Opportunities

- **Rare**: Most markets are efficient (Yes% + No% ≈ 100%)
- **Small**: When found, profits are often 0.5% - 3%
- **Fast**: Other traders spot them quickly, so they disappear fast
- **Real**: They do exist and represent genuine risk-free profit

### Current Limitations

The current implementation:
- Uses **public API** only (no authentication required)
- **Demo mode** by default (doesn't place actual trades)
- Scans at regular intervals (not real-time websocket)

### For Automated Trading

If you want to automatically execute trades (NOT RECOMMENDED initially):

1. Create a Kalshi account at https://kalshi.com
2. Run with your credentials:
```bash
python3 kalshi_arbitrage.py --email your-email@example.com --password your-password
```

⚠️ **WARNING**: Only use `--auto-execute` when you're absolutely sure you understand the risks!

## Troubleshooting

### No opportunities found?
This is normal! Try:
- Running multiple scans at different times
- Lowering the `--min-profit` threshold to 0.1
- Monitoring continuously for longer periods

### Connection errors?
- Check your internet connection
- Kalshi API might be experiencing issues
- Try again in a few minutes

### Want to learn more?
- Read the full `README.md` for detailed documentation
- Check `kalshi_arbitrage.log` for detailed execution logs
- Visit Kalshi's API docs: https://trading-api.readme.io/

## Next Steps

1. ✅ Run `python3 demo_arbitrage_simulation.py` to understand the concept
2. ✅ Run `python3 kalshi_arbitrage.py --scan-once` to scan for real opportunities
3. ✅ Monitor the `arbitrage_opportunities.json` file for results
4. ✅ Experiment with different `--min-profit` and `--interval` settings
5. ⚠️ Only consider live trading after thorough testing

## Questions?

Check the main `README.md` for comprehensive documentation, or review the code in `kalshi_arbitrage.py` - it's well-commented!

Happy arbitrage hunting! 🎯
