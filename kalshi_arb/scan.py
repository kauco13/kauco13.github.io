from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

from .arb import ArbParams, find_opportunity
from .kalshi_client import KalshiClient
from .normalize import top_of_book_from_orderbook


@dataclass(frozen=True)
class Settings:
    status: str
    limit: int
    min_edge: float
    max_qty: int
    dry_run: bool


def _env_bool(name: str, default: bool) -> bool:
    v = os.getenv(name)
    if v is None:
        return default
    return v.strip().lower() in ("1", "true", "yes", "y", "on")


def load_settings() -> Settings:
    return Settings(
        status=os.getenv("KALSHI_SCAN_MARKET_STATUS", "open"),
        limit=int(os.getenv("KALSHI_SCAN_LIMIT", "200")),
        min_edge=float(os.getenv("KALSHI_MIN_EDGE", "0.01")),
        max_qty=int(os.getenv("KALSHI_MAX_QTY", "25")),
        dry_run=_env_bool("DRY_RUN", True),
    )


def main() -> int:
    # Loads .env if present; environment variables still override it.
    load_dotenv(override=False)

    s = load_settings()
    client = KalshiClient.from_env()
    params = ArbParams(min_edge=s.min_edge, max_qty=s.max_qty)

    markets = client.list_markets(status=s.status, limit=s.limit)

    found = 0
    for m in markets:
        ticker = m.get("ticker") or m.get("market_ticker") or m.get("symbol")
        if not ticker or not isinstance(ticker, str):
            continue

        try:
            ob = client.get_orderbook(ticker)
        except Exception:
            # Skip noisy failures; tighten once your endpoints are confirmed.
            continue

        tob = top_of_book_from_orderbook(ob)
        opps = find_opportunity(ticker, tob, params)
        for opp in opps:
            found += 1
            print(
                f"{opp.ticker} | {opp.kind} | edge=${opp.edge_per_contract:.4f}/ct | "
                f"qty={opp.qty} | yes={opp.yes_price:.4f} no={opp.no_price:.4f}"
            )

            if s.dry_run:
                continue

            # Trading: place the two legs. API details vary; keep this minimal.
            if opp.kind == "buy_both":
                client.create_order(ticker=opp.ticker, side="yes", action="buy", price=opp.yes_price, quantity=opp.qty)
                client.create_order(ticker=opp.ticker, side="no", action="buy", price=opp.no_price, quantity=opp.qty)
            else:
                client.create_order(ticker=opp.ticker, side="yes", action="sell", price=opp.yes_price, quantity=opp.qty)
                client.create_order(ticker=opp.ticker, side="no", action="sell", price=opp.no_price, quantity=opp.qty)

    print(f"Done. Opportunities found: {found}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

