from __future__ import annotations
from dataclasses import dataclass
from datetime import date
from typing import Dict

# A plan maps lot id -> number of shares to sell from that lot.
Plan = Dict[str, int]


@dataclass(frozen=True)
class Lot:
    id: str
    symbol: str
    qty: int
    cost_per_share: float
    buy_date: date

    def __post_init__(self):
        if self.qty <= 0:
            raise ValueError(f"lot {self.id}: qty must be positive")
        if self.cost_per_share < 0:
            raise ValueError(f"lot {self.id}: cost must be non-negative")
