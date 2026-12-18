# Online Bookstore testing project
Read the separate student project brief for the authoritative requirements and weekly tasks. Run commands from this directory using Python 3.12.

    python -m pip install -r requirements.txt
    python -m pytest -v
    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing

The supplied tests are only a starting point. Preserve the original implementation in Git before making changes. Do not treat the implementation as the specification.

## Phase C: flaky-test demonstration

The intentionally order-dependent demo in `flaky_demo/` is not part of the
test suite (`demo_*.py` files are not collected). To repeat it 10 times
before and after the repair, in file order and with seeded shuffling:

    python flaky_demo/run_repeats.py 10

Results are written to `evidence/phase_c/`. See `docs/phase-c/` for the CI
evidence and the flaky-test investigation.
