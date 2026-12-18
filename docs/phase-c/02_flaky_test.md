# Flaky / order-dependent test investigation (Phase C)

## 1. What was demonstrated

A separate demonstration in `flaky_demo/` (not part of the final suite):

| File | Role |
| --- | --- |
| `flaky_demo/demo_order_dependent_before.py` | Intentionally order-dependent tests (unstable version) |
| `flaky_demo/demo_order_dependent_after.py` | The same three checks after the repair |
| `flaky_demo/conftest.py` | Controlled test order: shuffles tests with a fixed seed from `DEMO_SHUFFLE_SEED` |
| `flaky_demo/run_repeats.py` | Runs each version 10 times in file order and 10 times shuffled, writes the evidence |

The demo files are named `demo_*.py`, not `test_*.py`, so `python -m pytest`
and the CI workflow never collect them: the intentionally unstable tests are
not in the final suite. The main suite still reports 77 tests.

The three tests check real requirements (R-O1 ordering exactly the available
stock, R-O3 shipping keeps stock, R-O4 cancellation restores stock); the
application code is correct and unchanged. Only the tests are faulty.

## 2. Cause

All three tests in the unstable version use one module-level object:

```python
STORE = Bookstore({'A': 5})  # shared mutable state
```

Each test changes `STORE.stock` and `STORE.orders`, and each assertion
silently assumes the state left by the tests that ran before it:

| Test | Hidden assumption |
| --- | --- |
| `test_cancel_restores_stock` | stock of A is still 5 when it starts |
| `test_ship_keeps_stock_reduced` | stock is 5 when it starts (expects 4 afterwards) |
| `test_order_exactly_remaining_stock` | exactly 4 are left, i.e. the ship test already ran |

This is the shared-state pattern from lecture note 5.13 (a global `cart`
list shared by tests), applied to the bookstore's inventory.

These assumptions hold only for the order cancel -> ship -> remaining, which
is the order in the file. pytest runs tests in file order by default, so the
problem is invisible in normal runs and appears as soon as the order changes
(a test-order plugin such as pytest-randomly, running a single test with
`-k`, splitting tests across parallel workers, or someone reordering the
file). That is why this kind of test is flaky in practice: the same code
passes or fails depending on how the tests are scheduled.

To make the order change controlled and reproducible, `conftest.py` shuffles
the collected tests with `random.Random(seed)` when `DEMO_SHUFFLE_SEED` is set.
Seed *n* always gives the same order, so every failing run below can be
reproduced exactly.

## 3. Repair

Isolation through a function-scoped fixture (as in lecture note 5.13.3),
plus explicit preconditions:

```python
@pytest.fixture
def store():
    return Bookstore({'A': 5})  # new object for every test
```

* every test receives its own fresh `Bookstore`, so nothing leaks between tests;
* `test_order_exactly_remaining_stock` now creates its own precondition
  (places one item and asserts that 4 are left) instead of inheriting it from
  another test.

The assertions were not weakened: the repaired tests check the same values.

## 4. Results (10 repetitions each, before and after)

Command (from the repository root): `python flaky_demo/run_repeats.py 10`

| Version | Mode | Green runs | Red runs |
| --- | --- | --- | --- |
| before | file order | 10 / 10 | 0 / 10 |
| before | shuffled (seeds 1-10) | 1 / 10 | 9 / 10 |
| after | file order | 10 / 10 | 0 / 10 |
| after | shuffled (seeds 1-10) | 10 / 10 | 0 / 10 |

Per-run execution order and pass/fail counts are in
`evidence/phase_c/flaky_runs.md`; the complete pytest output of all 40 runs
is in `evidence/phase_c/flaky_runs_full.txt`. Runs were made locally with
Python 3.13 on Windows (Python 3.12 was not installed on the machine; the demo
uses no version-specific features).

Observations:

* In file order the unstable version passed 10 of 10 times. Repeating a test
  without changing the order does not reveal this kind of dependency.
* Shuffled, it passed only when the seed happened to reproduce the file order
  (seed 5). Failure counts per run ranged from 1 to 3 out of 3 tests,
  depending on which test consumed the stock first.
* After the repair every run passed in every order, including the same seeds
  that failed before.

## 5. Check that the main suite is order-independent

The main suite already uses fresh objects (`shop` fixtures in
`tests/test_orders.py`). Because the conftest hook is also loaded when pytest
collects from the repository root, the same seeds shuffle the whole suite:

```
DEMO_SHUFFLE_SEED=<seed> python -m pytest -q -p no:cacheprovider
```

Seeds 1-10: 77 passed every time (`evidence/phase_c/main_suite_shuffled.txt`).
It was confirmed with `-v` that the seed really changes the execution order.

## 6. Limitations

* Order dependence is only one source of flakiness. Timing assumptions
  (lecture note 5.14) and external dependencies (5.15) are not demonstrated
  here; the bookstore application has no threads or external services.
* For the three demo tests, seeds 1-10 happened to produce all 3! = 6 possible
  orders, and only one of them (the file order) passes in the unstable version.
  For the main suite, ten shuffled orders are a small sample of 77! orders:
  passing them shows that these orders expose no dependency, not a proof of
  independence.
