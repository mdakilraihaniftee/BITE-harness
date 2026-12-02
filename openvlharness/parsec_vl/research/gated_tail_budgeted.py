"""Exact budgeted solvers for the retained gated-tail contract."""

from dataclasses import dataclass, replace
from fractions import Fraction as Q
from itertools import product
from math import prod
from time import perf_counter

from .gated_tail_budget import budgeted as scalar_dp
from .gated_tail_closure import solve as closure, thresholds, waste_weights
from .gated_tail_model import TailGraph


@dataclass(frozen=True)
class VectorTailGraph(TailGraph):
    """General additive coordinates; the first is the physical objective charge."""

    vectors: tuple[tuple[Q, ...], ...] = ()

    def charge(self, operations):
        size = len(self.vectors[0])
        total = [0] * size
        for i in operations:
            for j, value in enumerate(self.vectors[i]):
                total[j] += value
        return tuple(total)

    def errors(self, *, loose=True, ample=True):
        graph = replace(self, budgets=None)
        errors = list(TailGraph.errors(graph, loose=False, ample=ample))
        size = len(self.vectors[0]) if self.vectors else 0
        if (not size or len(self.vectors) != len(self.operations)
                or any(len(c) != size or c[0] != op.charge or any(type(v) not in (int,Q) or v < 0 for v in c)
                       for c, op in zip(self.vectors,self.operations))):
            return (*errors, "INVALID_COST_VECTOR")
        if self.budgets is not None:
            if len(self.budgets) != size or any(type(b) not in (int,Q) or b < 0 for b in self.budgets):
                errors.append("INVALID_BUDGET")
            elif loose and not errors:
                early = {i for i,op in enumerate(self.operations) if op.early}
                if any(not fits(self.charge(w.required | early),self.budgets) for w in self.worlds):
                    errors.append("BINDING_OR_UNVERIFIED_BUDGET")
        return tuple(errors)


def fits(cost, limit):
    return limit is None or all(x <= b for x,b in zip(cost,limit,strict=True))


@dataclass(frozen=True)
class Prepared:
    graph: TailGraph
    variant: str
    worlds: tuple
    costs: tuple
    slack: tuple
    waste: tuple
    useful: tuple
    loose: object
    probability: tuple
    preparation_seconds: float


def prepare(graph, variant):
    begin = perf_counter()
    levels = thresholds(graph,variant)
    if isinstance(graph,VectorTailGraph):
        costs = graph.vectors
    else:
        actor_count = max(op.actor for op in graph.operations) + 1
        dimensions = len(graph.budgets) if graph.budgets is not None else actor_count + 1
        costs = tuple((op.charge, *(op.charge if op.actor == a else 0 for a in range(dimensions-1)))
                      for op in graph.operations)
    slack = (() if graph.budgets is None else tuple(
        tuple(b - c for b,c in zip(graph.budgets,graph.charge(w.required),strict=True)) for w in graph.worlds))
    loose = closure(replace(graph,budgets=None),variant,precomputed=levels)
    useful = tuple(sorted({i for w in levels for group in w.groups for i in group}))
    return Prepared(graph,variant,levels,costs,slack,waste_weights(graph),useful,loose,
                    graph.probabilities(),perf_counter()-begin)


def affordable(p, selected):
    if not p.slack:
        return True
    selected = set(selected)
    for world, bounds in zip(p.graph.worlds,p.slack):
        extra = [0] * len(bounds)
        for i in selected - world.required:
            for j,v in enumerate(p.costs[i]):
                extra[j] += v
                if extra[j] > bounds[j]:
                    return False
    return True


def attained(p, selected):
    chosen = set(selected)
    levels, essential, benefit = [], set(), Q()
    for w in p.worlds:
        k = 0
        for group, weight in zip(w.groups,w.benefits):
            if not chosen.issuperset(group):
                break
            benefit += weight
            essential.update(group)
            k += 1
        levels.append(k)
    return tuple(levels),tuple(sorted(essential)),benefit


def lines_two_world(p):
    """Each list contains feasible prefixes as (benefit, waste, prefix length)."""
    a,b = p.graph.worlds
    common = a.required & b.required
    options = []
    for i,w in enumerate(p.worlds):
        opposite = p.slack[1-i] if p.slack else None
        cumulative = [0] * len(p.costs[0])
        benefit, waste = Q(),Q()
        lines = [(benefit,waste,0)]
        for k,(group,gain) in enumerate(zip(w.groups,w.benefits),1):
            for identity in group:
                if identity not in common:
                    for j,c in enumerate(p.costs[identity]):
                        cumulative[j] += c
                    waste += p.waste[identity]
            if not fits(cumulative,opposite):
                break
            benefit += gain
            lines.append((benefit,waste,k))
        options.append(lines)
    return common,options


def two_world(p):
    common,options = lines_two_world(p)
    weight = p.graph.charge_weight
    deepest = [max(row,key=lambda item:item[0]-weight*item[1])[2] for row in options]
    selected = common.intersection(p.useful)
    chosen = set(selected)
    for w,k in zip(p.worlds,deepest):
        for group in w.groups[:k]:
            chosen.update(group)
    return tuple(sorted(chosen)), {"options": tuple(len(items) for items in options)}


def two_world_frontier(p):
    """Upper envelopes of monotone-slope prefix lines, exact breakpoints."""
    _,options = lines_two_world(p)
    envelopes = []
    for levels in options:
        stack = []
        for intercept,waste,k in reversed(levels):
            if stack and waste == stack[-1][2]:
                if intercept <= stack[-1][1]:
                    continue
                stack.pop()
            start = None
            while stack:
                old_start,old_b,old_w,_ = stack[-1]
                start = (old_b-intercept)/(old_w-waste)
                if old_start is None or start > old_start:
                    break
                stack.pop()
            stack.append((start if stack else None,intercept,waste,k))
        first = max(i for i,row in enumerate(stack) if row[0] is None or row[0]<=0)
        envelopes.append([(Q() if i==first else row[0],*row[1:]) for i,row in enumerate(stack) if i>=first])
    points = sorted({row[0] for env in envelopes for row in env})
    indices = [0,0]
    result = []
    for x in points:
        for j,env in enumerate(envelopes):
            while indices[j]+1 < len(env) and env[indices[j]+1][0] <= x:
                indices[j] += 1
        current = tuple(env[i] for env,i in zip(envelopes,indices))
        result.append({"lambda":x,"levels":tuple(r[3] for r in current),"benefit":sum(r[1] for r in current),
                       "waste":sum(r[2] for r in current)})
    return result


def enumerate_prefixes(p, *, mode="optimized", node_limit=50000, seconds=2):
    deadline = perf_counter()+seconds
    weight = p.graph.charge_weight
    masks, all_prefixes, counts = [],[],[]
    for w in p.worlds:
        prefix = [0]
        for group in w.groups:
            prefix.append(prefix[-1] | sum(1 << i for i in group))
        masks.append(prefix)
        counts.append(len(prefix))
        if mode == "basic":
            all_prefixes.append([frozenset(i for g in w.groups[:k] for i in g) for k in range(len(prefix))])
    stats = {"tuple_space":prod(counts),"visited":0,"evaluated":0,"duplicates":0,
             "budget_pruned":0,"bound_pruned":0,"covered_tuples":0}
    best, selection = Q(),()
    partial_seen = set()

    def identities(mask):
        chosen=[]
        while mask:
            bit=mask & -mask
            chosen.append(bit.bit_length()-1)
            mask^=bit
        return chosen

    def evaluate(selected):
        nonlocal best,selection
        stats["evaluated"] += 1
        if not affordable(p,selected):
            stats["budget_pruned"]+=1
            return
        _,canonical,benefit=attained(p,selected)
        candidate=benefit-weight*sum(p.waste[i] for i in canonical)
        if candidate>best:
            best,selection=candidate,canonical

    def limited():
        return stats["visited"]>=node_limit or perf_counter()>=deadline

    exact = True
    if mode == "basic":
        for pieces in product(*all_prefixes):
            if limited():
                exact=False
                break
            stats["visited"]+=1
            stats["covered_tuples"]+=1
            evaluate(set().union(*pieces))
    else:
        remaining = [prod(counts[i:]) for i in range(len(counts)+1)]
        stack=[(0,0)]
        while stack:
            if limited():
                exact=False
                break
            depth,mask=stack.pop()
            stats["visited"]+=1
            if mode in {"dedup","prune","optimized"}:
                key=depth,mask
                if key in partial_seen:
                    stats["duplicates"]+=1
                    stats["covered_tuples"]+=remaining[depth]
                    continue
                partial_seen.add(key)
            if depth == len(masks):
                stats["covered_tuples"]+=1
                evaluate(identities(mask))
                continue
            if mode in {"prune","optimized"}:
                chosen=identities(mask)
                if not affordable(p,chosen):
                    stats["budget_pruned"]+=1
                    stats["covered_tuples"]+=remaining[depth]
                    continue
                if mode=="optimized" and min(p.loose.phi,p.loose.R-weight*sum(p.waste[i] for i in chosen))<=best:
                    stats["bound_pruned"]+=1
                    stats["covered_tuples"]+=remaining[depth]
                    continue
            stack.extend((depth+1,mask|s) for s in reversed(masks[depth]))
    if exact and stats["covered_tuples"] != stats["tuple_space"]:
        raise AssertionError("Enumeration accounting did not cover the tuple space")
    return selection,exact,stats


def dp_applicable(p):
    g = p.graph
    return (not isinstance(g,VectorTailGraph) and len(g.budgets or ())==2 and g.budgets[1]>=g.budgets[0]
            and all(type(x.charge) is int for x in g.operations) and type(g.budgets[0]) is int
            and all(sum(i in w.required for w in g.worlds)==1 for i in p.useful))


def result(p, method, status, selected, start, stats, *, why=None):
    reconstruction = perf_counter()
    selected = tuple(sorted(set(selected)))
    if not affordable(p,selected):
        raise ValueError("Feasible result exceeds a robust budget")
    levels,canonical,benefit = attained(p,selected)
    if set(canonical)!=set(selected):
        selected=canonical
    waste=sum((p.waste[i] for i in selected),Q())
    score=benefit-p.graph.charge_weight*waste
    objective=p.loose.v0-score
    lo=objective if status=="OPTIMAL" else p.loose.v1
    if lo>objective:
        raise AssertionError("Invalid operational interval")
    optimization_seconds = p.loose.flow_seconds if method == "closure" else reconstruction-start
    return {"instance_id":p.graph.name,"model_variant":p.variant,"solver":method,"status":status,
            "assumptions_validated":["single_reveal","ample_capacity","fixed_obligations","nonnegative_charges"],
            "world_count":len(p.worlds),"operation_count":len(p.graph.operations),"budget_coordinates":len(p.costs[0]),
            "threshold_counts":tuple(len(w.groups) for w in p.worlds),"selected_early_identities":selected,
            "attained_levels":levels,"expected_evidence_time":p.loose.v0-p.graph.charge_weight*p.loose.required_charge-benefit,
            "expected_required_charge":p.loose.required_charge,"expected_extra_charge":waste,
            "expected_total_charge":p.loose.required_charge+waste,
            "objective":objective,"objective_lower_bound":lo,"objective_upper_bound":objective,
            "absolute_gap":objective-lo,
            "maximum_net_benefit":score if status=="OPTIMAL" else None,"incumbent_net_benefit":score,
            "loose_budget_optimum":p.loose.v1,"budget_induced_information_gap":objective-p.loose.v1 if status=="OPTIMAL" else None,
            "I_budget":objective-p.loose.w1 if status=="OPTIMAL" else None,"I_loose":p.loose.cut,
            "v0":p.loose.v0,"w0":p.loose.w0,"w1":p.loose.w1,"removable":p.loose.R,
            "per_world_paid_identities":tuple(tuple(sorted(w.required|set(selected))) for w in p.graph.worlds),
            "per_world_budget_usage":tuple(sum_vectors(p.costs,w.required|set(selected)) for w in p.graph.worlds),
            "certificate_type":method,"certificate_verified":False,"routing":why,"statistics":stats,
            "timing":{"preparation_s":p.preparation_seconds,"solve_s":perf_counter()-start,
                      "optimization_s":optimization_seconds,"reconstruction_s":perf_counter()-reconstruction},"limitations":[]}


def sum_vectors(costs, identities):
    total = [0] * len(costs[0])
    for i in identities:
        for j,c in enumerate(costs[i]):
            total[j] += c
    return tuple(total)


def solve_budgeted(graph, variant="private", *, method="auto", seconds=2, nodes=50000, prepared=None):
    if not isinstance(graph,TailGraph):
        return {"status":"UNSUPPORTED","limitations":["outside declared fixed-revelation DAG schema"]}
    errors=graph.errors(loose=False)
    if variant not in {"private","adopted"}:
        errors=(*errors,"UNKNOWN_DEPENDENCY_SEMANTICS")
    if errors:
        return {"instance_id":graph.name,"status":"UNSUPPORTED" if all(e.startswith("UNVERIFIED") for e in errors)
                else "INVALID_INPUT","limitations":errors}
    if graph.budgets and any(not fits(graph.charge(w.required),graph.budgets) for w in graph.worlds):
        return {"instance_id":graph.name,"status":"INFEASIBLE","limitations":["MANDATORY_BUDGET_EXCEEDED"]}
    p=prepared if prepared is not None else prepare(graph,variant)
    if p.graph != graph or p.variant != variant:
        raise ValueError("Prepared problem identity mismatch")
    why = "explicit comparator arm"
    if method=="auto":
        if affordable(p,p.loose.operations):
            method,why="closure","minimal optimal closure is affordable"
        elif len(p.worlds)==2:
            method,why="two_world","two explicit worlds"
        elif dp_applicable(p) and min(sum(graph.operations[i].charge for i in p.useful),graph.budgets[0])<=32:
            method,why="scalar_dp","world-disjoint integer scalar budget"
        elif len(p.worlds)<=4:
            method,why="optimized","fixed-world thresholds"
        else:
            method,why="cp_sat","explicit-world generic constrained search"
    started=perf_counter()
    if method=="closure":
        if not affordable(p,p.loose.operations):
            row = result(p,method,"FEASIBLE_WITH_BOUND",(),started,{},why=why)
            row["limitations"] = ["UNCONSTRAINED_OPTIMUM_NOT_ATTAINABLE"]
            return row
        return result(p,method,"OPTIMAL",p.loose.operations,started,{"nodes":p.loose.nodes,"arcs":len(p.loose.edges)},why=why)
    if method=="two_world":
        if len(p.worlds)!=2:
            return {"solver":method,"status":"UNSUPPORTED","limitations":["REQUIRES_TWO_WORLDS"]}
        selected,stats=two_world(p)
        return result(p,method,"OPTIMAL",selected,started,stats,why=why)
    if method=="scalar_dp":
        if not dp_applicable(p):
            return {"solver":method,"status":"UNSUPPORTED","limitations":["REQUIRES_SCALAR_WORLD_DISJOINT_INTEGER"]}
        if min(sum(graph.operations[i].charge for i in p.useful),graph.budgets[0])>64:
            row = result(p,method,"FEASIBLE_WITH_BOUND",(),started,{},why=why)
            row["limitations"] = ["DP_SPEND_CAP"]
            return row
        row=scalar_dp(graph,variant)
        return result(p,method,"OPTIMAL",row["selected"],started,{"transitions":row["transitions"]},why=why)
    if method=="cp_sat":
        from .gated_tail_integer_reference import integer_solve
        generic=integer_solve(p,seconds)
        if generic["status"]=="UNSUPPORTED" and why != "explicit comparator arm":
            selected,exact,stats=enumerate_prefixes(p,node_limit=nodes,seconds=seconds)
            return result(p,"optimized","OPTIMAL" if exact else "FEASIBLE_WITH_BOUND",selected,started,stats,
                          why=f"generic comparator unavailable: {generic['limitations']}")
        if "selected" not in generic:
            return generic
        row = result(p,method,generic["status"],generic["selected"],started,generic["statistics"],why=why)
        assigned = generic["statistics"]["assignment_gain"]
        if assigned > row["incumbent_net_benefit"] or (row["status"] == "OPTIMAL" and assigned != row["maximum_net_benefit"]):
            raise AssertionError("Integer assignment disagrees with canonical physical gain")
        return row
    if method not in {"basic","incremental","dedup","prune","optimized"}:
        return {"status":"INVALID_INPUT","limitations":["UNKNOWN_SOLVER"]}
    chosen,exact,stats=enumerate_prefixes(p,mode=method,node_limit=nodes,seconds=seconds)
    return result(p,method,"OPTIMAL" if exact else "FEASIBLE_WITH_BOUND",chosen,started,stats,why=why)
