#!/usr/bin/env python
"""E2: conditional action scheduling on benchmark-grounded investigations (B2/B3/B5/B6/B7; FIXED_PLAN_LIVE or TRACE_REPLAY)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.runner import main_experiment  # noqa: E402


if __name__ == "__main__":
    # --plans (frozen plan directory) is a common option of every experiment script.
    raise SystemExit(main_experiment("E02"))
