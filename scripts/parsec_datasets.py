"""Dataset commands for the PARSEC CLI."""

import json
from pathlib import Path


def add_commands(sub):
    parser = sub.add_parser("datasets", help="List, inspect, prepare, run, and evaluate downstream tasks")
    actions = parser.add_subparsers(dest="dataset_command", required=True)
    for action in ("list", "status"):
        p = actions.add_parser(action)
        p.add_argument("--domain", choices=("perception", "search", "vqa", "spatial", "additional"))
        p.add_argument("--json", action="store_true")
    for action in ("inspect", "prepare", "evaluate"):
        p = actions.add_parser(action)
        p.add_argument("--dataset", required=True)
        if action == "inspect":
            p.add_argument("--row", type=int, default=0)
        elif action == "prepare":
            p.add_argument("--download", action="store_true", help="Allow the existing loader to download missing data")
        else:
            p.add_argument("--run", type=Path, required=True, action="append")
            p.add_argument("--out", type=Path, required=True)
            p.add_argument("--judge-config", help="Explicitly allow this configured judge to score predictions")
            p.add_argument("--publish-studio", action="store_true", help="Publish scores to the evaluator-only Studio store")
    actions.add_parser("run", help="Run a prepared dataset row (datasets run --help for options)")
    p = actions.add_parser("demo", help="Run the deterministic downstream fixture suite")
    p.add_argument("--out", type=Path)
    parser.set_defaults(func=execute)


def execute(args):
    from dotenv import load_dotenv
    from run_studio_dataset_task import main as run_task

    from evaluation_kit.dataset import build_dataset
    from evaluation_kit.dataset.parsec import (
        benchmark,
        catalog,
        dataset_root,
        load_local_dataset,
    )

    load_dotenv(Path(".env"))
    action = args.dataset_command
    try:
        if action in {"list", "status"}:
            records = catalog(args.domain)
            if action == "status":
                for item in records:
                    if item["data_status"] == "TABLE_PRESENT":
                        try:
                            item["rows"] = len(load_local_dataset(item["dataset_id"]).data)
                            item["data_status"] = "PREPARED"
                        except (OSError, KeyError, ValueError, AssertionError) as exc:
                            item["data_status"] = "BLOCKED"
                            item["reason"] = str(exc)
            if args.json:
                print(json.dumps(records, indent=2))
            else:
                for row in records:
                    print(f"{row['dataset_id']:32} {row['research_domain']:12} {row['task_type']:15} "
                          f"{row['data_status']:15} {row['paper_membership']:21} {row['official_metrics']}")
            return 0
        if action == "inspect":
            return run_task(["--dataset", args.dataset, "--row", str(args.row), "--inspect-only"])
        if action == "prepare":
            info = benchmark(args.dataset)
            dataset_root()
            print(f"Dataset source: {info.source or 'local TSV or repository preparation scripts'}")
            if args.download:
                print("The existing loader may fetch the split and its image archive. Access terms depend on the source.")
            dataset = (build_dataset if args.download else load_local_dataset)(args.dataset)
            if dataset is None:
                raise ValueError("Dataset could not be prepared")
            print(f"{args.dataset}: {len(dataset.data)} prepared rows")
            return 0
        if action == "evaluate":
            from evaluation_kit.dataset.parsec_evaluate import evaluate_runs

            result = evaluate_runs(
                args.dataset, args.run, args.out, judge_config=args.judge_config, publish_studio=args.publish_studio,
            )
            print(json.dumps(result, indent=2, default=str))
            return 0 if result["status"] == "EVALUATED" else 2
        if action == "demo":
            from parsec_dataset_demo import run_demo

            return run_demo(args.out)
    except (ValueError, OSError, KeyError, AssertionError) as exc:
        raise SystemExit(str(exc)) from exc
    raise ValueError(f"Unknown dataset command {action}")
