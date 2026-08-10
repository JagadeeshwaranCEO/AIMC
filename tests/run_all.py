"""
Orchestrator — runs the full ACR test suite.

Usage:
    python tests/run_all.py                  # full suite
    python tests/run_all.py --quick           # core tests only (no PyTorch)
    python tests/run_all.py --verbose         # show stdout per file
"""

import argparse
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CORE_TESTS = [
    ("test_runtime.py", None),
    ("test_comprehensive.py", None),
    ("test_pulse_compiler.py", None),
    ("test_2d_mvm.py", None),
    ("smoke_test.py", None),
]

FULL_TESTS = [
    ("test_critical.py", "torch"),
    ("test_acr_revolution.py", None),
    ("test_holy_trinity.py", None),
    ("test_acr_runtime.py", None),
]

ALL_TESTS = CORE_TESTS + FULL_TESTS


def has_torch():
    try:
        import torch
        return True
    except ImportError:
        return False


def run_test(filename, verbose=False, required_dep=None):
    if required_dep == "torch" and not has_torch():
        reason = "PyTorch not installed (install with: pip install torch)"
        print(f"  {filename}: SKIPPED — {reason}")
        return True

    path = os.path.join(ROOT, "tests", filename)
    result = subprocess.run(
        [sys.executable, path],
        capture_output=True, text=True, cwd=ROOT,
    )
    passed = result.returncode == 0
    if verbose or not passed:
        print(result.stdout)
        if result.stderr:
            print(result.stderr)
    else:
        lines = [l for l in result.stdout.strip().split("\n") if l.strip()]
        keywords = ["PASS", "Failed", "FINAL", "Total", "SMOKE", "error:", "passed"]
        summary = next((l for l in reversed(lines) if any(k in l for k in keywords)), lines[-1])
        print(f"  {filename}: {summary[:100]}")
    return passed


def main():
    parser = argparse.ArgumentParser(description="Run ACR test suite")
    parser.add_argument("--quick", action="store_true", help="core tests only")
    parser.add_argument("--verbose", action="store_true", help="show all output")
    args = parser.parse_args()

    tests = CORE_TESTS if args.quick else ALL_TESTS
    total = len(tests)

    print(f"\nACR Test Suite  —  {total} test file{'s' if total > 1 else ''}\n")

    passed_files = 0
    failed_files = 0
    skipped_files = 0

    for i, (filename, dep) in enumerate(tests, 1):
        label = f"[{i}/{total}]"
        print(f"{label} Running {filename}...")
        ok = run_test(filename, verbose=args.verbose, required_dep=dep)
        if ok:
            if dep and not has_torch():
                skipped_files += 1
            else:
                passed_files += 1
        else:
            failed_files += 1
        print()

    print("=" * 60)
    parts = [f"{passed_files} passed"]
    if skipped_files:
        parts.append(f"{skipped_files} skipped")
    if failed_files:
        parts.append(f"{failed_files} failed")
    print(f"Results: {', '.join(parts)}")
    print("=" * 60)

    if failed_files > 0:
        print("\nFailed files:")
        for filename, _ in tests:
            fname = filename if isinstance(filename, str) else filename[0]
            path = os.path.join(ROOT, "tests", fname)
            result = subprocess.run([sys.executable, path], capture_output=True, cwd=ROOT)
            if result.returncode != 0:
                print(f"  tests/{fname}")
        print()

    sys.exit(1 if failed_files > 0 else 0)


if __name__ == "__main__":
    main()
