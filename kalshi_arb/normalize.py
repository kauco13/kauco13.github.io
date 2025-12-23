from __future__ import annotations

from typing import Any, Iterable

from .types import TopOfBook


def _to_float_price(x: Any) -> float | None:
    """
    Normalizes common price representations to dollars in [0, 1].
    Supports:
    - 0.47 (already dollars/probability)
    - 47 or "47" (cents)
    - "0.47"
    """
    if x is None:
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    # Heuristic: if > 1.0 assume cents.
    if v > 1.0:
        v = v / 100.0
    return v


def _to_int_size(x: Any) -> int | None:
    if x is None:
        return None
    try:
        return int(x)
    except (TypeError, ValueError):
        return None


def _best_bid(levels: Iterable[dict[str, Any]] | None) -> tuple[float | None, int | None]:
    if not levels:
        return None, None
    best = None
    for lvl in levels:
        p = _to_float_price(lvl.get("price"))
        if p is None:
            continue
        if best is None or p > best[0]:
            best = (p, _to_int_size(lvl.get("size") or lvl.get("quantity")))
    return best if best is not None else (None, None)


def _best_ask(levels: Iterable[dict[str, Any]] | None) -> tuple[float | None, int | None]:
    if not levels:
        return None, None
    best = None
    for lvl in levels:
        p = _to_float_price(lvl.get("price"))
        if p is None:
            continue
        if best is None or p < best[0]:
            best = (p, _to_int_size(lvl.get("size") or lvl.get("quantity")))
    return best if best is not None else (None, None)


def top_of_book_from_orderbook(orderbook: dict[str, Any]) -> TopOfBook:
    """
    Attempts to normalize a Kalshi-ish orderbook payload.

    Supports several shapes:
    - {"orderbook": {"yes": {"bids": [...], "asks": [...]}, "no": {...}}}
    - {"yes": {"bids": [...], "asks": [...]}, "no": {...}}
    - {"yes_bids": [...], "yes_asks": [...], "no_bids": [...], "no_asks": [...]}
    - {"bids": [...], "asks": [...]} (YES-only) -> NO inferred as complement is not safe; we leave NO None.
    """
    ob = orderbook.get("orderbook", orderbook)

    def get_levels(side: str, book_side: str) -> list[dict[str, Any]] | None:
        # nested shape
        if isinstance(ob.get(side), dict):
            s = ob[side]
            if book_side in s and isinstance(s[book_side], list):
                return s[book_side]
            # common aliases
            if book_side == "bids" and isinstance(s.get("bid"), list):
                return s["bid"]
            if book_side == "asks" and isinstance(s.get("ask"), list):
                return s["ask"]
        # flat shape
        flat_key = f"{side}_{book_side}"
        if isinstance(ob.get(flat_key), list):
            return ob[flat_key]
        return None

    yes_bids = get_levels("yes", "bids")
    yes_asks = get_levels("yes", "asks")
    no_bids = get_levels("no", "bids")
    no_asks = get_levels("no", "asks")

    yes_bid, yes_bid_size = _best_bid(yes_bids)
    yes_ask, yes_ask_size = _best_ask(yes_asks)
    no_bid, no_bid_size = _best_bid(no_bids)
    no_ask, no_ask_size = _best_ask(no_asks)

    return TopOfBook(
        yes_bid=yes_bid,
        yes_bid_size=yes_bid_size,
        yes_ask=yes_ask,
        yes_ask_size=yes_ask_size,
        no_bid=no_bid,
        no_bid_size=no_bid_size,
        no_ask=no_ask,
        no_ask_size=no_ask_size,
    )

