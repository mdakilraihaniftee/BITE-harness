"""Prespecified Phase 3 families with physical DAG and information diversity."""

from dataclasses import replace
from fractions import Fraction as Q
from random import Random

from .normalform_cases import caps, survival
from .normalform_model import BackboneModel, Operation, World, record

FAMILIES = (
    "balanced",
    "comb",
    "wide",
    "terminal",
    "sparse",
    "shared",
    "release",
    "affine",
)


def layout(family, k, m, n, seed):
    rng = Random(seed + 8191 * k + 127 * FAMILIES.index(family) + 31 * m + n)
    h = (
        max(1, (m - 1).bit_length())
        if family == "balanced"
        else 2
        if family in ("wide", "affine", "shared")
        else 1
    )
    dims = (1, 2, 4)[k % 3]

    def price(i):
        if dims == 1:
            return (1 + (i + k) % 3 if k % 2 else 1,)
        return (1 + (i % 3), *(Q(1 + (i + j) % 4, 1 + j % 2) for j in range(dims - 1)))

    probes = tuple(
        Operation(f"observe-{i}", price(i), (i - 1,) if i and k % 4 == 1 else ())
        for i in range(h)
    )
    parents = []
    for j in range(n):
        if j == 0 or k % 5 == 0 or j % 6 == 0:
            p = ()
        elif k % 5 == 1:
            p = (j - 1,)
        elif k % 5 == 2:
            p = (0,) if j % 3 != 0 or j < 3 else (j - 1, j - 2)
        elif k % 5 == 3:
            p = (j // 2,) if j > 1 else (0,)
        else:
            p = (0, j - 1) if j > 1 else (0,)
        parents.append(p)
    branch = []
    for j, p in enumerate(parents):
        dep = tuple(h + x for x in p)
        if not dep and k % 4 == 2:
            dep = (0,)
        guard = ((0, "seen"),) if family == "shared" and j % 3 == 0 else ()
        branch.append(
            Operation(f"evidence-{j}", price(h + j), dep, guard, speculative=k % 2 == 0)
        )
    ops = probes + tuple(branch)
    d = tuple(rng.randrange(1, 11) for _ in branch)
    worlds = []
    for w in range(m):
        if family == "comb":
            timing = (w + 1,)
            labels = ("same",)
        elif family == "balanced":
            labels = tuple(str((w >> (h - j - 1)) & 1) for j in range(h))
            timing = tuple(range(1, h + 1))
        elif family == "terminal":
            labels = (str(w // 3),)
            timing = (2,)
        elif family in ("wide", "affine"):
            labels = (str(w), "complete")
            timing = (2, 2 if family == "wide" else 2 + w % 5)
        elif family == "shared":
            labels = ("seen", str(w // 2))
            timing = (2, 4)
        else:
            labels = (str(w % max(2, m // 3)),)
            timing = (2,)
        if family == "sparse":
            required = {h + (w * 7 + k) % n} if w % 4 == 0 else set()
        elif family == "shared":
            required = {h + j for j in range(n) if j % 4 != 0 or (w + j) % 3 == 0}
        else:
            required = {h + ((k + w * 3) % n), h + ((w + k + 2) % n)}
        required.update(range(h))
        for j in reversed(range(len(ops))):
            if j in required:
                required.update(ops[j].parents)
        ordinary = [0] * n
        if family == "release":
            ordinary = [((w + j) % 3) * 2 for j in range(n)]
        worlds.append(
            World(
                1 + w % 3,
                frozenset(required),
                timing + d,
                labels + ("evidence",) * n,
                (0,) * h + tuple(ordinary),
            )
        )
    g = BackboneModel(
        f"{family}-{m}-{n}-{k}",
        ops,
        tuple(worlds),
        frozenset(range(h)),
        penalty=Q((k % 5) * 3, 5),
        adoption="adopted" if k % 4 == 3 else "private",
        public_releases=family == "release" and k % 2 == 0,
    )
    return replace(g, budget=caps(g, (Q(), Q(1, 5), Q(1), Q(1, 2))[k % 4]))


def tiny(k):
    g = survival()
    count = 2 + (k % 4 == 0)
    worlds = []
    for w in range(count):
        shared = k % 6 == 0
        branch = {1 + (w % 2)}
        if k % 3 == 0:
            branch |= {1}
        worlds.append(
            World(
                1,
                frozenset({0, *branch}),
                (1 + w % 2 if not shared else 1, 2 + k % 2, 2),
                ("same" if k % 3 else str(w % 2), "ok", "ok"),
                (0, 0, (w % 2) if k % 5 == 0 else 0),
            )
        )
    return replace(
        g,
        identity=f"tiny-physical-{k:02}",
        worlds=tuple(worlds),
        budget=None,
        public_releases=k % 10 == 0,
    )


def make_manifest(protocol):
    fresh = [
        {
            "instance": record(
                layout(
                    f, k, (4, 6, 8, 12)[k % 4], (5, 6, 7, 8)[k % 4], protocol["seed"]
                )
            ),
            "family": f,
        }
        for f in FAMILIES
        for k in range(12)
    ]
    scaling = []
    for shape, family in enumerate(("balanced", "comb", "wide", "sparse")):
        for index, m in enumerate((16, 64, 256, 512, 1024, 2048)):
            n = (
                (16, 32, 64, 128)[(shape + index) % 4]
                if m < 1024
                else (16, 32, 64, 16)[shape]
            )
            g = layout(family, shape, m, n, protocol["scaling_seed"])
            scaling.append(
                {
                    "instance": record(g),
                    "family": family,
                    "worlds": m,
                    "jobs": n,
                    "affine": m <= 256 or index % 2 == 0,
                }
            )
    return {
        "fresh": fresh,
        "development": [
            {
                "instance": record(
                    layout(f, k + 1, 6, 5, protocol["development_seed"])
                ),
                "family": f,
            }
            for f in FAMILIES
            for k in range(2)
        ],
        "tiny": [
            {"instance": record(tiny(i)), "family": "physical"} for i in range(36)
        ],
        "scaling": scaling,
    }
