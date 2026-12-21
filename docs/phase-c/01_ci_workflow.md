# Continuous integration (Phase C)

## 1. Inspection of the supplied workflow

File: `.github/workflows/tests.yml`, unchanged from the starter project.

```yaml
name: Bookstore tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - run: python -m pip install -r requirements.txt
      - run: python -m pytest -v --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: coverage
          path: coverage.xml
```

| Aspect | Setting | Observation |
| --- | --- | --- |
| Trigger | `on: [push, pull_request]` | Runs on every push to any branch and on every pull request. No branch or path filter, so documentation-only commits also run the tests. |
| Runner | `ubuntu-latest`, one job `test` | Hosted Linux VM, fresh for every run. In our runs it resolved to an Ubuntu 26.04 image (see the "Set up job" log). Only one OS is tested; no matrix. |
| Checkout | `actions/checkout@v4` | Checks out the pushed commit. |
| Python version | `actions/setup-python@v5`, `'3.12'` | Matches the required Python 3.12. Quoted, so YAML does not turn it into the number 3.12. |
| Installation | `python -m pip install -r requirements.txt` | Installs `pytest>=8,<9` and `pytest-cov>=5,<8`. Ranges are not pinned, so a later run can install newer versions inside these ranges (our runs installed pytest 8.4.2, pytest-cov 7.1.0, coverage 7.18.0). No pip cache. |
| Tests | `python -m pytest -v ...` | Runs the whole suite verbosely. A failing test gives exit code 1, which fails the step and the job (red run). |
| Coverage | `--cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml` | Statement and branch coverage of the `bookstore` package, printed in the log with missing lines and written to `coverage.xml`. There is no `--cov-fail-under`, so coverage is reported but never enforced. |
| Artifact upload | `actions/upload-artifact@v4`, `if: always()`, name `coverage` | Uploads `coverage.xml` even when the test step has failed, so coverage of failing runs is also kept. |

Other observations:

* The flaky-test demonstration in `flaky_demo/` is not collected by this
  workflow (its files are `demo_*.py`), so CI runs only the final suite.
* The run log shows a GitHub warning that the actions in the workflow target
  Node.js 20, which is deprecated and forced to run on Node.js 24. It does not
  affect the results; updating the action versions would remove it. The
  workflow was left unchanged because it was supplied with the project.

## 2. CI runs

Three consecutive pushes to `main` on 2026-12-18, each pushed only after the
previous run had finished, so every commit has its own run. Full logs
(downloaded with `gh run view <id> --log`) are in `evidence/phase_c/ci/`.

| # | Commit | Purpose | Run | Result | Tests | Coverage (stmt / branch) | Artifact |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `5e77b2c` | Corrected application + Phase C files | [50305077617](https://github.com/aycaselda/bookstore-software-testing/actions/runs/50305077617) | success | 77 passed | 50/50, 26/26 | `coverage` uploaded |
| 2 | `750e77a` | Temporary fault | [50305172681](https://github.com/aycaselda/bookstore-software-testing/actions/runs/50305172681) | **failure** | 5 failed, 72 passed | 50/50, 26/26 | `coverage` uploaded (`if: always()`) |
| 3 | `17018b3` | Fault reverted | [50305265456](https://github.com/aycaselda/bookstore-software-testing/actions/runs/50305265456) | success | 77 passed | 50/50, 26/26 | `coverage` uploaded |

All three runs used the same environment: Ubuntu 26.04 runner image
20261214.36.1, Python 3.12, pytest 8.4.2, pytest-cov 7.1.0, coverage 7.18.0.

### 2.1 Run 1: successful baseline

The corrected implementation with the expanded suite: `77 passed`, coverage
`TOTAL 50 0 26 0 100%`, artifact uploaded. Log:
`evidence/phase_c/ci/run1_green_50305077617.log`.

### 2.2 Run 2: temporary fault

Fault introduced in `bookstore/pricing.py`, `shipping_fee`, line 16
(relational operator replacement, the same change as mutant M6):

```diff
-    if subtotal >= 15000:
+    if subtotal > 15000:
```

This violates R-P3 ("shipping is free for subtotals of at least 15,000
cents"): a subtotal of exactly 15,000 would be charged shipping.

The test step failed with `##[error]Process completed with exit code 1.`;
the run is marked as failed on the commit. Failing tests from the log
(`evidence/phase_c/ci/run2_fault_50305172681.log`):

| Test | Requirement | Assertion in log |
| --- | --- | --- |
| `test_shipping_boundaries[BVA-H4 R-P3]` | R-P3, non-premium standard at 15,000 | `assert 1000 == 0` |
| `test_shipping_boundaries[BVA-H6 R-P3]` | R-P3, non-premium express at 15,000 | `assert 1500 == 0` |
| `test_shipping_boundaries[BVA-H8 R-P3]` | R-P3, premium at 15,000 | `assert 500 == 0` |
| `test_order_total[BVA-T5 R-P4]` | R-P4, total at the shipping threshold | `assert 13250 == 12750` |
| `test_shipping_uses_original_subtotal` | R-P4, eligibility uses original subtotal | `assert 13250 == (15000 - 2250)` |

All five are boundary-value tests at exactly 15,000 cents. Tests with
subtotals away from the threshold still passed (72), which shows that the
fault was found by the boundary value analysis, not by the suite as a whole.
Because of `if: always()` the coverage artifact was still uploaded.

Coverage of the faulty run was still `100%` statements and branches: the
faulty line is executed and both of its branch outcomes are taken, but with
the wrong result. Coverage alone would not have revealed this fault; the
assertions did.

### 2.3 Run 3: correct code restored

Commit `17018b3` reverts the fault (`git revert`); the application code is
identical to run 1 (`git diff 5e77b2c 17018b3` is empty). Result:
`77 passed`, 100% statement and branch coverage, artifact uploaded. Log:
`evidence/phase_c/ci/run3_restored_50305265456.log`.

## 3. How CI supported regression testing

* Every push ran the whole suite on a clean machine with the required
  Python 3.12, independent of the local setup (the flaky-test demo, for
  example, was run locally with Python 3.13 on Windows).
* The regression in run 2 was reported within about 20 seconds of the push,
  with the names of the failing tests and their requirement IDs, which point
  directly at R-P3 and the 15,000-cent boundary.
* The red/green status is attached to each commit in the history, so it is
  visible which commit introduced the problem and which one fixed it.
* Limitations: the workflow does not block a push to `main` (no branch
  protection or required check), so the faulty commit still reached `main`;
  CI only reports. It also runs a single OS and Python version, and coverage
  is not enforced with a threshold.
