"""Prospectively generated Phase 2 experiments and mathematical witnesses."""

from dataclasses import replace
from fractions import Fraction as Q
from itertools import combinations
from random import Random

from .normalform_model import BackboneModel, record
from .normalform_model import Operation as O
from .normalform_model import World as W

FAMILIES = (
    ("backbone", 27),
    ("timing", 24),
    ("negative_guard", 18),
    ("vector", 36),
    ("relative_charge", 27),
    ("capacity", 12),
    ("unsupported", 12),
)
UNSUPPORTED = (
    "OPTIONAL_PROBE",
    "DISCRETIONARY_DURATION",
    "START_DEPENDENT_OUTCOME",
    "OPTIONAL_BACKBONE_PREDECESSOR",
    "HIDDEN_BACKBONE_RELEASE",
    "REQUIRED_SUCCESS_FAILURE",
    "INVALID_NONMONOTONE_RELEASE",
    "UNKNOWN_GUARD",
    "ALTERNATIVE_FULFILLMENT",
    "POLICY_DEPENDENT_ADOPTION",
    "REFUNDS",
    "ADAPTIVE_RETRIES",
)


def caps(model, alpha):
    mandated = [model.charge(w.required) for w in model.worlds]
    upper = model.charge(range(len(model.operations)))
    return tuple(max(c) + alpha * (u - max(c)) for c, u in zip(zip(*mandated), upper))


def survival():
    return BackboneModel(
        "survival",
        tuple(O(s, (1,)) for s in ("probe", "a", "b")),
        (
            W(1, frozenset((0, 1)), (1, 10, 10), ("ok",) * 3, (0,) * 3),
            W(1, frozenset((0, 2)), (2, 10, 10), ("ok",) * 3, (0,) * 3),
        ),
        frozenset({0}),
        (2,),
    )


def indistinguishable():
    return BackboneModel(
        "indistinguishable",
        (O("a", (1,)), O("b", (1,))),
        (
            W(1, frozenset({0}), (1, 3), ("ok", "ok"), (0, 0)),
            W(1, frozenset({1}), (1, 3), ("ok", "ok"), (0, 0)),
        ),
        frozenset(),
        (1,),
    )


def contention(i=0):
    return BackboneModel(
        f"capacity-{i:02}",
        (
            O("probe", (1,), pool=0),
            O("critical", (1,), pool=i % 2),
            O("tail", (1,), (1,), pool=2),
        ),
        (W(1, frozenset({0, 1, 2}), (1, 5, 5), ("ok",) * 3, (0,) * 3),),
        frozenset({0}),
        (3,),
        workers=3 if i % 3 else 2,
        capacities=(1, 1, 1),
    )


def small(i):
    m = 2 if i % 5 else 3
    k = 2 if i % 4 == 0 else 1
    r = 2 if i % 5 else 3
    ids = tuple(
        O(f"probe-{j}", (1,), (j - 1,) if j and i % 8 == 0 else (), must_succeed=False)
        for j in range(k)
    )
    ids += tuple(
        O(
            f"result-{j}",
            (1,),
            parents=(0,) if i % 11 == 0 else (),
            guard=((0, "ok"),) if i % 9 == 0 and j == 0 else (),
            speculative=i % 4 != 2,
        )
        for j in range(r)
    )
    mode = ("timing", "timing", "mixed", "labels", "indistinguishable")[i % 5]
    ws = []
    for w in range(m):
        d = tuple(
            (1 + (w + j) % m if mode in ("timing", "mixed") and j == 0 else 1)
            for j in range(k)
        )
        d += tuple(2 + (i + j) % 3 for j in range(r))
        labels = tuple(
            (f"label-{w}" if mode in ("mixed", "labels") and j == k - 1 else "ok")
            for j in range(k)
        )
        if i % 9 == 0:
            labels = ("ok" if w == 0 else "failed", *labels[1:])
        required = set(range(k)) | {k + w % r}
        t = tuple((i % 7 == 0 and j == 0) * 1 for j in range(k)) + tuple(
            (i + j) % 3 == 0 for j in range(r)
        )
        ws.append(
            W(
                1 + w % 2,
                frozenset(required),
                d,
                (*labels, *(("ok",) * r)),
                tuple(map(int, t)),
            )
        )
    model = BackboneModel(
        f"tiny-{i:03}",
        ids,
        tuple(ws),
        frozenset(range(k)),
        penalty=Q(i % 3, 5),
        adoption="adopted" if i % 2 else "private",
    )
    return replace(model, budget=caps(model, Q(i % 4, 3))), {
        "mode": mode,
        "dependent": bool(k > 1 and ids[1].parents),
    }


def layout(seed, index, family, size=None, worlds=None):
    rnd = Random(seed + 10007 * index + 571 * sum(map(ord, family)))
    m = worlds or (3, 4, 6, 8)[index % 4]
    k = 1 + index % 4 if size is None else 2 + index % 3
    n = size or (m + index % 5)
    d = (
        (2 + index % 2 if family in ("vector", "relative_charge") else 1 + index % 3)
        if size is None
        else (1, 2, 4)[index % 3]
    )

    def cost(j):
        if d == 1:
            return (1 + (j % 3 == 1),)
        return (1 + j % 2, *(Q(1 + (j + x) % 4, 2 + x % 2) for x in range(d - 1)))

    ops = tuple(
        O(
            f"probe-{j}",
            cost(j),
            (() if j == 0 or family == "timing" else (j - 1,) if j < 3 else (0, j - 1)),
            must_succeed=family != "negative_guard",
        )
        for j in range(k)
    )
    support = set(range(m))
    memberships = [support for _ in ops]
    timing = family in ("timing", "backbone")
    labels = []
    for w in range(m):
        signal = tuple(
            ("ok" if j == 0 and w % 2 == 0 else "failed")
            if j == 0 and family == "negative_guard"
            else (
                "same"
                if timing and (index % 3 == 0 or j == 0)
                else f"v{w if j == k - 1 else w % (2 + j)}"
            )
            for j in range(k)
        )
        labels.append(signal)
    releases = [index % 3 if j == 0 and family == "backbone" else 0 for j in range(k)]
    for j in range(n):
        k + j
        w = j % m
        parents = ()
        membership = {w}
        if (
            j >= m
            and j % 4 in (1, 2)
            and family in ("backbone", "vector", "negative_guard")
        ):
            parent = k + ((j - 1) % m)
            parents = (parent,)
            membership = set(memberships[parent])
        elif j >= m and j % 6 == 0:
            membership = {w, (w + 1) % m}
        elif family == "backbone" and j >= m and j % 6 == 3:
            parents = (j % k,)
        guard = ()
        if family == "negative_guard":
            signal = labels[min(membership)][0]
            if len({labels[v][0] for v in membership}) == 1:
                guard = ((0, signal),)
        speculative = family != "negative_guard" or j % 3 != 0
        ops += (O(f"result-{j}", cost(j + 2), parents, guard, speculative),)
        memberships.append(membership)
        releases.append(0 if j < m or family == "relative_charge" else (j % 3) * 2)
    durations = tuple(
        rnd.randrange(12, 21) if j < m else rnd.randrange(2, 12) for j in range(n)
    )
    mass = tuple(1 if index % 3 == 0 else rnd.randrange(1, 5) for _ in range(m))
    support = tuple(
        W(
            mass[w],
            frozenset(i for i, group in enumerate(memberships) if w in group),
            (
                *(
                    1 + (w % (m if k == 1 or j == 0 else 2)) if timing else 2 + j
                    for j in range(k)
                ),
                *durations,
            ),
            (*labels[w], *(("ok",) * n)),
            tuple(releases),
        )
        for w in range(m)
    )
    g = BackboneModel(
        f"{family}-{index:03}",
        ops,
        support,
        frozenset(range(k)),
        penalty=Q(1, 20 * (n + k))
        if family in ("vector", "relative_charge")
        else Q(1, 10),
        adoption="adopted" if index % 2 else "private",
    )
    if family == "relative_charge" and size is None:
        # The first observation permits waiting out an avoidable purchase.
        # Use fixed multiples of the first separation time divided by the
        # weighted charge of executing all wrong-world first-level tails.
        expected_wrong = sum(
            p * sum(ops[i].costs[0] for i in range(k, k + m) if i not in w.required)
            for p, w in zip(g.mass(), support)
        )
        first = support[0].durations[0] if k == 1 else sum(support[0].durations)
        ratio = Q(first) / expected_wrong
        g = replace(
            g, penalty=(Q(1, 4), Q(1, 2), Q(1), Q(2), Q(4), Q(8))[index % 6] * ratio
        )
    alpha = Q(index % 3, 5) if size is None else Q(index % 3, 3)
    if family in ("vector", "relative_charge"):
        alpha = (Q(), Q(1, 7), Q(1, 5))[index % 3]
    return replace(g, budget=caps(g, alpha)), {
        "family": family,
        "worlds": m,
        "backbone": k,
        "dimensions": d,
        "ordinary": n,
        "alpha": alpha,
        "timing": timing,
        "overlap": d >= 3,
    }


def gadget(vertices, edges, k, identity):
    edges = tuple(sorted(edges))
    m = len(edges) + 1
    if k <= 1 or k > vertices or len(edges) < k * (k - 1) // 2:
        yes = k == 0 or k == 1 and vertices >= 1
        fixed = BackboneModel(
            identity,
            (O("fixed-observation", (1,)),),
            (W(1, frozenset({0}), (1 if yes else 3,), ("ok",), (0,)),),
            frozenset({0}),
            (1,),
        )
        return fixed, {
            "id": identity,
            "k": k,
            "edges": edges,
            "vertices": vertices,
            "trivial": yes,
            "q": Q(1),
            "deadline": 2,
        }
    ops = (
        O("physical-observation", (1,), speculative=False),
        *(O(f"node-{j}", (1,)) for j in range(vertices)),
        O("dummy-a", (1,)),
        O("dummy-b", (1,)),
    )
    duration = (1, *([2] * vertices), 1, 1)
    worlds = tuple(
        W(
            1,
            frozenset({0, *(i + 1 for i in group)})
            if w < len(edges)
            else frozenset({0, vertices + 1, vertices + 2}),
            duration,
            (str(w), *(("ok",) * (vertices + 2))),
            (0,) * (vertices + 3),
        )
        for w, group in enumerate((*edges, ()))
    )
    return BackboneModel(identity, ops, worlds, frozenset({0}), (k + 3,)), {
        "id": identity,
        "k": k,
        "edges": edges,
        "vertices": vertices,
        "q": Q(k * (k - 1) // 2 + 1, m),
        "deadline": 2,
    }


def graph_tests():
    for j in range(26):
        v = 2 + j % 5
        relative = j % 6
        E = list(combinations(range(v), 2))
        if relative == 1:
            E = E[:-1]
        elif relative == 2:
            E = [(i, i + 1) for i in range(v - 1)]
        elif relative == 3:
            E = sorted({tuple(sorted((i, (i + 1) % v))) for i in range(v)})
        elif relative == 4:
            E = [e for e in E if e[0] // 3 == e[1] // 3]
        elif relative == 5:
            E = [e for e in E if (3 * e[0] + 11 * e[1] + j) % 7 > 2]
        yield gadget(v, E, 1 + j % 4, f"clique-{j:02}")


def manifest(protocol):
    def case(g, facts):
        return {"instance": None if g is None else record(g), "factors": facts}

    tiny = []
    for i in range(200):
        # First 60 have timing-only roots; the next stratum reserves at least 40 dependent backbones.
        j = (
            5 * i + 1
            if i < 30
            else 5 * i + 2
            if i < 60
            else 40 + 8 * (i - 60)
            if i < 100
            else 3 * i + 1
        )
        if i < 60 and j % 9 == 0:
            j += 5
        g, d = small(j)
        tiny.append(case(replace(g, identity=f"tiny-{i:03}"), d))
    rows = {
        "normalization": tiny,
        "deadline_audit": tiny[:72],
        "fresh_benchmarks": [],
        "hardness": [],
        "scaling": [],
        "witnesses": [],
        "development": [],
    }
    for family, n in FAMILIES:
        for j in range(n):
            if family == "capacity":
                rows["fresh_benchmarks"].append(case(contention(j), {"family": family}))
            elif family == "unsupported":
                rows["fresh_benchmarks"].append(
                    case(None, {"family": family, "id": UNSUPPORTED[j]})
                )
            else:
                rows["fresh_benchmarks"].append(
                    case(*layout(protocol["seed"], j, family))
                )
    for k in range(48):
        rows["development"].append(
            case(
                *layout(
                    protocol["development_seed"],
                    k,
                    ("timing", "backbone", "vector", "negative_guard")[k % 4],
                )
            )
        )
    for i in range(28):
        m = (4, 8, 16, 32, 64, 128, 256)[i % 7]
        size = (16, 32, 64, 32)[i // 7]
        model, info = layout(
            protocol["seed"] + 77, i, "relative_charge", size=size, worlds=m
        )
        rows["scaling"].append(case(replace(model, identity=f"scaling-{i:02}"), info))
    rows["hardness"] = [case(g, d) for g, d in graph_tests()]
    w = survival()
    models = [
        w,
        indistinguishable(),
        replace(indistinguishable(), identity="indistinguishable-cap2", budget=(2,)),
        replace(
            w,
            identity="observable-public-zero",
            public_releases=True,
            worlds=(w.worlds[0], replace(w.worlds[1], releases=(1, 0, 0))),
        ),
        replace(
            w,
            identity="hidden-backbone-release",
            worlds=(w.worlds[0], replace(w.worlds[1], releases=(1, 0, 0))),
        ),
    ]
    models.extend(
        replace(contention(i), identity=f"capacity-witness-{i}") for i in range(4)
    )
    for i in range(21):
        g, _meta = small(7 * i + 30)
        models.append(replace(g, identity=f"analytical-{i:02}"))
    rows["witnesses"] = [case(g, {"category": "analytical"}) for g in models]
    return rows
