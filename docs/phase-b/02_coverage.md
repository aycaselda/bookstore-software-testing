# Statement and branch coverage (Phase B)

Command (one line), run from the repository root:

```
python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml
```

Percentages below are calculated separately from the `lines-*` and
`branches-*` attributes of each `coverage.xml`. The "Cover" column printed by
coverage.py combines both metrics, (covered lines + covered branches) /
(lines + branches), so it is reported only for reference.

## 1. Results

| Run | Code | Suite | Statements | Statement coverage | Branches | Branch coverage | coverage.py "Cover" | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | original | starter (2 tests) | 30 / 50 | 60.0% | 11 / 26 | 42.3% | 54% | `evidence/baseline/` |
| Before fixes | original | expanded (73 tests) | 50 / 50 | 100.0% | 26 / 26 | 100.0% | 100% | `evidence/phase_b/02_*`, `coverage_expanded_original.xml` |
| After fixes | corrected | starter (2 tests) | 30 / 50 | 60.0% | 11 / 26 | 42.3% | 54% | `evidence/phase_b/04_*`, `coverage_starter_fixed.xml` |
| After fixes | corrected | expanded (73 tests) | 50 / 50 | 100.0% | 26 / 26 | 100.0% | 100% | `evidence/phase_b/05_*`, `coverage_expanded_fixed.xml` |

Check of the combined column for the baseline: (30 + 11) / (50 + 26) = 41 / 76 = 53.9%, printed as 54%.

## 2. Missed statements and branch outcomes at baseline

| File | Line | Missed | Branch outcome never taken | Covered by (expanded suite) |
| --- | --- | --- | --- | --- |
| pricing.py | 2 -> 3 | `raise ValueError` | `subtotal < 0` true | BVA-S1, EP-S1 |
| pricing.py | 4 -> 5 | `return 15` | premium and threshold true | DT-D1, DT-D2, BVA-S4 |
| pricing.py | 6 -> 7 | `return 10` | `premium` true | DT-D5, DT-D6, BVA-S2/S3 |
| pricing.py | 8 -> 9 | `return 5` | `coupon` true | DT-D3, DT-D7, BVA-S5/S6 |
| pricing.py | 14 -> 15 | `raise ValueError` | `subtotal < 0` true | BVA-H1, EP-S1 |
| pricing.py | 16 -> 17 | `return 0` | free-shipping threshold true | DT-H1 to DT-H4, BVA-H4/H6/H8 |
| pricing.py | 18 -> 19 | `return 500` | `premium` true | DT-H5, DT-H6, BVA-H7 |
| pricing.py | 20 -> 21 | `return 1500` | `express` true | DT-H7, BVA-H5 |
| orders.py | 10 -> 11 | `raise ValueError('duplicate order')` | duplicate ID true | EP-O2 |
| orders.py | 12 -> 13 | `raise ValueError('invalid order')` | invalid SKU/quantity/price true | EP-O4, EP-O6, EP-O9, BVA-Q1, BVA-U1 |
| orders.py | 14 -> 15 | `raise ValueError('insufficient stock')` | insufficient stock true | BVA-Q4, EP-O10 |
| orders.py | 22-26 | whole `ship` method | both outcomes of line 24 | ST-1, ST-3, ST-5 |
| orders.py | 28-33 | whole `cancel` method | both outcomes of line 30 | ST-2, ST-4, ST-6, SEQ-3 |

The starter suite exercised only the "false" outcome of every pricing
condition and of the three validation checks in `place`.

## 3. Remaining gaps

None in `bookstore/`: every statement and both outcomes of all 13 decisions
are executed by the expanded suite. The test files themselves are not
measured (`--cov=bookstore`).

## 4. Interpretation

- The expanded suite already reached 100% statement and branch coverage on
  the **original, defective** code. Coverage shows that the defective lines
  were executed; the defects were found because the tests assert the
  required values at the boundaries (BVA-S4, BVA-Q3) and the full
  state-transition table (ST-4).
- A suite can execute a line without checking its result. For example, a
  test calling `discount_rate(12000, True, False)` covers line 5 but cannot
  detect D1, which appears only at exactly 10,000. The mutation experiment
  measures this difference between executing code and detecting faults.

## 5. Environment

The Phase B outputs in `evidence/phase_b/` and the mutation logs in
`evidence/mutation/` were regenerated on 2026-12-22 with the environment the
brief requires (Python 3.12.3, pytest 8.4.2, pytest-cov 7.1.0, coverage
7.18.0, installed from `requirements.txt`), each at the commit it describes:
`6c90a5f` (expanded suite, original code), `a60899b` (after the three fixes),
`a8c27b2` (mutation round 1) and the current `main` (round 2). The first runs
had used Python 3.13 and pytest 9.1.1; all counts and percentages were
identical in both environments.
