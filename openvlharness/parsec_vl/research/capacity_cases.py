"""Frozen diverse resource-information benchmark and analytical instances."""

from dataclasses import asdict, replace
from fractions import Fraction as Q
from random import Random

from .capacity_bounds import CapacityProblem
from .normalform_model import BackboneModel, Operation, World
from .tree_benchmarks import layout

FAMILIES = (
    "independent",
    "chain",
    "fork_join",
    "shared_prefix",
    "deep",
    "wide",
    "terminal",
    "dense",
    "sparse",
    "bottleneck",
    "multi_resource",
    "compulsory",
)


def compulsory(k=0):
    # Separation fixed at the physical observation duration on an ample dedicated pool.
    # Rational offsets across the family exercise strict equality at revelation.
    p = Q(2) + Q(k % 4, 2)
    t = p
    operations = tuple(
        Operation(n, (1,)) for n in ("observe", "private-a", "private-b")
    )
    worlds = (
        World(1, frozenset({0, 1}), (t, p, p), ("A", "x", "x"), (0, 0, 0)),
        World(1 + k % 3, frozenset({0, 2}), (t, p, p), ("B", "x", "x"), (0, 0, 0)),
    )
    g = BackboneModel(f"compulsory-{k}", operations, worlds, frozenset({0}), (3,))
    return CapacityProblem(g, (1, 1), ((0, 1), (1, 0), (1, 0)))


def shared_witness(k=0):
    p = compulsory(k)
    return replace(
        p,
        model=replace(p.model, identity=f"shared-information-{k}"),
        capacities=(2,),
        demands=((1,), (1,), (1,)),
    )


def observation_delay():
    operations = (
        Operation("ordinary-probe", (1,)),
        Operation("through-probe", (1,), parents=(0,)),
        Operation("A", (1,)),
        Operation("B", (1,)),
    )
    worlds = tuple(
        World(
            1,
            frozenset({0, 1, 2 + w}),
            (1, 1, 2, 2),
            ("same", str(w), "x", "x"),
            (0, 0, 0, 0),
        )
        for w in range(2)
    )
    g = BackboneModel("observation-delay", operations, worlds, frozenset({0, 1}), (3,))
    # Independent probes as required by the delayed-information witness.
    g = replace(
        g,
        operations=(operations[0], replace(operations[1], parents=()), *operations[2:]),
    )
    return CapacityProblem(
        g, (1, 2), ((1, 0), (1, 0), (0, 1), (0, 1)), "LOCAL_COMPLETION_EVENT"
    )


def fragmentation():
    ops = tuple(Operation(str(i), (1,)) for i in range(6))
    world = World(1, frozenset(range(6)), (1,) * 6, ("x",) * 6, (0,) * 6)
    g = BackboneModel("fragmentation", ops, (world,), frozenset())
    return CapacityProblem(g, (3,), ((2,),) * 6)


def sized(family, i, m, jobs, seed, *, huge=False):
    if family == "compulsory" and not huge:
        p = shared_witness(i) if i % 2 else compulsory(i)
        return replace(p, model=replace(p.model, identity=f"{family}-{seed}-{i}"))
    name = {
        "independent": "wide",
        "chain": "balanced",
        "fork_join": "balanced",
        "shared_prefix": "shared",
        "deep": "comb",
        "wide": "wide",
        "terminal": "terminal",
        "dense": "shared",
        "sparse": "sparse",
        "bottleneck": "release",
        "multi_resource": "affine",
        "compulsory": "shared",
    }[family]
    k = {"independent": 0, "chain": 1, "fork_join": 2, "shared_prefix": 4}.get(
        family, i
    )
    g = layout(name, k, m, jobs, seed + i)
    g = replace(g, identity=f"{family}-{seed}-{i}-{m}-{jobs}")
    # Tight shared vector caps always fund all required terminal-block purchases.
    n = len(g.operations)
    if family in ("terminal", "sparse", "bottleneck"):
        g = replace(g, budget=g.charge(range(n)) if i % 3 == 0 else None)
    slots = (1, 2, 4, 6)[i % 4]
    resources = 3 if family == "multi_resource" or i % 5 == 1 else 2
    p = []
    for j in range(n):
        if j in g.backbone:
            row = (
                (0,) * (resources - 1) + (1,)
                if i % 5 != 0
                else (1,) + (0,) * (resources - 1)
            )
        elif resources == 3:
            row = (1 + (j % 4 == 0), int(j % 3 == 0), 0)
        else:
            row = (1 + (i % 3 == 0 and slots > 1 and j % 2 == 0), 0)
        p.append(row)
    cap = (slots, *(2 for _ in range(resources - 2)), len(g.backbone))
    dispatch = (
        "LOCAL_COMPLETION_EVENT"
        if i % 10 == 5
        else "INFORMATION_EVENT"
        if i % 8 == 3
        else "TIMED"
    )
    return CapacityProblem(g, cap, tuple(p), dispatch)


def analytical():
    cases = []
    for k in range(5):
        p = compulsory(k)
        duration = p.model.worlds[0].durations[0]
        cases.append((p, 2 * duration - 1, 2 * duration, "interaction"))
    for k in range(5):
        p = compulsory(k)
        p = replace(
            p,
            model=replace(p.model, identity=f"parallel-capacity-{k}"),
            capacities=(2, 1),
        )
        duration = p.model.worlds[0].durations[0]
        cases.append((p, duration - 1, duration, "ample"))
    f = fragmentation()
    cases.append((f, 5, 6, "nonunit-fragmentation"))
    for k in range(5):
        p = shared_witness(k)
        d = p.model.worlds[0].durations[0]
        cases.append((p, 2 * d - Q(1, 2), 2 * d, "shared-backbone-interaction"))
    # Distinct precedence, release, budget, guard, and simultaneous-resource
    # mechanisms, with optima derived before solving them.
    for case, ops, durations, releases, demand, caps, optimum in (
        ("chain", ((), (0,), (1,)), (1, 2, 3), (0, 0, 0), ((1,),) * 3, (3,), 6),
        ("fork", ((), (0,), (0,)), (1, 2, 3), (0, 0, 0), ((1,),) * 3, (2,), 4),
        ("join", ((), (), (0, 1)), (1, 2, 3), (0, 0, 0), ((1,),) * 3, (2,), 5),
        (
            "diamond",
            ((), (0,), (0,), (1, 2)),
            (1, 2, 3, 4),
            (0, 0, 0, 0),
            ((1,),) * 4,
            (1,),
            10,
        ),
        ("parallel-release", ((), ()), (2, 2), (0, 2), ((1,),) * 2, (2,), 4),
        ("release-packing", ((), (), ()), (2, 3, 2), (0, 0, 1), ((1,),) * 3, (2,), 4),
        (
            "crossed-pools",
            ((), (), ()),
            (2, 2, 3),
            (0, 0, 0),
            ((2, 0), (0, 2), (1, 1)),
            (2, 2),
            5,
        ),
        (
            "dominant-pool",
            ((), (), ()),
            (2, 2, 3),
            (0, 0, 0),
            ((1, 1), (1, 1), (1, 1)),
            (3, 1),
            7,
        ),
        ("capacity-boundary", ((), ()), (2, 3), (0, 0), ((2,), (1,)), (3,), 3),
        (
            "integral-disjunction",
            ((), (), ()),
            (1, 2, 3),
            (0, 0, 0),
            ((3,), (4,), (3,)),
            (5,),
            6,
        ),
    ):
        operations = tuple(Operation(str(i), (1, 1), ps) for i, ps in enumerate(ops))
        world = World(
            1, frozenset(range(len(ops))), durations, ("x",) * len(ops), releases
        )
        model = BackboneModel(case, operations, (world,), frozenset(), (len(ops),) * 2)
        cases.append(
            (CapacityProblem(model, caps, demand), optimum - Q(1, 2), optimum, case)
        )
    for mode in ("guarded", "tight-actor"):
        p = compulsory()
        if mode == "guarded":
            a, b, c = p.model.operations
            specs = (
                a,
                replace(b, guard=((0, "A"),), speculative=False),
                replace(c, guard=((0, "B"),), speculative=False),
            )
            p = replace(p, model=replace(p.model, identity=mode, operations=specs))
        else:
            ops = tuple(
                replace(o, costs=(1, int(i != 0)))
                for i, o in enumerate(p.model.operations)
            )
            p = replace(
                p,
                model=replace(p.model, identity=mode, operations=ops, budget=(3, 1)),
                capacities=(2, 1),
            )
        cases.append((p, Q(7, 2), 4, mode))
    return cases


def optional_cases(seed):
    rng = Random(seed)
    rows = []
    for i in range(80):
        m = 2 + i % 6
        n = 2 + i % 9
        columns = tuple(
            tuple(
                rng.randrange(2) if i % 3 else int(rng.randrange(6) == 0)
                for _ in range(m)
            )
            for _ in range(n)
        )
        if i % 7 == 0:
            columns = (*columns, columns[0])
        rows.append(
            {
                "id": f"tests-{i:03}",
                "worlds": m,
                "columns": columns,
                "cap_probes": i % 6,
            }
        )
    return rows


def populations(protocol):
    seed = protocol["seed"]
    fresh = [
        asdict(sized(f, i, (2, 4, 8, 16)[i % 4], (6, 10, 16, 24)[i % 4], seed))
        for f in FAMILIES
        for i in range(16)
    ]
    dev = [
        asdict(sized(f, i + 1, (2, 4)[i % 2], 6, protocol["development_seed"]))
        for f in FAMILIES
        for i in range(4)
    ]
    tiny = []
    for i in range(120):
        if i % 5 == 0:
            p = compulsory(i)
        else:
            f = FAMILIES[i % len(FAMILIES)]
            p = sized(f, 1 + (i % 4), 2 + i % 2, 3 + i % 3, seed + 10 + i)
            p = replace(p, dispatch="TIMED")
            # The exact CP comparison is dedicated in the confirmatory arm.
            H = p.model.backbone
            p = replace(
                p,
                capacities=(1 + i % 3, max(1, len(H))),
                demands=tuple(
                    (0, 1) if j in H else (min(d[0], 1 + i % 3), 0)
                    for j, d in enumerate(p.demands)
                ),
            )
        p = replace(p, model=replace(p.model, identity=f"tiny-{i:03}"))
        tiny.append(asdict(p))
    scale = [
        asdict(
            sized(
                f,
                i + 1,
                (4, 8, 16, 32, 64)[i],
                (10, 20, 40, 40, 80)[i],
                seed,
                huge=True,
            )
        )
        for f in ("independent", "sparse", "multi_resource")
        for i in range(5)
    ]
    return {
        "fresh": fresh,
        "development": dev,
        "tiny": tiny,
        "scaling": scale,
        "optional": optional_cases(seed),
        "analytical": [
            {"problem": asdict(p), "infeasible": a, "value": b, "family": family}
            for p, a, b, family in analytical()
        ],
    }
