"""Frozen, structurally diverse progressive scheduling designs."""

from dataclasses import replace
from fractions import Fraction as Q
from random import Random

from .progressive_model import Model, Observation, Operation, World, record

FAMILIES = ("independent","group_shared","chains","fork_join","common_adoption","budget_incidence")
WORKFLOW_NAMES = ("OCR layout then crop","Counting by region then tile","Grounding with shared object","Spatial depth adoption",
                  "Cross-view multi-image evidence","Sequential common evidence","Progressive counting and zoom")
NEGATIVE = ("renewable contention","alternative fulfillment","endogenous observation","informative discretionary durations",
            "nonmonotone authorization","policy-dependent adoption","nonadditive costs","refunds","uncertain charges",
            "dynamic obligations","preemption","latent operation identities","discretionary probe with predecessors",
            "calendar with merging information","public release leaks information","fixed probe absent in a world",
            "invalid budget vector","missing mandatory predecessor")


def shared_budget(model, alpha):
    counts = zip(*(model.charge(w.required) for w in model.worlds))
    return tuple(a+alpha*(u-a) for a,u in zip(map(max,counts),model.charge(range(len(model.operations)))))


def partitions(n,stages,balanced):
    group_sizes = [list(range(n))]
    for level in range(1,stages+1):
        target = n if level==stages else min(n-stages+level,1+level*(n-1)//stages)
        while len(group_sizes)<target:
            largest = max(range(len(group_sizes)),key=lambda x:len(group_sizes[x]))
            group = group_sizes.pop(largest)
            split = len(group)//2 if balanced else 1
            group_sizes[largest:largest] = [group[:split],group[split:]]
        yield tuple(next(j for j,g in enumerate(group_sizes) if w in g) for w in range(n))


def layout(seed,index,family,*, worlds=None, ordinary=None, stages=None, identity=None, stress=False, scaling=False):
    rng=Random(seed+104729*index+1000003*family)
    m=worlds or (3,4,6,8)[index%4]
    k=stages or min((2,3,2,4)[(index//4+family)%4],m-1)
    n=ordinary or 4+(index*5+family)%9
    d=1+(index//3+family)%3
    structure=tuple(partitions(m,k,index%2==0))
    stage_times=tuple(20+38*t for t in range(k))
    unit=index%3==0
    rational=index%3==2 and not scaling
    operations=[Operation(f"probe-{i}",t-(i%2)*3,(1,*([0]*(d-1))),fixed=(i%2)*3) for i,t in enumerate(stage_times)]
    universe=set(range(m))
    members=[universe.copy() for _ in operations]
    releases=[0]*k
    for j in range(n):
        i=j+k
        center=j%m
        group={v for v,b in enumerate(structure[(j//m)%k]) if b==structure[(j//m)%k][center]}
        required={center}
        parents=()
        adoption=()
        if family==1:
            required=group if j%3!=0 else {center,(center+2)%m}
        elif family==2 and j%4:
            parents=(i-1,)
            required=members[i-1].copy()
        elif family==3:
            if j%4 in (0,1):
                required={((j//4)+v)%m for v in (0,1)}
            else:
                parents=(i-2,i-1) if j%4==2 else (i-1,)
                required=set.intersection(*(members[p] for p in parents))
        elif family==4:
            if j%3==0:
                required=universe.copy()
            elif j%3==1:
                required=group
                parents=(i-1,)
                adoption=(k-1,)
        elif family==5:
            required=group|({(center+3)%m} if j%2 else set())
        if not required:
            required,parents={center},()
        if family in (2,3,5) and j%4==1:
            adoption=(j%k,)
        duration=(25+3*j if scaling and index%2==0 else rng.randint(35,165))
        if family==3 and j%4==1:
            duration=operations[-1].duration
        if family==4 and j%3==0 and index%2==0:
            duration+=160
        if rational:
            duration=Q(duration,2 if j%2 else 3)
        if unit:
            c=(1,*(1 if j%2==a%2 else 0 for a in range(d-1)))
        elif rational:
            c=tuple(Q(rng.randint(1,9),rng.choice((2,3,5))) for _ in range(d))
        else:
            c=tuple(rng.randint(1,5) for _ in range(d))
        release=(0,0,stage_times[0],stage_times[-1],max(0,stage_times[0]-1))[(j+family+index)%5]
        if family in (0,1,5) and (stress or j%2==0):
            release=0
        releases.append(release)
        operations.append(Operation(f"operation-{j}",duration,c,parents,adoption=adoption))
        members.append(set(required))
    weights=[1 if index%3==0 else rng.randrange(1,10) for _ in range(m)]
    if rational:
        weights=[Q(w,2+w%3) for w in weights]
    support=tuple(World(weights[w],frozenset(i for i,subset in enumerate(members) if w in subset),tuple(releases))
                  for w in range(m))
    model=Model(identity or f"{family}-{index:03}",tuple(operations),support,
                tuple(Observation(i,p) for i,p in enumerate(structure)))
    alpha=(Q(),Q(1,4),Q(1,2),Q(1))[(index+family)%4] if not stress else (Q(),Q(1,5),Q(1,3))[index%3]
    return replace(model,budget=shared_budget(model,alpha)),{"family":FAMILIES[family],"alpha":alpha,"worlds":m,
            "informative_stages":k,"ordinary_operations":n,"budget_dimensions":d,"rational":rational,
            "overlapping":d>1 and any(sum(x>0 for x in o.costs[1:])>=2 for o in operations),
            "sharing":any(1<len(s)<m for s in members),"balanced":index%2==0,"stress":stress}


def four_world():
    ops=(Operation("g1",50,(1,),fixed=0),Operation("g2",100,(1,),fixed=0),
         *(Operation(o,100,(1,)) for o in ("a1","a2","b1","b2")))
    support=tuple(World(1,frozenset((0,1,i+2)),(0,)*6) for i in range(4))
    return Model("adaptive-four-world",ops,support,(Observation(0,(0,0,1,1)),Observation(1,(0,1,2,3))))


def tiny(index):
    stage2=2+index%2
    m=2 if index%4 else 3
    fixed=(Operation("first",1,(1,1),fixed=0),Operation("final",stage2,(1,0),fixed=0))
    a=Operation("left",1+index%2,(1,Q(1,2)))
    b=Operation("right",1+index%3,(1,1),(2,) if index%5==0 else (),adoption=(0,))
    fixed_support=tuple(range(m))
    partitions_=(Observation(0,(0,0,1)),Observation(1,fixed_support)) if m==3 else (Observation(1,fixed_support),)
    memberships=[{0,1,2} if w==0 else {0,1,3} if w==1 else {0,1} for w in range(m)]
    if b.parents:
        memberships[1].add(2)
    releases=(0,0,index%3,1 if index%3==1 else 0)
    if index%7==0:
        a=replace(a,duration=Q(1,2))
    model=Model(f"tiny-{index:03}",(*fixed,a,b),
                tuple(World(1,frozenset(c),releases) for c in memberships),partitions_,
                semantics="adopted" if index%2 else "private")
    model=replace(model,budget=shared_budget(model,Q(index%3,2)))
    D=tuple(Q(stage2+((index//6+w)%3)-1)+Q(index%2,2) for w in range(m))
    return model,D


def named():
    base=four_world()
    hidden=replace(base,identity="hidden-permanent-release",legality="hidden",
                   worlds=tuple(replace(w,releases=(0,0,None if i else 0,0,0,0)) for i,w in enumerate(base.worlds)))
    special = [
        base, hidden, replace(base,identity="tight-four",budget=(3,)),
        replace(base,identity="infeasible-mandatory",budget=(2,)),
        replace(base,identity="tied-acquisition",penalty=100),
        replace(base,identity="zero-cost-acquisition",operations=tuple(replace(o,costs=(0,)) for o in base.operations)),
        replace(base,identity="one-revelation",observations=base.observations[1:]),
        replace(base,identity="redundant-revelation",observations=(Observation(0,(0,0,0,0)),base.observations[1])),
        replace(base,identity="simultaneous-completions",operations=(replace(base.operations[0],duration=100),*base.operations[1:])),
        replace(base,identity="singleton",worlds=(base.worlds[0],),observations=()),
    ]
    for idx,label in enumerate(("exact-separation","before-separation","after-separation","gated-release-equal",
                               "release-too-late","nonzero-fixed-probe","three-refinements","four-refinements",
                               "early-chain","crossing-chain","two-common-parents","reconvergence","cocritical",
                               "all-mandatory","adoption-dependence","zero-adaptation","rational-duration",
                               "overlap-vector","unaffordable-package-union","shifted-calendar")):
        if idx<3:
            model=base
        else:
            model,_=layout(771,idx,idx%6,worlds=6 if idx in (6,7) else 4,
                           stages={6:3,7:4}.get(idx,2),ordinary=5)
        special.append(replace(model,identity=label))
    return special


def profiles(protocol):
    rows,texts = {},{}
    seed=protocol["frozen_seed"]
    rows["witnesses"]=[(model,{"category":"analytical"}) for model in named()]
    rows["development"]=[layout(protocol["development_seed"],i,i%6,identity=f"dev-{i:03}") for i in range(48)]
    rows["main"]=[layout(seed,i,f,identity=f"main-{f+1}-{i:02}") for f in range(6) for i in range(24)]
    rows["stress"]=[layout(seed+7007,i,i%6,identity=f"stress-{i:02}",stress=True) for i in range(48)]
    rows["exhaustive"]=[(g,{"deadlines":deadline}) for g,deadline in (tiny(i) for i in range(120))]
    rows["deadline_audit"]=[layout(seed+731,i,i%6,identity=f"deadline-{i:03}",ordinary=4+i%5)
                            for i in range(200)]
    scaling=[]
    for i in range(20):
        m=(4,8,16)[i%3]
        n=(20,50,100,250)[i//5]
        g,meta=layout(seed+815,i,(0,1,2,3,5)[i%5],worlds=m,ordinary=n,stages=min(2+i%3,m-1),
                      identity=f"scaling-{i:02}",scaling=True,stress=i%2==0)
        scaling.append((g,meta))
    rows["scaling"] = scaling
    rows["workflows"]=[]
    for i,label in enumerate(WORKFLOW_NAMES):
        model,meta=layout(seed+12007,i,(1,0,3,4,2,4,5)[i],worlds=4+(i%2)*2,ordinary=4+i%3,identity=f"workflow-{i}")
        if i==1:
            model=replace(four_world(),identity=model.identity,budget=(4,))
        rows["workflows"].append((model,meta|{"domain":label,"goal":label,"durations":"synthetic",
                                            "costs":"synthetic","source":None,"external_calls":0}))
    texts["unsupported_workflow"]={"domain":"Interactive visual retry","reason":"Endogenous optional observation",
                                  "external_calls":0,"duration_provenance":"synthetic"}
    texts["dynamic_ids"]=[]
    for f in FAMILIES:
        rr=[g.identity for g,meta in (*rows["main"],*rows["stress"]) if meta["family"]==f]
        texts["dynamic_ids"].extend(rr[i] for i in (0,3,7,11,15,20,26,30))
    texts["intervention_ids"]=[g.identity for g,_ in rows["main"] if int(g.identity.split("-")[-1]) in (0,7,13,21)]
    return {k:[{"instance":record(g),"factors":detail} for g,detail in rr] for k,rr in rows.items()}|texts
