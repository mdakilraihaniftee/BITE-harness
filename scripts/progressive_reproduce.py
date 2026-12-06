"""Compare scientific values from a fresh standalone run against shipped records."""

import argparse
from pathlib import Path

from progressive_audit import all_hashes, eq
from openvlharness.parsec_vl.research.progressive_study import read

COMPARISONS={
    "witnesses":lambda r:(r["identity"],r.get("budget"),r.get("information"),r["status"],r["structural"].get("upper")),
    "deadline_audit":lambda r:(r["id"],r["variant"],r["deadlines"],r["bounds"],r["status"],r["minimum_budget"]),
    "exhaustive":lambda r:(r["id"],r["direct"]["status"],r["exhaustive"].get("greatest"),r["exhaustive"]["legal_tables"]),
    "frozen_validation":lambda r:(r["identity"],r["variant"],r["lambda"],r["status"],r["structural"]["upper"],
                                   r["direct_physical"]["metrics"]["objective"]),
    "binding_stress":lambda r:(r["identity"],r["variant"],r["lambda"],r["status"],r["structural"]["upper"],
                                r["direct_physical"]["metrics"]["objective"]),
    "compatibility":lambda r:(r["id"],r["variant"],r["lambda"],r["intervention"],r["status"],r["objective"]),
}


def compare(candidate,reference):
    eq(all_hashes(candidate),all_hashes(reference),"regenerated instance manifest")
    counts={}
    for stage,projection in COMPARISONS.items():
        a=read(candidate/stage/"results.json")["rows"]
        b=read(reference/stage/"results.json")["rows"]
        eq([projection(r) for r in a],[projection(r) for r in b],stage)
        counts[stage]=len(a)
    print("Matched fresh scientific reproduction",counts,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate",type=Path)
    parser.add_argument("reference",type=Path)
    args=parser.parse_args()
    compare(args.candidate,args.reference)
