"""Exact two-stage optional-information models and Test Cover reductions."""

from itertools import combinations

from .progressive_model import fits


def subset_cover(columns, worlds):
    pairs = set(combinations(range(worlds), 2))
    distinctions = [{(w, v) for w, v in pairs if col[w] != col[v]} for col in columns]
    for k in range(len(columns) + 1):
        for S in combinations(range(len(columns)), k):
            if set().union(*(distinctions[i] for i in S)) == pairs:
                return S
    return None


def schedule_gadget(columns, worlds, k, *, all_unit=True):
    """Physical unit-deadline gadget, independent of the set-cover optimizer."""
    if (
        worlds <= 0
        or k < 0
        or any(len(c) != worlds or any(x not in (0, 1) for x in c) for c in columns)
    ):
        raise ValueError("Invalid binary probe support")
    k = min(k, len(columns))
    size = k + 1 if all_unit else 1
    cost = 1 if all_unit else k + 1
    required = tuple(frozenset(range(w * size, (w + 1) * size)) for w in range(worlds))
    for j in range(len(columns) + 1):
        for chosen in combinations(range(len(columns)), j):
            groups = {}
            for w in range(worlds):
                key = tuple(columns[i][w] for i in chosen)
                groups.setdefault(key, []).append(w)
            terminal = []
            for block in groups.values():
                paid = frozenset().union(*(required[w] for w in block))
                spend = j + cost * len(paid)
                if spend > 2 * k + 1:
                    break
                terminal.append(
                    {
                        "support": tuple(block),
                        "identities": tuple(sorted(paid)),
                        "start": 1,
                        "finish": 2,
                        "spent": spend,
                    }
                )
            else:
                return {
                    "status": "FEASIBLE",
                    "chosen": chosen,
                    "probe_start": 0,
                    "observation": 1,
                    "terminal": tuple(terminal),
                    "cap": 2 * k + 1,
                    "all_unit": all_unit,
                }
    return {"status": "INFEASIBLE", "cap": 2 * k + 1, "all_unit": all_unit}


def obligation_unions(columns, chosen, mandatory, costs, caps, probe_cost):
    """Necessary and sufficient affordable obligations for the stated two stages."""
    group = {}
    for w, needed in enumerate(mandatory):
        key = tuple(columns[i][w] for i in chosen)
        group.setdefault(key, set()).update(needed)
    spent = tuple(sum(probe_cost[i][r] for i in chosen) for r in range(len(caps)))
    uses = [
        tuple(a + sum(costs[i][r] for i in jobs) for r, a in enumerate(spent))
        for jobs in group.values()
    ]
    return {
        "feasible": all(fits(x, caps) for x in uses),
        "blocks": tuple(tuple(sorted(x)) for x in group.values()),
        "spend": tuple(uses),
    }


def minimal_conflicts(mandatory, costs, residual):
    conflicts = []
    for k in range(1, len(mandatory) + 1):
        for group in combinations(range(len(mandatory)), k):
            support = frozenset(group)
            if any(previous < support for previous in conflicts):
                continue
            U = set().union(*(mandatory[w] for w in support))
            use = tuple(sum(costs[i][r] for i in U) for r in range(len(residual)))
            if not fits(use, residual):
                conflicts.append(support)
    return tuple(tuple(sorted(x)) for x in conflicts)
