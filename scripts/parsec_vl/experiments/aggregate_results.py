#!/usr/bin/env python
"""Recompute summaries, metrics and paired statistics from stored records."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.commands import aggregate_results  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(aggregate_results())
