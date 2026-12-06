"""Reconstruct progressive proofs independently from the original declarations."""

from dataclasses import replace
from fractions import Fraction as Q
from itertools import product
from math import inf, lcm, prod

from .gated_tail_budget_certificate import fingerprint
from .progressive_model import gated_baseline, record
from .progressive_oracle import completion, physical, propagate


def structural_data(model):
    corrections = model.errors()
    if corrections:
        raise ValueError(corrections)
    n,m = len(model.operations),len(model.worlds)
    successors = tuple(tuple(i for i,a in enumerate(model.operations) if p in a.parents) for p in range(n))
    tails = []
    for w in model.worlds:
        tail = [None]*n
        for i in reversed(range(n)):
            if i in w.required:
                tail[i] = model.operations[i].duration+max((tail[k] for k in successors[i] if k in w.required),default=0)
        tails.append(tuple(tail))
    delta = [[inf]*m for _ in range(m)]
    for time,labels in reversed(model.calendar()):
        for v in range(m):
            for w in range(v):
                if labels[w]!=labels[v]:
                    delta[v][w]=delta[w][v]=time
    floors = tuple(max(model.evidence_floor(w),max((tails[w][i]+min(delta[v][w],model.release(v,i))
                        for i in x.required for v in range(m)),default=0)) for w,x in enumerate(model.worlds))
    base = completion(model,gated_baseline(model))
    candidates = []
    for w,world in enumerate(model.worlds):
        values = {floors[w],base[w]}
        for v,other in enumerate(model.worlds):
            for i in world.required-model.essential(v):
                t = tails[w][i]+delta[w][v]
                if floors[w]<=t<=base[w]:
                    values.add(t)
        candidates.append(tuple(sorted(values,reverse=True)))
    return {"tails":tuple(tails),"separation":tuple(map(tuple,delta)),"floors":floors,
            "baseline":base,"candidates":tuple(candidates)}


def prove_deadline(model,D):
    """Propagated deadline proof including independently reconstructed forcing sources."""
    data = structural_data(model)
    bounds = propagate(model,D)
    witnesses = []
    for v,row in enumerate(bounds):
        forced = []
        for i,q in enumerate(row):
            valid = [(w,D[w]-data["tails"][w][i],split)
                     for w,split in enumerate(data["separation"][v]) if i in model.worlds[w].required
                     and D[w]-data["tails"][w][i]<split]
            witness = min(valid,key=lambda x:(x[1],x[0]),default=None)
            if (witness[1] if witness is not None else inf)!=q:
                raise ValueError("Forcing witnesses disagree with independent backward bounds")
            forced.append(witness)
        witnesses.append(tuple(forced))
    if any(t<f for t,f in zip(D,data["floors"])):
        return data | {"bounds":bounds,"witnesses":tuple(witnesses),"status":"PHYSICALLY_INFEASIBLE"}
    table = tuple(tuple(o.fixed if o.fixed is not None else t for o,t in zip(model.operations,row)) for row in bounds)
    return data | {"bounds":bounds,"witnesses":tuple(witnesses),"starts":table} | physical(model,table,deadlines=D,budgets=False)


def rebuild(model,data, dense):
    levels,add = [],[]
    for w,candidates in enumerate(data["candidates"]):
        deadlines,groups = [candidates[0]],[()]
        past = set()
        for t in candidates[1:]:
            target = data["baseline"][:w]+(t,)+data["baseline"][w+1:]
            q = propagate(model,target)
            now = {(v,i) for v,row in enumerate(q) for i,b in enumerate(row) if b!=inf and i not in model.essential(v)}
            new = tuple(sorted(now-past))
            if not new and len(deadlines)>1:
                deadlines[-1] = t
            else:
                deadlines.append(t)
                groups.append(new)
            past = now
        levels.append(tuple(deadlines))
        add.append(tuple(groups))
    keys = sorted(set().union(*(set(g) for row in add for g in row)))
    ids = dict(zip(keys,range(2,2+len(keys))))
    probability = model.mass()
    finite = [(a,1,probability[v]*model.penalty*model.operations[i].costs[0])
              for (v,i),a in ids.items() if model.penalty*model.operations[i].costs[0]]
    arcs, node_map = [],{}
    number = 2+len(keys)
    R = Q()
    for w,(row,groups) in enumerate(zip(levels,add)):
        cumulative = []
        for k,((before,after),group) in enumerate(zip(zip(row,row[1:]),groups[1:]),1):
            benefit = probability[w]*(before-after)
            finite.append((0,number,benefit))
            R += benefit
            node_map[w,k] = number
            cumulative.extend(group)
            arcs.extend((number,ids[key]) for key in (sorted(cumulative) if dense else group))
            if k>1 and not dense:
                arcs.append((number,number-1))
            number+=1
    scale = lcm(*(Q(c).denominator for _,_,c in finite))
    edge_list = tuple((a,b,int(c*scale)) for a,b,c in finite)+tuple((a,b,int(R*scale)+1) for a,b in arcs)
    return tuple(levels),ids,node_map,number,scale,R,edge_list


def verify_cut(model,proof,data=None):
    data = structural_data(model) if data is None else data
    levels,ids,benefits,n,scale,R,edges = rebuild(model,data,proof["dense"])
    if (proof["nodes"],proof["scale"],proof["edges"])!=(n,scale,edges) or len(proof["flow"])!=len(edges):
        raise ValueError("Original instance implies a different closure network")
    residual = [[] for _ in range(n)]
    balance = [0]*n
    for (u,v,cap),flow in zip(edges,proof["flow"]):
        if type(flow) is not int or not 0<=flow<=cap:
            raise ValueError("Flow exceeds exact capacity")
        balance[u]+=flow
        balance[v]-=flow
        if flow<cap:
            residual[u].append(v)
        if flow:
            residual[v].append(u)
    reachable = {0}
    queue = [0]
    for i in queue:
        for j in residual[i]:
            if j not in reachable:
                queue.append(j)
                reachable.add(j)
    cut = sum(cap for u,v,cap in edges if u in reachable and v not in reachable)
    if (1 in reachable or tuple(sorted(reachable))!=proof["side"] or any(balance[2:])
            or balance[0]!=cut or balance[1]!=-cut or cut!=proof["cut"]):
        raise ValueError("Flow, cut, or inclusion-minimal source side differs")
    indices = [0]*len(levels)
    for (w,k),node in benefits.items():
        if node in reachable:
            indices[w] = k
    deadlines = tuple(row[k] for row,k in zip(levels,indices))
    acquisitions = tuple(pair for pair,node in ids.items() if node in reachable)
    if deadlines!=proof["deadlines"] or acquisitions!=proof["acquisitions"]:
        raise ValueError("Closure projects to different deadlines or acquisitions")
    baseline = sum(p*(t+model.penalty*model.charge(model.essential(w))[0]) for w,(p,t) in enumerate(zip(model.mass(),data["baseline"])))
    lower = baseline-R+Q(cut,scale)
    if lower!=proof["objective"]:
        raise ValueError("Incorrect objective lower bound")
    loose_model = replace(model,budget=None)
    recovered = prove_deadline(loose_model,deadlines)
    if recovered["objective"]!=lower:
        raise ValueError("Cut and original physical objective disagree")
    return lower


def independently_enumerate(model,data,*, cap=40000):
    """Recompute every uncompressed deadline tuple using backward constraints."""
    choices = data["candidates"]
    count = prod(map(len,choices))
    if count>cap:
        return None,count
    best = None
    for D in product(*choices):
        q = propagate(model,D)
        starts = tuple(tuple(t if o.fixed is None else o.fixed for t,o in zip(row,model.operations)) for row in q)
        try:
            value = physical(model,starts,deadlines=D,delta=data["separation"])["objective"]
        except ValueError as invalid:
            if str(invalid)=="Robust pathwise budget violated":
                continue
            raise
        best = value if best is None else min(best,value)
    return best,count


def verify_result(model,row,*, independent=None, audit_enumeration=False, require_proof=True):
    data = structural_data(model)
    lower = verify_cut(model,row["closure"],data)
    measured = physical(model,row["starts"],deadlines=row["deadlines"],delta=data["separation"])
    if any(row["metrics"].get(k)!=v for k,v in measured.items()) or row["upper"]!=measured["objective"]:
        raise ValueError("Physical start table, expenditure or objective differs")
    if row["verified_lower"]!=lower or not lower<=row["upper"]:
        raise ValueError("Incorrect verified lower bound")
    exact = row["status"]=="OPTIMAL"
    if row["status"] not in ("OPTIMAL","FEASIBLE_WITH_BOUND") or row["lower"]!=(row["upper"] if exact else lower):
        raise ValueError("Invalid reported status or interval")
    replay_count = None
    if audit_enumeration:
        count = prod(row["level_counts"])
        stats = row["statistics"]
        if row["method"] in ("basic","enumeration") and (stats.get("candidate_tuples")!=count or
                exact and row["upper"]!=lower and stats.get("covered")!=count):
            raise ValueError("Constrained search coverage is incomplete")
        if independent is None and row["upper"]!=lower:
            independent,replay_count = independently_enumerate(model,data)
    if independent is not None and not lower<=independent<=row["upper"]:
        raise ValueError("Independent optimum contradicts reported interval")
    if exact and independent is not None and independent!=row["upper"]:
        raise ValueError("False optimality claim")
    if exact and require_proof and lower!=row["upper"] and independent!=row["upper"]:
        raise ValueError("Optimality requires a bound match or an independently confirmed optimum")
    disposition = ("OPTIMALITY_PROVED" if lower==row["upper"] else
                   "OPTIMALITY_INDEPENDENTLY_CONFIRMED" if independent==row["upper"] else
                   "OPTIMALITY_BACKEND_REPORTED" if exact and row["backend"]=="OPTIMAL" else
                   "FEASIBLE_WITH_VALID_BOUND")
    return {"disposition":disposition,"feasibility":"FEASIBILITY_VERIFIED","objective":"OBJECTIVE_VERIFIED",
            "verified_lower":lower,"independent_enumeration_tuples":replay_count,
            "instance_sha256":fingerprint(record(model))}
