"""Staged, checkpointed benchmark entry point for the offline budget study."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from fractions import Fraction as Q
from hashlib import sha256
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import resource
import sys
from time import perf_counter

from .gated_tail_budget_benchmarks import UNSUPPORTED, from_record, layout, make_manifest, shared_budget, witness_graphs
from .gated_tail_budget_certificate import canonical_json, fingerprint, physical_best, physical_catalog, verify
from .gated_tail_budget_dynamic import capacity_check, dynamic_values
from .gated_tail_budgeted import dp_applicable, prepare, solve_budgeted, two_world_frontier
from .gated_tail_integer_reference import encode

HERE = Path(__file__).resolve().parent
PROTOCOL = Path("docs/icaps2027/gated_tail_budgeted/benchmark_protocol.json")
HISTORY = Path("outputs/parsec_vl/icaps2027-closure/attempt1-20261202/historical/results.json")
SOURCES = (
    "gated_tail_budget_study.py","gated_tail_budgeted.py","gated_tail_integer_reference.py","gated_tail_budget_benchmarks.py",
    "gated_tail_budget_dynamic.py","gated_tail_budget_certificate.py","gated_tail_model.py","gated_tail_closure.py",
    "gated_tail_budget.py","gated_tail_bruteforce.py","gated_tail_cases.py","matched_reference.py","reference.py",
)


def save(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    staging = path.with_suffix(path.suffix+".tmp")
    staging.write_text(canonical_json(value)+"\n")
    staging.replace(path)


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def stamp(path):
    path.with_suffix(".sha256").write_text(f"{sha(path)}  {path.name}\n")


def source_identity():
    return {f:sha(HERE/f) for f in SOURCES}


def exact_search(task):
    item, protocol, stage, interventions = task
    original = from_record(item["instance"])
    result = []
    for variant in protocol["variants"]:
        began = perf_counter()
        catalog = physical_catalog(original,variant)
        catalog_seconds = perf_counter()-began
        weights = set(protocol["charges"])
        if stage=="witnesses":
            weights.update((original.charge_weight,100,150))
        for weight in sorted(weights):
            graph = replace(original,charge_weight=weight)
            mandatory = physical_best(catalog,graph.budgets,weight)
            if mandatory is None:
                row = solve_budgeted(graph,variant)
                if row["status"]!="INFEASIBLE":
                    raise AssertionError((graph.name,row))
                result.append({"id":graph.name,"variant":variant,"lambda":weight,"status":row["status"],
                               "subset_count":catalog[1]})
                continue
            p = prepare(graph,variant)
            exact, physical = mandatory
            methods = ["auto","cp_sat"]
            if weight==0:
                methods+=["basic","incremental","dedup","prune","optimized","closure"]
                if len(graph.worlds)==2:
                    methods.append("two_world")
            arms = {}
            for method in methods:
                row = solve_budgeted(graph,variant,method=method,prepared=p,seconds=protocol["generic_seconds"],
                                     nodes=protocol["enumeration_nodes"])
                if not row.get("objective") and "objective" not in row:
                    raise AssertionError((graph.name,variant,method,row))
                t = perf_counter()
                evidence = verify(graph,variant,row,p.loose,independent_optimum=exact,
                                  include=stage=="witnesses" and method=="auto")
                row["timing"]["verification_s"] = perf_counter()-t
                row["certificate_verified"] = True
                arms[method] = {"row":row,"evidence":evidence}
            if arms["auto"]["row"]["status"]!="OPTIMAL":
                raise AssertionError((graph.name,"tiny structural search did not finish"))
            result.append({"id":graph.name,"variant":variant,"lambda":weight,"factors":item["factors"],
                           "subset_count":catalog[1],"distinct_actual_subsets":len(catalog[0]),
                           "physical_reference":exact,"reference_early":physical[3],"catalog_seconds":catalog_seconds,
                           "status":"VERIFIED","arms":arms,
                           "frontier":two_world_frontier(p) if len(p.worlds)==2 and weight==0 else None})
        if original.name in interventions:
            prior = None
            for alpha in (Q(0),Q(1,4),Q(1,2),Q(1)):
                graph = replace(original,charge_weight=0,budgets=shared_budget(original,alpha))
                exact, _ = physical_best(catalog,graph.budgets,0)
                if prior is not None and exact>prior:
                    raise AssertionError("Budget monotonicity violated")
                prior = exact
                p = prepare(graph,variant)
                row = solve_budgeted(graph,variant,prepared=p)
                result.append({"id":graph.name,"variant":variant,"intervention":alpha,"row":row,
                               "verification":verify(graph,variant,row,p.loose,independent_optimum=exact)})
    return result


def dynamic_search(task):
    item, protocol = task
    original = from_record(item["instance"])
    result = []
    for variant in protocol["variants"]:
        for weight in protocol["charges"]:
            graph = replace(original,charge_weight=weight)
            model = dynamic_values(graph,variant,protocol["dynamic_seconds"],protocol["dynamic_states"])
            solver = solve_budgeted(graph,variant)
            expected = {"v0":solver["v0"],"v1":solver["objective"],"w0":solver["w0"],"w1":solver["w1"]}
            for key,row in model.items():
                if row["status"]=="EXACT" and row["objective"]!=expected[key]:
                    raise AssertionError((graph.name,variant,weight,key,row,expected[key]))
            result.append({"id":graph.name,"variant":variant,"lambda":weight,"dynamic":model,"target":expected})
    return result


def scaling_search(task):
    item, protocol = task
    base = from_record(item["instance"])
    size = len(base.operations)
    worlds = len(base.worlds)
    result = []
    factor = item["factors"]
    variant = "private" if factor["layout_replicate"]%2==0 else "adopted"
    graph = replace(base,charge_weight=50 if factor["layout_replicate"]%2 else 0)
    methods = ["closure","cp_sat","two_world"] if worlds==2 else ["closure","cp_sat","optimized"]
    inspection = prepare(graph,variant)
    if worlds in (3,4) and size<=50:
        methods.append("basic")
    if dp_applicable(inspection):
        methods.append("scalar_dp")
    for rep in range(protocol["timing_repetitions"]):
        rotated = (rep+factor["layout_replicate"])%len(methods)
        order = methods[rotated:]+methods[:rotated]
        assembled = {}
        for order_index,method in enumerate(order):
            start = perf_counter()
            row = solve_budgeted(graph,variant,method=method,seconds=protocol["scaling_seconds"],
                                 nodes=protocol["enumeration_nodes"])
            end_solve = perf_counter()
            if "objective" in row:
                evidence = verify(graph,variant,row,inspection.loose,require_proof=False)
                row["certificate_verified"] = evidence["verification_status"] in {
                    "OPTIMALITY_PROVED","OPTIMALITY_INDEPENDENTLY_CONFIRMED"}
            else:
                evidence = None
            end = perf_counter()
            row["timing"] = row.get("timing",{})|{"end_to_end_s":end-start,"verification_s":end-end_solve,
                                                 "total_solver_s":end_solve-start}
            assembled[method] = row
            result.append({"id":graph.name,"factors":factor,"variant":variant,"lambda":graph.charge_weight,
                           "timing_repetition":rep,"position":order_index,"row":row,"evidence":evidence,
                           "process_peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
        optimum = {r["objective"] for r in assembled.values() if r.get("status")=="OPTIMAL"}
        if len(optimum)>1:
            raise AssertionError((graph.name,optimum))
        if optimum:
            target,=optimum
            for arm,row in assembled.items():
                if "objective_lower_bound" in row and not row["objective_lower_bound"]<=target<=row["objective_upper_bound"]:
                    raise AssertionError((graph.name,arm,"invalid interval"))
    return result


def workflow_search(task):
    item, protocol = task
    original = from_record(item["instance"])
    meta = item["factors"]
    if not meta["exact_model_applicability"]:
        return [{"id":original.name,"workflow":meta,"status":solve_budgeted(meta)["status"],
                 "fallback":"existing independently constrained runtime policy unchanged"}]
    result = []
    for alpha in (Q(0),Q(1)):
        case = replace(original,budgets=shared_budget(original,alpha))
        for variant in protocol["variants"]:
            p = prepare(case,variant)
            expected,_ = physical_best(physical_catalog(case,variant),case.budgets,case.charge_weight)
            arms = {}
            for method in ("auto","cp_sat"):
                row = solve_budgeted(case,variant,method=method,prepared=p,seconds=protocol["generic_seconds"])
                arms[method] = {"row":row,"evidence":verify(case,variant,row,p.loose,independent_optimum=expected,include=True)}
            result.append({"id":case.name,"variant":variant,"alpha":alpha,"workflow":meta,"arms":arms})
    return result


def capacity_search(task):
    item, protocol = task
    graph = from_record(item["instance"])
    return [{"id":graph.name,"variant":variant,
             "experiments":capacity_check(graph,variant,item["factors"]["regimes"],solve_budgeted,
                                          protocol["dynamic_seconds"],protocol["dynamic_states"])}
            for variant in protocol["variants"]]


def reject(inputs):
    if not hasattr(inputs,"operations"):
        return solve_budgeted(inputs)
    row = solve_budgeted(inputs)
    if row["status"] not in {"UNSUPPORTED","INVALID_INPUT","INFEASIBLE"}:
        raise AssertionError((inputs.name,row))
    return row


def controls():
    witness_graphs()[16]
    result = [{"control":key,"explanation":reason,"raw":reject({"model":key}),"fallback":"retain existing safe policy"}
              for key,reason in UNSUPPORTED.items()]
    g = witness_graphs()[16]
    malformed = {
        "empty_worlds":replace(g,worlds=()),
        "duplicate_ids":replace(g,operations=(g.operations[0],replace(g.operations[1],name=g.operations[0].name),g.operations[2])),
        "negative_cost":replace(g,operations=(g.operations[0],replace(g.operations[1],charge=-1),g.operations[2])),
        "negative_budget":replace(g,budgets=(-1,2)),
        "invalid_worker_zero":replace(g,workers=0),
        "unverified_workers":replace(g,workers=1),
        "unverified_pools":replace(g,capacities=(1,)),
        "mandatory_exceeds":replace(g,budgets=(1,1)),
        "future_dep":replace(g,operations=(g.operations[0],replace(g.operations[1],parents=(2,)),g.operations[2])),
        "zero_probability":replace(g,worlds=(replace(g.worlds[0],weight=0),g.worlds[1])),
        "nonclosed_world":replace(g,operations=(g.operations[0],g.operations[1],replace(g.operations[2],parents=(1,)))),
    }
    result.extend({"control":key,"raw":reject(case),"original_sha256":fingerprint(asdict(case))} for key,case in malformed.items())
    try:
        encode((Q(1,2**80+7), Q(1,2**80+13)),Q(1))
    except OverflowError as error:
        result.append({"control":"integer_overflow","raw":{"status":"UNSUPPORTED","limitations":[str(error)]}})
    else:
        raise AssertionError("Unsafe exact integer scaling accepted")
    return result


def historical_rows(path):
    prior = json.loads(path.read_text())
    result = []
    for old in prior["rows"]:
        item = {k:old[k] for k in ("name","population","status","input_manifest_identity","instance_sha256",
                                  "singleton","not_applicable_speculation","bounds","strict_subclass",
                                  "unsupported_assumptions","structural_zero_without_historical_endpoint")}
        item["historical_original_status"] = old["status"]
        item["historical_reference"] = old["previous"]
        item["replay_verified_literal_endpoints"] = {k:item["bounds"][k] for k in item["bounds"]
                                                     if item["bounds"][k][0]==item["bounds"][k][1]}
        if old["not_applicable_speculation"]:
            item["new_structural_certificate"] = "V0=V1 and W0=W1 because the early policy class is identical"
            item["speculation"] = ["0","0"]
            item["resolved_only_by_structural_identity"] = not {"v0","v1"}<=item["replay_verified_literal_endpoints"].keys()
        if old["singleton"]:
            item["structural_perfect_information"] = "V0=W0 and V1=W1 because operational support comprises one world"
        result.append(item)
    return {"prior_historical_sha256":sha(path),"rows":result}


def execute(path, identity, tasks, worker, count, wall):
    if path.exists():
        data = json.loads(path.read_text())
        if data["execution_identity"]!=identity:
            raise ValueError(f"Resume identity mismatch for {path}")
        return data
    arrived = []
    began = perf_counter()
    with ProcessPoolExecutor(max_workers=count) as executor:
        for rows in executor.map(worker,tasks,chunksize=1):
            arrived.extend(rows)
            if perf_counter()-began>wall:
                raise TimeoutError(f"Global per-stage wall cap exceeded for {path}")
    data = {"execution_identity":identity,"wall_seconds":perf_counter()-began,"rows":arrived}
    save(path,data)
    return data


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("stage",choices=("freeze","development","witnesses","primary","dynamic","scaling","workflows","controls","historical"))
    parser.add_argument("--out", required=True,type=Path)
    parser.add_argument("--protocol",type=Path,default=PROTOCOL)
    parser.add_argument("--history",type=Path,default=HISTORY)
    args = parser.parse_args(argv)
    protocol = json.loads(args.protocol.read_text())
    out = args.out
    manifest_path = out/"generation_manifest.json"
    solver_version = importlib.metadata.version("ortools")
    if solver_version!=protocol["generic_version"]:
        raise ValueError("Comparator version differs from frozen protocol")
    identity = {"sources":source_identity(),"protocol":fingerprint(protocol),"ortools":solver_version,
                "python":platform.python_version()}
    if args.stage=="freeze":
        data = make_manifest(protocol)
        if manifest_path.exists() and sha256((canonical_json(data)+"\n").encode()).hexdigest()!=sha(manifest_path):
            raise ValueError("Frozen manifest differs from regenerated bytes")
        save(manifest_path,data)
        stamp(manifest_path)
        save(out/"benchmark_protocol.json",protocol)
        stamp(out/"benchmark_protocol.json")
        save(out/"source_identity.json",identity)
        cpu = next((line.split(":",1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
                    if line.startswith("model name")),None) if Path("/proc/cpuinfo").exists() else None
        save(out/"environment.json",{"python":sys.version,"platform":platform.platform(),"cpu":cpu,
                                   "cpu_count":os.cpu_count(),"worker_processes":protocol["max_workers"],
                                   "generic_threads":1,"ortools":solver_version,"network_required_at_runtime":False})
        save(out/"preregistration.json",{"protocol":identity["protocol"],"manifest":sha(manifest_path),"sources":identity["sources"],
                                         "analysis_unit":"base graph","variants":"paired","source_models":"original finite DAGs"})
        stamp(out/"preregistration.json")
        print("Frozen", {k:len(v) for k,v in data["populations"].items()}, flush=True)
        return
    if args.stage=="development":
        graphs = [layout(f"dev-{i:03}",protocol["development_seed"],i%6,i) for i in range(protocol["development"])]
        rows = [(asdict(g),m) for g,m in graphs]
        tasks = [({"instance":r,"factors":m},protocol,"development",()) for r,m in rows]
        normalized = json.loads(canonical_json(tasks))
        data=execute(out/"development/results.json",identity,normalized,exact_search,protocol["max_workers"],protocol["global_wall_seconds"])
    else:
        if identity != json.loads((out/"source_identity.json").read_text()):
            raise ValueError("Sources, protocol, Python or integer comparator differ from frozen provenance")
        manifest = json.loads(manifest_path.read_text())
        identity = identity | {"manifest":sha(manifest_path)}
        pops = manifest["populations"]
        stages = {
            "witnesses":("witnesses/results.json", [(item,protocol,"witnesses",()) for item in pops["B1"]],exact_search),
            "primary":("frozen_validation/results.json",[(item,protocol,"primary",manifest["intervention_ids"])
                                                           for item in pops["B2"]+pops["B3"]],exact_search),
            "dynamic":("dynamic_reference/results.json",[(item,protocol) for item in pops["B2"]+pops["B3"]
                                                           if item["instance"]["name"] in manifest["dynamic_ids"]],dynamic_search),
            "scaling":("scaling/results.json",[(item,protocol) for item in pops["B5"]],scaling_search),
            "workflows":("workflows/results.json",[(item,protocol) for item in pops["B7"]],workflow_search),
        }
        if args.stage=="controls":
            save(out/"unsupported/results.json",{"execution_identity":identity,"rows":controls()})
            stages["controls"] = ("capacity/results.json",[(item,protocol) for item in pops["capacity"]],capacity_search)
        if args.stage=="historical":
            data = historical_rows(args.history)
            save(out/"historical/results.json",data)
        else:
            if args.stage in {"primary","dynamic","scaling","workflows","controls"} and not (out/"witnesses/results.json").exists():
                raise ValueError("Analytical witness gate is required first")
            path,tasks,worker=stages[args.stage]
            data=execute(out/path,identity,tasks,worker,protocol["max_workers"],protocol["global_wall_seconds"])
    print(args.stage,len(data["rows"]),f"{data.get('wall_seconds',0):.3f}s",flush=True)


if __name__=="__main__":
    main()
