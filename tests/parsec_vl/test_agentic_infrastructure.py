"""Run identity, checkpoints, reuse, statistics, exhibits, reports, audit and master runners."""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

import pytest

from openvlharness.parsec_vl.agentic import exhibits as X
from openvlharness.parsec_vl.agentic.checkpoints import (Checkpoint, IncompatibleResume, ReuseIndex, append_jsonl,
                                                         read_jsonl)
from openvlharness.parsec_vl.agentic.result_schema import blank_record, validate_record
from openvlharness.parsec_vl.agentic.run_identity import canonical, fingerprint
from openvlharness.parsec_vl.agentic.statistics import paired

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts" / "parsec_vl" / "experiments"


def rec(**kw):
    base = dict(experiment="E02", run_id="r", run_mode="smoke", execution_mode="TRACE_REPLAY", rollout_key="k",
                rollout_fingerprint="f", population="p", population_kind="controlled_benchmark_grounded",
                status="COMPLETED", workers=4)
    base.update(kw)
    return blank_record(**base)


def test_fingerprint_is_order_independent_and_keeps_fractions_exact():
    assert fingerprint({"a": 1, "b": 2}) == fingerprint({"b": 2, "a": 1})
    assert '"1/3"' in canonical({"x": Fraction(1, 3)})
    assert fingerprint({"x": Fraction(1, 3)}) != fingerprint({"x": 1 / 3})


def test_record_schema_rejects_unknown_status():
    assert not validate_record(rec())
    assert validate_record(rec(status="DONE"))


def test_checkpoint_refuses_overwrite_and_incompatible_resume(tmp_path):
    cp = Checkpoint(tmp_path, "cfg1", resume=False, identity={})
    cp.record(rec(rollout_key="a"))
    with pytest.raises(IncompatibleResume):
        Checkpoint(tmp_path, "cfg1", resume=False, identity={})
    with pytest.raises(IncompatibleResume):
        Checkpoint(tmp_path, "cfg2", resume=True, identity={})
    again = Checkpoint(tmp_path, "cfg1", resume=True, identity={})
    assert again.completed("a")


def test_blocked_dispositions_are_retried_on_resume(tmp_path):
    cp = Checkpoint(tmp_path, "cfg", resume=False, identity={})
    cp.record(rec(rollout_key="blocked", status="MISSING_DEPENDENCY"))
    cp.record(rec(rollout_key="done"))
    again = Checkpoint(tmp_path, "cfg", resume=True, identity={})
    assert again.completed("done") and not again.completed("blocked")


def test_torn_final_line_is_tolerated(tmp_path):
    path = tmp_path / "raw_results.jsonl"
    append_jsonl(path, {"a": 1})
    with open(path, "a") as fh:
        fh.write('{"partial": ')
    rows = read_jsonl(path)
    assert rows[0] == {"a": 1} and "_corrupt_line" in rows[1]


def test_reuse_index_only_offers_scientific_original_records(tmp_path):
    # 2026-12-07: outcome-independent reuse; infrastructure failures and reused copies are never offered.
    d = tmp_path / "main" / "E02_x"
    append_jsonl(d / "raw_results.jsonl", rec(rollout_fingerprint="F1"))
    append_jsonl(d / "raw_results.jsonl", rec(rollout_key="k2", rollout_fingerprint="F2", status="TOOL_ERROR",
                                              failure_class="SERVICE_UNAVAILABLE"))
    append_jsonl(d / "raw_results.jsonl", rec(rollout_key="k3", rollout_fingerprint="F3", reused_from={"x": 1}))
    append_jsonl(d / "raw_results.jsonl", rec(rollout_key="k4", rollout_fingerprint="F4", status="PARTIAL"))
    idx = ReuseIndex(tmp_path)
    assert idx.find("F1") and idx.find("F4") and not idx.find("F2") and not idx.find("F3")


def test_paired_bootstrap_is_reproducible_and_grouped():
    rows = []
    for q in range(6):
        for seed in (1, 2):
            rows.append(rec(method="B7", question_id=str(q), seed=seed, timing={"completion_s": 1.0 + 0.01 * seed}))
            rows.append(rec(method="B3", question_id=str(q), seed=seed, timing={"completion_s": 1.5}))
    a = paired(rows, "B7", "B3", "latency_s", resamples=500, seed=7)
    b = paired(rows, "B7", "B3", "latency_s", resamples=500, seed=7)
    assert a == b
    assert a["groups"] == 6          # seeds are not independent questions
    assert a["wins"] == 12 and a["mean_diff"] < 0 and a["ci"][1] < 0


def test_tables_and_figures_are_written_headless(tmp_path):
    rows = [{"method_variant": "B7", "budget_level": lvl, "latency_median_s": 1.0, "joint_success_rate": 0.5,
             "credits_mean": 3, "records": 2} for lvl in ("TIGHT", "MODERATE", "LOOSE")]
    paths = X.write_table(rows, tmp_path, "t", caption="c")
    assert all(Path(p).is_file() for p in paths.values())
    assert "\\begin{tabular}" in Path(paths["tex"]).read_text()
    fig = X.level_plot(rows, tmp_path, "f", level_key="budget_level", levels=["TIGHT", "MODERATE", "LOOSE"],
                       measures=[("latency_median_s", "s")], mode_label="TRACE_REPLAY", title="t")
    assert Path(fig["pdf"]).stat().st_size > 0 and Path(fig["png"]).stat().st_size > 0
    assert "no_data" in X.level_plot([], tmp_path, "g", level_key="budget_level", levels=["TIGHT"],
                                     measures=[("x", "x")], mode_label="m", title="t")


def _run(script, *args):
    import subprocess
    import sys

    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True, timeout=900)


def test_main_runner_minor_without_execute_only_plans(tmp_path):
    out = _run("run_all_main_paper.py", "--mode", "minor", "--output-dir", str(tmp_path), "--run-id", "plan",
               "--experiments", "E02,E05")
    assert out.returncode == 0, out.stderr
    assert "Plan only" in out.stdout
    run = tmp_path / "plan"
    assert (run / "execution_plan.json").is_file()
    assert not list(run.glob("*/*/raw_results.jsonl"))


def test_main_runner_smoke_executes_reports_and_audits(tmp_path):
    out = _run("run_all_main_paper.py", "--mode", "smoke", "--output-dir", str(tmp_path), "--run-id", "s",
               "--experiments", "E02,E03,E05,E05b")
    assert out.returncode == 0, out.stderr[-2000:]
    run = tmp_path / "s"
    for name in ("MAIN_PAPER_RESULTS.md", "PAPER_RESULTS_INDEX.md", "VERIFICATION.md", "REPRODUCIBILITY.md",
                 "source_identity.json", "sample_manifest.json", "resolved_config.yaml"):
        assert (run / name).is_file(), name
    e3 = run / "main" / "E03_ablation"
    for name in ("REPORT.md", "VERIFICATION.md", "PAPER_FINDINGS.md", "results.csv", "paired_comparisons.csv",
                 "summary.json"):
        assert (e3 / name).is_file(), name
    assert "PILOT" in (e3 / "REPORT.md").read_text()
    audit = json.loads((run / "audits" / "run_audit.json").read_text())
    assert audit["failed"] == 0
    # A0 of E03 must not re-run identical B7 configurations already executed in E02 when they match.
    rows = read_jsonl(e3 / "raw_results.jsonl")
    assert all(r["status"] in ("COMPLETED", "PARTIAL", "BUDGET_EXHAUSTED") for r in rows)


def test_supplementary_runner_reuses_main_run_and_blocks_unauthorized_search(tmp_path):
    assert _run("run_all_main_paper.py", "--mode", "smoke", "--output-dir", str(tmp_path), "--run-id", "m",
                "--experiments", "E05").returncode == 0
    out = _run("run_all_supplementary.py", "--mode", "smoke", "--output-dir", str(tmp_path), "--main-run", "m",
               "--experiments", "E05,E10b", "--include-optional")
    assert out.returncode == 0, out.stderr[-2000:]
    e5 = read_jsonl(tmp_path / "m" / "supplementary" / "E05_theory_validation" / "raw_results.jsonl")
    assert e5 and all(r.get("reused_from") for r in e5)
    e10b = read_jsonl(tmp_path / "m" / "supplementary" / "E10b_search_benchmarks" / "raw_results.jsonl")
    assert e10b and all(r["status"] in ("AUTHORIZATION_REQUIRED", "MISSING_DEPENDENCY", "UNSUPPORTED_DATASET")
                        for r in e10b)


def test_audit_detects_tampered_budget(tmp_path):
    out = _run("exp02_conditional_execution.py", "--mode", "smoke", "--output-dir", str(tmp_path), "--run-id", "a")
    assert out.returncode == 0, out.stderr[-2000:]
    exp = tmp_path / "a" / "main" / "E02_conditional_execution"
    rows = read_jsonl(exp / "raw_results.jsonl")
    rows[0]["cost"]["committed_credits"] += 1
    (exp / "raw_results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    from openvlharness.parsec_vl.agentic.audit import audit_experiment

    audit = audit_experiment(tmp_path / "a", exp, "E02")
    failed = [c["check"] for c in audit["checks"] if not c["ok"] and not c["warning"]]
    assert any("budget" in c for c in failed)


def test_natural_fixture_run_is_never_scored(tmp_path):
    out = _run("exp01_natural_vqa.py", "--mode", "smoke", "--execution-mode", "FIXTURE_TEST", "--output-dir",
               str(tmp_path), "--run-id", "fx", "--datasets", "VStarBench", "--methods", "B3,B7")
    assert out.returncode == 0, out.stderr[-2000:]
    rows = read_jsonl(tmp_path / "fx" / "main" / "E01_natural_vqa" / "raw_results.jsonl")
    assert rows and all(r["execution_mode"] == "FIXTURE_TEST" for r in rows)
    assert all(r.get("correct") is None for r in rows)


def test_frozen_plans_dir_ignores_validation_sidecar(tmp_path):
    plans = tmp_path / "plans"
    assert _run("exp02_generate_plans.py", "--mode", "smoke", "--plans-dir", str(plans)).returncode == 0
    assert _run("exp02_validate_plans.py", "--plans-dir", str(plans)).returncode == 0
    assert (plans / "validation.json").is_file()
    out = _run("exp02_conditional_execution.py", "--mode", "smoke", "--output-dir", str(tmp_path), "--run-id", "fp",
               "--plans", str(plans))
    assert out.returncode == 0, out.stderr[-2000:]
    rows = read_jsonl(tmp_path / "fp" / "main" / "E02_conditional_execution" / "raw_results.jsonl")
    index = json.loads((plans / "index.json").read_text())["plans"]
    assert {r["plan_id"] for r in rows} == {e["plan_id"] for e in index}
