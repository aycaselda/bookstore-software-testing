"""Pricing tests derived from the Phase A designs.

Each case id names its design row (EP-, BVA-, DT-, TC-) and the requirement
it checks (R-P1 ... R-P4, see docs/requirements.md). Expected values come from
the requirements, not from the implementation.
"""
import pytest

from bookstore.pricing import discount_rate, order_total, shipping_fee


# ---------------------------------------------------------------- R-P1
@pytest.mark.parametrize("subtotal", [-1, -500], ids=["BVA-S1 R-P1", "EP-S1 R-P1"])
def test_discount_rate_rejects_negative_subtotal(subtotal):
    with pytest.raises(ValueError):
        discount_rate(subtotal, False, False)


@pytest.mark.parametrize("subtotal", [-1, -500], ids=["BVA-H1 R-P1", "EP-S1 R-P1"])
def test_shipping_fee_rejects_negative_subtotal(subtotal):
    with pytest.raises(ValueError):
        shipping_fee(subtotal, False, False)


def test_order_total_rejects_negative_subtotal():
    """TC-P9, R-P1"""
    with pytest.raises(ValueError):
        order_total(-500, False, False, False)


def test_zero_subtotal_is_valid():
    """BVA-S2, BVA-H2, BVA-T1, R-P1"""
    assert discount_rate(0, True, False) == 10
    assert shipping_fee(0, False, False) == 1000
    assert order_total(0, False, False, False) == 1000


# ---------------------------------------------------------------- R-P2
# Complete discount decision table (DT-D1 ... DT-D8).
@pytest.mark.parametrize(
    "subtotal, premium, coupon, expected_rate",
    [
        (12000, True, True, 15),
        (12000, True, False, 15),
        (12000, False, True, 5),
        (12000, False, False, 0),
        (5000, True, True, 10),
        (5000, True, False, 10),
        (5000, False, True, 5),
        (5000, False, False, 0),
    ],
    ids=[f"DT-D{i} R-P2" for i in range(1, 9)],
)
def test_discount_decision_table(subtotal, premium, coupon, expected_rate):
    assert discount_rate(subtotal, premium, coupon) == expected_rate


# Discount boundaries (BVA-S2 ... BVA-S6).
@pytest.mark.parametrize(
    "subtotal, premium, coupon, expected_rate",
    [
        (0, True, False, 10),
        (9999, True, False, 10),
        (10000, True, False, 15),
        (9999, False, True, 5),
        (10000, False, True, 5),
    ],
    ids=["BVA-S2 R-P2", "BVA-S3 R-P2", "BVA-S4 R-P2", "BVA-S5 R-P2", "BVA-S6 R-P2"],
)
def test_discount_boundaries(subtotal, premium, coupon, expected_rate):
    assert discount_rate(subtotal, premium, coupon) == expected_rate


# ---------------------------------------------------------------- R-P3
# Complete shipping decision table (DT-H1 ... DT-H8).
@pytest.mark.parametrize(
    "subtotal, premium, express, expected_fee",
    [
        (20000, True, True, 0),
        (20000, True, False, 0),
        (20000, False, True, 0),
        (20000, False, False, 0),
        (5000, True, True, 500),
        (5000, True, False, 500),
        (5000, False, True, 1500),
        (5000, False, False, 1000),
    ],
    ids=[f"DT-H{i} R-P3" for i in range(1, 9)],
)
def test_shipping_decision_table(subtotal, premium, express, expected_fee):
    assert shipping_fee(subtotal, premium, express) == expected_fee


# Shipping boundaries (BVA-H2 ... BVA-H8).
@pytest.mark.parametrize(
    "subtotal, premium, express, expected_fee",
    [
        (0, False, False, 1000),
        (14999, False, False, 1000),
        (15000, False, False, 0),
        (14999, False, True, 1500),
        (15000, False, True, 0),
        (14999, True, False, 500),
        (15000, True, False, 0),
    ],
    ids=[f"BVA-H{i} R-P3" for i in range(2, 9)],
)
def test_shipping_boundaries(subtotal, premium, express, expected_fee):
    assert shipping_fee(subtotal, premium, express) == expected_fee


# ---------------------------------------------------------------- R-P4
# Representative EP cases (TC-P1 ... TC-P8) and BVA totals (BVA-T2 ... BVA-T5).
@pytest.mark.parametrize(
    "subtotal, premium, coupon, express, expected_total",
    [
        (5000, False, False, False, 6000),
        (5000, False, True, True, 6250),
        (5000, True, True, False, 5000),
        (12000, True, False, True, 10700),
        (12000, False, True, False, 12400),
        (20000, True, True, True, 17000),
        (20000, False, False, True, 20000),
        (4999, False, True, False, 5750),
        (9999, True, False, False, 9500),
        (10000, True, False, False, 9000),
        (14999, True, False, False, 13250),
        (15000, True, False, False, 12750),
    ],
    ids=[f"TC-P{i} R-P4" for i in range(1, 9)]
    + [f"BVA-T{i} R-P4" for i in range(2, 6)],
)
def test_order_total(subtotal, premium, coupon, express, expected_total):
    assert order_total(subtotal, premium, coupon, express) == expected_total


def test_discount_is_rounded_down():
    """EP-R2, R-P4: 5% of 4,999 is 249.95 cents -> 249."""
    assert order_total(4999, False, True, False) == 4999 - 249 + 1000


def test_shipping_uses_original_subtotal():
    """BVA-T5, R-P4: the discounted amount is below 15,000 but shipping stays free."""
    total = order_total(15000, True, False, False)
    assert total == 15000 - 2250
    assert total < 15000
