# Local Windows baseline run

Same starter code and tests, run on the student's own machine on 2026-12-11
(Windows, Python 3.12.0, pytest 8.4.2, pytest-cov 7.1.0).

- `01_baseline_tests.txt`: `python -m pytest -v` (2 passed)
- `02_baseline_coverage.txt`: `python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing`

Results are identical to the Linux run in the parent folder
(50 statements / 20 missed, 26 branches / 11 covered, 54% combined),
so the baseline is reproducible across platforms.
