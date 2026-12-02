"""Benchmark commands for the PARSEC CLI (``parsec.py benchmarks ...``; ``datasets`` is an alias).

  benchmarks list      [--tier TABLE1|EXTENDED|SUBSET|INHERITED] [--domain D] [--json]
  benchmarks status    [--suite-id ID] [--json]           filesystem-only readiness (no downloads)
  benchmarks prepare   (--suite S | --dataset X ...) [--download]
  benchmarks readiness [--agent-config PATH]               one real call per capability
  benchmarks select    --suite S --suite-id ID [--seed 654] [--search-call-cap 1500] [run options]
  benchmarks inspect   --dataset X --row N                 public, label-free preview; no inference
  benchmarks run       --suite-id ID [--dataset X ...] [--max-runs N]    resumable batch execution
  benchmarks run-one   <run_studio_dataset_task.py options>              one row, any configuration
  benchmarks evaluate  --suite-id ID [--dataset X ...] [--judge-config PATH] [--publish-studio]
  benchmarks report    --suite-id ID                      coverage, quality, and behavior reports
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def add_commands(sub):
    for command in ("benchmarks", "datasets"):
        parser = sub.add_parser(command, help="Downstream benchmark catalog, preparation, runs, and evaluation"
                                if command == "benchmarks" else "Alias of `benchmarks`")
        actions = parser.add_subparsers(dest="dataset_command", required=True)
        p = actions.add_parser("list", help="Catalog of registered benchmarks with tiers and domains")
        p.add_argument("--tier", choices=("TABLE1", "EXTENDED", "SUBSET", "INHERITED"))
        p.add_argument("--domain", choices=("perception", "search", "vqa", "spatial", "additional"))
        p.add_argument("--json", action="store_true")
        p = actions.add_parser("status", help="Local data readiness, or a suite's per-example states")
        p.add_argument("--suite-id")
        p.add_argument("--json", action="store_true")
        p = actions.add_parser("prepare", help="Place pinned official release data under $LMUData")
        group = p.add_mutually_exclusive_group(required=True)
        group.add_argument("--suite", choices=("table1", "extended", "subsets", "primary", "all"))
        group.add_argument("--dataset", action="append")
        p.add_argument("--download", action="store_true", help="Allow fetching missing release files")
        p = actions.add_parser("readiness", help="Probe every configured capability with one real call")
        p.add_argument("--agent-config", default="configs/benchmarks/paper_tools_no_image_search.yaml")
        p.add_argument("--out", type=Path)
        p = actions.add_parser("select", help="Freeze reproducible example selections into a suite")
        p.add_argument("--suite", choices=("table1", "extended", "subsets", "primary", "all"), required=True)
        p.add_argument("--dataset", action="append", help="Restrict to these datasets of the suite")
        p.add_argument("--suite-id", required=True)
        p.add_argument("--seed", type=int, default=654)
        p.add_argument("--num-examples", type=int, help="Override the per-benchmark count (default 5; wider for ODinW/SparBench)")
        p.add_argument("--search-call-cap", type=int, default=1500)
        p.add_argument("--num-agents", type=int, default=1)
        p.add_argument("--tool-scheduler", default="e5", choices=("off", "e0", "e1", "e2", "e3", "e4", "e5"))
        p.add_argument("--performance-profile", default="further", choices=("baseline", "optimized", "further"))
        p.add_argument("--agent-config", default="configs/benchmarks/paper_tools_no_image_search.yaml")
        p.add_argument("--download-lvis-images", action="store_true",
                       help="Fetch the COCO image of each candidate federated-LVIS row (official coco_url)")
        p = actions.add_parser("inspect", help="Print one public, label-free example without inference")
        p.add_argument("--dataset", required=True)
        p.add_argument("--row", type=int, default=0)
        p = actions.add_parser("run", help="Run (or resume) the frozen examples of a suite")
        p.add_argument("--suite-id", required=True)
        p.add_argument("--dataset", action="append")
        p.add_argument("--max-runs", type=int)
        actions.add_parser("run-one", help="Run one prepared row (run-one --help for options)")
        p = actions.add_parser("evaluate", help="Score terminal runs with the official evaluator")
        p.add_argument("--suite-id")
        p.add_argument("--dataset", action="append")
        p.add_argument("--run", type=Path, action="append", help="Explicit run directories (with one --dataset)")
        p.add_argument("--out", type=Path, help="Output directory for --run evaluations")
        p.add_argument("--judge-config", default="configs/benchmarks/judge_local_qwen.yaml",
                       help="Judge for judge-scored benchmarks (default: local Qwen3-VL-8B, an alternative to GPT-4o)")
        p.add_argument("--publish-studio", action="store_true", help="Bind scores into the evaluator-only Studio store")
        p = actions.add_parser("report", help="Coverage, quality, and runtime-behavior reports for a suite")
        p.add_argument("--suite-id", required=True)
        p.add_argument("--extra-suite", action="append", default=[], help="Other suites (e.g. multi-worker) to include")
        p = actions.add_parser("compare", help="Paired comparison of policy suites frozen on the same examples")
        p.add_argument("--suite-id", action="append", required=True, help="Repeat; the first is the baseline")
        p.add_argument("--out", type=Path, default=Path("outputs/parsec_vl/benchmarks/comparison"))
        p = actions.add_parser("demo", help="Run the deterministic downstream fixture suite (FIXTURE evidence)")
        p.add_argument("--out", type=Path)
        parser.set_defaults(func=execute)


def _print_table(rows, columns):
    widths = [max(len(str(c)), *(len(str(r.get(c, ""))) for r in rows)) for c in columns]
    print("  ".join(str(c).ljust(w) for c, w in zip(columns, widths)))
    for row in rows:
        print("  ".join(str(row.get(c, "")).ljust(w) for c, w in zip(columns, widths)))


def execute(args):
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    action = args.dataset_command
    try:
        return _execute(args, action)
    except (ValueError, OSError, KeyError, AssertionError) as exc:
        raise SystemExit(str(exc)) from exc


def _execute(args, action):
    from evaluation_kit.dataset import benchmark_runs as runs
    from evaluation_kit.dataset import benchmark_suite as suite
    from evaluation_kit.dataset.benchmark_catalog import BENCHMARKS, SUITES
    from evaluation_kit.dataset.parsec import catalog, load_local_dataset

    if action == "list":
        records = [r for r in catalog(args.domain) if not args.tier or r["display_tier"] == args.tier]
        if args.json:
            print(json.dumps(records, indent=2, default=str))
        else:
            _print_table(records, ["dataset_id", "display_name", "display_tier", "research_domain", "task_type",
                                   "split", "answer_format", "local_data_status"])
            print(f"\n{len(records)} registered or local datasets")
        return 0
    if action == "status":
        if args.suite_id:
            overview = runs.suite_overview(args.suite_id)
            if args.json:
                print(json.dumps(overview, indent=2))
            else:
                for row in overview["datasets"]:
                    print(f"{row['dataset']:28} selected={row['selected']:3}  {row['states']}  eval={row['evaluation_status']}")
                print(f"Paid search calls used: {overview['search_calls_used']} / cap {overview['search_call_cap']}")
            return 0
        records = [{"dataset_id": name, "tier": spec.tier, **suite.local_status(name)} for name, spec in BENCHMARKS.items()]
        records += suite.release_only_inventory()
        if args.json:
            print(json.dumps(records, indent=2))
        else:
            _print_table(records, ["dataset_id", "tier", "local_data_status", "reason"])
        return 0
    if action == "prepare":
        names = SUITES[args.suite] if args.suite else args.dataset
        failures = 0
        for name in names:
            record = suite.prepare(name, allow_download=args.download)
            failures += record["local_data_status"] not in {"PREPARED", "REQUIRES_EXTERNAL_DATA"}
            print(json.dumps(record))
        return 1 if failures else 0
    if action == "readiness":
        images = (ROOT / "data/images/MMSIBench_wo_circular/3_0.png", ROOT / "data/images/MMSIBench_wo_circular/3_1.png")
        report = runs.readiness(args.agent_config, images)
        print(json.dumps(report, indent=2))
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(json.dumps(report, indent=2) + "\n")
        return 0
    if action == "select":
        names = [n for n in SUITES[args.suite] if not args.dataset or n in args.dataset]
        directory = runs.suite_dir(args.suite_id)
        config = dict(runs.DEFAULT_RUN_CONFIG, num_agents=args.num_agents, tool_scheduler=args.tool_scheduler,
                      performance_profile=args.performance_profile, agent_config=args.agent_config)
        selections = {}
        for name in names:
            dataset = load_local_dataset(name)
            if BENCHMARKS[name].preparation == "lvis_federated":
                order = suite.candidate_order(name, dataset.data, args.seed)[:12]
                fetched = suite.fetch_lvis_images([c["positions"][0] for c in order], dataset,
                                                  allow_download=args.download_lvis_images)
                print(f"{name}: candidate COCO images {[f['status'] for f in fetched]}")
            selection = suite.select_examples(name, dataset, count=args.num_examples, seed=args.seed,
                                              embedded_dir=directory / "runs" / ".embedded-dataset-images")
            if BENCHMARKS[name].preparation == "lvis_federated":
                selection["image_sources"] = fetched
            selections[name] = selection
            print(f"{name:28} {selection['selected_question_count']:3} examples  "
                  f"groups={selection['complete_group_count']}  excluded={len(selection['exclusions'])}  "
                  f"multi-image={max([e['image_count'] for e in selection['examples']] or [0])}")
        readiness = None
        probe = ROOT / "outputs/parsec_vl/benchmarks/_readiness_probe.json"
        if probe.is_file():
            readiness = json.loads(probe.read_text())
        directory = runs.freeze_suite(args.suite_id, names, selections, config=config, readiness=readiness,
                                      search_call_cap=args.search_call_cap, suite_name=args.suite)
        print(f"Frozen suite: {directory}")
        return 0
    if action == "inspect":
        from run_studio_dataset_task import main as run_task

        return run_task(["--dataset", args.dataset, "--row", str(args.row), "--inspect-only"])
    if action == "run":
        summary = runs.run_suite(args.suite_id, args.dataset, max_runs=args.max_runs)
        print(json.dumps(summary, indent=2))
        return 0
    if action == "evaluate":
        from evaluation_kit.dataset.benchmark_evaluation import evaluate_suite
        from evaluation_kit.dataset.parsec_evaluate import evaluate_runs

        if args.run:
            if not args.dataset or len(args.dataset) != 1 or not args.out:
                raise ValueError("--run needs exactly one --dataset and --out")
            result = evaluate_runs(args.dataset[0], args.run, args.out, judge_config=args.judge_config,
                                   publish_studio=args.publish_studio)
            print(json.dumps(result, indent=2, default=str))
            return 0 if result["status"] == "EVALUATED" else 2
        if not args.suite_id:
            raise ValueError("Give --suite-id (or --run with --dataset and --out)")
        results = evaluate_suite(args.suite_id, args.dataset, judge_config=args.judge_config,
                                 publish_studio=args.publish_studio)
        for name, result in results.items():
            print(f"{name:28} {result['status']:10} rows={result.get('rows')} {result.get('reason', '')[:120]}")
        return 0
    if action == "report":
        from evaluation_kit.dataset.benchmark_report import write_report

        paths = write_report(args.suite_id, args.extra_suite)
        print(json.dumps({key: str(value) for key, value in paths.items()}, indent=2))
        return 0
    if action == "compare":
        from evaluation_kit.dataset.benchmark_report import write_comparison

        paths = write_comparison(args.suite_id, args.out)
        print(json.dumps({key: str(value) for key, value in paths.items()}, indent=2))
        return 0
    if action == "demo":
        from parsec_dataset_demo import run_demo

        return run_demo(args.out)
    raise ValueError(f"Unknown benchmark command {action}")


def passthrough(argv):
    """`benchmarks run-one ...` forwards every option to the single-row runner."""
    if len(argv) >= 2 and argv[0] in {"benchmarks", "datasets"} and argv[1] == "run-one":
        sys.path.insert(0, str(ROOT / "scripts"))
        from run_studio_dataset_task import main as run_task

        return run_task(argv[2:])
    return None
