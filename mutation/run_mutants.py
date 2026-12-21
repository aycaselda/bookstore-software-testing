"""Controlled mutation experiment.

Applies one mutant at a time to the corrected implementation, runs a test
suite, records the outcome and the tests that failed, and restores the
original file before the next mutant. No mutant is ever left in place.

Usage (from the repository root, with the venv active):
    python mutation/run_mutants.py starter_rerun tests/test_starter.py
    python mutation/run_mutants.py round2_rerun  tests

The first argument names the output file evidence/mutation/results_<label>.json.
Use a new label: "starter", "expanded" and "expanded_round2" are the recorded
results and would be overwritten.
"""
import json
import os
import pathlib
import shutil
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TIMEOUT = 60


def clear_bytecode():
    # A mutant and the original line can have the same length and be written in
    # the same second; Python could then reuse a stale cached .pyc file. Remove
    # the caches and disable bytecode writing so every run imports the source.
    for cache in ROOT.rglob("__pycache__"):
        shutil.rmtree(cache, ignore_errors=True)


def run_suite(target):
    clear_bytecode()
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    cmd = [sys.executable, "-m", "pytest", "-q", "--tb=no", "-p", "no:cacheprovider", "-rf", target]
    try:
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=TIMEOUT, env=env)
    except subprocess.TimeoutExpired:
        return "timeout", [], ""
    out = proc.stdout + proc.stderr
    if proc.returncode in (2, 3, 4):  # interrupted / internal / usage error, e.g. SyntaxError on import
        return "invalid", [], out
    failed = []
    for line in out.splitlines():
        if line.startswith("FAILED "):
            node = line[len("FAILED "):]
            # parametrized ids can contain spaces; the id ends at the closing bracket
            node = node[: node.index("]") + 1] if "[" in node.split(" - ")[0] else node.split(" - ")[0]
            failed.append(node)
    return ("killed" if proc.returncode == 1 else "survived"), failed, out


def main():
    label, target = sys.argv[1], sys.argv[2]
    mutants = json.loads((ROOT / "mutation" / "mutants.json").read_text())

    clean, _, out = run_suite(target)
    if clean != "survived":
        sys.exit(f"Baseline suite does not pass on the unmutated code:\n{out}")

    results = []
    for m in mutants:
        path = ROOT / m["file"]
        original_text = path.read_text()
        lines = original_text.splitlines(keepends=True)
        line = lines[m["line"] - 1]
        if line.count(m["original"]) != 1:
            sys.exit(f"{m['id']}: original expression not found exactly once on line {m['line']}")
        lines[m["line"] - 1] = line.replace(m["original"], m["mutant"])
        try:
            path.write_text("".join(lines))
            outcome, failed, _ = run_suite(target)
        finally:
            path.write_text(original_text)  # restore baseline after every run
        results.append({**m, "outcome": outcome, "killing_tests": failed})
        print(f"{m['id']:>4} {m['file']}:{m['line']:<3} {outcome:<9} {len(failed)} failing test(s)")

    out_path = ROOT / "evidence" / "mutation" / f"results_{label}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2) + "\n")
    print(f"Saved {out_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
