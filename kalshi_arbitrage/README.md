# Kalshi Arbitrage Detection System

A Python tool that automatically detects and optionally trades arbitrage opportunities on Kalshi prediction markets.

## 🎯 What is Arbitrage?

In prediction markets, you can bet on **YES** (event happens) or **NO** (event doesn't happen). Prices are in cents (1-99¢), representing probability.

**Normal Market (No Arbitrage):**
- YES costs 55¢ + NO costs 48¢ = **103¢** (> 100¢)
- The house has a 3% edge

**Arbitrage Opportunity:**
- YES costs 48¢ + NO costs 49¢ = **97¢** (< 100¢)
- Buy BOTH sides for 97¢
- One MUST win, paying you **100¢**
- **Guaranteed profit: 3¢ (3.09% ROI)**

These opportunities are rare and fleeting, caused by:
- Market inefficiencies
- Rapid price movements
- Low liquidity periods
- Different participants having different information

## 🚀 Quick Start

### 1. Clone and Install

```bash
cd kalshi_arbitrage
pip install -r requirements.txt
```

### 2. Run Demo (No API Key Needed)

```bash
python main.py demo
```

This shows you how the system works with sample data.

### 3. Set Up Your Kalshi Credentials

```bash
cp .env.example .env
# Edit .env with your Kalshi email and password
```

### 4. Scan for Real Opportunities

```bash
python main.py scan
```

## 📖 Usage

### Commands

| Command | Description |
|---------|-------------|
| `python main.py demo` | Run demo with sample data (no API key needed) |
| `python main.py scan` | Scan for arbitrage opportunities once |
| `python main.py monitor` | Continuously monitor for opportunities |
| `python main.py auto` | Auto-trade opportunities (dry run by default) |

### Options

```bash
# Scan with trade calculations
python main.py scan --calculate --investment 500

# Monitor with custom interval
python main.py monitor --interval 5 --min-profit 1.0

# Auto-trade with dry run (simulated)
python main.py auto --max-position 100 --min-profit 2.0

# Auto-trade for REAL (use with caution!)
python main.py auto --execute --max-position 50
```

### Global Options

| Option | Default | Description |
|--------|---------|-------------|
| `--demo` | false | Use demo data instead of real API |
| `--min-profit` | 0.5 | Minimum profit % to report |
| `--limit` | 500 | Maximum markets to scan |

## 🔧 Configuration

Create a `.env` file with your settings:

```env
# Kalshi API Credentials
KALSHI_EMAIL=your_email@example.com
KALSHI_PASSWORD=your_password

# Optional: Use production API (default is demo)
# KALSHI_API_BASE=https://api.elections.kalshi.com/trade-api/v2

# Arbitrage Settings
MIN_PROFIT_PERCENT=1.0
MAX_BET_AMOUNT=100
AUTO_EXECUTE=false
```

## 📊 Example Output

```
╔══════════════════════════════════════════════════════════════════╗
║  🎯 ARBITRAGE OPPORTUNITY DETECTED!                              ║
╠══════════════════════════════════════════════════════════════════╣
║  Market: SNOW-NYC-24DEC25                                        ║
║  Title:  Will it snow in NYC on Christmas?                       ║
╠══════════════════════════════════════════════════════════════════╣
║  💰 PRICING                                                       ║
║  ├── Yes Ask:    48¢                                             ║
║  ├── No Ask:     49¢                                             ║
║  └── Total:      97¢  (< 100¢ = ARBITRAGE!)                      ║
╠══════════════════════════════════════════════════════════════════╣
║  📈 PROFIT                                                        ║
║  ├── Per Contract:  3.0¢                                         ║
║  └── ROI:  3.09%                                                 ║
╚══════════════════════════════════════════════════════════════════╝

┌──────────────────────────────────────────────────────────────────┐
│  📋 TRADE PLAN                                                    │
├──────────────────────────────────────────────────────────────────┤
│  Market: SNOW-NYC-24DEC25                                        │
│  Contracts:        103                                           │
├──────────────────────────────────────────────────────────────────┤
│  BUY 103 YES @ 48¢                                               │
│  BUY 103 NO  @ 49¢                                               │
├──────────────────────────────────────────────────────────────────┤
│  Investment:      $     99.91                                    │
│  Guaranteed Back: $    103.00                                    │
│  PROFIT:          $      3.09 (3.09%)                            │
└──────────────────────────────────────────────────────────────────┘
```

## 🏗️ Architecture

```
kalshi_arbitrage/
├── main.py              # CLI entry point
├── kalshi_client.py     # Kalshi API client
├── arbitrage_detector.py # Arbitrage detection logic
├── trade_executor.py    # Trade execution & auto-trading
├── requirements.txt     # Python dependencies
├── .env.example         # Example environment config
└── README.md           # This file
```

### Components

1. **KalshiClient**: Handles API authentication and market data fetching
2. **ArbitrageDetector**: Scans markets for arbitrage opportunities
3. **TradeExecutor**: Executes trades with safety checks
4. **AutoTrader**: Continuous monitoring and automatic trading

## ⚠️ Important Notes

### Risk Disclaimer

- **This is for educational purposes.** Real trading involves risk.
- Arbitrage opportunities are rare and often small.
- Market conditions can change rapidly.
- Always test with the demo API first.
- Never invest more than you can afford to lose.

### Kalshi API

- Get your API credentials at: https://kalshi.com/account/api
- Start with the Demo API before using production
- Be mindful of rate limits
- The API may have downtime during market events

### Execution Risk

Even if an arbitrage opportunity exists:
- Both orders must fill at the expected prices
- Market may move before second order fills
- Low liquidity may prevent full position sizes

## 🔄 How It Works

1. **Fetch Markets**: Get all open markets from Kalshi API
2. **Check Prices**: For each market, check if `yes_ask + no_ask < 100`
3. **Calculate Profit**: If arbitrage exists, calculate profit percentage
4. **Alert/Execute**: Show opportunity and optionally execute trade

### The Math

```
Total Cost = YES_ASK + NO_ASK
If Total Cost < 100:
    Profit = 100 - Total Cost (in cents per contract)
    ROI = Profit / Total Cost * 100%
```

Example with $100 investment:
- YES @ 48¢, NO @ 49¢ = 97¢ total
- 100 contracts possible: $100 / $0.97 = 103 contracts
- Cost: 103 × $0.97 = $99.91
- Payout: 103 × $1.00 = $103.00
- **Profit: $3.09 (3.09%)**

## 🤝 Contributing

Feel free to submit issues and pull requests!

## 📝 License

MIT License - Use at your own risk.
