"""B8 final correction regressions, with CPU-only executors and fixture tools."""

import copy
import time
from dataclasses import replace
from types import SimpleNamespace

import pytest

from openvlharness.parsec_vl.agentic import agent_plans, live_tools, monitor
from openvlharness.parsec_vl.agentic.commit_late import CommitLatePolicy, timed_problem
from openvlharness.parsec_vl.agentic.duration_profile import (
    Timing,
    frozen_profile,
    investigation_vectors,
    load_frozen_profile,
)
from openvlharness.parsec_vl.agentic.investigations import Action, Investigation, World
from openvlharness.parsec_vl.agentic.policies import BASELINES, Decision, View
from openvlharness.parsec_vl.agentic.replay import ReplaySettings, run
from openvlharness.parsec_vl.agentic.timed_reference import (
    constrained_reference,
    paired_operating_points,
)
from openvlharness.parsec_vl.agentic.world_complete import (
    NonanticipativityError,
    audit_prefixes,
    evaluate_worlds,
    prepare_common_policy,
)


@pytest.fixture
def case():
    p = Action("p", "Visual_Grounding_Tool", {}, probe=True, estimate=3, pool="g", expect="detections")
    k = Action("k", "Zoom_In_Tool", {}, guards=(("p", "ok"),), speculative_ok=True,
               estimate=4, pool="k", charge=3)
    m = Action("m", "OCR_Tool", {}, estimate=6, pool="z")
    plan = Investigation("probe", "grounding_counting", "control", "human_diagnostic", {}, "", [p, k, m],
                         [World("found", 1, {"p": "ok"}), World("absent", 2, {"p": "failed"})])
    settings = ReplaySettings({"g": 1, "k": 1, "z": 1}, 3, None, deadline=6.5, budget_cap=5)
    return plan, settings


def test_policy_identity_does_not_depend_on_clock_or_traversal(case, monkeypatch):
    from openvlharness.parsec_vl.research import capacity_budget

    plan, settings = case
    config = BASELINES["B8-NoWait"]
    identities = set()
    tick = 0

    def expensive_clock():
        nonlocal tick
        tick += 100  # Any deadline-based stopping impulse here would expire immediately.
        return tick

    monkeypatch.setattr(capacity_budget, "monotonic", expensive_clock)
    for _ in range(50):
        policy, _ = prepare_common_policy(plan, config, settings)
        identities.add(policy.initial_witness["identity"])
    assert len(identities) == 1
    durations = {"p": 3, "k": 4, "m": 6}
    forward = evaluate_worlds(plan, config, settings, durations=durations)
    reverse = evaluate_worlds(plan, config, settings, durations=durations, world_order=[1, 0])
    assert forward["common_policy_identity"] == reverse["common_policy_identity"] == identities.pop()
    assert forward["nonanticipativity"] == reverse["nonanticipativity"]
    assert [r["observable_trace"] for r in forward["worlds"]] == [r["observable_trace"] for r in reverse["worlds"]]


def test_prefix_audit_rejects_forged_timer_or_future_observation(case):
    plan, settings = case
    config = BASELINES["B8"]
    durations = {"p": 3, "k": 4, "m": 6}
    rows = {i: run(plan, config, settings, world=i, durations=durations, capture_observable=True) for i in (0, 1)}
    assert audit_prefixes(plan, rows)["status"] == "PASS"
    forged = copy.deepcopy(rows)
    forged[0]["observable_trace"][0]["wakeup"] = 0.01
    with pytest.raises(NonanticipativityError, match="anticipative decision"):
        audit_prefixes(plan, forged)
    forged = copy.deepcopy(rows)
    forged[0]["observable_trace"][0].update(outcomes={"p": "ok"}, support=[0])
    with pytest.raises(NonanticipativityError, match="before completion"):
        audit_prefixes(plan, forged)


@pytest.mark.parametrize("probe_finish,costs", [(1.5, (2, 5)), (2, (2, 5)), (3, (5, 5))])
def test_matched_early_commit_same_nominal_paid_sets_and_different_physical_opportunity(case, probe_finish, costs):
    plan, settings = case
    durations = {"p": probe_finish, "k": 4, "m": 6}
    late = run(plan, BASELINES["B8"], settings, world=1, durations=durations)
    early = run(plan, BASELINES["B8-EarlyCommit"], settings, world=1, durations=durations)
    contrast = early["scheduling"]["planning"]["early_commit"]
    assert contrast["late_witness"] == late["scheduling"]["initial_witness"]["identity"]
    assert contrast["shifts"] == [{"action": "k", "early_s": 0.0, "late_s": 2.0, "worlds": [0, 1]}]
    assert (late["cost"]["committed_credits"], early["cost"]["committed_credits"]) == costs
    assert late["budget_respected"] and early["budget_respected"]
    if probe_finish <= 2:
        receipt = late["scheduling"]
        assert receipt["initial_witness"]["expected_credits"] == 5
        assert receipt["conditioned_witness"]["expected_residual_credits"] == 0
        assert receipt["conditioned_witness"]["cancelled_insurance"] == 1


def test_unaffordable_fallback_does_not_dispatch(case, monkeypatch):
    plan, settings = case
    policy, _ = prepare_common_policy(plan, BASELINES["B8"], settings)
    monkeypatch.setattr(policy.fallback, "decide", lambda _: Decision([("k", True, "forged")], {}))
    view = View(0, plan, dict.fromkeys(("p", "k", "m"), "pending"), {}, {}, [0, 1], 6.5, 5, 4,
                settings.capacities, 3, {}, None, {a.id: a.estimate for a in plan.actions})
    decision = policy.decide(view)
    assert not decision.selected
    assert decision.trace["witness_status"] == "RESERVATION_EXCEEDS_REMAINING_BUDGET"
    assert decision.trace["recovery_state"]["committed"] == 4
    assert policy.counters["unsafe_fallback_refused"] == 1


def test_fractional_weights_refused_and_paired_reference_verifies_both_contracts(case):
    plan, settings = case
    resources = {"capacities": settings.capacities, "workers": settings.workers, "per_worker": None}
    durations = {a.id: a.estimate for a in plan.actions}
    fractional = replace(plan, worlds=[replace(plan.worlds[0], weight=0.5), plan.worlds[1]])
    with pytest.raises(ValueError, match="integer world weights"):
        timed_problem(fractional, durations, budget=5, **resources)
    points = paired_operating_points(plan, vectors={"nominal": durations, "conservative": durations},
                                    tight=5, moderate=5, **resources)
    assert points["OP1"]["deadline_s"] == 6.5
    assert points["OP2"]["deadline_s"] == 6.25
    event = points["OP2"]["paired_references"]["nominal"]["event"]
    assert event["dispatch"] == "LOCAL_COMPLETION_EVENT" and event["witness_verified"]
    assert constrained_reference(timed_problem(plan, durations, budget=5, **resources))["witness_verified"]


def test_slow_physical_compute_uses_original_investigation_clock(monkeypatch):
    action = Action("a", "Zoom_In_Tool", {}, estimate=0.015, pool="cpu")
    plan = Investigation("physical", "pilot", "control", "human_diagnostic", {}, "", [action],
                         [World("only", 1, {})])
    settings = ReplaySettings({"cpu": 1}, 1, None, deadline=0.03, budget_cap=1)
    real_initialize = CommitLatePolicy._initialize

    def slow(self, view):
        real_initialize(self, view)
        time.sleep(0.04)

    monkeypatch.setattr(CommitLatePolicy, "_initialize", slow)
    capability = SimpleNamespace(prepare=lambda *_: SimpleNamespace(args={}),
                                 run_backend=lambda *_: SimpleNamespace(ok=True, data={}))
    tools = SimpleNamespace(new_memory=lambda _: None, capabilities={"Zoom_In_Tool": capability})
    result = live_tools.run_live(plan, BASELINES["B8"], settings, tools=tools, images={})
    assert result["status"] == "COMPLETED"
    assert result["scheduling"]["witness_status"] == "COMPUTE_DELAY_INVALIDATED"
    assert result["deadline_met"] is False and result["budget_respected"]
    trace = result["timeline"][0]
    assert trace["credit_committed_s"] >= 0.04
    assert trace["backend_started_s"] <= trace["backend_responded_s"] <= trace["artifact_ready_s"] <= trace["observable_s"]


def test_cpu_protocol_verification_does_not_build_live_capabilities(monkeypatch):
    for key in ("SAM3_SERVER_URL", "OCR_SERVER_URL", "DEPTH_ESTIMATION_SERVER_URL", "MODEL_BASE_URL",
                "MODEL_API_KEY", "AUXILIARY_MODEL_BASE_URL", "AUXILIARY_MODEL_API_KEY"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setattr(agent_plans, "_SCHEMAS", None)

    def fail():
        pytest.fail("Static schema fingerprint attempted to construct a live deployment")

    monkeypatch.setattr(live_tools, "LiveTools", fail)
    assert agent_plans.prompt_identity() == "55085f8868b849d165d885f04579410c4167437bd11515e6d0aa190661b51e92"


def test_monitor_can_load_before_merged_progress_exists(tmp_path):
    assert monitor.load(tmp_path) == {}


def test_profile_hardware_identity_and_missing_crop_fallback(case):
    plan, _ = case
    hw = {"deployment": "gh200", "fingerprint": "fixture"}
    sample = Timing("a", "q", "gh200", "warm_fixed_plan", "Zoom_In_Tool", "original", 100, 1, 1)
    document = frozen_profile([sample, replace(sample, physical_id="b", seconds=2)], hardware=hw,
                              provenance={"calibration_sha256": "c", "training_sha256": "t"}, min_count=2)
    with pytest.raises(ValueError, match="hardware differs"):
        load_frozen_profile(document, {**hw, "fingerprint": "other"})
    profile = load_frozen_profile(document, hw)
    receipt = investigation_vectors(profile, plan, deployment="gh200", regime="warm_fixed_plan", pixels_by_alias={})
    assert receipt["status"] == "INSUFFICIENT_CALIBRATION" and receipt["missing"] == ["m", "p"]
    assert receipt["contexts"]["k"]["conservative_s"] == 2


def test_inventory_balances_real_pilot_cells_and_refuses_nonmatching_profile(case, tmp_path):
    import json

    from openvlharness.parsec_vl.agentic.b8_registry import (
        PRIMARY,
        balanced_order,
        build_inventory,
        read_inventory,
        shard_tasks,
        write_inventory,
    )
    from openvlharness.parsec_vl.agentic.investigations import FAMILIES

    plan, settings = case
    directory = tmp_path / "plans"
    directory.mkdir()
    entries, rows = [], []
    for ordinal, family in enumerate(FAMILIES):
        for position in range(2):
            inv = replace(plan, investigation_id=f"plan-{ordinal}-{position}", family=family,
                          source={"dataset": FAMILIES[family][position], "question_id": f"q{ordinal}-{position}"})
            file = f"{ordinal}-{position}.json"
            (directory / file).write_text(json.dumps(inv.to_dict()))
            entries.append({"file": file, "plan_id": inv.plan_id})
            point = {"budget": 5, "deadline_s": 6.5, "status": "JOINTLY_FEASIBLE",
                     "paired_references": {"nominal": {"timed": {"witness_verified": True}}}}
            rows.append({"plan": inv.plan_id, "paired_operating_points": {"OP1": point, "OP2": point}})
    (directory / "index.json").write_text(json.dumps({"split": "development", "plans": entries}))
    points = tmp_path / "operating_points.json"
    points.write_text(json.dumps(rows))
    (tmp_path / "manifest.json").write_text(json.dumps({"resources": {"capacities": settings.capacities,
                                                                    "workers": 3, "per_worker": None}}))
    inventory = build_inventory("physical-pilot", directory, points, replicas=3)
    assert inventory["planned_by_lane"] == {"gpu": 96}
    assert inventory["dispositions"] == {"MISSING_NATIVE_CALIBRATION": 96}
    bands = [shard_tasks(inventory, idx) for idx in range(3)]
    assert sorted(len(band) for band in bands) == [24, 36, 36]
    assert all(len({task["shard"] for task in inventory["tasks"] if task["plan_id"] == entry["plan_id"]}) == 1
               for entry in entries)
    assert all({balanced_order(row)[i] for row in range(6)} == set(PRIMARY) for i in range(6))
    saved = tmp_path / "inventory.json"
    write_inventory(saved, inventory)
    assert read_inventory(saved)["fingerprint"] == inventory["fingerprint"]
    first = directory / entries[0]["file"]
    first.write_text(first.read_text() + "\n")
    with pytest.raises(ValueError, match="input changed"):
        read_inventory(saved)


def test_strict_paired_endpoint_ties_and_mechanism_missingness():
    from openvlharness.parsec_vl.agentic.b8_endpoints import primary_endpoints

    rows = []
    for p in ("p1", "p2"):
        for point in ("OP1", "OP2"):
            for method, cost in (("B8", 0), ("B8-EarlyCommit", 2), ("B6R", 1), ("B7", 1)):
                joint = not (p == "p1" and point == "OP2" and method == "B8-EarlyCommit")
                rows.append({"plan_id": p, "operating_point": point, "method": method, "status": "COMPLETED",
                             "joint_success": joint, "evidence_complete": True, "deadline_met": joint,
                             "joint_success_answer": False, "budget_respected": True,
                             "cost": {"committed_credits": cost + 1},
                             "attribution": {"unnecessary_credits": cost}, "timing": {"evidence_ready_s": 1.0}})
    result = primary_endpoints(rows)["endpoints"]
    assert result["E1"]["wins"] == result["E3"]["wins"] == 2
    assert result["E2"]["eligible_plans"] == 2 and result["E2"]["missing_or_incomplete_plans"] == 0
    assert result["E2"]["wins"] == 2 and result["E2"]["joint_success_difference"] == 0.25
    assert result["E2"]["unconditional_expenditure"]["B8-EarlyCommit"]["n"] == 4
    assert result["E2"]["secondary_jointly_successful_plans"] == 1
    with pytest.raises(ValueError, match="Infrastructure|infrastructure"):
        primary_endpoints([{**rows[0], "failure_class": "SERVICE_UNAVAILABLE"}, *rows[1:]])
    assert result["E2"]["mean_unnecessary_credits_saved_both_points_successful"] == 2
    assert result["E1"]["holm_p"] >= result["E1"]["two_sided_exact_sign_p"]
    with pytest.raises(ValueError, match="Duplicate"):
        primary_endpoints(rows + [rows[0]])


def test_merge_checks_frozen_limits_and_keeps_prestage_clear(tmp_path, monkeypatch):
    import json

    from openvlharness.parsec_vl.agentic import result_schema
    from openvlharness.parsec_vl.agentic.b8_registry import PRIMARY, merge_physical

    monkeypatch.setattr(result_schema, "validate_record", lambda _: [])
    monkeypatch.setattr(result_schema, "scientific_terminal", lambda _: True)
    inventory = {"replicas": 1, "mode": "physical-pilot", "source": "frozen", "fingerprint": "fixed",
                 "profiles": {"duration": {"sha256": "same-profile"}}, "hardware": {"fingerprint": "fixture"},
                 "timing": {"commitment_margin_s": 0.1}, "analysis_rule": "fixture", "tasks": []}
    run = tmp_path / "pilot-shard-0"
    exp_dir = run / "main/E02L"
    exp_dir.mkdir(parents=True)
    (run / "audits").mkdir()
    (run / "audits/run_audit.json").write_text('{"failed":0}')
    (run / "source_identity.json").write_text('{"aggregate":"frozen"}')
    (run / "b8-worker.json").write_text(json.dumps({"node": "a", "job_id": "1", "hardware": "fixture",
        "inventory": "fixed", "source": "frozen", "state": "COMPLETED", "strict_audit": True,
        "services_verified": True, "shard": 0}))
    (run / "timing.json").write_text(json.dumps({"timeline": [{"credit_committed_s": 0, "submitted_s": 0.01,
        "backend_responded_s": 0.02, "artifact_ready_s": 0.03, "observable_s": 0.03, "resource_released_s": 0.03}],
        "decisions": [{"timer_wakeup_delay_s": 0.01}]}))
    rows = []
    for point in ("OP1", "OP2"):
        for method in PRIMARY:
            identity = f"{point}-{method}"
            inventory["tasks"].append({"lane": "gpu", "shard": 0, "point": point, "id": identity,
                                       "disposition": "READY", "plan_id": "plan", "method": method,
                                       "dataset": "CountQA", "budget": 5, "deadline_s": 6.5})
            rows.append({"b8_task": identity, "operating_point": point, "plan_id": "plan", "method": method,
                         "dataset": "CountQA", "budget_respected": True, "joint_success": True,
                         "evidence_complete": True, "deadline_met": True, "status": "COMPLETED",
                         "cost": {"committed_credits": 1, "calls": 1}, "limits": {"budget_cap": 5, "deadline_s": 6.5},
                         "attribution": {"unnecessary_credits": 0}, "timing": {"evidence_ready_s": 4.0,
                             "measurement_contract": "commitment_to_artifact_ready-v1"},
                         "scheduling": {"timed_mode": "VERIFIED_WAITING", "witness_status": "FEASIBLE_WITNESS"},
                         "trace_path": "timing.json"})
    target = exp_dir / "raw_results.jsonl"
    target.write_text("".join(json.dumps(row) + "\n" for row in rows[:-1]))
    with pytest.raises(RuntimeError, match="Missing 1 B8 tasks"):
        merge_physical(inventory, tmp_path, "pilot", tmp_path / "merge")
    assert not (tmp_path / "merge").exists()
    target.write_text("".join(json.dumps(row) + "\n" for row in rows))
    receipt = merge_physical(inventory, tmp_path, "pilot", tmp_path / "merge")
    assert receipt["status"] == "PASSED" and receipt["configurations"] == 12
    assert (tmp_path / "merge/paired_endpoints.json").is_file()


@pytest.mark.parametrize("method", ["B3", "VTO", "B8", "B8-EarlyCommit"])
def test_native_duration_profile_keeps_p50_and_shared_p90(case, tmp_path, monkeypatch, method):
    import json

    from PIL import Image

    from openvlharness.parsec_vl.agentic import run_identity, suite

    plan, settings = case
    plan = replace(plan, source={"dataset": "CountQA", "row_position": 0, "question_id": "q0"})
    hw = {"deployment": "gh200", "fingerprint": "fixture"}
    rows = [Timing(f"{a.id}-{i}", f"q{i}", "gh200", "warm_fixed_plan", a.tool, "original", 100, 1, value)
            for a in plan.actions for i, value in enumerate((1.0, 1.0, 1.0, 2.0))]
    document = frozen_profile(rows, hardware=hw, provenance={"training_sha256": "a", "calibration_sha256": "b"},
                              min_count=2)
    profile = tmp_path / "profile.json"
    profile.write_text(json.dumps(document))
    image = tmp_path / "input.png"
    Image.new("RGB", (10, 10)).save(image)
    ctx = SimpleNamespace(_live_tools=object(), duration_profile=profile, b8_inventory=tmp_path / "inventory.json",
                          config={"live": {"per_call_timeout_seconds": 1}}, services=dict,
                          deployment="gh200", duration_regime="warm_fixed_plan", per_task_timeout=None)
    monkeypatch.setattr(run_identity, "job_hardware", lambda: hw)
    monkeypatch.setattr(live_tools, "missing_tools", lambda *args: [])
    monkeypatch.setattr(live_tools, "example_images", lambda *args: ({"input_image_1": str(image)}, {}))
    monkeypatch.setattr(suite, "artifact_dir", lambda *args: tmp_path)
    monkeypatch.setattr(suite, "warm_up", lambda *args: None)

    def inspect(inv, config, native, **kw):
        assert native.extra["nominal_durations_s"] == dict.fromkeys(("p", "k", "m"), 1.0)
        assert native.extra["witness_durations_s"] == dict.fromkeys(("p", "k", "m"), 2.0)
        if method != "B3":
            policy, _ = prepare_common_policy(inv, config, native)
            assert policy.initialization["durations_s"] == native.extra["witness_durations_s"]
        return {"status": "COMPLETED", "evidence_complete": True}

    monkeypatch.setattr(live_tools, "run_live", inspect)
    result = suite.live_conditional(ctx, plan, BASELINES[method], settings, {})
    assert result["timing"]["duration_profile_context"]["provenance"]["fingerprint"] == document["fingerprint"]


def test_core_three_shards_accept_all_768_records_after_infrastructure_resume(case, tmp_path, monkeypatch):
    import json

    from openvlharness.parsec_vl.agentic import result_schema
    from openvlharness.parsec_vl.agentic.b8_registry import (
        build_inventory,
        check_pilot_release,
        merge_physical,
        physical_status,
        read_inventory,
        shard_tasks,
        worker_command,
        write_inventory,
    )
    from openvlharness.parsec_vl.agentic.checkpoints import (
        Checkpoint,
        atomic_write_json,
    )
    from openvlharness.parsec_vl.agentic.investigations import FAMILIES
    from openvlharness.parsec_vl.agentic.run_identity import file_sha256

    plan, settings = case
    plans = tmp_path / "plans"
    plans.mkdir()
    entries, identities, pairs = [], [], []
    hardware = {"fingerprint": "fixture", "deployment": "gh200"}
    profile_file = tmp_path / "duration.json"
    sample = Timing("a", "q", "gh200", "warm_fixed_plan", "Zoom_In_Tool", "original", 100, 1, 1)
    profile = frozen_profile([sample, replace(sample, physical_id="b", seconds=2)], hardware=hardware,
                             provenance={"training_sha256": "a", "calibration_sha256": "b"}, min_count=2)
    assert load_frozen_profile(profile, hardware).min_count == 2
    atomic_write_json(profile_file, profile)
    e0 = tmp_path / "e0.json"
    atomic_write_json(e0, {"hardware": hardware, "pilot": False})
    for family, names in FAMILIES.items():
        for dataset in names:
            for i in range(8):
                q = f"{dataset}-{i}"
                identity = {"dataset": dataset, "question_id": q, "investigation_id": q}
                inv = replace(plan, investigation_id=q, family=family, source=identity)
                name = f"{q}.json"
                atomic_write_json(plans / name, inv.to_dict())
                entries.append({"file": name, "plan_id": inv.plan_id})
                identities.append(identity)
                verified = {"witness_verified": True}
                point = {"budget": 5, "deadline_s": 6.5, "status": "JOINTLY_FEASIBLE",
                         "physical_references": {"nominal": verified, "conservative": verified},
                         "paired_references": {kind: {"timed": verified} for kind in ("nominal", "conservative")}}
                pairs.append({"plan": inv.plan_id, "paired_operating_points": {"OP1": point, "OP2": point}})
    atomic_write_json(plans / "index.json", {"plans": entries, "split": "test"})
    population = tmp_path / "population.json"
    atomic_write_json(population, identities)
    receipt = tmp_path / "population_receipt.json"
    atomic_write_json(receipt, {"protocol": "b8-population-selection-v1", "population_sha256": file_sha256(population)})
    point_path = tmp_path / "operating_points.json"
    atomic_write_json(point_path, pairs)
    timing = {"compute_allowance_s": 0.05, "commitment_margin_s": 0.05}
    atomic_write_json(tmp_path / "manifest.json", {"resources": {"capacities": settings.capacities, "workers": 3,
        "per_worker": None}, "hardware": hardware, "duration_profile_sha256": file_sha256(profile_file),
        "plan_index_sha256": file_sha256(plans / "index.json"), "timing": timing})
    inventory = build_inventory("core", plans, point_path, replicas=3, duration_profile=profile_file,
                                estimates_profile=e0, population_receipt=receipt, compute_allowance_s=0.05,
                                timing_margin_s=0.05)
    assert inventory["planned_by_lane"] == {"gpu": 768, "cpu": 1536}
    assert inventory["dispositions"] == {"READY": 2304}
    path = tmp_path / "inventory.json"
    write_inventory(path, inventory)
    inventory = read_inventory(path)
    with pytest.raises(RuntimeError, match="compatible|bound"):
        check_pilot_release({"status": "PASSED"}, inventory, hardware["fingerprint"])
    monkeypatch.setattr(result_schema, "validate_record", lambda _: [])
    for shard in range(3):
        args = worker_command(inventory, path, shard, "core", "gh200", python="fixture",
                              entrypoint="fixture.py", resume=bool(shard))
        assert args[args.index("--duration-profile")+1] == str(profile_file)
        assert ("--resume" in args) == bool(shard)
        run = tmp_path / f"core-shard-{shard}"
        directory = run / "main" / "E02L"
        cp = Checkpoint(directory, inventory["fingerprint"], resume=False, identity={})
        tasks = shard_tasks(inventory, shard)
        first = tasks[0]["id"]
        cp.record({"rollout_key": first, "b8_task": first, "status": "TOOL_ERROR",
                   "failure_class": "SERVICE_UNAVAILABLE"})
        cp = Checkpoint(directory, inventory["fingerprint"], resume=True, identity={})
        assert not cp.completed(first)
        for task in tasks:
            identity = task["id"]
            success = task["method"] != "B8-EarlyCommit"
            cp.record({"rollout_key": identity, "b8_task": identity, "operating_point": task["point"],
                       "plan_id": task["plan_id"], "method": task["method"], "dataset": task["dataset"],
                       "status": "COMPLETED" if success else "TOOL_ERROR", "budget_respected": True,
                       "joint_success": success, "evidence_complete": success, "deadline_met": success,
                       "cost": {"committed_credits": 1, "calls": 1}, "limits": {"budget_cap": 5, "deadline_s": 6.5},
                       "attribution": {"unnecessary_credits": 0}, "timing": {"evidence_ready_s": 4,
                           "measurement_contract": "commitment_to_artifact_ready-v1"},
                       "scheduling": {"timed_mode": "VERIFIED_WAITING", "witness_status": "FEASIBLE_WITNESS"},
                       "trace_path": "trace.json"})
        assert Checkpoint(directory, inventory["fingerprint"], resume=True, identity={}).completed(first)
        atomic_write_json(run / "trace.json", {"timeline": [{"credit_committed_s": 0, "submitted_s": 0.01,
            "backend_responded_s": 0.02, "artifact_ready_s": 0.03, "observable_s": 0.03,
            "resource_released_s": 0.03}], "decisions": [{"timer_wakeup_delay_s": 0.01}]})
        atomic_write_json(run / "source_identity.json", {"aggregate": inventory["source"]})
        atomic_write_json(run / "audits/run_audit.json", {"failed": 0})
        atomic_write_json(run / "b8-worker.json", {"node": f"node-{shard}", "job_id": f"job-{shard}",
            "hardware": hardware["fingerprint"], "inventory": inventory["fingerprint"], "source": inventory["source"],
            "state": "COMPLETED", "strict_audit": True, "services_verified": True, "shard": shard})
    assert physical_status(inventory, tmp_path, "core")["state"] == "AWAITING_STRICT_MERGE"
    dest = tmp_path / "merged"
    result = merge_physical(inventory, tmp_path, "core", dest)
    assert result["configurations"] == 768 and result["infrastructure_attempts"] == {"SERVICE_UNAVAILABLE": 3}
    assert json.loads((dest / "paired_endpoints.json").read_text())["endpoints"]["E2"]["wins"] == 64
    assert (dest / "physical_tables.json").is_file()
