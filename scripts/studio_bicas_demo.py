#!/usr/bin/env python3
"""Open recorded BICAS-VL benchmark examples in Investigation Studio."""

import argparse
import json
import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen

from run_with_live_studio import ROOT, ensure_studio, lifecycle, load_project_env


@dataclass(frozen=True)
class Demo:
    dataset: str
    question: str
    tab: str
    description: str
    method: str = "B9"
    population: str = "development"
    point: str | None = "OP1"
    plan: str | None = None
    condition: str | None = None
    world: int | None = None
    against: tuple[str, ...] = ()


DEMOS = {
    "countqa": Demo("CountQA", "countqa_0016_q2", "compare", "Conditional backup acquisitions and credits"),
    "fsc147": Demo("FSC147_val", "236", "plan", "Bird counting and the declared plan"),
    "vstar": Demo("VStarBench", "136", "evidence", "Fine-grained inspection with a crop and source overlay",
                  method="B9-EarlyCommit"),
    "freak": Demo("FREAK_MCQ", "767", "verification", "Held-out tool overrun and recovery",
                  population="held-out", point="OP2"),
    "sparbench": Demo("SparBench_tiny", "150", "schedule", "Spatial reasoning and tool dispatch",
                      method="B7", point="OP2"),
    "erqa": Demo("ERQA", "378", "trajectory", "Autonomous visual reasoning and recorded scheduler activation",
                 population="autonomous", point=None),
    "mmsi": Demo("MMSIBench_wo_circular", "774", "plan", "Agent-generated multi-image plan",
                 population="elicited", point="OP2"),
    "mindcube": Demo("MindCubeBench_tiny_raw_qa", "among_group540_q1_2_3", "verification",
                     "Multi-view reasoning with accepted and rejected schedule edits"),
    "mindcube-elastic": Demo("MindCubeBench_tiny_raw_qa", "among_group540_q1_2_3", "compare",
                             "Modeled elastic component ablations", population="cpu-gate",
                             plan="plan-136f2f5bef55", condition="s0.00", world=0,
                             against=("B9", "B8", "B9-ReleaseOnly", "B9-AdvanceOnly", "B9-TranslateOnly")),
}
PANELS = ("schedule", "plan", "budget", "verification", "evidence", "trajectory", "compare")


def find_record(session, demo, method, point):
    query = urlencode({"dataset": demo.dataset, "search": demo.plan or demo.question, "limit": 100})
    url = f"{session.base_url}/api/campaign/{demo.population}/records?{query}"
    matching = []
    offset = 0
    while True:
        request = Request(f"{url}&offset={offset}", headers={"X-Studio-Token": session.token})
        with urlopen(request, timeout=20) as response:
            page = json.load(response)
        for row in page["records"]:
            correct_plan = row.get("plan_id") == demo.plan if demo.plan else str(row["question"]) == demo.question
            if (correct_plan and row["point"] == point and row["condition"] == demo.condition
                    and row["world"] == demo.world):
                matching.append(row)
        offset += len(page["records"])
        if not page["records"] or offset >= page["total"]:
            break
    selected = [row for row in matching if row["method"] == method]
    if len(selected) == 1:
        return selected[0]
    context = f"{demo.dataset} {demo.question} {point or demo.population}"
    if selected:
        raise ValueError(f"Multiple archived {method} records match {context}.")
    available = ", ".join(sorted({row["method"] for row in matching})) or "none"
    raise ValueError(f"No archived {method} record for {context}. Available methods: {available}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("demos", metavar="DEMO", nargs="*", help="One or more presets from --list")
    parser.add_argument("--list", action="store_true", help="List available presets without starting Studio")
    parser.add_argument("--all", action="store_true", help="Print links for every preset")
    parser.add_argument("--method", help="Choose the archived method, for example B8 or B9-EarlyCommit")
    parser.add_argument("--point", choices=("OP1", "OP2"), help="Override the preset operating point")
    parser.add_argument("--view", choices=PANELS, help="Open the selected Studio panel")
    parser.add_argument("--against", nargs="+", metavar="METHOD",
                        help="Open Matched comparison with these methods and the selected method")
    parser.add_argument("--port", type=int, default=None)
    parser.add_argument("--runs-dir", type=Path, default=None)
    parser.add_argument("--open", action="store_true", help="Also open links in a graphical browser on this machine")
    parser.add_argument("--evaluator", action="store_true", help="Include scores and known reference labels")
    args = parser.parse_args()
    if args.list:
        for name, demo in DEMOS.items():
            print(f"{name:17} {demo.dataset:27} {demo.method:15} {demo.description}")
        return 0
    if args.all == bool(args.demos):
        parser.error("Choose one or more presets, or use --all. See --list.")
    names = list(DEMOS) if args.all else list(dict.fromkeys(args.demos))
    if unknown := [name for name in names if name not in DEMOS]:
        parser.error(f"Unknown preset: {', '.join(unknown)}. See --list.")
    if args.against and args.view not in (None, "compare"):
        parser.error("--against opens the compare panel. Use --view compare or omit --view.")
    for name in names:
        demo = DEMOS[name]
        if demo.point is None and (args.point or args.against or args.view == "compare"):
            parser.error(f"{name} opens an autonomous trajectory. Select its methods with separate --method commands.")
        if args.against and set(args.against) == {args.method or demo.method}:
            parser.error(f"Choose a different comparison method for {name}.")

    load_project_env(ROOT)
    port = args.port if args.port is not None else int(os.getenv("STUDIO_PORT", "8787"))
    if not 0 < port < 65536:
        parser.error("--port must be in 1..65535.")
    runs = args.runs_dir or Path(os.getenv("STUDIO_RUNS_DIR", "outputs/multi_agent"))
    if not runs.is_absolute():
        runs = ROOT / runs
    try:
        session, _, notes = ensure_studio(runs, "127.0.0.1", port)
        for note in notes:
            print(f"Studio: {note}")
        opened = False
        for name in names:
            demo = DEMOS[name]
            method = args.method or demo.method
            record = find_record(session, demo, method, args.point or demo.point)
            query = {"studio": "campaign", "population": demo.population, "record": record["id"],
                     "panel": args.view or ("compare" if args.against else demo.tab),
                     "benchmark": demo.dataset, "search": demo.plan or demo.question}
            if against := args.against or (demo.against if query["panel"] == "compare" else ()):
                query["against"] = ",".join(other for other in dict.fromkeys(against) if other != method)
            minted, ttl = lifecycle.launch_link(session, evaluator=args.evaluator)
            parts = urlsplit(minted)
            link = urlunsplit(parts._replace(query=urlencode(query)))
            print(f"{name} · {demo.dataset} {demo.question} · {record['method_name']} · {query['panel']}")
            print(link)
            print(f"Open within {ttl // 60} minutes. The browser session survives refresh.")
            if args.open:
                opened = lifecycle.open_in_browser(link) or opened
        if not opened and (hint := lifecycle.remote_access_hint(session.port)):
            print(hint)
    except (OSError, RuntimeError, ValueError) as exc:
        parser.exit(1, f"Studio visualization could not open: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
