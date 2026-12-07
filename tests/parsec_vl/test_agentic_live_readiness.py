"""Live-readiness additions: service manager safety, physical counterparts, campaign profiles,
frozen duration profiles, development split, mechanism signals and live execution order."""

from __future__ import annotations

import json
import os
from pathlib import Path

from openvlharness.parsec_vl.agentic import services as svc
from openvlharness.parsec_vl.agentic.config import load_config
from openvlharness.parsec_vl.agentic.investigations import generate, reference_times
from openvlharness.parsec_vl.agentic.phase4_adapter import conditioned_separation
from openvlharness.parsec_vl.agentic.policies import BASELINES
from openvlharness.parsec_vl.agentic.replay import ReplaySettings, run
from openvlharness.parsec_vl.agentic.statistics import pair_key
from openvlharness.parsec_vl.agentic.suite import (JOBS, Context, Job, live_order, natural_examples, natural_mechanism,
                                                    plan)

EST = {"Visual_Grounding_Tool": 0.93, "OCR_Tool": 0.23, "Depth_Estimation_Tool": 0.34, "Zoom_In_Tool": 0.064,
       "Camera_Trajectory_Tool": 0.34}
CAPS = {"gpu_sam3": 1, "gpu_ocr": 1, "gpu_depth": 1, "cpu_local": 2}
EX = {"question": "How many apples are on the table?", "image_count": 2, "dataset": "CountQA", "question_id": "1",
      "row_position": 0}
UP = {"router": {"url": "x", "reachable": True}, "model": {"url": "m", "reachable": True},
      "tools": {t: {"backend": "b", "reachable": True} for t in EST}}
DOWN = {"router": {"url": "x", "reachable": True}, "model": {"url": "m", "reachable": False},
        "tools": {t: {"backend": "b", "reachable": t == "Zoom_In_Tool"} for t in EST}}


def ctx(tmp_path, services=UP, **kw):
    return Context(run_dir=tmp_path / "run", mode="smoke", suite=None, config=load_config("smoke"),
                   _services=services, **kw)


def profile(tmp_path, grounding=1.6) -> str:
    path = tmp_path / "duration_estimates.json"
    path.write_text(json.dumps({"estimates": {
        "Visual_Grounding_Tool": {"median_s": grounding, "source": "development_profile", "n": 2},
        "OCR_Tool": {"median_s": 1.0, "source": "development_profile", "n": 2},
        "Depth_Estimation_Tool": {"median_s": 2.8, "source": "development_profile", "n": 2},
        "Zoom_In_Tool": {"median_s": None, "source": "prior (montecarlo.PROBE_PRIORS)", "n": 0}}}))
    return str(path)


# ------------------------------------------------------------------ service manager
def _fake_status(gpu_assignment, gpus_snapshot):
    def status(cfg=None):
        return {"services": {n: {"port": s["port"], "listening": n == "router", "healthy": n == "router",
                                 "holder": None, "managed_by_this_tool": False, "expected_process": n == "router"}
                             for n, s in svc.load()["services"].items()},
                "gpus": gpus_snapshot, "gpu_assignment": gpu_assignment, "authorized_gpus": [2, 3],
                "forbidden_gpus": [0, 1], "tmux_session_exists": False}
    return status


def test_service_start_requires_authorization_and_consistent_env(monkeypatch):
    cfg = svc.load()
    free = {g: {"total_mib": 46068, "used_mib": 0, "processes": []} for g in range(4)}
    ok = {n: {"configured": s["gpus"], "effective_from_env": s["gpus"], "env_var": s["env_var"], "consistent": True}
          for n, s in cfg["services"].items() if s.get("env_var")}
    monkeypatch.setattr(svc, "status", _fake_status(ok, free))
    a = svc.replica_services(cfg, "A")
    b = svc.replica_services(cfg, "B")
    assert svc.preflight(cfg, [2, 3], only=a)["refusals"] == []
    refused = svc.preflight(cfg, [3], only=a)["refusals"]  # Qwen's GPU 2 not authorized on the command line
    assert any("qwen" in r and "--authorize-gpus" in r for r in refused)
    assert any("not authorized" in r or "--authorize-gpus" in r for r in svc.preflight(cfg, None)["refusals"])
    # replica B (GPUs 0/1) needs its own authorization; A's GPUs do not cover it
    assert any("--authorize-gpus" in r for r in svc.preflight(cfg, [2, 3], only=b)["refusals"])
    assert svc.preflight(cfg, [0, 1], only=b)["refusals"] == []
    stale = {**ok, "qwen": {**ok["qwen"], "effective_from_env": "0,1", "consistent": False}}
    monkeypatch.setattr(svc, "status", _fake_status(stale, free))
    assert any("qwen" in r and ".env" in r for r in svc.preflight(cfg, [2, 3], only=a)["refusals"])


def test_service_config_never_targets_forbidden_gpus():
    cfg = svc.load()
    for name, s in cfg["services"].items():
        gpus = [int(x) for x in str(s["gpus"]).split(",") if x]
        assert not set(gpus) & set(cfg["forbidden_gpus"]), name
        assert set(gpus) <= set(cfg["authorized_gpus"]), name
    assert cfg["services"]["router"]["reuse_only"]


def test_stop_only_touches_recorded_processes(tmp_path, monkeypatch):
    cfg = {**svc.load(), "state_file": str(tmp_path / "state.json")}
    monkeypatch.setattr(svc, "REPO", Path("/"))
    killed = []
    monkeypatch.setattr(os, "kill", lambda pid, sig: killed.append(pid))
    assert svc.stop(cfg) == {}                              # nothing recorded -> nothing stopped
    assert killed == []


# ------------------------------------------------------------------ physical counterparts and profiles
def test_live_counterparts_fail_fast_without_services_or_profile(tmp_path):
    down = plan(ctx(tmp_path, DOWN), "E02L")
    assert down["new"] == 0 and set(down["blocked"]) == {"MISSING_DEPENDENCY"}
    priors = plan(ctx(tmp_path), "E02L")                    # services up but no frozen profile
    assert priors["new"] == 0 and priors["blocked"].get("MISSING_DEPENDENCY")
    ready = plan(ctx(tmp_path, estimates_profile=profile(tmp_path)), "E02L")
    assert ready["new"] == ready["total"] > 0
    assert set(ready["execution_modes"]) == {"FIXED_PLAN_LIVE"}


def test_e08l_marks_undeployed_physical_capacity_not_applicable(tmp_path):
    p = plan(ctx(tmp_path, estimates_profile=profile(tmp_path)), "E08L")
    reasons = {j.key["resource_config"]: (j.disposition, j.reason) for j in p["jobs"]}
    assert reasons["C4_dedicated"][0] == "NOT_APPLICABLE"
    assert reasons["C4_shared"][0] is None


def test_frozen_profile_is_consumed_by_plans_and_changes_plan_identity(tmp_path):
    c = ctx(tmp_path, estimates_profile=profile(tmp_path, grounding=1.6))
    est, src = c.estimates()
    assert est["Visual_Grounding_Tool"] == 1.6 and est["Zoom_In_Tool"] == 0.064   # unprofiled tool keeps its prior
    assert c.estimates_meta["source"] == "frozen_profile" and "Zoom_In_Tool" in c.estimates_meta["fallback_priors"]
    live = JOBS["E02"](c)
    base = JOBS["E02"](ctx(tmp_path))
    assert {j.key["plan_id"] for j in live}.isdisjoint({j.key["plan_id"] for j in base})


def test_development_split_is_disjoint_from_confirmatory_examples(tmp_path):
    test = natural_examples(ctx(tmp_path), ["CountQA"], 3)
    dev = natural_examples(ctx(tmp_path, split="development"), ["CountQA"], 3)
    assert {e["question_id"] for e in test}.isdisjoint({e["question_id"] for e in dev})


def test_pair_key_separates_live_and_replay():
    a = {"plan_id": "p", "seed": 0, "execution_mode": "TRACE_REPLAY"}
    assert pair_key(a) != pair_key({**a, "execution_mode": "FIXED_PLAN_LIVE"})


def test_live_order_rotates_methods_across_plans():
    def job(pid, m):
        return Job({"plan_id": pid, "method": m, "execution_mode": "FIXED_PLAN_LIVE"}, {}, None)
    jobs = [job(p, m) for p in ("p1", "p2", "p3") for m in ("B3", "B6", "B7")]
    first = [j.key["method"] for j in live_order(jobs)][::3]
    assert first == ["B3", "B6", "B7"]
    replay = [Job({"plan_id": "p", "method": m, "execution_mode": "TRACE_REPLAY"}, {}, None) for m in ("B3", "B7")]
    assert live_order(replay) == replay


# ------------------------------------------------------------------ campaign profiles
def test_campaign_requirements_follow_the_selected_experiments(tmp_path):
    from openvlharness.parsec_vl.agentic.runner import campaign_requirements

    c = ctx(tmp_path, DOWN)
    practical = campaign_requirements(c, ["E00", "E01", "E02", "E02L", "E05b"])
    assert any("model endpoint" in m for m in practical["missing"])
    assert any("tool services" in m for m in practical["missing"])
    assert any("frozen E0" in m for m in practical["missing"])
    assert campaign_requirements(c, ["E02", "E03", "E04", "E05", "E05b", "E08"])["missing"] == []


def test_master_runner_stops_before_launching_when_requirements_are_missing(tmp_path):
    import subprocess
    import sys

    script = Path(__file__).resolve().parents[2] / "scripts" / "parsec_vl" / "experiments" / "run_all_main_paper.py"
    out = subprocess.run([sys.executable, str(script), "--mode", "smoke", "--run-id", "t", "--output-dir",
                          str(tmp_path), "--experiments", "E02L"], capture_output=True, text=True, timeout=600)
    # Smoke executes by default; without a frozen profile the physical counterpart must stop at preflight.
    assert out.returncode == 2, out.stdout[-2000:] + out.stderr[-2000:]
    assert (tmp_path / "t" / "campaign_preflight.json").is_file()
    assert not list((tmp_path / "t").glob("*/*/raw_results.jsonl"))


# ------------------------------------------------------------------ mechanism signals
def test_mechanism_signals_and_conditioned_separation_on_the_witness():
    inv = generate("grounding_counting", "resource_delayed_observation:shared_blocking", 0, EX, EST, "test priors")
    refs = reference_times(inv, capacities=CAPS, workers=4, per_worker=2, seconds=10)
    s = ReplaySettings(CAPS, 4, 2, deadline=refs["T_opt"] * 1.05)
    found = next(i for i, w in enumerate(inv.worlds) if w.name == "found")
    r = run(inv, BASELINES["B7"], s, world=found, durations={a.id: a.estimate for a in inv.actions})
    m = r["scheduling"]["mechanism"]
    assert m["adapter_invoked"] and m["model_supported"] and m["necessary_acquisition_deduction"]
    assert m["forced_acquisition_dispatched"] and not m["fallback_invoked"]
    sep = conditioned_separation(inv, r["decisions"], capacities=CAPS, workers=4, per_worker=2)
    assert sep["epochs_compared"] > 0 and sep["strengthened"] and "k" in sep["forced_only_at_level_E"]
    assert all("state" in d for d in r["decisions"])
    b3 = run(inv, BASELINES["B3"], s, world=found, durations={a.id: a.estimate for a in inv.actions})
    assert b3["scheduling"].get("mechanism") is None


def test_shadow_comparison_ignores_launch_order_and_counts_forced_greedy_overlap():
    inv = generate("grounding_counting", "useful_speculation", 0, EX, EST, "test priors")
    refs = reference_times(inv, capacities=CAPS, workers=4, per_worker=2, seconds=10)
    s = ReplaySettings(CAPS, 4, 2, deadline=refs["T_opt"] + 0.5 * (refs["T_wait"] - refs["T_opt"]))
    durations = {a.id: a.estimate for a in inv.actions}
    b6 = run(inv, BASELINES["B6"], s, world=0, durations=durations)
    b7 = run(inv, BASELINES["B7"], s, world=0, durations=durations)
    for d6, d7 in zip(b6["decisions"], b7["decisions"]):
        same = {x["action"] for x in d6["selected"]} == {x["action"] for x in d7["selected"]}
        if same and d6["observations"] == d7["observations"]:
            assert d7["deductions_changed_decision"] is False
        break


def test_natural_mechanism_reports_absent_plans():
    m = natural_mechanism("B7", {"declared_plans": 0, "phase4_records": []})
    assert m["adapter_invoked"] is False and "declared no plan" in m["note"]
    hit = natural_mechanism("B7", {"declared_plans": 2, "phase4_records": [
        {"status": "NO_CONTRADICTION", "forced": ["alt1_x"], "changed": True}]})
    assert hit["necessary_acquisition_deduction"] and hit["dispatch_decision_changed"]
    assert natural_mechanism("B6", {}) is None


def test_lmudata_is_absolute():
    from openvlharness.parsec_vl.agentic import datasets  # noqa: F401  (import sets it)

    assert os.path.isabs(os.environ["LMUData"])
