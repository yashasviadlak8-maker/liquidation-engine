from __future__ import annotations
import math
from datetime import date
from typing import Callable, Dict, List

from .models import Lot, Plan


def _total_value(lots: List[Lot], prices: Dict[str, float]) -> float:
    return sum(prices[l.symbol] * l.qty for l in lots)


def _sell_in_order(ordered: List[Lot], prices: Dict[str, float], target: float) -> Plan:
    plan: Plan = {}
    remaining = target
    for lot in ordered:
        if remaining <= 1e-9:
            break
        price = prices[lot.symbol]
        need = math.ceil(remaining / price - 1e-9)
        qty = min(lot.qty, need)
        if qty > 0:
            plan[lot.id] = qty
            remaining -= qty * price
    return plan


def _check(lots: List[Lot], prices: Dict[str, float], target: float) -> None:
    if target <= 0:
        raise ValueError("withdrawal must be positive")
    if target > _total_value(lots, prices) + 1e-9:
        raise ValueError("withdrawal exceeds portfolio value")


def fifo(lots: List[Lot], prices: Dict[str, float], target: float, sale_date: date | None = None) -> Plan:
    _check(lots, prices, target)
    return _sell_in_order(sorted(lots, key=lambda l: (l.buy_date, l.id)), prices, target)


def lifo(lots: List[Lot], prices: Dict[str, float], target: float, sale_date: date | None = None) -> Plan:
    _check(lots, prices, target)
    return _sell_in_order(sorted(lots, key=lambda l: (l.buy_date, l.id), reverse=True), prices, target)


def hifo(lots: List[Lot], prices: Dict[str, float], target: float, sale_date: date | None = None) -> Plan:
    """Highest cost first: the usual 'sell the lots with the smallest gain' heuristic."""
    _check(lots, prices, target)
    return _sell_in_order(sorted(lots, key=lambda l: (-l.cost_per_share, l.id)), prices, target)


def proportional(lots: List[Lot], prices: Dict[str, float], target: float, sale_date: date | None = None) -> Plan:
    """Sell the same fraction of every lot, rounded up and capped at what is held."""
    _check(lots, prices, target)
    f = target / _total_value(lots, prices)
    plan: Plan = {l.id: min(l.qty, math.ceil(f * l.qty - 1e-9)) for l in lots}
    return {k: v for k, v in plan.items() if v > 0}


BASELINES: Dict[str, Callable[..., Plan]] = {
    "fifo": fifo, "lifo": lifo, "hifo": hifo, "proportional": proportional,
}
