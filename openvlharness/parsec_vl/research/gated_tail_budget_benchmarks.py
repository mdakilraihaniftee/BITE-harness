"""Prospective design and serialization for the budgeted scheduling benchmark."""

from dataclasses import asdict, replace
from fractions import Fraction as Q
from itertools import product
from random import Random

from .gated_tail_budget_certificate import costs, fingerprint
from .gated_tail_budgeted import VectorTailGraph
from .gated_tail_cases import witnesses as original_witnesses
from .gated_tail_model import TailGraph, TailOperation as Op, TailWorld as World

FAMILIES = ("independent","co-critical","chains","reconvergence","common-permanent","incidence")
ALPHAS = (Q(0),Q(1,4),Q(1,2),Q(1))
UNSUPPORTED = {
    "progressive":"Multiple progressive observations",
    "timing_informative":"Timing-informative durations",
    "optional_probe":"Optional informative acquisition",
    "unknown_identity":"Future operation identity unknown",
    "dynamic_obligations":"Obligations can change dynamically",
    "alternate_routes":"Alternative fulfillment routes",
    "hidden_failure":"Hidden failures of required operations",
    "cancellation_refunds":"Cancellation or refund of irreversible charge",
    "adaptive_prices":"Uncertain or action-dependent charges",
    "non_dag":"Cyclic or non-topological dependencies",
    "contended":"Finite workers or service pool capacity",
    "capacity_correlated":"Capacity depends on the revealed outcome",
    "adaptive_duration":"Duration changes with dispatch history",
    "nonadditive":"Nonadditive joint charges",
    "nonmandatory_reveal":"Probe may be omitted",
    "resource_replenishment":"Replenishable budget",
}


def shared_budget(graph, alpha):
    mandatory = [costs(graph,w.required) for w in graph.worlds]
    union = costs(graph, range(len(graph.operations)))
    return tuple(q+alpha*(u-q) for q,u in zip(map(max,zip(*mandatory)),union))


def vectored(graph, dimensions, alpha):
    ops = graph.operations
    vectors = tuple(tuple([op.charge, *(op.charge if op.actor==j else 0 for j in range(dimensions-1))]) for op in ops)
    vector = VectorTailGraph(**asdict_shallow(graph),vectors=vectors)
    return replace(vector,budgets=shared_budget(vector,alpha))


def asdict_shallow(graph):
    return {key:getattr(graph,key) for key in TailGraph.__dataclass_fields__}


def from_record(record):
    def num(x):
        return Q(x) if isinstance(x,str) else x
    ops = tuple(Op(o["name"],num(o["duration"]),num(o["charge"]),tuple(o["parents"]),
                   o["gated"],o["early"],o["pool"],o["actor"]) for o in record["operations"])
    ws = tuple(World(num(w["weight"]),frozenset(w["required"])) for w in record["worlds"])
    base = (record["name"],ops,ws,num(record["charge_weight"]),record["workers"],
            tuple(record["capacities"]) if record["capacities"] is not None else None,
            tuple(map(num,record["budgets"])) if record["budgets"] is not None else None)
    if "vectors" in record:
        return VectorTailGraph(*base,tuple(tuple(map(num,row)) for row in record["vectors"]))
    return TailGraph(*base)


def layout(name, seed, family, index, *, size=None, world_count=None, dimensions=None, scaling=False, stress=False):
    rng = Random(seed+index*104729+family*15485863)
    m = world_count or 2+((index//3+family)%3)
    n = size-1 if size else 4+(index%7)
    d = dimensions or 1+(index//7+family)%3
    style = ("unit","integer","rational")[(index//11+family)%3]
    skew = ("uniform","moderate","strong")[(index//4+family)%3]
    alpha = ALPHAS[(index+index//7+family)%4]
    if scaling or stress:
        alpha = (Q(0),Q(1,4),Q(1,2),Q(0))[index%4]
    durations = (40,110,240)
    tau = durations[(index//5+family)%3]
    if stress:
        tau = 160
    everyone = frozenset(range(m))
    ops = [Op("reveal",tau,1,pool=0)]
    incidence = [everyone]
    for j in range(n):
        primary = j%m
        actor = (0 if style=="unit" and d<3 else (j+index)%max(2,d-1))
        charge = 1 if style=="unit" else rng.randrange(1,6)
        if style=="rational":
            charge = Q(charge,rng.choice((2,3,4,5)))
        duration = rng.randint(30,200)
        if scaling:
            duration = 5+2*j if index%2==0 else 45+8*(j%13)
        parents = ()
        members = frozenset((primary,))
        early = True
        if family==1:
            primary = (j//3)%m
            members = frozenset((primary,))
            if j%3==0:
                duration = 80+4*(j//3)
            elif j%3==1:
                duration = ops[-1].duration if index%2==0 else ops[-1].duration+9
            else:
                parents = (j-1,j)
        if family==2:
            if j%3==0:
                duration = rng.choice((tau-1,tau,tau+1,max(1,tau//6)))
            else:
                parents = (j,)
                members = incidence[j]
        if family==3 or family==5:
            if j%5==2 and family==3:
                parents = (j-1,j)
            elif j%5==1 and family==3:
                parents = (j,)
            else:
                width = min(m, 1+(j+index)%max(1,m-1))
                members = frozenset((primary+k)%m for k in range(width))
            if j%5==0 and family==3:
                members = everyone if index%3==0 else frozenset((primary,(primary+1)%m))
            if parents:
                allowed = everyone.intersection(*(incidence[k] for k in parents))
                members = allowed
        if family==4:
            if j%3==0:
                members = everyone
                duration = tau+90 if index%2==0 else duration
            if j%4==3:
                early = False
                parents = (j,) if j and j%3 else ()
                if parents:
                    members = incidence[j]
                if j==3 and index%4==0:
                    parents,members,duration=(0,),everyone,3*tau+250
        if stress and family==0:
            duration = 200+(j//m)*5
            charge = 1
            d = 1+(index%3)
            actor = 0
            alpha = Q(0)
        if not members:
            parents,members = (),frozenset((primary,))
        ops.append(Op(f"operation-{j+1}",duration,charge,parents,True,early,1,actor))
        incidence.append(members)
    if not scaling:
        while sum(op.early for op in ops)<4:
            i = next(i for i in range(1,len(ops)) if not ops[i].early)
            ops[i] = replace(ops[i],early=True)
    if family==4 and not scaling and index%5==0:
        ops.append(Op("common-floor",5*tau+500,0,pool=1))
        incidence.append(everyone)
    masses = ([1]*m if skew=="uniform" or (stress and family==0) else
              [1+w if skew=="moderate" else 2**(2*w) for w in range(m)])
    if style=="rational" and skew=="moderate":
        masses = [Q(value,w+2) for w,value in enumerate(masses)]
    worlds = tuple(World(masses[w],frozenset(i for i,ids in enumerate(incidence) if w in ids)) for w in range(m))
    g = TailGraph(name,tuple(ops),worlds)
    if scaling and m>=8 and d==1 and family==0:
        g = replace(g,operations=tuple(replace(op,actor=0,charge=int(op.charge)+1) for op in ops))
        g = replace(g,budgets=tuple(int(b) for b in shared_budget(g,alpha)))
    else:
        g = vectored(g,d,alpha)
    union = costs(g,range(len(ops)))
    world_costs = tuple(costs(g,w.required) for w in worlds)
    meta = {"family":FAMILIES[family],"cost_style":style,"worlds":m,"coordinates":len(g.budgets),
            "alpha":alpha,"probabilities":skew,"authorized":sum(op.early for op in ops),
            "revelation":tau,"n":len(ops),"sharing":any(1<len(x)<m for x in incidence),
            "effective_coordinates":sum(any(row[j]<u for row in world_costs) for j,u in enumerate(union))}
    return g,meta


def witness_graphs():
    q,a,b,c = (Op("reveal",100),Op("a",100,gated=True,early=True),Op("b",100,gated=True,early=True),
               Op("c",100,gated=True))
    pair = (World(1,frozenset((0,1))),World(1,frozenset((0,2))))
    witness = TailGraph("budget-created-information",(q,a,b),pair,budgets=(2,2))
    non_nested = TailGraph("nonnested-binding",
                           (replace(q,duration=400),replace(a,duration=400),replace(b,duration=150),c),
                           tuple(World(w,frozenset((0,i))) for i,w in enumerate((3,6,1),1)),budgets=(3,3))
    prior = original_witnesses()
    rational = VectorTailGraph("rational-vector",(q,replace(a,charge=Q(1,2)),replace(b,charge=Q(2,3))),
                              (replace(pair[0],weight=Q(1,3)),replace(pair[1],weight=Q(2,7))),
                              Q(3,7),budgets=(Q(13,6),Q(4,7),Q(2,3)),
                              vectors=((1,0,0),(Q(1,2),Q(4,7),0),(Q(2,3),0,Q(2,3))))
    actor = replace(witness,name="actor-binding",operations=(q,replace(a,actor=1),replace(b,actor=1)),budgets=(3,2,1))
    universal = TailGraph("universal-gated-free", (q,a,b,c), (World(1,frozenset((0,1,2))),World(1,frozenset((0,1,3)))),
                          budgets=(3,3))
    return (*prior[:8],*prior[9:16],replace(witness,name="no-authorized-early",
            operations=(q,replace(a,early=False),replace(b,early=False))),
            witness,non_nested,rational,actor,universal,
            replace(witness,name="minimal-tied-affordable",charge_weight=100),
            replace(witness,name="mandatory-infeasible",budgets=(1,1)),
            replace(witness,name="independent-worlds-with-slack",budgets=(3,3)))


def workflow_graphs():
    specs = (
        ("OCR","layout-window", ((60,(),(0,1),0),(90,(),(0,),1),(105,(1,),(1,),1))),
        ("OCR","invoice-fields", ((55,(),(0,1),1),(55,(),(0,1),1),(130,(1,2),(0,),1),(70,(),(1,),0))),
        ("counting","crowd-tile-confirm",((65,(),(0,),1),(65,(),(0,),1),(135,(),(1,),1))),
        ("counting","shelf-zoom-and-count",((45,(),(0,1),1),(30,(1,),(0,1),1),(75,(2,),(1,),1),(100,(),(0,),1))),
        ("grounding","shared-region",((90,(),(0,1),1),(100,(1,),(0,),1),(125,(1,),(1,),1),(100,(),(2,),1))),
        ("grounding","localize-by-evidence",((65,(),(0,2),1),(85,(),(1,2),1),(120,(1,2),(2,),1))),
        ("spatial-depth","depth-requires-confirmation",((80,(),(0,1),1),(115,(1,),(0,),0),(145,(),(1,),1))),
        ("spatial-depth","relative-position",((45,(),(0,1),0),(90,(),(0,),1),(115,(),(1,),1),(80,(1,),(0,1),1))),
        ("multi-image","compare-angles",((65,(),(0,1),1),(130,(),(0,),1),(135,(),(1,),1),(155,(1,),(0,1),1))),
        ("multi-image","cross-view-link",((40,(),(0,1,2),1),(80,(1,),(0,2),1),(85,(1,),(1,2),1),(135,(2,3),(2,),1))),
        ("negative","sequential-after-reveal",((75,(0,),(0,),0),(60,(0,),(1,),0))),
        ("negative","progressive-reveal",((75,(),(0,),1),(110,(1,),(0,),0),(60,(),(1,),1))),
    )
    for domain,label,definitions in specs:
        m = 1+max(w for _,_,membership,_ in definitions for w in membership)
        ops = (Op("required-routing-observation",100,1),*(Op(f"{label}-step-{i}",t,1,parents,True,bool(early),1,i%2)
                                                     for i,(t,parents,_,early) in enumerate(definitions,1)))
        world_ids = tuple(frozenset({0}|{i for i,(_,_,members,_) in enumerate(definitions,1) if w in members})
                          for w in range(m))
        worlds = tuple(World(1,w) for w in world_ids)
        graph = TailGraph(f"workflow-{label}",ops,worlds,50)
        graph = replace(graph,budgets=shared_budget(graph,Q()))
        meta = {"workflow_id":graph.name,"domain":domain,"source_example_reference":None,
                "input_provenance":"synthetic domain-inspired fixture","declared_goal":label.replace("-"," "),
                "physical_operations":tuple(o.name for o in ops),"tool_types":(domain,"observation"),
                "required_observation":ops[0].name,"supported_outcomes":tuple(f"outcome-{w}" for w in range(m)),
                "mandatory_operation_sets":world_ids,"physical_dependencies":[o.parents for o in ops],
                "artifact_dependencies":[o.parents for o in ops],"early_dispatch_permissions":[i for i,o in enumerate(ops) if o.early],
                "operation_durations":[o.duration for o in ops],"duration_provenance":"synthetic milliseconds",
                "physical_charge_model":[o.charge for o in ops],"global_budget":graph.budgets[0],
                "actor_budgets":graph.budgets[1:],"resource_capacities":"ample by construction",
                "exact_model_applicability":label!="progressive-reveal",
                "unsupported_assumptions":(["multiple progressive observations"] if label=="progressive-reveal" else []),
                "evidence_category":"DOMAIN_INSPIRED_WORKFLOW"}
        yield graph,meta


def capacity_graphs():
    for k in range(12):
        q = Op("reveal",120+k*3,pool=0)
        ops = (q,Op("common",60+k,pool=1),Op("exclusive-a",155-k,gated=True,early=True,pool=1),
               Op("exclusive-b",120+k,gated=True,early=True,pool=1))
        g = TailGraph(f"capacity-{k:02d}",ops,(World(1,frozenset((0,1,2))),World(1,frozenset((0,1,3)))),
                      (0,50,250)[k%3],budgets=(4,4))
        yield g,{"regimes":[[1,3],[1,2],[1,1]],"reveal_reserved":True}


def population(protocol):
    seed = protocol["seed"]
    result = {}
    result["B1"] = [(g,{"evidence_category":"ANALYTICAL_SYNTHETIC"}) for g in witness_graphs()]
    result["B2"] = [layout(f"B2-F{f+1}-{i:03}",seed,f,i) for f,i in product(range(6),range(protocol["per_family"]))]
    result["B3"] = [layout(f"B3-{i:03}",seed+5000003,0 if i<36 else 5 if i%2 else 3,i,stress=True)
                    for i in range(protocol["stress"])]
    result["B5"] = []
    cells = ([(2,n,d) for n,d in product((50,200,1000,5000),(1,3))]+
             [(m,n,3) for m,n in product((3,4),(20,50,100))]+[(m,n,1) for m,n in product((8,16),(50,200))])
    for j,(m,n,d) in enumerate(cells):
        for r in range(protocol["scaling_layout_repetitions"]):
            family = 0 if m==2 or (m>=8 and r%2==0) else 5 if r%2 else 3
            g,meta = layout(f"B5-{m}-{n}-{d}-{r}",seed+8000009,family,j*4+r,size=n,world_count=m,
                            dimensions=d,scaling=True)
            result["B5"].append((g,meta|{"cell":[m,n,d],"layout_replicate":r}))
    result["B7"] = list(workflow_graphs())
    result["capacity"] = list(capacity_graphs())
    rng = Random(seed+1027)
    primary = result["B2"]+result["B3"]
    picks = []
    for family in FAMILIES:
        stratum = [g.name for g,meta in result["B2"] if meta["family"]==family]
        picks.extend(rng.sample(stratum,12))
    picks.extend(rng.sample([g.name for g,_ in result["B3"]],protocol["dynamic_subset"]-len(picks)))
    interventions = rng.sample([g.name for g,_ in primary],protocol["budget_intervention"])
    return result,sorted(picks),sorted(interventions)


def make_manifest(protocol):
    rows,dynamic,interventions = population(protocol)
    manifest = {"schema":1,"protocol_sha256":fingerprint(protocol),"dynamic_ids":dynamic,
                "intervention_ids":interventions,"unsupported_controls":UNSUPPORTED,"populations":{}}
    for tag,pop in rows.items():
        manifest["populations"][tag] = [{"instance":asdict(g),"sha256":fingerprint(asdict(g)),"factors":meta} for g,meta in pop]
    return manifest
