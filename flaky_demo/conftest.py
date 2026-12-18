"""Controlled test ordering for the flaky-test demonstration (Phase C).

When DEMO_SHUFFLE_SEED is set, the collected tests are shuffled with that
seed, so a given seed always gives the same order and every run can be
reproduced. When the variable is not set, pytest keeps the file order,
so normal runs and the CI workflow are unaffected.

Because pytest loads this conftest while collecting from the repository
root, setting the variable there also shuffles the main suite; this was
used to check that the main suite is order-independent
(evidence/phase_c/main_suite_shuffled.txt).
"""
import os
import random


def pytest_collection_modifyitems(config, items):
    seed = os.environ.get("DEMO_SHUFFLE_SEED")
    if seed is None:
        return
    random.Random(int(seed)).shuffle(items)
