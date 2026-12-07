#!/usr/bin/env python
"""Write frozen outcome-blind sample manifests for every population."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.commands import prepare_manifests  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(prepare_manifests())
