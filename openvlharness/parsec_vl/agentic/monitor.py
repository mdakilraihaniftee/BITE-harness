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
from .distributed import MANIFEST, status_lines
from .run_identity import REPO


def resolve(run: str | None, latest: bool) -> Path:
    root = REPO / OUTPUT_ROOT
    if latest or not run:
        runs = [p for p in root.glob("*/campaign_progress.json")] + [p for p in root.glob(f"*/{MANIFEST}")]
        if not runs:
            raise SystemExit(f"no campaign progress under {root}")
        return max(runs, key=lambda p: p.stat().st_mtime).parent
    p = Path(run)
    if not p.is_absolute():
        p = p if p.is_dir() else root / run
    if not (p / "campaign_progress.json").is_file() and not (p / MANIFEST).is_file():
        raise SystemExit(f"{p}/campaign_progress.json not found (has the campaign started executing?)")
    return p


def load(run_dir: Path) -> dict:
    path = run_dir / "campaign_progress.json"
    doc = read_json(path) or {}
    if not doc:
        return {}
    try:
        doc["_file_age_s"] = time.time() - path.stat().st_mtime
    except FileNotFoundError:
        return {}
    return doc


def frame(run_dir: Path, color: bool) -> list[str]:
    if (run_dir / MANIFEST).is_file():
        summary = status_lines(run_dir)
        if not (run_dir / "campaign_progress.json").is_file():
            return summary
    else:
        summary = []
    doc = load(run_dir)
    if not doc:
        return summary or ["Awaiting campaign progress"]
    cols = shutil.get_terminal_size((120, 40)).columns
    allocations = sorted((*run_dir.glob("sporc_allocation_*.json"), *run_dir.glob("tigris_allocation_*.json")),
                         key=lambda p: p.stat().st_mtime)
    lines = D.render_lines(doc, [] if allocations else D.gpu_snapshot(), color=color, width=max(cols - 1, 40))
    if allocations and (record := read_json(allocations[-1])) and record.get("telemetry_path"):
        lines.append(f"Compute-node GPU telemetry: {record['telemetry_path']}")
    age = doc.get("_file_age_s", 0)
    stale = "" if doc.get("finished") or age < 120 else \
        f"  (no update for {P.fmt_duration(age)}: campaign stopped or between long rollouts)"
    lines.append("")
    lines.append(f"source: {run_dir / 'campaign_progress.json'} (updated {P.fmt_duration(age)} ago){stale}")
    return [*summary, *lines]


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
            if (run_dir / MANIFEST).is_file():
                completion = read_json(run_dir / "tigris_complete.json") or {}
                audit = read_json(run_dir / "audits/run_audit.json") or {}
                if completion and audit.get("failed") == 0:
                    return 0
            elif load(run_dir).get("finished"):
                return 0
            time.sleep(a.interval)
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
