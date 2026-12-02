#!/usr/bin/env python3
"""Exercise the evidence checker against deliberately corrupted copies in memory."""

import argparse
from copy import deepcopy
from pathlib import Path

from icaps_closeout import PUBLICATION, TRACK_A, cases, read, records
from icaps_closeout_audit import numeric_reference
from icaps_closeout_report import validate_claims


def rejected(action, label):
    try:
        action()
    except ValueError:
        print(f"Rejected {label}")
    else:
        raise AssertionError(f"Accepted corrupt {label}")


def run_checks(run):
    manifest = read(run/"CLAIMS.json")
    validate_claims(run,manifest)
    attacks = (
        ("C03-larger","proof_class","NA_ONLY","NA-only lower in zero-price claim"),
        ("C02-larger","evidence_category","SYNTHETIC_SAMPLED","sampled exact certificate"),
        ("C05","status","SUPPORTED_EMPIRICAL_RESULT","negative portfolio result promoted"),
        ("C04","coverage",{"proposals":6976},"conservative admission denominator"),
        ("C07","units","ms-equivalent","weighted objective as physical latency"),
        ("C08","evidence_category","REAL_TOOL","fixed plans as natural evidence"),
        ("C10","status","SUPPORTED_EMPIRICAL_RESULT","unsupported novelty/speedup promoted"),
    )
    for claim_id, field, corrupt, label in attacks:
        bad = deepcopy(manifest)
        next(r for r in bad["claims"] if r["claim_id"] == claim_id)[field] = corrupt
        rejected(lambda: validate_claims(run, bad), label)
    instance = cases("heldout")[0]
    record = records(PUBLICATION/"heldout")[instance.name]
    bounds = records(TRACK_A/"bounds_heldout")[instance.name]
    offline = records(TRACK_A/"offline_heldout")[instance.name]["rows"]
    row = records(run/"references_heldout")[instance.name]
    numeric_reference(instance,row,record,bounds,offline,None)
    for field, bad_value, label in (
        ("policy_class","PRIVATE_DEPENDENCY","mismatched upper reference class"),
        ("objective_identity","evidence_time","mismatched objective"),
        ("U_NA","0","infeasible upper value"),
        ("L_PI","0","false perfect-information endpoint"),
        ("price_interval",["0","10000"],"unjustified information interval"),
    ):
        bad = dict(row, **{field:bad_value})
        rejected(lambda: numeric_reference(instance,bad,record,bounds,offline,None), label)
    print("12 deliberate corruption cases rejected")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    run_checks(parser.parse_args().run)
