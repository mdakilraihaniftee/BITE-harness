#!/usr/bin/env python3
"""Reproduce the anonymous structural validation using only the Python standard library."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

from openvlharness.parsec_vl.research.gated_tail_audit import verify_closure
from openvlharness.parsec_vl.research.gated_tail_bruteforce import event_values, expected, subset_optimum
from openvlharness.parsec_vl.research.gated_tail_cases import build, witnesses
from openvlharness.parsec_vl.research.gated_tail_closure import solve


def verify(root,count,event_count):
    for line in (root/"SHA256SUMS").read_text().splitlines():
        checksum,name=line.split(maxsplit=1)
        if sha256((root/name).read_bytes()).hexdigest()!=checksum:
            raise ValueError(f"Damaged supplement file {name}")
    p=json.loads((root/"protocol.json").read_bytes())
    if not 0<=count<=p["falsification_count"] or not 0<=event_count<=p["event_reference_count"]:
        raise ValueError("Invalid subset of the frozen validation populations")

    def check(graph):
        for variant in ("private","adopted"):
            compact=solve(graph,variant)
            dense=solve(graph,variant,compact=False)
            result,canonical,_=subset_optimum(graph,variant)
            assert compact.v1==dense.v1==result and compact.cut==dense.cut
            assert canonical==set(compact.operations)
            val,traces=expected(graph,compact.operations,variant)
            assert val==result
            verify_closure(graph,compact,traces)

    for graph in witnesses():
        check(graph)
    for i in range(count):
        check(build(p["seed_falsification"],i,prefix="falsification"))
    exact,limited=0,0
    for i in range(event_count):
        graph=build(p["seed_event_reference"],i,prefix="event",maximum=5)
        for variant in ("private","adopted"):
            a=solve(graph,variant)
            result,status,_=event_values(graph,variant,p["event_limit"])
            for k,value in result.items():
                if status[k]=="EXACT":
                    assert value==getattr(a,k)
                    exact+=1
                else:
                    assert value is None
                    limited+=1
    print(f"Anonymous verification passed: 16 witnesses, {count} frozen graphs, {exact} repeated dynamic exact values, {limited} limited values")


if __name__=="__main__":
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("--count",type=int,default=5000)
    args.add_argument("--event",type=int,default=200)
    a=args.parse_args()
    verify(Path(__file__).resolve().parent,a.count,a.event)
