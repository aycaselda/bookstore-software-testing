"""Repaired version of demo_order_dependent_before.py.

Repair: isolation. Each test receives a fresh Bookstore from a fixture and
creates its own preconditions explicitly, so no test depends on what
another test did and the result is the same in every order.
"""
import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def store():
    return Bookstore({'A': 5})  # new object for every test


def test_cancel_restores_stock(store):
    """R-O4: cancellation restores the reserved stock."""
    store.place('C1', 'A', 2, 100)
    store.cancel('C1')
    assert store.stock['A'] == 5


def test_ship_keeps_stock_reduced(store):
    """R-O3: shipping does not change stock."""
    store.place('S1', 'A', 1, 100)
    store.ship('S1')
    assert store.orders['S1']['status'] == 'SHIPPED'
    assert store.stock['A'] == 4


def test_order_exactly_remaining_stock(store):
    """R-O1: ordering exactly the available stock is permitted.

    The precondition (4 left) is now created inside the test instead of
    being inherited from test_ship_keeps_stock_reduced.
    """
    store.place('S1', 'A', 1, 100)
    assert store.stock['A'] == 4
    store.place('R1', 'A', 4, 100)
    assert store.stock['A'] == 0
