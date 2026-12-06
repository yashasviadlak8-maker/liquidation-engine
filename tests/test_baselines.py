from datetime import date
import pytest
from hypothesis import given, strategies as st
from liquidation.baselines import BASELINES, fifo, hifo, lifo
from liquidation.models import Lot

PRICES = {"A": 100.0, "B": 50.0}
LOTS = [
    Lot("l1", "A", 10, 40.0, date(2023, 1, 1)),
    Lot("l2", "A", 10, 90.0, date(2025, 1, 1)),
    Lot("l3", "B", 20, 20.0, date(2024, 6, 1)),
]


def proceeds(plan):
    by = {l.id: l for l in LOTS}
    return sum(PRICES[by[k].symbol] * v for k, v in plan.items())


def test_fifo_sells_oldest_first():
    assert fifo(LOTS, PRICES, 500.0) == {"l1": 5}


def test_lifo_sells_newest_first():
    assert lifo(LOTS, PRICES, 500.0) == {"l2": 5}


def test_hifo_sells_highest_cost_first():
    assert hifo(LOTS, PRICES, 500.0) == {"l2": 5}


def test_fifo_spills_into_next_lot():
    plan = fifo(LOTS, PRICES, 1500.0)   # l1 worth 1000, then l3 (2024-06) before l2 (2025-01)
    assert plan["l1"] == 10 and plan["l3"] == 10


@pytest.mark.parametrize("name", BASELINES)
def test_feasible_and_meets_target(name):
    plan = BASELINES[name](LOTS, PRICES, 1234.0)
    by = {l.id: l for l in LOTS}
    assert all(0 < q <= by[k].qty for k, q in plan.items())
    assert proceeds(plan) >= 1234.0


@pytest.mark.parametrize("name", BASELINES)
def test_rejects_too_large_withdrawal(name):
    with pytest.raises(ValueError):
        BASELINES[name](LOTS, PRICES, 1e9)


@pytest.mark.parametrize("name", BASELINES)
def test_rejects_non_positive_withdrawal(name):
    with pytest.raises(ValueError):
        BASELINES[name](LOTS, PRICES, 0)


@given(st.lists(st.tuples(st.integers(1, 50), st.floats(1, 500)), min_size=1, max_size=8),
       st.floats(0.05, 1.0))
def test_property_all_baselines_feasible(spec, frac):
    lots = [Lot(f"l{i}", "A", q, c, date(2024, 1, 1 + i)) for i, (q, c) in enumerate(spec)]
    prices = {"A": 200.0}
    total = sum(200.0 * l.qty for l in lots)
    target = max(1.0, frac * total)
    for fn in BASELINES.values():
        plan = fn(lots, prices, target)
        by = {l.id: l for l in lots}
        assert all(0 < q <= by[k].qty for k, q in plan.items())
        assert sum(200.0 * q for q in plan.values()) >= target - 1e-6
