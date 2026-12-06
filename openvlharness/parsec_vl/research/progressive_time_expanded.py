"""Classical start-by-time closure on a prospectively bounded exact grid."""

from dataclasses import replace
from fractions import Fraction as Q
from math import inf, lcm
from time import perf_counter

from .gated_tail_closure import flow_min_cut
from .progressive_integer_reference import domain
from .progressive_model import separations
from .progressive_oracle import physical


def expanded(model, *, node_limit=35000, arc_limit=400000):
    begin = perf_counter()
    try:
        scale,H = domain(model)
    except OverflowError as error:
        return {"status":"UNSUPPORTED","reason":str(error)}
    n,m = len(model.operations),len(model.worlds)
    variables = m*(n+1)*(H+1)
    arcs_bound = m*(H+1)*(4*n+len(tuple(p for o in model.operations for p in o.parents))+2+
                           max(len(w.required) for w in model.worlds)+n*(m-1))
    if variables>node_limit or arcs_bound>arc_limit:
        return {"status":"UNSUPPORTED","reason":"TIME_EXPANSION_CAP","predicted_variables":variables,
                "conservative_arc_cap":arcs_bound,"horizon":H}
    costedges,arcs = [],[]
    prob = model.mass()
    delta = separations(model)
    d = [int(o.duration*scale) for o in model.operations]

    def x(w,o,t):
        return 2+(w*(n+1)+o)*(H+1)+t

    for w,world in enumerate(model.worlds):
        for i,o in enumerate(model.operations):
            end = x(w,i,H)
            if i in world.required:
                arcs.append((0,end))
            charge = prob[w]*model.penalty*o.costs[0]
            if charge:
                costedges.append((end,1,charge))
            permitted = model.release(w,i)
            legal = H+1 if permitted==inf else int(permitted*scale)
            if o.fixed is not None:
                legal = int(o.fixed*scale)
                arcs.append((0,x(w,i,legal)))
            for t in range(H+1):
                node = x(w,i,t)
                if t<H:
                    arcs.append((node,x(w,i,t+1)))
                if t<legal or any(t<d[p] for p in o.parents):
                    arcs.append((node,1))
                    continue
                arcs.extend((node,x(w,p,t-d[p])) for p in o.parents)
        for t in range(H):
            y = x(w,n,t)
            costedges.append((0,y,prob[w]/scale))
            if any(t<d[i] for i in world.required):
                arcs.append((y,1))
            else:
                arcs.extend((y,x(w,i,t-d[i])) for i in world.required)
        for v in range(w):
            for t in range(min(int(delta[w][v]*scale),H+1)):
                for i in range(n):
                    a,b = x(w,i,t),x(v,i,t)
                    arcs.extend(((a,b),(b,a)))
    multiplier = lcm(*(Q(c).denominator for _,_,c in costedges))
    high = 1+sum(int(c*multiplier) for _,_,c in costedges)
    edges = [(a,b,int(c*multiplier)) for a,b,c in costedges]+[(a,b,high) for a,b in arcs]
    built = perf_counter()
    cost,side,_ = flow_min_cut(2+variables,edges)
    ended = perf_counter()
    if cost>=high:
        return {"status":"INFEASIBLE","reason":"PHYSICAL_IMPLICATIONS"}
    table = tuple(tuple(next((Q(t,scale) for t in range(H+1) if x(w,i,t) in side),inf) for i in range(n))
                  for w in range(m))
    value = physical(replace(model,budget=None),table)
    if value["objective"]!=Q(cost,multiplier):
        raise AssertionError("Time-expanded objective and physical replay differ")
    return {"status":"OPTIMAL","objective":value["objective"],"starts":table,"variables":variables,
            "arcs":len(edges),"horizon":H,"construction_s":built-begin,"optimization_s":ended-built,
            "end_to_end_s":perf_counter()-begin}
