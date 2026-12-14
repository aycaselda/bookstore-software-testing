# Defect reports (Phase B)

The expanded suite (73 tests) was run against the original implementation
(commit `9944865`, branch `baseline`) before any code change. Result:
68 passed, 5 failed. Full output:
`evidence/phase_b/01_expanded_suite_on_original_code.txt`.

The 5 failures come from 3 distinct defects. All failures were recorded
before fixing. Each defect was then corrected in its own commit.

| ID | Summary | Requirement | Location | Failing tests |
| --- | --- | --- | --- | --- |
| D1 | Premium discount threshold excludes exactly 10,000 | R-P2 | `bookstore/pricing.py`, line 4 | 3 |
| D2 | Ordering exactly the available stock is rejected | R-O1 | `bookstore/orders.py`, line 14 | 1 |
| D3 | A SHIPPED order can be cancelled and its stock restored | R-O3, R-O4 | `bookstore/orders.py`, line 30 | 1 |

## D1: Premium discount threshold excludes exactly 10,000

- **Requirement (R-P2):** premium customers receive 15% for subtotals of
  *at least* 10,000 cents.
- **Reproducing tests:**
  - `tests/test_pricing.py::test_discount_boundaries[BVA-S4 R-P2]`
  - `tests/test_pricing.py::test_order_total[BVA-T3 R-P4]`
  - `tests/test_orders.py::test_order_total_uses_pricing_rules`
- **Steps:** `discount_rate(10000, premium=True, coupon=False)`
- **Expected:** rate 15; `order_total(10000, True, False, False)` = 10,000 - 1,500 + 500 = 9,000.
- **Actual:** rate 10; total 9,500.
- **Cause:** the condition is `subtotal > 10000`, a strict comparison, so the
  boundary value itself falls into the 10% branch.
- **Proposed correction:** `if premium and subtotal >= 10000:`
- **Why the starter tests missed it:** no starter test uses a premium customer;
  line 5 was never executed (baseline coverage).
- **Fix commit:** `Fix: premium discount applies from 10,000 cents (D1)`

## D2: Ordering exactly the available stock is rejected

- **Requirement (R-O1):** a new order needs sufficient stock; ordering exactly
  the available stock is permitted.
- **Reproducing test:** `tests/test_orders.py::test_valid_order_boundaries[BVA-Q3 R-O1]`
- **Steps:** `Bookstore({'A': 5}).place('O1', 'A', 5, 100)`
- **Expected:** total 1,500 is returned, stock of A becomes 0, order O1 is PLACED.
- **Actual:** `ValueError('insufficient stock')`; stock stays `{'A': 5}`, no order.
- **Cause:** the check is `quantity >= self.stock[sku]`, which treats
  quantity == stock as insufficient.
- **Proposed correction:** `if quantity > self.stock[sku]:`
- **Why the starter tests missed it:** the starter order uses quantity 2 with
  stock 5, far from the boundary.
- **Fix commit:** `Fix: allow ordering exactly the available stock (D2)`

## D3: A SHIPPED order can be cancelled and its stock restored

- **Requirement (R-O3, R-O4):** only PLACED orders can be cancelled; SHIPPED is
  terminal; an invalid transition raises `ValueError` and changes neither
  state nor inventory.
- **Reproducing test:**
  `tests/test_orders.py::test_invalid_transition_rejected_without_side_effects[ST-4 SHIPPED cancel R-O4]`
- **Steps:** store `{'A': 5}`; `place('O1', 'A', 2, 100)`; `ship('O1')`; `cancel('O1')`
- **Expected:** `ValueError`; O1 stays SHIPPED; stock of A stays 3.
- **Actual:** no exception; O1 becomes CANCELLED; stock of A becomes 5, so
  stock for goods that were already shipped is put back on sale.
- **Cause:** `cancel` only rejects the CANCELLED state
  (`if order['status'] == 'CANCELLED'`) instead of accepting only PLACED.
- **Proposed correction:** `if order['status'] != 'PLACED':` (same rule as `ship`).
- **Why the starter tests missed it:** `ship` and `cancel` were never called by
  the starter suite (lines 23-33 uncovered at baseline).
- **Fix commit:** `Fix: only PLACED orders can be cancelled (D3)`

## Checks that found no defect

The remaining 68 tests passed on the original code. In particular, negative
subtotals, coupon/premium non-stacking, rounding down, shipping on the original
subtotal, all shipping fees, invalid order inputs without side effects,
duplicate IDs, unknown order IDs (`KeyError`), and cancel-once behaviour for
CANCELLED orders behave as required.
