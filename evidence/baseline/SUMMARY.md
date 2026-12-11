# Baseline results (original starter code, unmodified)

Recorded on 2026-12-11 with Python 3.12.3, pytest 8.4.2, pytest-cov 7.1.0 (see `environment.txt`).

- `python -m pytest -v`: 2 collected, 2 passed (`pytest_verbose.txt`)
- Coverage (`coverage_term.txt`, `coverage_baseline.xml`):

| Metric | Covered / Total | Percentage |
| --- | --- | --- |
| Statement coverage | 30 / 50 | 60.0% |
| Branch coverage | 11 / 26 | 42.3% |
| Combined "Cover" column (coverage.py) | (30 + 11) / (50 + 26) | 54% |

Missed statements: `orders.py` lines 11, 13, 15, 23-26, 29-33; `pricing.py` lines 3, 5, 7, 9, 15, 17, 19, 21.
