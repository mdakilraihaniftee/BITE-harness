"""Track A §64-68: admission rules on one common matched proposal dataset.

Every rule classifies the *same* (observable state, proposed batch) pairs. The
ground truth for fixed-obligation affordability is the exact scenario-wise
condition c_j(P ∪ A ∪ M_w) <= B_j for every compatible world w and budget
coordinate j. These labels concern affordability only, not general
nonanticipative viability (Track D).

Rules
-----
hard        c_j(P ∪ A) <= B_j (every enumerated proposal already satisfies it).
ready       c_j(P ∪ A ∪ R) <= B_j, R = mandatory operations ready now.
expected    sum_w p_w c_j(P ∪ A ∪ M_w) <= B_j.
risk(γ)     INTENT-style: γ * [c_j(A) + sum_w p_w c_j(M_w \\ (P ∪ A))] <= B_j - c_j(P)
            together with the hard cap. γ multiplies the projected remaining
            expenditure (including the proposed action), never sunk spend. The
            original INTENT forecast is a learned single ideal trajectory with
            calibrated success probabilities; here it is replaced by the
            declared finite support with deterministic success, so γ = 1
            coincides with ``expected``.
summed      c_j(P ∪ A ∪ ⋃_w M_w) <= B_j.
robust      exact scenario-wise affordability (ground truth).
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import islice
from random import Random
from time import perf_counter
from zlib import crc32

from ..conditional_rollout import Planning, select
from .headroom import adopted_ref

GAMMAS = (0.5, 0.75, 1.0, 1.5, 2.0, 3.0)
PROPOSAL_CAP = 256
ENUMERATION_CAP = 50_000


def _vector(ref, ops):
    return ref.vector(tuple(sorted(ops)))


def rules(gammas=GAMMAS):
    names = ["hard", "ready", "expected", *(f"risk_{g:g}" for g in gammas), "summed", "robust"]
    return names


def classify(ref, state, batch, gammas=GAMMAS):
    """Return {rule: admitted} for one proposal, plus measured rule timings."""
    paid = set(ref.dispatched(state))
    new = paid | set(batch)
    budgets = ref.budgets
    weights = [ref.instance.scenarios[w].weight for w in state.support]
    total = sum(weights)
    out, times = {}, {}

    def timed(name, fn):
        began = perf_counter()
        out[name] = fn()
        times[name] = perf_counter() - began

    def hard():
        return all(c <= b for c, b in zip(_vector(ref, new), budgets))

    def ready():
        mandatory = {i for i in ref.ready(state) if ref.activation(i, state) is True}
        return all(c <= b for c, b in zip(_vector(ref, new | mandatory), budgets))

    def expected():
        rows = [_vector(ref, new | set(ref.required[w])) for w in state.support]
        return all(sum(Fraction(wt) * row[j] for wt, row in zip(weights, rows)) <= b * total
                   for j, b in enumerate(budgets))

    def risk(gamma):
        def check():
            if not hard():
                return False
            sunk = _vector(ref, paid)
            action = _vector(ref, set(batch) - paid)
            rows = [_vector(ref, set(ref.required[w]) - new) for w in state.support]
            for j, b in enumerate(budgets):
                projected = action[j] + sum(Fraction(wt, total) * row[j] for wt, row in zip(weights, rows))
                if Fraction(gamma).limit_denominator(1000) * projected > b - sunk[j]:
                    return False
            return True
        return check

    timed("hard", hard)
    timed("ready", ready)
    timed("expected", expected)
    for g in gammas:
        timed(f"risk_{g:g}", risk(g))
    timed("summed", lambda: ref.viable_budget(state, batch, summed=True))
    timed("robust", lambda: ref.viable_budget(state, batch))
    return out, times


def slack(ref, state, batch):
    """Minimum residual scenario-wise slack after admitting ``batch``."""
    new = set(ref.dispatched(state)) | set(batch)
    return min(b - c for w in state.support
               for c, b in zip(_vector(ref, new | set(ref.required[w])), ref.budgets))


def collect_states(ref, policies, limits):
    """Observable states reached by each policy (deduplicated, deterministic order)."""
    seen = {}
    for label, policy in policies.items():
        visited = []

        def record(state, policy=policy, visited=visited):
            visited.append(state)
            return policy(state)

        ref.solve(policy=record, **limits)
        for state in visited:
            seen.setdefault(state, []).append(label)
    return seen


def proposals(ref, state, seed):
    """All hard-cap-legal capacity-feasible batches, or a reproducible sample."""
    enumerated = list(islice((b for b in ref.batches(state) if b), ENUMERATION_CAP + 1))
    truncated = len(enumerated) > ENUMERATION_CAP
    enumerated = enumerated[:ENUMERATION_CAP]
    if len(enumerated) <= PROPOSAL_CAP:
        return enumerated, {"total": len(enumerated), "sampled": False, "truncated": truncated}
    chosen = sorted(Random(seed).sample(range(len(enumerated)), PROPOSAL_CAP))
    return [enumerated[i] for i in chosen], {"total": len(enumerated), "sampled": True, "truncated": truncated}


def speculative(ref, state, batch):
    return any(ref.activation(i, state) is None for i in batch)


def proposal_dataset(instance, *, stronger_seconds=0.045, limits=None):
    limits = limits or {"max_states": 50_000, "timeout": 30}
    ref = adopted_ref(instance)
    base_cfg = Planning(seconds=stronger_seconds, bound="resource_union", post_decision=True, evaluate=False)
    strong_cfg = Planning(seconds=stronger_seconds, bound="resource_union", post_decision=True, anytime=True, gate=True)
    memo = {}

    def strong(state):
        if state not in memo:
            memo[state] = select(ref, state, strong_cfg).batch
        return memo[state]

    states = collect_states(ref, {"base": lambda s: select(ref, s, base_cfg).batch, "strong": strong}, limits)
    rows = []
    for k, (state, labels) in enumerate(sorted(states.items(), key=lambda kv: (kv[0].time, str(kv[0])))):
        if ref.complete(state):
            continue
        batch_list, meta = proposals(ref, state, crc32(f"{instance.name}:{k}".encode()))
        counts = Counter()
        timing = Counter()
        for batch in batch_list:
            decision, times = classify(ref, state, batch)
            truth = decision["robust"]
            spec = speculative(ref, state, batch)
            for rule, admitted in decision.items():
                cell = ("TA" if truth else "FA") if admitted else ("FR" if truth else "TR")
                counts[f"{rule}:{cell}"] += 1
                counts[f"{rule}:{cell}:spec" if spec else f"{rule}:{cell}:nospec"] += 1
                timing[rule] += times[rule]
        rows.append({"state": k, "time": state.time, "support": len(state.support), "labels": labels,
                     "proposals": len(batch_list), **meta, "counts": dict(counts),
                     "seconds": dict(timing)})
    return {"name": instance.name, "states": len(rows), "rows": rows}


# ------------------------------------------------------- trajectory-level runs


def trajectory_batch(ref, state, ready, name, gamma=None):
    """Run the actual trajectory admission logic on a declared offer set."""
    mandatory = [i for i in ready if ref.activation(i, state) is True]
    batch = []
    for i in (*mandatory, *(i for i in ready if i not in mandatory)):
        proposal = (*batch, i)
        if not ref.fits(state, proposal):
            continue
        if ref.activation(i, state) is None:
            admitted, _ = classify(ref, state, tuple(sorted(proposal)),
                                   gammas=(gamma,) if gamma is not None else ())
            if not admitted[name]:
                continue
        batch.append(i)
    return tuple(sorted(batch))


def greedy(ref, rule, gamma=None):
    """Hold ranking constant (mandatory first, then index order) and vary admission only."""
    name = rule if gamma is None else f"risk_{gamma:g}"
    return lambda state: trajectory_batch(ref, state, ref.ready(state), name, gamma)


def trajectories(instance, gammas=GAMMAS):
    from .experiments import run_policy

    ref = adopted_ref(instance)
    out = {}
    for rule in ("hard", "ready", "expected", "summed", "robust"):
        out[rule] = run_policy(ref, greedy(ref, rule))
    for g in gammas:
        out[f"risk_{g:g}"] = run_policy(ref, greedy(ref, "risk", g))
    return {"name": instance.name, "rows": out}
