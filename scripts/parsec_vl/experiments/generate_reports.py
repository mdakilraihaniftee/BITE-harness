#!/usr/bin/env python
"""Regenerate per-experiment and aggregate reports from stored records."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.commands import generate_reports  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(generate_reports())
