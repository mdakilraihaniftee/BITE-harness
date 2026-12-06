"""Checkpointed and identity-locked Phase 1 benchmark execution."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from fractions import Fraction as Q
from hashlib import sha256
from importlib.metadata import version
from math import inf
from pathlib import Path
from random import Random
from time import perf_counter
import json
import os
import platform
import resource
import subprocess

from .gated_tail_budget_benchmarks import from_record as legacy_decode
from .gated_tail_budget_certificate import fingerprint
from .gated_tail_budgeted import VectorTailGraph
from .progressive_benchmarks import NEGATIVE, four_world, profiles, shared_budget
from .progressive_certificate import prove_deadline, verify_result
from .progressive_closure import solve
from .progressive_integer_reference import physical_sat
from .progressive_model import Model, Observation, Operation, World, decode
from .progressive_oracle import deadline_oracle, physical, prepare
from .progressive_reference import event_search, exhaustive
from .progressive_time_expanded import expanded

HERE = Path(__file__).resolve().parent
DOC = Path("docs/icaps2027/progressive_phase1")
PRIOR = Path("outputs/parsec_vl/icaps2027-closure/attempt2-20261202-r4")
RETAINED = ("gated_tail_closure.py","gated_tail_model.py","gated_tail_budget.py","gated_tail_budgeted.py",
            "gated_tail_budget_benchmarks.py","gated_tail_budget_certificate.py","gated_tail_cases.py",
            "gated_tail_integer_reference.py","gated_tail_bruteforce.py","reference.py","matched_reference.py")


def json_ready(value):
    if value == inf:
        return None
    if isinstance(value,Q):
        return str(value)
    if isinstance(value,dict):
        return {key:json_ready(v) for key,v in value.items()}
    if isinstance(value,(tuple,list)):
        return [json_ready(v) for v in value]
    return value


def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+".partial")
    tmp.write_text(json.dumps(json_ready(obj),sort_keys=True,separators=(",",":"),allow_nan=False)+"\n")
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def identity():
    return {p.name:sha(p) for p in sorted(HERE.glob("progressive_*.py"))}|{f:sha(HERE/f) for f in RETAINED}


def numeric(t):
    return Q(t) if isinstance(t,str) else t


def observation_gated(model):
    return physical(model,prepare(model).baseline)


def short(row):
    if "upper" not in row:
        return row
    return {k:v for k,v in row.items() if k not in {"closure"}}|{"closure_shape": {
        "nodes":row["closure"]["nodes"],"arcs":len(row["closure"]["edges"])}}


def proved_run(g,protocol,*, evidence=False):
    settings={"maximum":protocol["enumeration_nodes"],"seconds":protocol["enumeration_seconds"]}
    main = solve(g,**settings)
    if "upper" not in main:
        return {"identity":g.identity,"status":main["status"],"structural":main}
    loose=replace(g,budget=None)
    propagated=solve(loose,method="propagated")
    direct=solve(loose,method="closure")
    if propagated["upper"]!=direct["upper"] or direct["upper"]!=main["verified_lower"]:
        raise ValueError("Direct and propagated closure differ")
    generic=physical_sat(g,seconds=protocol["generic_seconds"])
    same_reduction=solve(g,method="package_sat",seconds=protocol["generic_seconds"])
    independent=None
    if generic["status"]=="OPTIMAL":
        independent=generic["metrics"]["objective"]
    checks=verify_result(g,main,independent=independent,audit_enumeration=True,require_proof=False)
    if "upper" in same_reduction and same_reduction["status"]==main["status"]=="OPTIMAL" and same_reduction["upper"]!=main["upper"]:
        raise ValueError("Reduced comparator and exact structural objective differ")
    if independent is not None and "upper" in same_reduction and not same_reduction["verified_lower"]<=independent<=same_reduction["upper"]:
        raise ValueError("Reduced comparator interval does not cover the physical optimum")
    adapted,pre,genuine=set(),0,set()
    dates=tuple(t for t,_ in g.calendar())
    if len(dates)>1:
        for w,row in enumerate(main["starts"]):
            acquired=[]
            for i,t in enumerate(row):
                if g.operations[i].fixed is None:
                    pre += t<dates[0]
                    if dates[0]<=t<dates[-1]:
                        adapted.add((w,i))
                        acquired.append(i)
            genuine.add(tuple(acquired))
    return {"identity":g.identity,"status":main["status"],"structural":main if evidence else short(main),
            "direct_physical":generic,"package_sat":short(same_reduction),"propagated":short(propagated),
            "certificate":checks,"world_operation_pre":pre,"world_operation_intermediate":len(adapted),
            "distinct_intermediate_dispatches":len(genuine)}


def objective_job(payload):
    item,protocol,phase=payload
    original=decode(item["instance"])
    rows=[]
    for variant in protocol["semantics"]:
        for weight in protocol["charges"]:
            g=replace(original,semantics=variant,penalty=weight)
            rows.append(proved_run(g,protocol)|{"variant":variant,"lambda":weight,"factors":item["factors"],
                                                 "population":phase})
    return rows


def deadline_job(payload):
    item,protocol=payload
    base=decode(item["instance"])
    rng=Random(int(base.identity.split("-")[-1])+51311)
    rows=[]
    for variant in protocol["semantics"]:
        g=replace(base,semantics=variant)
        s=prepare(g)
        if g.errors():
            raise ValueError(g.errors())
        for k in range(protocol["deadline_queries_per_graph"]//2):
            D=[]
            for w,(f,b) in enumerate(zip(s.floors,s.baseline_times)):
                choices=[f-Q(1,3),f,f+Q(1,3),b,b+1,Q(f+b)/2]
                if k%4==0:
                    choices.extend(t+s.separation[w][v] for i,t in enumerate(s.tails[w]) if t is not None
                                   for v in range(len(g.worlds)) if v!=w)
                D.append(rng.choice(choices))
            a=deadline_oracle(g,D,structure=s)
            b=deadline_oracle(g,D,method="propagation",structure=s)
            physically=all(t>=f for t,f in zip(D,s.floors))
            if a["bounds"]!=b["bounds"] or a["status"]!=b["status"] or a.get("paid")!=b.get("paid") or a.get("minimum_budget")!=b.get("minimum_budget") or physically!=("starts" in a):
                raise ValueError({"model":item["instance"],"deadlines":D,"direct":a,"propagated":b})
            rows.append({"id":g.identity,"variant":variant,"deadlines":D,"bounds":a["bounds"],
                         "propagated_bounds":b["bounds"],"physical":physically,"status":a["status"],
                         "minimum_budget":a.get("minimum_budget"),"paid":a.get("paid"),"obstruction":a["obstruction"]})
    return rows


def exhaustive_job(payload):
    item,protocol=payload
    g=decode(item["instance"])
    D=tuple(map(numeric,item["factors"]["deadlines"]))
    s=prepare(g)
    a=deadline_oracle(g,D,structure=s)
    independent=exhaustive(g,D,maximum=protocol["exhaustive_limit"])
    generic=physical_sat(g,seconds=protocol["generic_seconds"],deadlines=D)
    greatest=independent.get("greatest")
    if independent["status"]=="EXACT":
        if greatest!=a.get("starts") or bool(independent["affordable_tables"])!=(a["status"]=="FEASIBLE"):
            raise ValueError({"model":item,"reference":independent,"structural":a})
        if greatest is not None:
            reconstructed=physical(g,greatest,budgets=False)
            if reconstructed["minimum_budget"]!=a["minimum_budget"] or reconstructed["paid"]!=a["paid"]:
                raise ValueError("Independent exhaustive greatest table differs on required acquisition budget")
    if generic["status"] in {"OPTIMAL","INFEASIBLE"} and (generic["status"]=="OPTIMAL")!=(a["status"]=="FEASIBLE"):
        raise ValueError("Direct physical deadline comparator differs")
    return [{"id":g.identity,"deadlines":D,"direct":a,"exhaustive":independent,"physical_cp_sat":generic}]


def witness_job(payload):
    item,protocol=payload
    g=decode(item["instance"])
    rows=[]
    if g.identity=="adaptive-four-world":
        expected=((200,200,100),(175,150,100),(150,125,100),(100,100,100))
        for B,values in enumerate(expected,3):
            for mode,want in zip(("final","progressive","perfect"),values):
                model=replace(g,budget=(B,),information=mode)
                a=proved_run(model,protocol,evidence=True)
                dynamic=event_search(model,seconds=protocol["dynamic_seconds"],states=protocol["dynamic_states"])
                expanded_result=expanded(replace(model,budget=None))
                if a["structural"]["upper"]!=want or dynamic["objective"]!=want or observation_gated(model)["objective"] not in (100,200):
                    raise ValueError("Four-world analytical optimum differs")
                rows.append(a|{"budget":B,"information":mode,"independent_event":dynamic,"expanded":expanded_result,
                               "gated_final":observation_gated(replace(model,information="final"))["objective"]})
        return rows
    s=prepare(g)
    D={"exact-separation":(150,200,200,200),"before-separation":(149,200,200,200),
       "after-separation":(151,200,200,200)}.get(g.identity,s.floors)
    oracle=deadline_oracle(g,D,structure=s)
    proof=prove_deadline(g,D)
    if proof["bounds"]!=oracle["bounds"]:
        raise ValueError("Witness deadline proof differs")
    return [proved_run(g,protocol,evidence=True)|{"deadline_witness":oracle,"proof":proof}]


def dynamic_job(payload):
    item,protocol=payload
    g=decode(item["instance"])
    settings={"maximum":protocol["enumeration_nodes"],"seconds":protocol["enumeration_seconds"]}
    output=[]
    for mode in ("progressive","final"):
        c=replace(g,information=mode)
        desired=solve(c,**settings)
        ref=event_search(c,seconds=protocol["dynamic_seconds"],states=protocol["dynamic_states"])
        if ref["status"]=="EXACT" and not desired["verified_lower"]<=ref["objective"]<=desired["upper"]:
            raise ValueError((c.identity,mode,ref,desired))
        if ref["status"]=="EXACT" and desired["status"]=="OPTIMAL" and desired["upper"]!=ref["objective"]:
            raise ValueError("Dynamic policy search disagrees with structural optimum")
        output.append({"id":g.identity,"information":mode,"factors":item["factors"],"dynamic":ref,"structural":short(desired)})
    return output


def information_job(payload):
    item,protocol=payload
    g=decode(item["instance"])
    output=[]
    for alpha in (Q(),Q(1,4),Q(1)):
        m=replace(g,budget=shared_budget(g,alpha))
        settings={"maximum":protocol["enumeration_nodes"],"seconds":protocol["enumeration_seconds"]}
        modes={mode:solve(replace(m,information=mode),**settings) for mode in ("final","progressive","perfect")}
        gated=observation_gated(replace(m,information="final"))
        if all(row["status"]=="OPTIMAL" for row in modes.values()):
            final,progressive,perfect=(modes[k]["upper"] for k in modes)
            if not perfect<=progressive<=final<=gated["objective"]:
                raise ValueError("Information refinement or class containment violated")
            gaps={"adaptive":final-progressive,"residual":progressive-perfect,"total":final-perfect,
                  "static_benefit":gated["objective"]-final,"progressive_benefit":gated["objective"]-progressive}
        else:
            gaps=None
        pi=modes["perfect"]["metrics"]["completion"]
        oracle=deadline_oracle(m,pi)
        output.append({"id":m.identity,"alpha":alpha,"budget":m.budget,"values":{k:short(v) for k,v in modes.items()},
                       "gated":gated,"gaps":gaps,"PI_deadlines":pi,"PI_deadline_budget":oracle.get("minimum_budget"),
                       "PI_deadline_obstruction":oracle["obstruction"],"factors":item["factors"]})
    return output


def scaling_job(payload):
    item,protocol=payload
    g=decode(item["instance"])
    settings={"maximum":protocol["enumeration_nodes"],"seconds":protocol["enumeration_seconds"]}
    results=[]
    for test in range(protocol["scaling_repetitions"]):
        methods=["closure","propagated","dense","enum","basic","package_sat","physical_sat","expanded"]
        w=(int(g.identity.split("-")[-1])+test)%len(methods)
        arms={}
        for position,method in enumerate(methods[w:]+methods[:w]):
            began=perf_counter()
            model=replace(g,budget=None) if method in ("closure","propagated","dense","expanded") else g
            if method=="physical_sat":
                row=physical_sat(model,seconds=protocol["generic_seconds"],build_cap=36000)
            elif method=="expanded":
                row=expanded(model)
            else:
                row=solve(model,method="enumeration" if method=="enum" else method,**settings)
            if "upper" in row:
                if row["upper"]!=physical(model,row["starts"])["objective"]:
                    raise ValueError("Invalid scaling incumbent")
                row=short(row)
            arms[method]=row|{"external_wall_s":perf_counter()-began,"position":position}
        for pair in (("closure","propagated","dense","expanded"),("enum","basic","package_sat","physical_sat")):
            exact={a.get("upper",a.get("objective",a.get("metrics",{}).get("objective")))
                   for k in pair if (a:=arms[k])["status"]=="OPTIMAL"}
            if len(exact)>1:
                raise ValueError("Matched scaling exact arms differ")
        results.append({"id":g.identity,"factors":item["factors"],"repetition":test,"arms":arms,
                        "peak_process_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
    return results


def map_tail(g,variant):
    sizes = g.vectors if isinstance(g,VectorTailGraph) else tuple(
        (o.charge,*(o.charge if o.actor==j else 0 for j in range(len(g.budgets)-1 if g.budgets is not None else
                                                                 1+max(x.actor for x in g.operations)))) for o in g.operations)
    ops=tuple(Operation(o.name,o.duration,c,o.parents,fixed=0 if i==0 else None,
                        adoption=(0,) if any(g.operations[p].gated for p in o.parents) else ())
              for i,(o,c) in enumerate(zip(g.operations,sizes)))
    releases=tuple(g.tau if o.gated and not o.early else 0 for o in g.operations)
    worlds=tuple(World(w.weight,w.required,releases) for w in g.worlds)
    return Model(g.name,ops,worlds,(Observation(0,tuple(range(len(worlds)))),),g.budgets,g.charge_weight,variant)


def compatibility_job(payload):
    item,measurements,protocol=payload
    source=legacy_decode(item["instance"])
    results=[]
    for archived in measurements:
        variant=archived["variant"]
        treatment=archived.get("intervention")
        if treatment is not None:
            from .gated_tail_budget_benchmarks import shared_budget as legacy_caps
            original=replace(source,charge_weight=0,budgets=legacy_caps(source,Q(treatment)))
            expected=Q(archived["row"]["objective"])
        else:
            original=replace(source,charge_weight=archived["lambda"])
            expected=Q(archived["physical_reference"])
        model=map_tail(original,variant)
        row=solve(model,maximum=protocol["enumeration_nodes"],seconds=protocol["enumeration_seconds"])
        if row["status"]!="OPTIMAL" or row["upper"]!=expected:
            raise ValueError({"legacy":source.name,"condition":archived,"progressive":row})
        results.append({"id":source.name,"variant":variant,"lambda":model.penalty,"intervention":treatment,
                        "reference":expected,"objective":row["upper"],"method":row["method"],"status":row["status"],
                        "physical":row["metrics"]["paid"],"spend":row["metrics"]["spend"]})
    return results


def checkpoint(out,phase,inputs,fn,protocol,run_id):
    phase_path=out/phase
    result_path=phase_path/"results.json"
    if result_path.exists():
        verified=read(result_path)
        if verified["identity"]!=run_id:
            raise ValueError("Existing stage has a different execution identity")
        return verified
    started=perf_counter()
    pending=[]
    for index,item in enumerate(inputs):
        segment=phase_path/"checkpoints"/f"{index:04}.json"
        if not segment.exists():
            pending.append((segment,item))
        elif read(segment)["identity"]!=run_id:
            raise ValueError("Checkpoint identity mismatch")
    with ProcessPoolExecutor(max_workers=protocol["workers"]) as pool:
        futures=[(p,pool.submit(fn,task)) for p,task in pending]
        for p,f in futures:
            write(p,{"identity":run_id,"rows":f.result()})
    rows=[r for path in sorted((phase_path/"checkpoints").glob("*.json")) for r in read(path)["rows"]]
    content={"identity":run_id,"rows":rows,"wall_seconds":perf_counter()-started,"status":"COMPLETE"}
    write(result_path,content)
    return content


def unsupported():
    base=four_world()
    cases=[]
    for reason in NEGATIVE[:12]:
        cases.append({"control":reason,"status":solve({"unsupported":reason})["status"]})
    candidates=(replace(base,operations=(replace(base.operations[0],parents=(1,)),*base.operations[1:])),
                replace(base,observations=(Observation(0,(0,1,2,3)),Observation(1,(0,0,1,1)))),
                replace(base,worlds=(replace(base.worlds[0],releases=(0,0,None,0,0,0)),*base.worlds[1:])),
                replace(base,worlds=(replace(base.worlds[0],required=frozenset({1,2})),*base.worlds[1:])),
                replace(base,budget=(-1,)),
                replace(base,operations=(*base.operations[:3],replace(base.operations[3],parents=(2,)),*base.operations[4:])))
    for reason,g in zip(NEGATIVE[12:],candidates):
        result=solve(g)
        if result["status"]!="INVALID_INPUT":
            raise ValueError((reason,result))
        cases.append({"control":reason,"status":result["status"],"reason":result["reason"]})
    return cases


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    stages=("freeze","witnesses","development","deadline-audit","exhaustive","optimize","dynamic-reference",
            "compatibility","information","scaling","workflows","unsupported")
    parser.add_argument("stage",choices=stages)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--protocol",type=Path,default=DOC/"benchmark_protocol.json")
    parser.add_argument("--prior",type=Path,default=PRIOR)
    args=parser.parse_args(argv)
    out,stage=args.out,args.stage
    protocol=read(args.protocol)
    installed=version("ortools")
    if protocol["generic_version"]!=installed:
        raise ValueError("Pinned CP-SAT dependency version differs")
    source={"files":identity(),"python":platform.python_version(),"ortools":installed,"protocol":fingerprint(protocol)}
    manifest=out/"generation_manifest.json"
    if stage=="freeze":
        if manifest.exists():
            if read(out/"source_identity.json")!=source:
                raise ValueError("Do not overwrite an execution carrying a different source identity")
            print("Existing freeze verified")
            return
        pop=profiles(protocol)
        for key,entries in pop.items():
            if isinstance(entries,list) and entries and isinstance(entries[0],dict):
                for entry in entries:
                    entry["sha256"]=fingerprint(entry["instance"])
        for name,content in (("generation_manifest",pop),("benchmark_protocol",protocol),("source_identity",source),
                             ("environment",{"python":platform.python_version(),"platform":platform.platform(),
                               "ortools":installed,"cpu_affinity":len(os.sched_getaffinity(0)),"processes":protocol["workers"],
                               "generic_threads_per_call":1,"offline":True}),
                             ("preregistration",{"source":source,"manifest":fingerprint(json_ready(pop)),
                              "git_head":subprocess.run(["git","rev-parse","HEAD"],capture_output=True,text=True).stdout.strip(),
                              "scope":"fixed-calendar progressive scheduling Phase 1"})):
            destination = out/(name+".json")
            write(destination,content)
            (out/(name+".sha256")).write_text(f"{sha(destination)}  {destination.name}\n")
        print("Frozen",[(k,len(v)) for k,v in pop.items() if isinstance(v,list)],flush=True)
        return
    if source!=read(out/"source_identity.json") or sha(manifest)!=(out/"generation_manifest.sha256").read_text().split()[0]:
        raise ValueError("Frozen input identity mismatch")
    pop=read(manifest)
    run_id=fingerprint({"source":source,"manifest":sha(manifest)})
    if stage=="unsupported":
        write(out/"unsupported/results.json",{"identity":run_id,"rows":unsupported(),"status":"COMPLETE"})
        return
    if stage=="compatibility":
        p=args.prior
        r=read(p/"frozen_validation/results.json")["rows"]
        cases=read(p/"generation_manifest.json")["populations"]
        grouped={}
        for row in r:
            grouped.setdefault(row["id"],[]).append(row)
        tasks=[(item,grouped[item["instance"]["name"]],protocol) for item in (*cases["B2"],*cases["B3"])]
        run_id=fingerprint({"run":run_id,"original_results":sha(p/"frozen_validation/results.json"),
                            "original_manifest":sha(p/"generation_manifest.json")})
        experiments=[("compatibility",tasks,compatibility_job)]
    elif stage=="optimize":
        experiments=[(label,[(item,protocol,label) for item in pop[cohort]],objective_job)
                     for label,cohort in (("frozen_validation","main"),("binding_stress","stress"))]
    else:
        mapping={
            "deadline-audit":("deadline_audit",deadline_job),"exhaustive":("exhaustive",exhaustive_job),
            "witnesses":("witnesses",witness_job),"dynamic-reference":("dynamic_reference",dynamic_job),
            "information":("information",information_job),"scaling":("scaling",scaling_job),
            "workflows":("workflows",information_job),"development":("development",objective_job),
        }
        label,fn=mapping[stage]
        if stage=="dynamic-reference":
            entries=[item for item in (*pop["main"],*pop["stress"]) if item["instance"]["identity"] in pop["dynamic_ids"]]
        elif stage=="information":
            entries=[item for item in pop["main"] if item["instance"]["identity"] in pop["intervention_ids"]]
        else:
            entries=pop[label]
        tasks=[(item,protocol,label) if stage=="development" else (item,protocol) for item in entries]
        experiments=[(label,tasks,fn)]
    for experiment,tasks,fn in experiments:
        run=checkpoint(out,experiment,tasks,fn,protocol,run_id)
        print(experiment,len(run["rows"]),f"{run['wall_seconds']:.3f}s",flush=True)


if __name__ == "__main__":
    main()
