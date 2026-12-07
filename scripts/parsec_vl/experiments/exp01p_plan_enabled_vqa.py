#!/usr/bin/env python
"""E01P (E1P-L): complete live plan-enabled agent loop (B3/B6/B7; B6R recorded NOT_APPLICABLE)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.runner import main_experiment  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main_experiment("E01P"))
