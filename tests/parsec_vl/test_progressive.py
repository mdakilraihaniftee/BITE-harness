"""Independent progressive scheduling witnesses and optimality regressions."""

from dataclasses import replace
from fractions import Fraction as Q
from importlib.util import find_spec
from math import inf
from time import perf_counter

import pytest

from openvlharness.parsec_vl.research.gated_tail_budget_certificate import verify as old_verify
from openvlharness.parsec_vl.research.gated_tail_budgeted import VectorTailGraph, prepare as old_prepare, result as old_result
from openvlharness.parsec_vl.research.gated_tail_model import TailOperation, TailWorld
from openvlharness.parsec_vl.research.progressive_benchmarks import four_world, tiny
from openvlharness.parsec_vl.research.progressive_certificate import prove_deadline, verify_result
from openvlharness.parsec_vl.research.progressive_closure import packages, solve
from openvlharness.parsec_vl.research.progressive_integer_reference import physical_sat
from openvlharness.parsec_vl.research.progressive_model import Model, Observation, Operation, World, separations
from openvlharness.parsec_vl.research.progressive_oracle import deadline_oracle, physical, prepare
from openvlharness.parsec_vl.research.progressive_reference import event_search, exhaustive
from openvlharness.parsec_vl.research.progressive_study import map_tail
from openvlharness.parsec_vl.research.progressive_time_expanded import expanded


def old_witness():
    durations=(40,122,185,100,39,169)
    ops=tuple(TailOperation("reveal" if i==0 else f"operation-{i}",t,1,gated=bool(i),early=bool(i),pool=int(bool(i)))
              for i,t in enumerate(durations))
    return VectorTailGraph("B2-F1-001",ops,(TailWorld(1,frozenset({0,1,3,5})),TailWorld(1,frozenset({0,2,4}))),
                           budgets=(Q(9,2),),vectors=((1,),)*6)


def test_reviewers_false_optimality_is_rejected():
    g=old_witness()
    p=old_prepare(g,"private")
    forged=old_result(p,"optimized","OPTIMAL",(),perf_counter(),{})
    assert forged["objective"]==217
    with pytest.raises(ValueError,match="Optimality is unproved"):
        old_verify(g,"private",forged,p.loose)
    replay=old_verify(g,"private",forged,p.loose,require_proof=False)
    assert replay["verification_status"]=="FEASIBLE_WITH_VALID_BOUND"
    assert replay["verified_objective_lower_bound"]==177
    truth=solve(map_tail(g,"private"))
    assert truth["upper"]==197


def test_prescribed_start_contributes_to_physical_floor():
    g=Model("probe", (Operation("r",5,(1,),fixed=3),), (World(1,frozenset({0}),(0,)),))
    s=prepare(g)
    assert s.floors==(8,)
    assert deadline_oracle(g,(5,))["status"]=="INFEASIBLE"
    assert deadline_oracle(g,(8,))["starts"]==((3,),)
    assert solve(g)["upper"]==8


@pytest.mark.parametrize(("budget","values"),[(3,(200,200,100)),(4,(175,150,100)),(5,(150,125,100)),(6,(100,100,100))])
def test_four_world_adaptive_witness(budget,values):
    g=replace(four_world(),budget=(budget,))
    for mode,expected in zip(("final","progressive","perfect"),values):
        model=replace(g,information=mode)
        row=solve(model)
        assert row["upper"]==expected
        assert verify_result(model,row,independent=expected)["verified_lower"]<=expected
        assert event_search(model)["objective"]==expected


@pytest.mark.skipif(find_spec("ortools") is None,reason="optional OR-Tools dependency")
def test_direct_and_package_sat_under_budget_and_strict_separation():
    g=replace(four_world(),budget=(4,))
    assert physical_sat(g)["metrics"]["objective"]==150
    assert solve(g,method="package_sat")["upper"]==150
    assert physical_sat(g,deadlines=(150,150,150,150))["status"]=="OPTIMAL"
    assert physical_sat(g,deadlines=(149,150,150,150))["status"]=="INFEASIBLE"
    huge=replace(g,operations=(replace(g.operations[0],duration=Q(1,2**100+1)),*g.operations[1:]))
    assert physical_sat(huge)["status"]=="UNSUPPORTED"


@pytest.mark.parametrize("idx",range(0,120,5))
def test_latest_start_table_against_complete_scaled_grid(idx):
    model,D=tiny(idx)
    a=deadline_oracle(model,D)
    b=deadline_oracle(model,D,method="propagation")
    ref=exhaustive(model,D)
    assert a["bounds"]==b["bounds"]
    assert ref["status"]=="EXACT"
    assert ref["greatest"]==a.get("starts")
    assert bool(ref["affordable_tables"])==(a["status"]=="FEASIBLE")


def test_release_information_and_minimum_sufficient_vector():
    g=four_world()
    worlds=tuple(replace(w,releases=(0,0,None if i else 0,0,0,0)) for i,w in enumerate(g.worlds))
    invalid=replace(g,worlds=worlds)
    assert invalid.errors()==("PUBLIC_RELEASE_LEAKS_INFORMATION",)
    hidden=replace(invalid,legality="hidden")
    assert prepare(hidden).floors[0]==200
    assert prepare(replace(hidden,information="perfect")).floors[0]==100
    g=replace(g,budget=(4,))
    a=deadline_oracle(g,(150,150,150,150))
    b=deadline_oracle(g,(149,150,150,150))
    assert a["minimum_budget"]==(4,)
    assert b["minimum_budget"]==(5,)
    assert b["obstruction"]["forcing"]


def test_redundancy_simultaneous_observations_and_no_merging():
    g=four_world()
    assert separations(g)[0]==(inf,100,50,50)
    redundant=replace(g,observations=(Observation(0,(0,0,0,0)),*g.observations))
    assert separations(redundant)==separations(g)
    simultaneous=replace(g,operations=(replace(g.operations[0],duration=100),*g.operations[1:]))
    assert separations(simultaneous)[0]==(inf,100,100,100)
    broken=replace(g,observations=(Observation(0,(0,1,0,1)),Observation(1,(0,0,1,1))))
    assert broken.errors()==("NONREFINING_CALENDAR",)


def test_package_merge_and_unsafe_policy_union():
    g=replace(four_world(),budget=(4,))
    base=prepare(g)
    deadline_a=(100,200,200,200)
    deadline_b=(200,200,100,200)
    a=deadline_oracle(g,deadline_a,structure=base)
    b=deadline_oracle(g,deadline_b,structure=base)
    earlier=tuple(tuple(map(min,zip(x,y))) for x,y in zip(a["starts"],b["starts"]))
    later=tuple(tuple(map(max,zip(x,y))) for x,y in zip(a["starts"],b["starts"]))
    assert a["status"]==b["status"]=="FEASIBLE"
    physical(g,later)
    with pytest.raises(ValueError,match="budget"):
        physical(g,earlier)
    union=deadline_oracle(g,tuple(map(min,zip(deadline_a,deadline_b))))
    assert union["starts"]==earlier
    assert union["minimum_budget"]==(5,)
    assert packages(base).introductions==packages(base,"propagation").introductions


def test_structural_and_expanded_closure_and_invariant_scaling():
    g=replace(four_world(),penalty=32)
    a=solve(g)
    assert a["upper"]==solve(g,method="dense")["upper"]==solve(g,method="propagated")["upper"]
    assert a["upper"]==expanded(g)["objective"]
    t=replace(g,operations=tuple(replace(o,duration=o.duration*10**6) for o in g.operations),penalty=g.penalty*10**6)
    b=solve(t)
    assert b["upper"]==a["upper"]*10**6
    assert b["candidate_counts"]==a["candidate_counts"]
    assert len(b["closure"]["edges"])==len(a["closure"]["edges"])
    assert expanded(t)["status"]=="UNSUPPORTED"


def test_constrained_proof_bound_and_limit_dispositions():
    g=replace(four_world(),budget=(4,))
    limited=solve(g,method="enumeration",maximum=1)
    assert limited["status"]=="FEASIBLE_WITH_BOUND"
    assert limited["lower"]<150<limited["upper"]
    a=solve(g,method="enumeration")
    assert a["upper"]==150
    assert verify_result(g,a,audit_enumeration=True)["disposition"]=="OPTIMALITY_INDEPENDENTLY_CONFIRMED"
    with pytest.raises(ValueError,match="requires"):
        verify_result(g,a)
    tied=replace(g,budget=(3,),penalty=50)
    assert solve(tied)["verification_status"]=="OPTIMALITY_PROVED"


@pytest.mark.parametrize("field",("scale","flow","cut","side","edges","deadlines","acquisitions","objective"))
def test_corrupted_flow_proof_is_rejected(field):
    g=four_world()
    row=solve(g)
    orig=row["closure"]
    corrupt=orig[field]
    bogus=999 if type(corrupt) is int or isinstance(corrupt,Q) else ()
    assert corrupt!=bogus
    with pytest.raises(ValueError):
        verify_result(g,row|{"closure":orig|{field:bogus}})


def test_robust_information_refinement_and_zero_gap_budget():
    g=four_world()
    goal=solve(replace(g,information="perfect"))["metrics"]["completion"]
    assert goal==(100,100,100,100)
    for caps in ((3,),(6,)):
        current=replace(g,budget=caps)
        gate=deadline_oracle(current,goal)
        assert gate["minimum_budget"]==(6,)
        assert (gate["status"]=="FEASIBLE")== (solve(current)["upper"]==100)
        assert prove_deadline(current,goal)["bounds"]==gate["bounds"]
