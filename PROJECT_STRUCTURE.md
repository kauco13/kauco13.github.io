# Project Structure

```
/workspace/
│
├── kalshi_arbitrage.py          # Main arbitrage detection algorithm
├── demo_arbitrage_simulation.py # Interactive demo showing how arbitrage works
├── run_scan.sh                  # Quick script to run a single scan
│
├── requirements.txt             # Python dependencies
├── config.example.env           # Example configuration file
├── .gitignore                   # Git ignore patterns
│
├── README.md                    # Comprehensive documentation
├── QUICKSTART.md                # Quick start guide for beginners
├── PROJECT_STRUCTURE.md         # This file - project organization
│
├── index.html                   # Web-based documentation/landing page
│
└── (Generated at runtime)
    ├── kalshi_arbitrage.log           # Detailed execution logs
    ├── arbitrage_opportunities.json   # Found opportunities (JSON format)
    └── .env                           # Your personal configuration (not in git)
```

## File Descriptions

### Core Files

**`kalshi_arbitrage.py`**
- The main Python script that implements the arbitrage detection algorithm
- Can run in demo mode or live trading mode
- Supports both single scans and continuous monitoring
- Includes authentication, market scanning, profit calculation, and trade execution
- Well-documented with extensive comments

**`demo_arbitrage_simulation.py`**
- Educational script that demonstrates how arbitrage works
- Shows multiple examples with different scenarios
- Helps understand the math before running the live detector
- No API calls - purely educational

**`run_scan.sh`**
- Bash script for quick scanning
- Wrapper around `kalshi_arbitrage.py --scan-once`
- Convenient for cron jobs or quick checks

### Configuration Files

**`requirements.txt`**
- Python package dependencies
- Currently requires:
  - `requests` (HTTP library for API calls)
  - `python-dotenv` (for environment variable management)

**`config.example.env`**
- Template for creating your own `.env` file
- Contains example configuration values
- Should be copied to `.env` and customized
- Never commit your actual `.env` file (it contains credentials)

**`.gitignore`**
- Specifies files that shouldn't be committed to git
- Excludes `.env`, log files, and output files
- Standard Python/IDE patterns included

### Documentation Files

**`README.md`**
- Comprehensive documentation covering:
  - What arbitrage is and how it works
  - Installation and setup instructions
  - Detailed usage examples
  - Command-line arguments reference
  - Risk warnings and best practices
  - API documentation links
  - Troubleshooting guide

**`QUICKSTART.md`**
- Streamlined guide for getting started quickly
- Step-by-step instructions for common tasks
- Focuses on the essentials
- Perfect for first-time users

**`PROJECT_STRUCTURE.md`**
- This file - explains the project organization
- Helps developers understand where everything is
- Documents the purpose of each file

**`index.html`**
- Web-based landing page and documentation
- Visually explains arbitrage with examples
- Provides quick-start instructions
- Can be opened in a browser for easy reference

### Runtime Generated Files

**`kalshi_arbitrage.log`**
- Created when you run the main script
- Contains detailed execution logs
- Includes timestamps, API calls, and errors
- Useful for debugging and audit trails

**`arbitrage_opportunities.json`**
- Created when arbitrage opportunities are found
- JSON array of all detected opportunities
- Includes timestamps, tickers, prices, and profit calculations
- Grows over time as new opportunities are found

**`.env`**
- Your personal configuration file
- Created by copying `config.example.env`
- Contains your Kalshi credentials and preferences
- Never committed to git (in .gitignore)

## Workflow

### 1. Initial Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Optionally create config
cp config.example.env .env
# Edit .env with your settings
```

### 2. Learning Phase
```bash
# Understand the concept
python3 demo_arbitrage_simulation.py

# Read documentation
cat QUICKSTART.md
```

### 3. Testing Phase
```bash
# Single scan (safe - no trades)
python3 kalshi_arbitrage.py --scan-once

# Check results
cat arbitrage_opportunities.json
cat kalshi_arbitrage.log
```

### 4. Production Use
```bash
# Continuous monitoring (demo mode)
python3 kalshi_arbitrage.py

# With authentication (still demo mode)
python3 kalshi_arbitrage.py --email you@example.com --password yourpass

# Live trading (⚠️ use with caution!)
python3 kalshi_arbitrage.py --email you@example.com --password yourpass --auto-execute
```

## Code Organization

### `kalshi_arbitrage.py` Structure

```python
# Imports and setup
import requests, time, json, logging

# Main class
class KalshiArbitrageDetector:
    __init__()              # Initialize with credentials
    login()                 # Authenticate with Kalshi API
    get_markets()           # Fetch all available markets
    get_market_orderbook()  # Get orderbook for specific market
    calculate_arbitrage()   # Calculate profit from prices
    find_arbitrage_opportunities()  # Scan all markets
    execute_arbitrage()     # Place both Yes and No orders
    place_order()           # Place individual order
    monitor_continuously()  # Main monitoring loop
    save_opportunities()    # Save to JSON file

# CLI entry point
def main():
    # Parse arguments
    # Initialize detector
    # Run scan or monitor
```

### Design Principles

1. **Modularity**: Each function has a single, clear purpose
2. **Error Handling**: Extensive try-except blocks with logging
3. **Configuration**: All settings configurable via CLI or env vars
4. **Safety**: Demo mode by default, explicit opt-in for live trading
5. **Logging**: Comprehensive logging for debugging and audit
6. **Documentation**: Well-commented code with docstrings

## Extension Points

Want to enhance the project? Here are some ideas:

1. **Add websocket support** (in `kalshi_arbitrage.py`)
   - Real-time price updates instead of polling
   - Faster opportunity detection

2. **Create a web dashboard** (new file: `dashboard.py`)
   - Real-time display of opportunities
   - Historical profit charts
   - Flask or FastAPI backend

3. **Add notifications** (new file: `notifiers.py`)
   - Email alerts for opportunities
   - Telegram/Discord bot integration
   - SMS via Twilio

4. **Implement backtesting** (new file: `backtest.py`)
   - Historical data analysis
   - Strategy optimization
   - Performance metrics

5. **Multi-outcome markets** (enhance `kalshi_arbitrage.py`)
   - Support for 3+ outcome markets
   - More complex arbitrage calculations

## Version Control

The project is configured for git with sensible defaults:

- Source code is tracked
- Configuration examples are tracked
- Actual credentials are ignored
- Generated files are ignored
- Standard Python patterns are ignored

To start fresh:
```bash
git init
git add .
git commit -m "Initial commit: Kalshi arbitrage detector"
```

## Security Notes

1. **Never commit `.env`** - contains credentials
2. **Never commit log files** - may contain sensitive data
3. **Be careful with API keys** - rotate if exposed
4. **Use environment variables** - not hardcoded credentials
5. **Review .gitignore** - before committing

## Support Files

All documentation files (README, QUICKSTART, this file, and index.html) provide different views of the same project:

- **README**: Comprehensive technical documentation
- **QUICKSTART**: Step-by-step beginner guide
- **PROJECT_STRUCTURE**: Architecture and organization
- **index.html**: Visual, web-based introduction

Choose the one that best fits your needs!
