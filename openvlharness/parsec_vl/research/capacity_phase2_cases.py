"""Additional Phase 2 benchmark populations A-J (generated before any outcome).

Seeds and population sizes are fixed in PROTOCOL; `freeze` writes the
identities and content hashes of every population before evaluation.
"""

from dataclasses import asdict, replace
from fractions import Fraction as Q
from hashlib import sha256
from json import dumps
from random import Random

from .capacity_cases import FAMILIES, compulsory, shared_witness, sized
from .capacity_bounds import CapacityProblem
from .capacity_energy import FIVE_JOB, FIVE_JOB_CAPACITY
from .normalform_model import BackboneModel, Operation, World

PROTOCOL = {
    "schema": "capacity-phase2-protocol-v1",
    "seed": 20270577,
    "development_seed": 20270513,
    "interval_cases": 80,
    "parametric_cases": 120,
    "flexible_cases": 140,
    "development_cases": 48,
    "fresh_cases": 192,
    "symbolic_cases": 24,
    "symbolic_timeout_ms": 60000,
    "scaling_cases": 30,
    "workers": 6,
    "solver_threads": 1,
    "flexible_seconds": 20,
    "expected_seconds": 20,
    "cp_seconds": 0.5,
    "primary_level": "W3",
    "isolation": "CPU only; no GPU, network, paid service or live tool execution.",
}


def canonical(x):
    if isinstance(x, Q):
        return f"{x.numerator}/{x.denominator}"
    if isinstance(x, frozenset):
        return sorted(x)
    raise TypeError(type(x))


def digest(obj):
    return sha256(dumps(obj, default=canonical, sort_keys=True).encode()).hexdigest()


# ---------------------------------------------------------------- Population B
def interval_cases(seed, count):
    rng = Random(seed)
    rows = [{"id": "interval-five-job", "jobs": FIVE_JOB, "capacity": FIVE_JOB_CAPACITY,
             "kind": "five_job_witness"}]
    kinds = ("random", "tight", "rational", "staircase", "nested", "missed_interval")
    for i in range(count - 1):
        kind = kinds[i % len(kinds)]
        n = 3 + i % 7
        jobs = []
        for k in range(n):
            if kind == "rational":
                e = Q(rng.randrange(0, 12), rng.choice((1, 2, 3)))
                p = Q(rng.randrange(1, 8), rng.choice((1, 2)))
                slack = Q(rng.randrange(0, 6), rng.choice((1, 2, 4)))
            elif kind == "tight":
                e, p, slack = rng.randrange(0, 6), rng.randrange(2, 7), rng.randrange(0, 2)
            elif kind == "staircase":
                e, p, slack = 2 * k, rng.randrange(3, 7), rng.randrange(0, 3)
            elif kind == "nested":
                e, p, slack = k, 2 * (n - k) + 1, rng.randrange(0, n - k + 1)
            elif kind == "missed_interval":
                # Long early jobs with late latest starts plus short late jobs:
                # maximizers sit at q-based right endpoints (five-job pattern).
                if k % 2 == 0:
                    e, p, slack = rng.randrange(0, 3), rng.randrange(4, 8), rng.randrange(0, 3)
                else:
                    e, p, slack = rng.randrange(5, 9), rng.randrange(1, 4), rng.randrange(2, 5)
            else:
                e, p, slack = rng.randrange(0, 10), rng.randrange(1, 7), rng.randrange(0, 5)
            d = rng.randrange(1, 4)
            jobs.append((f"j{k}", e, e + slack, p, d))
        cap = max(max(j[4] for j in jobs), rng.randrange(2, 6))
        rows.append({"id": f"interval-{i:03}", "jobs": tuple(jobs), "capacity": cap, "kind": kind})
    return rows


# ------------------------------------------------------------ shared pools
def share_backbone(p, cap, residual_demand):
    """Put mandatory observations on the same binding pool as residual work."""
    H = p.model.backbone
    demands = tuple(
        (1,) if j in H else (min(residual_demand + (j % 2), cap),) for j in range(len(p.model.operations))
    )
    return replace(p, capacities=(cap,), demands=demands)


def tiny_base(i, seed, *, shared):
    f = FAMILIES[i % len(FAMILIES)]
    if f == "compulsory":
        p = shared_witness(i) if shared else compulsory(i)
    else:
        p = sized(f, 1 + i % 4, 2 + i % 2, 3 + i % 3, seed + i)
    if shared:
        p = share_backbone(p, 2 + i % 2, 1)
    else:
        H = p.model.backbone
        p = replace(
            p,
            capacities=(1 + i % 3, max(1, len(H))),
            demands=tuple((0, 1) if j in H else (min(d[0], 1 + i % 3), 0) for j, d in enumerate(p.demands)),
        )
    return p


# -------------------------------------------- information-capacity interaction
INTERACTION = ("delayed_observation", "forced_acquisition", "multi_world_conflict",
               "multi_interval", "transfer_vs_coarse", "dependent_observation",
               "timing_informative", "budget_binding")


def interaction(kind, i, seed, *, worlds=None, jobs=None, tiny=False):
    """Structured stress model: observations on a pool shared with obligations.

    Worlds are revealed by mandatory observations (outcome or timing).  Each
    world owns private obligations that must finish soon after revelation, so
    meeting tight deadlines forces speculative launches before the observation
    completes, which collide with the observation and with each other on the
    shared pool.
    """
    rng = Random(f"{seed}-{kind}-{i}")
    m = worlds or (2 + i % 3 if tiny else (2, 3, 4, 6)[i % 4])
    per = 1 if tiny else max(1, (jobs or 6) // m)
    two_obs = kind in ("dependent_observation", "timing_informative") or (not tiny and i % 3 == 0)
    ops = [Operation("observe-0", (1, 0))]
    backbone = {0}
    if two_obs:
        ops.append(Operation("observe-1", (1, 0), parents=(0,) if kind == "dependent_observation" else ()))
        backbone.add(1)
    nb = len(ops)
    private = []
    for w in range(m):
        mine = []
        for k in range(per):
            cost = (rng.randrange(1, 3), rng.randrange(0, 2))
            ops.append(Operation(f"w{w}-job{k}", cost))
            mine.append(len(ops) - 1)
        private.append(mine)
    shared_jobs = []
    if kind in ("multi_world_conflict", "multi_interval") and not tiny:
        ops.append(Operation("common", (1, 0)))
        shared_jobs.append(len(ops) - 1)
    n = len(ops)
    rdur = [None] * n
    for j in range(nb, n):
        rdur[j] = Q(rng.randrange(1, 5), 1 if i % 4 else 2)
    labels = [chr(65 + w) for w in range(m)]
    world_rows = []
    for w in range(m):
        obs = Q(rng.randrange(1, 4)) if kind != "timing_informative" else Q(1 + w)
        durations = [obs] + ([Q(rng.randrange(1, 3))] if two_obs else []) + rdur[nb:]
        outcomes = [labels[w] if kind != "timing_informative" else "same"]
        if two_obs:
            outcomes.append(labels[w % 2] if kind != "timing_informative" else labels[w])
        outcomes += ["x"] * (n - nb)
        required = frozenset(backbone | set(private[w]) | set(shared_jobs))
        if kind == "multi_world_conflict" and w + 1 < m:
            required |= {private[w + 1][0]}
        world_rows.append(World(1 + (w % 3 == 0), required, tuple(durations), tuple(outcomes), (0,) * n))
    budget = None
    if kind == "budget_binding" or i % 5 == 4:
        most = max(sum(ops[j].costs[0] for j in r.required) for r in world_rows)
        budget = (most + rng.randrange(0, 3), 2 + rng.randrange(0, 3))
    g = BackboneModel(f"{kind}-{seed}-{i}", tuple(ops), tuple(world_rows), frozenset(backbone),
                      budget, penalty=Q(rng.randrange(0, 3), 2))
    two_res = kind == "multi_interval" or i % 4 == 1
    cap = 2 + (i % 2 if tiny else i % 3)
    demands = []
    for j in range(n):
        d = 1 if j in backbone else 1 + (rng.randrange(3) == 0 and cap > 2)
        if kind == "transfer_vs_coarse" and j not in backbone:
            d = 1
        demands.append((d, int(two_res and j % 2 == 0)) if two_res else (d,))
    caps = (cap, 1) if two_res else (cap,)
    if kind == "delayed_observation" and not tiny:
        caps = (cap,) + caps[1:]
    dispatch = "LOCAL_COMPLETION_EVENT" if i % 5 == 2 else "TIMED"
    return CapacityProblem(g, caps, tuple(demands), dispatch)


# ---------------------------------------------------------------- Population C
def parametric_cases(seed, count):
    rng = Random(seed + 1)
    rows = []
    for i in range(count):
        if i % 3 == 2:
            p = tiny_base(i, seed + 100, shared=i % 2 == 0)
            origin = "sampled"
        else:
            p = interaction(INTERACTION[i % len(INTERACTION)], i, seed + 100, tiny=i % 2 == 0)
            origin = "structured"
        p = replace(p, dispatch="TIMED", model=replace(p.model, identity=f"param-{i:03}"))
        m = len(p.model.worlds)
        style = ("common", "heterogeneous", "negative", "rational")[i % 4]
        if style == "common":
            offset, slope = tuple(Q(rng.randrange(0, 4)) for _ in range(m)), (1,) * m
        elif style == "heterogeneous":
            offset = tuple(Q(rng.randrange(0, 5)) for _ in range(m))
            slope = tuple(Q(rng.randrange(1, 4)) for _ in range(m))
        elif style == "negative":
            offset = tuple(Q(-rng.randrange(0, 6)) for _ in range(m))
            slope = tuple(Q(rng.randrange(1, 3)) for _ in range(m))
        else:
            offset = tuple(Q(rng.randrange(-6, 6), rng.choice((1, 2, 3))) for _ in range(m))
            slope = tuple(Q(rng.randrange(1, 7), rng.choice((2, 3))) for _ in range(m))
        mode = ("robust", "affine_charge", "lex")[i % 3]
        rows.append({"id": f"param-{i:03}", "problem": asdict(p), "style": style, "origin": origin,
                     "query": {"objective": mode, "offset": offset, "slope": slope}})
    return rows


# ---------------------------------------------------------------- Population D
def flexible_cases(seed, count):
    rows = []
    for i in range(count):
        if i % 2:
            p = interaction(INTERACTION[(i // 2) % len(INTERACTION)], i, seed + 200, tiny=True)
            origin = "structured"
        else:
            k = i
            p = tiny_base(k, seed + 200, shared=True)
            while p.model.public_releases:  # Reference D excludes public releases
                k += 1
                p = tiny_base(k, seed + 200, shared=True)
            origin = "witness" if p.model.identity.startswith(("compulsory", "shared")) else "sampled"
        dispatch = "LOCAL_COMPLETION_EVENT" if i % 4 == 3 else "TIMED"
        p = replace(p, dispatch=dispatch, model=replace(p.model, identity=f"flex-{i:03}"))
        rows.append({"id": f"flex-{i:03}", "problem": asdict(p), "origin": origin})
    return rows


# ---------------------------------------------------------- Populations E/F/J
def mixed(family, i, m, jobs, seed, prefix):
    p = sized(family, i, m, jobs, seed)
    if i % 3 == 0:  # one third share the observation pool with residual work
        p = share_backbone(p, 2 + i % 3, 1)
    if p.dispatch == "INFORMATION_EVENT" and i % 2:
        p = replace(p, dispatch="TIMED")
    return replace(p, model=replace(p.model, identity=f"{prefix}-{family}-{i:02}-{m}-{jobs}"))


def structured(kind, i, seed, prefix, m, n):
    p = interaction(kind, i, seed, worlds=m, jobs=n)
    return replace(p, model=replace(p.model, identity=f"{prefix}-{kind}-{i:02}-{m}-{n}"))


def development_cases(seed, count):
    rows = [
        {"id": f"dev-{f}-{i}", "origin": "sampled",
         "problem": asdict(mixed(f, i + 1, (2, 3, 4)[i % 3], (5, 6, 8)[i % 3], seed, "dev"))}
        for f in FAMILIES for i in range(2)
    ]
    rows += [
        {"id": f"dev-{k}-{i}", "origin": "structured",
         "problem": asdict(structured(k, i, seed, "dev", (2, 3, 4)[i % 3], (6, 8, 10)[i % 3]))}
        for k in INTERACTION for i in range(3)
    ]
    return rows[:count]


def fresh_cases(seed, count):
    """12 Phase 1 families x 12 (sampled) + 8 interaction kinds x 6 (structured)."""
    rows = [
        {"id": f"fresh-{f}-{i:02}", "origin": "sampled",
         "problem": asdict(mixed(f, i, (2, 4, 8, 16)[i % 4], (6, 10, 16, 24)[i % 4], seed, "fresh"))}
        for f in FAMILIES for i in range(12)
    ]
    rows += [
        {"id": f"fresh-{k}-{i:02}", "origin": "structured",
         "problem": asdict(structured(k, i, seed, "fresh", (2, 3, 4, 8, 4, 2)[i], (6, 9, 12, 16, 24, 10)[i]))}
        for k in INTERACTION for i in range(6)
    ]
    return rows[:count]


def scaling_cases(seed, count):
    sizes = [(2, 6), (4, 10), (4, 20), (8, 20), (8, 40), (16, 40), (16, 80), (32, 40), (32, 80), (64, 80)]
    fams = ("independent", "sparse", "multi_resource")
    return [
        {"id": f"scale-{f}-{k}", "worlds": m, "jobs": n,
         "problem": asdict(mixed(f, k + 1, m, n, seed, "scale"))}
        for f in fams for k, (m, n) in enumerate(sizes)
    ][:count]


def symbolic_cases(seed, count):
    rows = []
    for i in range(count):
        if i % 3:
            # structured interaction topologies (2-4 worlds, dependent and timing-informative observations)
            p = interaction(INTERACTION[i % len(INTERACTION)], i, seed + 300, tiny=True)
        else:
            p = tiny_base(i, seed + 300, shared=i % 2 == 0)
        p = replace(p, dispatch="TIMED", model=replace(p.model, identity=f"sym-{i:02}"))
        rows.append({"id": f"sym-{i:02}", "problem": asdict(p)})
    return rows


def populations(protocol=PROTOCOL):
    s, d = protocol["seed"], protocol["development_seed"]
    return {
        "interval": interval_cases(s, protocol["interval_cases"]),
        "parametric": parametric_cases(s, protocol["parametric_cases"]),
        "flexible": flexible_cases(s, protocol["flexible_cases"]),
        "development": development_cases(d, protocol["development_cases"]),
        "fresh": fresh_cases(s + 7, protocol["fresh_cases"]),
        "symbolic": symbolic_cases(s, protocol["symbolic_cases"]),
        "scaling": scaling_cases(s + 11, protocol["scaling_cases"]),
    }


def freeze(pops):
    return {
        name: {"count": len(rows), "sha256": digest(rows), "ids": [r["id"] for r in rows]}
        for name, rows in pops.items()
    }
