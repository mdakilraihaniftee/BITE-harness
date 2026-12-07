"""Scheduling integration, ablations, budgets/resources and causality of the agentic experiments."""

from __future__ import annotations

import copy
from dataclasses import replace

import pytest

from openvlharness.parsec_vl.agentic.investigations import (FAMILIES, FAMILY_SCHEDULE, PlanInvalid, applicability,
                                                            diagnostic_witness, from_agent_plan, generate,
                                                            reference_times, to_capacity_problem, validate)
from openvlharness.parsec_vl.agentic.phase4_adapter import Phase4Adapter
from openvlharness.parsec_vl.agentic.policies import ABLATIONS, BASELINES, policy_for
from openvlharness.parsec_vl.agentic.reference import (RestrictedEnumerationRefused, best_lower, exact_optimum,
                                                       lower_bound)
from openvlharness.parsec_vl.agentic.replay import ReplaySettings, actual_durations, realized_world, run

EST = {"Visual_Grounding_Tool": 0.93, "OCR_Tool": 0.23, "Depth_Estimation_Tool": 0.34, "Zoom_In_Tool": 0.064,
       "Camera_Trajectory_Tool": 0.34}
CAPS = {"gpu_sam3": 1, "gpu_ocr": 1, "gpu_depth": 1, "cpu_local": 2}
EX = {"question": "How many apples are on the table?", "image_count": 2, "dataset": "CountQA", "question_id": "1",
      "row_position": 0}


def inv_of(structure, family="grounding_counting"):
    return generate(family, structure, 0, EX, EST, "test priors")


def settings(inv, *, deadline_level=None, budget=None, **kw):
    refs = reference_times(inv, capacities=CAPS, workers=4, per_worker=2, seconds=10)
    deadline = None
    if deadline_level == "TIGHT":
        deadline = refs["T_opt"] * 1.05
    elif deadline_level == "MODERATE":
        deadline = refs["T_opt"] + 0.5 * (refs["T_wait"] - refs["T_opt"])
    return ReplaySettings(CAPS, 4, 2, deadline=deadline, budget_cap=budget, **kw)


def est(inv):
    return {a.id: a.estimate for a in inv.actions}


# ------------------------------------------------------------------ workload generation
@pytest.mark.parametrize("family", list(FAMILIES))
@pytest.mark.parametrize("structure", FAMILY_SCHEDULE)
def test_every_declared_template_is_valid_and_exactly_solvable(family, structure):
    inv = generate(family, structure, 0, EX, EST, "test")
    validate(inv)
    assert applicability(inv)["class"] in ("EXACT_MODEL_SUPPORTED", "FINITE_CAPACITY_NECESSARY_BOUNDS_SUPPORTED")
    ref = exact_optimum(to_capacity_problem(inv, capacities=CAPS, workers=4, per_worker=2), {"objective": "robust"},
                        seconds=10)
    assert ref["status"] == "OPTIMAL" and ref["exact"]


def test_invalid_plan_is_rejected_before_dispatch():
    inv = inv_of("useful_speculation")
    bad = copy.copy(inv)
    bad.actions = inv.actions[:-1] + [replace(inv.actions[-1], depends_on=("missing",))]
    with pytest.raises(PlanInvalid):
        validate(bad)
    r = run(bad, BASELINES["B7"], settings(inv), world=0, durations=est(inv))
    assert r["status"] == "INVALID_PLAN"


def test_agent_generated_plan_is_approximate_scope():
    plan = {"goal": "o", "actions": [{"id": "o", "tool": "OCR_Tool", "arguments": {"image_id": "input_image_1"}}],
            "alternatives": [{"actions": [{"id": "z", "tool": "Zoom_In_Tool",
                                           "arguments": {"image_id": "input_image_1", "coords": [0, 0, 500, 500]}},
                                          {"id": "o2", "tool": "OCR_Tool", "arguments": {"image_id": "$z.image"},
                                           "depends_on": ["z"]}]}]}
    inv = from_agent_plan(plan, investigation_id="agent-1", estimates=EST)
    assert applicability(inv)["class"] == "APPROXIMATE_MODEL_ONLY"


# ------------------------------------------------------------------ exact reference regression
def test_restricted_action_enumeration_is_refused():
    inv = inv_of("useful_speculation")
    problem = to_capacity_problem(inv, capacities=CAPS, workers=4, per_worker=2)
    with pytest.raises(RestrictedEnumerationRefused):
        exact_optimum(problem, {"objective": "robust"}, actions="required")
    assert exact_optimum(problem, {"objective": "robust"}, actions="auto")["status"] == "OPTIMAL"


def test_certified_lower_bound_never_exceeds_exact_optimum():
    for structure in ("resource_delayed_observation:shared_blocking", "binding_budget", "independent_parallel"):
        inv = inv_of(structure)
        problem = to_capacity_problem(inv, capacities=CAPS, workers=4, per_worker=2)
        opt = exact_optimum(problem, {"objective": "robust"})["value"]
        lb = best_lower(lower_bound(problem, mode="robust")["raw"])
        assert lb is not None and lb <= opt


# ------------------------------------------------------------------ Phase-4 mechanism
def test_capacity_conditioned_forcing_activates_at_tight_deadline_and_not_at_level_B():
    inv = inv_of("resource_delayed_observation:shared_blocking")
    s = settings(inv, deadline_level="TIGHT")
    status = {a.id: "pending" for a in inv.actions}
    kw = dict(t=0.0, deadline=s.deadline, status=status, started={}, support=[0, 1], committed=0, budget_cap=None,
              estimates=est(inv))
    full = Phase4Adapter(inv, capacities=CAPS, workers=4, per_worker=2, level="E").analyze(**kw)
    norm = Phase4Adapter(inv, capacities=CAPS, workers=4, per_worker=2, level="B").analyze(**kw)
    assert "k" in full["forced"] and "k" not in norm["forced"]
    # Level E launches the found-world OCR (k) at time 0, before the delayed observation; level B (A4)
    # derives the same acquisition only one epoch later, once the mandatory chain's first step completes.
    # Under these deterministic estimates both still meet the deadline (decision timing differs, outcome not);
    # the budget-aware greedy baseline without deductions misses it in the "found" world.
    found = next(i for i, w in enumerate(inv.worlds) if w.name == "found")
    r = run(inv, BASELINES["B7"], s, world=found, durations=est(inv))
    a4 = run(inv, ABLATIONS["A4"][0], s, world=found, durations=est(inv))
    b6 = run(inv, BASELINES["B6"], s, world=found, durations=est(inv))
    start = lambda res, aid: next(e["start"] for e in res["timeline"] if e["action"] == aid)  # noqa: E731
    assert r["scheduling"]["activated"] and start(r, "k") == 0.0
    assert start(a4, "k") > 0.0
    assert r["deadline_met"] and not b6["deadline_met"]


def test_no_forcing_without_deadline_pressure():
    inv = inv_of("resource_delayed_observation:shared_blocking")
    r = run(inv, BASELINES["B7"], settings(inv), world=0, durations=est(inv))
    assert r["scheduling"]["forced_dispatched"] == 0


def test_no_future_information_leakage():
    """Decisions before the observation completes are identical in every realized world."""
    inv = inv_of("useful_speculation")
    s = settings(inv, deadline_level="MODERATE", budget=inv.total_charge())
    d = actual_durations(inv, 3)
    runs = [run(inv, BASELINES["B7"], s, world=w, durations=d) for w in range(len(inv.worlds))]
    probe_finish = min(e["finish"] for e in runs[0]["timeline"] if e["probe"])
    early = [[(e["action"], e["start"], e["speculative"]) for e in r["timeline"] if e["start"] < probe_finish]
             for r in runs]
    assert all(x == early[0] for x in early)


def test_unsupported_model_falls_back_without_crashing():
    inv = inv_of("useful_speculation")
    cfg = replace(BASELINES["B7"], engine_level="Z")   # adapter cannot run -> fallback epochs
    r = run(inv, cfg, settings(inv, deadline_level="TIGHT"), world=0, durations=est(inv))
    assert r["status"] == "COMPLETED"


# ------------------------------------------------------------------ ablations change execution
def test_serial_ablation_dispatches_one_action_at_a_time():
    inv = inv_of("independent_parallel")
    r = run(inv, ABLATIONS["A1"][0], settings(inv), world=0, durations=est(inv))
    starts = sorted((e["start"], e["finish"]) for e in r["timeline"])
    assert all(b[0] >= a[1] - 1e-9 for a, b in zip(starts, starts[1:]))


def test_speculation_disabled_never_speculates():
    inv = inv_of("useful_speculation")
    r = run(inv, ABLATIONS["A2"][0], settings(inv, deadline_level="TIGHT"), world=1, durations=est(inv))
    assert r["cost"]["speculative_calls"] == 0


def test_joint_objective_ablation_ignores_cost():
    assert ABLATIONS["A5"][0].cost_weight == 0.0 and BASELINES["B7"].cost_weight > 0


def test_every_ablation_changes_a_behavioural_field_or_is_not_applicable():
    from openvlharness.parsec_vl.agentic.suite import behaviour

    base = behaviour(ABLATIONS["A0"][0])
    for vid, (cfg, _) in ABLATIONS.items():
        if vid == "A0":
            continue
        assert cfg is None or behaviour(cfg) != base, vid
    assert ABLATIONS["A8"][0] is None


# ------------------------------------------------------------------ budgets and resources
def test_charges_once_per_attempt_and_failed_attempts_stay_charged():
    inv = inv_of("independent_parallel")
    s = settings(inv, fail_first_attempt=frozenset({"a"}))
    r = run(inv, BASELINES["B3"], s, world=0, durations=est(inv))
    assert r["cost"]["committed_credits"] == sum(e["charge"] for e in r["timeline"])
    assert r["cost"]["failed_credits"] == 1 and r["cost"]["retry_credits"] == 1
    assert r["status"] == "COMPLETED"


def test_global_budget_cap_is_never_exceeded():
    inv = inv_of("binding_budget")
    cap = inv.mandatory_charge_worst()
    for cfg in (BASELINES["B5"], BASELINES["B7"], ABLATIONS["A9"][0]):
        for w in range(len(inv.worlds)):
            r = run(inv, cfg, settings(inv, budget=cap, deadline_level="TIGHT"), world=w, durations=est(inv))
            assert r["cost"]["committed_credits"] <= cap
            assert r["budget_respected"]


def test_reservation_protects_mandatory_work_under_tight_budget():
    inv = inv_of("binding_budget")
    cap = inv.mandatory_charge_worst()
    absent = next(i for i, w in enumerate(inv.worlds) if w.name == "absent")
    r = run(inv, BASELINES["B7"], settings(inv, budget=cap, deadline_level="TIGHT"), world=absent, durations=est(inv))
    assert r["status"] == "COMPLETED"


def test_pool_and_per_worker_capacity_respected():
    inv = inv_of("shared_resource_competition")
    for cfg in (BASELINES["B3"], BASELINES["B5"], BASELINES["B7"]):
        r = run(inv, cfg, ReplaySettings(CAPS, 2, 1), world=1, durations=est(inv))
        assert r["resources"]["capacity_violations"] == 0
        tl = r["timeline"]
        for e in tl:
            overlap = [x for x in tl if x["start"] < e["finish"] - 1e-9 and x["finish"] > e["start"] + 1e-9]
            assert len(overlap) <= 2
            assert sum(1 for x in overlap if x["worker"] == e["worker"]) <= 1


def test_guarded_work_waits_for_observation_unless_speculative():
    inv = inv_of("observation_dependent")
    r = run(inv, BASELINES["B7"], settings(inv), world=0, durations=est(inv))
    p_fin = next(e["finish"] for e in r["timeline"] if e["action"] == "p")
    for e in r["timeline"]:
        if e["guards"] and not e["speculative"]:
            assert e["start"] >= p_fin - 1e-9


def test_adversarial_world_and_realized_world_are_deterministic():
    inv = inv_of("harmful_speculation")
    assert realized_world(inv, 5) == realized_world(inv, 5)
    assert inv.worlds[realized_world(inv, 0, adversarial=True)].weight == min(w.weight for w in inv.worlds)
    assert actual_durations(inv, 1) == actual_durations(inv, 1)


def test_diagnostic_witness_activates_b7():
    inv = diagnostic_witness(EST, "test")
    r = run(inv, BASELINES["B7"], ReplaySettings(CAPS, 2, 2, deadline=1.0), world=1, durations=est(inv))
    assert r["scheduling"]["adapter_calls"] > 0


# ------------------------------------------------------------------ natural B7 integration hook
def test_phase4_plan_executor_is_installed_only_inside_context_and_refines_choice():
    from openvlharness.parsec_vl import BudgetAdapter, Scheduler, controller
    from openvlharness.parsec_vl.agentic.natural import phase4_plan_executor
    from openvlharness.parsec_vl.controller import PlanningConfig, SyntheticRuntime
    from openvlharness.parsec_vl.montecarlo import OutcomeModel
    from openvlharness.parsec_vl.plans import ActionPlan, Branch, PlanAction

    original = controller.PlanExecutor
    model = OutcomeModel(durations={"OCR_Tool": ("fixed", 0.23), "Visual_Grounding_Tool": ("fixed", 0.93),
                                    "Zoom_In_Tool": ("fixed", 0.064)},
                         p_ok={"OCR_Tool": 0.5, "Visual_Grounding_Tool": 0.95, "Zoom_In_Tool": 1.0}, source="declared")
    pools = {"OCR_Tool": "ocr", "Visual_Grounding_Tool": "gpu", "Zoom_In_Tool": "cpu"}
    plan = ActionPlan("p", "w1", "fixture", [
        Branch("p.primary", "primary", [PlanAction("ocr", "OCR_Tool", {"image_id": "input_image_1"}, (), "text")],
               "ocr", "fixture"),
        Branch("p.alt1", "alt1", [PlanAction("z", "Zoom_In_Tool", {"image_id": "input_image_1",
                                                                  "coords": [0, 0, 500, 500]}),
                                  PlanAction("o2", "OCR_Tool", {"image_id": "$z.image"}, ("z",), "text")],
               "o2", "fixture")])
    with phase4_plan_executor():
        cls = controller.PlanExecutor
        assert cls is not original and cls.__name__ == "Phase4PlanExecutor"
        ledger = BudgetAdapter.with_limit(20)
        sched = Scheduler(policy="e2", workers=4, capacities={"ocr": 1, "gpu": 1, "cpu": 4}, budget=ledger)
        ex = cls(sched, SyntheticRuntime({"ocr": (0.23, False), "z": (0.064, True), "o2": (0.23, True)}, pools, model),
                 PlanningConfig.for_mode("e5", plan_selection=False), agent_id="w1", model=model, budget=ledger.manager)
        ex.execute(plan)
        ex.settle()
        sched.shutdown()
        record = ex._decision["speculation"]["phase4"]
        assert record["status"] in ("NO_CONTRADICTION", "INFEASIBLE"), record   # never a silent fallback
    assert controller.PlanExecutor is original
