"""Information closure (Track A §69): affordability of declared rows is not completion.

Counterexample: budget 1; world A needs a, world B needs b, each cost 1; the
observation q (cost 1) is the only way to distinguish the worlds. If q is
omitted from both obligation rows each row looks affordable, yet no robust
execution exists. The abstract model and the production executor must place q
in every row (or reject the declaration); the raw ledger is an affordability
primitive and is documented as such.
"""

from types import SimpleNamespace

import pytest

from openvlharness.multi_agent.budget import BudgetManager
from openvlharness.parsec_vl import contingent
from openvlharness.parsec_vl.contingent import ConditionalAction, ConditionalWorld
from openvlharness.parsec_vl.plans import PlanAction, PlanLimits
from openvlharness.parsec_vl.research.independent import exhaustive
from openvlharness.parsec_vl.research.reference import (
    FAIL,
    Instance,
    Operation,
    Reference,
    Scenario,
)


def _abstract(budget):
    ops = (Operation("q", must_succeed=False),
           Operation("a", when=((0, "ok"),), speculative=True),
           Operation("b", when=((0, FAIL),), speculative=True))
    return Instance("closure", "closure", ops, (
        Scenario(1, (5, 5, 5), ("ok", "ok", "ok")),
        Scenario(1, (5, 5, 5), (FAIL, "ok", "ok")),
    ), (1,), 3, budget, (budget,), cost_weight=1)


def test_abstract_rows_always_contain_the_observation():
    ref = Reference(_abstract(1))
    assert ref.required == ((0, 1), (0, 2))


def test_abstract_counterexample_is_infeasible_and_independently_confirmed():
    instance = _abstract(1)
    ref = Reference(instance)
    assert not ref.viable_budget(ref.initial(), ())
    assert ref.solve().status == "INFEASIBLE"
    assert exhaustive(instance) is None
    # With the observation charged the budget of two suffices.
    assert Reference(_abstract(2)).solve().status == "EXACT"
    assert exhaustive(_abstract(2)) is not None


def test_raw_ledger_is_affordability_only_for_malformed_rows():
    ledger = BudgetManager({"tool_calls": 1}, {})
    operations = {"q": ("a", 1), "a": ("a", 1), "b": ("a", 1)}
    # Rows that omit q individually fit; the ledger cannot know q is needed.
    assert ledger.begin_tool_contract("bad", operations, {0: frozenset({"a"}), 1: frozenset({"b"})},
                                      frozenset(operations))
    ledger.end_tool_contract("bad")
    # Rows with the observation are rejected at registration.
    assert not ledger.begin_tool_contract("good", operations, {0: frozenset({"q", "a"}), 1: frozenset({"q", "b"})},
                                          frozenset(operations))


def _runtime():
    images = SimpleNamespace(registry={"img": object()}, alias_to_ref={})
    return SimpleNamespace(memory=SimpleNamespace(state=SimpleNamespace(images=images)),
                           agent=SimpleNamespace(capabilities={}))


def _validate(actions, worlds, monkeypatch):
    monkeypatch.setattr(contingent, "validate_plan", lambda *args, **kwargs: None)
    return contingent._validate(actions, worlds, {"x": _runtime()}, "token", PlanLimits())


def test_production_rows_include_every_probe(monkeypatch):
    q = ConditionalAction("x", PlanAction("q", "OCR_Tool", {"image": "img"}, expect="text"), 1.0, probe=True)
    a = ConditionalAction("x", PlanAction("a", "OCR_Tool", {"image": "img"}), 1.0, guards=(("q", "ok"),), speculate=True)
    b = ConditionalAction("x", PlanAction("b", "OCR_Tool", {"image": "img"}), 1.0, guards=(("q", "failed"),), speculate=True)
    worlds = [ConditionalWorld(1, {"q": "ok"}), ConditionalWorld(1, {"q": "failed"})]
    _, _, required = _validate([q, a, b], worlds, monkeypatch)
    assert required == {0: frozenset({"q", "a"}), 1: frozenset({"q", "b"})}
    ledger = BudgetManager({"tool_calls": 1}, {})
    operations = {key: ("x", 1) for key in ("q", "a", "b")}
    assert not ledger.begin_tool_contract("t", operations, required, frozenset(operations))


@pytest.mark.parametrize("bad", ["guard_on_non_probe", "guarded_probe", "missing_outcome", "open_dependency"])
def test_production_rejects_information_or_dependency_gaps(monkeypatch, bad):
    q = ConditionalAction("x", PlanAction("q", "OCR_Tool", {"image": "img"}, expect="text"), 1.0, probe=True)
    a = ConditionalAction("x", PlanAction("a", "OCR_Tool", {"image": "img"}), 1.0, guards=(("q", "ok"),), speculate=True)
    worlds = [ConditionalWorld(1, {"q": "ok"}), ConditionalWorld(1, {"q": "failed"})]
    actions = [q, a]
    if bad == "guard_on_non_probe":
        plain = ConditionalAction("x", PlanAction("p", "OCR_Tool", {"image": "img"}), 1.0)
        actions = [q, plain, ConditionalAction("x", PlanAction("c", "OCR_Tool", {"image": "img"}), 1.0,
                                               guards=(("p", "ok"),), speculate=True)]
    elif bad == "guarded_probe":
        actions = [q, ConditionalAction("x", PlanAction("r", "OCR_Tool", {"image": "img"}, expect="text"), 1.0,
                                        guards=(("q", "ok"),), probe=True)]
    elif bad == "missing_outcome":
        worlds = [ConditionalWorld(1, {})]
    else:
        # An unguarded required step that depends on a guarded optional step.
        actions = [q, a, ConditionalAction("x", PlanAction("d", "OCR_Tool", {"image": "img"}, depends_on=("a",)), 1.0)]
    with pytest.raises(ValueError):
        _validate(actions, worlds, monkeypatch)


def test_abstract_model_rejects_open_dependency_and_waits_only_with_work_in_flight():
    with pytest.raises(ValueError):
        Instance("open", "closure", (Operation("q", must_succeed=False),
                                     Operation("a", when=((0, "ok"),), speculative=True),
                                     Operation("d", dependencies=(1,))),
                 (Scenario(1, (1, 1, 1), ("ok", "ok", "ok")), Scenario(1, (1, 1, 1), (FAIL, "ok", "ok"))),
                 (1,), 1, 3, (3,))
    ref = Reference(_abstract(2))
    assert () not in tuple(ref.batches(ref.initial()))  # no zero-progress wait at an idle state
