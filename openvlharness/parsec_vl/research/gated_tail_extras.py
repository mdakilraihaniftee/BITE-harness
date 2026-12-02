"""Adversarial scope witnesses and wide threshold-chain scaling."""

from dataclasses import replace
from fractions import Fraction as Q

from .gated_tail_audit import require
from .gated_tail_bruteforce import event_values, expected
from .gated_tail_cases import contention, witnesses
from .gated_tail_closure import solve
from .gated_tail_model import TailGraph, TailOperation as Op, TailWorld as World
from .gated_tail_relaxation import conformance, relaxed_graph
from .gated_tail_study import run_stage, scaling_case
from .headroom import adopted_ref
from .reference import Instance, Operation, Scenario


def wide_graph(n,m,idx):
    ops=(Op("reveal",2*n,0),*(Op(f"branch-{i}",i,gated=True,early=True) for i in range(1,n)))
    width=max(1,m//4)
    worlds=tuple(World(1+w,frozenset({0,*(i for i in range(1,n) if (w-i)%m < width)})) for w in range(m))
    return TailGraph(f"wide-scale-{idx:03}",ops,worlds,Q(1,3))


def wide_scaling(run,p):
    jobs=[(wide_graph(n,m,idx),) for idx,(n,m) in enumerate(
        (n,m) for n in p["scaling_sizes"] for m in p["scaling_worlds"])]
    return run_stage(run,"scaling_threshold_stress",jobs,scaling_case,1,extra_sources=(__import__("pathlib").Path(__file__),))


def progressive_counterexample():
    operations=(Operation("fast-informative"),Operation("slow-common"),
                Operation("left",when=((0,"left"),)),Operation("right",when=((0,"right"),)))
    scenarios=(Scenario(1,(1,5,10,10),("left","ok","ok","ok")),Scenario(1,(1,5,10,10),("right","ok","ok","ok")))
    return Instance("late-artificial-reveal","progressive-boundary",operations,scenarios,(4,),4,4,(4,),20)


def scope_witnesses():
    graph=contention()
    values,status,work=event_values(graph,"adopted",{"max_states":35000,"timeout":2})
    require(set(status.values())=={"EXACT"} and values["v0"]==7 and values["w0"]==6,
            "Contention witness no longer exhibits information value")
    original=progressive_counterexample()
    reference=adopted_ref(original)
    real=reference.solve()
    honest,_=relaxed_graph(original,retain_fixed_guards=False)
    late=replace(honest,operations=(replace(honest.operations[0],duration=5),*honest.operations[1:]))
    true=real.metrics.objective(original)
    safe,bad=solve(honest).v1,solve(late).v1
    require(safe<=true<bad,"Artificial-revelation witness did not distinguish valid and invalid bounds")
    worked,bundle,shared,adoption,*_=witnesses()
    result=solve(bundle)
    values_single={str(i):expected(bundle,(i,),"private")[0] for i in (1,2)}
    cost0=expected(bundle,(),"private")[0]
    pair=expected(bundle,(1,2),"private")[0]
    require(all(v>=cost0 for v in values_single.values()) and pair==result.v1<cost0,"No coupled benefit")
    selector_greedy=cost0
    return {"contention":{"name":graph.name,"values":values,"status":status,"work":work,"strict_class_rejection":graph.errors()},
            "invalid_delayed_revelation":{"original":true,"valid_bound":safe,"invalid_bound":bad,"sound_tau":honest.tau},
            "AND_coupling":{"base":cost0,"isolated_scores":values_single,"best_immediate_individual":selector_greedy,
                            "co_critical_score_starts_both":pair,"bundle_aware":pair,"closure":result.v1},
            "shared_identity":{"v1":solve(shared).v1,"expected_waste":solve(shared).expected_waste,
                               "selection":solve(shared).operations},
            "adoption":{"private":solve(adoption,"private").w1,"adopted":solve(adoption,"adopted").w1},
            "worked":{"v0":solve(worked).v0,"v1":solve(worked).v1,"w1":solve(worked).w1}}
