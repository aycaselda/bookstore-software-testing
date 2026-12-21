# Controlled mutation experiment (Phase B)

## 1. Set-up

- **Baseline:** the corrected implementation (after fixes D1-D3). Both suites
  pass on it before any mutant is applied (starter 2/2, expanded 73/73).
- **Mutants:** 15 distinct single-change mutants in `mutation/mutants.json`,
  using relational, arithmetic, Boolean and constant replacement.
- **Procedure:** `mutation/run_mutants.py` applies one mutant, runs a suite,
  records the outcome and the failing tests, and restores the original file
  before the next mutant. No mutant is committed to the application.
- **Reproduce:** the first argument names the output file
  (`evidence/mutation/results_<label>.json`), so use a new label to keep the
  recorded logs: `python mutation/run_mutants.py starter_rerun tests/test_starter.py`
  and `python mutation/run_mutants.py round2_rerun tests` on the current code.
  Round 1 used the suite before the M15 test was added: check out `a8c27b2`
  first to repeat it.
- **Raw logs:** `evidence/mutation/results_starter.json`,
  `results_expanded.json` (round 1), `results_expanded_round2.json` (round 2).

**Classification:** killed = at least one test fails; survived = all tests pass;
invalid = the mutant cannot be imported or collected; timeout = the run exceeds
60 s. Invalid and timeout mutants: 0. No mutant was classified as
equivalent (see M15 below).

## 2. Results

| ID | Location | Operator | Original | Mutant | Starter suite | Expanded, round 1 | Expanded, round 2 | Tests that kill it (round 2) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M1 | `pricing.py`:2 | relational | `if subtotal < 0:` | `if subtotal <= 0:` | survived | killed | killed | `test_zero_subtotal_is_valid`, `test_discount_boundaries[BVA-S2 R-P2]` |
| M2 | `pricing.py`:4 | relational | `subtotal >= 10000` | `subtotal > 10000` | survived | killed | killed | `test_order_total_uses_pricing_rules`, `test_discount_boundaries[BVA-S4 R-P2]` (+1 more) |
| M3 | `pricing.py`:4 | Boolean | `if premium and subtotal` | `if premium or subtotal` | survived | killed | killed | `test_zero_subtotal_is_valid`, `test_discount_decision_table[DT-D3 R-P2]` (+10 more) |
| M4 | `pricing.py`:5 | constant | `return 15` | `return 10` | survived | killed | killed | `test_order_total_uses_pricing_rules`, `test_discount_decision_table[DT-D1 R-P2]` (+8 more) |
| M5 | `pricing.py`:8 | Boolean | `if coupon:` | `if not coupon:` | survived | killed | killed | `test_valid_order_is_stored`, `test_valid_order_boundaries[BVA-Q2 R-O1]` (+13 more) |
| M6 | `pricing.py`:16 | relational | `if subtotal >= 15000:` | `if subtotal > 15000:` | survived | killed | killed | `test_shipping_boundaries[BVA-H4 R-P3]`, `test_shipping_boundaries[BVA-H6 R-P3]` (+3 more) |
| M7 | `pricing.py`:21 | constant | `return 1500` | `return 1000` | survived | killed | killed | `test_shipping_decision_table[DT-H7 R-P3]`, `test_shipping_boundaries[BVA-H5 R-P3]` (+1 more) |
| M8 | `pricing.py`:26 | arithmetic | `// 100` | `/ 100` | survived | killed | killed | `test_order_total[TC-P8 R-P4]`, `test_order_total[BVA-T2 R-P4]` (+2 more) |
| M9 | `pricing.py`:27 | arithmetic | `return subtotal - discount` | `return subtotal + discount` | survived | killed | killed | `test_order_total_uses_pricing_rules`, `test_order_total[TC-P2 R-P4]` (+11 more) |
| M10 | `orders.py`:12 | relational | `quantity <= 0` | `quantity < 0` | survived | killed | killed | `test_invalid_order_rejected_without_side_effects[BVA-Q1 quantity 0 R-O1]` |
| M11 | `orders.py`:14 | relational | `if quantity > self.stock[sku]:` | `if quantity >= self.stock[sku]:` | survived | killed | killed | `test_valid_order_boundaries[BVA-Q3 R-O1]` |
| M12 | `orders.py`:17 | arithmetic | `self.stock[sku] -= quantity` | `self.stock[sku] += quantity` | killed | killed | killed | `test_valid_order_is_stored`, `test_valid_order_boundaries[BVA-Q2 R-O1]` (+6 more) |
| M13 | `orders.py`:30 | relational | `if order['status'] != 'PLACED':` | `if order['status'] == 'CANCELLED':` | survived | killed | killed | `test_invalid_transition_rejected_without_side_effects[ST-4 SHIPPED cancel R-O4]`, `test_invalid_transition_reports_transition_error[ST-4 msg]` |
| M14 | `orders.py`:32 | arithmetic | `self.stock[order['sku']] += order['quantity']` | `self.stock[order['sku']] -= order['quantity']` | survived | killed | killed | `test_cancel_placed_order`, `test_cancel_restores_only_its_own_quantity` |
| M15 | `orders.py`:31 | constant | `raise ValueError('invalid transition')` | `raise ValueError('bad transition')` | survived | survived | killed | `test_invalid_transition_reports_transition_error[ST-4 msg]`, `test_invalid_transition_reports_transition_error[ST-6 msg]` |

Complete lists of killing tests are in the JSON logs.

## 3. Mutation scores

Mutation score = killed / (killed + non-equivalent survived) x 100.
Equivalent, invalid and timeout mutants: 0 / 0 / 0, so all 15 mutants count.

| Suite | Tests | Killed | Survived | Score |
| --- | --- | --- | --- | --- |
| Starter | 2 | 1 | 14 | 6.7% |
| Expanded, round 1 | 73 | 14 | 1 | 93.3% |
| Expanded, round 2 | 77 | 15 | 0 | 100.0% |

## 4. Analysis

**Starter suite.** Only M12 (stock increased instead of decreased) is killed,
by `test_order_reduces_stock`. The suite never calls a premium, coupon,
express, boundary or lifecycle case, so 14 of 15 faults go unnoticed.

**Surviving mutant M15 (round 1).** M15 changes only the text of the
`ValueError` raised by `cancel` for an invalid transition. It was not assumed
to be equivalent: the program's observable behaviour differs (the message),
even though the exception type required by R-O4 is unchanged. The expanded
suite missed it because every invalid-transition test used
`pytest.raises(ValueError)` without checking the message. In round 2 the test
`test_invalid_transition_reports_transition_error` checks that rejected
transitions report "invalid transition", which also separates them from the
validation errors raised by `place`. M15 is now killed by the ST-4 and ST-6
message cases. Limitation: this assertion goes beyond the functional
requirements, which specify only the exception type.

**Single-row kills.** M10, M11 and M13 are each killed by exactly one design
row (BVA-Q1, BVA-Q3 and ST-4; in round 2, ST-4 has two tests). These are boundary and state-table cases; an
equivalence-partitioning-only suite with mid-range values would let them
survive. M11 reintroduces defect D2 and M13 reintroduces D3.

## 5. Coverage versus mutation score

| Suite | Statement coverage | Branch coverage | Mutation score |
| --- | --- | --- | --- |
| Starter | 60.0% | 42.3% | 6.7% |
| Expanded, round 1 | 100.0% | 100.0% | 93.3% |
| Expanded, round 2 | 100.0% | 100.0% | 100.0% |

Coverage measures whether code is **executed**; the mutation score measures
whether a change in that code is **detected** by an assertion. In round 1 the
expanded suite already had 100% statement and branch coverage, yet M15
survived: line 31 was executed by two tests (ST-4 and ST-6), but neither checked the result that
the mutant changed. The starter suite executes line 17 and kills M12, but it
also executes lines 4, 16, 26 and 27 and still lets M2, M6, M8 and M9 survive,
because it never asserts on the values those lines produce. High coverage is
therefore necessary but not sufficient for fault detection.
