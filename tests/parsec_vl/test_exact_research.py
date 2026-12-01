from dataclasses import replace
from fractions import Fraction

import pytest

from openvlharness.parsec_vl.research.independent import exhaustive
from openvlharness.parsec_vl.research.instances import (
    decode,
    diagnostic,
    encode,
    generated,
)
from openvlharness.parsec_vl.research.reference import (
    FAIL,
    Instance,
    Operation,
    Reference,
    Scenario,
)


def toy(operations, durations, *, workers=2, capacities=(2,), budget=6):
    return Instance("toy", "analytical", operations, (Scenario(1, durations, ("ok",) * len(operations)),),
                    capacities, workers, budget, (budget,), 0)


@pytest.mark.parametrize(("ops", "durations", "limits", "expected"), [
    ((Operation("one"),), (2,), {}, 2),
    ((Operation("one"), Operation("two")), (2, 3), {}, 3),
    ((Operation("one"), Operation("two", dependencies=(0,))), (2, 3), {}, 5),
    ((Operation("one"), Operation("two", dependencies=(0,)), Operation("three", dependencies=(0,))), (2, 3, 4), {}, 6),
    ((Operation("one"), Operation("two"), Operation("join", dependencies=(0, 1))), (2, 3, 4), {}, 7),
    ((Operation("one"), Operation("two")), (2, 3), {"capacities": (1,)}, 5),
    ((Operation("one"), Operation("two", pool=1)), (2, 3), {"capacities": (1, 1)}, 3),
    ((Operation("one"), Operation("two")), (2, 3), {"budget": 2}, 3),
    ((Operation("one"), Operation("two")), (2, 3), {"budget": 1}, None),
])
def test_analytical(ops, durations, limits, expected):
    problem = toy(ops, durations, **limits)
    result = Reference(problem).solve()
    assert (result.metrics.objective(problem) if result.metrics else None) == expected == exhaustive(problem)


def test_budget_starvation_and_credit():
    problem = diagnostic()
    ref = Reference(problem)
    state = ref.initial()
    assert ref.viable_budget(state, (0, 3))
    assert not ref.viable_budget(state, (0, 1))
    assert not ref.viable_budget(state, (0, 3), summed=True)
    result = ref.solve()
    assert result.initial == (0, 3)
    assert result.metrics.objective(problem) == 4000
    assert result.metrics.cost == 4
    assert ref.clairvoyant().objective(problem) == 3375
    assert exhaustive(diagnostic(4)) == 16


def test_visible_elapsed_time_and_joint_posterior():
    problem = Instance("posterior", "analytical", (
        Operation("probe"), Operation("heartbeat"), Operation("early_B", when=((0, "B"),), speculative=True),
    ), (
        Scenario(1, (1, 2, 2), ("A", "ok", "ok")),
        Scenario(3, (4, 2, 3), ("B", "ok", "ok")),
    ), (3,), 3, 3, (3,), 1)
    ref = Reference(problem)
    events = ref.advance(ref.initial(), (0, 1))
    assert [(p, s.time, s.support, s.observed[0]) for p, s in events] == [
        (Fraction(1, 4), 1, (0,), "A"), (Fraction(3, 4), 2, (1,), None)
    ]
    assert exhaustive(problem) == ref.solve().metrics.objective(problem)


def test_simultaneous_completion_and_residual_charge():
    problem = Instance("drain", "analytical", (
        Operation("probe"), Operation("optional", when=((0, "B"),), speculative=True),
    ), (Scenario(1, (2, 8), ("A", "ok")),), (2,), 2, 2, (2,), 1)
    ref = Reference(problem)
    result = ref.solve(policy=lambda state: (0, 1) if state.time == 0 else ())
    assert (result.metrics.elapsed_ms, result.metrics.drain_ms, result.metrics.cost, result.metrics.waste) == (2, 8, 2, 1)
    equal = replace(problem, scenarios=(Scenario(1, (2, 2), ("A", "ok")),))
    same = Reference(equal)
    assert same.advance(same.initial(), (0, 1))[0][1].observed == ("A", "ok")


def test_failed_artifact_and_limit():
    problem = toy((Operation("bad"), Operation("dependent", dependencies=(0,))), (1, 2))
    problem = replace(problem, scenarios=(Scenario(1, (1, 2), (FAIL, "ok")),))
    ref = Reference(problem)
    assert ref.solve().status == "INFEASIBLE"
    assert exhaustive(problem) is None
    assert ref.solve(max_states=1).status == "LIMIT"
    assert ref.solve(timeout=0).metrics is None


def test_actor_budget_and_exhaustive_agreement():
    problem = diagnostic(4)
    ops = (*problem.operations, Operation("other", actor=1, dependencies=(0,)))
    worlds = tuple(Scenario(s.weight, (*s.durations, 2), (*s.outcomes, "ok")) for s in problem.scenarios)
    joint = replace(problem, operations=ops, scenarios=worlds, budget=5, actor_budgets=(4, 1))
    ref = Reference(joint)
    assert not ref.viable_budget(ref.initial(), (0, 1))
    assert ref.viable_budget(ref.initial(), (0, 3))
    for case in (joint, *generated(42, 1, "validation")):
        tiny = replace(case, scenarios=tuple(replace(s, durations=tuple(max(1, x // 300) for x in s.durations))
                                             for s in case.scenarios), cost_weight=1)
        assert Reference(tiny).solve().metrics.objective(tiny) == exhaustive(tiny)


def test_generator_roundtrip():
    dev = list(generated(1, 4, "development"))
    held = list(generated(2, 8, "heldout"))
    assert dev == decode(encode(dev))
    assert len(dev) == 40 and len(held) == 80
    assert {i.name for i in dev}.isdisjoint(i.name for i in held)


def test_viability_characterization_over_public_histories():
    from functools import lru_cache

    checked = 0
    cases = [diagnostic(4), *(case for case in generated(4, 1, "theory") if
                               case.family in {"shared_budget", "reuse", "contention", "fallback"})]
    for case in cases:
        ref = Reference(case)

        @lru_cache(None)
        def feasible(state, ref=ref):
            return ref.complete(state) or any(all(feasible(next_state) for _, next_state in ref.advance(state, batch))
                                              for batch in ref.batches(state))

        pending = [ref.initial()]
        seen = set()
        while pending:
            state = pending.pop()
            if state in seen or ref.complete(state):
                continue
            seen.add(state)
            for batch in ref.batches(state):
                branches = ref.advance(state, batch)
                assert ref.viable_budget(state, batch) == all(feasible(new) for _, new in branches)
                checked += 1
                pending.extend(new for _, new in branches)
    assert checked >= 100


def test_public_state_policy_has_one_initial_choice():
    problem = diagnostic()
    ref = Reference(problem)
    solution = ref.solve(retain_policy=True)
    initial = ref.initial()
    assert initial.support == (0, 1) and initial.observed == (None,) * len(problem.operations)
    assert solution.policy[initial] == (0, 3)
    assert ref.solve(support=(0,)).initial != ref.solve(support=(1,)).initial
