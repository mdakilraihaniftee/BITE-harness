"""Integer CP-SAT comparison for compact threshold selection."""

from fractions import Fraction as Q
from math import gcd, lcm
from time import perf_counter

INT_SAFE = (1 << 61) - 1


def encode(coefficients, rhs=None):
    exact = tuple(Q(x) for x in coefficients)
    values = exact if rhs is None else (*exact,Q(rhs))
    scale = lcm(*(v.denominator for v in values))
    ints = tuple(int(v*scale) for v in values)
    common = gcd(*ints) or 1
    reduced = tuple(i//common for i in ints)
    if sum(map(abs,reduced))>INT_SAFE:
        raise OverflowError("Exact coefficient or Boolean linear expression exceeds verified integer range")
    return reduced if rhs is None else (reduced[:-1],reduced[-1]), Q(scale,common)


def integer_solve(p, seconds):
    try:
        from ortools.sat.python import cp_model
    except ImportError:
        return {"status":"UNSUPPORTED","solver":"cp_sat","limitations":["ORTOOLS_UNAVAILABLE"]}
    begin=perf_counter()
    model=cp_model.CpModel()
    operations={i:model.new_bool_var(f"x{i}") for i in p.useful}
    objective=[-p.graph.charge_weight*p.waste[i] for i in operations]
    variables=list(operations.values())
    for world in p.worlds:
        previous=None
        for level,(group,weight) in enumerate(zip(world.groups,world.benefits)):
            y=model.new_bool_var(f"y{world.world}_{level}")
            if previous is not None:
                model.add_implication(y,previous)
            for i in group:
                model.add_implication(y,operations[i])
            previous=y
            objective.append(weight)
            variables.append(y)
    try:
        values,scale=encode(objective)
        for world,limit in zip(p.graph.worlds,p.slack):
            active=tuple(i for i in p.useful if i not in world.required)
            for j,b in enumerate(limit):
                (row,limit_int),_=encode((p.costs[i][j] for i in active),b)
                if active and any(row):
                    model.add(cp_model.LinearExpr.weighted_sum([operations[i] for i in active],row)<=limit_int)
    except OverflowError as error:
        return {"status":"UNSUPPORTED","solver":"cp_sat","limitations":[str(error)]}
    model.maximize(cp_model.LinearExpr.weighted_sum(variables,values))
    for x in variables:
        model.add_hint(x,0)
    invalid=model.validate()
    if invalid:
        raise ValueError(f"Unexpected CP-SAT validation failure: {invalid}")
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=1
    solver.parameters.random_seed=19
    solver.parameters.absolute_gap_limit=0
    solver.parameters.relative_gap_limit=0
    solver.parameters.max_time_in_seconds=max(0.0001,seconds)
    built=perf_counter()
    status=solver.solve(model)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE,cp_model.UNKNOWN):
        raise ValueError(f"CP-SAT returned {solver.status_name(status)} with a feasible zero assignment")
    selected=tuple(i for i,x in operations.items() if solver.value(x)) if status!=cp_model.UNKNOWN else ()
    score=sum(c*solver.value(x) for c,x in zip(values,variables)) if status!=cp_model.UNKNOWN else 0
    bound_policy="matched unconstrained closure; displayed CP-SAT floating bound is not used"
    return {"status":"OPTIMAL" if status==cp_model.OPTIMAL else "FEASIBLE_WITH_BOUND","selected":selected,
            "statistics":{"cp_sat_status":solver.status_name(status),"branches":solver.num_branches,
                          "conflicts":solver.num_conflicts,"model_seconds":built-begin,"optimization_seconds":solver.wall_time,
                          "objective_scale":scale,"assignment_gain":Q(score)/scale,"bound_policy":bound_policy}}
