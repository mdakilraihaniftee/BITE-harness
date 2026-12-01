#!/usr/bin/env python3
"""Verify the advisor demonstrations in Chrome against the frozen demonstration manifest."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_with_live_studio import ensure_studio  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DEMOS = ROOT / "outputs" / "parsec_vl" / "demos"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=9251)
    parser.add_argument("--out", type=Path, default=DEMOS / "browser")
    args = parser.parse_args()
    if not (DEMOS / "manifest.json").is_file():
        parser.error("Freeze the demonstration manifest first (scripts/advisor_demo.py --freeze)")
    session, process, _ = ensure_studio(DEMOS / "runs", "127.0.0.1", args.port)
    command = ["node", str(ROOT / "scripts/studio_demo_browser.mjs"), "--base", session.base_url,
               "--manifest", str(DEMOS / "manifest.json"), "--out", str(args.out)]
    try:
        return subprocess.run(command, env={**os.environ, "STUDIO_VIEWER_TOKEN": session.token,
                                            "STUDIO_EVALUATOR_TOKEN": session.evaluator_token},
                              timeout=3600, check=False).returncode
    finally:
        if process is not None:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()


if __name__ == "__main__":
    raise SystemExit(main())
