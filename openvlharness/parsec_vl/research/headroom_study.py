"""Track A runner: checkpointed headroom, bounds, admission and model-error tiers.

Usage (see docs/icaps2027/headroom_recovery/HEADROOM_REPRODUCIBILITY.md):

    parsec.py research headroom freeze RUN --protocol PROTOCOL.json
    parsec.py research headroom run RUN --tier bounds_heldout [--workers N]
    parsec.py research headroom verify RUN --tier bounds_heldout

Every tier reads a frozen analysis protocol from RUN/analysis_protocol.json.
A checkpoint is reused only when its identity (protocol, tier, manifest and
analysis-source fingerprints) matches; otherwise the run refuses to resume.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

from ..conditional_rollout import Planning, select
from .experiments import checkpoint, digest, json_bytes, run_policy, save
from .instances import decode

ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = ROOT / "outputs/parsec_vl/icaps2027-publication/final"
SOURCES = ("openvlharness/parsec_vl/research/headroom.py", "openvlharness/parsec_vl/research/admission.py",
           "openvlharness/parsec_vl/research/headroom_study.py", "openvlharness/parsec_vl/conditional_rollout.py",
           "openvlharness/parsec_vl/research/reference.py", "openvlharness/parsec_vl/research/matched_reference.py",
           "openvlharness/parsec_vl/research/experiments.py", "openvlharness/parsec_vl/research/continuation_cases.py",
           "openvlharness/parsec_vl/research/publication_cases.py")
TIERS = {
    "bounds_heldout": "heldout", "bounds_larger": "larger",
    "offline_heldout": "heldout", "offline_larger": "larger",
    "admission_development": "development", "admission_heldout": "heldout", "admission_larger": "larger",
    "model_error": "robustness",
}


def source_identity():
    return {path: digest((ROOT / path).read_bytes()) for path in SOURCES}


def environment():
    load = os.getloadavg() if hasattr(os, "getloadavg") else None
    return {"python": sys.version, "platform": platform.platform(), "cpus": os.cpu_count(),
            "affinity": len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
            "load_average": load}


def instances(population):
    raw = json.loads((ARCHIVE / population / "manifest.json").read_bytes())
    return decode(raw["instances"])


def archived(population):
    return {row["name"]: row for row in json.loads((ARCHIVE / population / "results.json").read_bytes())["results"]}


# ------------------------------------------------------------------ tier jobs


def bounds_job(args):
    from . import headroom as H

    instance, protocol, tier = args
    limits = protocol["limits"]
    larger = tier == "bounds_larger"
    world = limits["clairvoyant_world_larger" if larger else "clairvoyant_world"]
    began = perf_counter()
    analytic = H.analytic_bound(instance)
    clair, worlds = H.clairvoyant_bound(instance, world)
    shared = H.root_shared_bound(instance, limits["root_shared_world"],
                                 seconds=limits["root_shared_seconds_larger" if larger else "root_shared_seconds"])
    out = {"name": instance.name, "analytic": str(analytic), "clairvoyant": str(clair), "worlds": worlds,
           "root_shared": shared}
    if tier == "bounds_heldout":
        record = archived("heldout")[instance.name]["rows"]
        extended = limits["exact_extended"]
        for label, ref in (("adopted", H.adopted_ref(instance)), ("private", H.private_ref(instance))):
            if record[label]["status"] == "EXACT":
                out[f"{label}_extended"] = {"status": "ARCHIVED_EXACT", "objective": record[label]["objective_fraction"]}
            elif len(instance.operations) <= limits["exact_extended_max_operations"]:
                out[f"{label}_extended"] = H.exact_row(ref, extended)
            else:
                out[f"{label}_extended"] = {"status": "NOT_ATTEMPTED", "objective": None}
    out["seconds"] = perf_counter() - began
    return out


def offline_job(args):
    from . import headroom as H

    instance, protocol, tier = args
    limits = protocol["limits"]
    spec = limits["offline_larger"] if tier == "offline_larger" else limits["offline_heldout"]
    began = perf_counter()
    rows = H.offline_policies(instance, spec["evaluation"], two_step=spec["two_step"],
                              decision_seconds=spec["decision_seconds"])
    return {"name": instance.name, "rows": rows, "seconds": perf_counter() - began}


def admission_job(args):
    from . import admission as A

    instance, protocol, tier = args
    began = perf_counter()
    dataset = A.proposal_dataset(instance)
    trajectories = A.trajectories(instance)
    return {"name": instance.name, "dataset": dataset, "trajectories": trajectories["rows"],
            "seconds": perf_counter() - began}


def model_error_job(args):
    """Evaluate cheap and strong policies under each planning-model error on the true model."""
    from .continuation_cases import adaptive
    from .headroom import adopted_ref
    from .publication_cases import misestimate

    instance, protocol, tier = args
    ref = adopted_ref(instance)
    selected = Planning(**protocol["selected_policy"])
    base = replace(selected, evaluate=False)
    rows = {}
    for tag in ("correct", "mild", "moderate", "flat", "reverse", "independent", "half", "double", "short", "long", "joint"):
        nominal = None if tag == "correct" else ref.view(misestimate(instance, tag))
        model = nominal or ref

        def policy(config, model=model, nominal=nominal):
            def decide(state):
                view = state
                if nominal is not None:
                    durations = nominal.instance.scenarios[0].durations
                    view = replace(state, start=tuple(max(start, state.time - durations[i] + 1) if i in state.running
                                                      else start for i, start in enumerate(state.start)))
                return select(model, view, config).batch
            return decide

        rows[tag] = {"base": run_policy(ref, policy(base)),
                     "strong": run_policy(ref, policy(replace(selected, seconds=protocol["limits"]["model_error_seconds"],
                                                              anytime=False, gate=False))),
                     "lookahead": run_policy(ref, adaptive(ref) if nominal is None else adaptive(
                         ref, prior_weights=[s.weight for s in nominal.instance.scenarios],
                         duration_multiplier=_factor(tag)))}
    return {"name": instance.name, "rows": rows}


def _factor(tag):
    return {"half": 0.5, "double": 2, "short": 0.65, "long": 1.65, "joint": 0.65}.get(tag, 1.0)


JOBS = {"bounds": bounds_job, "offline": offline_job, "admission": admission_job, "model": model_error_job}


# ----------------------------------------------------------------- driver


def freeze(out: Path, protocol_path: Path):
    protocol = json.loads(protocol_path.read_bytes())
    path = out / "analysis_protocol.json"
    if path.exists():
        if json.loads(path.read_bytes()) != protocol:
            raise ValueError("A different analysis protocol is already frozen in this run")
    else:
        save(path, protocol)
        (out / "analysis_protocol.sha256").write_text(f"{digest(path.read_bytes())}  analysis_protocol.json\n")
        save(out / "source_identity.json", {"frozen_at": datetime.now(UTC).isoformat(), "sources": source_identity()})
        save(out / "environment.json", environment())
    return protocol


def identity(out, tier, names):
    protocol = json.loads((out / "analysis_protocol.json").read_bytes())
    payload = {"protocol": digest(json_bytes(protocol)), "tier": tier, "population": TIERS[tier],
               "archive_manifest": digest((ARCHIVE / TIERS[tier] / "manifest.json").read_bytes()),
               "names": names, "sources": source_identity()}
    return protocol, digest(json_bytes(payload)), payload


def run(out: Path, tier: str, workers: int, only=None):
    cases = instances(TIERS[tier])
    if only:
        cases = [c for c in cases if c.name in only]
    protocol, ident, payload = identity(out, tier, [c.name for c in instances(TIERS[tier])])
    path = out / tier
    meta = path / "identity.json"
    if meta.exists():
        if json.loads(meta.read_bytes())["identity"] != ident:
            raise ValueError(f"Resume mismatch in {path}; use a new run directory")
    else:
        save(meta, {"identity": ident, **payload, "environment": environment(), "argv": sys.argv,
                    "started": datetime.now(UTC).isoformat()})
    job = JOBS[tier.split("_")[0]]
    todo = [c for c in cases if not (path / "raw" / f"{c.name}.json").exists()]
    print(f"{tier}: {len(cases) - len(todo)} cached, {len(todo)} to run", flush=True)
    with ProcessPoolExecutor(workers) as pool:
        futures = {pool.submit(job, (c, protocol, tier)): c for c in todo}
        for future in as_completed(futures):
            case = futures[future]
            try:
                result = future.result()
            except Exception as error:  # preserve failures as checkpoints, then continue
                save(path / "raw" / f"{case.name}.failure.json", {"instance": case.name, "identity": ident,
                                                                     "failure": repr(error)})
                print(f"FAILED {case.name}: {error!r}", flush=True)
                continue
            checkpoint(path / "raw" / f"{case.name}.json", ident, SimpleNamespace(name=case.name), lambda _, r=result: r)
            print(f"done {case.name}", flush=True)
    finished = [c.name for c in cases if (path / "raw" / f"{c.name}.json").exists()]
    if len(finished) == len(instances(TIERS[tier])):
        rows = [json.loads((path / "raw" / f"{name}.json").read_bytes())["result"] for name in finished]
        save(path / "results.json", {"identity": ident, "tier": tier, "results": rows,
                                    "finished": datetime.now(UTC).isoformat()})
        print(f"{tier}: {len(rows)} verified workloads", flush=True)


def verify(out: Path, tier: str):
    path = out / tier
    data = json.loads((path / "results.json").read_bytes())
    meta = json.loads((path / "identity.json").read_bytes())
    if data["identity"] != meta["identity"]:
        raise ValueError("Results identity mismatch")
    names = [c.name for c in instances(TIERS[tier])]
    if [row["name"] for row in data["results"]] != names:
        raise ValueError("Coverage mismatch")
    for row in data["results"]:
        raw = json.loads((path / "raw" / f"{row['name']}.json").read_bytes())
        if raw["identity"] != data["identity"] or raw["result"] != row or raw["sha256"] != digest(json_bytes(row)):
            raise ValueError(f"Checkpoint mismatch for {row['name']}")
    return data["results"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    f = sub.add_parser("freeze")
    f.add_argument("out", type=Path)
    f.add_argument("--protocol", type=Path, required=True)
    r = sub.add_parser("run")
    r.add_argument("out", type=Path)
    r.add_argument("--tier", choices=sorted(TIERS), required=True)
    r.add_argument("--workers", type=int, default=16)
    r.add_argument("--case", action="append")
    v = sub.add_parser("verify")
    v.add_argument("out", type=Path)
    v.add_argument("--tier", choices=sorted(TIERS), required=True)
    args = parser.parse_args(argv)
    if args.action == "freeze":
        freeze(args.out, args.protocol)
        print(f"Frozen protocol in {args.out}")
    elif args.action == "run":
        run(args.out, args.tier, args.workers, args.case)
    else:
        print(f"Verified {len(verify(args.out, args.tier))} {args.tier} checkpoints")
    return 0
