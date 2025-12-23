# Kalshi Arbitrage Detection Algorithm

An automated system for detecting and executing arbitrage opportunities on Kalshi prediction markets.

## What is Arbitrage?

In prediction markets, arbitrage occurs when the sum of the probabilities for all outcomes doesn't equal 100%. For example:

- **Yes** is trading at **48%** ($0.48)
- **No** is trading at **49%** ($0.49)
- **Total**: 97% ($0.97)

You can bet on both outcomes for a total cost of $0.97 and are guaranteed to win $1.00, netting a **3% profit** ($0.03) regardless of the outcome!

## Features

- 🔍 **Real-time Market Scanning**: Continuously monitors Kalshi markets for arbitrage opportunities
- 📊 **Profit Calculation**: Automatically calculates profit percentage for each opportunity
- 💰 **Automated Trading**: Optional auto-execution of arbitrage trades (with authentication)
- 📝 **Logging**: Comprehensive logging of all opportunities and trades
- 🔒 **Demo Mode**: Test the algorithm without risking real money
- ⚙️ **Configurable**: Adjust minimum profit thresholds and scan intervals

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Configure your settings** (optional):
```bash
cp config.example.env .env
# Edit .env with your credentials
```

## Usage

### Quick Start - Scan Once

Run a single scan to see if there are any current arbitrage opportunities:

```bash
python kalshi_arbitrage.py --scan-once
```

### Continuous Monitoring

Monitor markets continuously (checks every 60 seconds by default):

```bash
python kalshi_arbitrage.py
```

### Custom Settings

Scan every 30 seconds with a minimum 1% profit threshold:

```bash
python kalshi_arbitrage.py --interval 30 --min-profit 1.0
```

### With Authentication (for trading)

To actually execute trades, you'll need to provide your Kalshi credentials:

```bash
python kalshi_arbitrage.py --email your-email@example.com --password your-password --demo-mode
```

**Warning**: Remove `--demo-mode` only when you're ready to execute real trades!

### Auto-Execute Arbitrage Trades

**⚠️ Use with caution - this will automatically place real trades!**

```bash
python kalshi_arbitrage.py --email your-email@example.com --password your-password --auto-execute
```

## Command-Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--scan-once` | Scan once and exit (don't monitor continuously) | False |
| `--interval` | Scan interval in seconds | 60 |
| `--min-profit` | Minimum profit percentage threshold | 0.5 |
| `--email` | Kalshi account email | None |
| `--password` | Kalshi account password | None |
| `--demo-mode` | Run in demo mode (no actual trades) | True |
| `--auto-execute` | Automatically execute arbitrage trades | False |

## How It Works

1. **Fetch Markets**: The algorithm fetches all open markets from Kalshi's API
2. **Get Orderbook Data**: For each market, it retrieves the current orderbook (bids/asks)
3. **Calculate Arbitrage**: It checks if `Yes Price + No Price < 100`
4. **Identify Opportunities**: If an arbitrage exists and meets the minimum profit threshold, it's flagged
5. **Execute (Optional)**: If auto-execute is enabled and authentication is provided, it places both Yes and No orders
6. **Log Results**: All opportunities are logged to both console and `arbitrage_opportunities.json`

## Example Output

```
2025-12-23 10:15:32 - INFO - Starting continuous monitoring (interval: 60s, min profit: 0.5%)
2025-12-23 10:15:32 - INFO - Scanning markets for arbitrage opportunities...
2025-12-23 10:15:35 - INFO - Fetched 248 markets from Kalshi
2025-12-23 10:15:42 - INFO - ARBITRAGE FOUND! PRES-2024: Will Trump win 2024 election?
  Yes: $0.48 | No: $0.49
  Total Cost: $0.97
  Guaranteed Profit: $0.03 (3.09%)
2025-12-23 10:15:45 - INFO - Found 1 arbitrage opportunities!
2025-12-23 10:15:45 - INFO - Saved 1 opportunities to arbitrage_opportunities.json
```

## Output Files

- **`kalshi_arbitrage.log`**: Detailed log of all operations
- **`arbitrage_opportunities.json`**: JSON file containing all detected opportunities with timestamps

## API Rate Limits

Kalshi has API rate limits. The script includes built-in delays to avoid hitting these limits:
- 0.1 second delay between market checks
- Configurable scan intervals (default: 60 seconds)

## Important Notes

### Risk Disclaimer

- **Market Dynamics**: Prices can change rapidly. An arbitrage opportunity detected may disappear before execution.
- **Execution Risk**: There's no guarantee both sides of the trade will be filled at the expected prices.
- **Liquidity**: Some markets may have low liquidity, making it difficult to execute trades.
- **Platform Risk**: API issues or platform downtime could prevent trade execution.

### Best Practices

1. **Start in Demo Mode**: Always test with `--demo-mode` first
2. **Small Amounts**: Start with small trade sizes to test execution
3. **Monitor Closely**: Watch your first few automated trades carefully
4. **Set Conservative Thresholds**: Use higher minimum profit percentages (e.g., 2-3%) to account for execution risk
5. **Check Balance**: Ensure you have sufficient balance in your Kalshi account

## API Documentation

For more information about Kalshi's API, visit:
- [Kalshi API Documentation](https://trading-api.readme.io/reference/getting-started)
- [Kalshi Exchange](https://kalshi.com)

## Troubleshooting

### "Login failed" error
- Verify your email and password are correct
- Check if your account has API access enabled
- Try the demo API first

### "No arbitrage opportunities found"
- This is normal! Arbitrage opportunities are rare and quickly exploited
- Try lowering your `--min-profit` threshold
- Markets are usually efficient, so opportunities < 1% are more common

### Rate limit errors
- Increase the `--interval` parameter
- The script already includes delays, but you can add more if needed

## Contributing

Improvements and suggestions are welcome! Some ideas for enhancement:

- Add support for multi-outcome markets (not just Yes/No)
- Implement websocket connections for real-time price updates
- Add Telegram/Discord notifications for opportunities
- Create a web dashboard for monitoring
- Add backtesting capabilities

## License

This project is for educational purposes. Use at your own risk. Always comply with Kalshi's Terms of Service.

## Disclaimer

This software is provided "as is" without any warranty. The authors are not responsible for any financial losses incurred through the use of this algorithm. Trading involves risk, and you should never trade with money you cannot afford to lose.
