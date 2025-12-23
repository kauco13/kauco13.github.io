# Kalshi YES/NO arbitrage scanner (starter)

You described a “bug” where YES + NO odds don’t sum to 100%, letting you lock profit by taking both sides.

On a typical **$1 payout binary** contract:

- If you **buy YES** at price \(p_y\) and **buy NO** at price \(p_n\), you will receive **$1 total** at settlement (one side pays $1, the other pays $0).
  - **Guaranteed profit (before fees/slippage)**: \(1 - (p_y + p_n)\)
  - This is profitable when **\(p_y + p_n < 1\)** (not when each is 0.97).

- If your venue allows **selling/shorting**, you can also lock profit by **selling YES** at bid \(b_y\) and **selling NO** at bid \(b_n\).
  - You will pay **$1 total** at settlement (one short pays $1, the other pays $0).
  - **Guaranteed profit (before fees)**: \((b_y + b_n) - 1\)
  - This is profitable when **\(b_y + b_n > 1\)**.

This repo contains a small Python project that:

- Pulls Kalshi markets / orderbooks
- Computes both arbitrage conditions
- Prints opportunities above a configured threshold
- (Optionally) submits IOC/limit orders (default is **dry-run**)

## Setup

1. Install Python deps:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Configure environment variables (copy `.env.example` to `.env` and fill it in):

```bash
cp .env.example .env
```

3. Run the scanner in dry-run:

```bash
source .env
python -m kalshi_arb.scan
```

## Notes / important caveats

- **Fees, spreads, and partial fills** can wipe out small edges. This starter code includes:
  - Minimum edge threshold
  - Quantity sizing based on top-of-book available size
  - Optional IOC orders (if supported by the API) to reduce partial-fill risk
- **APIs differ**: Kalshi response shapes and auth headers can change. The client is written to be easy to adapt:
  - `kalshi_arb/kalshi_client.py` centralizes request signing + endpoints
  - `kalshi_arb/normalize.py` normalizes orderbook formats
- This is **not financial advice**; use at your own risk and comply with venue rules/TOS.

