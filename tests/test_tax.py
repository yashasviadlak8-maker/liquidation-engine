from datetime import date
import pytest
from liquidation.models import Lot
from liquidation.rules import Rules, add_months, is_long_term
from liquidation.tax import compute_tax

R = Rules(holding_months=12, stcg_rate=0.20, ltcg_rate=0.125, ltcg_exemption=125000)
SALE = date(2026, 12, 6)
OLD = date(2024, 1, 10)      # long-term at SALE
NEW = date(2026, 6, 1)       # short-term at SALE


def one(lot_id, qty, cost, buy):
    return Lot(lot_id, "ABC", qty, cost, buy)


def tax(lots, plan, price):
    return compute_tax(lots, plan, {"ABC": price}, SALE, R)


def test_ltcg_published_example():
    # LTCG 3,07,000 - 1,25,000 exemption = 1,82,000 taxable -> 12.5% = 22,750
    r = tax([one("a", 1000, 100.0, OLD)], {"a": 1000}, 407.0)
    assert r.ltcg == 307000 and r.taxable_ltcg == 182000
    assert r.tax == pytest.approx(22750.0)


def test_ltcg_small_example():
    # gain 1,50,000 -> 12.5% of 25,000 = 3,125
    r = tax([one("a", 1000, 100.0, OLD)], {"a": 1000}, 250.0)
    assert r.tax == pytest.approx(3125.0)


def test_ltcg_inside_exemption_is_free():
    r = tax([one("a", 1000, 100.0, OLD)], {"a": 1000}, 200.0)   # gain 1,00,000
    assert r.tax == 0


def test_stcg_flat_20():
    r = tax([one("a", 1000, 100.0, NEW)], {"a": 1000}, 200.0)   # gain 1,00,000
    assert r.tax == pytest.approx(20000.0)


def test_stcl_offsets_ltcg():
    lots = [Lot("s", "S", 1000, 150.0, NEW), Lot("l", "L", 1000, 100.0, OLD)]
    r = compute_tax(lots, {"s": 1000, "l": 1000}, {"S": 100.0, "L": 300.0}, SALE, R)
    assert r.stcg == -50000 and r.ltcg == 200000
    # 2,00,000 - 50,000 = 1,50,000 ; minus 1,25,000 = 25,000 ; x 12.5% = 3,125
    assert r.tax == pytest.approx(3125.0)


def test_ltcl_does_not_offset_stcg():
    lots = [Lot("s", "S", 1000, 100.0, NEW), Lot("l", "L", 1000, 140.0, OLD)]
    r = compute_tax(lots, {"s": 1000, "l": 1000}, {"S": 200.0, "L": 100.0}, SALE, R)
    assert r.stcg == 100000 and r.ltcg == -40000
    assert r.tax == pytest.approx(20000.0)           # STCG taxed in full


def test_cess_applied_when_enabled():
    rc = Rules(12, 0.20, 0.125, 125000, cess_rate=0.04, include_cess=True)
    r = compute_tax([one("a", 1000, 100.0, NEW)], {"a": 1000}, {"ABC": 200.0}, SALE, rc)
    assert r.tax == pytest.approx(20800.0)


def test_nothing_sold_zero_tax():
    r = tax([one("a", 10, 100.0, OLD)], {}, 200.0)
    assert r.tax == 0 and r.proceeds == 0


@pytest.mark.parametrize("bad", [{"a": 11}, {"zzz": 1}, {"a": -1}])
def test_invalid_plans_rejected(bad):
    with pytest.raises(ValueError):
        tax([one("a", 10, 100.0, OLD)], bad, 200.0)


def test_missing_price_rejected():
    with pytest.raises(ValueError):
        compute_tax([one("a", 10, 100.0, OLD)], {"a": 5}, {}, SALE, R)


def test_holding_period_boundary():
    buy = date(2025, 12, 6)
    assert not is_long_term(buy, date(2026, 12, 6), R)   # exactly 12 months: still short-term
    assert is_long_term(buy, date(2026, 12, 7), R)       # more than 12 months


def test_leap_day_boundary():
    buy = date(2024, 2, 29)
    assert add_months(buy, 12) == date(2025, 2, 28)
    assert not is_long_term(buy, date(2025, 2, 28), R)
    assert is_long_term(buy, date(2025, 3, 1), R)
