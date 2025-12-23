from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


Side = Literal["yes", "no"]
BookSide = Literal["bid", "ask"]


@dataclass(frozen=True)
class TopOfBook:
    yes_bid: float | None
    yes_bid_size: int | None
    yes_ask: float | None
    yes_ask_size: int | None
    no_bid: float | None
    no_bid_size: int | None
    no_ask: float | None
    no_ask_size: int | None


@dataclass(frozen=True)
class Opportunity:
    ticker: str
    kind: Literal["buy_both", "sell_both"]
    edge_per_contract: float  # dollars
    qty: int
    yes_price: float
    no_price: float

