"""Refinement after the independent review (2026-12-06): factorial baselines (B6R/B6D/B6DR), refined
nondegenerate workloads and strata, structural budget/deadline anchors, frozen agent plans (E1P-F),
final-answer generation from legal evidence, mechanism attribution, replay fidelity and statistics."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

import pytest

from openvlharness.parsec_vl.agentic import agent_plans as AP
from openvlharness.parsec_vl.agentic import answering as ANS
from openvlharness.parsec_vl.agentic import statistics as STAT
from openvlharness.parsec_vl.agentic import workloads as W
from openvlharness.parsec_vl.agentic.fidelity import metrics as fidelity_metrics
from openvlharness.parsec_vl.agentic.investigations import Action, Investigation, World, generate
from openvlharness.parsec_vl.agentic.mechanism import divergence, outcome_attribution
from openvlharness.parsec_vl.agentic.policies import ABLATIONS, BASELINES, FACTORIAL
from openvlharness.parsec_vl.agentic.replay import ReplaySettings, run
from openvlharness.parsec_vl.agentic.suite import (conditional_job, jobs_E01F, jobs_E04, plan, selection_population,
                                                   contention_population)

from test_agentic_live_readiness import CAPS, DOWN, EST, EX, UP, ctx  # noqa: E402  (rootdir-relative)

LEVELS = {"TIGHT": {"fraction": 0.0, "multiplier": 1.05}, "MODERATE": {"fraction": 0.5},
          "LOOSE": {"fraction": 1.0, "multiplier": 1.25}}


def diff(a: str, b: str) -> dict:
    x, y = asdict(BASELINES[a]), asdict(BASELINES[b])
    return {k: (x[k], y[k]) for k in x if x[k] != y[k] and k not in ("method", "label", "variant")}


# ------------------------------------------------------------------ factorial definitions
def test_b6r_differs_from_b6_only_through_reservation():
    assert diff("B6", "B6R") == {"budget_reservation": (False, True)}


def test_b6d_differs_from_b6_only_through_declared_deductions():
    assert set(diff("B6", "B6D")) == {"priority", "deductions", "forced_acquisitions", "infeasibility_detection"}
    assert BASELINES["B6D"].budget_reservation is False and BASELINES["B6D"].information_priority is False


def test_factorial_factors_are_independently_controlled():
    assert diff("B6D", "B6DR") == {"budget_reservation": (False, True)}
    assert set(diff("B6R", "B6DR")) == set(diff("B6", "B6D"))
    assert FACTORIAL == {("off", "off"): "B6", ("off", "on"): "B6R", ("on", "off"): "B6D", ("on", "on"): "B6DR"}
    # B7 is not the clean full cell: it adds information priority (compared separately with B6DR).
    assert diff("B6DR", "B7") == {"information_priority": (False, True)}


def test_original_b7_preserved():
    assert {k: v for k, v in asdict(BASELINES["B7"]).items() if k not in ("label",)} == {
        "method": "B7", "variant": "-", "serial": False, "speculation": "greedy", "priority": "latest_start",
        "information_priority": True, "deductions": True, "engine_level": "E", "forced_acquisitions": True,
        "infeasibility_detection": True, "budget_reservation": True, "latency_weight": 1.0, "cost_weight": 0.25}
    assert asdict(ABLATIONS["A0"][0]) | {"variant": "-", "label": ""} == asdict(BASELINES["B7"]) | {"label": ""}


def starvation_witness() -> Investigation:
    """Development budget-starvation witness (cf. v2-fixture-tight-2): greedy speculation on the likely
    recovery route exhausts the budget the observation-bound route needs in the other outcome."""
    G, O, Z = "Visual_Grounding_Tool", "OCR_Tool", "Zoom_In_Tool"
    acts = [Action("p", G, {"image_id": "input_image_1", "query": "sign"}, (), "worker_1", True, (), False, 1.0, 1,
                   "gpu_sam3", "detections"),
            Action("z", Z, {"image_id": "input_image_1", "coords": "$p.boxes_normalized.0"}, ("p",), "worker_1", False,
                   (("p", "ok"),), False, 0.1, 1, "cpu_local", "image"),
            Action("s", O, {"image_id": "input_image_1"}, (), "worker_2", False, (("p", "failed"),), True, 1.0, 2,
                   "gpu_ocr", "text")]
    return Investigation("starvation-witness", "diagnostic", "conditional_branch", "human_diagnostic", {}, "q", acts,
                         [World("not_found", 3, {"p": "failed"}), World("found", 1, {"p": "ok"})])


def test_b6r_prevents_known_budget_starvation():
    inv = starvation_witness()
    cap = inv.mandatory_charge_worst()                  # TIGHT = 3 (p + s)
    s = ReplaySettings(CAPS, 4, 2, budget_cap=cap)
    est = {a.id: a.estimate for a in inv.actions}
    b6 = run(inv, BASELINES["B6"], s, world=1, durations=est)
    b6r = run(inv, BASELINES["B6R"], s, world=1, durations=est)
    assert b6["status"] == "BUDGET_EXHAUSTED" and b6r["status"] == "COMPLETED"
    assert b6r["scheduling"]["reservation"]["blocked_speculations"] >= 1
    att = outcome_attribution(inv, {**b6, "cost": b6["cost"]}, b6["timeline"], b6["decisions"])
    assert att["failure_class"] == "STARVATION" and att["starved_actions"] == ["z"]
    assert att["unnecessary_credits"] == 2
    # in the other outcome reservation costs nothing: both complete
    assert run(inv, BASELINES["B6R"], s, world=0, durations=est)["status"] == "COMPLETED"
    # an initially infeasible budget is not starvation
    s2 = ReplaySettings(CAPS, 4, 2, budget_cap=1)
    r = run(inv, BASELINES["B6"], s2, world=0, durations=est)
    assert outcome_attribution(inv, r, r["timeline"], r["decisions"])["failure_class"] == "INITIALLY_INFEASIBLE"


def test_decision_trace_has_reason_codes_and_reservation():
    inv = starvation_witness()
    s = ReplaySettings(CAPS, 4, 2, budget_cap=3)
    r = run(inv, BASELINES["B6R"], s, world=1, durations={a.id: a.estimate for a in inv.actions})
    first = r["decisions"][0]
    assert "RESERVATION_BLOCK" in first["reason_codes"] and "READY_ACTION" in first["reason_codes"]
    assert first["required_future_reservation"] is not None and first["priority_order"]
    assert all("code" in x for x in first["selected"])


# ------------------------------------------------------------------ workloads and anchors
def test_world_requiring_every_action_is_budget_insensitive():
    inv = generate("grounding_counting", "binding_budget", 0, EX, EST, "t")
    a = W.budget_anchors(inv)
    assert a["mandatory_worst"] == a["union"] and not a["budget_sensitive"] and a["distinct_replay_levels"] == 1


def test_sbud_plans_have_distinct_tight_and_loose_anchors():
    for fam in ("inspection_ocr", "grounding_counting", "spatial_depth", "multi_image"):
        inv = W.generate_refined(fam, "conditional_branch:balanced", 0, EX, EST, "t")
        a = W.budget_anchors(inv)
        assert a["tight"] < a["loose"] and a["budget_sensitive"] and a["distinct_replay_levels"] >= 3
        # no declared outcome requires both routes
        reqs = [inv.required(w) for w in inv.worlds]
        assert all(len(r) < len(inv.actions) for r in reqs)


def test_refined_physical_population_meets_structural_quotas():
    rows = []
    for fam in ("inspection_ocr", "grounding_counting", "spatial_depth", "multi_image"):
        for case, st in enumerate(W.REFINED_SCHEDULE[:W.PHYSICAL_CASES]):
            inv = W.generate_refined(fam, st, case, EX, EST, "t")
            rows.append(W.describe(inv, capacities=CAPS, workers=4, per_worker=2, deadline_levels=LEVELS, seconds=10,
                                   with_clairvoyant=False))
    q = W.quota_report(rows, {"S-BUD": 12, "S-SPEC": 8, "S-WAIT": 8, "S-PAR": 4})
    assert not q["shortfalls"], q


def test_duplicate_integer_budget_conditions_are_reused(tmp_path):
    c = ctx(tmp_path)
    c.config["samples"]["E04"] = {"investigations": 2}
    jobs = jobs_E04(c)
    by_plan: dict = {}
    for j in jobs:
        if j.key.get("population_category") == "infeasible_budget_control":
            continue
        by_plan.setdefault((j.key["plan_id"], j.key["method"]), {})[j.key["budget_level"]] = j.rollout_fingerprint
    for levels in by_plan.values():
        caps = {lv: fp for lv, fp in levels.items()}
        assert len(set(caps.values())) <= len(caps)
    planned = plan(c, "E04")
    assert planned["identical_within_plan"] > 0      # coinciding levels execute once


def test_deadline_conditions_are_classified():
    inv = W.generate_refined("inspection_ocr", "conditional_branch:balanced", 0, EX, EST, "t")
    from openvlharness.parsec_vl.agentic.investigations import reference_times

    refs = reference_times(inv, capacities=CAPS, workers=4, per_worker=2, seconds=10)
    d = W.deadline_anchors(inv, refs, {**LEVELS, "BELOW": {"fraction": 0.0, "multiplier": 0.5}})
    assert d["levels"]["BELOW"]["classification"] == "CERTIFIED_INFEASIBLE"
    assert d["levels"]["TIGHT"]["classification"] == "CERTIFIED_FEASIBLE_MODEL"
    flat = generate("inspection_ocr", "no_improvement_possible", 0, EX, EST, "t")
    r2 = reference_times(flat, capacities=CAPS, workers=4, per_worker=2, seconds=10)
    assert W.deadline_anchors(flat, r2, LEVELS)["timing_insensitive"]
    assert W.deadline_anchors(inv, refs, LEVELS)["levels_ordered"]


def test_strata_are_outcome_independent():
    inv = W.generate_refined("spatial_depth", "conditional_branch:contended", 6, EX, EST, "t")
    d = W.describe(inv, capacities=CAPS, workers=4, per_worker=2, deadline_levels=LEVELS, seconds=10)
    assert "S-CONT" in d["strata"]["members"] and "S-BUD" in d["strata"]["members"]
    assert d["strata"]["S-SPEC"]["basis"] in ("exact", "heuristic", "unknown")


# ------------------------------------------------------------------ future information
def test_future_information_does_not_leak_into_initial_decision():
    inv = W.generate_refined("inspection_ocr", "conditional_branch:balanced", 0, EX, EST, "t")
    s = ReplaySettings(CAPS, 4, 2, budget_cap=W.budget_anchors(inv)["tight"])
    est = {a.id: a.estimate for a in inv.actions}
    a, b = (run(inv, BASELINES["B7"], s, world=w, durations=est) for w in (0, 1))

    def strip(d):
        return {k: v for k, v in d.items() if k not in ("scheduler_seconds", "deductions")}
    assert strip(a["decisions"][0]) == strip(b["decisions"][0])
    assert a["decisions"][0]["observations"] == {}
    p_finish = next(e["finish"] for e in a["timeline"] if e["action"] == "p")
    assert all(not d["observations"] or d["t"] >= p_finish - 1e-9 for d in a["decisions"])


# ------------------------------------------------------------------ frozen agent plans (E1P-F)
PLAN = {"actions": [{"id": "g", "tool": "Visual_Grounding_Tool", "arguments": {"image_id": "input_image_1",
                                                                                  "query": "sign"}},
                    {"id": "z", "tool": "Zoom_In_Tool", "arguments": {"image_id": "input_image_1",
                                                                     "coords": "$g.boxes_normalized.0"},
                     "depends_on": ["g"]},
                    {"id": "o", "tool": "OCR_Tool", "arguments": {"image_id": "$z.image"}, "depends_on": ["z"],
                     "expect": "text"}],
        "alternatives": [{"actions": [{"id": "f", "tool": "OCR_Tool", "arguments": {"image_id": "input_image_1"}}]}]}


def fake_generation(cands):
    out = {}
    kinds = [("ok", PLAN), ("malformed", None), ("invalid", {"actions": [{"id": "x", "tool": "Teleport_Tool",
                                                                          "arguments": {}}]}),
             ("single", {"actions": [{"id": "o", "tool": "OCR_Tool", "arguments": {"image_id": "input_image_1"}}]})]
    for c, (kind, plan_) in zip(cands, kinds * 4):
        g = {"candidate_id": c["candidate_id"], "attempts": 1, "generation_seconds": 1.5, "usage": {"total_tokens": 9},
             "parsed_plan": plan_, "raw_sha256": "x"}
        if plan_ is None:
            g.update(disposition="MALFORMED", reason="no Execute_Action_Plan call")
        out[c["candidate_id"]] = g
    return out


def build_frozen(tmp_path, monkeypatch) -> Path:
    cands = [{"candidate_id": f"inspection-{k:02d}", "family": "inspection", "dataset": "VStarBench", "order": k,
              "question_id": str(k), "row_position": k, "image_count": 1, "dataset_revision": "r"} for k in range(4)]
    manifest = {"candidates": cands, "manifest_fingerprint": "m", "split": "development"}
    out = tmp_path / "plans"
    out.mkdir()
    (out / "candidates.json").write_text(json.dumps(manifest))
    gens = fake_generation(cands)
    monkeypatch.setattr(AP, "generate_one", lambda cand, d: gens[cand["candidate_id"]])
    monkeypatch.setattr(AP.ds, "public_example", lambda *a, **k: ([], {"public_question": "What does the sign say?"}))
    AP.build(out, cap=4, split="development", estimates=EST, estimates_source="t", estimates_fingerprint=None)
    return out


def test_invalid_plans_remain_in_candidate_inventory(tmp_path, monkeypatch):
    out = build_frozen(tmp_path, monkeypatch)
    inv = json.loads((out / "inventory.json").read_text())
    disp = sorted(r["disposition"] for r in inv["candidates"])
    assert disp == ["ELIGIBLE", "INVALID", "MALFORMED", "TOO_FEW_ACTIONS"]
    assert len(json.loads((out / "index.json").read_text())["plans"]) == 1
    with pytest.raises(SystemExit):     # never regenerated in place
        AP.build(out, cap=4, split="development", estimates=EST, estimates_source="t", estimates_fingerprint=None)


def test_frozen_plans_are_identical_across_arms(tmp_path, monkeypatch):
    out = build_frozen(tmp_path, monkeypatch)
    c = ctx(tmp_path, split="development")
    c.config["agent_plans_dir"] = str(out)
    c.estimates_meta = {"source": "frozen_profile"}
    c._estimates = (EST, "t")
    jobs = jobs_E01F(c)
    assert {j.key["method"] for j in jobs} == set(c.config["methods"]["E01F"])
    assert len({j.fp["plan"] for j in jobs}) == 1 and len({j.fp["agent_plan_manifest"] for j in jobs}) == 1
    plan_file = next((out / "plans").glob("*.json"))
    plan_file.write_text(plan_file.read_text().replace("sign", "SIGN"))
    with pytest.raises(SystemExit):     # a frozen plan cannot change silently
        AP.load(out)


def test_ground_truth_absent_from_planner_inputs(tmp_path, monkeypatch):
    from openvlharness.parsec_vl.agentic import datasets as ds

    items, meta = ds.public_example("CountQA", 0, tmp_path)
    answer = str(ds.metadata_frame("CountQA").iloc[0]["answer"])
    msgs = AP.planner_messages(items)
    text = json.dumps([m["content"] if isinstance(m["content"], str) else
                       [p.get("text") for p in m["content"] if p.get("type") == "text"] for m in msgs])
    assert answer not in meta["public_question"] and f" {answer} " not in text
    assert not any(w in AP.PLANNER_PROMPT.lower() for w in ("scheduler", "ground truth", "answer is", "b7", "b6"))
    calls = []
    monkeypatch.setattr(ds, "metadata_frame", lambda *a, **k: calls.append(a) or (_ for _ in ()).throw(AssertionError))
    monkeypatch.setattr(ANS, "chat", lambda *a, **k: {"message": {"tool_calls": [{"function": {
        "name": "Execute_Action_Plan", "arguments": json.dumps(PLAN)}}]}, "usage": {}, "seconds": 0.1,
        "finish_reason": "stop", "model": "m"})
    g = AP.generate_one({"candidate_id": "c", "dataset": "CountQA", "row_position": 0}, tmp_path)
    assert g["parsed_plan"] == PLAN and not calls


# ------------------------------------------------------------------ answers
def test_answer_generation_sees_only_legal_adopted_evidence():
    inv = W.generate_refined("inspection_ocr", "conditional_branch:balanced", 0, EX, EST, "t")
    status = {a.id: "done" for a in inv.actions}
    spec = {"za": True, "ra": True, "zb": True, "rb": False}
    legal = ANS.legal_evidence(inv, status, spec, adopted=set(), outcomes={"p": "ok"})
    assert legal == ["p", "z", "v"]                  # unrealized branch and unadopted speculation excluded
    legal2 = ANS.legal_evidence(inv, status, spec, adopted={"za", "ra"}, outcomes={"p": "failed"})
    assert legal2 == ["p", "za", "ra", "rb"]
    status["v"] = "pending"
    assert "v" not in ANS.legal_evidence(inv, status, spec, set(), {"p": "ok"})


def test_answer_prompt_has_no_method_identity():
    low = ANS.ANSWER_PROMPT.lower()
    assert not any(w in low for w in ("scheduler", "b7", "b6", "parsec", "ablation", "ground truth"))
    assert ANS.ANSWER_DECODING["temperature"] == 0.0


def test_replay_records_are_not_scored_as_physical_answers(tmp_path):
    c = ctx(tmp_path)
    inv = W.generate_refined("inspection_ocr", "conditional_branch:balanced", 0, EX, EST, "t")
    rec = conditional_job(c, "E02", inv, "B7").run()
    assert rec.get("final_answer") is None and rec.get("correct") is None
    assert "replay cannot predict" in rec["answer_policy"]
    assert "_evidence" not in rec and rec["strata"]["members"]


def test_actual_answer_scoring_reproduces():
    from openvlharness.parsec_vl.agentic import datasets as ds

    gt = str(ds.metadata_frame("CountQA").iloc[0]["answer"])
    a, b = ANS.score("CountQA", 0, gt), ANS.score("CountQA", 0, gt)
    assert a == b and a["correct"] is True
    assert ANS.score("CountQA", 0, "no idea")["correct"] is False


def test_answer_fields_keep_evidence_and_correctness_distinct():
    rec = {"evidence_complete": False, "budget_respected": True, "deadline_met": True,
           "timing": {"evidence_ready_s": None, "drain_s": 3.0}}
    out = ANS.answer_fields(rec, {"answer": "4", "seconds": 1.0}, {"correct": True, "score": 1.0})
    assert out["partial_evidence_correct"] and out["joint_success_answer"] is False
    assert out["timing_answer"]["answer_ready_s"] == 4.0


# ------------------------------------------------------------------ dispositions and divergence
def test_failed_and_timed_out_runs_keep_dispositions():
    inv = starvation_witness()
    for status, cls in (("TIMEOUT", "TIMEOUT"), ("TOOL_ERROR", "TOOL_FAILURE"), ("INVALID_PLAN", "INVALID_PLAN")):
        att = outcome_attribution(inv, {"status": status, "evidence_complete": False, "realized_world": "found",
                                        "cost": {"budget_cap": 3}}, [], [])
        assert att["failure_class"] == cls and not att["starvation"]


def test_dispatch_divergence_distinguishes_levels():
    a = {"dispatch": {"sequence": [["p", "s"], ["z"]]}, "joint_success": True, "timing": {"evidence_ready_s": 2},
         "scheduling": {"mechanism": {"adapter_invoked": True, "dispatch_decision_changed": True}}}
    b = {"dispatch": {"sequence": [["p"], ["z"]]}, "joint_success": True, "timing": {"evidence_ready_s": 2}}
    d = divergence(a, b)
    assert d["physical_dispatch_changed"] and d["first_divergence"]["position"] == 1 and not d["outcome_differs"]


# ------------------------------------------------------------------ statistics
def recs(method, values, budgets=("TIGHT", "MODERATE")):
    out = []
    for i, v in enumerate(values):
        for b in budgets:
            out.append({"method": method, "variant": "-", "plan_id": f"p{i}", "budget_level": b, "status": "COMPLETED",
                        "joint_success": v, "joint_success_answer": v, "evidence_complete": True,
                        "timing": {"evidence_ready_s": 1.0 + i}})
    return out


def test_resampling_uses_plan_level_units():
    rows = recs("B7", [True, True, False]) + recs("B6R", [False, True, False])
    res = STAT.paired(rows, "B7", "B6R", "joint_success", resamples=200)
    assert res["groups"] == 3 and res["matched"] == 6
    m = STAT.mcnemar_exact(rows, "B7", "B6R")
    assert m["units_with_multiple_conditions"] == 3       # McNemar refuses nested conditions
    single = recs("B7", [True] * 6, ("TIGHT",)) + recs("B6R", [False] * 6, ("TIGHT",))
    m2 = STAT.mcnemar_exact(single, "B7", "B6R")
    assert m2["treatment_only"] == 6 and abs(m2["p_value"] - 2 / 64) < 1e-12


def test_holm_and_failure_aware_latency():
    h = STAT.holm({"P1": 0.01, "P2": 0.04, "P3": None})
    assert h["adjusted"] == {"P1": 0.02, "P2": 0.04} and h["undefined"] == ["P3"]
    a = recs("B7", [True, True], ("TIGHT",))
    b = recs("B6R", [True, True], ("TIGHT",))
    b[0] = {**b[0], "evidence_complete": False, "status": "BUDGET_EXHAUSTED"}
    res = STAT.failure_aware_paired(a + b, "B7", "B6R", resamples=100)
    assert res["completion"]["control"] == {"completed": 1, "attempted": 2}
    assert res["median_diff"] in (float("-inf"), 0.0) or res["median_diff"] <= 0


def test_factorial_effects_on_plan_units():
    rows = []
    for m, v in (("B6", 0), ("B6R", 1), ("B6D", 0), ("B6DR", 1)):
        rows += [{**r, "joint_success": bool(v)} for r in recs(m, [True, True, True], ("TIGHT",))]
    f = STAT.factorial_effects(rows, "joint_success", resamples=200)
    assert f["units"] == 3 and f["effects"]["reservation"]["mean"] == 1.0
    assert f["effects"]["deductions"]["mean"] == 0.0 and f["effects"]["interaction"]["mean"] == 0.0


def test_replay_fidelity_handles_ties_and_undefined():
    def pair(m, phys, pred, ok=True):
        return {"method": m, "config": ("p", "TIGHT"), "physical": {"evidence_ready_s": phys, "joint_success": ok},
                "replay": {"prospective": {"median_s": pred, "p10_s": None if pred is None else pred - 1,
                                           "p90_s": None if pred is None else pred + 1, "joint_success_rate": 1.0},
                           "retrospective": None}}
    m = fidelity_metrics([pair("B7", 2.0, 2.0), pair("B6R", 2.0, 2.0), pair("B6", None, 1.0)])
    assert m["sign_ties"] == 1 and m["sign_agreement"] is None
    assert m["prospective"]["undefined"] == 1 and m["retrospective"]["undefined"] == 3
    assert m["prospective"]["cohen_kappa"] is None and m["prospective"]["kappa_note"]


# ------------------------------------------------------------------ resources, fail-fast, progress, resume
def test_shared_physical_capacities_are_respected():
    inv = W.generate_refined("grounding_counting", "conditional_branch:contended", 6, EX, EST, "t")
    for m in ("B3", "B5", "B6", "B6R", "B7"):
        r = run(inv, BASELINES[m], ReplaySettings(CAPS, 4, 2), world=1, durations={a.id: a.estimate for a in inv.actions})
        assert r["resources"]["capacity_violations"] == 0 and r["scheduling"]["invalid_dispatch_prevented"] == 0


def test_master_runner_fails_fast_without_model_for_answer_experiments(tmp_path):
    from openvlharness.parsec_vl.agentic.runner import campaign_requirements

    c = ctx(tmp_path, services=DOWN)
    req = campaign_requirements(c, ["E02L"])
    assert any("model endpoint" in m for m in req["missing"]) and any("tool services" in m for m in req["missing"])


def test_refined_plans_are_deterministic_for_resume(tmp_path):
    c1, c2 = ctx(tmp_path / "a"), ctx(tmp_path / "b")
    k1 = [j.rollout_key for j in plan(c1, "E02")["jobs"]]
    k2 = [j.rollout_key for j in plan(c2, "E02")["jobs"]]
    assert k1 == k2 and len(k1) == len(set(k1))
    pop = selection_population(ctx(tmp_path / "c"), 8)
    assert [i.investigation_id.split("-")[1] for i in pop] == ["00"] * 4 + ["01"] * 4
    assert all("contended" in i.investigation_id for i in contention_population(ctx(tmp_path / "d"), 4))


def test_progress_reports_stages_and_answers(tmp_path):
    from openvlharness.parsec_vl.agentic import progress as P
    from openvlharness.parsec_vl.agentic.display import render_lines

    P._STATE.clear()
    P._STATE.update({"title": "t", "run_id": "r", "experiments": {}, "replicas": {}})
    P.set_stage("E01F plan generation", 3, 12, {"eligible": 2})
    lines = render_lines(P.snapshot())
    assert any("E01F plan generation" in ln and "3/12" in ln and "eligible 2" in ln for ln in lines)
    P._STATE.clear()


def test_eligible_target_keeps_frozen_order_and_stage2_pins_files(tmp_path, monkeypatch):
    from openvlharness.parsec_vl.agentic import freeze as FZ

    out = build_frozen(tmp_path, monkeypatch)
    all_invs, _ = AP.load(out)
    capped, _ = AP.load(out, target_per_family=0)
    assert len(all_invs) == 1 and capped == []          # first-N per family, never outcome-selected
    pinned = FZ.agent_plan_manifest(str(out))
    assert set(pinned["plan_files_sha256"]) == {"inspection-00"}
    plan_file = next((out / "plans").glob("*.json"))
    plan_file.write_text(plan_file.read_text().replace("sign", "SIGN"))
    with pytest.raises(SystemExit):     # the stage-2 pin hashes the files themselves
        FZ.agent_plan_manifest(str(out))


def test_contention_decision_uses_declared_threshold():
    from openvlharness.parsec_vl.agentic import diagnostics as D

    assert D.SLOWDOWN_THRESHOLD == 1.30 and set(D.GPU_TOOLS) == {"Visual_Grounding_Tool", "OCR_Tool",
                                                                 "Depth_Estimation_Tool"}


def test_agent_plan_binding_implies_dependency_like_plan_interface():
    plan = {"actions": [{"id": "g1", "tool": "Visual_Grounding_Tool", "arguments": {"image_id": "input_image_1",
                                                                                    "query": "sign"}},
                        {"id": "z1", "tool": "Zoom_In_Tool", "arguments": {"image_id": "input_image_1",
                                                                           "coords": "$g1.box"}}],
            "alternatives": [{"actions": [{"id": "o", "tool": "OCR_Tool", "arguments": {"image_id": "input_image_1"}}]}]}
    inv = AP.convert(plan, investigation_id="t", estimates=EST, p_ok=0.8, source={}, question="q")
    z = inv.by_id()["z1"]
    assert "g1" in z.depends_on and inv.extra["inferred_dependencies"] == [{"action": "z1", "depends_on": "g1"}]


def test_planner_sees_tool_schemas_and_gate_rejects_unsupported_arguments():
    assert AP.PLANNER_PROTOCOL_VERSION == 2
    names = [sc["function"]["name"] for sc in AP.tool_schemas()]
    assert names == list(AP.PLANNER_TOOLS)
    bad = {"actions": [{"id": "g", "tool": "Visual_Grounding_Tool", "arguments": {"description": "dog"}},
                       {"id": "z", "tool": "Zoom_In_Tool", "arguments": {"image_id": "input_image_1",
                                                                         "coords": "$g.boxes_normalized.0"}}],
           "alternatives": [{"actions": [{"id": "o", "tool": "OCR_Tool", "arguments": {"image_id": "input_image_1"}}]}]}
    cand = {"candidate_id": "inspection-00", "dataset": "VStarBench", "question_id": "0", "row_position": 0,
            "image_count": 1, "question": "q"}
    v = AP.classify(cand, {"parsed_plan": bad}, EST, "t")
    assert v["disposition"] == "NOT_PHYSICALLY_EXECUTABLE" and "description" in v["reason"]


def test_infeasible_control_records_are_kept_out_of_main_tables():
    from openvlharness.parsec_vl.agentic import refined_reporting as RR

    assert RR._control({"population_kind": "infeasible_budget_control", "population_category": "controlled"})
    assert RR._control({"budget_level": "INFEASIBLE_CONTROL"})
    assert not RR._control({"population_kind": "controlled", "population_category": "controlled", "budget_level": "TIGHT"})


def test_failed_attempt_exhaustion_is_not_starvation():
    from openvlharness.parsec_vl.agentic.investigations import Action, Investigation, World
    from openvlharness.parsec_vl.agentic.mechanism import outcome_attribution

    acts = [Action("p", "Visual_Grounding_Tool", {"image_id": "input_image_1", "query": "x"}, (), "worker_1", True, (),
                   False, 1.0, 1, "gpu_sam3", "detections"),
            Action("k", "OCR_Tool", {"image_id": "input_image_1"}, (), "worker_1", False, (), False, 1.0, 1, "gpu_ocr",
                   "text")]
    inv = Investigation("t", "f", "s", "controlled_benchmark_grounded", {}, "q", acts, [World("w", 1, {"p": "ok"})])
    rec = {"realized_world": "w", "cost": {"budget_cap": 2}, "status": "PARTIAL", "evidence_complete": False}
    timeline = [{"action": "p", "charge": 1}, {"action": "k", "charge": 1, "failed": True}]
    decisions = [{"reason_codes": ["HARD_BUDGET_BLOCK"], "required_blocked_by_budget": ["k"]}]
    a = outcome_attribution(inv, rec, timeline, decisions)
    assert a["failure_class"] == "TOOL_FAILURE" and not a["starvation"]


def test_variable_image_datasets_use_true_counts():
    from openvlharness.parsec_vl.agentic import datasets as ds

    if not (ds.CACHE / "image_counts_ERQA.json").is_file():
        pytest.skip("ERQA image counts not cached on this machine")
    assert ds.image_count("ERQA", {"index": 315}) == 1
