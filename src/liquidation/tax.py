from __future__ import annotations
from dataclasses import dataclass
from datetime import date
from typing import Dict, Iterable

from .models import Lot, Plan
from .rules import Rules, is_long_term


@dataclass(frozen=True)
class TaxResult:
    proceeds: float
    stcg: float            # net short-term gain (can be negative)
    ltcg: float            # net long-term gain (can be negative)
    taxable_stcg: float
    taxable_ltcg: float    # after loss set-off and exemption
    tax: float


def validate_plan(lots: Iterable[Lot], plan: Plan, prices: Dict[str, float]) -> Dict[str, Lot]:
    by_id = {l.id: l for l in lots}
    for lot_id, qty in plan.items():
        if lot_id not in by_id:
            raise ValueError(f"unknown lot {lot_id}")
        if not isinstance(qty, int) or qty < 0:
            raise ValueError(f"lot {lot_id}: qty must be a non-negative int")
        if qty > by_id[lot_id].qty:
            raise ValueError(f"lot {lot_id}: selling {qty} but only {by_id[lot_id].qty} held")
        if qty > 0 and by_id[lot_id].symbol not in prices:
            raise ValueError(f"missing price for {by_id[lot_id].symbol}")
    return by_id


def compute_tax(lots: Iterable[Lot], plan: Plan, prices: Dict[str, float],
                sale_date: date, rules: Rules) -> TaxResult:
    """Capital-gains tax on listed equity for ONE financial year.

    Set-off (check against the official rules and keep this docstring in sync):
      - a short-term loss offsets short-term gains, then long-term gains;
      - a long-term loss offsets only long-term gains (it never reduces STCG);
      - the LTCG exemption applies after set-off.
    Losses left over are not carried forward in v1.
    """
    lots = list(lots)
    by_id = validate_plan(lots, plan, prices)

    proceeds = stcg = ltcg = 0.0
    for lot_id, qty in plan.items():
        if qty == 0:
            continue
        lot = by_id[lot_id]
        price = prices[lot.symbol]
        gain = (price - lot.cost_per_share) * qty
        proceeds += price * qty
        if is_long_term(lot.buy_date, sale_date, rules):
            ltcg += gain
        else:
            stcg += gain

    taxable_stcg = max(stcg, 0.0)
    lt_after_setoff = ltcg + min(stcg, 0.0)
    taxable_ltcg = max(max(lt_after_setoff, 0.0) - rules.ltcg_exemption, 0.0)

    tax = rules.stcg_rate * taxable_stcg + rules.ltcg_rate * taxable_ltcg
    if rules.include_cess:
        tax *= 1 + rules.cess_rate

    return TaxResult(
        proceeds=round(proceeds, 2), stcg=round(stcg, 2), ltcg=round(ltcg, 2),
        taxable_stcg=round(taxable_stcg, 2), taxable_ltcg=round(taxable_ltcg, 2),
        tax=round(tax, 2),
    )
