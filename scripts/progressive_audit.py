"""Independent reconciliation of original models, recorded physical policies and claims."""

import argparse
from collections import Counter
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as Q
from math import inf
from pathlib import Path
from statistics import median

from openvlharness.parsec_vl.research.gated_tail_budget_certificate import fingerprint
from openvlharness.parsec_vl.research.gated_tail_closure import flow_min_cut
from openvlharness.parsec_vl.research.progressive_benchmarks import four_world
from openvlharness.parsec_vl.research.progressive_certificate import prove_deadline, rebuild, structural_data, verify_result
from openvlharness.parsec_vl.research.progressive_closure import solve
from openvlharness.parsec_vl.research.progressive_model import decode, record
from openvlharness.parsec_vl.research.progressive_oracle import physical, propagate
from openvlharness.parsec_vl.research.progressive_study import identity, json_ready, numeric, read, sha, write
from openvlharness.parsec_vl.research.progressive_time_expanded import expanded


def eq(actual,expected,key):
    if actual!=expected:
        raise ValueError(f"Audit fails at {key}: {actual!r} != {expected!r}")


def load_rows(run,stage):
    return read(run/stage/"results.json")["rows"]


def starts(table):
    return tuple(tuple(inf if t is None else numeric(t) for t in row) for row in table)


def restored_cut(raw):
    return raw|{"deadlines":tuple(map(numeric,raw["deadlines"])),"objective":Q(raw["objective"]),
                **{k:tuple(map(tuple,raw[k])) for k in ("acquisitions","edges")},
                "side":tuple(raw["side"]),"flow":tuple(raw["flow"])}


def restored_result(raw):
    data = {}
    for key,value in raw["metrics"].items():
        if key in ("paid","extra"):
            data[key]=tuple(map(tuple,value))
        elif key=="spend":
            data[key]=tuple(tuple(map(numeric,row)) for row in value)
        elif key in ("completion","minimum_budget"):
            data[key]=tuple(map(numeric,value))
        elif key in ("objective","expected_time","expected_charge","expected_extra_charge"):
            data[key]=Q(value)
    return raw | {"closure":restored_cut(raw["closure"]),"starts":starts(raw["starts"]),"metrics":data,
                  "deadlines":tuple(map(numeric,raw["deadlines"])),"upper":Q(raw["upper"]),"lower":Q(raw["lower"]),
                  "verified_lower":Q(raw["verified_lower"])}


def replay_row(model,row,structure=None):
    metrics=physical(model,starts(row["starts"]),deadlines=tuple(map(numeric,row["deadlines"])),
                     delta=None if structure is None else structure["separation"])
    for key,v in metrics.items():
        if row["metrics"].get(key)!=json_ready(v):
            # JSON strings reflect exact type and arithmetic can preserve fractions that are numerically integral.
            if key in ("expected_time","expected_charge","expected_extra_charge","objective"):
                eq(Q(row["metrics"][key]),Q(v),key)
            elif key in ("paid","extra"):
                eq(tuple(map(tuple,row["metrics"][key])),v,key)
            elif key=="spend":
                eq(tuple(tuple(map(Q,a)) for a in row["metrics"][key]),v,key)
            else:
                eq(tuple(map(Q,row["metrics"][key])),v,key)
    return metrics["objective"]


def independent_root(model,data):
    levels,ids,benefits,n,scale,gain,edges = rebuild(model,data,False)
    value,_,_ = flow_min_cut(n,edges)
    baseline = sum(p*(t+model.penalty*model.charge(w.required)[0]) for p,t,w in zip(model.mass(),data["baseline"],model.worlds))
    return baseline-gain+Q(value,scale)


def all_hashes(run):
    frozen=read(run/"source_identity.json")
    eq(frozen["files"],identity(),"source identity")
    for name in ("generation_manifest","benchmark_protocol","preregistration"):
        eq(sha(run/(name+".json")),(run/(name+".sha256")).read_text().split()[0],name)
    doc=read(run/"generation_manifest.json")
    for cohort in doc.values():
        if isinstance(cohort,list) and cohort and isinstance(cohort[0],dict):
            for x in cohort:
                eq(x["sha256"],fingerprint(x["instance"]),x["instance"]["identity"])
    return doc


def historical(run):
    from openvlharness.parsec_vl.research.gated_tail_relaxation import CLOSEOUT,PUB
    from openvlharness.parsec_vl.research.instances import decode as original_decode
    names={"heldout":PUB/"heldout/manifest.json","larger":PUB/"larger/manifest.json",
           "fresh":CLOSEOUT/"structural_generalization/manifest.json"}
    results=[]
    for population,path in names.items():
        raw=read(path)["instances"]
        for instance in original_decode({"schema":1,"instances":raw} if isinstance(raw,list) else raw):
            ops,worlds=instance.operations,instance.scenarios
            required=tuple(frozenset(instance.required(w)) for w in worlds)
            signals={i for i in range(len(ops)) if len({w.outcomes[i] for w in worlds})>1}
            signals |= {i for op in ops for i,_ in op.when}
            timings=any(w.durations!=worlds[0].durations for w in worlds)
            failure=any(any(w.outcomes[i]=="failed" for i in forced) for w,forced in zip(worlds,required))
            dynamic_probe=any(ops[i].dependencies or ops[i].when or any(i not in forced for forced in required) for i in signals)
            ample=(instance.workers>=len(ops) and all(sum(o.pool==j for o in ops)<=cap
                                                      for j,cap in enumerate(instance.capacities)))
            reasons=[]
            if not ample:
                reasons.append("conservative renewable capacity check fails")
            if timings:
                reasons.append("world-dependent physical durations")
            if failure:
                reasons.append("required failure outside successful fixed obligations")
            if dynamic_probe:
                reasons.append("informative probe may be conditional or dependent")
            if signals and len(worlds)>1:
                reasons.append("no original prescribed progressive probe-start calendar")
            if not signals and len(worlds)>1:
                reasons.append("full revelation absent without a quotient or transformation")
            if failure or dynamic_probe:
                status="UNSUPPORTED"
            elif timings or len(worlds)>1 and not signals:
                status="TRANSFORMED_INFORMATION_MODEL_ONLY"
            elif len(worlds)>1:
                status="REQUIRES_PROVED_CALENDAR_NORMALIZATION"
            else:
                status="EXACT_ORIGINAL_SUPPORTED" if ample else "SUPPORTED_AFTER_CAPACITY_RELAXATION"
            results.append({"id":instance.name,"population":population,"status":status,"worlds":len(worlds),
                            "informative_or_guard_sources":len(signals),"original_capacities_retained":ample,
                            "reasons":reasons,"manifest_sha256":sha(path)})
    write(run/"historical_preflight/results.json",{"rows":results,"counts":dict(Counter(r["status"] for r in results))})
    return results


def verify_deadline_payload(model,D,blob,source_hash):
    eq(source_hash,fingerprint(record(model)),"deadline proof source")
    independently=prove_deadline(model,D)
    eq(blob,json_ready(independently),"serialized deadline proof")


def corruptions():
    g=replace(four_world(),budget=(4,),penalty=30)
    baseline=solve(g)
    independent=baseline["upper"]
    assert verify_result(g,baseline,independent=independent)
    D=(150,150,150,150)
    original=json_ready(prove_deadline(g,D))
    source=fingerprint(record(g))
    checks=[]

    def reject(kind,fn):
        try:
            fn()
        except (ValueError,KeyError,TypeError):
            checks.append(kind)
        else:
            raise ValueError(f"Corruption accepted: {kind}")

    wrong_release=replace(g.worlds[0],releases=(0,0,1,0,0,0))
    wrong_required=replace(g.worlds[0],required=frozenset({0,1}))
    for name,changed in (
        ("duration",replace(g,operations=(*g.operations[:2],replace(g.operations[2],duration=110),*g.operations[3:]))),
        ("mandatory_set",replace(g,worlds=(wrong_required,*g.worlds[1:]))),
        ("physical_predecessor",replace(g,operations=(*g.operations[:2],replace(g.operations[2],parents=(0,)),*g.operations[3:]))),
        ("observation_time",replace(g,operations=(replace(g.operations[0],duration=49),*g.operations[1:]))),
        ("physical_release",replace(g,worlds=(wrong_release,*g.worlds[1:]))),
        ("shared_budget",replace(g,budget=(3,))),
    ):
        reject(name,lambda:verify_deadline_payload(changed,D,original,source))
    for name,field,fn in (
        ("separation_matrix","separation",lambda x:x[0].__setitem__(1,99)),
        ("completion_tail","tails",lambda x:x[0].__setitem__(2,99)),
        ("deadline_threshold","candidates",lambda x:x[0].append(312)),
        ("forcing_witness","witnesses",lambda x:x[0].__setitem__(2,[1,51,98])),
        ("physical_start","starts",lambda x:x[0].__setitem__(2,49)),
        ("paid_identities","paid",lambda x:x[0].append(123)),
        ("per_world_spend","spend",lambda x:x[0].__setitem__(0,999)),
    ):
        payload=deepcopy(original)
        fn(payload[field])
        reject(name,lambda:verify_deadline_payload(g,D,payload,source))
    reject("source_or_manifest_identity",lambda:verify_deadline_payload(g,D,original,"0"*64))
    cut=baseline["closure"]
    for name,condition in (("acquisition_weight",lambda a,b,c:b==1),("benefit_weight",lambda a,b,c:a==0),
                           ("implication",lambda a,b,c:a>1 and b>1)):
        edges=list(cut["edges"])
        index=next(i for i,e in enumerate(edges) if condition(*e))
        a,b,c=edges[index]
        edges[index]=(a,0,c) if name=="implication" else (a,b,c+1)
        reject(name,lambda:verify_result(g,baseline|{"closure":cut|{"edges":tuple(edges)}},independent=independent))
    edges=list(cut["edges"])
    a,b,c=edges[-1]
    edges[-1]=(a,b,c+11)
    reject("flow_capacity",lambda:verify_result(g,baseline|{"closure":cut|{"edges":tuple(edges)}},independent=independent))
    reject("claimed_exact_objective",lambda:verify_result(g,baseline|{"upper":baseline["upper"]+1},independent=independent))
    reject("claimed_lower_bound",lambda:verify_result(g,baseline|{"verified_lower":baseline["verified_lower"]+1},independent=independent))
    reject("claimed_status",lambda:verify_result(g,baseline|{"status":"FEASIBLY_OPTIMAL"},independent=independent))
    exact=solve(replace(four_world(),budget=(4,)),method="enumeration")
    reject("enumeration_completion",lambda:verify_result(replace(four_world(),budget=(4,)),
           exact|{"statistics":exact["statistics"]|{"covered":0}},audit_enumeration=True))
    return checks


def audit(run, *, portable=False):
    manifest=all_hashes(run)
    index={a["instance"]["identity"]:a for pop in manifest.values() if isinstance(pop,list) and pop and isinstance(pop[0],dict) for a in pop}
    deadline=load_rows(run,"deadline_audit")
    counters=Counter()
    variants={}
    for a in deadline:
        key=a["id"],a["variant"]
        if key not in variants:
            model=replace(decode(index[a["id"]]["instance"]),semantics=a["variant"])
            variants[key]=(model,structural_data(model))
        model,d=variants[key]
        D=tuple(map(numeric,a["deadlines"]))
        q=propagate(model,D)
        eq(q,starts(a["bounds"]),key)
        eq(q,starts(a["propagated_bounds"]),key)
        feasible=all(t>=f for t,f in zip(D,d["floors"]))
        eq(feasible,a["physical"],key)
        counters[f"deadline_{a['status']}"]+=1
        if feasible:
            actual=tuple(tuple(o.fixed if o.fixed is not None else t for t,o in zip(row,model.operations)) for row in q)
            metrics=physical(model,actual,deadlines=D,budgets=False,delta=d["separation"])
            eq(tuple(map(Q,a["minimum_budget"])),metrics["minimum_budget"],key)
            eq(tuple(map(tuple,a["paid"])),metrics["paid"],key)
    tiny=load_rows(run,"exhaustive")
    for a in tiny:
        g=decode(index[a["id"]]["instance"])
        D=tuple(map(numeric,a["deadlines"]))
        counters[f"exhaustive_{a['exhaustive']['status']}"]+=1
        counters["legal_tables"]+=a["exhaustive"]["legal_tables"]
        if a["exhaustive"]["status"]=="EXACT":
            t=a["exhaustive"]["greatest"]
            direct=a["direct"].get("starts")
            eq(None if t is None else starts(t),None if direct is None else starts(direct),a["id"])
            if t is not None:
                replay=physical(g,starts(t),deadlines=D,budgets=False)
                eq(replay["minimum_budget"],tuple(map(Q,a["direct"]["minimum_budget"])),a["id"])
        counters[f"deadline_physical_sat_{a['physical_cp_sat']['status']}"]+=1
    tables={}
    all_groups=[("frozen_validation",load_rows(run,"frozen_validation")),("binding_stress",load_rows(run,"binding_stress"))]
    for phase,records in all_groups:
        seen=set()
        tables[phase]=[]
        for a in records:
            key=a["identity"],a["variant"],a["lambda"]
            if key in seen:
                raise ValueError(f"Duplicate principal row {key}")
            seen.add(key)
            model=replace(decode(index[a["identity"]]["instance"]),semantics=a["variant"],penalty=a["lambda"])
            d=structural_data(model)
            structural=a["structural"]
            value=replay_row(model,structural,d)
            eq(value,Q(structural["upper"]),key)
            eq(independent_root(model,d),Q(structural["verified_lower"]),key)
            eq(len(structural["candidate_counts"]),len(d["candidates"]),key)
            eq(tuple(structural["candidate_counts"]),tuple(map(len,d["candidates"])),key)
            eq(Q(a["propagated"]["upper"]),Q(structural["verified_lower"]),key)
            sat=a["direct_physical"]
            if sat["status"]=="OPTIMAL":
                cp=physical(model,starts(sat["starts"]),delta=d["separation"])["objective"]
                eq(cp,Q(sat["metrics"]["objective"]),key)
                if structural["status"]=="OPTIMAL":
                    eq(cp,value,key)
                    counters["independent_exact_objective"]+=1
                elif not Q(structural["verified_lower"])<=cp<=value:
                    raise ValueError("Independent physical optimum outside safe interval")
            elif sat["status"]=="INFEASIBLE":
                raise ValueError("Independent physical model rejects a known feasible plan")
            counters[f"physical_sat_{sat['status']}"]+=1
            counters[f"package_sat_{a['package_sat']['status']}"]+=1
            if a["package_sat"]["status"]=="OPTIMAL" and structural["status"]=="OPTIMAL":
                eq(Q(a["package_sat"]["upper"]),value,key)
            strict=structural["status"]=="OPTIMAL" and value>Q(structural["verified_lower"])
            eq(strict,structural["strict_loss"],key)
            tables[phase].append({"id":a["identity"],"variant":a["variant"],"lambda":a["lambda"],
                                  "objective":value,"strict_loss":strict,"status":structural["status"],
                                  "direct_physical":sat["status"],"package":a["package_sat"]["status"],
                                  "intermediate_starts":a["world_operation_intermediate"],"pre_starts":a["world_operation_pre"],
                                  "distinct_intermediate":a["distinct_intermediate_dispatches"],
                                  "family":a["factors"]["family"],"shared":a["factors"]["sharing"],
                                  "overlap":a["factors"]["overlapping"],"worlds":a["factors"]["worlds"],
                                  "information_stages":a["factors"]["informative_stages"],"dimensions":a["factors"]["budget_dimensions"]})
    wf=load_rows(run,"workflows")
    info=load_rows(run,"information")
    information_table=[]
    for x in (*info,*wf):
        gaps=x.get("gaps")
        if gaps is None:
            continue
        vals={k:Q(v["upper"]) for k,v in x["values"].items()}
        eq(Q(gaps["adaptive"]),vals["final"]-vals["progressive"],x["id"])
        eq(Q(gaps["residual"]),vals["progressive"]-vals["perfect"],x["id"])
        if not vals["perfect"]<=vals["progressive"]<=vals["final"]<=Q(x["gated"]["objective"]):
            raise ValueError("Information comparison violates class containment")
        information_table.append({"id":x["id"],"alpha":x["alpha"],"static":vals["final"],"progressive":vals["progressive"],
                                  "perfect":vals["perfect"],"adaptive":Q(gaps["adaptive"]),"residual":Q(gaps["residual"]),
                                  "gated":x["gated"]["objective"]})
    dynamic=load_rows(run,"dynamic_reference")
    for a in dynamic:
        result=a["dynamic"]
        counters[f"dynamic_{a['information']}_{result['status']}"]+=1
        if result["status"]=="EXACT":
            eq(Q(result["objective"]),Q(a["structural"]["upper"]),a["id"])
    compatibility=load_rows(run,"compatibility")
    for r in compatibility:
        eq(Q(r["reference"]),Q(r["objective"]),r["id"])
    witness=load_rows(run,"witnesses")
    checked=0
    four=[]
    for a in witness:
        g=decode(index[a["identity"]]["instance"])
        if "budget" in a:
            g=replace(g,budget=(a["budget"],),information=a["information"])
            four.append({"budget":a["budget"],"mode":a["information"],"objective":a["structural"]["upper"],
                         "event":a["independent_event"]["objective"],"gated":a["gated_final"]})
        if "upper" in a["structural"]:
            original=restored_result(a["structural"])
            standalone=a["direct_physical"]
            expected=Q(standalone["metrics"]["objective"]) if standalone["status"]=="OPTIMAL" else None
            verify_result(g,original,independent=expected,audit_enumeration=True)
            checked+=1
        if "proof" in a:
            verify_deadline_payload(g,tuple(map(numeric,a["deadline_witness"]["deadlines"])),
                                    a["proof"],fingerprint(record(g)))
    scaling=load_rows(run,"scaling")
    scaling_table=[]
    for r in scaling:
        for method,a in r["arms"].items():
            counters[f"scaling_{method}_{a['status']}"]+=1
            objective=a.get("upper",a.get("objective",a.get("metrics",{}).get("objective")))
            scaling_table.append({"id":r["id"],"rep":r["repetition"],"method":method,"status":a["status"],
                                  "objective":objective,"nodes":a.get("variables",a.get("closure_shape",{}).get("nodes")),
                                  "arcs":a.get("arcs",a.get("closure_shape",{}).get("arcs")),
                                  "seconds":a["external_wall_s"],"build":a.get("timing",{}).get("packages_s"),
                                  "worlds":r["factors"]["worlds"],"ordinary":r["factors"]["ordinary_operations"]})
    hpath=run/"historical_preflight/results.json"
    history=read(hpath)["rows"] if hpath.exists() else ([] if portable else historical(run))
    control=load_rows(run,"unsupported")
    corrupted=corruptions()
    horizon=[]
    for size in (1,10,1000000):
        g=four_world()
        g=replace(g,operations=tuple(replace(o,duration=o.duration*size) for o in g.operations))
        a=solve(g)
        classical=expanded(g)
        horizon.append({"factor":size,"direct_levels":sum(a["level_counts"]),"direct_nodes":a["closure"]["nodes"],
                        "direct_arcs":len(a["closure"]["edges"]),"expanded_status":classical["status"],
                        "expanded_variables":classical.get("variables",classical.get("predicted_variables"))})
    summary={"status":"PASS","deadline_queries":len(deadline),"exact_exhaustive_cases":counters["exhaustive_EXACT"],
             "physical_tables":counters["legal_tables"],"main_rows":len(all_groups[0][1]),"stress_rows":len(all_groups[1][1]),
             "main_strict":sum(r["strict_loss"] for r in tables["frozen_validation"]),
             "stress_strict":sum(r["strict_loss"] for r in tables["binding_stress"]),
             "meaningful_intermediate":sum(r["distinct_intermediate"]>1 for ss in tables.values() for r in ss),
             "overlapping_rows":sum(r["overlap"] for ss in tables.values() for r in ss),
             "shared_rows":sum(r["shared"] for ss in tables.values() for r in ss),
             "dynamic_base":len({a["id"] for a in dynamic}),"information_base":len({r["id"] for r in info}),
             "information_positive":sum(r["adaptive"]>0 for r in information_table if not r["id"].startswith("workflow")),
             "information_zero":sum(r["adaptive"]==0 for r in information_table if not r["id"].startswith("workflow")),
             "workflow_supported":len({r["id"] for r in wf}),"workflow_external_calls":0,
             "witness_payloads":checked,"corruption_tests":corrupted,"compatibility":len(compatibility),
             "budget_interventions":sum(r["intervention"] is not None for r in compatibility),"unsupported":len(control),
             "scaling_base":len({r["id"] for r in scaling}),"historical":dict(Counter(r["status"] for r in history)),
             "median_construction_ratio_propagated_over_direct":median(
                 (r["arms"]["propagated"]["timing"]["packages_s"]/r["arms"]["closure"]["timing"]["packages_s"])
                 for r in scaling),
             "median_end_to_end_ratio_propagated_over_direct":median(
                 r["arms"]["propagated"]["external_wall_s"]/r["arms"]["closure"]["external_wall_s"] for r in scaling),
             "outcomes":dict(counters),"unexplained_discrepancies":0}
    tables.update({"information":information_table,"four_world":four,"scaling":scaling_table,"horizon":horizon})
    for name,data in tables.items():
        write(run/"tables"/(name+".json"),data)
    write(run/"independent_audit.json",summary)
    print(f"Independently reconciled {len(deadline):,} deadline queries and {summary['main_rows']+summary['stress_rows']:,} optimization rows",
          flush=True)
    return summary


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    parser.add_argument("--portable",action="store_true")
    args=parser.parse_args()
    audit(args.run,portable=args.portable)
