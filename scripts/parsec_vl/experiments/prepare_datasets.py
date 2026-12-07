#!/usr/bin/env python
"""Build the dataset registry from the evaluation kit (no downloads)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.commands import prepare_datasets  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(prepare_datasets())
