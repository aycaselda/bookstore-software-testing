"""Order and inventory tests derived from the Phase A designs.

Each test names its design row (EP-O, BVA-Q/U, ST, SEQ, TC-O) and the
requirement it checks (R-O1 ... R-O4, see docs/requirements.md). Every test
gets a fresh Bookstore from a fixture, so tests are independent.
"""
import copy

import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    return Bookstore({'A': 5})


@pytest.fixture
def shop_with_order(shop):
    """Store with order O1 (2 x 100) placed: stock of A is 3."""
    shop.place('O1', 'A', 2, 100)
    return shop


def snapshot(store):
    return copy.deepcopy(store.stock), copy.deepcopy(store.orders)


# ---------------------------------------------------------------- R-O1, R-O2: valid orders
def test_valid_order_is_stored(shop):
    """TC-O1, EP-O1/O3/O5/O8, R-O1, R-O2"""
    total = shop.place('O1', 'A', 2, 2000)
    assert total == 5000  # subtotal 4,000, no discount, shipping 1,000
    assert shop.stock['A'] == 3
    assert shop.orders['O1']['status'] == 'PLACED'
    assert shop.orders['O1']['total'] == 5000
    assert shop.orders['O1']['quantity'] == 2


@pytest.mark.parametrize(
    "quantity, unit_price, expected_total, expected_stock",
    [
        (1, 100, 1100, 4),
        (5, 100, 1500, 0),
        (1, 1, 1001, 4),
    ],
    ids=["BVA-Q2 R-O1", "BVA-Q3 R-O1", "BVA-U2 R-O1"],
)
def test_valid_order_boundaries(shop, quantity, unit_price, expected_total, expected_stock):
    assert shop.place('O1', 'A', quantity, unit_price) == expected_total
    assert shop.stock['A'] == expected_stock
    assert shop.orders['O1']['status'] == 'PLACED'


def test_order_total_uses_pricing_rules(shop):
    """R-O2, R-P2: premium order of 10,000 gets 15% and premium shipping."""
    assert shop.place('O1', 'A', 4, 2500, premium=True) == 10000 - 1500 + 500


# ---------------------------------------------------------------- R-O1: invalid orders
@pytest.mark.parametrize(
    "sku, quantity, unit_price",
    [
        ('Z', 1, 100),
        ('A', 0, 100),
        ('A', -1, 100),
        ('A', 6, 100),
        ('A', 1, 0),
        ('A', 1, -100),
    ],
    ids=[
        "EP-O4 unknown SKU R-O1",
        "BVA-Q1 quantity 0 R-O1",
        "EP-O6 quantity -1 R-O1",
        "BVA-Q4 quantity over stock R-O1",
        "BVA-U1 price 0 R-O1",
        "EP-O9 price -100 R-O1",
    ],
)
def test_invalid_order_rejected_without_side_effects(shop, sku, quantity, unit_price):
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O1', sku, quantity, unit_price)
    assert snapshot(shop) == before


def test_duplicate_order_id_rejected(shop_with_order):
    """EP-O2, TC-O2, R-O1"""
    before = snapshot(shop_with_order)
    with pytest.raises(ValueError):
        shop_with_order.place('O1', 'A', 1, 100)
    assert snapshot(shop_with_order) == before


def test_order_with_zero_stock_rejected():
    """EP-O10, TC-O7, R-O1"""
    store = Bookstore({'A': 0})
    with pytest.raises(ValueError):
        store.place('O1', 'A', 1, 100)
    assert store.stock == {'A': 0}
    assert store.orders == {}


def test_store_copies_initial_stock():
    """R-O2: placing an order must not modify the caller's stock dictionary."""
    initial = {'A': 5}
    Bookstore(initial).place('O1', 'A', 2, 100)
    assert initial == {'A': 5}


# ---------------------------------------------------------------- R-O3, R-O4: state transitions
def test_ship_placed_order(shop_with_order):
    """ST-1, R-O3"""
    shop_with_order.ship('O1')
    assert shop_with_order.orders['O1']['status'] == 'SHIPPED'
    assert shop_with_order.stock['A'] == 3


def test_cancel_placed_order(shop_with_order):
    """ST-2, R-O3"""
    shop_with_order.cancel('O1')
    assert shop_with_order.orders['O1']['status'] == 'CANCELLED'
    assert shop_with_order.stock['A'] == 5


@pytest.mark.parametrize(
    "first, second",
    [
        ('ship', 'ship'),
        ('ship', 'cancel'),
        ('cancel', 'ship'),
        ('cancel', 'cancel'),
    ],
    ids=[
        "ST-3 SHIPPED ship R-O4",
        "ST-4 SHIPPED cancel R-O4",
        "ST-5 CANCELLED ship R-O4",
        "ST-6 CANCELLED cancel R-O4",
    ],
)
def test_invalid_transition_rejected_without_side_effects(shop_with_order, first, second):
    getattr(shop_with_order, first)('O1')
    before = snapshot(shop_with_order)
    with pytest.raises(ValueError):
        getattr(shop_with_order, second)('O1')
    assert snapshot(shop_with_order) == before


@pytest.mark.parametrize("event", ['ship', 'cancel'], ids=["ST-7 R-O4", "ST-8 R-O4"])
def test_unknown_order_id_raises_key_error(shop_with_order, event):
    """TC-O8, EP-K2"""
    before = snapshot(shop_with_order)
    with pytest.raises(KeyError):
        getattr(shop_with_order, event)('NOPE')
    assert snapshot(shop_with_order) == before


def test_cancel_restores_only_its_own_quantity(shop):
    """SEQ-3, R-O2, R-O3"""
    shop.place('O1', 'A', 2, 100)
    shop.place('O2', 'A', 1, 100)
    shop.cancel('O1')
    assert shop.stock['A'] == 4
    assert shop.orders['O1']['status'] == 'CANCELLED'
    assert shop.orders['O2']['status'] == 'PLACED'


# ---------------------------------------------------------------- added after mutation round 1
@pytest.mark.parametrize(
    "first, second",
    [('ship', 'ship'), ('ship', 'cancel'), ('cancel', 'ship'), ('cancel', 'cancel')],
    ids=["ST-3 msg", "ST-4 msg", "ST-5 msg", "ST-6 msg"],
)
def test_invalid_transition_reports_transition_error(shop_with_order, first, second):
    """R-O4 (diagnostics). Added for surviving mutant M15: the existing tests
    only checked the exception type, so a changed message went unnoticed. The
    message distinguishes a rejected transition from the order-validation
    errors raised by place()."""
    getattr(shop_with_order, first)('O1')
    with pytest.raises(ValueError, match="invalid transition"):
        getattr(shop_with_order, second)('O1')
