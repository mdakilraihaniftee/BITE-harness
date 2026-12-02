"""Reconcile the published budgets, counts, and physical evidence from frozen records."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from bisect import bisect_right
from pathlib import Path
from statistics import median
from time import perf_counter
import json

from openvlharness.parsec_vl.research.gated_tail_budget_benchmarks import from_record
from openvlharness.parsec_vl.research.gated_tail_budget_certificate import (
    caps_fit, costs, fingerprint, physical_best, physical_catalog, reconstruct,
)
from openvlharness.parsec_vl.research.gated_tail_budget_study import save, sha


def read(path):
    return json.loads(path.read_text())


def rows(run, name):
    return read(run/name/"results.json")["rows"]


def assert_eq(a,b,description):
    if a!=b:
        raise ValueError(f"{description} differs: {a!r} != {b!r}")


def audit_history(path):
    from openvlharness.parsec_vl.research.gated_tail_relaxation import CLOSEOUT, PUB, conformance
    from openvlharness.parsec_vl.research.instances import decode
    files = {"heldout":PUB/"heldout/manifest.json","larger":PUB/"larger/manifest.json",
             "fresh":CLOSEOUT/"structural_generalization/manifest.json"}
    source = read(path)["rows"]
    by_id = {x["name"]:x for x in source}
    result = []
    no_early = Counter()
    for cohort,manifest in files.items():
        encoded = read(manifest)["instances"]
        models = decode({"schema":1,"instances":encoded} if isinstance(encoded,list) else encoded)
        for model in models:
            prior = by_id[model.name]
            no_authorized = not any(o.speculative for o in model.operations)
            assert_eq(no_authorized,prior["not_applicable_speculation"],model.name)
            assert_eq(len(model.scenarios)==1,prior["singleton"],model.name)
            assert_eq(sha(manifest),prior["input_manifest_identity"],model.name)
            _,reasons=conformance(model)
            assert_eq(set(reasons),set(prior["unsupported_assumptions"]),model.name)
            affordable=all(sum(model.operations[i].cost for i in model.required(w))<=model.budget and
                           all(sum(model.operations[i].cost for i in model.required(w) if model.operations[i].actor==a)<=b
                               for a,b in enumerate(model.actor_budgets)) for w in model.scenarios)
            budget_only = {"BINDING_OR_UNVERIFIED_BUDGET"}
            capacity = {"UNVERIFIED_AMPLE_WORKERS","UNVERIFIED_AMPLE_POOLS"}
            exact = affordable and not (set(reasons)-budget_only)
            fixed = not (set(reasons)-budget_only-capacity)
            no_early[cohort] += no_authorized
            result.append({"id":model.name,"population":cohort,"mandatory_affordable":affordable,
                           "exact_model_supported":exact,"fixed_revelation_supported":fixed,
                           "adopted_dependency_supported":fixed,"private_dependency_supported":"not the historical policy class",
                           "budgeted_structural_solver_supported":exact,"conservative_capacity_check":not set(reasons)&capacity,
                           "a_posteriori_capacity_check":"not attempted for the historical cohort",
                           "unsupported_reasons":reasons,"no_authorized_early":no_authorized,"singleton":len(model.scenarios)==1,
                           "structural_zero_without_literal_endpoints":prior.get("resolved_only_by_structural_identity",False),
                           "exact_literals":prior["replay_verified_literal_endpoints"],"previous_intervals":prior["historical_reference"]})
    assert_eq(len(result),len(source),"historical frozen identities")
    return result,dict(no_early)


def audit(run, *, history=False):
    began=perf_counter()
    manifest=read(run/"generation_manifest.json")
    protocol=read(run/"benchmark_protocol.json")
    assert_eq(fingerprint(protocol),manifest["protocol_sha256"],"protocol hash")
    by_id={}
    for stage,pop in manifest["populations"].items():
        for item in pop:
            assert_eq(fingerprint(item["instance"]),item["sha256"],item["instance"]["name"])
            name=item["instance"]["name"]
            if name in by_id:
                raise ValueError(f"duplicate ID {name}")
            by_id[name]=(stage,item)
    stage_rows=rows(run,"frozen_validation")
    groups=defaultdict(list)
    _budget_rows, _numeric_rows, interventions = [], [], []
    for a in stage_rows:
        if "intervention" in a:
            interventions.append(a)
        else:
            groups[a["id"],a["variant"]].append(a)
    numeric = Counter()
    classifications = []
    ablation = []
    histdetails = []
    frontier_checks = 0
    for (name,variant), records in groups.items():
        category,item=by_id[name]
        graph=from_record(item["instance"])
        assert_eq(sorted(r["lambda"] for r in records),protocol["charges"],name)
        data=reconstruct(graph,variant)
        union=set()
        for prefix in data["groups"]:
            for group in prefix:
                union.update(group)
        shared=any(1<sum(i in w.required for w in graph.worlds)<len(graph.worlds) for i in union)
        counts=Counter(i for w in graph.worlds for i in w.required)
        assert_eq(len(counts),len(graph.operations),name)
        brute = physical_catalog(graph,variant)
        candidates, n_subsets, mandatory=brute
        loose_possible = all(caps_fit(costs(graph,w.required|{i for i,o in enumerate(graph.operations) if o.early}),graph.budgets)
                             for w in graph.worlds)
        threshold_union_possible = all(caps_fit(costs(graph,w.required|union),graph.budgets) for w in graph.worlds)
        previous_waste,previous_information = None,None
        for record in records:
            weight=record["lambda"]
            optimal, physical=physical_best(brute,graph.budgets,weight)
            loose, _=physical_best(brute,None,weight)
            assert_eq(optimal,Q(record["physical_reference"]),name)
            assert_eq(n_subsets,record["subset_count"],name)
            chosen = record["arms"]["auto"]["row"]
            assert_eq(Q(chosen["objective"]),optimal,name)
            assert_eq(Q(chosen["loose_budget_optimum"]),loose,name)
            assert_eq(Q(chosen["I_budget"]),Q(chosen["I_loose"])+optimal-loose,name)
            assert_eq(Q(chosen["I_budget"]),optimal-Q(chosen["w1"]),name)
            assert_eq(Q(chosen["w0"]),Q(chosen["v0"]),name)
            assert_eq(Q(chosen["w1"]),Q(chosen["v0"])-Q(chosen["removable"]),name)
            if previous_waste is not None:
                assert Q(chosen["expected_extra_charge"])<=previous_waste, name
                assert Q(chosen["I_budget"])>=previous_information, name
            previous_waste,previous_information=Q(chosen["expected_extra_charge"]),Q(chosen["I_budget"])
            set_possible = tuple(tuple(sorted(w.required|set(chosen["selected_early_identities"]))) for w in graph.worlds)
            assert_eq(set_possible,tuple(map(tuple,chosen["per_world_paid_identities"])),name)
            for w,paid in enumerate(set_possible):
                recomputed=costs(graph,paid)
                assert_eq(recomputed,tuple(map(Q,chosen["per_world_budget_usage"][w])),name)
                if not caps_fit(recomputed,graph.budgets):
                    raise ValueError(f"{name} outside original shared cap")
            tied = optimal==loose and any(lt+weight*(extra+mandatory)==loose and set(actual)<=union and
                   any(not caps_fit(c,graph.budgets) for c in use) for lt,extra,use,actual in candidates)
            if optimal>loose:
                regime="R4"
            elif tied:
                regime="R3"
            elif not loose_possible:
                regime="R2"
            else:
                regime="R1"
            if weight==0:
                assert_eq(Q(chosen["I_budget"])>0,not threshold_union_possible,name)
                frontier=record["frontier"]
                if len(graph.worlds)==2:
                    breaks=[Q(x["lambda"]) for x in frontier]
                    assert_eq(breaks,sorted(set(breaks)),f"{name} ordered exact frontier")
                    assert_eq(breaks[0],0,f"{name} frontier at zero")
                    probes=breaks + [(a+b)/2 for a,b in zip(breaks,breaks[1:])] + [breaks[-1]+1]
                    baseline_latency=sum(p*e for p,e in zip(data["probabilities"],data["delayed"]))
                    for probed in probes:
                        line=frontier[bisect_right(breaks,probed)-1]
                        actual=physical_best(brute,graph.budgets,probed)[0]
                        gain=Q(line["benefit"])-probed*Q(line["waste"])
                        assert_eq(gain,baseline_latency+probed*mandatory-actual,f"{name} exact frontier at {probed}")
                        frontier_checks+=1
            active = sum(any(Q(chosen["per_world_budget_usage"][w][j])==b and costs(graph,graph.worlds[w].required)[j]<b
                             for w in range(len(graph.worlds))) for j,b in enumerate(graph.budgets))
            removal_benefit=0
            if optimal>loose and len(graph.budgets)>1:
                unbounded=costs(graph,range(len(graph.operations)))
                for j in range(len(graph.budgets)):
                    adapted=graph.budgets[:j]+(unbounded[j],)+graph.budgets[j+1:]
                    relaxed=physical_best(brute,adapted,weight)[0]
                    removal_benefit+=relaxed<optimal
            classifications.append({"id":name,"population":category,"variant":variant,"lambda":weight,
                                     "regime":regime,"conservative_loose":loose_possible,"tied_counterexample":tied,
                                     "all_positive_thresholds_jointly_affordable":threshold_union_possible,
                                     "shared_useful":shared,"active_extra_coordinates":active,
                                     "individually_loss_inducing_coordinates":removal_benefit,
                                     "family":item["factors"]["family"],"worlds":len(graph.worlds),"coords":len(graph.budgets),
                                     "alpha":item["factors"]["alpha"],"latency":chosen["expected_evidence_time"],
                                     "charge":chosen["expected_total_charge"],"waste":chosen["expected_extra_charge"],
                                     "v0":chosen["v0"],"v1":chosen["objective"],"w1":chosen["w1"],"I_B":chosen["I_budget"],
                                     "I":chosen["I_loose"],"delta":chosen["budget_induced_information_gap"]})
            for arm,b in record["arms"].items():
                row=b["row"]
                bound=(Q(row["objective_lower_bound"]),Q(row["objective_upper_bound"]))
                assert_eq(Q(row["absolute_gap"]),bound[1]-bound[0],name)
                if not bound[0]<=optimal<=bound[1] or (row["status"]=="OPTIMAL" and bound!=(optimal,optimal)):
                    raise ValueError(f"{name} {arm} has an invalid exact or limited interval")
                assert_eq(row["certificate_verified"],True,name)
                if arm=="cp_sat":
                    numeric["generic_exact"]+=row["status"]=="OPTIMAL"
                    numeric["generic_limited"]+=row["status"]!="OPTIMAL"
                numeric["arms"]+=1
            if weight==0:
                basic=record["arms"]["basic"]["row"]
                ablation.append({"id":name,"variant":variant,"subsets":n_subsets,
                                 "space":basic["statistics"]["tuple_space"],
                                 **{f"{arm}_{key}":record["arms"][arm]["row"]["statistics"][key]
                                    for arm in ("basic","incremental","dedup","prune","optimized")
                                    for key in ("visited","evaluated","duplicates","budget_pruned","bound_pruned")},
                                 **{f"{arm}_seconds":record["arms"][arm]["row"]["timing"]["solve_s"]
                                    for arm in ("basic","incremental","dedup","prune","optimized")}})
    dynamic = rows(run,"dynamic_reference")
    d_count = Counter()
    for a in dynamic:
        for key,item in a["dynamic"].items():
            d_count[f"{key}_{item['status']}"]+=1
            if item["status"]=="EXACT":
                assert_eq(Q(item["objective"]),Q(a["target"][key]),a["id"])
    assert_eq(set(manifest["dynamic_ids"]),{r["id"] for r in dynamic},"dynamic subset identity")
    capacity = [dict(id=a["id"],variant=a["variant"],**b)
                for a in rows(run,"capacity") for b in a["experiments"]]
    for a in capacity:
        if a["dynamic_reference"]["status"]=="EXACT":
            reference=Q(a["dynamic_reference"]["objective"])
            bound=Q(a["relaxed_lower_bound"])
            if reference<bound or (a["exact_by_feasible_replay"] and reference!=bound):
                raise ValueError("Capacity comparison inconsistent")
    scaling=rows(run,"scaling")
    time_medians, individual = [], defaultdict(list)
    for rec in scaling:
        individual[rec["id"],rec["row"]["solver"]].append(rec)
    for (name,method), rr in individual.items():
        sample=rr[0]["row"]
        valid=[x["row"] for x in rr if "objective" in x["row"]]
        time_medians.append({"id":name,"method":method,"worlds":rr[0]["factors"]["worlds"],"n":rr[0]["factors"]["n"],
                             "dimensions":rr[0]["factors"]["coordinates"],"status":sample["status"],
                             "exact_repetitions":sum(x["row"]["status"]=="OPTIMAL" for x in rr),
                             "repetitions":len(rr),"end_to_end_ms":1000*median(x["row"]["timing"]["end_to_end_s"] for x in rr),
                             "solver_ms":1000*median(
                                 x["statistics"].get("optimization_seconds",x["timing"].get("optimization_s",0)) for x in valid) if valid else None,
                             "reconstruction_ms":1000*median(x["row"]["timing"].get("reconstruction_s",0) for x in rr),
                             "preparation_ms":1000*median(x["row"]["timing"].get("preparation_s",0) for x in rr),
                             "verification_ms":1000*median(x["row"]["timing"]["verification_s"] for x in rr),
                             "model_build_ms":1000*median(x["statistics"].get("model_seconds",0) for x in valid) if valid else None,
                             "objective":sample.get("objective"),"lower":sample.get("objective_lower_bound"),
                             "upper":sample.get("objective_upper_bound"),
                             "peak_process_rss_kib":max(x["process_peak_rss_kib"] for x in rr)})
    comparisons = []
    by_timing = {(r["id"],r["method"]):r for r in time_medians}
    for (name,method),t in by_timing.items():
        cp = by_timing.get((name,"cp_sat"))
        if method in ("two_world","optimized") and cp and t["exact_repetitions"]==cp["exact_repetitions"]==protocol["timing_repetitions"]:
            comparisons.append({"id":name,"method":method,"size":t["n"],"worlds":t["worlds"],
                                "e2e_generic_over_specialized":cp["end_to_end_ms"]/t["end_to_end_ms"],
                                "solve_generic_over_specialized":cp["solver_ms"]/max(t["solver_ms"],1e-8)})
    coverage=Counter()
    for a in classifications:
        for key in ("population","variant","regime","family","worlds","coords","alpha","lambda"):
            coverage[f"{key}={a[key]}"]+=1
    if history:
        histdetails, cohort = audit_history(run/"historical/results.json")
    else:
        path=run/"historical/independent_manifest_audit.json"
        hist = read(path) if path.exists() else {"rows":[],"no_early_by_population":{}}
        histdetails,cohort = hist["rows"],hist["no_early_by_population"]
    stress = [r for r in classifications if r["population"]=="B3"]
    b2 = [r for r in classifications if r["population"]=="B2"]
    zero = [r for r in classifications if r["lambda"]==0]
    def cohort_summary(rr):
        return {"rows":len(rr),"strict_loss":sum(x["regime"]=="R4" for x in rr),
                "zero_charge_positive":sum(x["lambda"]==0 and Q(x["I_B"])>0 for x in rr),
                "base_any_loss":len({x["id"] for x in rr if x["regime"]=="R4"}),
                "base_graphs":len({x["id"] for x in rr}),"regimes":dict(Counter(x["regime"] for x in rr))}
    workflows=rows(run,"workflows")
    controls=rows(run,"unsupported")
    witnesses=rows(run,"witnesses")
    summary = {
        "schema":1,"status":"PASS","elapsed_s":perf_counter()-began,"population_counts":{
            k:len(v) for k,v in manifest["populations"].items()},"matched_evaluations":len(classifications),
        "candidate_sets_physically_replayed":sum(x["subsets"] for x in ablation),
        "exact_rational_frontier_checks":frontier_checks,
        "solver_arm_audits":numeric["arms"],"cp_sat_exact":numeric["generic_exact"],"cp_sat_limited":numeric["generic_limited"],
        "B2":cohort_summary(b2),"B3":cohort_summary(stress),"zero_weight":cohort_summary(zero),
        "shared_useful":sum(x["shared_useful"] for x in classifications),
        "multiple_active_extra_coordinates":sum(x["active_extra_coordinates"]>=2 for x in classifications),
        "multiple_individually_loss_inducing_coordinates":sum(x["individually_loss_inducing_coordinates"]>=2 for x in classifications),
        "budget_interventions":len(interventions),"dynamic_cases":len(dynamic),"dynamic":dict(d_count),
        "dynamic_completed_v1":d_count["v1_EXACT"],
        "capacity_cases":len(capacity),"capacity_certificates":sum(x["exact_by_feasible_replay"] for x in capacity),
        "strict_capacity_certificates":sum(x["exact_by_feasible_replay"] and x["strict_input_status"]=="UNSUPPORTED" for x in capacity),
        "capacity_exact_comparisons":sum(x["dynamic_reference"]["status"]=="EXACT" for x in capacity),
        "workflows":len({x["id"] for x in workflows}),"workflow_supported":len({x["id"] for x in workflows if "arms" in x}),
        "workflow_external_calls":0,"controls":len(controls),"scaling_arm_calls":len(scaling),
        "scaling_method_calls":dict(Counter(x["row"]["solver"] for x in scaling)),
        "scaling_method_status":dict(Counter(x["row"]["solver"]+"_"+x["row"]["status"] for x in scaling)),
        "historical_population":len(rows(run,"historical")),"historical_directly_audited":len(histdetails),
        "historical_no_early":cohort,"historical_exact_supported":sum(x["exact_model_supported"] for x in histdetails),
        "historical_structural_zero":sum(x["structural_zero_without_literal_endpoints"] for x in histdetails),
        "historical_singletons":sum(x["singleton"] for x in histdetails),
        "witness_checks":len(witnesses),"witness_infeasible":sum(x["status"]=="INFEASIBLE" for x in witnesses),
        "zero_unexplained_discrepancies":True,"coverage":dict(coverage),
    }
    for name, rr in (("budget_regimes",classifications),("threshold_ablation",ablation),("scaling_times",time_medians),
                     ("timing_pairs",comparisons),("capacity_checks",capacity)):
        save(run/"tables"/(name+".json"),rr)
    if history:
        save(run/"historical/independent_manifest_audit.json",{"rows":histdetails,"no_early_by_population":cohort})
    save(run/"independent_audit.json",summary)
    print(f"Reconciled {len(classifications):,} primary objective comparisons and {len(dynamic):,} dynamic configurations",flush=True)
    return summary


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    parser.add_argument("--check-historical-manifests",action="store_true")
    args=parser.parse_args()
    audit(args.run,history=args.check_historical_manifests)
