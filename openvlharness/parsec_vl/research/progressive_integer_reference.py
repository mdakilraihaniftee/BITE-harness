"""Separate CP-SAT models of original execution and reduced closure."""

from fractions import Fraction as Q
from math import lcm, inf
from time import perf_counter

from .gated_tail_integer_reference import INT_SAFE, encode
from .progressive_model import separations
from .progressive_oracle import deadline_oracle, physical


def coefficient(values, limit=None):
    return encode(values,limit)


def domain(model, deadlines=None):
    anchors = [0,*[x for w in model.worlds for x in w.releases if x is not None]]
    anchors.extend(model.release(w,i) for w in range(len(model.worlds)) for i in range(len(model.operations))
                   if model.release(w,i)!=inf)
    anchors.extend(o.fixed+o.duration for o in model.operations if o.fixed is not None)
    anchors.extend(o.fixed for o in model.operations if o.fixed is not None)
    durations = [o.duration for o in model.operations]
    scale = lcm(*(Q(v).denominator for v in (*anchors,*durations,*(deadlines or ()))))
    horizon = int((max(anchors)+sum(durations))*scale)
    if horizon*max(4,2*len(model.operations))>INT_SAFE or any(abs(t*scale)>INT_SAFE for t in deadlines or ()):
        raise OverflowError("Unsafe exact integer time horizon")
    return scale,horizon


def configuration(cp, model, seconds):
    problem = model.validate()
    if problem:
        return None,{"status":"UNSUPPORTED","reason":problem}
    solver = cp.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 918
    solver.parameters.max_time_in_seconds = max(.001,seconds)
    solver.parameters.absolute_gap_limit = 0
    solver.parameters.relative_gap_limit = 0
    status = solver.solve(model)
    return solver,{"status":solver.status_name(status),"raw_status":solver.status_name(status),
                   "statistics":{"optimization_s":solver.wall_time,"branches":solver.num_branches,
                                 "conflicts":solver.num_conflicts}}


def physical_sat(model, *, seconds=3, deadlines=None, build_cap=None):
    """Build directly from physical operations, starts, releases and information."""
    try:
        from ortools.sat.python import cp_model as cp
    except ImportError:
        return {"status":"UNSUPPORTED","reason":"ORTOOLS_UNAVAILABLE"}
    begin = perf_counter()
    try:
        scale,horizon = domain(model,deadlines)
        m,n = len(model.worlds),len(model.operations)
        if build_cap is not None and m*m*n>build_cap:
            return {"status":"UNSUPPORTED","reason":"PROSPECTIVE_PHYSICAL_MODEL_SIZE_CAP"}
        c = cp.CpModel()
        started, exists = [],[]
        targets, terms, variables = [],[],[]
        durations = tuple(int(o.duration*scale) for o in model.operations)
        for w,world in enumerate(model.worlds):
            sx = [c.new_int_var(0,horizon,f"s{w}_{i}") for i in range(n)]
            zx = [c.new_bool_var(f"z{w}_{i}") for i in range(n)]
            evidence = c.new_int_var(0,horizon,f"T{w}")
            c.add_max_equality(evidence,[sx[i]+durations[i] for i in world.required] or [0])
            if deadlines is not None:
                c.add(evidence<=int(deadlines[w]*scale))
            for i,o in enumerate(model.operations):
                release = model.release(w,i)
                if release==inf:
                    c.add(zx[i]==0)
                elif release:
                    c.add(sx[i]>=int(release*scale)).only_enforce_if(zx[i])
                if i in world.required:
                    c.add(zx[i]==1)
                else:
                    c.add(sx[i]<evidence).only_enforce_if(zx[i])
                    c.add(sx[i]==0).only_enforce_if(~zx[i])
                if o.fixed is not None:
                    c.add(sx[i]==int(o.fixed*scale))
                for p in o.parents:
                    c.add_implication(zx[i],zx[p])
                    c.add(sx[i]>=sx[p]+durations[p]).only_enforce_if(zx[i])
            if model.budget is not None:
                for j,b in enumerate(model.budget):
                    (coeff,cap),_ = coefficient((o.costs[j] for o in model.operations),b)
                    c.add(cp.LinearExpr.weighted_sum(zx,coeff)<=cap)
            started.append(sx)
            exists.append(zx)
            targets.append(evidence)
        delta = separations(model)
        for w in range(m):
            for v in range(w):
                t = int(delta[w][v]*scale)
                if not t:
                    continue
                for i in range(n):
                    early = c.new_bool_var(f"before{w}_{v}_{i}")
                    for a in (w,v):
                        z,s = exists[a][i],started[a][i]
                        c.add_implication(early,z)
                        c.add(s<t).only_enforce_if(early)
                        c.add(s>=t).only_enforce_if([z,~early])
                    c.add(started[w][i]==started[v][i]).only_enforce_if(early)
        if deadlines is None:
            for w,p in enumerate(model.mass()):
                variables.extend([targets[w],*exists[w]])
                terms.extend([p/Q(scale),*(p*model.penalty*o.costs[0] for o in model.operations)])
            ints,unit = coefficient(terms)
            variable_bounds = [b for _ in model.worlds for b in (horizon,*([1]*n))]
            if sum(abs(i)*b for i,b in zip(ints,variable_bounds))>INT_SAFE:
                raise OverflowError("Unsafe physical objective domain")
            c.minimize(cp.LinearExpr.weighted_sum(variables,ints))
        built = perf_counter()
        solver,result = configuration(cp,c,seconds)
    except OverflowError as error:
        return {"status":"UNSUPPORTED","reason":str(error)}
    if solver is None:
        return result
    result["statistics"].update({"model_s":built-begin,"variables":len(c.proto.variables),"scale":scale})
    if result["status"] not in ("OPTIMAL","FEASIBLE"):
        return result
    table = tuple(tuple(Q(solver.value(started[w][i]),scale) if solver.value(exists[w][i]) else inf
                        for i in range(n)) for w in range(m))
    metrics = physical(model,table,deadlines=deadlines)
    if deadlines is None and sum(i*solver.value(v) for i,v in zip(ints,variables))/unit!=metrics["objective"]:
        raise AssertionError("Physical comparator integer assignment differs from replay")
    return result | {"starts":table,"deadlines":metrics["completion"],"metrics":metrics}


def package_sat(packages, seconds):
    """Strong optimizer over the same implied deadline/acquisition choices."""
    try:
        from ortools.sat.python import cp_model as cp
    except ImportError:
        return {"status":"UNSUPPORTED","reason":"ORTOOLS_UNAVAILABLE"}
    p = packages
    model = p.structure.model
    begin = perf_counter()
    c = cp.CpModel()
    y,acquire,weights = {},{},{}
    prob = model.mass()
    for w,(times,groups) in enumerate(zip(p.levels,p.introductions)):
        for k,t in enumerate(times[1:],1):
            level = c.new_bool_var(f"y{w}_{k}")
            y[w,k] = level
            weights[level] = prob[w]*(times[k-1]-t)
            if k>1:
                c.add_implication(level,y[w,k-1])
            for v,i in groups[k]:
                if (v,i) not in acquire:
                    x = c.new_bool_var(f"a{v}_{i}")
                    acquire[v,i] = x
                    weights[x] = -prob[v]*model.penalty*model.operations[i].costs[0]
                c.add_implication(level,acquire[v,i])
    try:
        if model.budget is not None:
            for w,world in enumerate(model.worlds):
                essential = model.charge(model.essential(w))
                entries = [(i,x) for (v,i),x in acquire.items() if v==w]
                for j,limit in enumerate(model.budget):
                    (ints,rhs),_ = coefficient((model.operations[i].costs[j] for i,_ in entries),limit-essential[j])
                    c.add(cp.LinearExpr.weighted_sum([x for _,x in entries],ints)<=rhs)
        ints,unit = coefficient(weights.values())
        c.maximize(cp.LinearExpr.weighted_sum(list(weights),ints))
        for v in weights:
            c.add_hint(v,0)
        built = perf_counter()
        solver,result = configuration(cp,c,seconds)
    except OverflowError as error:
        return {"status":"UNSUPPORTED","reason":str(error)}
    if solver is None:
        return result
    result["statistics"].update({"model_s":built-begin,"variables":len(c.proto.variables)})
    if result["status"] not in ("OPTIMAL","FEASIBLE"):
        return result
    levels = [0]*len(model.worlds)
    for (w,k),x in y.items():
        if solver.value(x):
            levels[w] = max(levels[w],k)
    D = tuple(row[k] for row,k in zip(p.levels,levels))
    recovered = deadline_oracle(model,D,structure=p.structure)
    if recovered["status"]!="FEASIBLE":
        raise AssertionError("Generic package assignment violates original constraints")
    baseline = physical(model,p.structure.baseline)["objective"]
    objective = baseline-sum(v*solver.value(x) for v,x in zip(ints,weights))/unit
    if recovered["objective"]>objective or result["status"]=="OPTIMAL" and recovered["objective"]!=objective:
        raise AssertionError("Package comparator objective inconsistent")
    return result | {"starts":recovered["starts"],"deadlines":D,"metrics":recovered}
