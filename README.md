# Online Bookstore testing project
Read the separate student project brief for the authoritative requirements and weekly tasks. Run commands from this directory using Python 3.12.

## Running the final tests

    python -m venv venv
    venv\Scripts\activate            (Windows)
    source venv/bin/activate         (Linux / macOS)

    python -m pip install -r requirements.txt
    python -m pytest -v
    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing

The supplied tests are only a starting point. Preserve the original implementation in Git before making changes. Do not treat the implementation as the specification.

Expected result: 77 passed, 100% statement and branch coverage
(50/50 statements, 26/26 branches).

## Mutation experiment

Applies each mutant in `mutation/mutants.json` to the code one at a time,
runs the given tests and restores the code. The first argument is a label
for the output file `evidence/mutation/results_<label>.json`; use a new
label so the recorded results are not overwritten:

    python mutation/run_mutants.py starter_rerun tests/test_starter.py
    python mutation/run_mutants.py round2_rerun tests

See `docs/phase-b/03_mutation.md` for the results and analysis.

## Phase C: flaky-test demonstration

The intentionally order-dependent demo in `flaky_demo/` is not part of the
test suite (`demo_*.py` files are not collected). To repeat it 10 times
before and after the repair, in file order and with seeded shuffling:

    python flaky_demo/run_repeats.py 10

Results are written to `evidence/phase_c/` and replace the recorded
`flaky_runs.md` and `flaky_runs_full.txt`, so work on a copy to keep them. See `docs/phase-c/` for the CI
evidence and the flaky-test investigation.
