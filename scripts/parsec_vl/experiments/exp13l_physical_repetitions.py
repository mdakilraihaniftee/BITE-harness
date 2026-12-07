#!/usr/bin/env python
"""E13L: repeated physical timing (12 plans x 3 repetitions, B3/B6/B6R/B7, nested in plan identity)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.runner import main_experiment  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main_experiment("E13L"))
