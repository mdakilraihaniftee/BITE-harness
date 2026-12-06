"""Regressions for physical capacity, causal schedules and optional information."""

from dataclasses import replace
from fractions import Fraction as Q
from importlib.util import find_spec
from math import inf

import pytest

from openvlharness.parsec_vl.research.capacity_bounds import (
    energy_query,
    minimum_overlap,
    perfect_world,
    physical_bounds,
    verify_interval,
)
from openvlharness.parsec_vl.research.capacity_cases import (
    compulsory,
    fragmentation,
    observation_delay,
    shared_witness,
)
from openvlharness.parsec_vl.research.capacity_certificate import (
    issue,
    relaxation,
    verify_interval_certificate,
)
from openvlharness.parsec_vl.research.capacity_psplib import parse, physical
from openvlharness.parsec_vl.research.capacity_reference import (
    fixed_physical,
    real_solver,
    symbolic_physical,
)
from openvlharness.parsec_vl.research.causal_capacity import (
    dispatch_policy,
    planned_list,
    verify_policy,
)
from openvlharness.parsec_vl.research.optional_information import (
    minimal_conflicts,
    obligation_unions,
    schedule_gadget,
    subset_cover,
)
from openvlharness.parsec_vl.research.tree_deadline import deadline, prepare_tree


def candidate(p, order="critical"):
    return dispatch_policy(p, order=order)["starts"]


CP = pytest.mark.skipif(
    find_spec("ortools") is None, reason="optional pinned independent reference"
)
SMT = pytest.mark.skipif(
    real_solver("(check-sat)") == "UNSUPPORTED", reason="optional system libz3"
)


@SMT
def test_shared_backbone_interaction_and_independent_real_model():
    p = shared_witness()
    D = (Q(7, 2),) * 2
    t = prepare_tree(p.model, relax_capacity=True)
    assert deadline(t, D)["status"] == "FEASIBLE"
    assert all(physical_bounds(p, w)["deterministic_lb"] == 2 for w in range(2))
    cut = energy_query(p, t, D, exhaustive=True)
    assert cut["required_energy"] > cut["available_energy"]
    assert verify_interval(p, D, cut) == "COMPULSORY_INTERVAL_INFEASIBILITY_VERIFIED"
    assert (
        energy_query(p, t, D, level="mandatory")["status"] == "NO_NECESSARY_VIOLATION"
    )
    assert symbolic_physical(p, D, flexible=True) == "UNSAT"
    assert symbolic_physical(p, (4, 4), flexible=True) == "SAT"
    record = issue(p, {"objective": "robust"}, candidate(p))
    assert record["lower"] == record["upper"] == 4


@pytest.mark.parametrize("mode", ["expected", "mean", "robust", "lex", "affine_charge"])
def test_bound_direction_and_query_binding(mode):
    p = compulsory()
    p = replace(p, model=replace(p.model, penalty=Q(2, 3)))
    query = {"objective": mode}
    if mode in ("lex", "affine_charge"):
        query |= {"offset": (1, 0), "slope": (2, 1)}
    starts = candidate(p)
    record = issue(p, query, starts)
    assert record["lower"] <= record["upper"]
    assert (
        verify_interval_certificate(p, query, record)["lower"] == "LOWER_BOUND_VERIFIED"
    )
    with pytest.raises(ValueError):
        verify_interval_certificate(p, query | {"scope": "different"}, record)
    with pytest.raises(ValueError):
        verify_interval_certificate(p, query, record | {"cp_seconds": 1})


@CP
def test_nonunit_fragmentation_and_exact_comparator():
    p = fragmentation()
    floors = physical_bounds(p, 0)
    assert floors["energy"] == 4
    assert floors["deterministic_lb"] == 6
    exact = perfect_world(p, 0, seconds=1)
    assert exact["status"] == "EXACT_OPTIMAL" and exact["lower"] == 6
    limited = perfect_world(p, 0, seconds=0)
    assert limited["status"] == "TIME_LIMIT" and limited["lower"] == 6
    assert fixed_physical(p, mode="robust")["value"] == 6
    assert minimum_overlap(0, Q(3, 2), 2, Q(3, 2), 2) == Q(1, 2)
    assert minimum_overlap(0, 2, 2, 2, 3) == 0


def test_observation_delay_and_local_clock():
    p = observation_delay()
    with pytest.raises(ValueError, match="NONANTICIPATIVITY"):
        verify_policy(p, ((0, 1, 1, inf), (0, 1, inf, 1)))
    starts = candidate(p, "protected")
    assert verify_policy(p, starts)["value"] == 4
    p = replace(compulsory(), dispatch="LOCAL_COMPLETION_EVENT")
    with pytest.raises(ValueError, match="EVENT_OPPORTUNITY"):
        verify_policy(p, ((0, 3, inf), (0, inf, 3)))


def test_omission_and_actor_reservation():
    p = compulsory()
    g = p.model
    costs = (1, 1)
    p = replace(
        p,
        model=replace(
            g,
            budget=(3, 2),
            operations=tuple(replace(op, costs=costs) for op in g.operations),
        ),
    )
    result = verify_policy(p, candidate(p))
    assert result["spend"] == ((2, 2), (2, 2))
    assert result["paid"] == ((0, 1), (0, 2))
    impossible = replace(
        p,
        model=replace(
            p.model,
            worlds=(
                p.model.worlds[0],
                replace(p.model.worlds[1], outcomes=("A", "x", "x")),
            ),
        ),
    )
    assert (
        relaxation(impossible, {"objective": "robust"})["status"]
        != "LOWER_BOUND_VERIFIED"
    )
    assert dispatch_policy(impossible)["status"] == "UPPER_BOUND_UNRESOLVED"


def test_restricted_list_and_shared_resource_exclusion():
    p = compulsory()
    t = prepare_tree(p.model, relax_capacity=True)
    starts = deadline(t, (2, 2))["original_starts"]
    actual = planned_list(p, starts)
    assert actual["status"] == "PROVED_RESTRICTED_SCOPE"
    assert max(actual["verification"]["completion"]) == 4
    assert actual["verification"]["spend"] == ((3,), (3,))
    assert planned_list(shared_witness(), starts)["status"] == "UNSUPPORTED"


@pytest.mark.parametrize("unit", [False, True])
def test_test_cover_mapped_to_physical_spend(unit):
    probes = ((0, 0, 1), (0, 1, 0))
    assert subset_cover(probes, 3) == (0, 1)
    assert schedule_gadget(probes, 3, 1, all_unit=unit)["status"] == "INFEASIBLE"
    yes = schedule_gadget(probes, 3, 2, all_unit=unit)
    assert yes["chosen"] == (0, 1)
    assert all(row["spent"] == yes["cap"] for row in yes["terminal"])


def test_higher_order_does_not_require_world_identification():
    p = ({0}, {1}, {2})
    caps = (2,)
    costs = ((1,),) * 3
    assert minimal_conflicts(p, costs, caps) == ((0, 1, 2),)
    assert obligation_unions(((0, 0, 1),), (0,), p, costs, caps, ((0,),))["feasible"]
    assert not obligation_unions(((0, 0, 1),), (0,), p, costs, caps, ((1,),))[
        "feasible"
    ]


@SMT
def test_z3_exact_real_rational_not_integer_sampling():
    or1 = "(set-logic QF_LRA) (declare-const t Real) (assert (> t 0)) (assert (< t (/ 1 2))) (check-sat)"
    assert real_solver(or1) == "SAT"


@SMT
def test_non_speculative_false_guard_cannot_launch_before_reveal():
    p = compulsory()
    model = p.model
    model = replace(
        model,
        operations=(
            model.operations[0],
            replace(model.operations[1], guard=((0, "A"),), speculative=False),
            model.operations[2],
        ),
        worlds=(model.worlds[1],),
    )
    p = replace(p, model=model)
    assert symbolic_physical(p, (4,), extra=("y_0_1",)) == "UNSAT"
    assert symbolic_physical(p, (4,), extra=("y_0_1",), flexible=True) == "UNSAT"


@CP
def test_psplib_dummy_source_and_sink_semantics():
    source = b"""projects : 1
jobs (incl. supersource/sink ): 4
 - renewable : 2 R
 - nonrenewable : 0 N
 - doubly constrained : 0 D
PROJECT INFORMATION:
1 2 0 8 0 8
PRECEDENCE RELATIONS:
1 1 2 2 3
2 1 1 4
3 1 1 4
4 1 0
REQUESTS/DURATIONS:
1 1 0 0 0
2 1 2 2 1
3 1 3 1 2
4 1 0 0 0
RESOURCEAVAILABILITIES:
2 2
"""
    x = parse("tiny-psplib", source)
    p = physical(x)
    assert p.demands == ((2, 1), (1, 2))
    assert perfect_world(p, 0, seconds=1)["upper"] == 5
    overlay = physical(x, overlay=True)
    assert overlay.capacities == (2, 2, 1)
    assert verify_policy(overlay, candidate(overlay))["value"] == Q(11, 2)
