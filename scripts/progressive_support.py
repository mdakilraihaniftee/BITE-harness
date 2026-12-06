"""Matched small-horizon controls and workflow floor audit from the locked inputs."""

from dataclasses import replace
from fractions import Fraction as Q
from pathlib import Path
from time import perf_counter
import argparse

from progressive_audit import eq
from openvlharness.parsec_vl.research.progressive_benchmarks import shared_budget
from openvlharness.parsec_vl.research.progressive_closure import solve
from openvlharness.parsec_vl.research.progressive_integer_reference import physical_sat
from openvlharness.parsec_vl.research.progressive_model import decode
from openvlharness.parsec_vl.research.progressive_oracle import deadline_oracle, prepare
from openvlharness.parsec_vl.research.progressive_reference import exhaustive
from openvlharness.parsec_vl.research.progressive_study import read, write
from openvlharness.parsec_vl.research.progressive_time_expanded import expanded


def support(run):
    manifest=read(run/"generation_manifest.json")
    protocol=read(run/"benchmark_protocol.json")
    rows=[]
    start=perf_counter()
    for item in manifest["exhaustive"]:
        g=decode(item["instance"])
        matched=replace(g,budget=None)
        small=expanded(matched)
        structural=solve(matched)
        if small["status"]=="OPTIMAL":
            eq(small["objective"],structural["upper"],g.identity)
        candidates=[]
        s=prepare(g)
        for name,step in (("below",-Q(1,2)),("at",Q()),("above",Q(1,2))):
            deadline=(s.floors[0]+step,*s.floors[1:])
            oracle=deadline_oracle(g,deadline,structure=s)
            ex=exhaustive(g,deadline,maximum=protocol["exhaustive_limit"])
            cp=physical_sat(g,deadlines=deadline,seconds=protocol["generic_seconds"])
            if ex["status"]=="EXACT":
                eq(oracle.get("starts"),ex["greatest"],g.identity)
            if cp["status"] in ("OPTIMAL","INFEASIBLE"):
                eq(cp["status"]=="OPTIMAL",oracle["status"]=="FEASIBLE",g.identity)
            candidates.append({"direction":name,"deadline":deadline,"physical":oracle.get("starts") is not None,
                               "status":oracle["status"],"physical_cp_sat":cp["status"],"exhaustive":ex["status"],
                               "legal_tables":ex["legal_tables"],"minimum_budget":oracle.get("minimum_budget")})
        rows.append({"id":g.identity,"expanded_status":small["status"],"grounded_objective":structural["upper"],
                     "expanded":small.get("objective"),"expanded_nodes":small.get("variables"),
                     "expanded_arcs":small.get("arcs"),"expanded_wall_s":small.get("end_to_end_s"),
                     "compact_nodes":structural["closure"]["nodes"],"compact_arcs":len(structural["closure"]["edges"]),
                     "compact_wall_s":structural["timing"]["end_to_end_s"],"floor_checks":candidates})
    write(run/"expanded_controls/results.json",{"rows":rows,"seconds":perf_counter()-start})
    workflows=[]
    for item in manifest["workflows"]:
        g=decode(item["instance"])
        for sem in ("private","adopted"):
            for alpha in (0,1):
                m=replace(g,semantics=sem,budget=shared_budget(g,alpha))
                s=prepare(m)
                opt=solve(m)
                metrics=deadline_oracle(m,opt["metrics"]["completion"],structure=s)
                if metrics["status"]!="FEASIBLE":
                    raise ValueError("Workflow exact policy is incompatible with own minimum sufficient budget")
                workflows.append({"id":m.identity,"semantics":sem,"alpha":alpha,"floors":s.floors,
                                  "probe_completions":tuple(t for t,_ in m.calendar()),
                                  "required_paid_sets":metrics["paid"],"minimum_budget":metrics["minimum_budget"],
                                  "start_table":metrics["starts"],"objective":opt["upper"],"external_calls":0})
    write(run/"workflows/physical_floor_supplement.json",{"rows":workflows,
          "unsupported":manifest["unsupported_workflow"]})
    information = read(run/"information/results.json")["rows"]
    loose = {row["id"]:row for row in information if Q(row["alpha"])==1}
    by_id = {r["instance"]["identity"]:r for r in manifest["main"]}
    refinement = []
    for row in information:
        identity = row["id"]
        model = decode(by_id[identity]["instance"])
        budget = tuple(Q(x) for x in row["budget"])
        model = replace(model,budget=budget)
        structures = {mode:prepare(replace(model,information=mode)) for mode in ("final","progressive","perfect")}
        deadlines = {"mandatory_only":structures["final"].baseline_times,
                     "progressive_optimized":tuple(map(Q,row["values"]["progressive"]["metrics"]["completion"])),
                     "perfect_earliest":tuple(map(Q,row["PI_deadlines"]))}
        for purpose,D in deadlines.items():
            caps = {mode:deadline_oracle(structures[mode].model,D,structure=structures[mode]).get("minimum_budget")
                    for mode in structures}
            for coarse,fine in (("final","progressive"),("progressive","perfect")):
                if caps[coarse] is not None and (caps[fine] is None or any(a>b for a,b in zip(caps[fine],caps[coarse]))):
                    raise ValueError("Matched refinement increases a necessary budget")
            refinement.append({"id":identity,"alpha":row["alpha"],"purpose":purpose,"deadlines":D,
                               "minimum_caps":caps,"budget_induced_residual":Q(row["gaps"]["residual"])-
                               Q(loose[identity]["gaps"]["residual"])})
    write(run/"information/minimum_cap_refinement.json",{"rows":refinement})
    print("Checked",len(rows),"matched small time expansions and",len(workflows),"workflow floor/charge cases",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("run",type=Path)
    support(p.parse_args().run)
