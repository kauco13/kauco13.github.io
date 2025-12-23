# Kalshi Arbitrage Bot

This project implements an arbitrage detection algorithm for the Kalshi prediction market.
It scans active markets for opportunities where the cost of buying "Yes" and "No" contracts simultaneously is less than $1.00, guaranteeing a risk-free profit (excluding fees).

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the detection script:

```bash
python3 arbitrage.py
```

## Algorithm

1. Fetches all active markets from Kalshi API V2.
2. For each market, checks the "Ask" price for both "Yes" and "No" contracts.
3. Calculates `Total Cost = Ask(Yes) + Ask(No)`.
4. If `Total Cost < 1.00`, it calculates the potential profit percentage.
5. If profit exceeds the target (default 3%), it logs the opportunity.

## Note on Execution

The current script is a **scanner**. To execute trades, you need to:
1. Obtain an API Key from Kalshi.
2. Authenticate using the API.
3. Uncomment and implement the `execute_arbitrage` method in `arbitrage.py` using the `POST /orders` endpoint.

## Disclaimer

This is for educational purposes. Trading involves risk. Ensure you account for fees and slippage.
