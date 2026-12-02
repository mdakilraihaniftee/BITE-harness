"""Independent physical, numerical and complexity witnesses for closure."""

from dataclasses import replace
from fractions import Fraction as Q
from itertools import combinations
from random import Random

import pytest

from openvlharness.parsec_vl.research.experiments import checkpoint
from openvlharness.parsec_vl.research.gated_tail_audit import check_profile, gain, verify_closure
from openvlharness.parsec_vl.research.gated_tail_bruteforce import GatedEventReference, event_values, expected, subset_optimum
from openvlharness.parsec_vl.research.gated_tail_budget import budgeted, clique_instance, knapsack_instance
from openvlharness.parsec_vl.research.gated_tail_cases import build, contention, witnesses
from openvlharness.parsec_vl.research.gated_tail_closure import flow_min_cut, solve, thresholds
from openvlharness.parsec_vl.research.gated_tail_extras import progressive_counterexample, scope_witnesses
from openvlharness.parsec_vl.research.gated_tail_model import TailOperation as Op
from openvlharness.parsec_vl.research.gated_tail_parametric import frontier
from openvlharness.parsec_vl.research.gated_tail_relaxation import conformance, no_early, relaxed_graph
from openvlharness.parsec_vl.research.reference import Instance, Operation, Scenario

WORKED,BUNDLE,SHARED,ADOPTION,*_ = witnesses()


@pytest.mark.parametrize("graph",witnesses(),ids=lambda g:g.name)
@pytest.mark.parametrize("variant",("private","adopted"))
def test_independent_physical_agreement(graph,variant):
    compact=solve(graph,variant)
    dense=solve(graph,variant,compact=False)
    brute,canonical,_=subset_optimum(graph,variant)
    value,traces=expected(graph,compact.operations,variant)
    assert compact.v1==dense.v1==brute==value
    assert set(compact.operations)==canonical
    assert compact.cut==dense.cut==compact.v1-compact.w1
    verify_closure(graph,compact,traces)


@pytest.mark.parametrize(("invalid","reason"),[
    (replace(WORKED,workers=1),"UNVERIFIED_AMPLE_WORKERS"),
    (replace(WORKED,capacities=(1,)),"UNVERIFIED_AMPLE_POOLS"),
    (replace(WORKED,budgets=(3,3)),"BINDING_OR_UNVERIFIED_BUDGET"),
    (replace(WORKED,operations=()),"EMPTY_GRAPH_OR_SUPPORT"),
    (replace(WORKED,operations=(WORKED.operations[0],replace(WORKED.operations[1],parents=(2,)),*WORKED.operations[2:])),
     "DEPENDENCIES_NOT_TOPOLOGICAL"),
])
def test_exact_rejects_unproved_subclass(invalid,reason):
    with pytest.raises(ValueError,match=reason):
        solve(invalid)


def test_known_world_retains_physical_gate_and_mandatory_probe():
    ref=GatedEventReference(WORKED,"adopted",False)
    state=ref.initial((0,))
    assert ref.ready(state)==(0,)
    assert ref.activation(1,state) is None
    earliest=ref.solve(support=(0,))
    assert earliest.metrics.elapsed_ms==300
    assert earliest.metrics.cost==3


def test_paid_at_first_valid_dispatch_and_not_at_selected_permission():
    sol=solve(WORKED)
    _,rows=expected(WORKED,(1,2,3),"private")
    assert dict(rows[0].starts)[2]==WORKED.tau
    assert 2 not in rows[1].paid
    assert sol.operations==(1,3)
    assert sol.v0==375 and sol.v1==325 and sol.w1==275
    assert sol.R==100 and sol.phi==50 and sol.cut==50
    assert sol.expected_waste==1


def test_adoption_can_raise_exact_pi_with_early_dispatch():
    assert solve(ADOPTION,"adopted").w1 > solve(ADOPTION,"private").w1
    values,status,_=event_values(ADOPTION,"adopted",{"max_states":10000,"timeout":2})
    assert values["w1"]==solve(ADOPTION,"adopted").w1 and status["w1"]=="EXACT"


def test_and_level_requires_both_co_critical_operations():
    level=thresholds(BUNDLE,"private")[0]
    assert level.groups==((1,2),) and level.benefits==(2,)
    gated,_=expected(BUNDLE,(),"private")
    assert expected(BUNDLE,(1,),"private")[0]>=gated
    assert expected(BUNDLE,(2,),"private")[0]>=gated
    assert expected(BUNDLE,(1,2),"private")[0]<gated


def test_shared_cost_uses_probability_union_and_one_charge_per_world():
    sol=solve(SHARED)
    _,rows=expected(SHARED,sol.operations,"private")
    assert 1 in sol.operations
    assert all(row.paid.count(1)<=1 for row in rows)
    assert sum(p*(r.expenditure[0]-SHARED.charge(w.required)[0])
               for p,r,w in zip(SHARED.probabilities(),rows,SHARED.worlds)) == sol.expected_waste


def test_flow_against_all_cuts_on_small_arbitrary_digraphs():
    rng=Random(1607)
    for _ in range(30):
        n=6
        arcs=[(u,v,rng.randint(1,100)) for u in range(n) for v in range(n) if u!=v and rng.random()<.26]
        value,side,actual=flow_min_cut(n,arcs)
        worlds=[{0,*selection} for k in range(n-1) for selection in combinations(range(2,n),k)]
        totals=[sum(c for u,v,c in arcs if u in s and v not in s) for s in worlds]
        assert value==min(totals) and side==set.intersection(*(s for s,t in zip(worlds,totals) if t==value))


def test_breakpoint_right_hand_canonical_and_grid_exact_against_subsets():
    graph=WORKED
    answer=frontier(graph,"private")
    assert answer["breakpoints"]==((Q(100),()),)
    rows=[]
    for k in (0,1,Q(199,2),100,Q(201,2),1000):
        forced=replace(graph,charge_weight=k)
        sol=solve(forced)
        brute,minimal,_=subset_optimum(forced,"private")
        assert sol.v1==brute and set(sol.operations)==minimal
        rows.append({"penalty":k,"cut":sol.cut,"phi":sol.phi,"operations":sol.operations})
    check_profile(rows)


def test_world_disjoint_weighted_dp_has_exact_knapsack_behavior():
    graph=knapsack_instance((1,2,4),(2,5,7),4)
    value=budgeted(graph)
    assert value["spend"]<=4
    assert value["objective"]==subset_optimum(graph,"private")[0]
    assert value["improvement"]==Q(7,15)


def test_shared_budget_reduction_uses_mandatory_probe_as_evidence_floor():
    triangle=((0,1),(1,2),(0,2))
    graph=clique_instance(triangle,3)
    v0=expected(graph,(),"private")[0]
    objective,_,_=subset_optimum(graph,"private")
    assert v0-objective==Q(3,4)
    with pytest.raises(ValueError,match="world-disjoint"):
        budgeted(graph)


def test_contention_and_late_release_break_wrong_generalizations():
    records=scope_witnesses()
    assert records["contention"]["values"]["v0"]-records["contention"]["values"]["w0"]==1
    assert records["invalid_delayed_revelation"]["original"]==71
    assert records["invalid_delayed_revelation"]["valid_bound"]<=71<records["invalid_delayed_revelation"]["invalid_bound"]


def test_variable_timing_is_rejected_and_relaxation_has_safe_survival_floor():
    base=progressive_counterexample()
    changed=replace(base,scenarios=(base.scenarios[0],replace(base.scenarios[1],durations=(2,5,10,10))))
    model,reason=conformance(changed)
    assert model is None and "WORLD_DEPENDENT_DURATION" in reason
    relaxed,info=relaxed_graph(changed)
    assert relaxed.tau==1 and info["status"]=="PROVED_ROOT_MAPPING"


def test_artificial_revelation_never_forces_delayed_evidence_in_a_finished_branch():
    ops=(Operation("common"),Operation("irrelevant",when=((0,"absent"),),speculative=True))
    worlds=(Scenario(1,(1,10),("here","a")),Scenario(2,(1,10),("here","b")))
    orig=Instance("required-floor","witness",ops,worlds,(2,),2,3,(3,),0)
    reduced,info=relaxed_graph(orig)
    assert reduced.tau==1 and solve(reduced).v1==1


def test_no_early_transformation_and_unknown_status():
    initial=progressive_counterexample()
    patched=replace(initial,operations=(*initial.operations[:2],replace(initial.operations[2],speculative=True),initial.operations[3]))
    assert no_early(patched)==initial
    _, statuses,_=event_values(WORKED,"private",{"max_states":1,"timeout":1})
    assert set(statuses.values())=={"LIMIT"}
    assert gain((10,12),(8,9))==(1,4)
    with pytest.raises(ValueError):
        gain((8,9),(10,12))


def test_corrupt_flow_and_trace_rejected_independently():
    sol=solve(WORKED)
    _,members=expected(WORKED,sol.operations,"private")
    with pytest.raises(ValueError,match="flow"):
        verify_closure(WORKED,replace(sol,flow=tuple(-1 for _ in sol.flow)),members)
    with pytest.raises(ValueError,match="objective"):
        verify_closure(WORKED,sol,(replace(members[0],time=Q(100)),members[1]))


def test_checkpoint_rejects_incompatible_identity(tmp_path):
    graph=build(1,0)
    out=tmp_path/"record.json"
    checkpoint(out,"good",graph,lambda _: {})
    with pytest.raises(ValueError,match="identity"):
        checkpoint(out,"changed",graph,lambda _: {})
