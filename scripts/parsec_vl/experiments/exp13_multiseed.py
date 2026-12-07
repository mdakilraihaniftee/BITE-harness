#!/usr/bin/env python
"""E13: repeated seeds (default 42,43,44) with grouped resampling."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.runner import main_experiment  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main_experiment("E13"))
