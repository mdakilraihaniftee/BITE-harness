#!/usr/bin/env python
"""Main-paper master runner (smoke executes; minor/full print the plan unless --execute)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.runner import main_suite  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main_suite("main_paper"))
