"""Adapt the archived physical event reference to general additive budgets."""

from dataclasses import replace
from fractions import Fraction as Q
from time import perf_counter

from .gated_tail_bruteforce import GatedEventReference
from .gated_tail_budget_certificate import costs, schedule
from .gated_tail_model import TailGraph


class VectorEventReference(GatedEventReference):
    def __init__(self, graph, variant, allow_early):
        shell = TailGraph(graph.name,graph.operations,graph.worlds,graph.charge_weight,
                          graph.workers,graph.capacities)
        super().__init__(shell,variant,allow_early)
        self.graph = graph
        self.budgets = graph.budgets if graph.budgets is not None else costs(graph,range(len(graph.operations)))

    def vector(self, operations):
        return costs(self.graph,operations)


def dynamic_values(graph, variant, seconds, states):
    values = {}
    for authorized in (False,True):
        model = VectorEventReference(graph,variant,authorized)
        prefix = "1" if authorized else "0"
        scenarios = ((None,),tuple((w,) for w in range(len(graph.worlds))))
        for label,supports in zip(("v","w"),scenarios):
            start = perf_counter()
            runs = [model.solve(support=s,timeout=seconds,max_states=states) for s in supports]
            metrics = tuple(r.metrics.objective(model.instance)/model.scale
                            if r.metrics is not None and r.metrics.objective(model.instance) is not None else None
                            for r in runs)
            masses = (Q(1),) if label=="v" else graph.probabilities()
            values[label+prefix] = {
                "status":"EXACT" if all(r.status=="EXACT" for r in runs) else "LIMIT" if any(r.status=="LIMIT" for r in runs) else "INFEASIBLE",
                "objective":sum(p*m for p,m in zip(masses,metrics)) if all(m is not None for m in metrics) else None,
                "states":sum(r.states for r in runs),"seconds":perf_counter()-start,
                "individual_status":[r.status for r in runs]}
    return values


def capacity_check(graph, variant, regimes, solver, seconds, states):
    row = solver(graph,variant)
    evidence = []
    for pools in regimes:
        target = replace(graph,capacities=tuple(pools),workers=sum(pools))
        traces = tuple(schedule(target,w,row["selected_early_identities"],variant,capacity=True) for w in range(len(target.worlds)))
        smooth = all(t["peak"]["feasible"] for t in traces)
        dynamic = dynamic_values(target,variant,seconds,states)["v1"]
        if dynamic["status"]=="EXACT" and (dynamic["objective"]<row["objective"]
                                         or (smooth and dynamic["objective"]!=row["objective"])):
            raise AssertionError("Capacity relaxation and independent exact search disagree")
        evidence.append({"capacities":pools,"peaks":[t["peak"] for t in traces],"relaxed_lower_bound":row["objective"],
                         "exact_by_feasible_replay":smooth,"dynamic_reference":dynamic,
                         "strict_input_status":solver(target,variant)["status"],
                         "explanation":"reveal is on its own reserved pool and the worker cap sums pool capacities"})
    return evidence
