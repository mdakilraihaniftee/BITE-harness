"""Checkpointed CPU experiments for the gated-tail structural theorem."""

import json
import os
import tracemalloc
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, is_dataclass, replace
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter

from .experiments import checkpoint, digest, json_bytes, save
from .gated_tail_audit import check_profile, require, verify_closure
from .gated_tail_bruteforce import event_values, expected, subset_optimum
from .gated_tail_budget import budgeted, clique_instance, knapsack_instance
from .gated_tail_cases import build, contention, witnesses
from .gated_tail_closure import solve, thresholds
from .gated_tail_model import TailGraph, TailOperation, TailWorld
from .gated_tail_parametric import frontier

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT/"docs/icaps2027/gated_tail_closure"
VARIANTS = ("private","adopted")
MODULES = ("gated_tail_study.py","gated_tail_model.py","gated_tail_closure.py","gated_tail_bruteforce.py",
           "gated_tail_audit.py","gated_tail_cases.py","gated_tail_parametric.py","gated_tail_budget.py",
           "reference.py","matched_reference.py","experiments.py")


def serial(value):
    if isinstance(value,Q):
        return str(value)
    if is_dataclass(value):
        return serial(asdict(value))
    if isinstance(value,dict):
        return {str(k):serial(v) for k,v in value.items()}
    if isinstance(value,(set,frozenset)):
        return [serial(v) for v in sorted(value)]
    if isinstance(value,(tuple,list)):
        return [serial(v) for v in value]
    return value


def run_stage(run,stage,jobs,worker,workers,*,extra_sources=()):
    protocol = run/"protocol.json"
    frozen = json.loads(protocol.read_bytes())
    dest = run/stage
    sources = [Path(__file__).parent/file for file in MODULES] + list(extra_sources)
    identity = {"protocol":digest(protocol.read_bytes()),"stage":stage,
                "code":{p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in sources},
                "instances":{job[0].name:digest(json_bytes(serial(job[0]))) for job in jobs}}
    key = digest(json_bytes(identity))
    index = dest/"identity.json"
    if index.exists() and json.loads(index.read_bytes()) != {"fingerprint":key,**identity}:
        raise ValueError(f"Checkpoint identity changed for {stage}")
    if not index.exists():
        save(index,{"fingerprint":key,**identity})

    def consume():
        return [checkpoint(dest/"raw"/f"{g.name}.json",key,g,lambda _: serial(worker(job,frozen)))
                for job in jobs for g in [job[0]]]

    if workers == 1:
        rows = consume()
    else:
        with ProcessPoolExecutor(workers) as pool:
            futures = {args[0].name:pool.submit(worker,args,frozen) for args in jobs
                       if not (dest/"raw"/f"{args[0].name}.json").exists()}
            rows = [checkpoint(dest/"raw"/f"{g.name}.json",key,g,lambda _: serial(futures[g.name].result()))
                    for args in jobs for g in [args[0]]]
    result = {"fingerprint":key,"rows":rows}
    save(dest/"results.json",result)
    print(f"{stage}: {len(rows)} verified records",flush=True)
    return result


def comparison(args, p):
    graph, full, profile = args
    out = {}
    for variant in VARIANTS:
        compact = solve(graph,variant)
        dense = solve(graph,variant,compact=False)
        _, trace = expected(graph,compact.operations,variant)
        verify_closure(graph,compact,trace)
        _, dense_trace = expected(graph,dense.operations,variant)
        verify_closure(graph,dense,dense_trace)
        v, subset, count = subset_optimum(graph,variant)
        require((compact.v1,compact.cut,compact.phi,compact.v0,compact.w0,compact.w1) ==
                (dense.v1,dense.cut,dense.phi,dense.v0,dense.w0,dense.w1),f"{graph.name} dense/compact disagreement")
        require(v==compact.v1 and subset==set(compact.operations),f"{graph.name} independent subset disagreement")
        brief = {"v0":compact.v0,"v1":compact.v1,"w0":compact.w0,"w1":compact.w1,"R":compact.R,
                 "phi":compact.phi,"cut":compact.cut,"operations":compact.operations,"levels":compact.levels,
                 "required_charge":compact.required_charge,"expected_waste":compact.expected_waste,
                 "dense_edges":len(dense.edges),"compact_edges":len(compact.edges),"nodes":compact.nodes,
                 "trace":trace,"subset_cases":count,"subset_value":v,
                 "evidence_time":sum(p * t.time for p,t in zip(graph.probabilities(),trace)),
                 "expenditure":sum(p * t.expenditure[0] for p,t in zip(graph.probabilities(),trace)),
                 "theorem_variant":variant,"solver_status":"EXACT","certificate_verification_status":"VERIFIED",
                 "lambda":graph.charge_weight,"gate_time":graph.tau,"dense_v1":dense.v1}
        if profile:
            frozen_levels = thresholds(graph,variant)
            grid=[]
            for charge in p["grid"]:
                point=solve(graph,variant,penalty=charge,precomputed=frozen_levels)
                grid.append({"penalty":Q(charge),"phi":point.phi,"cut":point.cut,"operations":point.operations})
            check_profile(grid)
            brief["grid"]=grid
        if full:
            brief.update({"certificate":compact,"dense_certificate":dense,"frontier":frontier(graph,variant)})
        out[variant]=brief
    return {"name":graph.name,"operations":len(graph.operations),"worlds":len(graph.worlds),
            "assumptions":list(graph.errors()),"variants":out}


def compare_event(args,p):
    (graph,)=args
    families={}
    for variant in VARIANTS:
        closed=solve(graph,variant)
        values,status,work=event_values(graph,variant,p["event_limit"])
        for key,value in values.items():
            if status[key] == "EXACT":
                require(value == getattr(closed,key),f"Dynamic reference disagrees on {graph.name} {variant} {key}")
        families[variant]={"values":values,"statuses":status,"work":work,
                           "closure":{key:getattr(closed,key) for key in values}}
    return {"name":graph.name,"graph":graph,"variants":families}


def budget_case(args,p):
    graph,weights,profits,limit=args
    result=budgeted(graph)
    reference,_,count=subset_optimum(graph,"private")
    require(reference==result["objective"],"Budget DP and exhaustive feasibility differ")
    value,traces=expected(graph,result["selected"],"private")
    require(value==reference,"Budget DP does not replay")
    if weights:
        gain=max(sum(profits[i] for i in comb) for k in range(len(weights)+1)
                 for comb in combinations(range(len(weights)),k) if sum(weights[i] for i in comb)<=limit)
        v0=expected(graph,(),"private")[0]
        require(v0-value==Q(gain,sum(profits)+1),"Incorrect knapsack translation")
    return {"name":graph.name,"kind":"integer-knapsack" if weights else "unit-world-disjoint","spec":graph,
            "inputs":{"weights":weights,"profits":profits,"cap":limit},"result":result,
            "reference":reference,"subset_cases":count,"world_traces":traces}


def budget_jobs(p):
    rng=Random(p["seed_budget"])
    for idx in range(p["budget_validation"]):
        n=rng.randint(3,7)
        if idx%2:
            weights=tuple(rng.randint(1,7) for _ in range(n))
            profits=tuple(rng.randint(1,20) for _ in range(n))
            limit=rng.randint(1,sum(weights))
            yield knapsack_instance(weights,profits,limit,name=f"budget-{idx:03}"),weights,profits,limit
        else:
            ops=[TailOperation("reveal",rng.randint(1,6))]
            ws=[]
            for _ in range(2+idx%3):
                first=len(ops)
                for i in range(rng.randint(1,3)):
                    ops.append(TailOperation(f"branch-{len(ops)}",rng.randint(1,6),parents=(len(ops)-1,)
                                              if i and rng.randrange(2) else (),gated=True,early=True))
                ws.append(TailWorld(rng.randint(1,9),frozenset({0,*range(first,len(ops))})))
            limit=rng.randint(max(len(w.required) for w in ws),len(ops))
            yield TailGraph(f"budget-{idx:03}",tuple(ops),tuple(ws),rng.choice((0,1,4)),budgets=(limit,limit)),(),(),limit


def hardness_case(args,p):
    graph,vertices,edges,k=args
    v,_,count=subset_optimum(graph,"private")
    baseline=expected(graph,(),"private")[0]
    subsets=[set(x) for size in range(k+1) for x in combinations(vertices,size)]
    max_edges=max(sum({u,w}<=s for u,w in edges) for s in subsets)
    threshold=baseline-Q(k*(k-1)//2,len(edges)+1)
    improvement=baseline-v
    require(improvement==Q(max_edges,len(edges)+1),"Incorrect shared-hardness objective")
    require((v<=threshold)==(max_edges==k*(k-1)//2),"Incorrect CLIQUE decision equivalence")
    return {"name":graph.name,"n":len(vertices),"edges":edges,"k":k,"graph":graph,"value":v,
            "gain":improvement,"subset_cases":count,"clique":v<=threshold,"threshold":threshold,"induced_edges":max_edges}


def hardness_jobs(p):
    rng=Random(p["seed_hardness"])
    for idx in range(p["hardness_validation"]):
        n=rng.randint(4,8)
        edges=tuple((i,j) for i,j in combinations(range(n),2) if (j==i+1 or rng.random()<.38))
        k=rng.randint(2,n)
        yield clique_instance(edges,k,name=f"hardness-{idx:03}"),tuple(range(n)),edges,k


def scaling_case(args,p):
    (graph,)=args
    times=[]
    order=(True,False,False,True,True,False) if len(graph.operations)%3 else (False,True,True,False,False,True)
    objectives=set()
    for compact in order:
        start=perf_counter()
        sol=solve(graph,"private",compact=compact)
        elapsed=perf_counter()-start
        start=perf_counter()
        _,traces=expected(graph,sol.operations,"private")
        verify_closure(graph,sol,traces)
        verify_time=perf_counter()-start
        objectives.add(sol.v1)
        times.append({"network":sol.network,"elapsed":elapsed,"tails":sol.tail_seconds,"construction":sol.network_seconds,
                      "flow":sol.flow_seconds,"verification":verify_time,"edges":len(sol.edges),"nodes":sol.nodes})
    require(len(objectives)==1,"Scaling dense and compact results differ")
    memory={}
    for compact in (False,True):
        tracemalloc.start()
        sol=solve(graph,"private",compact=compact)
        _,peak=tracemalloc.get_traced_memory()
        tracemalloc.stop()
        memory[sol.network]=peak
    return {"name":graph.name,"operations":len(graph.operations),"worlds":len(graph.worlds),"timings":times,
            "peak_bytes":memory,"objective":objectives.pop(),"machine_load":os.getloadavg(),"certificate":sol,
            "worlds_replayed":len(graph.worlds)}


def stage(run,name,workers):
    p=json.loads((run/"protocol.json").read_bytes())
    if name=="witnesses":
        return run_stage(run,name,[(g,True,True) for g in witnesses()],comparison,1)
    if name in ("development","falsification"):
        key = "development" if name=="development" else "falsification"
        jobs=[(build(p[f"seed_{key}"],i,prefix=key), name=="development",True) for i in range(p[f"{key}_count"])]
        return run_stage(run,name,jobs,comparison,workers)
    if name=="exact_reference":
        jobs=[(build(p["seed_event_reference"],i,prefix="event",maximum=5),) for i in range(p["event_reference_count"])]
        return run_stage(run,name,jobs,compare_event,workers)
    if name=="budgeted":
        return run_stage(run,name,list(budget_jobs(p)),budget_case,workers)
    if name=="hardness":
        return run_stage(run,name,list(hardness_jobs(p)),hardness_case,workers)
    if name=="scaling":
        return run_stage(run,name,[(build(p["seed_scaling"],j,size=n,worlds=m,prefix="scale"),)
                        for j,(n,m) in enumerate((n,m) for n in p["scaling_sizes"] for m in p["scaling_worlds"])],
                         scaling_case,1)
    raise ValueError(f"Unknown stage: {name}")
