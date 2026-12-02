#!/usr/bin/env python3
"""Run Chrome checks against the multi-domain fixture runs."""

import argparse
import os
import subprocess
from pathlib import Path

from run_with_live_studio import ensure_studio


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not (args.runs / "fixture_fsc147_val" / "events.jsonl").is_file():
        parser.error("--runs must point to a completed downstream demo's runs directory")
    session, process, _ = ensure_studio(args.runs, "127.0.0.1", 9193)
    try:
        return subprocess.run(
            ["node", "scripts/studio_browser_matrix.mjs", "--downstream", "yes", "--base", session.base_url,
             "--runs-dir", str(args.runs), "--out", str(args.out)],
            env={**os.environ, "STUDIO_VIEWER_TOKEN": session.token, "STUDIO_EVALUATOR_TOKEN": session.evaluator_token},
            timeout=180, check=False,
        ).returncode
    finally:
        if process is not None:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())
