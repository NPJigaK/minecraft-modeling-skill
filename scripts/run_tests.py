#!/usr/bin/env python3
"""Run the repository's Python tests and fail if none run."""

import sys
import unittest
from pathlib import Path


def run_suite(tests):
    suite = unittest.TestLoader().discover(str(tests))
    if suite.countTestCases() == 0:
        print("No Python tests found in tests/.", file=sys.stderr)
        return 1

    result = unittest.TextTestRunner().run(suite)
    return 0 if result.wasSuccessful() and result.testsRun else 1


if __name__ == "__main__":
    sys.exit(run_suite(Path(__file__).resolve().parents[1] / "tests"))
