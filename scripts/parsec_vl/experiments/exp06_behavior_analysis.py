#!/usr/bin/env python
"""E6: agent behaviour and applicability analysis of recorded E1/E2 results (no new model calls)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.runner import main_experiment  # noqa: E402


def _extra(p):
    p.add_argument("--input-run", help="run directory whose E01/E02 records are analyzed (default: this run)")


if __name__ == "__main__":
    raise SystemExit(main_experiment("E06", extra=_extra))
