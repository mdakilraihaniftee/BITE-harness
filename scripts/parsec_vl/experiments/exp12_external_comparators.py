#!/usr/bin/env python
"""E12: adapted external execution strategies (LLMCompiler-style, Speculative-Actions-style); unavailable frameworks get an explicit disposition."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.runner import main_experiment  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main_experiment("E12"))
