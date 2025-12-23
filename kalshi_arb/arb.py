from __future__ import annotations

from dataclasses import dataclass

from .types import Opportunity, TopOfBook


@dataclass(frozen=True)
class ArbParams:
    min_edge: float  # dollars per contract
    max_qty: int


def _min2(a: int | None, b: int | None) -> int | None:
    if a is None and b is None:
        return None
    if a is None:
        return b
    if b is None:
        return a
    return min(a, b)


def find_opportunity(ticker: str, tob: TopOfBook, params: ArbParams) -> list[Opportunity]:
    """
    Computes two guaranteed-profit patterns (before fees):
    - buy_both: buy YES at yes_ask and buy NO at no_ask when yes_ask + no_ask < 1
    - sell_both: sell YES at yes_bid and sell NO at no_bid when yes_bid + no_bid > 1
    """
    opps: list[Opportunity] = []

    # Buy both sides
    if tob.yes_ask is not None and tob.no_ask is not None:
        cost = tob.yes_ask + tob.no_ask
        edge = 1.0 - cost
        if edge >= params.min_edge:
            size_cap = _min2(tob.yes_ask_size, tob.no_ask_size) or params.max_qty
            qty = max(0, min(params.max_qty, size_cap))
            if qty > 0:
                opps.append(
                    Opportunity(
                        ticker=ticker,
                        kind="buy_both",
                        edge_per_contract=edge,
                        qty=qty,
                        yes_price=tob.yes_ask,
                        no_price=tob.no_ask,
                    )
                )

    # Sell both sides (requires venue supports selling/shorting)
    if tob.yes_bid is not None and tob.no_bid is not None:
        premium = tob.yes_bid + tob.no_bid
        edge = premium - 1.0
        if edge >= params.min_edge:
            size_cap = _min2(tob.yes_bid_size, tob.no_bid_size) or params.max_qty
            qty = max(0, min(params.max_qty, size_cap))
            if qty > 0:
                opps.append(
                    Opportunity(
                        ticker=ticker,
                        kind="sell_both",
                        edge_per_contract=edge,
                        qty=qty,
                        yes_price=tob.yes_bid,
                        no_price=tob.no_bid,
                    )
                )

    return opps

