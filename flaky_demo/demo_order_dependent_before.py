"""INTENTIONALLY UNSTABLE - demonstration only, not part of the test suite.

The file name does not start with ``test_``, so ``python -m pytest`` never
collects it. Run it explicitly with flaky_demo/run_repeats.py.

Defect in the tests: all three tests share one module-level Bookstore.
Each test silently relies on the stock left behind by the tests that run
before it, so the tests pass only in the order they are written in this
file (cancel -> ship -> remaining stock). Any other order fails.
"""
from bookstore.orders import Bookstore

STORE = Bookstore({'A': 5})  # shared mutable state: the cause of the problem


def test_cancel_restores_stock():
    """R-O4: cancellation restores the reserved stock (expects stock 5)."""
    STORE.place('C1', 'A', 2, 100)
    STORE.cancel('C1')
    assert STORE.stock['A'] == 5


def test_ship_keeps_stock_reduced():
    """R-O3: shipping does not change stock (expects 5 - 1 = 4)."""
    STORE.place('S1', 'A', 1, 100)
    STORE.ship('S1')
    assert STORE.orders['S1']['status'] == 'SHIPPED'
    assert STORE.stock['A'] == 4


def test_order_exactly_remaining_stock():
    """R-O1: ordering exactly the available stock is permitted (expects 4 left)."""
    STORE.place('R1', 'A', 4, 100)
    assert STORE.stock['A'] == 0
