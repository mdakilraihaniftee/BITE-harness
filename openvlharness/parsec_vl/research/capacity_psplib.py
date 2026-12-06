"""Read official J30 single-mode instances and create explicitly synthetic overlays."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from re import fullmatch, search
from tarfile import open as tar_open

from .capacity_bounds import CapacityProblem, perfect_world
from .capacity_certificate import relaxation
from .causal_capacity import dispatch_policy, verify_policy
from .normalform_model import BackboneModel, Operation, World

OFFICIAL = "https://www.om-db.wi.tum.de/psplib/"
DATA = OFFICIAL + "download_dataset.php?set=j30&mode=sm&format=tgz"
OPT = OFFICIAL + "download_solution.php?set=j30&mode=sm&type=opt"


@dataclass(frozen=True)
class SingleMode:
    name: str
    successors: tuple
    durations: tuple
    demands: tuple
    capacities: tuple


def integer_rows(section):
    return [
        tuple(map(int, line.split()))
        for line in section.splitlines()
        if fullmatch(r"\s*\d+(?:\s+\d+)+\s*", line)
    ]


def parse(name, raw):
    header, rest = raw.decode("ascii").split("PRECEDENCE RELATIONS:", 1)
    pred, rest = rest.split("REQUESTS/DURATIONS:", 1)
    req, res = rest.split("RESOURCEAVAILABILITIES:", 1)

    def number(key):
        return int(search(key + r"\s*:\s*(\d+)", header)[1])

    n = number(r"jobs \(incl\. supersource/sink \)")
    r = number(r"- renewable")
    if number(r"- nonrenewable") or number(r"- doubly constrained"):
        raise ValueError("Only single-mode renewable resources are supported")
    if number("projects") != 1 or integer_rows(header)[0][2] != 0:
        raise ValueError("Expected one project with zero release")
    precedence, requests, supply = map(integer_rows, (pred, req, res))
    if len(requests) != n or len(precedence) != n or len(supply) != 1:
        raise ValueError("Wrong number of PSPLIB rows")
    if len(supply[0]) != r or min(supply[0]) <= 0:
        raise ValueError("Invalid supply")
    successors, durations, demands = [], [], []
    for i, ((j, mode, count, *after), (k, single, d, *use)) in enumerate(
        zip(precedence, requests), 1
    ):
        if (j, k, mode, single) != (i, i, 1, 1):
            raise ValueError("Unexpected identity or non-single mode operation")
        if count != len(after) or len(set(after)) != count:
            raise ValueError("Invalid successors")
        if any(not i < child <= n for child in after):
            raise ValueError("Expected topological labels")
        if len(use) != r or any(x > c for x, c in zip(use, supply[0])):
            raise ValueError("Invalid activity resource demand")
        if bool(d) != (1 < i < n) or (not d and any(use)):
            raise ValueError("Expected two zero-duration, zero-demand dummy jobs")
        successors.append(tuple(after))
        durations.append(d)
        demands.append(tuple(use))
    if set().union(*map(set, successors)) != set(range(2, n + 1)):
        raise ValueError("Every non-source job must have a predecessor")
    if any(not row for row in successors[:-1]) or successors[-1]:
        raise ValueError("Every real job must reach the sink")
    return SingleMode(
        name, tuple(successors), tuple(durations), tuple(demands), supply[0]
    )


def physical(inst, *, overlay=False):
    # Source at zero and earliest sink at max(real finishes) are equivalent
    # to eliminating the two public, zero-duration and zero-demand dummies.
    n = len(inst.durations)
    parents = [
        tuple(p - 1 for p in range(1, n - 1) if i + 1 in inst.successors[p])
        for i in range(1, n - 1)
    ]
    durations = inst.durations[1:-1]
    outcomes = ("ok",) * (n - 2)
    demands = inst.demands[1:-1]
    caps = inst.capacities
    all_jobs = frozenset(range(n - 2))
    if not overlay:
        ops = tuple(Operation(str(i + 2), (0,), p) for i, p in enumerate(parents))
        world = World(1, all_jobs, durations, outcomes, (0,) * len(ops))
        return CapacityProblem(
            BackboneModel(inst.name, ops, (world,), frozenset()), caps, demands
        )

    leaves = tuple(i for i in sorted(all_jobs) if inst.successors[i + 1] == (n,))
    # Alternate terminal activities by original label. Keep every nonterminal
    # mandatory in both worlds, including every predecessor of a leaf.
    conditional = {i: "a" if j % 2 == 0 else "b" for j, i in enumerate(leaves)}
    if len(leaves) < 2:
        raise ValueError("Overlay requires at least two terminal activities")
    ops = (Operation("declared-probe", (1,)),) + tuple(
        Operation(
            str(i + 2),
            (1,),
            tuple(j + 1 for j in p),
            () if i not in conditional else ((0, conditional[i]),),
        )
        for i, p in enumerate(parents)
    )
    worlds = tuple(
        World(
            1,
            frozenset(
                {0} | {i + 1 for i in all_jobs if conditional.get(i, key) == key}
            ),
            (3, *durations),
            (key, *outcomes),
            (0,) * len(ops),
        )
        for key in ("a", "b")
    )
    bound = max(len(w.required) for w in worlds)
    return CapacityProblem(
        BackboneModel(
            inst.name + "-overlay",
            ops,
            worlds,
            frozenset({0}),
            budget=(bound,),
            penalty=0,
        ),
        (*caps, 1),
        ((0,) * len(caps) + (1,), *(d + (0,) for d in demands)),
    )


def inputs(directory):
    files = [directory / name for name in ("j30.sm.tgz", "j30opt.sm")]
    return {
        path.name: {
            "sha256": sha256(path.read_bytes()).hexdigest(),
            "bytes": path.stat().st_size,
        }
        for path in files
    }


def cases(directory):
    references = {}
    for line in (directory / "j30opt.sm").read_text(encoding="latin-1").splitlines():
        if m := fullmatch(r"\s*(\d+)\s+(\d+)\s+(\d+)\s+[0-9.]+\s*", line):
            p, i, opt = map(int, m.groups())
            references[p, i] = opt
    if len(references) != 480:
        raise ValueError("Official optimum table should contain all 480 J30 records")
    with tar_open(directory / "j30.sm.tgz", "r:gz") as archive:
        names = {
            Path(m.name).name: m
            for m in archive
            if m.isfile() and m.name.endswith(".sm")
        }
        if len(names) != 480:
            raise ValueError(
                "Official J30 archive should contain 480 single-mode instances"
            )
        # Exactly one original instance from every parameter group. Deterministic
        # index varying by group; fixed before solving.
        for p in range(1, 49):
            i = 1 + (7 * p + 4) % 10
            member = names[f"j30{p}_{i}.sm"]
            raw = archive.extractfile(member).read()
            yield (
                parse(Path(member.name).stem, raw),
                p,
                i,
                sha256(raw).hexdigest(),
                references[p, i],
            )


def evaluate(task):
    original, group, index, digest, optimal = task
    problem = physical(original)
    result = perfect_world(problem, 0, seconds=2)
    if not result["lower"] <= optimal <= result.get("upper", float("inf")):
        raise ValueError("External optimum outside matched interval")
    if result["status"] == "EXACT_OPTIMAL":
        row = tuple(t for _, t in result["starts"])
        assert verify_policy(problem, (row,), mode="robust")["value"] == optimal
    overlay_result = {"status": "UNSUPPORTED_TERMINAL_STRUCTURE"}
    if (
        sum(children == (len(original.durations),) for children in original.successors)
        >= 2
    ):
        overlay = physical(original, overlay=True)
        lower = relaxation(overlay, {"objective": "robust"}, cp_seconds=0.15)
        candidate = dispatch_policy(overlay, order="critical")
        verified = verify_policy(overlay, candidate["starts"], mode="robust")
        assert lower["value"] <= verified["value"]
        overlay_result = {
            "status": "VERIFIED_INTERVAL",
            "scope": "PSPLIB_DERIVED_CONTINGENT_OVERLAY",
            "lower": lower["value"],
            "upper": verified["value"],
            "physical": verified,
            "combined": lower["combined"],
            "reference": "NO_PUBLISHED_OVERLAY_OPTIMUM",
        }
    return [
        {
            "id": original.name,
            "group": group,
            "index": index,
            "source_sha256": digest,
            "scope": "PSPLIB_ORIGINAL_J30_SINGLE_MODE",
            "published_optimum": optimal,
            "published_status": "OFFICIAL_OPT",
            "reference": result,
            "overlay": overlay_result,
        }
    ]
