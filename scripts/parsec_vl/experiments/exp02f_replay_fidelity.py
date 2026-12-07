#!/usr/bin/env python
"""E02F: physical-versus-replay fidelity (prospective and retrospective replay of the E02L/E04L physical records)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.runner import main_experiment  # noqa: E402


def _extra(p):
    p.add_argument("--input-run", help="run directory whose E02L/E04L physical records are replayed (default: this run)")


if __name__ == "__main__":
    raise SystemExit(main_experiment("E02F", extra=_extra))
