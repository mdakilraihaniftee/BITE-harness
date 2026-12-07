"""Final-campaign infrastructure: replica assignment and merge, progress/ETA, natural B7 profile
hook, plan-enabled evaluation, budget distinctness, calibration/freeze helpers and wrappers."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from openvlharness.parsec_vl.agentic import natural, progress as P, replicas as R
from openvlharness.parsec_vl.agentic.checkpoints import Checkpoint, ReuseIndex, read_jsonl
from openvlharness.parsec_vl.agentic.config import load_config
from openvlharness.parsec_vl.agentic.display import bar, render_lines, summary_line
from openvlharness.parsec_vl.agentic.investigations import FAMILY_SCHEDULE, budget_for, generate
from openvlharness.parsec_vl.agentic.suite import Context, Job, budget_distinctness, jobs_E01P, plan

from test_agentic_live_readiness import EST, EX, UP, ctx, profile  # noqa: E402  (rootdir-relative)

REPO = Path(__file__).resolve().parents[2]


def job(dataset, qid, method, **extra):
    key = {"experiment": "E01", "dataset": dataset, "question_id": qid, "method": method, "variant": "-",
           "backbone": "qwen", "seed": 0, "execution_mode": "LIVE", **extra}
    return Job(key, key, lambda: {"status": "COMPLETED"})


# ------------------------------------------------------------------ replica assignment
def test_matched_arms_stay_on_one_replica_and_groups_alternate():
    jobs = [job(d, q, m) for d in ("CountQA", "VStarBench") for q in ("1", "2") for m in ("B3", "B6", "B7")]
    out = R.assign(jobs, ["A", "B"], {}, set())
    by_question = {}
    for j in jobs:
        by_question.setdefault((j.key["dataset"], j.key["question_id"]), set()).add(out[j.rollout_key])
    assert all(len(v) == 1 for v in by_question.values())           # never split across replicas
    assert sorted(next(iter(v)) for v in by_question.values()) == ["A", "A", "B", "B"]


def test_started_group_keeps_its_replica_even_if_other_is_first():
    jobs = [job("CountQA", "1", m) for m in ("B3", "B7")]
    g = R.group_key(jobs[0])
    out = R.assign(jobs, ["A", "B"], {g: "B"}, {g})
    assert {out[j.rollout_key] for j in jobs} == {"B"}


def test_no_healthy_replica_leaves_jobs_unassigned():
    jobs = [job("CountQA", "1", "B7")]
    assert R.assign(jobs, [], {}, set()) == {jobs[0].rollout_key: None}


def test_profile_jobs_are_pinned_to_their_replica():
    jobs = [job(None, None, "profile", replica="B", tool="OCR_Tool")]
    assert R.assign(jobs, ["A"], {}, set())[jobs[0].rollout_key] == "B"


def test_merge_keeps_first_record_and_reports_duplicates(tmp_path):
    exp = tmp_path / "E01"
    cp = Checkpoint(exp, "cfg", resume=False, identity={})
    for r, status in (("A", "COMPLETED"), ("B", "COMPLETED")):
        d = exp / "shards" / r
        d.mkdir(parents=True)
        (d / "raw_results.jsonl").write_text(
            json.dumps({"rollout_key": "k1", "status": status, "replica": r}) + "\n"
            + json.dumps({"rollout_key": f"only-{r}", "status": "COMPLETED", "replica": r}) + "\n"
            + json.dumps({"rollout_key": f"blocked-{r}", "status": "NOT_EXECUTED", "replica": r}) + "\n")
    rep = R._merge(cp, exp / "shards")
    rows = read_jsonl(exp / "raw_results.jsonl")
    assert sorted(r["rollout_key"] for r in rows) == ["k1", "only-A", "only-B"]   # blocked rows are not final
    assert [r["replica"] for r in rows if r["rollout_key"] == "k1"] == ["A"]
    assert rep["duplicates"] == [{"rollout_key": "k1", "kept_from": "A", "duplicate_in": "B"}]
    assert R._merge(cp, exp / "shards")["merged"] == 0                             # idempotent


def test_reuse_index_ignores_shards_and_failed_records(tmp_path):
    run = tmp_path / "run"
    (run / "main" / "E01" / "shards" / "A").mkdir(parents=True)
    (run / "main" / "E01" / "shards" / "A" / "raw_results.jsonl").write_text(
        json.dumps({"rollout_fingerprint": "f", "status": "COMPLETED"}) + "\n")
    idx = ReuseIndex(run)
    assert idx.find("f") is None
    # 2026-12-07: reuse is outcome-independent (a TIMEOUT is a terminal scientific outcome, as on resume);
    # only infrastructure failures are never reused.
    idx.add([{"rollout_fingerprint": "g", "status": "TIMEOUT"}])
    assert idx.find("g") is not None
    idx.add([{"rollout_fingerprint": "i", "status": "TOOL_ERROR", "failure_class": "ROUTER_FAILURE"}])
    assert idx.find("i") is None
    idx.add([{"rollout_fingerprint": "h", "status": "COMPLETED"}])
    assert idx.find("h") is not None


# ------------------------------------------------------------------ progress and ETA
def _campaign(tmp_path, *, concurrent=False):
    c = ctx(tmp_path)
    c.concurrent_offline = concurrent
    live = [job("CountQA", str(i), "B7") for i in range(4)]
    off = [Job({"experiment": "E02", "plan_id": f"p{i}", "method": "B7", "execution_mode": "TRACE_REPLAY"},
               {"p": i}, lambda: {}) for i in range(10)]
    plans = {"E01": {"jobs": live, "total": 4, "new": 4}, "E02": {"jobs": off, "total": 10, "new": 10}}
    P.campaign_begin(c, plans, {"E12": "optional"})
    return c, plans


def test_progress_declares_pending_and_skipped_and_writes_files(tmp_path):
    c, _ = _campaign(tmp_path)
    doc = P.snapshot()
    assert doc["experiments"]["E01"]["state"] == "PENDING" and doc["experiments"]["E12"]["state"] == "SKIPPED"
    assert doc["eta_s"] is None                                     # no measurement yet -> Calculating...
    assert (c.run_dir / "campaign_progress.json").is_file() and (c.run_dir / "CAMPAIGN_PROGRESS.md").is_file()
    assert "Calculating..." in "\n".join(render_lines(doc))


def test_eta_from_measured_rate_and_class_borrowing(tmp_path, monkeypatch):
    c, plans = _campaign(tmp_path)
    clock = [1000.0]
    monkeypatch.setattr(P.time, "monotonic", lambda: clock[0])
    pr = P.Progress(c, "E01", plans["E01"])
    for _ in range(3):
        clock[0] += 60.0                                             # one live rollout per minute
        pr.tick({"status": "COMPLETED", "timing": {"wall_seconds_harness": 60.0}}, "new")
    doc = P.snapshot()
    e = doc["experiments"]["E01"]
    assert e["rate_per_min"] == pytest.approx(1.0) and e["avg_rollout_s"] == 60.0
    assert e["eta_s"] == pytest.approx(60.0)                         # 1 remaining at 1/min
    assert doc["experiments"]["E02"]["eta_s"] is None                # offline class not measured yet
    assert doc["eta_s"] is None


def test_resume_counts_completed_and_carries_elapsed(tmp_path):
    c, plans = _campaign(tmp_path)
    pr = P.Progress(c, "E01", plans["E01"])
    pr.tick(None, "skipped_done")
    pr.tick(None, "skipped_done")
    pr.finish({"skipped_done": 2, "new": 2})
    P._flush(force=True)
    first = json.loads((c.run_dir / "campaign_progress.json").read_text())
    P.campaign_begin(c, plans, {})                                   # a resumed session
    doc = P.snapshot()
    assert doc["sessions"] == first["sessions"] + 1
    assert doc["elapsed_prior_s"] == pytest.approx(first["elapsed_s"])


def test_concurrent_chains_take_the_maximum(tmp_path):
    doc = {"concurrent_offline": True, "experiments": {
        "E01": {**P._exp_entry("E01", "n", 10, 10, "live"), "rate_per_min": 1.0, "remaining_new": 10, "state": "RUNNING"},
        "E02": {**P._exp_entry("E02", "r", 10, 10, "offline"), "rate_per_min": 10.0, "remaining_new": 10,
                "state": "RUNNING"}}}
    P._derive(doc)
    assert doc["eta_s"] == pytest.approx(600.0)
    doc["concurrent_offline"] = False
    P._derive(doc)
    assert doc["eta_s"] == pytest.approx(660.0)


def test_display_render_and_log_line():
    assert bar(0.4) == "█" * 8 + "░" * 12
    doc = {"run_id": "r", "title": "MAIN PAPER — SMALL CAMPAIGN", "experiments": {
        "E01": {**P._exp_entry("E01", "Natural", 10, 10, "live"), "state": "RUNNING", "completed": 4,
                "current": [{"replica": "A", "dataset": "CountQA", "method": "B7"}]}}, "replicas_configured": ["A"],
        "replicas": {"A": {"status": "BUSY", "rate_per_min": 2.0, "current": None, "completed": 4}}}
    P._derive(doc)
    text = "\n".join(render_lines(doc, [{"index": 2, "util": 90, "mem_used_mb": 40000, "mem_total_mb": 46068}]))
    assert "40%" in text and "A: CountQA B7" in text and "GPU 2" in text and "Model Replica A" in text
    assert "\x1b[" not in text                                       # no ANSI without color
    assert summary_line(doc).startswith("[progress")


# ------------------------------------------------------------------ natural B7 profile hook
def test_profile_estimates_use_only_development_rows(tmp_path):
    prof = natural.profile_estimates(profile(tmp_path, grounding=2.5))
    assert prof["medians"]["Visual_Grounding_Tool"] == 2.5
    assert "Zoom_In_Tool" not in prof["medians"]                     # prior rows fall back to the executor model
    assert prof["fingerprint"] and natural.profile_estimates(None)["medians"] == {}


def test_b7_executor_consumes_profile_and_falls_back_per_tool(tmp_path):
    cls = natural._phase4_executor_class(natural.profile_estimates(profile(tmp_path, grounding=2.5)))

    class Model:
        def median(self, tool):
            return 9.0
    ex = cls.__new__(cls)
    ex.model = Model()
    assert ex._estimate("Visual_Grounding_Tool") == (2.5, "e0_profile")
    assert ex._estimate("Zoom_In_Tool") == (9.0, "executor_model")


def test_b7_fingerprint_changes_with_profile_only_for_b7(tmp_path):
    a = ctx(tmp_path, estimates_profile=profile(tmp_path, grounding=1.6))
    b_dir = tmp_path / "b"
    b_dir.mkdir()
    b = ctx(b_dir, estimates_profile=profile(b_dir, grounding=2.0))
    from openvlharness.parsec_vl.agentic.suite import natural_job
    fa = {m: natural_job(a, "E01", EX, m, backbone="qwen3-vl-8b").rollout_fingerprint for m in ("B6", "B7")}
    fb = {m: natural_job(b, "E01", EX, m, backbone="qwen3-vl-8b").rollout_fingerprint for m in ("B6", "B7")}
    assert fa["B6"] == fb["B6"] and fa["B7"] != fb["B7"]


def test_phase4_swap_is_restored():
    from openvlharness.parsec_vl import controller
    original = controller.PlanExecutor
    with natural.phase4_plan_executor({"medians": {}, "fingerprint": None, "profile": None}):
        assert controller.PlanExecutor is not original
    assert controller.PlanExecutor is original


# ------------------------------------------------------------------ plan-enabled evaluation (E01P)
def test_plan_encouragement_is_scoped_and_answer_free():
    from openvlharness.parsec_vl import harness
    before = harness.PLAN_PROMPT
    with natural.plan_encouraged():
        assert harness.PLAN_PROMPT.endswith(natural.PLAN_ENCOURAGEMENT)
    assert harness.PLAN_PROMPT == before
    assert not any(w in natural.PLAN_ENCOURAGEMENT.lower() for w in ("answer is", "ground truth", "label"))
    assert natural.PLAN_ENABLED == {"B3": "e3", "B6": "e5", "B7": "e5"}


def test_e01p_jobs_are_matched_b3_b6_b7_with_plan_condition(tmp_path):
    c = ctx(tmp_path)
    c.config["samples"]["E01P"] = {"per_dataset": 1, "datasets": ["CountQA"]}
    jobs = jobs_E01P(c)
    # Refinement: E1P-L compares B3/B6/B6R/B7 where supported; B6R has no hook in the live harness
    # controller and is recorded NOT_APPLICABLE (it is evaluated on frozen plans in E1P-F).
    assert sorted({j.key["method"] for j in jobs}) == ["B3", "B6", "B6R", "B7"]
    assert all(j.disposition == "NOT_APPLICABLE" for j in jobs if j.key["method"] == "B6R")
    runnable = [j for j in jobs if j.key["method"] != "B6R"]
    assert all(j.key["plan_condition"] == "PROMPT_ENABLED" and j.key["variant"] == "-" for j in runnable)
    assert len({j.fp["plan_condition"]["prompt_sha256"] for j in runnable}) == 1
    with pytest.raises(ValueError):
        natural.run_one(EX, "B1", tmp_path, fixture=True, run_id="x", plan_enabled=True)


def test_e01_includes_b6_and_principal_ablations_include_a9():
    cfg = load_config("full", "main_paper")
    assert "B6" in cfg["methods"]["E01"] and cfg["methods"]["E01P"] == ["B3", "B6", "B6R", "B7"]
    assert "A9" in cfg["ablations"]["principal"] and "A9" not in cfg["ablations"]["supplementary"]
    assert "E01P" in cfg["experiments"]


# ------------------------------------------------------------------ budget distinctness
def test_coinciding_budget_levels_share_one_fingerprint(tmp_path):
    c = ctx(tmp_path)
    from openvlharness.parsec_vl.agentic.suite import conditional_job
    levels = c.config["budgets"]["levels"]
    example = {**EX, "dataset_revision": None}
    for case, structure in enumerate(FAMILY_SCHEDULE):
        inv = generate("grounding_counting", structure, case, example, EST, "test")
        caps = {lv: budget_for(lv, inv, levels) for lv in levels}
        fps = {lv: conditional_job(c, "E04", inv, "B7", budget_level=lv).rollout_fingerprint for lv in levels}
        for x in levels:
            for y in levels:
                assert (caps[x] == caps[y]) == (fps[x] == fps[y])
    report = budget_distinctness(c, [generate("grounding_counting", s, i, example, EST, "t")
                                     for i, s in enumerate(FAMILY_SCHEDULE)])
    assert report["investigations"] == len(FAMILY_SCHEDULE)
    assert sum(report["distinct_conditions_histogram"].values()) == len(FAMILY_SCHEDULE)


def test_plan_counts_identical_configurations_once(tmp_path):
    p = plan(ctx(tmp_path), "E04")
    assert p["new"] + p["identical_within_plan"] == sum(1 for j in p["jobs"] if j.run is not None)


# ------------------------------------------------------------------ launch helpers and wrappers
def test_pilot_and_architecture_free_profiles_are_rejected(tmp_path):
    from openvlharness.parsec_vl.agentic import launch
    path = Path(profile(tmp_path))
    probs = launch.profile_problems(path, "two_gpu_shared")
    assert any("pilot" in p for p in probs) and any("architecture" in p for p in probs)
    data = json.loads(path.read_text())
    data.update(pilot=False, architecture="shared_tool_gpu_v1",
                replica_comparability={"comparable": True, "tolerance_ratio": 1.25})
    path.write_text(json.dumps(data))
    assert launch.profile_problems(path, "four_gpu_replicated") == []
    data["replica_comparability"]["comparable"] = False
    path.write_text(json.dumps(data))
    assert launch.profile_problems(path, "four_gpu_replicated")


def test_ortools_search_order_prefers_explicit_then_persistent(monkeypatch):
    from openvlharness.parsec_vl.agentic import reference
    monkeypatch.setenv("PARSEC_ORTOOLS_PATH", "/x/env")
    c = reference.ortools_candidates("/x/arg")
    assert c[:2] == ["/x/arg", "/x/env"] and c[-1] == reference.DEFAULT_ORTOOLS_PATH
    assert any("/.cache/parsec-vl/ortools-" in p for p in c)


@pytest.mark.parametrize("name", ["run_main_small.sh", "run_main_full.sh", "run_supplementary_small.sh",
                                  "run_supplementary_full.sh"])
def test_wrappers_are_executable_and_document_options(name):
    path = REPO / "scripts/parsec_vl/experiments/launchers" / name
    assert path.stat().st_mode & 0o111
    assert subprocess.run(["bash", "-n", str(path)]).returncode == 0
    out = subprocess.run(["bash", str(path), "--help"], capture_output=True, text=True, timeout=60).stdout
    for opt in ("--run-id", "--resume", "--plan-only", "--execute", "--gpus", "--replicas", "--profile", "--priority",
                "--experiments", "--skip-experiments", "--max-wall-seconds", "--max-workers", "--include-optional",
                "--allow-external-search"):
        assert opt in out, opt
    assert ("--main-run" in out) == ("supplementary" in name)
    assert ("--full-dataset" in out) == ("full" in name)
