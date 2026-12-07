#!/usr/bin/env python
"""E2 plan generation: benchmark-grounded conditional investigation plans."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.commands import generate_plans  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(generate_plans())
