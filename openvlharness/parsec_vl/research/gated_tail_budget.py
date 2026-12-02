"""Budgeted world-disjoint threshold options and exact complexity reductions."""

from fractions import Fraction as Q

from .gated_tail_closure import check, thresholds, waste_weights
from .gated_tail_model import TailGraph, TailOperation, TailWorld


def options(graph, variant):
    check(graph,variant,loose=False)
    if graph.budgets is None or len(graph.budgets) != 2 or graph.budgets[1] < graph.budgets[0]:
        raise ValueError("Require one scalar budget and a redundant actor budget")
    if any(type(o.charge) is not int for o in graph.operations) or type(graph.budgets[0]) is not int:
        raise ValueError("Require nonnegative integer expenditure")
    levels = thresholds(graph,variant)
    incidence = [sum(i in w.required for w in graph.worlds) for i in range(len(graph.operations))]
    if any(incidence[i] != 1 for level in levels for group in level.groups for i in group):
        raise ValueError("Require world-disjoint useful early operations")
    cap = graph.budgets[0]
    weights = waste_weights(graph)
    by_world = []
    for w,level in zip(graph.worlds,levels):
        slack = cap - graph.charge(w.required)[0]
        if slack < 0:
            return None, levels
        entries = [(0,Q(),())]
        size, gain, ops = 0,Q(),[]
        for group,benefit in zip(level.groups,level.benefits):
            size += sum(graph.operations[i].charge for i in group)
            gain += benefit - graph.charge_weight * sum(weights[i] for i in group)
            ops.extend(group)
            entries.append((size,gain,tuple(ops)))
        by_world.append((slack,entries))
    return by_world,levels


def budgeted(graph, variant="private"):
    by_world,levels = options(graph,variant)
    if by_world is None:
        return {"status":"INFEASIBLE","objective":None}
    limit = min(graph.budgets[0], sum(world[-1][0] for _,world in by_world))
    best, selected, work = Q(),(),0
    for total in range(limit+1):
        dp = {0:(Q(),())}
        for slack,world in by_world:
            next_row = {}
            for used,(value,recovery) in dp.items():
                for cost,net,subset in world:
                    work += 1
                    after = used+cost
                    if after <= total and total-cost <= slack:
                        candidate = value+net
                        if after not in next_row or candidate > next_row[after][0]:
                            next_row[after] = candidate, (*recovery,subset)
            dp = next_row
        if total in dp and dp[total][0] > best:
            best, blocks = dp[total]
            selected = tuple(sorted(i for block in blocks for i in block))
    v0 = sum(p * (level.gated + graph.charge_weight*graph.charge(w.required)[0]) for p,w,level in
             zip(graph.probabilities(),graph.worlds,levels))
    return {"status":"EXACT","objective":v0-best,"improvement":best,"selected":selected,
            "spend":graph.charge(selected)[0],"options":sum(len(v) for _,v in by_world),"transitions":work}


def clique_instance(edges, k, name="clique-reduction"):
    vertices = sorted(set().union(*(set(e) for e in edges)))
    ids = {v:i for i,v in enumerate(vertices,1)}
    ops = (TailOperation("reveal",2), *(TailOperation(f"vertex-{i}",1,gated=True,early=True) for i in vertices),
           TailOperation("dummy-1",1,parents=(0,)),TailOperation("dummy-2",1,parents=(0,)))
    # Dummy work must be gated for a different requirement set, and physically
    # depends on the probe even if the policy is given prior knowledge.
    from dataclasses import replace

    ops = (*ops[:-2],*(replace(o,gated=True) for o in ops[-2:]))
    worlds = (*(TailWorld(1,frozenset({0,ids[u],ids[v]})) for u,v in edges),
              TailWorld(1,frozenset({0,len(ops)-1,len(ops)-2})))
    return TailGraph(name,ops,worlds,budgets=(k+3,k+3))


def knapsack_instance(weights, profits, limit, name="knapsack-reduction"):
    z = max(weights)
    ops = (TailOperation("reveal",1), *(TailOperation(f"item-{i}",1,c,gated=True,early=True)
            for i,c in enumerate(weights)),TailOperation("dummy",1,z,parents=(0,),gated=True))
    worlds = (*(TailWorld(value,frozenset({0,i})) for i,value in enumerate(profits,1)),
              TailWorld(1,frozenset({0,len(ops)-1})))
    return TailGraph(name,ops,worlds,budgets=(limit+z+1,limit+z+1))
