#!/usr/bin/env python
"""Safe status / preflight / start / verify / stop of the local model and tool services."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.services import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
