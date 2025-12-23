# Kalshi underround arbitrage scanner (starter)

This repo contains a small scanner that detects **binary-market underround arbitrage**:

- Buy **YES** at the best available ask price \(p_Y\)
- Buy **NO** at the best available ask price \(p_N\)
- If \(p_Y + p_N < 1.00\), then one side will pay out $1 at settlement, so the position is **riskless before fees/execution risk**.

Per-contract (max) profit before fees:

\[
\text{profit} = 1 - (p_Y + p_N)
\]

Example: \(p_Y = 0.48,\ p_N = 0.49 \Rightarrow p_Y+p_N=0.97\Rightarrow\) profit \(=0.03\) ($0.03 per contract).

## What this code does

- Loads an orderbook snapshot (JSON)
- Computes the cheapest **filled** basket cost to buy YES+NO for a chosen quantity (walks the ask ladders)
- Flags opportunities where guaranteed profit per contract exceeds a threshold (optionally includes a simple fee model)

It does **not** place live trades yet; there’s a stub `KalshiAdapter` you can fill in with authenticated REST/WebSocket calls.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m arb_bot.scan_from_file arb_bot/sample_orderbooks/underround.json --qty 10 --min-edge 0.002
```

## Notes you should know (important)

- **Use asks, not “odds”**: arbitrage is about executable prices. For buying both sides, you pay the **ask** on YES and the **ask** on NO.
- **Account for fees & spread**: a small underround can disappear after fees and if you need to sweep multiple levels.
- **Execution risk is real**: you can’t assume both legs fill at the displayed prices. In production you’d use:
  - tightly-priced limit orders,
  - FOK/IOC if supported,
  - or one-leg-then-hedge logic with strict abort thresholds.

## Files

- `arb_bot/arbitrage.py`: math + orderbook-walking logic
- `arb_bot/scan_from_file.py`: CLI to scan JSON snapshots
- `arb_bot/kalshi_adapter.py`: stub where you’d integrate Kalshi APIs
- `arb_bot/sample_orderbooks/*.json`: example snapshots

