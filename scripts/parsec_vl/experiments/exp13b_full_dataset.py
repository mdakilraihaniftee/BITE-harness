#!/usr/bin/env python
"""E13b: optional full-dataset expansion of compact benchmarks; prints the request size first."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.runner import main_experiment  # noqa: E402


def _extra(p):
    p.add_argument("--dataset", dest="datasets", help="dataset id or short name (e.g. vstar, erqa)")


if __name__ == "__main__":
    raise SystemExit(main_experiment("E13b", extra=_extra))
