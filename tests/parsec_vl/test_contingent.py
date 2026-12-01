"""Shared-ledger dispatch races, finite observations and actor-local adoption."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event

from openvlharness.multi_agent.budget import BudgetManager
from openvlharness.parsec_vl.dag import Task
from openvlharness.parsec_vl.research.continuation_fixture import extended, fixture_specs
from openvlharness.parsec_vl.resources import BudgetAdapter
from openvlharness.parsec_vl.scheduler import Scheduler


def test_simultaneous_optional_reservations_cannot_double_spend_global_slack():
    ledger = BudgetManager({"tool_calls": 3}, {"a": {"tool_calls": 2}, "b": {"tool_calls": 2}})
    operations = {"must_a": ("a", 1), "must_b": ("b", 1), "left": ("a", 1), "right": ("b", 1)}
    ledger.begin_tool_contract("plan", operations, {0: frozenset({"must_a", "must_b"})}, frozenset(operations))
    gate = Barrier(2)

    def race(actor, key):
        gate.wait(timeout=2)
        return ledger.reserve(actor, "tool_calls", contract_token="plan", operation=key)

    with ThreadPoolExecutor(max_workers=2) as threads:
        a, b = threads.submit(race, "a", "left"), threads.submit(race, "b", "right")
        assert {a.result().reason, b.result().reason} == {None, "contingent_budget"}
    for actor, key in (("a", "must_a"), ("b", "must_b")):
        assert ledger.reserve(actor, "tool_calls", contract_token="plan", operation=key).granted
        assert ledger.settle_tool_operation("plan", key)
    assert ledger.snapshot()["global"]["tool_calls"]["used"] == 3


def test_other_actor_charges_cannot_consume_protected_actor_allowance():
    ledger = BudgetManager({"tool_calls": 10}, {"a": {"tool_calls": 2}, "b": {"tool_calls": 2}})
    operations = {"probe": ("a", 1), "obligation": ("a", 1), "future_b": ("b", 1)}
    support = {0: frozenset({"probe", "obligation"}), 1: frozenset({"probe", "future_b"})}
    assert ledger.begin_tool_contract("plan", operations, support, frozenset(operations))
    assert ledger.reserve("a", "tool_calls").reason == "contingent_budget"
    assert ledger.reserve("b", "tool_calls").granted
    assert ledger.reserve("a", "tool_calls", contract_token="plan", operation="probe").granted
    assert ledger.settle_tool_operation("plan", "probe")
    ledger.update_tool_contract("plan", frozenset({1}), frozenset({"probe", "future_b"}))
    assert ledger.reserve("a", "tool_calls", contract_token="plan", operation="obligation").reason == "stale_tool_operation"
    assert ledger.reserve("a", "tool_calls").granted
    ledger.end_tool_contract("plan")


def test_reserved_work_revalidates_on_start_and_is_refunded(monkeypatch):
    ledger = BudgetManager({"tool_calls": 2}, {})
    called, reserved = Event(), Event()
    operation = Task("t", "tool", body=lambda _: called.set(), agent_id="a",
                     metadata={"tool_contract": "plan", "tool_operation": "opt"})
    with Scheduler(workers=1, budget=BudgetAdapter(ledger)) as scheduler:
        launch = scheduler._launch
        buffered = []

        def defer(items):
            if items:
                buffered.extend(items)
                reserved.set()

        monkeypatch.setattr(scheduler, "_launch", defer)
        assert ledger.begin_tool_contract("plan", {"opt": ("a", 1), "req": ("a", 1)},
                                          {0: frozenset({"opt"}), 1: frozenset({"req"})},
                                          frozenset({"opt", "req"}))
        scheduler.submit([operation])
        assert reserved.wait(timeout=2)
        ledger.update_tool_contract("plan", frozenset({1}), frozenset({"req"}))
        launch(buffered)
        assert scheduler.wait(["t"], timeout=2)
        ledger.end_tool_contract("plan")
    assert operation.failure_reason == "stale_tool_operation"
    assert not called.is_set()
    assert ledger.snapshot()["counters"]["released"] == {"tool_calls": 1}
    assert ledger.snapshot()["global"]["tool_calls"]["used"] == 0


def test_started_failure_stays_charged():
    ledger = BudgetManager({"tool_calls": 2}, {})
    assert ledger.begin_tool_contract("plan", {"need": ("a", 1)}, {0: frozenset({"need"})}, frozenset({"need"}))

    def failed(_):
        raise ValueError("backend failed after dispatch")

    with Scheduler(workers=1, budget=BudgetAdapter(ledger)) as scheduler:
        task = Task("t", "tool", failed, agent_id="a", metadata={"tool_contract": "plan", "tool_operation": "need"})
        scheduler.submit([task])
        assert scheduler.wait(["t"], timeout=2)
    assert "backend failed" in task.failure_reason
    assert ledger.reserve("a", "tool_calls", contract_token="plan", operation="need").reason == "duplicate_tool_operation"
    ledger.end_tool_contract("plan")
    assert ledger.snapshot()["global"]["tool_calls"]["used"] == 1


def test_production_adopts_actor_local_crop_and_resolves_dependent_binding(tmp_path):
    spec = next(row for row in fixture_specs() if row["name"] == "v2-fixture-artifact-2")
    row = extended(tmp_path, spec, "lookahead")
    assert row["status"] == "completed"
    assert row["observations"] == {"early": "failed", "late": "ok"}
    assert row["bound_text"] == {"left_actor": {}, "right_actor": {"right_read": "EXIT 42"}}
    assert not any(ref.startswith("tool_generated") for ref in row["actor_registries"]["left_actor"])
    # The grounding probe publishes one marked image, followed by one adopted crop.
    assert len([ref for ref in row["actor_registries"]["right_actor"] if ref.startswith("tool_generated")]) == 2
    assert len([task for task in row["tasks"] if task["metadata"]["action_id"] == "right"]) == 1
    request = next(event["payload"] for event in row["actor_events"]
                   if event["event"] == "TOOL_CALL_REQUESTED" and event["payload"].get("action_id") == "right_read")
    assert request["arguments"]["image_id"].startswith("tool_generated")


def test_category_b_production_budget_starvation_and_recovery(tmp_path):
    spec = next(row for row in fixture_specs() if row["name"] == "v2-fixture-tight-2")
    legacy = extended(tmp_path / "legacy", spec, "legacy")
    protected = extended(tmp_path / "protected", spec, "lookahead")
    assert legacy["status"] == "right: budget_denied:global_limit"
    assert protected["status"] == "completed"
    assert protected["evidence"] == {"left_actor": ["early"], "right_actor": ["late", "right"]}
