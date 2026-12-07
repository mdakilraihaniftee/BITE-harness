#!/usr/bin/env python
"""E10b: search-intensive benchmarks; physical search requires --include-optional, --allow-external-search and a recorded authorization."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.runner import main_experiment  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main_experiment("E10b"))
