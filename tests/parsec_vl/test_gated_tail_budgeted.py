"""Exact budgeted scheduling witnesses and independent corruption controls."""

from dataclasses import replace
from fractions import Fraction as Q
from importlib.util import find_spec

import pytest

from openvlharness.parsec_vl.research.gated_tail_budget_benchmarks import layout, shared_budget, witness_graphs
from openvlharness.parsec_vl.research.gated_tail_budget_certificate import (
    check_bundle, physical_best, physical_catalog, reconstruct, verify,
)
from openvlharness.parsec_vl.research.gated_tail_budget_dynamic import dynamic_values
from openvlharness.parsec_vl.research.gated_tail_budgeted import prepare, solve_budgeted, two_world_frontier
from openvlharness.parsec_vl.research.gated_tail_integer_reference import encode


WITNESSES = {g.name:g for g in witness_graphs()}


@pytest.mark.parametrize("variant", ["private","adopted"])
@pytest.mark.parametrize("name",tuple(WITNESSES))
def test_witness_physical_equality(name, variant):
    graph = WITNESSES[name]
    physical = physical_best(physical_catalog(graph,variant),graph.budgets,graph.charge_weight)
    row = solve_budgeted(graph,variant)
    if physical is None:
        assert row["status"]=="INFEASIBLE"
    else:
        assert row["status"]=="OPTIMAL"
        assert row["objective"]==physical[0]
        prep = prepare(graph,variant)
        assert verify(graph,variant,row,prep.loose,independent_optimum=physical[0])


def test_budget_only_information_and_attainable_tie():
    g = WITNESSES["budget-created-information"]
    tight = solve_budgeted(g)
    loose = solve_budgeted(replace(g,budgets=(3,3)))
    assert (tight["v0"],tight["objective"],tight["w0"],tight["w1"]) == (200,200,200,100)
    assert tight["I_budget"]==tight["budget_induced_information_gap"]==100
    assert tight["I_loose"]==loose["I_budget"]==0
    tied = solve_budgeted(replace(g,charge_weight=100))
    assert tied["solver"]=="closure"
    assert tied["selected_early_identities"]==()
    assert tied["objective"]==400
    assert solve_budgeted(g,method="closure")["status"]=="FEASIBLE_WITH_BOUND"


@pytest.mark.parametrize(("penalty","winner","gain"), [(0,(1,),120),(150,(2,),30)])
def test_binding_nonnestedness(penalty,winner,gain):
    row = solve_budgeted(replace(WITNESSES["nonnested-binding"],charge_weight=penalty))
    assert row["selected_early_identities"]==winner
    assert row["maximum_net_benefit"]==gain


def test_two_world_frontier_exact_breakpoint():
    g = WITNESSES["independent-worlds-with-slack"]
    expected = two_world_frontier(prepare(g,"private"))
    assert [(x["lambda"],x["benefit"],x["waste"]) for x in expected]==[(0,100,1),(100,0,0)]
    for w in (0,Q(19,3),100,150):
        active = [x for x in expected if x["lambda"]<=w][-1]
        r=solve_budgeted(replace(g,charge_weight=w),method="two_world")
        assert r["maximum_net_benefit"]==active["benefit"]-w*active["waste"]


def test_actual_starts_and_adoption():
    g = WITNESSES["reviewer-worked"]
    p = prepare(g,"private")
    row=solve_budgeted(g)
    evidence=verify(g,"private",row,p.loose,include=True)
    assert all(t<g.tau for i,t in evidence["world_schedules"][0]["starts"] if i in row["selected_early_identities"])
    chain = WITNESSES["adoption-boundary"]
    assert solve_budgeted(chain,"private")["objective"] < solve_budgeted(chain,"adopted")["objective"]
    g = WITNESSES["late-permission"]
    assert len(g.operations)-1 not in solve_budgeted(g)["selected_early_identities"]


def test_dp_and_binding_actor_budget():
    actor = WITNESSES["actor-binding"]
    row = solve_budgeted(actor)
    assert row["I_budget"]==100
    assert any(row["per_world_budget_usage"][i][0] < actor.budgets[0] for i in range(2))
    dp = solve_budgeted(WITNESSES["budget-created-information"],method="scalar_dp")
    assert (dp["status"],dp["objective"]) == ("OPTIMAL",200)


@pytest.mark.parametrize("method", ["basic","incremental","dedup","prune","optimized","two_world"])
def test_enumeration_recomputes_incidental_levels(method):
    g,_ = layout("test",71,3,12,world_count=2,dimensions=3)
    expected,_ = physical_best(physical_catalog(g,"private"),g.budgets,g.charge_weight)
    row = solve_budgeted(g,method=method)
    assert row["objective"]==expected
    if method!="two_world":
        stats = row["statistics"]
        assert stats["covered_tuples"]==stats["tuple_space"]


def test_bounded_result_keeps_valid_interval():
    g = WITNESSES["nonnested-binding"]
    r = solve_budgeted(g,method="optimized",nodes=1)
    assert r["status"]=="FEASIBLE_WITH_BOUND"
    assert r["objective_lower_bound"] <= solve_budgeted(g)["objective"] <= r["objective_upper_bound"]
    assert r["maximum_net_benefit"] is None


@pytest.mark.skipif(find_spec("ortools") is None,reason="optional comparator dependency")
def test_real_cp_sat_and_exact_integer_encoding():
    g = WITNESSES["rational-vector"]
    arithmetic,scale = encode((Q(2,3),Q(4,9)),Q(10,3))
    assert arithmetic==((3,2),15)
    assert scale==Q(9,2)
    with pytest.raises(OverflowError):
        encode((Q(1,2**90+5),Q(1,2**70+15)))
    for seconds in (0.0001,2):
        row = solve_budgeted(g,method="cp_sat",seconds=seconds)
        p = prepare(g,"private")
        assert verify(g,"private",row,p.loose,independent_optimum=solve_budgeted(g)["objective"])


def test_dynamic_four_matched_classes_use_the_same_budget():
    g = WITNESSES["rational-vector"]
    expected = solve_budgeted(g)
    dynamic = dynamic_values(g,"private",2,20000)
    for key,value in (("v0",expected["v0"]),("v1",expected["objective"]),("w0",expected["w0"]),("w1",expected["w1"])):
        assert dynamic[key]["status"]=="EXACT"
        assert dynamic[key]["objective"]==value


def test_singleton_and_no_early_structural_zero():
    g = WITNESSES["singleton"]
    assert solve_budgeted(g)["I_budget"]==0
    g = WITNESSES["no-authorized-early"]
    r = solve_budgeted(g)
    assert r["v0"]==r["objective"] and r["w0"]==r["w1"]


def test_declared_model_and_shared_caps():
    g = WITNESSES["budget-created-information"]
    assert shared_budget(g,Q(1,2))==(Q(5,2),Q(5,2))
    assert solve_budgeted({"observation":"progressive"})["status"]=="UNSUPPORTED"
    assert solve_budgeted(replace(g,workers=1))["status"]=="UNSUPPORTED"
    assert solve_budgeted(replace(g,budgets=(-1,2)))["status"]=="INVALID_INPUT"
    assert solve_budgeted(replace(g,budgets=(1,1)))["status"]=="INFEASIBLE"


@pytest.mark.parametrize("field,value", (
    ("selected_early_identities",(0,)),("expected_extra_charge",1),("objective",999),
    ("per_world_paid_identities",()),("per_world_budget_usage",()),("attained_levels",(8,9)),
    ("budget_induced_information_gap",0),("objective_lower_bound",0),("status","LIMIT_REACHED"),
    ("I_budget",0),("model_variant","adopted"),("expected_evidence_time",7),
))
def test_corrupted_operational_certificate_is_rejected(field,value):
    g = WITNESSES["budget-created-information"]
    p = prepare(g,"private")
    good = solve_budgeted(g)
    with pytest.raises(ValueError):
        verify(g,"private",good|{field:value},p.loose,independent_optimum=200)


def test_network_original_provenance_and_corruption():
    g = replace(WITNESSES["reviewer-worked"],charge_weight=50)
    p = prepare(g,"private")
    row = solve_budgeted(g)
    independent,_ = physical_best(physical_catalog(g,"private"),g.budgets,g.charge_weight)
    evidence = verify(g,"private",row,p.loose,independent_optimum=independent)
    with pytest.raises(ValueError):
        check_bundle(g,"private",row,p.loose,evidence|{"physical_sha256":"bad"},independent)
    with pytest.raises(ValueError):
        verify(g,"adopted",row,p.loose)
    pulse = replace(g.worlds[0],weight=6)
    with pytest.raises(ValueError):
        verify(replace(g,worlds=(pulse,g.worlds[1])),"private",row,p.loose)
    with pytest.raises(ValueError):
        verify(replace(g,operations=(g.operations[0],replace(g.operations[1],duration=200),*g.operations[2:])),
               "private",row,p.loose)
    with pytest.raises(ValueError):
        verify(g,"private",row,replace(p.loose,edges=((0,1,0),*p.loose.edges[1:])))
    with pytest.raises(ValueError):
        verify(g,"private",row,replace(p.loose,flow=(-1,*p.loose.flow[1:])))
    data=reconstruct(g,"private")
    assert data["tails"] and data["groups"] and data["benefit"] and data["waste"]
