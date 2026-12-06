"""Exact deadline feasibility from either separation-tail bounds or propagation."""

from bisect import bisect_right
from dataclasses import dataclass
from math import inf
from time import perf_counter

from .progressive_model import EXACT, fits, gated_baseline, separations


@dataclass(frozen=True)
class Structure:
    model: object
    separation: tuple
    tails: tuple
    floors: tuple
    baseline: tuple
    baseline_times: tuple
    timings: dict


def completion(model, starts):
    return tuple(max(model.evidence_floor(w),max((starts[w][i]+model.operations[i].duration for i in world.required),default=0))
                 for w,world in enumerate(model.worlds))


def prepare(model):
    begin = perf_counter()
    errors = model.errors()
    if errors:
        raise ValueError(errors)
    m,n = len(model.worlds),len(model.operations)
    validated = perf_counter()
    delta = separations(model)
    separated = perf_counter()
    tails = []
    for world in model.worlds:
        values = [None]*n
        for i in sorted(world.required,reverse=True):
            o = model.operations[i]
            values[i] = max(o.duration,values[i] or 0)
            for p in o.parents:
                t = model.operations[p].duration+values[i]
                values[p] = max(t,values[p] or 0)
        tails.append(tuple(values))
    tailed = perf_counter()
    floors = tuple(max(model.evidence_floor(w),max((tails[w][i]+min(model.release(v,i),delta[w][v])
                       for i in world.required for v in range(m)),default=0)) for w,world in enumerate(model.worlds))
    baseline = gated_baseline(model)
    completed = perf_counter()
    return Structure(model,delta,tuple(tails),floors,baseline,completion(model,baseline),
                     {"validation_s":validated-begin,"separation_s":separated-validated,
                      "tails_s":tailed-separated,"floors_and_baseline_s":completed-tailed})


def direct(structure, deadlines):
    m,n = len(structure.model.worlds),len(structure.model.operations)
    bounds,witnesses = [[inf]*n for _ in range(m)],[[None]*n for _ in range(m)]
    for w,world in enumerate(structure.model.worlds):
        for i in world.required:
            t = deadlines[w]-structure.tails[w][i]
            for v,split in enumerate(structure.separation[w]):
                if t<split and t<bounds[v][i]:
                    bounds[v][i] = t
                    witnesses[v][i] = (w,t,split)
    return tuple(map(tuple,bounds)),tuple(map(tuple,witnesses))


def propagate(model, deadlines):
    """Independent backward constraints using calendar blocks, with no tails."""
    m,n = len(model.worlds),len(model.operations)
    dates = model.calendar()
    instants = [x[0] for x in dates]
    bounds = [[deadlines[w]-op.duration if i in world.required else inf for i,op in enumerate(model.operations)]
              for w,world in enumerate(model.worlds)]
    for i in range(n-1,-1,-1):
        pending = sorted((bounds[w][i],w) for w in range(m) if bounds[w][i]!=inf)
        for deadline,w in pending:
            partition = bisect_right(instants,deadline)-1
            blocks = dates[partition][1] if partition>=0 else (0,)*m
            for v,block in enumerate(blocks):
                if block==blocks[w] and deadline<bounds[v][i]:
                    bounds[v][i] = deadline
        for p in model.operations[i].parents:
            d = model.operations[p].duration
            for w in range(m):
                bounds[w][p] = min(bounds[w][p],bounds[w][i]-d)
    return tuple(map(tuple,bounds))


def physical(model, starts, *, deadlines=None, budgets=True, delta=None):
    """Replay start constraints, physical work and original per-world charges."""
    m,n = len(model.worlds),len(model.operations)
    if len(starts)!=m or any(len(row)!=n for row in starts):
        raise ValueError("Invalid table dimensions")
    delta = separations(model) if delta is None else delta
    required,spend,finish,extra = [],[],[],[]
    for w,(world,row) in enumerate(zip(model.worlds,starts)):
        paid = frozenset(i for i,t in enumerate(row) if t!=inf)
        if not model.essential(w)<=paid:
            raise ValueError("Missing mandatory work")
        for i,o in enumerate(model.operations):
            t = row[i]
            if o.fixed is not None and t!=o.fixed:
                raise ValueError("Fixed probe start changed")
            if i in paid:
                if type(t) not in EXACT or t<model.release(w,i):
                    raise ValueError("Physical release violated")
                if any(row[p]+model.operations[p].duration>t for p in o.parents):
                    raise ValueError("Physical precedence violated")
            for v in range(w):
                other = starts[v][i]
                if t!=other and min(t,other)<delta[w][v]:
                    raise ValueError("Nonanticipativity violated")
        c = model.charge(paid)
        if budgets and not fits(c,model.budget):
            raise ValueError("Robust pathwise budget violated")
        end = max(model.evidence_floor(w),max((row[i]+model.operations[i].duration for i in world.required),default=0))
        if deadlines is not None and end>deadlines[w]:
            raise ValueError("Evidence deadline violated")
        required.append(tuple(sorted(paid)))
        extra.append(tuple(sorted(paid-world.required)))
        spend.append(c)
        finish.append(end)
    p = model.mass()
    expected_time = sum(w*t for w,t in zip(p,finish))
    expected_charge = sum(w*c[0] for w,c in zip(p,spend))
    mandatory_charge = sum(w*model.charge(x.required)[0] for w,x in zip(p,model.worlds))
    return {"completion":tuple(finish),"paid":tuple(required),"extra":tuple(extra),"spend":tuple(spend),
            "minimum_budget":tuple(map(max,zip(*spend))),"expected_time":expected_time,"expected_charge":expected_charge,
            "expected_extra_charge":expected_charge-mandatory_charge,"objective":expected_time+model.penalty*expected_charge}


def deadline_oracle(model, deadlines, *, method="direct", structure=None):
    if method not in ("direct","propagation"):
        return {"status":"INVALID_INPUT","obstruction":"UNKNOWN_ORACLE"}
    if len(deadlines)!=len(model.worlds) or any(type(t) not in EXACT for t in deadlines):
        return {"status":"INVALID_INPUT","obstruction":"INVALID_DEADLINE_VECTOR"}
    if structure is None:
        try:
            structure = prepare(model)
        except ValueError as error:
            return {"status":"INVALID_INPUT","obstruction":str(error)}
    elif structure.model != model:
        raise ValueError("Structure belongs to a different physical instance")
    if method == "direct":
        bounds,witnesses = direct(structure,deadlines)
    else:
        bounds,witnesses = propagate(model,deadlines),None
    result = {"deadlines":tuple(deadlines),"bounds":bounds,"witnesses":witnesses,"floors":structure.floors}
    for w,(target,floor) in enumerate(zip(deadlines,structure.floors)):
        if target<floor and target<model.evidence_floor(w):
            return result | {"status":"INFEASIBLE","obstruction":{"kind":"PHYSICAL","world":w,
                              "deadline":target,"evidence_floor":model.evidence_floor(w)}}
    starts = []
    for w,row in enumerate(bounds):
        realized = []
        for i,(o,t) in enumerate(zip(model.operations,row)):
            fixed_invalid = o.fixed is not None and o.fixed>t
            if fixed_invalid or t!=inf and t<model.release(w,i):
                return result | {"status":"INFEASIBLE","obstruction":{"kind":"PHYSICAL","world":w,"operation":i,
                              "latest":t,"release":model.release(w,i),"fixed":o.fixed,
                              "forcing":None if witnesses is None else witnesses[w][i]}}
            realized.append(o.fixed if o.fixed is not None else t)
        starts.append(tuple(realized))
    starts = tuple(starts)
    metrics = physical(model,starts,deadlines=deadlines,budgets=False,delta=structure.separation)
    result |= metrics | {"starts":starts}
    if model.budget is not None:
        for w,cost in enumerate(metrics["spend"]):
            for j,(paid,cap) in enumerate(zip(cost,model.budget)):
                if paid>cap:
                    must = model.charge(model.worlds[w].required)[j]
                    return result | {"status":"INFEASIBLE","obstruction":{"kind":"BUDGET","world":w,"coordinate":j,
                                     "mandatory":must,"extra":paid-must,"total":paid,"cap":cap,"excess":paid-cap,
                                     "forcing":tuple((i,None if witnesses is None else witnesses[w][i])
                                                     for i in metrics["extra"][w] if model.operations[i].costs[j])}}
    return result | {"status":"FEASIBLE","obstruction":None}
