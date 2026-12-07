#!/usr/bin/env python
"""E01F (E1P-F): identical frozen agent-generated plans executed physically by B3/B5/B6/B6R/B6D/B6DR/B7; answers from legal evidence."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.runner import main_experiment  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main_experiment("E01F"))
