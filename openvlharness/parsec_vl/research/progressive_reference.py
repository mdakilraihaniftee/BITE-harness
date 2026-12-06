"""Independent finite-grid and observable event policy enumeration."""

from fractions import Fraction as Q
from itertools import combinations
from math import inf, lcm
from time import perf_counter

from .progressive_model import fits, separations


class SearchLimit(Exception):
    pass


def exhaustive(model, deadlines, *, maximum=1000000):
    """Enumerate scaled physical starts directly and take their pointwise maximum."""
    times = [t for w in model.worlds for t in w.releases if t is not None]
    times.extend(t for t,_ in model.calendar())
    times.extend(o.duration for o in model.operations)
    times.extend(o.fixed for o in model.operations if o.fixed is not None)
    scale = lcm(*(Q(t).denominator for t in (*times,*deadlines)))
    end = int(max(deadlines)*scale)
    delta = separations(model)
    m,n = len(model.worlds),len(model.operations)
    available = []
    duration = tuple(int(o.duration*scale) for o in model.operations)
    greatest = None
    total,affordable,visits = 0,0,0

    def local(w,i,row):
        nonlocal visits
        visits += 1
        if visits>maximum:
            raise SearchLimit
        if i==n:
            yield row
            return
        o = model.operations[i]
        world = model.worlds[w]
        if i not in world.required:
            yield from local(w,i+1,(*row,inf))
        floor = max(model.release(w,i)*scale,max((row[p]+duration[p] for p in o.parents),default=0))
        upper = int(deadlines[w]*scale)-duration[i] if i in world.required else end
        if floor==inf:
            return
        domain = (int(o.fixed*scale),) if o.fixed is not None else range(int(floor),upper+1)
        for t in domain:
            if floor<=t<=upper:
                yield from local(w,i+1,(*row,t))

    def recur(current):
        nonlocal greatest,total,affordable,visits
        w = len(current)
        if w==m:
            total += 1
            if greatest is None:
                greatest = current
            else:
                greatest = tuple(tuple(map(max,zip(a,b))) for a,b in zip(greatest,current))
            affordable += all(fits(model.charge(i for i,t in enumerate(row) if t!=inf),model.budget) for row in current)
            return
        for row in available[w]:
            visits += 1
            if visits>maximum:
                raise SearchLimit
            if all(a==b or min(a,b)>=delta[w][v]*scale
                   for v,prior in enumerate(current) for a,b in zip(row,prior)):
                recur((*current,row))

    try:
        available = [tuple(local(w,0,())) for w in range(m)]
        recur(())
    except SearchLimit:
        return {"status":"LIMIT_REACHED","visits":visits,"legal_tables":total}
    table = None if greatest is None else tuple(tuple(inf if t==inf else Q(t,scale) for t in row) for row in greatest)
    return {"status":"EXACT","legal_tables":total,"affordable_tables":affordable,"visits":visits,"greatest":table}


def event_search(model, *, seconds=1, states=20000):
    """Enumerate decisions before branching, using observable completion events."""
    before = perf_counter()
    calendar = model.calendar()
    m,n = len(model.worlds),len(model.operations)
    prob = model.mass()
    cache = {}
    counts = 0
    releases = tuple(tuple(model.release(w,i) for i in range(n)) for w in range(m))
    all_required = tuple(w.required for w in model.worlds)

    def visit(worlds,t,row):
        nonlocal counts
        key = worlds,t,row
        if key in cache:
            return cache[key]
        counts += 1
        if counts>states or perf_counter()-before>seconds:
            raise SearchLimit
        for date,blocks in reversed(calendar):
            if date<=t:
                grouped = {}
                for w in worlds:
                    grouped.setdefault(blocks[w],[]).append(w)
                if len(grouped)>1:
                    results = [visit(tuple(group),t,row) for group in grouped.values()]
                    return sum(results) if all(x is not None for x in results) else None
                break
        forced = {i for i,o in enumerate(model.operations) if o.fixed==t}
        row = tuple(t if i in forced else x for i,x in enumerate(row))
        done = tuple(x+o.duration for x,o in zip(row,model.operations))
        paid = frozenset(i for i,x in enumerate(row) if x!=inf)
        if all(all(done[i]<=t for i in all_required[w]) for w in worlds):
            charged = model.charge(paid)[0]
            return sum(prob[w]*(max((done[i] for i in all_required[w]),default=0)+model.penalty*charged) for w in worlds)
        relevant = set.union(set(),*(set(all_required[w]) for w in worlds))
        readiness = tuple(max(*(releases[w][i] for w in worlds),*(done[p] for p in o.parents),0)
                          for i,o in enumerate(model.operations))
        ready = [i for i in sorted(relevant-paid) if model.operations[i].fixed is None and readiness[i]<=t]
        best = None
        for size in reversed(range(len(ready)+1)):
            for action in combinations(ready,size):
                spend = paid.union(action)
                if any(not fits(model.charge(spend|all_required[w]),model.budget) for w in worlds):
                    continue
                updated = tuple(t if i in action else x for i,x in enumerate(row))
                future = [x+o.duration for x,o in zip(updated,model.operations) if t<x+o.duration<inf]
                future.extend(date for date,_ in calendar if date>t)
                future.extend(o.fixed for o in model.operations if o.fixed is not None and o.fixed>t)
                future.extend(readiness[i] for i in relevant-spend if t<readiness[i]<inf)
                if future:
                    candidate = visit(worlds,min(future),updated)
                    if candidate is not None and (best is None or candidate<best):
                        best = candidate
        cache[key] = best
        return best

    try:
        objective = visit(tuple(range(m)),0,(inf,)*n)
    except SearchLimit:
        return {"status":"LIMIT_REACHED","states":counts,"seconds":perf_counter()-before}
    return {"status":"EXACT" if objective is not None else "INFEASIBLE","objective":objective,
            "states":counts,"seconds":perf_counter()-before}
