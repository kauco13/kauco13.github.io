# Kalshi Arbitrage Detection Algorithm

An automated system to detect arbitrage opportunities in Kalshi prediction markets where the combined odds of Yes and No don't equal 100%, allowing for risk-free profit.

## How It Works

In prediction markets, arbitrage opportunities occur when:
- **Yes price + No price < 100%** (or 100 cents)

When this happens, you can bet on both sides and guarantee a profit regardless of the outcome.

### Example

If a market has:
- Yes price: 48 cents (48%)
- No price: 49 cents (49%)
- Combined: 97 cents (97%)

You can bet:
- $49.48 on Yes
- $48.48 on No
- Total investment: $97.96

**If Yes wins:** You get $103.08 (49.48 / 0.48), profit = $5.12
**If No wins:** You get $98.94 (48.48 / 0.49), profit = $0.98

The algorithm calculates optimal bet sizes to maximize guaranteed profit.

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Get Kalshi API Credentials

1. Sign up for a Kalshi account at [kalshi.com](https://kalshi.com)
2. Navigate to your account settings and generate API credentials
3. Copy your API key and secret

### 3. Configure (Optional)

Copy the example config file and add your credentials:

```bash
cp config.example.json config.json
```

Then edit `config.json` with your API credentials.

Alternatively, you can pass credentials via command line arguments.

## Usage

### Single Scan

Run a one-time scan of current markets:

```bash
python kalshi_arbitrage.py --single-scan
```

### Continuous Monitoring

Monitor markets continuously (default: scans every 60 seconds):

```bash
python kalshi_arbitrage.py
```

### Custom Options

```bash
# Set minimum profit threshold (default: 1%)
python kalshi_arbitrage.py --min-profit 0.02

# Change scan interval (default: 60 seconds)
python kalshi_arbitrage.py --scan-interval 30

# With API credentials
python kalshi_arbitrage.py --api-key YOUR_KEY --api-secret YOUR_SECRET
```

### Command Line Arguments

- `--api-key`: Your Kalshi API key (optional for public endpoints)
- `--api-secret`: Your Kalshi API secret (optional for public endpoints)
- `--min-profit`: Minimum profit threshold as decimal (default: 0.01 = 1%)
- `--scan-interval`: Seconds between scans (default: 60)
- `--single-scan`: Run a single scan instead of continuous monitoring

## Output Example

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
  Yes Bet: $50.52
  No Bet: $49.48
  Total Investment: $100.00
  Guaranteed Profit: $3.09
--------------------------------------------------------------------------------
```

## Important Notes

### API Rate Limiting

The script includes rate limiting to be respectful to Kalshi's API. If you encounter rate limit errors, increase the delay between requests.

### Market Liquidity

Arbitrage opportunities may be small or disappear quickly. The algorithm calculates optimal bet sizes, but actual execution depends on:
- Market liquidity
- Order execution speed
- Transaction fees

### Risk Considerations

1. **Execution Risk**: Prices may change between detection and execution
2. **Liquidity Risk**: Large bets may move the market
3. **API Reliability**: Network issues could affect detection
4. **Fees**: Kalshi may charge trading fees that reduce profit

### Legal and Ethical

- Ensure you comply with Kalshi's Terms of Service
- Arbitrage trading is legal but may be restricted by platform rules
- Be aware of any trading limits or restrictions

## How the Algorithm Works

1. **Market Scanning**: Fetches active markets from Kalshi API
2. **Price Extraction**: Gets current Yes/No prices from orderbook or market data
3. **Arbitrage Detection**: Calculates if Yes + No < 100%
4. **Profit Calculation**: Determines profit margin
5. **Optimal Allocation**: Calculates bet sizes to maximize guaranteed profit
6. **Reporting**: Displays opportunities with detailed metrics

## Future Enhancements

Potential improvements:
- Automatic order execution (requires API integration)
- Historical opportunity tracking
- Alert system (email/SMS/Telegram)
- Multi-market portfolio optimization
- Real-time WebSocket monitoring
- Database logging of opportunities

## Troubleshooting

### "No markets found"
- Check your internet connection
- Verify Kalshi API is accessible
- Markets may be closed (try different status filter)

### "Error fetching markets"
- Verify API credentials if using authenticated endpoints
- Check API rate limits
- Ensure you're using the correct API endpoint

### No arbitrage opportunities found
- Arbitrage opportunities are rare
- Try lowering the `--min-profit` threshold
- Monitor during high volatility periods

## License

This project is provided as-is for educational purposes. Use at your own risk.

## Disclaimer

This software is for educational purposes only. Trading involves risk, and past performance does not guarantee future results. Always do your own research and comply with all applicable laws and regulations.
