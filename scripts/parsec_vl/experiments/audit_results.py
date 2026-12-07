#!/usr/bin/env python
"""Independent audit of a run's records and traces."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.commands import audit_results  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(audit_results())
