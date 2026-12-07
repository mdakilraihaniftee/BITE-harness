#!/usr/bin/env python
"""Read-only preflight of services, datasets, configuration and frozen research modules."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.commands import preflight  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(preflight())
