"""Cross-check causal normalization, original replay, and scalar optimality."""

from dataclasses import replace
from fractions import Fraction as Q
from importlib.util import find_spec
from math import inf

import pytest

from openvlharness.parsec_vl.research.normalform_bottleneck import (
    critical_budgets,
    expected,
    sweep,
    verify_sweep,
)
from openvlharness.parsec_vl.research.normalform_cases import (
    contention,
    gadget,
    indistinguishable,
    survival,
)
from openvlharness.parsec_vl.research.normalform_model import (
    BackboneModel,
    Operation,
    World,
    dominate,
    normalize,
    oracle,
    realize_events,
    replay,
)
from openvlharness.parsec_vl.research.normalform_reference import (
    flexible_grid,
    physical_sat,
)

CP = pytest.mark.skipif(
    find_spec("ortools") is None, reason="optional pinned independent reference"
)


def test_physical_survival_and_three_dispatch_contracts():
    g = survival()
    model = normalize(g)
    assert model.residual.calendar() == ((1, (0, 1)),)
    optimum = expected(model)
    assert optimum["objective"] == 11
    assert flexible_grid(g, contract="INFORMATION_EVENT")["objective"] == 11
    assert flexible_grid(g, contract="LOCAL_COMPLETION_EVENT")["objective"] == Q(23, 2)
    assert (
        flexible_grid(g, objective="robust", contract="LOCAL_COMPLETION_EVENT")[
            "objective"
        ]
        == 12
    )
    realized = realize_events(model, optimum["residual"]["starts"])
    assert replay(g, realized, contract="INFORMATION_EVENT")["completion"] == (11, 11)
    with pytest.raises(ValueError, match="ORIGINAL_EVENT_OPPORTUNITY"):
        replay(g, realized, contract="LOCAL_COMPLETION_EVENT")


def test_normalization_keeps_paid_subset_after_guard_revocation():
    g = survival()
    g = replace(
        g,
        operations=(
            g.operations[0],
            replace(g.operations[1], guard=((0, "ok"),)),
            g.operations[2],
            Operation("optional-descendant", (1,), parents=(1,)),
        ),
        worlds=tuple(
            World(w.mass, w.required, (*w.durations, 1), (*w.outcomes, "ok"), (0,) * 4)
            for w in g.worlds
        ),
        budget=(4,),
    )
    g = replace(
        g,
        worlds=(
            g.worlds[0],
            replace(g.worlds[1], outcomes=("failed", "ok", "ok", "ok")),
        ),
        operations=(replace(g.operations[0], must_succeed=False), *g.operations[1:]),
    )
    old = ((2, 2, 4, 12), (2, 2, 4, 12))
    r = dominate(normalize(g), old)
    assert r["status"] == "FEASIBLE"
    assert r["actual"]["paid"] == ((0, 1), (0, 2))
    assert r["actual"]["completion"] == (12, 14)


def test_local_event_reference_can_purchase_an_optional_physical_timer():
    g = survival()
    g = replace(
        g,
        operations=(
            g.operations[0],
            *(replace(o, costs=(2,)) for o in g.operations[1:]),
            Operation("optional-timer", (1,)),
        ),
        worlds=tuple(
            replace(
                w,
                durations=(*w.durations, 1),
                outcomes=(*w.outcomes, "ok"),
                releases=(*w.releases, 0),
            )
            for w in g.worlds
        ),
        budget=(4,),
    )
    result = flexible_grid(g, contract="LOCAL_COMPLETION_EVENT")
    assert result["objective"] == 11
    assert 3 in result["metrics"]["paid"][1]


def test_final_view_withholds_timing_from_residual_decisions_only():
    g = survival()
    g = replace(
        g,
        operations=(*g.operations, Operation("child", (0,), parents=(0,))),
        worlds=tuple(
            World(
                w.mass,
                w.required | {3},
                (*w.durations, 1),
                (*w.outcomes, "ok"),
                (0,) * 4,
            )
            for w in g.worlds
        ),
        backbone=frozenset({0, 3}),
    )
    progressive = normalize(g)
    final = normalize(g, information="final")
    assert (
        final.backbone_starts
        == progressive.backbone_starts
        == ((0, inf, inf, 1), (0, inf, inf, 2))
    )
    assert expected(final)["objective"] == 13
    assert expected(progressive)["objective"] == 11


def test_empty_requirements_and_permanent_minimum_paid_set():
    g = indistinguishable()
    n = normalize(g)
    assert sweep(n)["status"] == "INFEASIBLE_BUDGET"
    assert oracle(n, (1, 3))["minimum_total_budget"] == (2,)
    h = normalize(replace(g, budget=(2,)))
    a = sweep(h)
    assert a["breakpoints"] == 0
    assert a["permanent_extra"] == ((1,), (0,))
    assert a["selected"]["actual"]["observable_terminal_completion"] == (3, 3)
    empty = normalize(
        replace(g, worlds=tuple(replace(w, required=frozenset()) for w in g.worlds))
    )
    assert oracle(empty, (-1, 0))["status"] == "INFEASIBLE_PHYSICAL"
    assert expected(empty)["objective"] == 0


def test_hidden_release_and_public_release_events():
    task = Operation("tail", (1,))
    g = BackboneModel(
        "hidden",
        (task,),
        (
            World(1, frozenset({0}), (1,), ("ok",), (0,)),
            World(1, frozenset({0}), (1,), ("ok",), (3,)),
        ),
        frozenset(),
        (1,),
    )
    assert not normalize(g).release_observable
    assert critical_budgets(g)["critical"]["expected"] is None
    public = normalize(replace(g, public_releases=True))
    assert public.release_observable
    assert expected(public)["objective"] == Q(5, 2)
    r = sweep(public)
    assert replay(
        public.original,
        realize_events(public, r["selected"]["starts"]),
        contract="INFORMATION_EVENT",
    )["completion"] == (1, 4)


def test_negative_lateness_and_rational_frontier_corruption():
    n = normalize(replace(survival(), penalty=Q(2)))
    offsets = (20, 20)
    a = sweep(n, offset=offsets, slope=(Q(1, 2), Q(1, 2)), objective="lex")
    assert a["objective"] == (-18, 2)
    assert a["frontier"][1]["removed"] == ((0, 1), (1, 0))
    assert verify_sweep(n, a) == "OPTIMALITY_PROVED"
    a["frontier"][0]["minimum_total_budget"] = (2,)
    with pytest.raises(ValueError, match="Frontier spending"):
        verify_sweep(n, a)


def test_information_event_clock_can_depend_on_already_observed_support():
    g = survival()
    g = replace(
        g,
        worlds=(
            replace(g.worlds[0], releases=(0, 3, 0)),
            replace(g.worlds[1], releases=(0, 4, 0)),
        ),
    )
    n = normalize(g)
    assert n.release_observable
    r = sweep(n)
    feasible = realize_events(n, r["selected"]["starts"])
    assert replay(g, feasible, contract="INFORMATION_EVENT")["completion"] == (13, 11)
    assert flexible_grid(g, contract="INFORMATION_EVENT")["objective"] == 12
    with pytest.raises(ValueError, match="ORIGINAL_EVENT_OPPORTUNITY"):
        replay(g, feasible, contract="LOCAL_COMPLETION_EVENT")


def test_failed_optional_operation_does_not_supply_a_required_success_artifact():
    g = BackboneModel(
        "failure-replay",
        (
            Operation("unavailable-artifact", (0,)),
            Operation("consumer", (0,), parents=(0,)),
        ),
        (World(1, frozenset(), (1, 1), ("failed", "ok"), (0, 0)),),
        frozenset(),
    )
    with pytest.raises(ValueError, match="ORIGINAL_GUARD_OR_ADOPTION"):
        replay(g, ((0, 1),))


def test_mandatory_first_can_worsen_finite_capacity():
    g = contention()
    with pytest.raises(ValueError, match="Finite capacity"):
        normalize(g)
    n = normalize(g, relax_capacity=True)
    assert flexible_grid(g)["objective"] == 10
    assert flexible_grid(g, fixed_backbone=n.backbone_starts)["objective"] == 11


@CP
@pytest.mark.parametrize(
    ("edges", "k", "wanted"),
    [
        (((0, 1), (0, 2), (1, 2)), 3, True),
        (((0, 1), (1, 2), (2, 3)), 3, False),
        ((), 1, True),
        ((), 5, False),
    ],
)
def test_chance_clique_matches_physical_reference(edges, k, wanted):
    g, d = gadget(4, edges, k, "unit")
    ref = physical_sat(normalize(g), objective="chance", chance_deadline=d["deadline"])
    assert ref["status"] == "OPTIMAL"
    assert (ref["objective"] >= d["q"]) is wanted


@CP
def test_affine_weighted_and_physical_vector_reference():
    g = survival()
    v = tuple(
        replace(o, costs=(1, 1 + i % 2, 1 + (i + 1) % 2))
        for i, o in enumerate(g.operations)
    )
    n = normalize(replace(g, operations=v, budget=(3, 3, 4), penalty=Q(3, 2)))
    a = sweep(n, offset=(0, 0), slope=(1, 1), objective="affine_charge")
    b = physical_sat(n, objective="affine_charge")
    assert a["objective"] == b["objective"] == 14
    assert a["frontier"][0]["violated_cap_cells"] == 4
