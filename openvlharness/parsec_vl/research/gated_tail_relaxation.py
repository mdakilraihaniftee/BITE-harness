"""Root-only mappings and matched four-class intervals for retained scheduling DAGs."""

import csv
import json
from dataclasses import asdict, replace
from fractions import Fraction as Q
from pathlib import Path

from .experiments import digest, json_bytes
from .gated_tail_audit import gain, require
from .gated_tail_closure import solve
from .gated_tail_model import TailGraph, TailOperation, TailWorld
from .gated_tail_study import ROOT, run_stage
from .headroom import adopted_ref
from .instances import decode
from .reference import FAIL

CLOSEOUT = ROOT/"outputs/parsec_vl/icaps2027-closeout/run-20261202"
PUB = ROOT/"outputs/parsec_vl/icaps2027-publication/final"


def membership(instance):
    return tuple(frozenset(instance.required(world)) for world in instance.scenarios)


def conformance(instance):
    """Sufficient direct translation, including physical guard and budget checks."""
    ops, support = instance.operations, instance.scenarios
    required = membership(instance)
    failures=[]
    guards = {j for op in ops for j,_ in op.when}
    differing = {i for i in range(len(ops)) if len({w.outcomes[i] for w in support}) > 1}
    if len(guards|differing) > 1:
        failures.append("MULTIPLE_GUARDS_OR_INFORMATION_EVENTS")
    q = min(guards|differing) if guards|differing else 0
    if ops[q].when or ops[q].dependencies or any(q not in r for r in required):
        failures.append("REVELATION_NOT_FIXED_ROOT")
    if len({w.outcomes[q] for w in support}) != len(support):
        failures.append("REVELATION_DOES_NOT_DISTINGUISH_ALL_WORLDS")
    if any(w.durations != support[0].durations for w in support):
        failures.append("WORLD_DEPENDENT_DURATION")
    if any(any(world.outcomes[i]==FAIL and (ops[i].must_succeed or i!=q) for i in r)
           for world,r in zip(support,required)):
        failures.append("REQUIRED_FAILURE_OR_PRIVATE_APPLICABILITY")
    live = set().union(*required)
    order = [q,*sorted(live-{q})]
    remap = {old:i for i,old in enumerate(order)}
    if q not in live or any(j not in remap for i in live for j in ops[i].dependencies):
        return None,tuple(set(failures)|{"UNSUPPORTED_DEPENDENCY_IDENTITY"})
    graph = TailGraph(instance.name,tuple(TailOperation(ops[i].name,support[0].durations[i],ops[i].cost,
        tuple(sorted(remap[j] for j in ops[i].dependencies)),bool(ops[i].when),ops[i].speculative,ops[i].pool,ops[i].actor)
        for i in order),tuple(TailWorld(w.weight,frozenset(remap[i] for i in nodes)) for w,nodes in zip(support,required)),
        instance.cost_weight,instance.workers,instance.capacities,(instance.budget,*instance.actor_budgets))
    failures.extend(graph.errors())
    return (None,tuple(dict.fromkeys(failures))) if failures else (graph,())


def earliest_information(instance):
    worlds = instance.scenarios
    invariant = all(w.durations==worlds[0].durations for w in worlds)
    if invariant:
        earliest = {}
        informative = []
        for i, op in enumerate(instance.operations):
            earliest[i] = worlds[0].durations[i] + max((earliest[j] for j in op.dependencies), default=0)
            if len({w.outcomes[i] for w in worlds}) > 1:
                informative.append(earliest[i])
        if informative:
            required_floor = min(max(earliest[i] for i in world) for world in membership(instance))
            return min(*informative, required_floor), "earliest informative dependency completion, capped by every world's evidence floor"
    # A world-dependent duration can first appear as completion or survival.
    # Neither can differ before the minimum duration of any operation.
    return min(d for w in worlds for d in w.durations),"before earliest possible completion or survival distinction"


def relaxed_graph(instance, *, retain_fixed_guards=True, retain_adoption=False, early=True):
    required = membership(instance)
    common = frozenset.intersection(*required)
    live = sorted(set().union(*required))
    tau, reason = earliest_information(instance)
    index = {i:j for j,i in enumerate(live,1)}
    ops = [TailOperation("relaxed-free-reveal",tau,0)]
    minimum = tuple(map(min,zip(*(w.durations for w in instance.scenarios))))
    for i in live:
        op=instance.operations[i]
        deps=set(op.dependencies)
        if retain_fixed_guards and not (op.speculative and early):
            deps.update(j for j,_ in op.when)
        if retain_adoption:
            deps.update(j for parent in op.dependencies for j,_ in instance.operations[parent].when)
        if any(j not in index or j>=i for j in deps):
            return None,{"status":"UNSUPPORTED_RELAXATION","reason":"unsupported guard prerequisite"}
        gated=i not in common
        # Original early choices are a subset of this permit set, for all
        # operations that can be required in some supported world.
        ops.append(TailOperation(op.name,minimum[i],op.cost,tuple(sorted(index[d] for d in deps)),
                                 gated,gated,op.pool,op.actor))
    if any(op.name==ops[0].name for op in ops[1:]):
        ops[0]=replace(ops[0],name=f"{ops[0].name}-{len(ops)}")
    worlds=tuple(TailWorld(world.weight,frozenset({0,*(index[i] for i in nodes)}))
                 for world,nodes in zip(instance.scenarios,required))
    graph=TailGraph(instance.name,tuple(ops),worlds,instance.cost_weight)
    if graph.errors():
        return None,{"status":"UNSUPPORTED_RELAXATION","reason":graph.errors()}
    tag = "retained-adoption" if retain_adoption else "fixed-guards" if retain_fixed_guards else "drop-guards"
    return graph,{"status":"PROVED_ROOT_MAPPING","relaxation_id":f"earliest-information-{tag}","tau":tau,"information":reason,
                  "duration":"per-operation minimum on supported worlds",
                  "release":"original physically gated non-early operations retain guard edges" if retain_fixed_guards
                  else "drop gate dependencies",
                  "dependence":"retains required activation before prerequisite consumption" if retain_adoption
                    else "private completed outputs; retained physical predecessors",
                  "removed_constraints":["renewable resources","irreversible caps",*([] if retain_adoption else ["adoption delay"])],
                  "cost":"original mandatory identities and charges retained; zero-charge synthetic reveal",
                  "policy_mapping":"THEORY.md#root-relaxation",
                  "operation_mapping":index}


def no_early(instance):
    control = replace(instance,operations=tuple(replace(op,speculative=False) for op in instance.operations))
    source,target = asdict(instance),asdict(control)
    for before,after in zip(source.pop("operations"),target.pop("operations"),strict=True):
        before.pop("speculative")
        after.pop("speculative")
        require(before==after,"Unmatched control operation")
    require(source==target,"Unmatched no-early transformation")
    return control


def deterministic_lower(instance):
    """Independent per-world guard-augmented work and critical path."""
    ws = instance.scenarios
    weight = sum(w.weight for w in ws)
    lower = Q()
    for world in ws:
        required=instance.required(world)
        finished, loads = {}, [0]*len(instance.capacities)
        cost=0
        for i in required:
            op=instance.operations[i]
            deps=set(op.dependencies)|{j for j,_ in op.when}
            d=world.durations[i]
            finished[i]=max((finished[j] for j in deps),default=0)+d
            loads[op.pool]+=d
            cost+=op.cost
        time=max(max(finished.values(),default=0),Q(sum(loads),instance.workers),
                 *(Q(m,n) for m,n in zip(loads,instance.capacities)))
        lower+=Q(world.weight,weight)*(time+instance.cost_weight*cost)
    return lower


def restricted_dispatch(ref,state):
    batch=[]
    for i in ref.ready(state):
        if ref.fits(state,(*batch,i)):
            batch.append(i)
    return tuple(batch)


def result_value(res,ref):
    return res.metrics.objective(ref.instance) if res.metrics is not None else None


def historical_case(args,p):
    instance,pop,prior=args
    model,unsupported=conformance(instance)
    exact=solve(model,"adopted") if model is not None else None
    baseline_data=tuple(Q(prior[k]) for k in ("l1","u1","lp1","up1"))
    prior_l1,u1,lp1,up1=baseline_data
    lower_candidates=[]
    mappings=[]
    for strong, adoption in ((False,False),(True,False),(True,True)):
        relaxation,mapping=relaxed_graph(instance,retain_fixed_guards=strong,retain_adoption=adoption)
        if relaxation is not None:
            lower=solve(relaxation,"private").v1
            require(lower<=u1,"Relaxation above verified NA feasible value")
            mapping["lower"]=lower
            lower_candidates.append(lower)
        mappings.append(mapping)
    l1=max(prior_l1,*lower_candidates) if lower_candidates else prior_l1
    if exact:
        require(l1<=exact.v1<=u1,"Direct translated exact value outside prior interval")
        l1=u1=exact.v1
        lp1=up1=exact.w1
    singleton=len(instance.scenarios)==1
    same_world=len({(s.durations,s.outcomes,tuple(sorted(r))) for s,r in
                    zip(instance.scenarios,membership(instance))})==1
    # Exact W1 is at most any known-world upper from an NA feasible witness.
    up1=min(up1,u1)
    if singleton or same_world:
        l1=lp1=max(l1,lp1)
        u1=up1=min(u1,up1)
    restricted=no_early(instance)
    ref=adopted_ref(restricted)
    lim=p["historical_limit"]
    evaluated=ref.solve(policy=lambda s:restricted_dispatch(ref,s),max_states=40000,timeout=5)
    pi0=result_value(evaluated,ref)
    na=ref.solve(**lim)
    by_world=[ref.solve(support=(w,),**lim) for w in range(len(ref.required))]
    na_exact=result_value(na,ref)
    perfect=sum(Q(s.weight,ref.weight(ref.initial().support))*result_value(r,ref)
                for s,r in zip(instance.scenarios,by_world)) if all(r.status=="EXACT" for r in by_world) else None
    early_graph,closed_control=relaxed_graph(instance,early=False)
    no_early_bound=solve(early_graph,"private").w1 if early_graph else Q()
    low0=max(lp1,deterministic_lower(restricted),no_early_bound)
    if pi0 is None:
        return {"name":instance.name,"population":pop,"strict_subclass":bool(exact),"unsupported_assumptions":unsupported,
                "relaxations":mappings,"status":"INFEASIBLE_CLASS" if na.status=="INFEASIBLE" else "UNSUPPORTED_CLASS",
                "observed_status":na.status,"previous":baseline_data,"combined_bound":l1}
    lw0,uw0=(perfect,perfect) if perfect is not None else (low0,pi0)
    l0,u0=(na_exact,na_exact) if na_exact is not None else (max(l1,lw0),pi0)
    require(l0<=u0 and lw0<=uw0 and lw0<=u0 and l1<=u0 and lp1<=u1 and lp1<=uw0,
            "Matched reference ordering invalid")
    # A verified exact no-early solve also supplies a feasible early-policy upper.
    u1=min(u1,u0)
    up1=min(up1,uw0,u1)
    speculation=gain((l0,u0),(l1,u1))
    i0=(Q(),Q()) if singleton or same_world else gain((l0,u0),(lw0,uw0))
    i1=(Q(),Q()) if singleton or same_world else gain((l1,u1),(lp1,up1))
    pi_early=gain((lw0,uw0),(lp1,up1))
    interaction=(max(speculation[0]-pi_early[1],i0[0]-i1[1]),min(speculation[1]-pi_early[0],i0[1]-i1[0]))
    require(interaction[0]<=interaction[1],"Empty interaction interval")
    g,h=speculation
    status=("EXACT_ZERO" if h==0 else "EXACT_POSITIVE" if g==h else "CERTIFIED_POSITIVE" if g>0
            else "CERTIFIED_NEAR_ZERO" if h<=1 else "UNRESOLVED")
    return {"name":instance.name,"population":pop,"strict_subclass":bool(exact),"unsupported_assumptions":unsupported,
            "relaxations":mappings,"status":status,"closure_lower_bound":max(lower_candidates) if lower_candidates else None,
            "previous":baseline_data,"combined_bound":l1,"strict_improvement":l1>prior_l1,
            "additional_optimality":l1==u1 and prior_l1<baseline_data[1],
            "additional_closure_endpoint":max(lower_candidates,default=Q())==baseline_data[1] and prior_l1<baseline_data[1],
            "bounds":{"v0":(l0,u0),"v1":(l1,u1),"w0":(lw0,uw0),"w1":(lp1,up1)},
            "speculation":speculation,"information_no_early":i0,"information_early":i1,"interaction":interaction,
            "ordinary_headroom":(pi0-u0,pi0-l0),"total_headroom":(pi0-u1,pi0-l1),
            "no_early_feasible_baseline":pi0,"no_early_status":na.status,"no_early_pi_status":[r.status for r in by_world],
            "not_applicable_speculation":not any(o.speculative for o in instance.operations),
            "singleton":singleton,"operationally_identical_worlds":same_world,
            "historical_endpoint_zero":baseline_data[1]==baseline_data[2],
            "structural_zero_without_historical_endpoint":(singleton or same_world) and baseline_data[1]!=baseline_data[2],
            "input_manifest_identity":prior["manifest"],"instance_sha256":digest(json_bytes(asdict(instance))),
            "control_sha256":digest(json_bytes(asdict(restricted))),"operational_class":"ADOPTED_DEPENDENCY",
            "no_early_baseline_metrics":{"evidence_ms":evaluated.metrics.elapsed_ms,"charge":evaluated.metrics.cost,
                                         "robust_completion":evaluated.metrics.completion}}


def history(run,workers):
    input_paths=[]
    entries=[]
    cert_table=CLOSEOUT/"tables/instance_certificates.csv"
    input_paths.append(cert_table)
    with cert_table.open() as f:
        certs={row["name"]:row for row in csv.DictReader(f)}
    fresh_dir=CLOSEOUT/"structural_generalization"
    fresh_results=fresh_dir/"results.json"
    input_paths.append(fresh_results)
    f_reference={row["name"]:row for row in json.loads(fresh_results.read_bytes())["results"]}
    for pop,path in (("heldout",PUB/"heldout/manifest.json"),("larger",PUB/"larger/manifest.json"),("fresh",fresh_dir/"manifest.json")):
        input_paths.append(path)
        manifest=digest(path.read_bytes())
        encoded = json.loads(path.read_bytes())["instances"]
        for case in decode({"schema":1,"instances":encoded} if isinstance(encoded,list) else encoded):
            if pop=="fresh":
                row=f_reference[case.name]
                old=dict(zip(("l1","u1","lp1","up1"),(*row["NA_interval"],*row["PI_interval"])))
            else:
                row=certs[case.name]
                require(row["policy_class"]=="ADOPTED_DEPENDENCY" and
                        row["objective"]==f"expected_evidence_ready_ms+{case.cost_weight}*global_charge","Original reference mismatch")
                old={key:row[f"{src}_fraction"] for key,src in zip(("l1","u1","lp1","up1"),
                                                               ("lower_NA","upper_NA","lower_PI","upper_PI"))}
            entries.append((case,pop,{**old,"manifest":manifest}))
    return run_stage(run,"historical",entries,historical_case,workers,extra_sources=(Path(__file__),*input_paths))
