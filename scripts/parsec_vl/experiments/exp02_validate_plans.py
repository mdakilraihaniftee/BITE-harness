#!/usr/bin/env python
"""E2 plan validation: structure, applicability, capacity conversion, exact-reference solvability."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.commands import validate_plans  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(validate_plans())
