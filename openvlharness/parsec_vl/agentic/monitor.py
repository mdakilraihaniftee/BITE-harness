"""Watch a PARSEC-VL campaign from another terminal (read-only).

    python -m openvlharness.parsec_vl.agentic.monitor <run-id | run directory>   # live, Ctrl-C to quit
    python -m openvlharness.parsec_vl.agentic.monitor <run> --once              # print once and exit
    python -m openvlharness.parsec_vl.agentic.monitor --latest                  # newest run

Reads ``<run>/campaign_progress.json`` (written by the running campaign every 15 s and at every
experiment boundary) and samples the GPUs with ``nvidia-smi``. It never touches checkpoints or
results, so it can be started, stopped and restarted at any time.
"""

from __future__ import annotations

import argparse
import shutil
import sys
import time
from pathlib import Path

from . import OUTPUT_ROOT
from . import display as D
from . import progress as P
from .checkpoints import read_json
from .run_identity import REPO


def resolve(run: str | None, latest: bool) -> Path:
    root = REPO / OUTPUT_ROOT
    if latest or not run:
        runs = [p.parent for p in root.glob("*/campaign_progress.json")]
        if not runs:
            raise SystemExit(f"no campaign_progress.json under {root}")
        return max(runs, key=lambda d: (d / "campaign_progress.json").stat().st_mtime)
    p = Path(run)
    if not p.is_absolute():
        p = p if p.is_dir() else root / run
    if not (p / "campaign_progress.json").is_file():
        raise SystemExit(f"{p}/campaign_progress.json not found (has the campaign started executing?)")
    return p


def load(run_dir: Path) -> dict:
    doc = read_json(run_dir / "campaign_progress.json") or {}
    age = time.time() - (run_dir / "campaign_progress.json").stat().st_mtime
    doc["_file_age_s"] = age
    return doc


def frame(run_dir: Path, color: bool) -> list[str]:
    doc = load(run_dir)
    cols = shutil.get_terminal_size((120, 40)).columns
    lines = D.render_lines(doc, D.gpu_snapshot(), color=color, width=max(cols - 1, 40))
    age = doc.get("_file_age_s", 0)
    stale = "" if doc.get("finished") or age < 120 else \
        f"  (no update for {P.fmt_duration(age)}: campaign stopped or between long rollouts)"
    lines.append("")
    lines.append(f"source: {run_dir / 'campaign_progress.json'} (updated {P.fmt_duration(age)} ago){stale}")
    return lines


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("run", nargs="?")
    ap.add_argument("--latest", action="store_true")
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--interval", type=float, default=2.0)
    a = ap.parse_args(argv)
    run_dir = resolve(a.run, a.latest)
    tty = sys.stdout.isatty()
    if a.once or not tty:
        print("\n".join(frame(run_dir, color=tty)))
        return 0
    try:
        while True:
            lines = frame(run_dir, color=True)
            sys.stdout.write("\x1b[H\x1b[J" + "\n".join(lines) + "\n")
            sys.stdout.flush()
            if load(run_dir).get("finished"):
                return 0
            time.sleep(a.interval)
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
