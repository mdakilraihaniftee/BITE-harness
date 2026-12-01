#!/usr/bin/env python3
"""Verify every selected example and every final run of a frozen benchmark suite in Chrome.

Benchmarks are split across ``--jobs`` headless Chrome instances that share one Studio;
their reports are merged into ``browser-benchmark-report.json``. A preflight request
fails fast when the prepared datasets are not visible (for example when ``LMUData`` is
unset), instead of letting every check wait for its timeout.
"""

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_with_live_studio import ensure_studio  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def _load_project_env() -> None:
    """Read .env as data (as scripts/env.sh does) for variables not already set."""
    env_file = ROOT / ".env"
    if not env_file.is_file():
        return
    from dotenv import dotenv_values

    for name, value in dotenv_values(env_file).items():
        if value is not None and name not in os.environ:
            os.environ[name] = value


def _preflight(session, suite: Path) -> str | None:
    """Return an error message when the Studio cannot preview a selected example."""
    manifest = json.loads((suite / "manifest.json").read_text())
    for dataset in manifest["datasets"]:
        selection_file = suite / dataset / "selected_examples.json"
        if not selection_file.is_file():
            continue
        examples = json.loads(selection_file.read_text()).get("examples", [])
        if not examples:
            continue
        url = f"{session.base_url}/api/datasets/{dataset}/preview?row={examples[0]['row_position']}"
        request = urllib.request.Request(url, headers={"X-Studio-Token": session.token})
        try:
            with urllib.request.urlopen(request, timeout=120):
                return None
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", "replace")[:300]
            return f"{dataset} preview returned HTTP {error.code}: {detail}"
        except OSError as error:
            return f"{dataset} preview failed: {error}"
    return "no selected examples found in the suite"


def _merge(out: Path, shards: int) -> dict:
    parts = [json.loads((out / f"browser-benchmark-report.shard{k}.json").read_text()) for k in range(shards)]
    checks = [check for part in parts for check in part["checks"]]
    examples = [record for part in parts for record in part["examples"]]
    runs = [record for part in parts for record in part["runs"]]
    report = {
        "suite_id": parts[0]["suite_id"], "generated_at": parts[0]["generated_at"], "shards": shards,
        "benchmarks_checked": parts[0]["benchmarks_checked"],
        "examples_checked": len(examples), "examples_passed": sum(r["passed"] for r in examples),
        "runs_checked": len(runs), "runs_passed": sum(r["passed"] for r in runs),
        "browser_checks": len(checks), "browser_checks_passed": sum(c["ok"] for c in checks),
        "failures": [c for c in checks if not c["ok"]],
        "examples": examples, "runs": runs, "screenshots": parts[0]["screenshots"],
        "evidence_label": parts[0]["evidence_label"],
    }
    (out / "browser-benchmark-report.json").write_text(json.dumps(report, indent=2))
    for k in range(shards):
        (out / f"browser-benchmark-report.shard{k}.json").unlink()
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--suite-id", default="bm654")
    parser.add_argument("--port", type=int, default=9241)
    parser.add_argument("--max-runs", type=int)
    parser.add_argument("--jobs", type=int, default=4, help="parallel Chrome instances (default 4)")
    args = parser.parse_args()
    suite = ROOT / "outputs" / "parsec_vl" / "benchmarks" / args.suite_id
    if not (suite / "manifest.json").is_file():
        parser.error(f"Suite {args.suite_id} has not been frozen")
    _load_project_env()
    if not os.environ.get("LMUData"):
        parser.error("LMUData is not set; run `source scripts/env.sh` or add it to .env")
    jobs = max(1, args.jobs if args.max_runs is None else 1)
    session, process, _ = ensure_studio(suite / "runs", "127.0.0.1", args.port)
    out = suite / "browser"
    try:
        problem = _preflight(session, suite)
        if problem:
            print(f"Preflight failed, browser checks not started: {problem}", file=sys.stderr)
            return 2
        base = ["node", str(ROOT / "scripts/studio_benchmark_browser.mjs"), "--base", session.base_url,
                "--suite-dir", str(suite), "--out", str(out)]
        if args.max_runs is not None:
            base += ["--max-runs", str(args.max_runs)]
        env = {**os.environ, "STUDIO_VIEWER_TOKEN": session.token, "STUDIO_EVALUATOR_TOKEN": session.evaluator_token}
        started = time.monotonic()
        if jobs == 1:
            return subprocess.run(base, env=env, timeout=7200, check=False).returncode
        children = [subprocess.Popen(base + ["--shard", str(k), "--shards", str(jobs)], env=env) for k in range(jobs)]
        codes = []
        for child in children:
            try:
                codes.append(child.wait(timeout=7200))
            except subprocess.TimeoutExpired:
                child.kill()
                codes.append(child.wait())
        missing = [k for k in range(jobs) if not (out / f"browser-benchmark-report.shard{k}.json").is_file()]
        if missing or any(code not in (0, 1) for code in codes):
            print(f"Browser shard(s) {missing} did not finish (exit codes {codes}); see the output above",
                  file=sys.stderr)
            return 2
        report = _merge(out, jobs)
        print(f"{report['browser_checks_passed']}/{report['browser_checks']} checks · examples "
              f"{report['examples_passed']}/{report['examples_checked']} · runs {report['runs_passed']}/"
              f"{report['runs_checked']} · {jobs} shards in {time.monotonic() - started:.0f}s")
        return 1 if report["failures"] else 0
    finally:
        if process is not None:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()


if __name__ == "__main__":
    raise SystemExit(main())
