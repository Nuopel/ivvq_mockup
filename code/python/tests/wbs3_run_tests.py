"""Consolidated test runner for the Python WBS3 package."""

from __future__ import annotations

from pathlib import Path

import pytest


def main() -> int:
    """Run the full Python test suite for WBS3."""
    tests_dir = Path(__file__).resolve().parent
    return pytest.main([str(tests_dir)])


if __name__ == "__main__":
    raise SystemExit(main())
