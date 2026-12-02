"""Frozen synthetic generators and analytical witnesses for Attempt 1."""

from dataclasses import replace
from fractions import Fraction as Q
from random import Random

from .gated_tail_model import TailGraph, TailOperation as Op, TailWorld as World


def build(seed, index, *, size=None, worlds=None, prefix="random", maximum=10):
    rng = Random(seed + 104729 * index)
    m = worlds or rng.randint(2,4)
    common = frozenset(range(m))
    n = size or (1 + rng.randint(1,maximum) if index % 13 == 0 else 1 + rng.randint(1,min(maximum,6)))
    shapes = ("independent","chain","fork_join","shared","common_tail","mixed")
    shape = shapes[index % len(shapes)]
    rational = size is None and index % 37 == 0
    ops = [Op("reveal",rng.randint(1,13),rng.randrange(4))]
    membership = [common]
    for i in range(1,n):
        candidates = list(range(1,i))
        if shape == "independent" or not candidates:
            parents = ()
        elif shape == "chain":
            parents = (i-1,) if rng.randrange(3) else ()
        elif shape == "fork_join":
            candidates = rng.sample(candidates,min(3,len(candidates)))
            overlap = [j for j in candidates if membership[j] & membership[candidates[0]]]
            parents = tuple(sorted(overlap[:2])) if set.intersection(*(set(membership[j]) for j in overlap[:2])) else ()
        elif shape == "common_tail" and i % 4 == 0:
            parents = tuple(j for j in candidates[-4:] if membership[j] == common)
        else:
            parents = (rng.choice(candidates),) if rng.randrange(2) else ()
        available = set(common)
        for parent in parents:
            available &= membership[parent]
        if shape in {"shared","common_tail"} and i % 3 == 0:
            includes = frozenset(available)
        else:
            includes = frozenset(rng.sample(sorted(available),rng.randrange(1,len(available)+1)))
        membership.append(includes)
        gated = includes != common or rng.randrange(5) != 0
        duration = rng.randint(1,170 if size is not None else 17)
        if rational:
            duration = Q(duration,rng.randint(1,7))
        ops.append(Op(f"op-{i}",duration,rng.randint(0,4),parents,gated,gated and rng.randrange(6)>0,
                      rng.randrange(3),rng.randrange(2)))
    ws = tuple(World(Q(rng.randrange(1,10),rng.randrange(1,8)) if rational else rng.randrange(1,10),
                     frozenset(i for i in range(n) if w in membership[i])) for w in range(m))
    return TailGraph(f"{prefix}-{index:04d}",tuple(ops),ws,rng.choice((0,1,5,10,Q(1,3),20)))


def witnesses():
    q = Op("reveal",100)
    a = Op("a1",100,gated=True,early=True)
    a2 = Op("a2",100,parents=(1,),gated=True,early=True)
    b = Op("b",100,gated=True,early=True)
    worked = TailGraph("reviewer-worked",(q,a,a2,b),(World(1,frozenset({0,1,2})),World(1,frozenset({0,3}))),50)
    bundle = TailGraph("and-coupling",(Op("reveal",4),Op("a",4,gated=True,early=True),
                Op("b",4,gated=True,early=True)),(World(1,frozenset({0,1,2})),World(1,frozenset({0}))),1)
    shared = TailGraph("shared-charge",(Op("reveal",4),Op("shared",4,gated=True,early=True),
                 Op("side",2,gated=True,early=True)),(World(1,frozenset({0,1})),World(3,frozenset({0,1,2})),
                                                    World(2,frozenset({0}))),1)
    adoption = replace(worked,name="adoption-boundary",charge_weight=0,
                       operations=(Op("reveal",8),replace(a,duration=2),replace(a2,duration=6),replace(b,duration=4)))
    plateau = replace(worked,name="common-critical-path",operations=(*worked.operations,Op("long-common",1000)),
                      worlds=tuple(replace(w,required=w.required|{4}) for w in worked.worlds))
    restricted = replace(adoption,name="permanent-guard",operations=(adoption.operations[0],
                         replace(adoption.operations[1],early=False),*adoption.operations[2:]))
    late = replace(adoption,name="late-permission",operations=(*adoption.operations,Op("not-early-in-fact",1,parents=(0,),
                   charge=0,gated=True,early=True)),worlds=tuple(replace(w,required=w.required|{4}) for w in adoption.worlds))
    same = replace(worked,name="same-required-set",worlds=(World(1,frozenset({0,1,2,3})),World(6,frozenset({0,1,2,3}))))
    huge = replace(bundle,name="large-denominators",charge_weight=Q(1,10**23+3),
                   worlds=(replace(bundle.worlds[0],weight=Q(2,10**25+7)),replace(bundle.worlds[1],weight=Q(3,10**20+3))))
    simple = TailGraph("adopted-ungated-descendant",(Op("reveal",4),Op("gated-common",3,gated=True,early=True),
                       Op("ungated-dependent",3,parents=(1,))), (World(1,frozenset({0,1,2})),))
    return (worked,bundle,shared,adoption,plateau,restricted,late,same,huge,simple,
            replace(worked,name="zero-penalty",charge_weight=0),
            replace(worked,name="breakpoint",charge_weight=100),
            replace(bundle,name="zero-cost-bundle",operations=tuple(replace(o,charge=0) for o in bundle.operations)),
            replace(shared,name="singleton",worlds=(World(1,frozenset({0,1,2})),)),
            replace(adoption,name="probe-is-still-required",operations=(Op("reveal",8,charge=7),*adoption.operations[1:])),
            replace(worked,name="equal-duration-thresholds",operations=(q,a,replace(a2,parents=()),b)))


def contention():
    ops = (Op("reveal",2,pool=0),Op("left-input",2,pool=1),Op("right-input",2,pool=1),
           Op("left-tail",4,parents=(1,),gated=True,pool=2),Op("right-tail",4,parents=(2,),gated=True,pool=2))
    worlds = (World(1,frozenset({0,1,2,3})),World(1,frozenset({0,1,2,4})))
    return TailGraph("information-without-early",ops,worlds,workers=3,capacities=(1,1,1))
