"""Independent original-instance reconstruction, physical replay and checks."""

from collections import defaultdict
from dataclasses import asdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
import json
from math import lcm

from .gated_tail_bruteforce import replay
from .gated_tail_model import TailGraph


def canonical_json(value):
    def convert(o):
        if isinstance(o, Q):
            return str(o)
        if isinstance(o, (set, frozenset)):
            return sorted(o)
        raise TypeError(type(o))
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=convert)


def fingerprint(value):
    return sha256(canonical_json(value).encode()).hexdigest()


def costs(graph, identities):
    vectors = getattr(graph, "vectors", ())
    if vectors:
        return tuple(sum(vectors[i][j] for i in identities) for j in range(len(vectors[0])))
    count = len(graph.budgets)-1 if graph.budgets else 1+max(o.actor for o in graph.operations)
    ops = tuple(graph.operations[i] for i in identities)
    accum = [0]*(count+1)
    for op in ops:
        accum[0] += op.charge
        accum[op.actor+1] += op.charge
    return tuple(accum)


def caps_fit(cost, caps):
    return caps is None or all(a <= b for a,b in zip(cost,caps,strict=True))


def schedule(graph, world_index, selected, variant, *, known=False, capacity=False):
    """Verify actual earliest starts from original operation and guard metadata."""
    required = graph.worlds[world_index].required
    selected = set(selected)
    wanted = required | selected
    finish, starts = {}, {}
    for i in sorted(wanted):
        op = graph.operations[i]
        if not set(op.parents) <= finish.keys():
            raise ValueError("Selected identity misses a necessary predecessor")
        early = i in selected and op.early
        floor = graph.tau if op.gated and not early else 0
        if variant == "adopted" and any(graph.operations[j].gated for j in op.parents):
            floor = graph.tau
        t = max(floor, *(finish[j] for j in op.parents)) if op.parents else floor
        if i in selected and (not early or t >= graph.tau or (known and i not in required)):
            raise ValueError("Claimed pre-reveal start is physically impossible")
        starts[i] = t
        finish[i] = t+op.duration
    expenditure = costs(graph, wanted)
    if not caps_fit(expenditure, graph.budgets):
        raise ValueError("Physical replay exceeds the budget")
    peak = {}
    if capacity:
        events = defaultdict(list)
        for i in wanted:
            events[starts[i]].append((graph.operations[i].pool, 1))
            events[finish[i]].append((graph.operations[i].pool, -1))
        inflight = defaultdict(int)
        peak["workers"] = 0
        for t in sorted(events):
            for pool,delta in events[t]:
                inflight[pool]+=delta
            peak["workers"] = max(peak["workers"],sum(inflight.values()))
            for pool,n in inflight.items():
                key = str(pool)
                peak[key] = max(peak.get(key,0),n)
        peak["feasible"] = ((graph.workers is None or peak["workers"]<=graph.workers)
                            and (graph.capacities is None or
                                 all(peak.get(str(i),0)<=c for i,c in enumerate(graph.capacities))))
    return {"time":max(finish[i] for i in required), "starts":tuple(starts.items()),
            "paid":tuple(sorted(wanted)), "cost":expenditure, "peak":peak}


def reconstruct(graph, variant):
    """Obtain release floors and tail classes from successors in the original DAG."""
    ops = graph.operations
    tau = graph.tau
    probabilities = graph.probabilities()
    successor = [set() for _ in ops]
    for i,op in enumerate(ops):
        for j in op.parents:
            successor[j].add(i)
    groups, benefit, base, delayed = [], [], [], []
    waste = [Q(op.charge) for op in ops]
    tails_by_world = []
    for probability,world in zip(probabilities,graph.worlds):
        required = world.required
        tails, e, e_gated = {}, {}, {}
        for i in sorted(required):
            op = ops[i]
            adopt = variant=="adopted" and any(ops[j].gated for j in op.parents)
            e[i] = op.duration + max([tau if adopt or (op.gated and not op.early) else 0,
                                      *(e[j] for j in op.parents)])
            e_gated[i] = op.duration + max([tau if op.gated or adopt else 0,
                                            *(e_gated[j] for j in op.parents)])
            waste[i] -= probability * op.charge
        for i in sorted(required,reverse=True):
            tails[i] = ops[i].duration + max((tails[j] for j in successor[i] if j in required),default=0)
        lower, upper = max(e.values()),max(e_gated.values())
        by_height = defaultdict(list)
        for i in sorted(required):
            if ops[i].early and tau+tails[i]>lower:
                by_height[tau+tails[i]].append(i)
        heights = sorted(by_height,reverse=True)
        groups.append(tuple(tuple(by_height[h]) for h in heights))
        benefit.append(tuple(probability*(a-b) for a,b in zip(heights,[*heights[1:],lower])))
        if sum(benefit[-1]) != probability*(upper-lower):
            raise ValueError("Independent levels do not span removable latency")
        base.append(lower)
        delayed.append(upper)
        tails_by_world.append(tuple(sorted(tails.items())))
    return {"groups":tuple(groups),"benefit":tuple(benefit),"waste":tuple(waste),"base":tuple(base),
            "delayed":tuple(delayed),"tails":tuple(tails_by_world),"probabilities":probabilities}


def certify_flow(graph, variant, certificate, data):
    ids = sorted({i for row in data["groups"] for group in row for i in group})
    index = dict(zip(ids, range(2,len(ids)+2)))
    finite = [(node,1,graph.charge_weight*data["waste"][i]) for i,node in index.items()
              if graph.charge_weight*data["waste"][i]]
    implied = []
    levels = {}
    node = 2+len(ids)
    for k,row in enumerate(data["groups"]):
        for j,g in enumerate(row):
            finite.append((0,node,data["benefit"][k][j]))
            implied.extend((node,index[i]) for i in g)
            if j:
                implied.append((node,node-1))
            levels[k,j]=node
            node += 1
    scale = lcm(*(Q(value).denominator for _,_,value in finite))
    removable = sum(map(sum,data["benefit"]))
    inf = int(removable*scale)+1
    expected = tuple([(u,v,int(c*scale)) for u,v,c in finite]+[(u,v,inf) for u,v in implied])
    if (certificate.graph != graph.name or certificate.variant != variant or certificate.network!="compact"
            or certificate.nodes!=node or certificate.scale!=scale or certificate.edges!=expected
            or len(certificate.flow)!=len(expected)):
        raise ValueError("Flow network does not follow from original thresholds")
    divergence = [0]*node
    residual = [[] for _ in divergence]
    for (u,v,cap),f in zip(expected,certificate.flow):
        if not 0<=f<=cap:
            raise ValueError("Flow outside capacity")
        divergence[u]+=f
        divergence[v]-=f
        if cap>f:
            residual[u].append(v)
        if f:
            residual[v].append(u)
    seen,queue = {0},[0]
    for u in queue:
        for v in residual[u]:
            if v not in seen:
                seen.add(v)
                queue.append(v)
    minimum = Q(divergence[0],scale)
    if (1 in seen or seen!=set(certificate.source_side) or any(divergence[2:]) or divergence[1]!=-divergence[0]
            or minimum!=certificate.cut or removable-minimum!=certificate.phi or removable!=certificate.R
            or tuple(i for i,n in index.items() if n in seen)!=certificate.operations
            or tuple(k for k,n in levels.items() if n in seen)!=certificate.levels):
        raise ValueError("Flow conservation, residual cut, or minimal closure failed")
    return removable,minimum


def verify(graph, variant, row, flow, *, independent_optimum=None, include=False, require_proof=True):
    model_hash = fingerprint({"model":asdict(graph),"semantics":variant})
    calculated = reconstruct(graph,variant)
    removable, cut = certify_flow(graph,variant,flow,calculated)
    selected = row["selected_early_identities"]
    if tuple(sorted(set(selected))) != selected or any(type(i) is not int or not 0<=i<len(graph.operations) for i in selected):
        raise ValueError("Invalid selection")
    schedules = tuple(schedule(graph,w,selected,variant) for w in range(len(graph.worlds)))
    for t in schedules[1:]:
        early = tuple((i,s) for i,s in t["starts"] if s<graph.tau)
        if early != tuple((i,s) for i,s in schedules[0]["starts"] if s<graph.tau):
            raise ValueError("Nonanticipativity violated")
    p = calculated["probabilities"]
    mandatory = sum(v*costs(graph,w.required)[0] for v,w in zip(p,graph.worlds))
    charge = sum(v*t["cost"][0] for v,t in zip(p,schedules))
    latency = sum(v*t["time"] for v,t in zip(p,schedules))
    expected = latency + graph.charge_weight*charge
    v0 = sum(v*t for v,t in zip(p,calculated["delayed"]))+graph.charge_weight*mandatory
    w1 = v0-removable
    loose = w1+cut
    levels = []
    chosen = set(selected)
    for prefixes in calculated["groups"]:
        earned = 0
        for group in prefixes:
            if not chosen.issuperset(group):
                break
            earned += 1
        levels.append(earned)
    is_exact = row["status"] == "OPTIMAL"
    if row["status"] not in {"OPTIMAL","FEASIBLE_WITH_BOUND"}:
        raise ValueError("Unsupported certificate status")
    if is_exact and independent_optimum is not None and expected != independent_optimum:
        raise ValueError("Independent optimizer disagrees with claim")
    if independent_optimum is not None and not loose<=independent_optimum<=expected:
        raise ValueError("Independent optimum outside reported objective bounds")
    if expected < loose:
        raise ValueError("Feasible objective is below the verified relaxation")
    bound_matches = expected == loose
    independent_matches = independent_optimum is not None and independent_optimum == expected
    if is_exact and require_proof and not (bound_matches or independent_matches):
        raise ValueError("Optimality is unproved by replay and the verified loose-budget bound")
    fixed = {"instance_id":graph.name,"model_variant":variant,"expected_evidence_time":latency,
             "expected_required_charge":mandatory,"expected_extra_charge":charge-mandatory,
             "expected_total_charge":charge,"objective":expected,"objective_upper_bound":expected,
             "objective_lower_bound":expected if is_exact else loose,"incumbent_net_benefit":v0-expected,
             "absolute_gap":0 if is_exact else expected-loose,
             "maximum_net_benefit":v0-expected if is_exact else None,
             "I_budget":expected-w1 if is_exact else None,"I_loose":cut,
             "budget_induced_information_gap":expected-loose if is_exact else None,
             "v0":v0,"w0":v0,"w1":w1,"loose_budget_optimum":loose,"removable":removable,
             "attained_levels":tuple(levels),"per_world_paid_identities":tuple(t["paid"] for t in schedules),
             "per_world_budget_usage":tuple(t["cost"] for t in schedules)}
    if any(row.get(k)!=v for k,v in fixed.items()):
        raise ValueError("Physical values, charges, selection, or objective bounds differ from full reconstruction")
    if row["solver"] == "cp_sat":
        raw = row["statistics"]["cp_sat_status"]
        exact_score = row["statistics"]["assignment_gain"]
        if is_exact != (raw=="OPTIMAL") or raw not in {"OPTIMAL","FEASIBLE","UNKNOWN"} or exact_score>v0-expected:
            raise ValueError("Generic termination or integer objective differs")
        if is_exact and exact_score!=v0-expected:
            raise ValueError("Exact generic objective differs")
    evidence = {"original_sha256":model_hash,"proof_sha256":fingerprint(calculated),
                "physical_sha256":fingerprint(schedules),"flow_sha256":fingerprint(asdict(flow)|{
                    "tail_seconds":None,"network_seconds":None,"flow_seconds":None}),
                "equality_from_independent_optimum":is_exact and independent_optimum is not None,
                "verification_status":("OPTIMALITY_PROVED" if bound_matches else
                                       "OPTIMALITY_INDEPENDENTLY_CONFIRMED" if independent_matches else
                                       "OPTIMALITY_BACKEND_REPORTED" if is_exact and row["solver"] == "cp_sat" else
                                       "FEASIBLE_WITH_VALID_BOUND"),
                "verified_objective_lower_bound":expected if independent_matches else loose}
    if include:
        evidence.update({"reconstruction":calculated,"closure_flow":asdict(flow),"world_schedules":schedules})
    return evidence


def check_bundle(graph, variant, row, flow, evidence, independent_optimum):
    rebuilt = verify(graph,variant,row,flow,independent_optimum=independent_optimum)
    if any(evidence.get(k)!=v for k,v in rebuilt.items()):
        raise ValueError("Serialized certificate hash or provenance differs")
    return rebuilt


def physical_catalog(graph, variant):
    """Use original event simulator to enumerate every static early authorization subset."""
    plain = TailGraph(graph.name,graph.operations,graph.worlds)
    early = [i for i,op in enumerate(graph.operations) if op.early]
    probabilities = graph.probabilities()
    mandatory = sum(p*costs(graph,w.required)[0] for p,w in zip(probabilities,graph.worlds))
    result = []
    seen = set()
    for n in range(len(early)+1):
        for subset in combinations(early,n):
            traces = [replay(plain,subset,variant,world_index=w) for w in range(len(graph.worlds))]
            actual = tuple(i for i,t in traces[0].starts if graph.operations[i].gated and t<graph.tau)
            if actual in seen:
                continue
            seen.add(actual)
            usage = tuple(costs(graph,t.paid) for t in traces)
            latency = sum(p*t.time for p,t in zip(probabilities,traces))
            waste = sum(p*u[0] for p,u in zip(probabilities,usage))-mandatory
            result.append((latency,waste,usage,actual))
    return result, 1<<len(early), mandatory


def physical_best(catalog, limits, weight):
    rows,_,required = catalog
    feasible = (x for x in rows if all(caps_fit(u,limits) for u in x[2]))
    best = min(feasible,key=lambda x:(x[0]+weight*x[1],len(x[3]),x[3]),default=None)
    return None if best is None else (best[0]+weight*(best[1]+required), best)
