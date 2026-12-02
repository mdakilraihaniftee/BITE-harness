"""Verify packaged scheduling results, independent witness payloads and replay equality."""

from dataclasses import replace
from fractions import Fraction as Q
from pathlib import Path
import argparse
import json

from openvlharness.parsec_vl.research.gated_tail_budget_benchmarks import from_record
from openvlharness.parsec_vl.research.gated_tail_budget_certificate import fingerprint, physical_best, physical_catalog, verify
from openvlharness.parsec_vl.research.gated_tail_budget_study import save, sha, source_identity
from openvlharness.parsec_vl.research.gated_tail_closure import ClosureSolution


def read(path):
    return json.loads(path.read_text())


def restore_flow(payload):
    fraction_fields = {
        "required_charge","expected_waste","R","phi","cut","v0","v1","w0","w1","frontier_benefit"
    }
    raw = {k:Q(v) if k in fraction_fields else v for k,v in payload.items()}
    for name in ("edges","levels"):
        raw[name]=tuple(map(tuple,raw[name]))
    for name in ("operations","flow"):
        raw[name]=tuple(raw[name])
    raw["source_side"]=frozenset(raw["source_side"])
    return ClosureSolution(**raw)


def restore_row(raw):
    values = {
        "expected_evidence_time","expected_required_charge","expected_extra_charge","expected_total_charge","objective",
        "objective_lower_bound","objective_upper_bound","absolute_gap","incumbent_net_benefit","maximum_net_benefit","I_budget","I_loose",
        "budget_induced_information_gap","v0","w0","w1","loose_budget_optimum","removable"
    }
    result = {k:Q(v) if k in values and v is not None else v for k,v in raw.items()}
    for k in ("selected_early_identities","attained_levels"):
        result[k]=tuple(raw[k])
    result["per_world_paid_identities"]=tuple(map(tuple,raw["per_world_paid_identities"]))
    result["per_world_budget_usage"]=tuple(tuple(map(Q,v)) for v in raw["per_world_budget_usage"])
    return result


def check_payload(graph, variant, arm, exact):
    stored=arm["evidence"]
    flow=restore_flow(stored["closure_flow"])
    proof=verify(graph,variant,restore_row(arm["row"]),flow,independent_optimum=exact,include=True)
    for field,value in proof.items():
        if fingerprint(value)!=fingerprint(stored[field]):
            raise ValueError(f"Witness payload mismatch in {field}")


def science_identities(run):
    identity = read(run/"source_identity.json")
    if identity["sources"] != source_identity():
        raise ValueError("Frozen study source mismatch")
    register = read(run/"preregistration.json")
    if register["manifest"] != sha(run/"generation_manifest.json"):
        raise ValueError("Frozen manifest mismatch")
    for fn in ("generation_manifest","benchmark_protocol","preregistration"):
        expected=(run/(fn+".sha256")).read_text().split()[0]
        if sha(run/(fn+".json"))!=expected:
            raise ValueError(f"Unverified input digest for {fn}")


def compare_primary(candidate, reference):
    def normalize(path):
        rows=read(path)["rows"]
        values={}
        for x in rows:
            if "intervention" in x:
                key=(x["id"],x["variant"],"budget",x["intervention"])
                r=x["row"]
                values[key]=(Q(r["objective"]),Q(r["I_budget"]),r["status"])
            else:
                key=(x["id"],x["variant"],"lambda",x["lambda"])
                r=x["arms"]["auto"]["row"]
                c=x["arms"]["cp_sat"]["row"]
                values[key]=(Q(r["objective"]),Q(r["I_budget"]),Q(x["physical_reference"]),
                              r["status"],c["status"],Q(c["objective"]))
        if len(values)!=len(rows):
            raise ValueError("A unique graph, semantics and parameter decision was expected")
        return values
    rerun, original=map(normalize,(candidate,reference))
    if rerun!=original:
        raise ValueError("Principal objectives, bounds or status classifications changed on reproduction")
    return len(rerun)


def verify_artifacts(run):
    science_identities(run)
    manifest=read(run/"generation_manifest.json")
    by_id={i["instance"]["name"]:i for p in manifest["populations"].values() for i in p}
    witness_file=run/"witnesses/results.json"
    n=0
    samples={}
    for record in read(witness_file)["rows"]:
        if record["status"]=="INFEASIBLE":
            continue
        variant=record["variant"]
        weight=record["lambda"]
        g=replace(from_record(by_id[record["id"]]["instance"]),charge_weight=Q(weight) if isinstance(weight,str) else weight)
        catalog=physical_catalog(g,variant)
        exact=physical_best(catalog,g.budgets,g.charge_weight)[0]
        if exact!=Q(record["physical_reference"]):
            raise ValueError("Stored physical reference does not match replay")
        check_payload(g,variant,record["arms"]["auto"],exact)
        n+=1
        if g.name in {"reviewer-worked","budget-created-information"} and variant=="private" and g.charge_weight==50:
            samples[g.name]=(g,variant,record["arms"]["auto"],exact)
    from copy import deepcopy

    checked=[]
    for field,change in (
        ("tails",lambda v: v[0][0].__setitem__(1,98765)),
        ("groups",lambda v: v[0][0].append(0)),
        ("benefit",lambda v: v[0].__setitem__(0,"987/33")),
        ("waste",lambda v: v.__setitem__(1,"3/7")),
        ("probabilities",lambda v: v.__setitem__(0,"1/9")),
        ("base",lambda v: v.__setitem__(0,123)),
        ("delayed",lambda v: v.__setitem__(0,987)),
    ):
        g,v,origin,answer=samples["reviewer-worked"]
        arm=deepcopy(origin)
        change(arm["evidence"]["reconstruction"][field])
        try:
            check_payload(g,v,arm,answer)
        except ValueError:
            checked.append(field)
        else:
            raise ValueError(f"Did not detect altered {field}")
    for label,change in (
        ("paid_identity",lambda r:r["world_schedules"][0]["paid"].append(2)),
        ("start_time",lambda r:r["world_schedules"][0]["starts"][0].__setitem__(1,1)),
        ("spend",lambda r:r["world_schedules"][0]["cost"].__setitem__(0,50)),
        ("capacity",lambda r:r["closure_flow"]["edges"][0].__setitem__(2,98765)),
        ("implication",lambda r:r["closure_flow"]["edges"][-1].__setitem__(1,1)),
        ("flow",lambda r:r["closure_flow"]["flow"].__setitem__(0,-1)),
        ("minimum_source",lambda r:r["closure_flow"]["source_side"].append(1)),
        ("original_hash",lambda r:r.__setitem__("original_sha256","0"*64)),
    ):
        g,v,origin,answer=samples["budget-created-information"]
        arm=deepcopy(origin)
        change(arm["evidence"])
        try:
            check_payload(g,v,arm,answer)
        except ValueError:
            checked.append(label)
        else:
            raise ValueError(f"Did not detect altered {label}")
    report={"status":"PASS","full_witness_payloads":n,"deliberate_corruption_checks":checked}
    if (run/"independent_audit.json").exists():
        report["independent_numerical_audit"]=read(run/"independent_audit.json")["status"]
    save(run/"certificate_verification.json",report)
    print(f"Verified {n} full witness payloads and {len(checked)} deliberate corruptions",flush=True)
    return report


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("run",type=Path)
    parser.add_argument("--reference-primary",type=Path)
    args=parser.parse_args()
    verify_artifacts(args.run)
    if args.reference_primary is not None:
        print(f"Reproduced {compare_primary(args.run/'frozen_validation/results.json',args.reference_primary)} principal records")


if __name__=="__main__":
    main()
