"""Horizon-independent deadline packages and exact progressive optimization."""

from bisect import bisect_right
from dataclasses import dataclass
from itertools import product
from math import inf, lcm, prod
from fractions import Fraction as Q
from time import perf_counter

from .gated_tail_closure import flow_min_cut
from .progressive_model import Model, fits
from .progressive_oracle import deadline_oracle, physical, prepare, propagate


@dataclass(frozen=True)
class Packages:
    structure: object
    candidates: tuple
    levels: tuple
    introductions: tuple
    mode: str
    timings: dict


def candidate_deadlines(s):
    model = s.model
    return tuple(tuple(sorted({floor,base}|{s.tails[w][i]+s.separation[w][v]
                         for i in world.required for v,other in enumerate(model.worlds)
                         if i not in model.essential(v) and floor<=s.tails[w][i]+s.separation[w][v]<=base},reverse=True))
                 for w,(world,floor,base) in enumerate(zip(model.worlds,s.floors,s.baseline_times)))


def packages(s, mode="direct"):
    begin = perf_counter()
    candidates = candidate_deadlines(s)
    candidate_time = perf_counter()
    model = s.model
    levels, introductions = [], []
    for w,times in enumerate(candidates):
        groups = [set() for _ in times]
        if mode == "direct":
            negative = tuple(-t for t in times)
            for i in model.worlds[w].required:
                tail = s.tails[w][i]
                for v,other in enumerate(model.worlds):
                    if i not in model.essential(v):
                        at = bisect_right(negative,-(tail+s.separation[w][v]))
                        if at<len(times):
                            groups[at].add((v,i))
        elif mode == "propagation":
            seen = set()
            for at,t in enumerate(times):
                deadlines = s.baseline_times[:w]+(t,)+s.baseline_times[w+1:]
                table = propagate(model,deadlines)
                paid = {(v,i) for v,row in enumerate(table) for i,q in enumerate(row)
                        if q!=inf and i not in model.essential(v)}
                groups[at] = paid-seen
                if not seen<=paid:
                    raise AssertionError("Propagation packages are not nested")
                seen = paid
        else:
            raise ValueError("Unknown package construction")
        if groups[0]:
            raise AssertionError("The baseline forces extra acquisitions")
        order, added = [times[0]],[()]
        for t,new in zip(times[1:],groups[1:]):
            if not new and len(order)>1:
                order[-1] = t
            else:
                order.append(t)
                added.append(tuple(sorted(new)))
        levels.append(tuple(order))
        introductions.append(tuple(added))
    return Packages(s,candidates,tuple(levels),tuple(introductions),mode,
                    {"thresholds_s":candidate_time-begin,"packages_s":perf_counter()-candidate_time})


def network(p, *, dense=False):
    model = p.structure.model
    prob = model.mass()
    pairs = sorted({a for row in p.introductions for group in row for a in group})
    acquisitions = dict(zip(pairs,range(2,2+len(pairs))))
    benefits = {}
    finite,implications = [],[]
    for (w,i),node in acquisitions.items():
        c = model.operations[i].costs[0]*prob[w]*model.penalty
        if c:
            finite.append((node,1,c))
    gain = Q()
    for w,(times,groups) in enumerate(zip(p.levels,p.introductions)):
        cumulative = set()
        for k,t in enumerate(times[1:],1):
            node = 2+len(acquisitions)+len(benefits)
            benefits[w,k] = node
            b = prob[w]*(times[k-1]-t)
            gain += b
            finite.append((0,node,b))
            cumulative.update(groups[k])
            implications.extend((node,acquisitions[a]) for a in (sorted(cumulative) if dense else groups[k]))
            if k>1 and not dense:
                implications.append((node,benefits[w,k-1]))
    scale = lcm(*(Q(c).denominator for _,_,c in finite))
    large = int(gain*scale)+1
    edges = tuple((a,b,int(c*scale)) for a,b,c in finite)+tuple((a,b,large) for a,b in implications)
    return acquisitions,benefits,len(acquisitions)+len(benefits)+2,edges,scale,gain


def unconstrained(p, *, dense=False):
    initial = perf_counter()
    acquisition,levels,n,edges,scale,gain = network(p,dense=dense)
    built = perf_counter()
    cut,side,flow = flow_min_cut(n,edges)
    ended = perf_counter()
    selected = [0]*len(p.levels)
    for (w,k),node in levels.items():
        if node in side:
            selected[w] = max(selected[w],k)
    deadlines = tuple(t[k] for t,k in zip(p.levels,selected))
    model = p.structure.model
    baseline = sum(v*(t+model.penalty*model.charge(model.essential(w))[0]) for w,(v,t) in
                   enumerate(zip(model.mass(),p.structure.baseline_times)))
    return {"deadlines":deadlines,"objective":baseline-gain+Q(cut,scale),"nodes":n,
            "edges":edges,"scale":scale,"flow":flow,"side":tuple(sorted(side)),"cut":cut,"dense":dense,
            "acquisitions":tuple(a for a,i in acquisition.items() if i in side),
            "network_s":built-initial,"flow_s":ended-built}


def enumerate_deadlines(p, *, optimized=True, maximum=100000, seconds=3):
    s,model = p.structure,p.structure.model
    prob = model.mass()
    deadline = perf_counter()+seconds
    baseline = physical(model,s.baseline)
    best,chosen,best_value = s.baseline_times,baseline,baseline["objective"]
    increments = []
    for row in p.introductions:
        prefix = [frozenset()]
        for group in row[1:]:
            prefix.append(prefix[-1].union(group))
        increments.append(prefix)
    counts = tuple(map(len,p.levels))
    space = prod(counts)
    suffix = [prod(counts[k:]) for k in range(len(counts)+1)]
    mandatory = tuple(model.charge(model.essential(w)) for w in range(len(model.worlds)))
    stats = {"candidate_tuples":space,"covered":0,"visited":0,"evaluated":0,"budget_pruned":0,"bound_pruned":0}
    exact = True

    def stop():
        return stats["visited"]>=maximum or perf_counter()>=deadline

    def candidate(levels):
        nonlocal best,chosen,best_value
        stats["evaluated"] += 1
        deadlines = tuple(p.levels[w][k] for w,k in enumerate(levels))
        result = deadline_oracle(model,deadlines,structure=s)
        if result["status"]=="FEASIBLE" and result["objective"]<best_value:
            best,chosen,best_value = deadlines,result,result["objective"]

    if not optimized:
        for inds in product(*(range(k) for k in counts)):
            if stop():
                exact=False
                break
            stats["visited"] += 1
            stats["covered"] += 1
            candidate(inds)
    else:
        stack = [((),frozenset())]
        while stack:
            if stop():
                exact=False
                break
            inds,paid = stack.pop()
            depth = len(inds)
            stats["visited"] += 1
            spending = [list(c) for c in mandatory]
            for w,i in paid:
                for j,c in enumerate(model.operations[i].costs):
                    spending[w][j]+=c
            if any(not fits(c,model.budget) for c in spending):
                stats["budget_pruned"] += 1
                stats["covered"] += suffix[depth]
                continue
            if depth == len(counts):
                stats["covered"] += 1
                candidate(inds)
                continue
            # A world must meet its individual floor. All committed acquisitions remain paid.
            lower = sum(q*(f+model.penalty*c[0]) for q,f,c in zip(prob,s.floors,spending))
            if lower>=best_value:
                stats["bound_pruned"] += 1
                stats["covered"] += suffix[depth]
                continue
            stack.extend(((*inds,k),paid|prefix) for k,prefix in enumerate(increments[depth]))
    if exact and stats["covered"]!=space:
        raise AssertionError("Incomplete deadline enumeration coverage")
    starts = chosen.get("starts",s.baseline)
    return {"exact":exact,"deadlines":best,"starts":starts,"metrics":chosen,"statistics":stats}


def solve(model, *, method="auto", maximum=100000, seconds=3, prepared=None):
    if not isinstance(model,Model):
        return {"status":"UNSUPPORTED","reason":"OUTSIDE_FIXED_CALENDAR_SCHEMA"}
    errors = model.errors()
    if errors:
        return {"status":"UNSUPPORTED" if any(x.startswith("UNSUPPORTED") for x in errors) else "INVALID_INPUT",
                "reason":errors}
    if not model.mandatory_affordable():
        return {"status":"INFEASIBLE","reason":"MANDATORY_BUDGET"}
    start = perf_counter()
    s = prepare(model) if prepared is None else prepared
    if s.model!=model:
        raise ValueError("Prepared structure differs from requested instance")
    if inf in s.floors:
        return {"status":"INFEASIBLE","reason":"MANDATORY_PHYSICAL_UNAVAILABILITY"}
    mode = "propagation" if method=="propagated" else "direct"
    p = packages(s,mode)
    cut = unconstrained(p,dense=method=="dense")
    begin_reconstruction = perf_counter()
    replay = deadline_oracle(model,cut["deadlines"],structure=s)
    reconstruct_seconds = perf_counter()-begin_reconstruction
    if replay.get("objective")!=cut["objective"]:
        raise AssertionError("Closure and physical reconstruction differ")
    selected = method
    if method=="auto":
        selected = "closure" if replay["status"]=="FEASIBLE" else "enumeration"
        if selected=="enumeration" and prod(map(len,p.levels))>maximum:
            selected = "package_sat"
    backend = None
    if selected in ("closure","propagated","dense"):
        if replay["status"]=="FEASIBLE":
            opt = {"exact":True,"starts":replay["starts"],"deadlines":cut["deadlines"],"metrics":replay,
                   "statistics":{"proof":"matched bound"}}
        else:
            opt = {"exact":False,"starts":s.baseline,"deadlines":s.baseline_times,
                   "metrics":physical(model,s.baseline),"statistics":{"proof":"loose bound only"}}
    elif selected in ("enumeration","basic"):
        opt = enumerate_deadlines(p,optimized=selected=="enumeration",maximum=maximum,seconds=seconds)
    elif selected in ("package_sat","physical_sat"):
        from .progressive_integer_reference import package_sat, physical_sat
        backend = package_sat(p,seconds) if selected=="package_sat" else physical_sat(model,seconds=seconds)
        if backend["status"]=="UNSUPPORTED" and method!="auto":
            return backend
        if backend["status"] in ("UNSUPPORTED","UNKNOWN"):
            opt = enumerate_deadlines(p,maximum=maximum,seconds=seconds) if method=="auto" else {
                "exact":False,"starts":s.baseline,"deadlines":s.baseline_times,"metrics":physical(model,s.baseline),"statistics":{}}
        elif "starts" in backend:
            opt = {"exact":backend["status"]=="OPTIMAL","starts":backend["starts"],
                   "deadlines":backend["deadlines"],"metrics":backend["metrics"],"statistics":backend["statistics"]}
        else:
            raise AssertionError("A direct comparator rejected the known affordable baseline")
    else:
        return {"status":"INVALID_INPUT","reason":"UNKNOWN_SOLVER"}
    objective = opt["metrics"]["objective"]
    bound_matched = objective==cut["objective"]
    exact = opt["exact"] or bound_matched
    return {"status":"OPTIMAL" if exact else "FEASIBLE_WITH_BOUND",
            "verification_status":"OPTIMALITY_PROVED" if bound_matched else
            "OPTIMALITY_BACKEND_REPORTED" if backend and opt["exact"] else "FEASIBLE_WITH_VALID_BOUND",
            "method":selected,"route":"minimal cut affordable" if replay["status"]=="FEASIBLE" else "minimal cut unaffordable",
            "starts":opt["starts"],"deadlines":opt["deadlines"],"metrics":opt["metrics"],
            "upper":objective,"lower":objective if exact else cut["objective"],"verified_lower":cut["objective"],
            "strict_loss":None if not exact else objective>cut["objective"],"closure":cut,"backend":None if backend is None else backend["status"],
            "statistics":opt["statistics"],"candidate_counts":tuple(map(len,p.candidates)),
            "level_counts":tuple(map(len,p.levels)),"timing":s.timings|p.timings|
            {"network_s":cut["network_s"],"flow_s":cut["flow_s"],"reconstruction_s":reconstruct_seconds,
             "end_to_end_s":perf_counter()-start}}
