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

<!-- RUNS -->
