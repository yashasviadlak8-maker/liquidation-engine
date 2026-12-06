from __future__ import annotations
from dataclasses import dataclass
from datetime import date
from pathlib import Path
import calendar
import yaml


@dataclass(frozen=True)
class Rules:
    holding_months: int
    stcg_rate: float
    ltcg_rate: float
    ltcg_exemption: float
    cess_rate: float = 0.04
    include_cess: bool = False


def load_rules(path: str | Path) -> Rules:
    with open(path) as f:
        d = yaml.safe_load(f)
    return Rules(
        holding_months=int(d["holding_months"]),
        stcg_rate=float(d["stcg_rate"]),
        ltcg_rate=float(d["ltcg_rate"]),
        ltcg_exemption=float(d["ltcg_exemption"]),
        cess_rate=float(d.get("cess_rate", 0.04)),
        include_cess=bool(d.get("include_cess", False)),
    )


def add_months(d: date, months: int) -> date:
    """Add calendar months, clamping the day (29 Feb + 12 months = 28 Feb)."""
    y, m = divmod(d.month - 1 + months, 12)
    year, month = d.year + y, m + 1
    day = min(d.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def is_long_term(buy: date, sale: date, rules: Rules) -> bool:
    """Long-term only if held MORE than holding_months."""
    return sale > add_months(buy, rules.holding_months)
