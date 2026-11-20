from decimal import Decimal

import pytest

from models.fees import cross_border_fee, domestic_fee, total_fee


@pytest.mark.parametrize("amount,expected", [
    (100, Decimal("1.55")),
    (40, Decimal("0.80")),
    (0, Decimal("0.30")),
    (5000, Decimal("25.00")),   # capped
    (10.10, Decimal("0.43")),
])
def test_domestic_fee(amount, expected):
    assert domestic_fee(amount) == expected


def test_cross_border_fee_whole_cents():
    assert cross_border_fee(200) == Decimal("5.00")


def test_cross_border_fee_rounding():
    # 2.5% of $107.00 is $2.675. Finance policy FIN-2025-07: round half-up -> $2.68
    assert cross_border_fee(107.00) == Decimal("2.68")


def test_total_fee_domestic_only():
    assert total_fee(100, cross_border=False) == Decimal("1.55")


def test_total_fee_cross_border():
    assert total_fee(200, cross_border=True) == Decimal("2.80") + Decimal("5.00")
