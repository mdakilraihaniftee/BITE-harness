"""Regression tests for the 2026-12-07 corrections after the SMALL PILOT campaign
(`prompts/fix_after_first_result.md` §21). Frozen mathematical tests are not modified."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from openvlharness.parsec_vl.agentic import answering as ANS
from openvlharness.parsec_vl.agentic import correction_analysis as CA
from openvlharness.parsec_vl.agentic import statistics as STAT
from openvlharness.parsec_vl.agentic.checkpoints import ReuseIndex
from openvlharness.parsec_vl.agentic.investigations import Action, Investigation, World
from openvlharness.parsec_vl.agentic.mechanism import budget_refusal_class, divergence_detail, outcome_attribution
from openvlharness.parsec_vl.agentic.result_schema import POPULATION_KINDS, blank_record, validate_record

CELLS = ("B6", "B6R", "B6D", "B6DR")


def rec(method, plan, *, ok=True, status="COMPLETED", credits=0, lat=1.0, budget="TIGHT", **kw):
    r = {"method": method, "variant": "-", "plan_id": plan, "budget_level": budget, "deadline_level": "MODERATE",
         "status": status, "joint_success": ok, "joint_success_answer": ok, "evidence_complete": ok,
         "budget_respected": True, "deadline_met": ok, "correct": ok,
         "cost": {"committed_credits": credits}, "attribution": {"unnecessary_credits": credits, "starvation": False},
         "timing": {"evidence_ready_s": lat if ok else None, "completion_s": lat if ok else None}}
    r.update(kw)
    return r


# ------------------------------------------------------------------ §4 E01P schema
def test_e01p_plan_enabled_population_kind_validates():
    assert "plan_enabled_benchmark" in POPULATION_KINDS
    r = blank_record(experiment="E01P", run_id="r", run_mode="minor", execution_mode="LIVE", rollout_key="k",
                     rollout_fingerprint="f", population="plan_enabled_benchmark",
                     population_kind="plan_enabled_benchmark", status="COMPLETED", workers=4)
    assert validate_record(r) == []
    bad = {**r, "population_kind": "not_a_kind"}
    assert validate_record(bad), "the validator still rejects unknown kinds (it was not weakened)"


# ------------------------------------------------------------------ §5 factorial survivorship
def factorial_fixture():
    """6 plans where every arm completes, plus 6 plans where B6 and B6D fail (PARTIAL), as in E03L."""
    rows = []
    for i in range(6):
        for m in CELLS:
            rows.append(rec(m, f"ok{i}", credits=1, lat=2.0))
    for i in range(6):
        for m in CELLS:
            fail = m in ("B6", "B6D")
            rows.append(rec(m, f"f{i}", ok=not fail, status="PARTIAL" if fail else "COMPLETED", credits=3 if fail else 1,
                            lat=2.0))
    return rows


def test_factorial_keeps_plans_with_failing_arms():
    rows = factorial_fixture()
    f = STAT.factorial_effects(rows, "joint_success", resamples=200)
    assert f["units"] == 12 and f["attempted_units"] == 12 and not f["excluded_units"]
    # reservation rescues the 6 failing plans: (1 - 0) on half of the units
    assert f["effects"]["reservation"]["mean"] == pytest.approx(0.5)
    assert f["effects"]["deductions"]["mean"] == 0 and f["effects"]["interaction"]["mean"] == 0


def test_factorial_failed_runs_keep_actual_expenditure():
    f = STAT.factorial_effects(factorial_fixture(), "unnecessary_credits", resamples=200)
    assert f["units"] == 12
    assert f["effects"]["reservation"]["mean"] == pytest.approx(-1.0)   # (1-3)/2 averaged over 12 plans
    assert f["cell_means"]["B6"] == pytest.approx(2.0)


def test_factorial_latency_is_failure_aware_and_exclusions_reported():
    rows = factorial_fixture()
    completed_only = STAT.factorial_effects(rows, "latency_s", resamples=200)
    assert completed_only["units"] == 6 and len(completed_only["excluded_units"]) == 6
    assert all(e["reason"].startswith("measure_undefined") for e in completed_only["excluded_units"])
    fa = STAT.factorial_failure_aware_latency(rows, resamples=200)
    assert fa["cells"]["B6"]["attempted"] == 12 and fa["cells"]["B6"]["completed"] == 6
    assert fa["cells"]["B6"]["completed_only_median_s"] == 2.0
    assert fa["cells"]["B6R"]["completed"] == 12
    c = fa["contrasts"]["reservation|deductions_off (B6R vs B6)"]
    assert c["units"] == 12 and c["completion"]["control"] == {"completed": 6, "attempted": 12}


def test_factorial_missing_cell_and_blocked_are_explicit():
    rows = factorial_fixture()
    rows = [r for r in rows if not (r["plan_id"] == "ok0" and r["method"] == "B6D")]
    rows.append(rec("B6", "x", status="NOT_APPLICABLE"))
    f = STAT.factorial_effects(rows, "joint_success", resamples=100)
    assert f["units"] == 11 and f["exclusions"]["missing_cell"] == 1
    assert any(k.startswith("not_attempted") for k in f["exclusions"])


def test_reused_records_pair_with_executed_records():
    """Identity repair: a reused record without dataset/question still pairs on the plan."""
    a = rec("B7", "p1", dataset=None, question_id=None, reused_from={"experiment": "E02L"})
    b = rec("B6R", "p1", dataset="CountQA", question_id="q1")
    assert STAT.pair_key(a) == STAT.pair_key(b)


# ------------------------------------------------------------------ §6 primary endpoints
def test_mcnemar_zero_discordance_is_not_equivalence():
    rows = [rec("B7", f"p{i}") for i in range(5)] + [rec("B6R", f"p{i}") for i in range(5)]
    m = STAT.mcnemar_exact(rows, "B7", "B6R", "joint_success_answer")
    assert m["matched_units"] == 5 and m["degenerate"]
    assert "not" in m["interpretation"].lower() and "equivalen" in m["interpretation"].lower()


def test_primary_endpoint_reports_matched_plans_and_strata():
    rows = [rec("B7", f"p{i}", budget=b) for i in range(3) for b in ("TIGHT", "MODERATE")] + \
           [rec("B6R", f"p{i}", ok=i != 0, status="COMPLETED" if i else "PARTIAL", budget=b) for i in range(3)
            for b in ("TIGHT", "MODERATE")]
    spec = {"P1": {"kind": "binary", "experiments": ["E02L"], "treatment": "B7", "control": "B6R",
                   "measure": "joint_success_answer", "where": {"budget_level": "TIGHT", "deadline_level": "MODERATE"}}}
    for r in rows:
        r["deadline_level"] = "MODERATE"
    res = STAT.primary_endpoints({"E02L": rows}, spec, resamples=200, seed=1)
    ep = res["endpoints"]["P1"]
    assert ep["plans_in_population"] == 3 and ep["records"] == 6
    assert ep["matched_units"] == 3


# ------------------------------------------------------------------ §9 joint success
def test_joint_success_answer_false_when_execution_failed_without_score():
    rec_ = {"evidence_complete": False, "budget_respected": True, "deadline_met": True, "timing": {}}
    out = ANS.answer_fields(rec_, {"answer": "x", "seconds": 1.0}, None)
    assert out["joint_success_answer"] is False


def test_five_success_metrics_are_distinct():
    rows = [rec("B7", "a"),                                                       # all good
            rec("B7", "b", ok=True, budget_respected=False),                       # correct, over budget
            rec("B7", "c", ok=True, deadline_met=False),                          # correct, late
            {**rec("B7", "d"), "evidence_complete": False, "joint_success_answer": False}]   # correct, missing evidence
    s = CA.outcome_semantics(rows)[0]
    assert s["answer_correct"] == 1.0 and s["evidence_complete"] == 0.75
    assert s["correct_within_budget"] == 0.75 and s["correct_within_deadline"] == 0.75
    assert s["joint_success_answer_definition5"] == 0.25
    d = CA.failure_decomposition(rows)["per_method"]["B7"]
    assert d["failing_joint_answer"] == 3 and d["reasons_overlapping"]["incorrect_answer"] == 0
    assert "answer accuracy" not in CA.accuracy_interpretation([s]).split("limiting factor:")[1]


# ------------------------------------------------------------------ §10 starvation
@pytest.mark.parametrize("mandatory,failed,unnecessary,cap,expected", [
    (2, 0, 1, 2, "STARVATION"),                       # affordable without the unnecessary credit
    (2, 1, 0, 2, "TOOL_FAILURE"),                     # no unnecessary expenditure: retry exhaustion
    (2, 1, 1, 3, "STARVATION_AMBIGUOUS"),             # removing either the failure or the speculation suffices
    (2, 1, 1, 2, "TOOL_FAILURE"),                     # unaffordable even without the unnecessary credit
    (2, 1, 2, 3, "STARVATION"),                       # only removing the unnecessary credits suffices
])
def test_starvation_causal_classes(mandatory, failed, unnecessary, cap, expected):
    assert budget_refusal_class(mandatory=mandatory, failed=failed, unnecessary=unnecessary, cap=cap)["failure_class"] \
        == expected


def _inv():
    acts = [Action("p", "Visual_Grounding_Tool", {"image_id": "input_image_1", "query": "x"}, (), "worker_1", True, (),
                   False, 1.0, 1, "gpu_sam3", "detections"),
            Action("k", "OCR_Tool", {"image_id": "input_image_1"}, (), "worker_1", False, (), False, 1.0, 1, "gpu_ocr",
                   "text"),
            Action("z", "Zoom_In_Tool", {"image_id": "input_image_1"}, (), "worker_1", False, (("p", "failed"),), True,
                   1.0, 1, "cpu_local", "image")]
    return Investigation("t", "f", "s", "controlled_benchmark_grounded", {}, "q", acts,
                         [World("w", 1, {"p": "ok"}), World("v", 1, {"p": "failed"})])


def test_starvation_requires_affordability_without_unnecessary_expenditure():
    inv = _inv()
    timeline = [{"action": "p", "charge": 1}, {"action": "z", "charge": 1}]
    decisions = [{"reason_codes": ["HARD_BUDGET_BLOCK"], "required_blocked_by_budget": ["k"]}]
    base = {"realized_world": "w", "status": "PARTIAL", "evidence_complete": False}
    a = outcome_attribution(inv, {**base, "cost": {"budget_cap": 2}}, timeline, decisions)
    assert a["failure_class"] == "STARVATION" and a["starvation"]
    # an unknown realized outcome with a refusal is recorded as ambiguous, never forced
    b = outcome_attribution(inv, {**base, "realized_world": None, "cost": {"budget_cap": 2}}, timeline, decisions)
    assert b["failure_class"] == "OTHER_BLOCKING" and "ambiguous" in b["failure_subclass"]


# ------------------------------------------------------------------ §11 mechanism attribution
def test_divergence_detail_levels_and_first_decision():
    b7 = {"decisions": [{"dispatched": ["p", "k"], "reason_codes_by_action": {"k": "FORCED_ACQUISITION"},
                         "forced": ["k"]}], "timeline": [{"action": "p", "start": 0.0}, {"action": "k", "start": 0.0}]}
    ct = {"decisions": [{"dispatched": ["p"]}], "timeline": [{"action": "p", "start": 0.0}, {"action": "k", "start": 1.0}]}
    d = divergence_detail(b7, ct, {"joint_success": True}, {"joint_success": True})
    assert set(d["levels"]) == {"internal_deductions_differ", "priority_values_differ", "planned_launch_order_differs",
                                "action_sets_differ", "physical_launch_times_differ_100ms", "outcomes_differ"}
    assert d["levels"]["planned_launch_order_differs"] and d["levels"]["physical_launch_times_differ_100ms"]
    assert not d["levels"]["outcomes_differ"]
    assert d["first_different_decision"]["epoch"] == 0 and d["first_different_decision"]["b7_only"] == ["k"]


# ------------------------------------------------------------------ §12 deadline pressure
def test_deadline_pressure_separates_modeled_and_realized(tmp_path):
    exp = tmp_path / "main" / "E02L_conditional_execution_live"
    exp.mkdir(parents=True)
    pop = {"rows": [{"plan_id": "p", "deadline": {"T_opt": 10.0, "T_wait": 11.0, "T_clairvoyant": 9.0,
                                                  "levels": {"TIGHT": {"deadline_s": 10.5}, "MODERATE": {"deadline_s": 10.4},
                                                             "LOOSE": {"deadline_s": 13.0}}}}]}
    (exp / "population.json").write_text(json.dumps(pop))
    r = rec("B3", "p", timing={"evidence_ready_s": 2.0, "deadline_s": 10.4, "completion_s": 2.0,
                                "coordination_seconds": 0.0})
    (exp / "raw_results.jsonl").write_text(json.dumps(r) + "\n")
    d = CA.deadline_pressure(tmp_path, eids=("E02L",))
    row = d["rows"][0]
    assert row["modeled_class"] == "MODEL_BINDING_SPECULATION_REQUIRED"
    assert row["realized_diagnostic"].startswith("TIMING_INSENSITIVE") and row["evidence_over_deadline"] == 0.1923
    assert d["deadline_levels_not_ordered"] == [("E02L", "p")] and not d["clock_compatibility"]["issues"]


# ------------------------------------------------------------------ §13 replay matching
def test_fidelity_population_excludes_duplicates_with_reasons(tmp_path):
    from types import SimpleNamespace

    for eid, d in (("E02L", "E02L_conditional_execution_live"), ("E04L", "E04L_budget_tradeoff_live")):
        p = tmp_path / "main" / d
        p.mkdir(parents=True)
        rows = [rec("B3", "p", execution_mode="FIXED_PLAN_LIVE", trace_path=None)]
        if eid == "E04L":
            rows.append(rec("B3", "p", execution_mode="FIXED_PLAN_LIVE", reused_from={"experiment": "E02L"}))
        (p / "raw_results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    out = CA.fidelity_reconciliation(SimpleNamespace(), tmp_path, {}, draws=1)
    assert out["eligible_physical_records"] == 0
    assert out["exclusions"] == {"E02L:no_trace": 1, "E04L:no_trace": 1, "E04L:duplicate_reuse_of:E02L": 1}


# ------------------------------------------------------------------ §14 accounting and reuse
def _write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_accounting_separates_within_and_cross_experiment_reuse(tmp_path):
    _write(tmp_path / "main" / "E02L_x" / "raw_results.jsonl", [
        {"experiment": "E02L", "run_id": tmp_path.name, "rollout_fingerprint": "a", "status": "COMPLETED", "cost": {"calls": 3}},
        {"experiment": "E02L", "run_id": tmp_path.name, "rollout_fingerprint": "b", "status": "PARTIAL", "cost": {"calls": 2}},
        {"experiment": "E02L", "run_id": tmp_path.name, "rollout_fingerprint": "a", "status": "COMPLETED",
         "reused_from": {"experiment": "E02L"}}])
    _write(tmp_path / "main" / "E04L_x" / "raw_results.jsonl", [
        {"experiment": "E04L", "run_id": tmp_path.name, "rollout_fingerprint": "b", "status": "PARTIAL",
         "reused_from": {"experiment": "E02L"}},
        {"experiment": "E04L", "run_id": tmp_path.name, "rollout_fingerprint": "c", "status": "NOT_APPLICABLE"}])
    (tmp_path / "campaign_progress.json").write_text(json.dumps({"totals": {"new": 4, "reused": 0}}))
    a = CA.accounting(tmp_path)
    assert a["identity"] == {"records": 5, "executed_new": 2, "reused": 2, "blocked_or_not_applicable": 1, "holds": True}
    assert a["totals"]["reused_within_experiment"] == 1 and a["totals"]["reused_cross_experiment"] == 1
    assert a["tool_requests_executed"] == 5 and a["distinct_rollout_fingerprints"] == 3
    assert a["monitor_discrepancy"] == {"new_minus_provenance_new": 2, "provenance_reused_minus_monitor_reused": 2}


def test_reuse_is_outcome_independent_and_skips_infrastructure(tmp_path):
    _write(tmp_path / "main" / "E02L_x" / "raw_results.jsonl", [
        {"rollout_fingerprint": "ok", "status": "COMPLETED"},
        {"rollout_fingerprint": "fail", "status": "PARTIAL"},
        {"rollout_fingerprint": "infra", "status": "TOOL_ERROR", "failure_class": "ROUTER_FAILURE"},
        {"rollout_fingerprint": "blocked", "status": "NOT_APPLICABLE"},
        {"rollout_fingerprint": "nested", "status": "COMPLETED", "reused_from": {"experiment": "E02L"}}])
    idx = ReuseIndex(tmp_path)
    assert idx.find("ok") and idx.find("fail")
    assert idx.find("infra") is None and idx.find("blocked") is None and idx.find("nested") is None
    _write(tmp_path / "main" / "E04L_x" / "raw_results.jsonl", [{"rollout_fingerprint": "late", "status": "COMPLETED"}])
    assert idx.find("late") is None and idx.refresh().find("late")


def test_run_job_reuse_copies_identity_and_replica(tmp_path):
    from openvlharness.parsec_vl.agentic.suite import Job, run_job
    from test_agentic_live_readiness import ctx as make_ctx

    c = make_ctx(tmp_path)
    c.run_dir.mkdir(parents=True)
    prior = {"experiment": "E02L", "rollout_key": "src", "rollout_fingerprint": None, "run_id": "run",
             "status": "PARTIAL", "dataset": "CountQA", "question_id": "q7", "replica": "B", "failure_class": None,
             "timing": {}, "cost": {}, "scheduling": {}}
    job = Job({"experiment": "E04L", "plan_id": "p", "method": "B3", "variant": "-", "execution_mode": "FIXED_PLAN_LIVE"},
              {"x": 1}, lambda: {"status": "COMPLETED"})
    prior["rollout_fingerprint"] = job.rollout_fingerprint
    _write(c.run_dir / "main" / "E02L_x" / "raw_results.jsonl", [prior])
    r, kind = run_job(c, "E04L", job, tmp_path, ReuseIndex(c.run_dir))
    assert kind == "reused" and r["status"] == "PARTIAL"
    assert (r["dataset"], r["question_id"], r["replica"]) == ("CountQA", "q7", "B")
    assert r["reused_from"]["experiment"] == "E02L"


# ------------------------------------------------------------------ §15 model calls
def test_model_call_preview_counts_answer_and_natural_calls():
    from openvlharness.parsec_vl.agentic.suite import Job, model_call_estimate

    jobs = [Job({"execution_mode": "FIXED_PLAN_LIVE", "method": "B7"}, {}, lambda: {}, est_model_calls=1),
            Job({"execution_mode": "FIXED_PLAN_LIVE", "method": "B3"}, {}, lambda: {}, est_model_calls=1),
            Job({"execution_mode": "LIVE", "method": "B1"}, {}, lambda: {})]
    m = model_call_estimate("E02L", jobs)
    assert m["final_answer_calls"] == 2 and m["natural_agent_rollouts"] == 1 and m["known_minimum"] == 3
    assert m["judge_calls"] == 0 and "unknown" in m["natural_agent_calls"]


def test_b1_usage_unavailable_is_none_not_zero():
    from openvlharness.parsec_vl.agentic.natural import single_agent_usage

    res = {"extra_records": {"trajectory": {"chat_history": [
        {"assistant": {"tool_calls": [{"name": "OCR"}, {"name": "Zoom"}]}}, {"assistant": {"tool_calls": []}},
        {"user": "x"}]}, "usage": {"total": {"completion_tokens": 50, "prompt_tokens": 900}}}}
    u = single_agent_usage(res)
    assert (u["tool_calls"], u["model_requests"], u["completion_tokens"], u["prompt_tokens"]) == (2, 2, 50, 900)
    empty = single_agent_usage({})
    assert empty["tool_calls"] is None and empty["completion_tokens"] is None


# ------------------------------------------------------------------ §16-17 ordering and audit
def test_e06_and_e02f_run_after_their_dependencies():
    from openvlharness.parsec_vl.agentic.runner import execution_order

    o = execution_order(["E01F", "E02L", "E01", "E01P", "E02F", "E06", "E02"], ["E02"])
    assert "E06" not in o["chain"] and "E06" not in o["offline"] and o["after_all"] == ["E06"]
    assert o["after_chain"] == ["E02F"] and "E01P" in o["chain"]


def test_e06_covers_every_population():
    from openvlharness.parsec_vl.agentic.suite import E06_POPULATIONS

    assert set(("E01", "E01P", "E01F", "E02L", "E03L", "E04L", "E08L", "E02", "E03", "E04", "E08")) <= set(E06_POPULATIONS)


def test_e06_activation_denominators(tmp_path):
    from openvlharness.parsec_vl.agentic.applicability_analysis import comprehensive

    mech = {"adapter_invoked": True, "dispatch_decision_changed": True}
    _write(tmp_path / "main" / "E02L_conditional_execution_live" / "raw_results.jsonl", [
        {**rec("B7", "p"), "execution_mode": "FIXED_PLAN_LIVE", "applicability": "EXACT_MODEL_SUPPORTED",
         "scheduling": {"mechanism": mech}},
        {**rec("B7", "q"), "execution_mode": "FIXED_PLAN_LIVE", "applicability": "UNSUPPORTED",
         "scheduling": {"mechanism": {}}},
        {**rec("B7", "r", status="NOT_APPLICABLE"), "execution_mode": "FIXED_PLAN_LIVE"}])
    c = comprehensive(tmp_path, ("E02L", "E13L"))
    row = c["rows"][0]
    assert row["attempted"] == 2 and row["meaningful_intervention_rate_all"] == 0.5
    assert row["meaningful_intervention_rate_supported"] == 1.0 and row["mathematical_applicability_rate"] == 0.5
    assert c["coverage"]["per_experiment"]["E02L"]["excluded"] == {"not_attempted:NOT_APPLICABLE": 1}
    assert c["coverage"]["experiments_missing"] == ["E13L"]


@pytest.mark.parametrize("audit,expected", [
    (None, "EXECUTION_FINISHED"), ({"passed": 3, "failed": 1, "warnings": 0}, "AUDIT_FAILED"),
    ({"passed": 3, "failed": 0, "warnings": 0}, "VERIFIED"), ({"passed": 3, "failed": 0, "warnings": 2},
                                                               "VERIFIED_WITH_WARNINGS")])
def test_audit_disposition(audit, expected):
    from openvlharness.parsec_vl.agentic.progress import audit_disposition

    assert audit_disposition(audit) == expected


def test_strict_audit_failure_propagates_exit_code(tmp_path, monkeypatch):
    from openvlharness.parsec_vl.agentic import audit as AUD
    from openvlharness.parsec_vl.agentic import commands

    run = tmp_path / "run"
    run.mkdir()
    (run / "resolved_config.yaml").write_text("mode: minor\n")
    monkeypatch.setattr(AUD, "audit_run", lambda r: {"passed": 1, "failed": 1, "warnings": 0, "experiments": {}})
    assert commands.audit_results(["--run-dir", str(run), "--strict"]) == 1
    prog = json.loads((run / "campaign_progress.json").read_text()) if (run / "campaign_progress.json").exists() else {}
    assert prog.get("disposition", "AUDIT_FAILED") == "AUDIT_FAILED"


# ------------------------------------------------------------------ §19-20 reanalysis provenance
def test_reanalysis_records_fingerprints_and_never_overwrites(tmp_path):
    from openvlharness.parsec_vl.agentic import reanalysis as RA

    parent = tmp_path / "run"
    (parent / "main").mkdir(parents=True)
    (parent / "main" / "a.txt").write_text("x")
    fps = RA.tree_fingerprints(parent)
    assert list(fps) == ["main/a.txt"] and len(RA.digest(fps)) == 64
    (tmp_path / "run-reanalysis-v1").mkdir()
    with pytest.raises(SystemExit):
        RA.reanalyse(parent, "v1")
    assert RA.tree_fingerprints(parent) == fps
    impl = RA.implementation_fingerprints()
    assert any(k.endswith("reanalysis.py") for k in impl)


def test_reanalysis_record_corrections_keep_original(tmp_path):
    from openvlharness.parsec_vl.agentic import reanalysis as RA

    d = tmp_path / "main" / "E04L_budget_tradeoff_live"
    src = {"experiment": "E02L", "rollout_key": "s", "dataset": "CountQA", "question_id": "q", "status": "COMPLETED"}
    reused = {"experiment": "E04L", "rollout_key": "t", "dataset": None, "question_id": None, "status": "COMPLETED",
              "reused_from": {"experiment": "E02L", "rollout_key": "s"}, "evidence_complete": False,
              "budget_respected": True, "deadline_met": True, "joint_success_answer": None}
    _write(tmp_path / "main" / "E02L_conditional_execution_live" / "raw_results.jsonl", [src])
    _write(d / "raw_results.jsonl", [reused])
    counts = RA.correct_records(tmp_path, {})
    assert counts["reuse_identity"] == 2 and counts["joint_success_answer_failed_execution"] == 1
    orig = json.loads((d / "raw_results.original.jsonl").read_text())
    new = json.loads((d / "raw_results.jsonl").read_text())
    assert orig == reused
    assert new["dataset"] == "CountQA" and new["joint_success_answer"] is False
    assert {c["id"] for c in new["correction"]} == {"reuse_identity", "joint_success_answer_failed_execution"}


# ------------------------------------------------------------------ §7 E05b scope
def test_e05b_agent_plan_claims_no_exact_value_outside_supported_scope(tmp_path):
    from openvlharness.parsec_vl.agentic.suite import _reference_run
    from test_agentic_live_readiness import ctx as make_ctx

    c = make_ctx(tmp_path)
    c.run_dir.mkdir(parents=True)
    inv = _inv()
    inv.category = "agent_generated"
    out = _reference_run(c, inv, ["B3", "B6R", "B7"])()
    ref = out["reference"]
    assert ref["applicability"]["class"] == "APPROXIMATE_MODEL_ONLY"
    assert ref["exact_value"] is None and ref["exact_status"] is None and ref["gap_B7_ms"] is None
    assert ref["model_optimum_value"] is not None and ref["model_optimum_status"].endswith("APPROXIMATE_MODEL_ONLY")
    assert ref["perfect_information_reference"]["definition"] and ref["certified_lower_bound"]["definition"]
    assert ref["budget"]["necessary_worst_case_mandatory"] <= ref["budget"]["sufficient_union"]
