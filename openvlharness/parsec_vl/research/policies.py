"""Matched research policies and the fixed-lead production selector adapter."""

from __future__ import annotations

import itertools
import time
from types import SimpleNamespace

from openvlharness.multi_agent.budget import BudgetManager

from ..controller import (
    FURTHER_PLANNING,
    OPTIMIZED_PLANNING,
    PlanExecutor,
    PlanningConfig,
    SyntheticRuntime,
)
from ..montecarlo import OutcomeModel, PlanEvaluator
from ..plans import ActionPlan, Branch, PlanAction
from ..resources import ResourcePools
from .reference import FAIL, Reference, State


def list_policy(ref: Reference, *, speculate=(), book="cap", critical=False, sequential=False,
                selective=False, prior="known", recheck=True):
    """Dispatch mandatory ready work first, then consider speculative jobs."""
    all_worlds = ref.initial().support
    durations = [sum(w.weight * w.durations[i] for w in ref.instance.scenarios) / ref.weight(all_worlds)
                 for i in range(len(ref.ops))]
    bottom = durations.copy()
    for i in reversed(range(len(ref.ops))):
        bottom[i] += max((bottom[j] for j, op in enumerate(ref.ops) if i in op.dependencies), default=0)
    eligible = frozenset(speculate)

    def score(i: int, state: State) -> float:
        worlds = state.support if prior != "static" else all_worlds
        total, result = 0, 0.0
        for k in worlds:
            scenario = ref.instance.scenarios[k]
            weight = scenario.weight if prior != "reverse" else ref.weight(worlds) - scenario.weight or 1
            total += weight
            if i not in ref.required[k]:
                result -= weight * ref.instance.cost_weight * ref.ops[i].cost
                continue
            hidden = min(scenario.durations[i], max((
                (state.start[j] + scenario.durations[j] - state.time)
                if state.start[j] is not None else scenario.durations[j]
                for j, _ in ref.ops[i].when if state.observed[j] is None
            ), default=0))
            result += weight * max(0, hidden)
        return result / total

    def dispatch(state: State):
        if sequential and state.running:
            return ()
        ready = ref.ready(state)
        needed = [i for i in ready if ref.activation(i, state) is True]
        if critical:
            needed.sort(key=lambda i: (-bottom[i], i))
        batch = []
        for i in needed:
            if ref.fits(state, (*batch, i)):
                batch.append(i)
                if sequential:
                    return tuple(batch)
        speculative = [i for i in ready if i in eligible and ref.activation(i, state) is None]
        if selective:
            gains = {i: score(i, state) for i in speculative}
            speculative = sorted((i for i in speculative if gains[i] > 0), key=lambda i: (-gains[i], i))
        for i in speculative:
            proposal = (*batch, i)
            if not ref.fits(state, proposal):
                continue
            if book in ("scenario", "summed") and not ref.viable_budget(
                state, proposal, summed=book == "summed"
            ):
                continue
            if book == "ready":
                mandatory = tuple(j for j in needed if j not in proposal)
                costs = ref.vector((*ref.dispatched(state), *proposal, *mandatory))
                if any(cost > cap for cost, cap in zip(costs, ref.budgets)):
                    continue
            if book == "probe":
                operations = tuple(j for j, op in enumerate(ref.ops) if op.when == ref.ops[i].when)
                unpaid = set(operations) - set(ref.dispatched(state)) - set(batch)
                probes = {j for j, op in enumerate(ref.ops) if not op.when and not op.dependencies}
                projected = set(ref.dispatched(state)).union(proposal, unpaid, probes)
                if any(cost > cap for cost, cap in zip(ref.vector(tuple(projected)), ref.budgets)):
                    continue
            if not recheck and state.time and not any(ref.ops[j].when == ref.ops[i].when
                                                       for j in ref.dispatched(state)):
                continue
            batch.append(i)
        return tuple(sorted(batch))

    return dispatch


def gates(ref: Reference):
    groups = {}
    for i, op in enumerate(ref.ops):
        if op.speculative:
            groups.setdefault(op.when, []).append(i)
    return tuple(tuple(sorted(ops)) for ops in groups.values())


def fixed_candidates(ref: Reference):
    groups = gates(ref)
    yield "none", list_policy(ref)
    for arm, group in enumerate(groups):
        for length in range(1, len(group) + 1):
            yield f"branch_{arm}_prefix_{length}", list_policy(ref, speculate=group[:length])
    if len(groups) > 1:
        yield "all", list_policy(ref, speculate=tuple(i for group in groups for i in group))


TOOLS = ("OCR_Tool", "Visual_Grounding_Tool", "Zoom_In_Tool", "Depth_Estimation_Tool", "Camera_Trajectory_Tool")
PROFILES = {"baseline": {}, "optimized": OPTIMIZED_PLANNING, "further": FURTHER_PLANNING}


def production_components(ref: Reference, profile: str, prior: str = "known", seed: int = 23,
                          rollouts: int = 2000, leader: bool = False):
    """Instantiate the original controller with a matched, representable fallback."""
    p = ref.instance
    if p.family not in {"fallback", "misestimated", "unfavorable"}:
        raise ValueError("Only fixed-lead, one-fallback chains have this mapping")
    if (len(p.actor_budgets) != 1 or any(op.cost != 1 for op in p.operations)
            or p.scenarios[0].durations != p.scenarios[1].durations
            or any(op.when != ((0, FAIL),) for op in p.operations[1:])):
        raise ValueError("Unmatched production mapping")
    tools = TOOLS[:len(p.operations)]
    ids = tuple(f"a{i}" for i in range(len(tools)))
    actions = [PlanAction(ids[i], tools[i], {}, tuple(ids[j] for j in op.dependencies))
               for i, op in enumerate(p.operations)]
    plan = ActionPlan(p.name, "actor", "fixture", [
        Branch("main", "primary", actions[:1], ids[0]),
        Branch("alternative", "alternative", actions[1:], ids[-1]),
    ])
    probability = sum(w.weight for w in p.scenarios if w.outcomes[0] == FAIL) / ref.weight(ref.initial().support)
    probability = 1 - probability if prior == "reverse" else probability
    model = OutcomeModel(durations={tool: ("fixed", p.scenarios[0].durations[i] / 1000 * (0.25 if prior == "short_lead" and i == 0 else 1))
                                    for i, tool in enumerate(tools)},
                         p_ok={tool: 1.0 if i else 1 - probability for i, tool in enumerate(tools)},
                         source=f"research-{prior}")
    pools = {tool: f"pool{p.operations[i].pool}" for i, tool in enumerate(tools)}
    config = PlanningConfig.for_mode("e5", plan_selection=leader, replanning=False, random_seed=seed,
                                     planning_processes=0, rollouts=rollouts,
                                     cost_weight=p.cost_weight / 1000, **PROFILES[profile])
    ledger = BudgetManager({"tool_calls": p.budget}, {"actor": {"tool_calls": p.actor_budgets[0]}})
    capacities = {f"pool{i}": cap for i, cap in enumerate(p.capacities)}
    runtime = SyntheticRuntime({}, pools, model)
    evaluator = PlanEvaluator(processes=0, batch_size=64)
    return plan, config, ledger, capacities, runtime, evaluator


def production_choice(ref: Reference, profile: str, prior="known", seed=23, rollouts=2000, backend="profile"):
    plan, config, ledger, capacities, runtime, evaluator = production_components(
        ref, profile, prior, seed, rollouts
    )

    scheduling = SimpleNamespace(workers=ref.instance.workers, pools=ResourcePools(capacities),
                                 speculative_limits={}, necessary_slot_reserve=0)

    class RecordedSelection(PlanExecutor):
        def _gate(self, candidates):
            if backend == "heuristic":
                return "heuristic", {"reason": "research heuristic arm"}
            if backend == "sequential":
                return "sequential", {"reason": "research rollout-count arm"}
            return super()._gate(candidates)

    events = []
    began = time.perf_counter_ns()
    controller = RecordedSelection(scheduling, runtime, config, agent_id="actor", budget=ledger,
                                   evaluator=evaluator, emit=lambda kind, row: events.append((kind, row)))
    # Initialize the same decision bookkeeping as execute(), then time the
    # actual selector before any task has been dispatched.
    controller._planning = {"wall_seconds": 0.0, "cpu_seconds": 0.0, "evaluations": 0}
    controller._decision_ids = itertools.count()
    controller._decision = {}
    chosen = controller._choose_speculation(plan)
    wall_ms = (time.perf_counter_ns() - began) / 1_000_000
    details = controller._decision["speculation"]
    try:
        result = next(row for kind, row in events if kind == "PLAN_EVALUATION_COMPLETED")
    except StopIteration:
        result = {}
    return bool(chosen), {"blocking_ms": wall_ms, "selection": details, "evaluation": result,
                          "effective_rollouts": config.rollouts, "profile": profile, "prior": prior}
