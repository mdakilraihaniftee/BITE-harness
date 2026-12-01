#!/usr/bin/env python3
"""Advisor demonstration: open recorded real benchmark investigations offline.

Starts (or reuses) an Investigation Studio on a frozen suite's runs directory and
prints one authenticated link per downstream task category. Every linked run is a
recorded Qwen3-VL-8B investigation; replay needs no model, tool or search service.

  python scripts/benchmark_demo.py                 # suite bm654, print links
  python scripts/benchmark_demo.py --open          # also open the explorer in a browser
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from openvlharness.studio import lifecycle  # noqa: E402
from run_with_live_studio import ensure_studio  # noqa: E402

CATEGORIES = [
    ("Object counting", ["FSC147_val", "CountQA", "PixmoCount_val"]),
    ("Open-vocabulary grounding", ["ODinW13_bbox_val_qwen3"]),
    ("Dense detection", ["FSCD_LVIS_bbox_val", "FSCD_147_bbox_val", "LVIS_bbox_val_federated"]),
    ("Multiple-choice VQA", ["RealWorldQA", "VStarBench", "FREAK_MCQ"]),
    ("Open-ended VQA", ["SimpleVQA", "FREAK_VQA", "SimpleVQA_300"]),
    ("Hallucination evaluation", ["HallusionBench"]),
    ("Visual search", ["MMSearch", "FVQA_test", "RealXBench", "MMSearchPlus"]),
    ("Deep research", ["BrowseCompVL", "hle", "MMBrowseComp", "VDRBench"]),
    ("Multi-image spatial reasoning", ["MMSIBench_wo_circular", "MindCubeBench_tiny_raw_qa", "ERQA"]),
]


def _completed(suite: Path, dataset: str) -> list[dict]:
    status = json.loads((suite / dataset / "status.json").read_text()) if (suite / dataset / "status.json").is_file() else {}
    runs = []
    for row, item in (status.get("examples") or {}).items():
        final = [a for a in item.get("attempts", []) if a.get("state") == "COMPLETED"]
        if final:
            run = suite / "runs" / final[-1]["run_id"]
            events = (run / "events.jsonl").read_text() if (run / "events.jsonl").is_file() else ""
            runs.append({"run_id": run.name, "row": int(row), "tools": events.count('"TOOL_CALL_STARTED"'),
                         "search": events.count('"tool_name": "Text_Search_Tool"') + events.count('"tool_name": "Webpage_Visit_Tool"')})
    # Prefer investigations that actually used tools (the most informative replays).
    return sorted(runs, key=lambda r: (-(r["tools"] > 0), -r["search"], r["row"]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--suite-id", default="bm654")
    parser.add_argument("--port", type=int, default=8810)
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args()
    suite = ROOT / "outputs" / "parsec_vl" / "benchmarks" / args.suite_id
    if not (suite / "manifest.json").is_file():
        parser.error(f"Suite {args.suite_id} not found; run `parsec.py benchmarks select` and `run` first")
    session, process, notes = ensure_studio(suite / "runs", "127.0.0.1", args.port)
    for note in notes:
        print(note)
    print(f"Studio for suite {args.suite_id}: replay of recorded REAL investigations (no model services needed).")
    link, _ttl = lifecycle.launch_link(session, None)
    print(f"\nBenchmark explorer (all benchmarks, examples, and runs):\n  {link}\n")
    for category, datasets in CATEGORIES:
        chosen = next(((dataset, run) for dataset in datasets for run in _completed(suite, dataset)[:1]), None)
        if chosen is None:
            print(f"{category}: no completed recorded run yet")
            continue
        dataset, run = chosen
        run_link, _ = lifecycle.launch_link(session, run["run_id"])
        print(f"{category} — {dataset} row {run['row']} ({run['tools']} tool call(s)):\n  {run_link}")
    if args.open:
        lifecycle.open_in_browser(link)
    if process is not None:
        print("\nThe Studio keeps running in the background; stop it with "
              f"`python scripts/studio_ctl.py --runs-dir {suite / 'runs'} stop --port {session.port}`.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
