"""Run the full Blood Bank Matcher test suite with one command.

Usage:  python run_tests.py
Exit code is 0 when every test passes, 1 otherwise (useful for automatic checks).
Module owner: Loku David Anthony
"""
import sys
import unittest


def main():
    suite = unittest.defaultTestLoader.discover("tests")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print()
    print(f"Tests run: {result.testsRun}   Failures: {len(result.failures)}   Errors: {len(result.errors)}")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
