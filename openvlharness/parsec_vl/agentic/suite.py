"""Experiment implementations E0-E13 on shared job / checkpoint / reuse infrastructure.

An experiment is a deterministic list of *jobs* (one per rollout configuration). The
runner prints the plan (new vs reused rollouts), then executes jobs in order, writing a
validated record after every job (atomic append + checkpoint). A job whose rollout
fingerprint matches a completed job elsewhere in the same run (for example B7 in E2 and
A0 in E3) is recorded as ``reused_from`` instead of being re-executed; reused records are
never counted as new independent executions.
"""

from __future__ import annotations

from collections import Counter

import copy
import json
import os
import subprocess
import time
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any, Callable

from . import OUTPUT_ROOT
from . import datasets as ds
from . import sampling
from .checkpoints import Checkpoint, ReuseIndex, atomic_write_json, read_json, read_jsonl
from .investigations import (FAMILIES, FAMILY_SCHEDULE, Investigation, PlanInvalid, applicability, budget_for,
                             deadline_for, generate, reference_times, to_capacity_problem)
from .policies import ABLATIONS, BASELINES, NATURAL_ONLY, PolicyConfig, policy_for
from .registry import EXPERIMENTS, Experiment, allowed
from .replay import ReplaySettings, actual_durations, realized_world, run as replay_run
from .result_schema import BLOCKED_STATUSES, COMPLETED_STATUSES, blank_record, validate_record
from .run_identity import REPO, fingerprint, git_state, source_identity, utc_now

DEFAULT_ESTIMATES = {"Visual_Grounding_Tool": 0.93, "OCR_Tool": 0.23, "Depth_Estimation_Tool": 0.34,
                     "Zoom_In_Tool": 0.064, "Camera_Trajectory_Tool": 0.34}
ESTIMATES_SOURCE = "montecarlo.PROBE_PRIORS lognormal medians (development priors; not confirmatory measurements)"
RETAINED_RUN = REPO / "outputs/parsec_vl/icaps2027-capacity/additional-phase4-20261205-r1"


# ------------------------------------------------------------------ context
@dataclass
class Context:
    run_dir: Path
    mode: str
    suite: str | None
    config: dict
    execution_mode: str | None = None         # override: LIVE | FIXED_PLAN_LIVE | TRACE_REPLAY | FIXTURE_TEST
    datasets: list | None = None
    samples_per_dataset: int | None = None
    methods: list | None = None
    variants: list | None = None
    models: list | None = None
    workers: list | None = None
    seeds: list | None = None
    max_wall_seconds: float | None = None
    per_task_timeout: float | None = None
    max_workers: int | None = None
    strict: bool = False
    include_optional: bool = False
    allow_external_search: bool = False
    resume: bool = False
    priority: str = "all"
    execute_flag: bool = False
    input_run: Path | None = None
    command: str = ""
    split: str = "test"                       # test (confirmatory populations) | development (pilots)
    estimates_profile: str | None = None      # frozen E0 duration_estimates.json (development profiling)
    b8_inventory: Path | None = None
    b8_shard: int | None = None
    duration_profile: Path | None = None
    duration_regime: str = "warm_fixed_plan"
    duration_vector: str = "nominal"
    campaign_profile: str | None = None
    deployment: str = "two_gpu_shared"        # services.yaml deployments (physical execution architecture)
    replicas: list = field(default_factory=lambda: ["A"])
    replica: str | None = None                # set inside a replica worker process
    concurrent_offline: bool = False          # run CPU-only experiments beside the physical ones
    reuse_run: Path | None = None             # explicit main-paper source for supplementary reuse
    started: float = field(default_factory=time.monotonic)
    _services: dict | None = None
    _orders: dict = field(default_factory=dict)
    _reuse: ReuseIndex | None = None
    _estimates: tuple | None = None
    estimates_meta: dict | None = None
    size_models: dict = field(default_factory=dict)

    # ---- shared lookups
    def services(self) -> dict:
        if self._services is None:
            from .live_tools import service_status

            self._services = service_status(self.config["live"]["agent_config"])
        return self._services

    def reuse(self) -> ReuseIndex:
        # Refreshed on every call (2026-12-07 correction): physical records are merged from replica
        # worker processes, so an index built once at campaign start missed every earlier physical
        # experiment and the controller could not see (or count) cross-experiment reuse.
        if self._reuse is None:
            self._reuse = ReuseIndex(self.run_dir, source=self.reuse_run)
        else:
            self._reuse.refresh()
        return self._reuse

    def wall_exhausted(self) -> bool:
        return self.max_wall_seconds is not None and time.monotonic() - self.started > self.max_wall_seconds

    def samples(self, eid: str) -> dict:
        return dict(self.config.get("samples", {}).get(eid, {}))

    def estimates(self) -> tuple[dict, str]:
        """Development duration estimates used by every scheduler and every deadline.

        Order: (1) an explicit frozen E0 profile (``--estimates-profile`` or
        ``estimates.profile`` in the configuration), recorded with its fingerprint;
        (2) an E0 profile already present in this run directory before planning (resume);
        (3) the declared priors. Plans are built before any experiment executes, so an E0
        profile produced later in the same run is never consumed by that run.
        """
        if self._estimates is None:
            est, src = dict(DEFAULT_ESTIMATES), ESTIMATES_SOURCE
            frozen = self.estimates_profile or (self.config.get("estimates") or {}).get("profile")
            candidates = [Path(frozen) if Path(frozen).is_absolute() else REPO / frozen] if frozen else [
                self.run_dir / "supplementary" / "E00_system_profile" / "duration_estimates.json",
                self.run_dir / "main" / "E00_system_profile" / "duration_estimates.json"]
            if frozen and not candidates[0].is_file():
                raise SystemExit(f"estimates profile {candidates[0]} not found")
            self.estimates_meta = {"source": "priors", "profile": None, "fingerprint": None, "tools_from_profile": []}
            for path in candidates:
                data = read_json(path)
                if not (data and data.get("estimates")):
                    continue
                from .run_identity import profile_fingerprint, profile_hardware_error

                if error := profile_hardware_error(data):
                    raise SystemExit(f"{path}: {error}")
                comp = data.get("replica_comparability") or {}
                if comp.get("comparable") is False:
                    raise SystemExit(f"estimates profile {path}: replicas disagree beyond the tolerance "
                                     f"{comp.get('tolerance_ratio')} ({comp.get('tools')}); re-profile, or profile and "
                                     "run a single-replica deployment (--deployment two_gpu_shared)")
                arch = data.get("architecture")
                if arch and arch != deployment_architecture(self):
                    raise SystemExit(f"estimates profile {path} was measured on architecture {arch}, but deployment "
                                     f"{self.deployment} is {deployment_architecture(self)}; profile this architecture")
                self.size_models = {t: r["size_model"] for t, r in data["estimates"].items()
                                    if (r.get("size_model") or {}).get("applied")}
                used = []
                for tool, row in data["estimates"].items():
                    if row.get("source") == "development_profile" and row.get("median_s"):
                        est[tool] = float(row["median_s"])
                        used.append(tool)
                fp = profile_fingerprint(data)
                rel = path.relative_to(REPO) if path.is_relative_to(REPO) else path
                src = (f"E00 development profiling ({rel}, fingerprint {fp[:12]}; median service time per tool) "
                       f"with priors for unprofiled tools {sorted(set(est) - set(used))}")
                self.estimates_meta = {"source": "frozen_profile" if frozen else "run_profile", "profile": str(rel),
                                       "fingerprint": fp, "tools_from_profile": sorted(used),
                                       "fallback_priors": sorted(set(est) - set(used)),
                                       "architecture": arch or "shared_tool_gpu_v1 (assumed: profile predates the "
                                                               "architecture field; measured on two_gpu_shared)",
                                       "size_aware_tools": sorted(self.size_models),
                                       "repetitions": data.get("repetitions"), "pilot": data.get("pilot")}
                break
            self._estimates = (est, src)
        return self._estimates

    def order(self, name: str) -> list:
        if name not in self._orders:
            self._orders[name] = sampling.frozen_order(name)
        return self._orders[name]


@dataclass
class Job:
    key: dict                                  # identity fields copied into the record
    fp: dict                                   # behaviour-determining fields (reuse fingerprint)
    run: Callable[[], dict] | None             # returns record fields; None => disposition only
    disposition: str | None = None             # status for non-executable jobs
    reason: str | None = None
    est_tool_calls: int | None = None
    est_model_calls: int | None = None

    @property
    def rollout_fingerprint(self) -> str:
        return fingerprint(self.fp)

    @property
    def rollout_key(self) -> str:
        return fingerprint({**self.key, "_fp": self.rollout_fingerprint})


def behaviour(config: PolicyConfig) -> dict:
    """Policy fields that change execution (labels and identifiers excluded)."""
    return {k: v for k, v in asdict(config).items() if k not in ("method", "variant", "label")}


def method_config(token: str) -> tuple[str, str, PolicyConfig | None]:
    """'B7' -> (B7, -, cfg); 'A4' -> (B7, A4, cfg)."""
    if token in ABLATIONS:
        return "B7", token, ABLATIONS[token][0]
    return token, "-", BASELINES.get(token)


# ------------------------------------------------------------------ populations
def conditional_population(ctx: Context, per_family: int, *, structures: list | None = None,
                           families: list | None = None) -> list[Investigation]:
    """Benchmark-grounded investigations: family x case, structure = FAMILY_SCHEDULE[case].

    Benchmark examples come from the frozen outcome-blind order; structures are declared
    templates assigned by case index (balanced, includes negative controls).
    """
    est, src = ctx.estimates()
    if ctx.config.get("plans_dir"):
        # Frozen plans written by exp02_generate_plans.py (validated separately).
        # The index names the plan files; sidecars (validation.json, ...) are never read as plans.
        pdir = Path(ctx.config["plans_dir"])
        if (pdir / "index.json").is_file():
            files = [pdir / e["file"] for e in json.loads((pdir / "index.json").read_text())["plans"]]
        else:
            files = sorted(pdir.glob("*.json"))
        docs = [json.loads(p.read_text()) for p in files]
        loaded = [Investigation.from_dict(d) for d in docs if isinstance(d, dict) and "actions" in d]
        return [i for i in loaded if not families or i.family in families]
    families = families or list(FAMILIES)
    gen = generate
    if refined(ctx):
        from .workloads import REFINED_SCHEDULE, generate_refined

        gen, structures = generate_refined, structures or list(REFINED_SCHEDULE)
    examples = sampling.family_examples(per_family, offset_units=split_offset(ctx),
                                        orders={n: ctx.order(n) for f in families for n in FAMILIES[f]
                                                if ds.registry_entry(n)["preparation_status"] == "PREPARED"})
    out = []
    for family in families:
        for case, example in enumerate(examples.get(family, [])):
            structure = (structures[case % len(structures)] if structures else FAMILY_SCHEDULE[case % len(FAMILY_SCHEDULE)])
            example = {**example, "dataset_revision": ds.revision(example["dataset"])}
            ex_est, ex_src = size_aware(ctx, est, src, example)
            out.append(gen(family, structure, case, example, ex_est, ex_src))
    return out


def refined(ctx: Context) -> bool:
    """Refined nondegenerate workload generator (workloads.py) unless a frozen plan set is given."""
    return (ctx.config.get("workloads") or {}).get("generator") == "refined_v2" and not ctx.config.get("plans_dir")


def case_order(invs: list[Investigation]) -> list[Investigation]:
    """Declared order of a refined population: case index first, then family (outcome-blind)."""
    fams = list(FAMILIES)
    return sorted(invs, key=lambda i: (int(i.investigation_id.split("-")[1]), fams.index(i.family)
                                       if i.family in fams else 99))


def contention_population(ctx: Context, n: int) -> list[Investigation]:
    """S-CONT population (E8 replay / E8L physical = its first cases), refined generator."""
    from .workloads import CONTENTION_SCHEDULE

    per_family = max(1, -(-n // len(FAMILIES)))
    return case_order(conditional_population(ctx, per_family, structures=list(CONTENTION_SCHEDULE)))[:n]


def size_aware(ctx: Context, est: dict, src: str, example: dict) -> tuple[dict, str]:
    """Per-example estimates for tools whose frozen E0 profile carries a size model (median per
    input-megapixel tercile of the development measurements). Actions on derived images (crops)
    use the same per-investigation value; the approximation is recorded in the source string."""
    if not ctx.size_models or example.get("row_position") is None:
        return est, src
    from .live_tools import example_images
    from PIL import Image

    images, _ = example_images(example["dataset"], int(example["row_position"]), artifact_dir(ctx))
    with Image.open(images["input_image_1"]) as im:
        mp = im.size[0] * im.size[1] / 1e6
    out = dict(est)
    used = {}
    for tool, m in ctx.size_models.items():
        b = 0 if mp < m["edges_megapixels"][0] else 1 if mp < m["edges_megapixels"][1] else 2
        out[tool] = float(m["medians_s"][b])
        used[tool] = b
    return out, f"{src}; size-aware for {sorted(used)} (input {mp:.2f} MP -> bins {used})"


def interleaved(invs: list[Investigation], n: int) -> list[Investigation]:
    """Prospective selection: round-robin over families by case index (outcome-blind)."""
    by: dict[str, list] = {}
    for inv in invs:
        by.setdefault(inv.family, []).append(inv)
    out, i = [], 0
    while len(out) < n and any(i < len(v) for v in by.values()):
        for fam in sorted(by):
            if i < len(by[fam]) and len(out) < n:
                out.append(by[fam][i])
        i += 1
    return out


def selection_population(ctx: Context, n: int) -> list[Investigation]:
    """Prospective subset of the conditional population (declared rule, outcome-blind).

    The k-th selected investigation is structure case ``k mod 12`` of family
    ``(k + floor(k / 12)) mod 4``: the first 12 cover all twelve declared structures (each
    family three times); each further block of 12 rotates the family, so the first 24 cover
    every structure twice with two different families and up to 48 investigations are all
    distinct. (Plain ``k mod 4`` would repeat investigation k at k + 12, since lcm(4, 12) = 12.)
    No result is consulted.
    """
    if refined(ctx):
        from .workloads import REFINED_SCHEDULE

        # Refined: case-major order; the first 32 are the physical population (cases 0-7 of every family).
        return case_order(conditional_population(ctx, len(REFINED_SCHEDULE)))[:n]
    pool = conditional_population(ctx, len(FAMILY_SCHEDULE))
    if ctx.config.get("plans_dir"):
        return pool   # a frozen plan set is itself the declared population (all plans, index order)
    index = {(inv.family, int(inv.investigation_id.split("-")[1])): inv for inv in pool}
    families = list(FAMILIES)
    cases = len(FAMILY_SCHEDULE)
    out = []
    for k in range(n):
        inv = index.get((families[(k + k // cases) % len(families)], k % cases))
        if inv is not None:
            out.append(inv)
    return out


# ------------------------------------------------------------------ conditional jobs
def settings_for(ctx: Context, inv: Investigation, *, budget_level: str | None, deadline_level: str | None,
                 capacities: dict | None = None, workers: int | None = None, **extra) -> tuple[ReplaySettings, dict]:
    res = ctx.config["resources"]
    caps = dict(capacities or res["default"])
    caps = {k: v for k, v in caps.items() if k != "note"}
    w = workers or res["workers"]
    refs = reference_times(inv, capacities=caps, workers=w, per_worker=res["per_worker_cap"],
                           seconds=ctx.config["reference"]["exact_seconds"])
    deadline = deadline_for(deadline_level, refs, ctx.config["deadlines"]["levels"]) if deadline_level else None
    budget = budget_for(budget_level, inv, ctx.config["budgets"]["levels"]) if budget_level else None
    s = ReplaySettings(capacities=caps, workers=w, per_worker_cap=res["per_worker_cap"], deadline=deadline,
                       budget_cap=budget, coordination_seconds=ctx.config["replay"]["coordination_seconds"], **extra)
    return s, {k: (str(v) if k == "T_opt" else v) for k, v in refs.items()}


def with_workers(inv: Investigation, workers: int) -> Investigation:
    """Map declared worker_k assignments onto ``workers`` agents (round-robin), same plan otherwise."""
    acts = [replace(a, worker=f"worker_{(int(a.worker.split('_')[1]) - 1) % workers + 1}") for a in inv.actions]
    out = copy.copy(inv)
    out.actions = acts
    out.extra = {**inv.extra, "worker_mapping": f"round-robin onto {workers}"}
    return out


def operating_point(ctx: Context) -> dict:
    return ctx.config.get("operating_point") or {"budget": "MODERATE", "deadline": "MODERATE"}


def answers_enabled(ctx: Context, eid: str) -> bool:
    a = ctx.config.get("answer_generation") or {}
    return bool(a.get("enabled")) and eid in (a.get("experiments") or [])


def conditional_job(ctx: Context, eid: str, inv: Investigation, token: str, *, seed: int = 0,
                    budget_level: str | None = "OP", deadline_level: str | None = "OP",
                    capacities: dict | None = None, resource_config: str = "default", workers: int | None = None,
                    perturbation: str = "R0", durations_override: Callable | None = None,
                    settings_extra: dict | None = None, world_override: int | None = None,
                    estimate_inv: Investigation | None = None, label_extra: dict | None = None,
                    fp_extra: dict | None = None, fixed_limits: dict | None = None) -> Job:
    method, variant, cfg = method_config(token)
    mode = conditional_mode(ctx, eid)
    if budget_level == "OP":
        budget_level = operating_point(ctx)["budget"]
    if deadline_level == "OP":
        deadline_level = operating_point(ctx)["deadline"]
    key = {"experiment": eid, "plan_id": inv.plan_id, "investigation_id": inv.investigation_id, "method": method,
           "variant": variant, "seed": seed, "budget_level": budget_level, "deadline_level": deadline_level,
           "resource_config": resource_config, "workers": workers or ctx.config["resources"]["workers"],
           "perturbation": perturbation, "execution_mode": mode, **(label_extra or {})}
    if cfg is None:
        return Job(key, key, None, "NOT_APPLICABLE", ABLATIONS.get(variant, (None, "not applicable"))[1])
    sched_inv = estimate_inv or inv
    # Budget identity is the *effective* cap, not the level name: two levels that resolve to the
    # same cap for this investigation are one configuration (reused, never re-executed, and
    # reported as one distinct condition; see budget_distinctness).
    cap = (fixed_limits["budget"] if fixed_limits is not None else
           budget_for(budget_level, inv, ctx.config["budgets"]["levels"]) if budget_level else None)
    fp = {"plan": inv.plan_id, "sched_plan": sched_inv.plan_id, "policy": behaviour(cfg), "seed": seed,
          "budget_cap": cap, "deadline_level": deadline_level, "capacities": capacities or "default",
          "workers": key["workers"], "perturbation": perturbation, "mode": mode,
          "settings_extra": sorted((settings_extra or {}).items(), key=str), "world": world_override,
          "levels": [ctx.config["deadlines"]["levels"]],
          "resources": ctx.config["resources"]["default"], "per_worker": ctx.config["resources"]["per_worker_cap"]}
    if mode == "FIXED_PLAN_LIVE":
        fp["architecture"] = deployment_architecture(ctx)
        if ctx.duration_profile:
            from .run_identity import file_sha256

            fp["contextual_durations"] = {"sha256": file_sha256(ctx.duration_profile), "regime": ctx.duration_regime,
                                         "estimates": "p50", "witness": "p90_empirical"}
    answer = mode == "FIXED_PLAN_LIVE" and answers_enabled(ctx, eid) and (inv.source or {}).get("dataset") is not None
    if answer:
        from .answering import prompt_identity

        fp["answer"] = {"prompt_sha256": prompt_identity(), "models": ctx.config["models"]["primary"]}
    if fixed_limits is not None:
        fp["fixed_limits"] = fixed_limits
    if fp_extra:
        fp.update(fp_extra)

    def finish(rec: dict, settings: ReplaySettings, refs: dict) -> dict:
        from .mechanism import dispatch_signature, outcome_attribution
        from .workloads import budget_anchors, strata

        evidence = rec.pop("_evidence", None)
        rec["attribution"] = outcome_attribution(inv, rec, rec.get("_timeline"), rec.get("_decisions"))
        rec["dispatch"] = {"sequence": dispatch_signature(rec.get("_decisions"))}
        try:
            st = strata(inv, refs, capacities=settings.capacities)
            rec["strata"] = {"members": st["members"], "basis": {k: st[k]["basis"] for k in st if k.startswith("S-")}}
        except (KeyError, ValueError, TypeError):
            rec["strata"] = {"members": [], "basis": "unavailable"}
        rec["budget_anchors"] = budget_anchors(inv)
        if mode != "FIXED_PLAN_LIVE":
            from .answering import REPLAY_ANSWER_POLICY

            rec["answer_policy"] = REPLAY_ANSWER_POLICY
            return rec
        if answer and rec.get("status") not in ("MISSING_DEPENDENCY", "INVALID_PLAN"):
            from .answering import answer_fields, generate_answer, score

            src = inv.source
            ans = generate_answer(src["dataset"], int(src["row_position"]), artifact_dir(ctx), evidence or [])
            sc = score(src["dataset"], int(src["row_position"]), ans.get("answer")) if ans.get("status") == "OK" else None
            rec.update(answer_fields(rec, ans, sc, planning_seconds=(inv.extra or {}).get("planning_seconds")))
        return rec

    def run() -> dict:
        if fixed_limits is None:
            settings, refs = settings_for(ctx, inv, budget_level=budget_level, deadline_level=deadline_level,
                                          capacities=capacities, workers=workers, **(settings_extra or {}))
        else:
            resources = ctx.config["resources"]
            settings = ReplaySettings(capacities=capacities or dict(resources["default"]),
                                      workers=workers or resources["workers"], per_worker_cap=resources["per_worker_cap"],
                                      budget_cap=cap, deadline=fixed_limits["deadline_s"],
                                      coordination_seconds=ctx.config["replay"]["coordination_seconds"],
                                      **(settings_extra or {}))
            refs = {"source": "verified frozen B8 operating-point inventory"}
        limits = {"budget_level": budget_level, "budget_cap": settings.budget_cap,
                  "deadline_level": deadline_level, "deadline_s": settings.deadline}
        if mode == "FIXED_PLAN_LIVE":
            return finish({**with_separation(live_conditional(ctx, inv, cfg, settings, refs), sched_inv, cfg, settings),
                           "limits": limits}, settings, refs)
        world = world_override if world_override is not None else realized_world(inv, seed)
        durations = durations_override(inv, seed) if durations_override else actual_durations(inv, seed)
        result = replay_run(sched_inv, cfg, settings, world=world, durations=durations)
        return finish({**with_separation(conditional_fields(inv, result, refs, durations_source="lognormal duration "
                                         "model (sigma 0.3) around development estimates; identical draw for every "
                                         "method"), sched_inv, cfg, settings), "limits": limits}, settings, refs)
    # one final-answer inference per physical rollout that generates an answer (2026-12-07 correction:
    # the preview used to state 0 model calls for these experiments)
    return Job(key, fp, run, est_tool_calls=len(inv.actions), est_model_calls=1 if answer else 0)


def budget_distinctness(ctx: Context, invs: list[Investigation]) -> dict:
    """Effective caps of every budget level per investigation, and the duplicates among them."""
    levels = ctx.config["budgets"]["levels"]
    rows, distinct = [], Counter()
    for inv in invs:
        caps = {lv: budget_for(lv, inv, levels) for lv in levels}
        seen: dict = {}
        dup = {}
        for lv, c in caps.items():
            if c in seen:
                dup[lv] = seen[c]
            else:
                seen[c] = lv
        distinct[len(seen)] += 1
        rows.append({"investigation_id": inv.investigation_id, "plan_id": inv.plan_id, "caps": caps,
                     "mandatory_worst": inv.mandatory_charge_worst(), "total_charge": inv.total_charge(),
                     "distinct_caps": len(seen), "duplicates": dup})
    return {"levels": list(levels), "investigations": len(rows),
            "distinct_conditions_histogram": {str(k): v for k, v in sorted(distinct.items())},
            "investigations_with_duplicates": sum(1 for r in rows if r["duplicates"]),
            "rule": "levels resolving to the same integer cap are one configuration: the first level executes, "
                    "later identical levels reuse its rollout (same fingerprint) and are not independent conditions",
            "rows": rows}


def with_separation(rec: dict, inv: Investigation, cfg: PolicyConfig, settings: ReplaySettings) -> dict:
    """Offline level-E vs level-B comparison on the reached decision states (after the rollout)."""
    mech = (rec.get("scheduling") or {}).get("mechanism")
    if mech is not None and cfg.deductions and cfg.engine_level == "E" and rec.get("_decisions"):
        from .phase4_adapter import conditioned_separation

        sep = conditioned_separation(inv, rec["_decisions"], capacities=settings.capacities,
                                     workers=settings.workers, per_worker=settings.per_worker_cap)
        mech["conditioned_separation_strengthened"] = sep["strengthened"]
        mech["conditioned_separation"] = sep
    return rec


def conditional_mode(ctx: Context, eid: str) -> str:
    if eid in LIVE_BASE or eid in PHYSICAL_FIXED:
        return "FIXED_PLAN_LIVE"
    if ctx.execution_mode in ("FIXED_PLAN_LIVE", "TRACE_REPLAY"):
        return ctx.execution_mode
    return "TRACE_REPLAY"


def live_conditional(ctx: Context, inv: Investigation, cfg: PolicyConfig, settings: ReplaySettings, refs: dict) -> dict:
    from .live_tools import LiveTools, example_images, missing_tools, run_live

    missing = missing_tools(inv, ctx.services())
    if missing:
        return {"status": "MISSING_DEPENDENCY", "failure_reason": f"unreachable tool services: {missing}"}
    if not hasattr(ctx, "_live_tools"):
        ctx._live_tools = LiveTools(ctx.config["live"]["agent_config"])
    src = inv.source or {}
    if src.get("dataset") is None:
        return {"status": "INVALID_PLAN", "failure_reason": "investigation has no benchmark images"}
    images, _ = example_images(src["dataset"], int(src["row_position"]), artifact_dir(ctx))
    calibrated = None
    pixels = {}
    instrumented = ctx.b8_inventory or ctx.config.get("record_artifact_timing")
    if ctx.duration_profile or instrumented:
        from PIL import Image

        for alias, path in images.items():
            with Image.open(path) as image:
                pixels[alias] = image.width * image.height
    if ctx.duration_profile:
        from .duration_profile import investigation_vectors, load_frozen_profile
        from .run_identity import file_sha256, job_hardware

        document = read_json(ctx.duration_profile) or {}
        profile = load_frozen_profile(document, job_hardware())
        calibrated = investigation_vectors(profile, inv, deployment=ctx.deployment, regime=ctx.duration_regime,
                                           pixels_by_alias=pixels)
        if calibrated["status"] != "EMPIRICAL":
            return {"status": "MISSING_DEPENDENCY",
                    "failure_reason": f"Duration profile lacks matched contexts for {calibrated['missing']}"}
        calibrated["provenance"] = {"sha256": file_sha256(ctx.duration_profile),
                                    "fingerprint": document["fingerprint"],
                                    "training": document["provenance"], "regime": ctx.duration_regime}
        settings = replace(settings, extra={**settings.extra, "nominal_durations_s": calibrated["nominal_s"],
                                            "witness_durations_s": calibrated["conservative_s"],
                                            "witness_model": "empirical_p90"})
    if instrumented:
        settings = replace(settings, extra={**settings.extra, "record_artifact_timing": True, "input_pixels": pixels})
    warm_up(ctx, inv, images)
    result = run_live(inv, cfg, settings, tools=ctx._live_tools, images=images,
                      per_call_timeout=ctx.per_task_timeout or ctx.config["live"]["per_call_timeout_seconds"])
    fields = conditional_fields(inv, result, refs, durations_source="measured on physical tools")
    if calibrated is not None:
        fields["timing"]["duration_profile_context"] = calibrated
        fields["timing"]["duration_profile_vector"] = {"estimates": "p50", "witness": "p90_empirical"}
    return fields


def warm_up(ctx: Context, inv: Investigation, images: dict[str, str]) -> None:
    """One excluded call per (tool, image) before the first measured rollout on that image.

    Without it the first method executed on an image pays the services' cold costs (a
    31 s first SAM3 call vs ~4 s warm was observed on 2026-12-06), which would bias every
    comparison against whichever method runs first. Warm-up calls are logged to
    ``live_warmup.jsonl`` and never enter a record, a charge or a timing.
    """
    from .services import call_tool

    done = ctx.__dict__.setdefault("_warm", set())
    from .investigations import QUADRANTS

    for a in inv.actions:
        # Bound inputs (a producer's crop or box) are not available before the rollout: the
        # tool is warmed on the input image instead.
        args = {k: (("input_image_1" if k == "image_id" else QUADRANTS["center"] if k in ("coords", "bbox") else v)
                    if isinstance(v, str) and v.startswith("$") else v) for k, v in a.arguments.items()}
        key = (a.tool, tuple(sorted(images.values())))
        if key in done:
            continue
        done.add(key)
        t0 = time.monotonic()
        try:
            r = call_tool(ctx._live_tools, a.tool, args, images)
            ok, err = r.get("ok"), r.get("error")
        except Exception as exc:  # noqa: BLE001 - a failed warm-up is logged; the rollout reports its own errors
            ok, err = False, f"{type(exc).__name__}: {exc}"[:200]
        with open(ctx.run_dir / "live_warmup.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"tool": a.tool, "arguments": args, "plan_id": inv.plan_id, "ok": ok, "error": err,
                                 "seconds": round(time.monotonic() - t0, 4), "at": utc_now()}) + "\n")


def live_order(jobs: list[Job]) -> list[Job]:
    """Physical jobs: rotate the method order per plan so no method systematically runs first
    (record identity is unchanged; the executed order is visible in the records' timestamps).

    Natural LIVE jobs are additionally ordered for balanced partial execution: complete matched
    method blocks per question, questions interleaved round-robin over datasets, method order
    rotated per question (an interruption leaves matched comparisons on every dataset)."""
    if any(j.key.get("execution_mode") == "LIVE" and j.key.get("question_id") is not None and
           j.key.get("method") not in ("profile",) for j in jobs):
        return _natural_order(jobs)
    if not any(j.key.get("execution_mode") == "FIXED_PLAN_LIVE" for j in jobs):
        return jobs
    groups: dict[str, list[Job]] = {}
    for j in jobs:
        groups.setdefault(json.dumps({k: j.key.get(k) for k in ("plan_id", "budget_level", "deadline_level",
                                                                 "resource_config", "seed")}, sort_keys=True), []).append(j)
    out = []
    for i, (_, g) in enumerate(groups.items()):
        r = i % len(g)
        out += g[r:] + g[:r]
    return out


def _natural_order(jobs: list[Job]) -> list[Job]:
    blocks: dict[tuple, list[Job]] = {}
    for j in jobs:
        blocks.setdefault((j.key.get("backbone"), j.key.get("dataset"), str(j.key.get("question_id")),
                           j.key.get("seed")), []).append(j)
    by_ds: dict[tuple, list[list[Job]]] = {}
    for (bb, dsn, _, _), b in blocks.items():
        by_ds.setdefault((bb, dsn), []).append(b)
    ordered, i = [], 0
    queues = list(by_ds.values())
    while any(i < len(q) for q in queues):
        for q in queues:
            if i < len(q):
                ordered.append(q[i])
        i += 1
    out = []
    for n, b in enumerate(ordered):
        r = n % len(b)
        out += b[r:] + b[:r]
    return out


def conditional_fields(inv: Investigation, result: dict, refs: dict, *, durations_source: str) -> dict:
    status = result["status"]
    if status == "COMPLETED" and not result.get("evidence_complete"):
        status = "PARTIAL"
    return {
        "status": status, "failure_reason": result.get("failure_reason"),
        "realized_world": result.get("realized_world"), "evidence_complete": result.get("evidence_complete"),
        "timing": {**result.get("timing", {}), "references": refs, "durations_source": durations_source},
        "cost": result.get("cost", {}), "resources": result.get("resources", {}),
        "scheduling": result.get("scheduling", {}), "deadline_met": result.get("deadline_met"),
        "budget_respected": result.get("budget_respected"),
        "joint_success": result.get("joint_success_evidence"),
        "joint_success_basis": "evidence complete AND budget respected AND deadline respected "
                               "(conditional workloads gather evidence; answer correctness is not scored here)",
        "_timeline": result.get("timeline"), "_decisions": result.get("decisions"),
        "applicability": applicability(inv)["class"], "population_category": inv.category,
        "family": inv.family, "structure": inv.structure + (f":{inv.extra['variant']}" if inv.extra.get("variant") else ""),
        "dataset": (inv.source or {}).get("dataset"), "question_id": (inv.source or {}).get("question_id"),
        "dataset_revision": (inv.source or {}).get("dataset_revision"),
        "measured_outcomes": result.get("measured_outcomes"), "legal_evidence": result.get("legal_evidence"),
        "_evidence": result.get("_evidence"),
    }


# ------------------------------------------------------------------ experiment bodies
def jobs_E02(ctx: Context) -> list[Job]:
    s = ctx.samples("E02")
    invs = conditional_population(ctx, s.get("per_family", 3), structures=s.get("structures"),
                                  families=s.get("families"))
    methods = ctx.methods or ctx.config["methods"]["E02"]
    jobs = [conditional_job(ctx, "E02", inv, m, seed=sd) for inv in invs for m in methods for sd in seeds(ctx)]
    if conditional_mode(ctx, "E02") == "FIXED_PLAN_LIVE":
        # Live-path diagnostic (researcher-authored, CPU Zoom only) on a development image: exercises the
        # physical capability path even when GPU services are down. Excluded from every comparison.
        from .live_tools import zoom_only_diagnostic

        dev = sampling.development(["VStarBench"], 1, orders={"VStarBench": ctx.order("VStarBench")})["examples"][0]
        diag = zoom_only_diagnostic()
        diag.source = {"dataset": dev["dataset"], "question_id": dev["question_id"],
                       "row_position": dev["row_position"], "dataset_revision": ds.revision(dev["dataset"]),
                       "split": "development"}
        for m in ("B3", "B7"):
            jobs.append(conditional_job(ctx, "E02", diag, m, budget_level=None, deadline_level=None,
                                        label_extra={"population_category": "human_diagnostic"}))
    return jobs


def seeds(ctx: Context) -> list[int]:
    return [int(x) for x in (ctx.seeds or ctx.config["replay"]["seeds"])]


def jobs_E03(ctx: Context) -> list[Job]:
    n = ctx.samples("E03").get("investigations", 12)
    invs = selection_population(ctx, n)
    if ctx.variants:
        variants = ctx.variants
    else:
        key = ctx.config.get("ablation_set", "principal")
        variants = list(ctx.config["ablations"]["principal"]) + (
            list(ctx.config["ablations"]["supplementary"]) if key == "supplementary" else [])
        variants += [m for m in factorial_methods(ctx) if m not in variants]
    return [conditional_job(ctx, "E03", inv, v, seed=sd) for inv in invs for v in variants for sd in seeds(ctx)]


def factorial_methods(ctx: Context) -> list[str]:
    """Deductions x reservation cells run beside the ablations (B7 is compared separately with B6DR)."""
    return list((ctx.config.get("factorial") or {}).get("methods") or [])


def jobs_E04(ctx: Context) -> list[Job]:
    invs = selection_population(ctx, ctx.samples("E04").get("investigations", 12))
    methods = ctx.methods or ctx.config["methods"]["E04"]
    fixed = ctx.config["deadlines"]["fixed_for_budget_sweep"]
    levels = ctx.config["budgets"].get("replay_levels") or list(ctx.config["budgets"]["levels"])
    levels = [lv for lv in levels if lv != "INFEASIBLE_CONTROL"]
    jobs = [conditional_job(ctx, "E04", inv, m, budget_level=b, deadline_level=fixed, seed=sd)
            for inv in invs for b in levels for m in methods for sd in seeds(ctx)]
    ctl = ctx.config["budgets"].get("infeasible_control") or {}
    if ctl.get("investigations") and "INFEASIBLE_CONTROL" in ctx.config["budgets"]["levels"]:
        # Separate, explicitly labelled infeasible-budget control population (never pooled with the
        # feasible-task denominator): worst-case mandatory charge minus one credit.
        for inv in invs[:int(ctl["investigations"])]:
            for m in methods:
                # identified by budget_level INFEASIBLE_CONTROL (population_kind stays the controlled population)
                jobs.append(conditional_job(ctx, "E04", inv, m, budget_level="INFEASIBLE_CONTROL", deadline_level=fixed))
    return jobs


def jobs_E04b(ctx: Context) -> list[Job]:
    invs = selection_population(ctx, ctx.samples("E04b").get("investigations", 12))
    methods = ctx.methods or ctx.config["methods"]["E04b"]
    fixed = ctx.config["budgets"]["fixed_for_deadline_sweep"]
    return [conditional_job(ctx, "E04b", inv, m, budget_level=fixed, deadline_level=d, seed=sd)
            for inv in invs for d in ctx.config["deadlines"]["levels"] for m in methods for sd in seeds(ctx)]


def jobs_E07(ctx: Context) -> list[Job]:
    invs = selection_population(ctx, ctx.samples("E07").get("investigations", 12))
    methods = ctx.methods or ctx.config["methods"]["E07"]
    counts = [int(w) for w in (ctx.workers or ctx.config["resources"]["worker_counts"])]
    jobs = []
    for inv in invs:
        for w in counts:
            mapped = with_workers(inv, w)
            for m in methods:
                for sd in seeds(ctx):
                    jobs.append(conditional_job(ctx, "E07", mapped, m, seed=sd, workers=w,
                                                label_extra={"base_plan_id": inv.plan_id}))
    return jobs


CONTENTION_STRUCTURES = ("resource_delayed_observation:shared_blocking", "resource_delayed_observation",
                         "shared_resource_competition", "useful_speculation", "waiting_preferable",
                         "independent_parallel")


def jobs_E08(ctx: Context) -> list[Job]:
    n = ctx.samples("E08").get("investigations", 12)
    per_family = max(1, -(-n // len(FAMILIES)))
    invs = contention_population(ctx, n) if refined(ctx) else \
        interleaved(conditional_population(ctx, per_family, structures=list(CONTENTION_STRUCTURES)), n)
    methods = ctx.methods or ctx.config["methods"]["E08"]
    configs = ctx.config.get("E08_configs") or ["C4_shared", "C4_dedicated"]
    jobs = []
    for inv in invs:
        for c in configs:
            caps = ctx.config["resources"]["contention"][c]
            for m in methods:
                for sd in seeds(ctx):
                    jobs.append(conditional_job(ctx, "E08", inv, m, seed=sd, capacities=caps, resource_config=c,
                                                deadline_level="TIGHT", budget_level="MODERATE"))
    return jobs


# ---- physical (FIXED_PLAN_LIVE) counterparts on a declared live subpopulation
LIVE_BASE = {"E02L": "E02", "E03L": "E03", "E04L": "E04", "E08L": "E08"}
PHYSICAL_FIXED = {"E01F", "E13L"}   # further fixed-plan physical experiments (frozen agent plans; repetitions)


def live_population(ctx: Context, eid: str) -> list[Investigation]:
    """Prospective live subpopulation (outcome-blind, declared in the mode configuration):
    ``same_as: E02`` reuses the E02 population (smoke: identical plans live and replay);
    ``investigations: n`` takes the first n of the prospective selection rule."""
    s = ctx.samples(eid)
    if s.get("same_as") == "E02":
        e2 = ctx.samples("E02")
        return conditional_population(ctx, e2.get("per_family", 1), structures=e2.get("structures"),
                                      families=e2.get("families"))
    n = int(s.get("investigations", 12))
    if eid == "E08L" and refined(ctx):
        return contention_population(ctx, n)
    if eid == "E08L":   # contention structures, as in E08
        return interleaved(conditional_population(ctx, max(1, -(-n // len(FAMILIES))),
                                                  structures=list(CONTENTION_STRUCTURES)), n)
    return selection_population(ctx, n)


def live_guard(ctx: Context, eid: str, inv: Investigation, job: Job) -> Job:
    """Fail fast at planning time: physical jobs need reachable tools and a frozen profile."""
    from .live_tools import missing_tools

    if job.run is None:
        return job
    missing = missing_tools(inv, ctx.services())
    if missing:
        return Job(job.key, job.fp, None, "MISSING_DEPENDENCY", f"unreachable tool services: {missing} (not started)")
    ctx.estimates()
    if (ctx.estimates_meta or {}).get("source") == "priors":
        return Job(job.key, job.fp, None, "MISSING_DEPENDENCY",
                   "FIXED_PLAN_LIVE needs a frozen E0 development profile (--estimates-profile): deadlines and "
                   "scheduler estimates from generic priors do not describe these physical tools")
    return job


def jobs_b8_physical(ctx: Context) -> list[Job]:
    from .b8_registry import load_plans, read_inventory, shard_tasks

    inventory = read_inventory(ctx.b8_inventory)
    index, plans = load_plans(Path(inventory["plans"]))
    if ctx.split != index["split"]:
        raise ValueError("B8 physical job split differs from its frozen inventory")
    if inventory["mode"] == "core" and ctx.campaign_profile == "development":
        raise ValueError("Independent inventory requires the core physical protocol")
    duration_path = str(ctx.duration_profile.resolve()) if ctx.duration_profile else None
    estimates_path = str(Path(ctx.estimates_profile).resolve()) if ctx.estimates_profile else None
    if inventory["profiles"].get("duration", {}).get("path") != duration_path:
        raise ValueError("B8 worker must use the frozen duration profile")
    if inventory["profiles"].get("estimates", {}).get("path") != estimates_path:
        raise ValueError("B8 worker must use the frozen E0 profile")
    resources = ctx.config["resources"]
    runtime = {"capacities": resources["default"], "workers": resources["workers"],
               "per_worker": resources["per_worker_cap"]}
    if runtime != inventory["resources"]:
        raise ValueError("B8 worker capacities differ from the calibrated reference")
    by_id = {plan.plan_id: plan for plan in plans}
    jobs = []
    for task in shard_tasks(inventory, ctx.b8_shard):
        inv = by_id[task["plan_id"]]
        job = conditional_job(ctx, "E02L", inv, task["method"], fixed_limits={
            "budget": task["budget"], "deadline_s": task["deadline_s"]},
            settings_extra={"extra": inventory["timing"]},
            label_extra={"b8_task": task["id"], "operating_point": task["point"]},
            fp_extra={"b8_inventory": inventory["fingerprint"], "b8_task": task["id"]})
        if task["disposition"] != "READY":
            job = Job(job.key, job.fp, None, "NOT_APPLICABLE", task["disposition"])
        else:
            job = live_guard(ctx, "E02L", inv, job)
        jobs.append(job)
    return jobs


def jobs_E02L(ctx: Context) -> list[Job]:
    if ctx.b8_inventory:
        return jobs_b8_physical(ctx)
    if ctx.config.get("record_artifact_timing") and ctx.config.get("plans_dir"):
        from .b8_registry import load_plans

        index, plans = load_plans(Path(ctx.config["plans_dir"]))
        if index.get("split") != "development" or ctx.split != "development" or len(plans) > 24:
            raise ValueError("Artifact calibration requires at most 24 frozen development plans")
        return [live_guard(ctx, "E02L", inv, conditional_job(
            ctx, "E02L", inv, method, fp_extra={"artifact_calibration": True}))
            for inv in plans for method in (ctx.methods or ["B3", "B6R"])]
    methods = ctx.methods or ctx.config["methods"].get("E02L") or ctx.config["methods"]["E02"]
    return [live_guard(ctx, "E02L", inv, conditional_job(ctx, "E02L", inv, m, seed=sd))
            for inv in live_population(ctx, "E02L") for m in methods for sd in seeds(ctx)]


def jobs_E03L(ctx: Context) -> list[Job]:
    variants = ctx.variants or (list(ctx.config["ablations"]["principal"]) +
                                [m for m in factorial_methods(ctx) if m not in ctx.config["ablations"]["principal"]])
    return [live_guard(ctx, "E03L", inv, conditional_job(ctx, "E03L", inv, v, seed=sd))
            for inv in live_population(ctx, "E03L") for v in variants for sd in seeds(ctx)]


def jobs_E04L(ctx: Context) -> list[Job]:
    methods = ctx.methods or ctx.config["methods"]["E04"]
    levels = ctx.config["budgets"].get("live_levels") or list(ctx.config["budgets"]["levels"])
    fixed = ctx.config["deadlines"]["fixed_for_budget_sweep"]
    return [live_guard(ctx, "E04L", inv, conditional_job(ctx, "E04L", inv, m, budget_level=b, deadline_level=fixed,
                                                         seed=sd))
            for inv in live_population(ctx, "E04L") for b in levels for m in methods for sd in seeds(ctx)]


def jobs_E08L(ctx: Context) -> list[Job]:
    methods = ctx.methods or ctx.config["methods"]["E08"]
    supported = ctx.config["resources"].get("physical_configs", ["C4_shared"])
    jobs = []
    for inv in live_population(ctx, "E08L"):
        for c in ctx.config.get("E08_configs") or ["C4_shared", "C4_dedicated"]:
            caps = ctx.config["resources"]["contention"][c]
            for m in methods:
                for sd in seeds(ctx):
                    job = conditional_job(ctx, "E08L", inv, m, seed=sd, capacities=caps, resource_config=c,
                                          deadline_level="TIGHT", budget_level="MODERATE")
                    if c not in supported:
                        job = Job(job.key, job.fp, None, "NOT_APPLICABLE",
                                  f"{c} needs physical capacity that is not deployed "
                                  f"({ctx.config['resources']['physical_note']})")
                    jobs.append(live_guard(ctx, "E08L", inv, job))
    return jobs


def jobs_E11(ctx: Context) -> list[Job]:
    invs = selection_population(ctx, ctx.samples("E11").get("investigations", 12))
    methods = ctx.methods or ctx.config["methods"]["E11"]
    jobs = []
    for inv in invs:
        required_all = [a.id for a in inv.actions if not a.probe and all(a.id in inv.required(w) for w in inv.worlds)]
        fail_target = (required_all or [inv.probes()[0].id if inv.probes() else inv.actions[0].id])[0]
        spec_target = next((a.id for a in inv.actions if a.speculative_ok), None)
        perturbations = {
            "R0": {}, "R1": {"durations": (1.5, 1.0)}, "R2": {"durations": (2.5, 1.0)},
            "R3": {"durations": (1.0, 2.0)}, "R4": {"settings": {"fail_first_attempt": frozenset({fail_target})}},
            # R4b: same controlled failure with a declared one-credit retry allowance (isolates recovery
            # from the budget contract, under which a charged failed attempt can exhaust a zero-slack budget).
            "R4b": {"settings": {"fail_first_attempt": frozenset({fail_target})}, "budget_offset": 1},
            "R5": {"adversarial": True},
            "R6": {"capacities": {"gpu_sam3": 1, "gpu_ocr": 1, "gpu_depth": 1, "cpu_local": 1}, "workers": 2},
            "R7": {"invalid": True}, "R8": {"budget_offset": -1},
            "R9": {"settings": {"reject_adoption": frozenset({spec_target})} if spec_target else None},
            "EST_PERTURBED": {"estimates": 0.5}, "EST_ORACLE": {"estimates": "oracle"},
        }
        for pid, p in perturbations.items():
            for m in methods:
                for sd in seeds(ctx):
                    jobs.append(robustness_job(ctx, inv, m, sd, pid, p))
    return jobs


def robustness_job(ctx: Context, inv: Investigation, token: str, seed: int, pid: str, p: dict) -> Job:
    if p.get("settings", {}) is None or ("settings" in p and p["settings"] is None):
        method, variant, _ = method_config(token)
        key = {"experiment": "E11", "plan_id": inv.plan_id, "method": method, "variant": variant, "seed": seed,
               "perturbation": pid, "execution_mode": "TRACE_REPLAY"}
        return Job(key, key, None, "NOT_APPLICABLE", "no speculative action to reject in this investigation")
    target = inv
    if p.get("invalid"):
        # R7: an incomplete plan (dangling dependency) must be rejected before any dispatch.
        bad = copy.copy(inv)
        bad.actions = [replace(inv.actions[-1], depends_on=inv.actions[-1].depends_on + ("missing_action",))
                       if i == len(inv.actions) - 1 else a for i, a in enumerate(inv.actions)]
        target = bad
    est_inv = None
    if p.get("estimates") is not None:
        est_inv = copy.copy(target)
        if p["estimates"] == "oracle":
            actual = actual_durations(inv, seed)
            est_inv.actions = [replace(a, estimate=actual[a.id]) for a in target.actions]
        else:
            est_inv.actions = [replace(a, estimate=a.estimate * p["estimates"]) for a in target.actions]
    durations = None
    if p.get("durations"):
        scale, probe_scale = p["durations"]
        durations = lambda i, s: actual_durations(i, s, scale=scale, probe_scale=probe_scale)  # noqa: E731
    budget_level = "MODERATE"
    settings_extra = dict(p.get("settings") or {})
    job = conditional_job(ctx, "E11", target, token, seed=seed, budget_level=budget_level, deadline_level="MODERATE",
                          capacities=p.get("capacities"), workers=p.get("workers"), perturbation=pid,
                          durations_override=durations, settings_extra=settings_extra,
                          world_override=(min(range(len(inv.worlds)), key=lambda i: (inv.worlds[i].weight, i))
                                          if p.get("adversarial") else None),
                          estimate_inv=est_inv, resource_config="R6" if p.get("capacities") else "default",
                          label_extra={"base_plan_id": inv.plan_id,
                                       "oracle_comparator": p.get("estimates") == "oracle"})
    if p.get("budget_offset"):
        inner = job.run

        def run_r8() -> dict:
            # R8: irreversible budget one credit below the worst-case mandatory charge (offset -1);
            # R4b: MODERATE budget plus a declared one-credit retry allowance (offset +1).
            original = ctx.config["budgets"]["levels"]
            base = original["MODERATE"] if p["budget_offset"] > 0 else {"fraction": 0.0, "offset": 0}
            ctx.config["budgets"]["levels"] = {**original, "MODERATE": {**base,
                                                                        "offset": base.get("offset", 0) + p["budget_offset"]}}
            try:
                return inner()
            finally:
                ctx.config["budgets"]["levels"] = original
        job.run = run_r8
        job.fp = {**job.fp, "budget_offset": p["budget_offset"]}
    if est_inv is not None and p["estimates"] == "oracle":
        job.key["note"] = "ORACLE comparator: scheduler receives actual durations (not a deployable policy)"
    return job


def jobs_E12(ctx: Context) -> list[Job]:
    invs = selection_population(ctx, ctx.samples("E12").get("investigations", 12))
    ext = (ctx.config.get("external") or {}).get("comparators")
    if not ext:   # provenance only (no authorization implied); comparators still run in replay
        from .config import _load

        ext = _load("external_optional")["external"]["comparators"]
    jobs = []
    adapted = {"llmcompiler_adapted": "B3", "speculative_actions_adapted": "B5"}
    for name in ("llmcompiler_adapted", "speculative_actions_adapted", "octotools", "visual_sketchpad"):
        meta = ext.get(name, {"status": "UNSUPPORTED"})
        for inv in invs:
            if name in adapted and meta.get("status") == "ADAPTED":
                job = conditional_job(ctx, "E12", inv, adapted[name], label_extra={"comparator": name})
                job.key["comparator_provenance"] = {k: meta.get(k) for k in ("paper", "repository", "implementation")}
                jobs.append(job)
            else:
                key = {"experiment": "E12", "plan_id": inv.plan_id, "method": name, "variant": "-",
                       "execution_mode": "TRACE_REPLAY", "comparator": name}
                jobs.append(Job(key, key, None, "UNSUPPORTED_MODEL" if meta.get("status") == "UNSUPPORTED"
                                else "NOT_EXECUTED",
                                f"{name}: external framework not installed/authorized; no output fabricated"))
    for inv in invs:   # PARSEC-VL reference arm on the same investigations (reused when identical)
        jobs.append(conditional_job(ctx, "E12", inv, "B7"))
    return jobs


def jobs_E13(ctx: Context) -> list[Job]:
    s = ctx.samples("E13")
    invs = selection_population(ctx, s.get("investigations", 12))
    methods = ctx.methods or ctx.config["methods"]["E13"]
    sds = [int(x) for x in (ctx.seeds or s.get("seeds", [42, 43, 44]))]
    return [conditional_job(ctx, "E13", inv, m, seed=sd) for inv in invs for m in methods for sd in sds]


# ---- natural experiments
def artifact_dir(ctx: Context) -> Path:
    """Temporary artifact namespace (materialized benchmark images), one per replica."""
    return ctx.run_dir / "_images" / ctx.replica if ctx.replica else ctx.run_dir / "_images"


def split_offset(ctx: Context) -> int:
    """Development (pilot) units start after the largest confirmatory block; never overlapping."""
    return sampling.FULL_BLOCK if ctx.split == "development" else 0


def natural_examples(ctx: Context, names: list[str], per_dataset: int) -> list[dict]:
    pop = sampling.population(names, per_dataset, offset_units=split_offset(ctx),
                              orders={n: ctx.order(n) for n in names
                                      if ds.registry_entry(n)["preparation_status"] == "PREPARED"})
    return pop["examples"] + [{"dataset": n, "question_id": None, "row_position": None, "unavailable": st}
                              for n, st in pop["unavailable"].items()]


def natural_mechanism(method: str, m: dict) -> dict | None:
    """Separate mechanism signals for natural B7 runs (from the Phase-4 plan-executor records)."""
    if method != "B7":
        return None
    recs = m.get("phase4_records") or []
    return {"declared_plans": m.get("declared_plans"),
            "adapter_invoked": bool(recs),
            "model_supported": any(r.get("status") in ("NO_CONTRADICTION", "INFEASIBLE") for r in recs),
            "necessary_acquisition_deduction": any(r.get("forced") for r in recs),
            "infeasibility_deduction": any(r.get("status") == "INFEASIBLE" for r in recs),
            "dispatch_decision_changed": any(r.get("changed") for r in recs),
            "fallback_invoked": any(r.get("status") == "UNSUPPORTED" for r in recs),
            "note": None if m.get("declared_plans") else "the agent declared no plan: B7 ran exactly as B6 (e5)"}


def natural_agent_config(ctx: Context, eid: str) -> str:
    """One agent profile per experiment, identical for every method. E10b alone uses the
    search-enabled profile (and runs only with a recorded authorization)."""
    if eid == "E10b":
        return (ctx.config.get("search") or {}).get("agent_config") or "configs/benchmarks/paper_tools_no_image_search.yaml"
    return ctx.config["live"]["agent_config"]


def natural_profile(ctx: Context) -> tuple[str, str] | None:
    """(absolute path, fingerprint) of the E0 profile the scheduler estimates come from, if any."""
    ctx.estimates()
    meta = ctx.estimates_meta or {}
    if not meta.get("profile"):
        return None
    path = Path(meta["profile"])
    return str(path if path.is_absolute() else REPO / path), meta["fingerprint"]


def natural_job(ctx: Context, eid: str, example: dict, method: str, *, backbone: str, seed: int = 0,
                plan_enabled: bool = False) -> Job:
    mode = "FIXTURE_TEST" if ctx.execution_mode == "FIXTURE_TEST" else "LIVE"
    key = {"experiment": eid, "dataset": example["dataset"], "question_id": example.get("question_id"),
           "row_position": example.get("row_position"), "method": method, "variant": "-", "backbone": backbone,
           "seed": seed, "execution_mode": mode, "group_id": example.get("group_id")}
    if plan_enabled:
        key["plan_condition"] = "PROMPT_ENABLED"   # method labels stay B3/B6/B7 (paired comparisons)
    fp = {**key, "revision": ds.revision(example["dataset"]) if example.get("row_position") is not None else None,
          "models": ctx.config["models"], "agent_config": natural_agent_config(ctx, eid)}
    if plan_enabled:
        from .natural import PLAN_ENABLED, plan_prompt_identity

        fp["plan_condition"] = {"prompt_sha256": plan_prompt_identity(), "scheduler": PLAN_ENABLED[method]}
    if mode == "LIVE":
        fp["architecture"] = deployment_architecture(ctx)
    profile = natural_profile(ctx) if method == "B7" else None
    if profile:
        fp["estimates_profile"] = profile[1]   # B7 Phase-4 executor consumes the frozen E0 medians
    if example.get("unavailable"):
        return Job(key, fp, None, "UNSUPPORTED_DATASET", f"dataset not prepared: {example['unavailable']}")
    backbones = ctx.config["models"]["backbones"]
    if backbone not in backbones or backbones[backbone].get("status") == "not_served":
        return Job(key, fp, None, "MISSING_DEPENDENCY", f"backbone {backbone} is not served locally (no download)")
    if mode == "LIVE" and backbone == ctx.config["models"]["primary"] and not ctx.services()["model"]["reachable"]:
        return Job(key, fp, None, "MISSING_DEPENDENCY",
                   f"model endpoint {ctx.services()['model']['url']} unreachable; not started by this tool")

    def run() -> dict:
        from .natural import run_one
        from .scoring import rule_score

        out_dir = ctx.run_dir / "traces" / eid / method
        rid = f"{eid}-{method}-{example['dataset']}-{example['row_position']}-s{seed}"
        try:
            m = run_one(example, method, out_dir, fixture=mode == "FIXTURE_TEST", run_id=rid,
                        agent_config=natural_agent_config(ctx, eid), estimates_profile=profile[0] if profile else None,
                        plan_enabled=plan_enabled)
        except SystemExit as exc:
            return {"status": "MODEL_ERROR", "failure_reason": f"runner exited: {exc}"[:300]}
        rec = {"status": m["status"], "final_answer": m.get("final_answer"), "trace_path": m.get("trace"),
               "timing": {"latency_s": m.get("latency_s"), "evidence_ready_s": m.get("evidence_ready_s"),
                          "drain_s": m.get("drain_s"), "queue_wait_mean_s": m.get("queue_wait_mean_s"),
                          "scheduler_seconds": m.get("scheduler_overhead_s")},
               "cost": {"tool_calls": m.get("tool_calls"), "model_requests": m.get("model_requests"),
                        "output_tokens": m.get("tokens"), "prompt_tokens": m.get("prompt_tokens"),
                        "usage_source": m.get("usage_source"), "credit_unit": "tool calls (no billed currency)"},
               "scheduling": {**(m.get("scheduler") or {}), "phase4_events": m.get("phase4_events"),
                              "declared_plans": m.get("declared_plans"), "phase4_records": m.get("phase4_records"),
                              "activated": any(r.get("changed") for r in (m.get("phase4_records") or [])),
                              "mechanism": natural_mechanism(method, m)},
               "agents": m.get("agents"), "fallback": {"active": bool(m.get("fallback")), "reason": m.get("fallback")},
               "plan_condition": m.get("plan_condition") or ("PROMPT_ENABLED" if plan_enabled else "NATURAL")}
        if mode == "FIXTURE_TEST":
            rec["correct"] = None
            rec["scoring_note"] = "fixture plumbing test: scripted agents on a synthetic scene; not scored"
            return rec
        row = ds.metadata_frame(example["dataset"]).iloc[int(example["row_position"])].to_dict()
        sc = rule_score(example["dataset"], row, rec["final_answer"])
        rec.update(correct=sc["correct"], official_score=sc["score"], scoring=sc)
        if rec["status"] == "COMPLETED" and sc["correct"] is False:
            rec["status"] = "COMPLETED_INCORRECT"
        rec["joint_success"] = None if sc["correct"] is None else bool(sc["correct"] and rec["status"] in COMPLETED_STATUSES)
        return rec
    return Job(key, fp, run, est_model_calls=None, est_tool_calls=None)


def jobs_E01(ctx: Context) -> list[Job]:
    s = ctx.samples("E01")
    names = [ds.resolve(n) for n in (ctx.datasets or s.get("datasets") or ctx.config["datasets"]["main"])]
    per = ctx.samples_per_dataset or s.get("per_dataset", 2)
    methods = ctx.methods or s.get("methods") or ctx.config["methods"]["E01"]
    exs = natural_examples(ctx, names, per)
    return [natural_job(ctx, "E01", ex, m, backbone=ctx.config["models"]["primary"]) for ex in exs for m in methods]


def jobs_E01P(ctx: Context) -> list[Job]:
    """Plan-enabled agent evaluation: B3/B6/B7 with the identical plan tool and plan-encouraging
    instruction (no answers, no tool outcomes) on the original benchmark questions."""
    s = ctx.samples("E01P")
    names = [ds.resolve(n) for n in (ctx.datasets or s.get("datasets") or ctx.config["datasets"]["main"])]
    per = ctx.samples_per_dataset or s.get("per_dataset", 2)
    methods = ctx.methods or s.get("methods") or ctx.config["methods"]["E01P"]
    bad = [m for m in methods if m not in ("B3", "B6", "B6R", "B7")]
    if bad:
        raise SystemExit(f"E01P (E1P-L) compares B3, B6, B6R and B7 under identical planning conditions; not {bad}")
    exs = natural_examples(ctx, names, per)
    jobs = []
    for ex in exs:
        for m in methods:
            job = natural_job(ctx, "E01P", ex, m if m != "B6R" else "B6", backbone=ctx.config["models"]["primary"],
                              plan_enabled=True)
            if m == "B6R":
                key = {**job.key, "method": "B6R"}
                job = Job(key, {**job.fp, "method": "B6R"}, None, "NOT_APPLICABLE",
                          "the complete live agent loop schedules plans with the harness controller (e3/e5), which has "
                          "no future-budget reservation hook; B6R is evaluated on identical frozen plans in E1P-F")
            jobs.append(job)
    return jobs


# ---- E1P-F: frozen agent-generated conditional plans (agent_plans.py), executed physically
def agent_plan_population(ctx: Context) -> tuple[list | None, dict | None, str | None]:
    d = ctx.config.get("agent_plans_dir")
    if not d:
        return None, None, ("no frozen agent-plan manifest: run agent_plans.py (E1P-F plan generation) and pass "
                            "--agent-plans <dir>")
    from .agent_plans import load

    path = Path(d) if Path(d).is_absolute() else REPO / d
    target = ctx.samples("E01F").get("target_eligible_per_family")
    invs, frozen = load(path, int(target) if target else None)
    return invs, frozen, None


def jobs_E01F(ctx: Context) -> list[Job]:
    """Identical frozen agent plan for every method; physical execution; answer from legal evidence."""
    methods = ctx.methods or ctx.config["methods"]["E01F"]
    invs, frozen, why = agent_plan_population(ctx)
    op = operating_point(ctx)
    if invs is None:
        return [Job({"experiment": "E01F", "method": m, "variant": "-", "execution_mode": "FIXED_PLAN_LIVE"},
                    {"experiment": "E01F", "method": m}, None, "MISSING_DEPENDENCY", why) for m in methods]
    split = (frozen or {}).get("summary", {}).get("split")
    if split and split != ctx.split:
        raise SystemExit(f"agent-plan manifest was generated on the {split} split but this run uses --split {ctx.split}")
    return [live_guard(ctx, "E01F", inv, conditional_job(
        ctx, "E01F", inv, m, budget_level=op["budget"], deadline_level=op["deadline"],
        label_extra={"population_category": "agent_generated"},
        fp_extra={"agent_plan_manifest": frozen["plan_manifest_fingerprint"]}))
        for inv in invs for m in methods]


# ---- E13L: repeated physical timing (nested in plan identity)
def jobs_E13L(ctx: Context) -> list[Job]:
    s = ctx.samples("E13L")
    invs = selection_population(ctx, int(s.get("investigations", 12)))
    methods = ctx.methods or ctx.config["methods"]["E13L"]
    reps = int(s.get("repetitions", 3))
    return [live_guard(ctx, "E13L", inv, conditional_job(ctx, "E13L", inv, m, label_extra={"repetition": r},
                                                         fp_extra={"repetition": r}))
            for inv in invs for r in range(reps) for m in methods]


# ---- E02F: physical-versus-replay fidelity (analysis of this run's physical controlled records)
def jobs_E02F(ctx: Context) -> list[Job]:
    source = Path(ctx.input_run) if ctx.input_run else ctx.run_dir
    key = {"experiment": "E02F", "method": "analysis", "variant": "-", "execution_mode": "TRACE_ANALYSIS",
           "input_run": str(source)}
    return [Job(key, {**key, "nonce": utc_now()}, lambda: fidelity_analysis(ctx, source))]


def fidelity_analysis(ctx: Context, source: Path) -> dict:
    from .fidelity import metrics, replay_pair

    rows = []
    for eid in ("E02L", "E04L"):
        for path in source.glob(f"*/{EXPERIMENTS[eid].directory}/raw_results.jsonl"):
            rows += [r for r in read_jsonl(path) if r.get("execution_mode") == "FIXED_PLAN_LIVE"
                     and r.get("status") not in BLOCKED_STATUSES and not r.get("reused_from") and r.get("trace_path")]
    if not rows:
        return {"status": "MISSING_DEPENDENCY", "failure_reason": f"no executed E02L/E04L physical records under {source}"}
    invs = {i.plan_id: i for e in ("E02L", "E04L") for i in live_population(ctx, e)}
    pairs, skipped = [], Counter()
    for r in rows:
        inv = invs.get(r.get("plan_id"))
        if inv is None:
            skipped["plan_not_in_declared_population"] += 1
            continue
        _, _, cfg = method_config(r["variant"] if r.get("variant") not in (None, "-") else r["method"])
        settings, _ = settings_for(ctx, inv, budget_level=r.get("budget_level"), deadline_level=r.get("deadline_level"))
        trace = read_json(source / r["trace_path"]) or {}
        rp = replay_pair(inv, cfg, settings, r, trace.get("timeline") or [])
        pairs.append({"plan_id": r["plan_id"], "method": r["method"] if r.get("variant") in (None, "-") else r["variant"],
                      "config": (r["plan_id"], r.get("budget_level"), r.get("deadline_level"), r.get("resource_config")),
                      "physical": {"evidence_ready_s": (r.get("timing") or {}).get("evidence_ready_s"),
                                   "joint_success": r.get("joint_success"), "status": r.get("status")},
                      "replay": rp})
    out_dir = experiment_dir(ctx, EXPERIMENTS["E02F"])
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "fidelity_pairs.jsonl", "w", encoding="utf-8") as fh:
        for p_ in pairs:
            fh.write(json.dumps(_jsonable(p_)) + "\n")
    return {"status": "COMPLETED", "fidelity": metrics(pairs), "skipped": dict(skipped),
            "analysis": {"physical_records": len(rows), "pairs": len(pairs),
                         "prospective": "frozen development estimates + declared outcome distribution",
                         "retrospective": "measured durations + observed outcome (diagnostic, not prospective)"}}


def jobs_E09(ctx: Context) -> list[Job]:
    s = ctx.samples("E09")
    names = [ds.resolve(n) for n in (ctx.datasets or ctx.config["datasets"]["main"])]
    exs = natural_examples(ctx, names, ctx.samples_per_dataset or s.get("per_dataset", 2))
    models = ctx.models or list(ctx.config["models"]["backbones"])
    methods = ctx.methods or ctx.config["methods"]["E09"]
    return [natural_job(ctx, "E09", ex, m, backbone=b) for b in models for ex in exs for m in methods]


def jobs_E10(ctx: Context) -> list[Job]:
    s = ctx.samples("E10")
    names = [ds.resolve(n) for n in (ctx.datasets or s.get("datasets") or ctx.config["datasets"]["supplementary"])]
    exs = natural_examples(ctx, names, ctx.samples_per_dataset or s.get("per_dataset", 2))
    methods = ctx.methods or ctx.config["methods"]["E10"]
    return [natural_job(ctx, "E10", ex, m, backbone=ctx.config["models"]["primary"]) for ex in exs for m in methods]


def search_authorized(ctx: Context) -> tuple[bool, str]:
    if not (ctx.include_optional and ctx.allow_external_search):
        return False, "requires --include-optional and --allow-external-search"
    path = REPO / ctx.config.get("search", {}).get("authorization_file", "missing")
    auth = read_json(path)
    if not auth or not auth.get("authorized"):
        return False, f"no recorded authorization at {path}"
    return True, "authorized"


def jobs_E10b(ctx: Context) -> list[Job]:
    s = ctx.samples("E10b")
    names = [ds.resolve(n) for n in (ctx.datasets or ctx.config["datasets"]["search"])]
    exs = natural_examples(ctx, names, ctx.samples_per_dataset or s.get("per_dataset", 2))
    ok, why = search_authorized(ctx)
    jobs = []
    for ex in exs:
        for m in ctx.methods or ctx.config["methods"]["E10"]:
            job = natural_job(ctx, "E10b", ex, m, backbone=ctx.config["models"]["primary"])
            if not ok and job.run is not None:
                job = Job(job.key, job.fp, None, "AUTHORIZATION_REQUIRED", f"external search: {why}")
            jobs.append(job)
    return jobs


def jobs_E13b(ctx: Context) -> list[Job]:
    """Full-dataset expansion: never automatic. Executable only from exp13b_full_dataset.py
    with an explicit ``--execute``; otherwise every job is planned as NOT_EXECUTED."""
    names = [ds.resolve(n) for n in (ctx.datasets or ctx.config["datasets"]["compact_full_expansion"])]
    jobs = []
    for name in names:
        n = len(ctx.order(name)) if ds.registry_entry(name)["preparation_status"] == "PREPARED" else 0
        for ex in natural_examples(ctx, [name], n or 1):
            for m in ctx.methods or ["B1", "B3", "B7"]:
                job = natural_job(ctx, "E13b", ex, m, backbone=ctx.config["models"]["primary"])
                if job.run is not None and not (ctx.execute_flag and ctx.suite is None):
                    job = Job(job.key, job.fp, None, "NOT_EXECUTED",
                              "full-dataset expansion runs only via exp13b_full_dataset.py --execute")
                jobs.append(job)
    return jobs


# ---- E0 system profile
def jobs_E00(ctx: Context) -> list[Job]:
    from .live_tools import LIVE_TOOLS

    # Repetitions per tool: --samples-per-dataset overrides the mode's live_per_tool (smoke 1).
    per_tool = ctx.samples_per_dataset or ctx.samples("E00").get("live_per_tool") or None
    reps = ctx.config["tools"]["profiling_repetitions"]
    most = max([per_tool or 0] + [int(v) for v in reps.values()])
    # One distinct development image per repetition where available (sizes vary: depth and
    # camera latency depend on the input dimensions), alternating the two datasets.
    dev = sampling.development(["VStarBench", "CountQA"], per_dataset=max(2, -(-most // 2)),
                               orders={n: ctx.order(n) for n in ("VStarBench", "CountQA")})["examples"]
    # Camera trajectory needs >= 2 images of one scene: multi-image development examples.
    multi = sampling.development(["MMSIBench_wo_circular"], per_dataset=max(2, most),
                                 orders={"MMSIBench_wo_circular": ctx.order("MMSIBench_wo_circular")})["examples"]
    # Replicated deployment: every replica is profiled completely (comparability check, §23).
    profiled = ctx.replicas if len(ctx.replicas) > 1 else [None]
    jobs = []
    for replica in profiled:
        for tool in LIVE_TOOLS:
            n = per_tool if per_tool is not None else reps.get(tool, 30)
            pool = multi if tool == "Camera_Trajectory_Tool" else dev
            for i in range(n):
                ex = pool[i % len(pool)]
                key = {"experiment": "E00", "tool": tool, "repetition": i, "dataset": ex["dataset"],
                       "question_id": ex["question_id"], "method": "profile", "variant": "-",
                       "execution_mode": "FIXTURE_TEST" if ctx.execution_mode == "FIXTURE_TEST" else "LIVE",
                       **({"replica": replica} if replica else {})}
                if key["execution_mode"] == "LIVE" and not ctx.services()["tools"][tool]["reachable"]:
                    jobs.append(Job(key, key, None, "MISSING_DEPENDENCY",
                                    f"{tool} backend {ctx.services()['tools'][tool]['backend']} unreachable (not started)"))
                    continue
                # Deterministic identity (resume and replica workers re-plan the same keys); each
                # (tool, repetition, replica) is a distinct physical measurement.
                jobs.append(Job(key, {**key, "architecture": deployment_architecture(ctx)},
                                _profile_call(ctx, tool, ex, i), est_tool_calls=1))
    return jobs


def _profile_call(ctx: Context, tool: str, ex: dict, i: int) -> Callable[[], dict]:
    def run() -> dict:
        from openvlharness.contracts import VirtualCall

        from .investigations import QUADRANTS
        from .live_tools import LiveTools, example_images, satisfied

        if ctx.execution_mode == "FIXTURE_TEST":
            return {"status": "COMPLETED", "timing": {"service_s": 0.0}, "scheduling": {},
                    "profile_note": "fixture: interface only, no physical call"}
        if not hasattr(ctx, "_live_tools"):
            ctx._live_tools = LiveTools(ctx.config["live"]["agent_config"])
        images, meta = example_images(ex["dataset"], int(ex["row_position"]), artifact_dir(ctx))
        memory = ctx._live_tools.new_memory(images)
        args = {"Visual_Grounding_Tool": {"image_id": "input_image_1", "query": "object"},
                "Zoom_In_Tool": {"image_id": "input_image_1", "coords": QUADRANTS["center"]},
                "Camera_Trajectory_Tool": {"image_ids": sorted(images)[:2]}}.get(tool, {"image_id": "input_image_1"})
        from PIL import Image

        with Image.open(images["input_image_1"]) as im:
            dims = list(im.size)
        cap = ctx._live_tools.capabilities[tool]
        call = VirtualCall(f"profile-{tool}-{i}", tool, args)
        queued = time.monotonic()
        prepared = cap.prepare(call, memory)
        start = time.monotonic()
        payload = cap.run_backend(call, memory, prepared) if hasattr(prepared, "args") else prepared
        end = time.monotonic()
        result = cap.finish(call, payload, memory, prepared) if isinstance(payload, dict) else payload
        size = Path(images["input_image_1"]).stat().st_size
        ok = satisfied({"Visual_Grounding_Tool": "detections", "OCR_Tool": "text",
                        "Camera_Trajectory_Tool": None}.get(tool, "image"), result)
        gpu_mem = None
        try:   # read-only occupancy of the GPU hosting this tool's service (services.yaml)
            from .services import gpus as gpu_snapshot, load as load_services

            svc = {"Visual_Grounding_Tool": "sam3", "OCR_Tool": "ocr", "Depth_Estimation_Tool": "depth",
                   "Camera_Trajectory_Tool": "depth"}.get(tool)
            if svc:
                cfgs = load_services()
                rep = ctx.replica or ctx.replicas[0]
                name = next((n for n in cfgs.get("replicas", {}).get(rep, {}).get("services", [])
                             if cfgs["services"][n].get("launcher", n) == svc), svc)
                g = int(str(cfgs["services"][name]["gpus"]).split(",")[0])
                gpu_mem = {"gpu": g, "replica": rep, "used_mib_after_call": gpu_snapshot().get(g, {}).get("used_mib")}
        except Exception:  # noqa: BLE001 - resource snapshot is best effort, never a failure
            gpu_mem = None
        return {"status": "COMPLETED" if result.ok else "TOOL_ERROR",
                "failure_reason": None if result.ok else str(result.error)[:300],
                "timing": {"queue_entry_s": 0.0, "queue_s": round(start - queued, 6), "start_s": round(start - queued, 6),
                           "service_s": round(end - start, 6), "completion_s": round(end - queued, 6), "warm": i > 0,
                           "queueing_note": "sequential profiling: no competing request; queue_s is client-side "
                                            "preparation (image encoding)"},
                "resources": {"pool": ctx.config["tools"]["pools"].get(tool), "gpu_memory": gpu_mem},
                "cost": {"committed_credits": 1, "calls": 1, "credit_unit": "local tool credit (not billed currency)"},
                "profile": {"input_bytes": size, "input_dimensions": dims, "images": len(images),
                            "expect_satisfied": ok, "image_identity": meta.get("prompt_sha256"),
                            "split": "development", "error": None if result.ok else str(result.error)[:200]}}
    return run


# ---- E5 retained evidence and E5b exact references
def jobs_E05(ctx: Context) -> list[Job]:
    freeze = RETAINED_RUN / "FINAL_NUMBERS_FREEZE.json"
    key = {"experiment": "E05", "method": "retained", "variant": "-", "execution_mode": "RETAINED_EVIDENCE"}
    if not freeze.is_file():
        return [Job(key, key, None, "MISSING_DEPENDENCY", f"retained evidence not found at {freeze}")]
    items = ["aggregate", "phase3_pipeline_on_phase4_run", "smt_strict", "psplib_summary", "historical", "checks",
             "symbolic", "corruption", "confirmatory_comparison"]

    def make(item):
        def run() -> dict:
            data = read_json(freeze)
            from .run_identity import file_sha256

            value = data.get(item)
            return {"status": "COMPLETED" if value is not None else "MISSING_DEPENDENCY",
                    "retained": {"item": item, "value": value, "source": str(freeze.relative_to(REPO)),
                                 "source_sha256": file_sha256(freeze)},
                    "certificate_path": str((RETAINED_RUN / "FINAL_CLAIMS.json").relative_to(REPO))}
        return run
    from .run_identity import file_sha256
    digest = file_sha256(freeze)
    return [Job({**key, "item": it}, {**key, "item": it, "sha": digest}, make(it)) for it in items]


REFERENCE_SCOPE_VERSION = 3   # 2026-12-07: agent-generated plans, perfect-information reference, budget scope;
                              # v3: exact values claimed only inside the supported scope (model optimum otherwise)


def jobs_E05b(ctx: Context) -> list[Job]:
    """Exact references on two separate populations (never pooled in one aggregate):

    * ``controlled_benchmark_grounded`` — the declared controlled physical population;
    * ``agent_generated`` — every eligible frozen E1P-F plan of the run's manifest (2026-12-07
      correction: these plans were absent, leaving no link between the principal agentic
      experiment and the mathematical reference). Plans of other dispositions are listed in the
      E05b eligibility inventory with their reason.
    """
    n = ctx.samples("E05b").get("investigations", 12)
    invs = selection_population(ctx, n)
    methods = ctx.methods or ctx.config["methods"]["E05b"]
    jobs = []
    for inv in invs:
        key = {"experiment": "E05b", "plan_id": inv.plan_id, "investigation_id": inv.investigation_id,
               "method": "reference", "variant": "-", "execution_mode": "EXACT_REFERENCE"}
        fp = {**key, "methods": methods, "reference": ctx.config["reference"], "scope_version": REFERENCE_SCOPE_VERSION,
              "resources": ctx.config["resources"]["default"], "levels": ctx.config["deadlines"]["levels"]}
        jobs.append(Job(key, fp, _reference_run(ctx, inv, methods)))
    agent, frozen, _ = agent_plan_population(ctx)
    for inv in agent or []:
        key = {"experiment": "E05b", "plan_id": inv.plan_id, "investigation_id": inv.investigation_id,
               "method": "reference", "variant": "-", "execution_mode": "EXACT_REFERENCE",
               "population_category": "agent_generated", "reference_population": "agent_generated"}
        fp = {**key, "methods": methods, "reference": ctx.config["reference"], "scope_version": REFERENCE_SCOPE_VERSION,
              "agent_plan_manifest": (frozen or {}).get("plan_manifest_fingerprint"),
              "resources": ctx.config["resources"]["default"], "levels": ctx.config["deadlines"]["levels"]}
        jobs.append(Job(key, fp, _reference_run(ctx, inv, methods)))
    return jobs


def agent_plan_reference_inventory(ctx: Context) -> list[dict]:
    """Every E1P-F candidate with its eligibility and whether E05b evaluates it (and why not)."""
    d = ctx.config.get("agent_plans_dir")
    if not d:
        return []
    path = Path(d) if Path(d).is_absolute() else REPO / d
    inv = read_json(path / "inventory.json") or {}
    agent, _, _ = agent_plan_population(ctx)
    evaluated = {(i.extra or {}).get("candidate_id") or i.investigation_id for i in agent or []}
    out = []
    for c in inv.get("candidates") or []:
        cid = c.get("candidate_id")
        ok = cid in evaluated or any(cid in e for e in evaluated)
        out.append({"candidate_id": cid, "dataset": c.get("dataset"), "question_id": c.get("question_id"),
                    "disposition": c.get("disposition"), "evaluated_by_E05b": ok,
                    "reason": None if ok else (f"plan not eligible ({c.get('disposition')}): no frozen scheduling "
                                                "model was admitted for execution" if c.get("disposition") != "ELIGIBLE"
                                                else "eligible but beyond the frozen per-family target")})
    return out


def _reference_run(ctx: Context, inv: Investigation, methods: list[str]) -> Callable[[], dict]:
    def run() -> dict:
        from fractions import Fraction

        from .reference import best_lower, exact_optimum, fraction_text, lower_bound, policy_objective

        app = applicability(inv)
        res = ctx.config["resources"]
        caps = res["default"]
        agent = inv.category == "agent_generated"
        # Agent plans are APPROXIMATE_MODEL_ONLY with respect to the *physical agent environment* (declared
        # prior outcomes); their declared scheduling model is still an exact-reference target when it
        # converts without model errors. The scope is stated on every record.
        supported = app["class"] in ("EXACT_MODEL_SUPPORTED", "FINITE_CAPACITY_NECESSARY_BOUNDS_SUPPORTED") or \
            (agent and app["class"] == "APPROXIMATE_MODEL_ONLY")
        if not supported:
            return {"status": "UNSUPPORTED_THEORETICAL_SCOPE", "failure_reason": "; ".join(app.get("reasons") or []),
                    "reference": {"applicability": app, "population": inv.category,
                                  "unsupported_assumptions": app.get("reasons")},
                    "family": inv.family, "dataset": (inv.source or {}).get("dataset"),
                    "question_id": (inv.source or {}).get("question_id")}
        problem = to_capacity_problem(inv, capacities=caps, workers=res["workers"], per_worker=res["per_worker_cap"])
        began = time.perf_counter()
        exact = exact_optimum(problem, {"objective": "robust"}, seconds=ctx.config["reference"]["exact_seconds"],
                              max_states=ctx.config["reference"]["exact_max_states"],
                              actions=ctx.config["reference"]["actions"])
        exact_s = time.perf_counter() - began
        lb = lower_bound(problem, mode="robust", seconds=0.5)
        lb_value = best_lower(lb.get("raw")) if lb.get("status") == "OK" else None
        settings = ReplaySettings(capacities=caps, workers=res["workers"], per_worker_cap=res["per_worker_cap"])
        # Policies are replayed on the *same* millisecond-grid durations as the exact model.
        from .investigations import _q

        inv_q = copy.copy(inv)
        inv_q.actions = [replace(a, estimate=float(_q(a.estimate))) for a in inv.actions]
        policies = {}
        for m in methods:
            cfg = BASELINES[m]
            obj = policy_objective(inv_q, cfg, settings, objective="robust")
            policies[m] = {"status": obj["status"], "value": fraction_text(obj["value"]),
                           "value_s": None if obj["value"] is None else float(obj["value"])}
        opt = exact.get("value") if exact.get("status") == "OPTIMAL" else None
        opt_q = None if opt is None else Fraction(opt)
        checks = {}
        if opt_q is not None:
            for m, p in policies.items():
                if p["value"] is not None:
                    v = Fraction(p["value"])
                    checks[f"{m}_ge_opt"] = bool(v >= opt_q - Fraction(1, 1_000_000))   # µs replay rounding
            if lb_value is not None:
                checks["lb_le_opt"] = bool(lb_value <= opt_q)
        from .workloads import budget_anchors, clairvoyant_time

        clair = clairvoyant_time(inv_q, capacities=caps, workers=res["workers"], per_worker=res["per_worker_cap"],
                                 seconds=min(10.0, ctx.config["reference"]["exact_seconds"]))
        clair_q = None if clair.get("value") is None else Fraction(clair["value"]).limit_denominator(10**6)
        if clair_q is not None and opt_q is not None:
            checks["clairvoyant_le_opt"] = bool(clair_q <= opt_q + Fraction(1, 1_000_000))
        if clair_q is not None and lb_value is not None:
            checks["lb_vs_clairvoyant_reported"] = True
        status = "COMPLETED" if exact.get("status") == "OPTIMAL" else "PARTIAL"
        units = "seconds on a millisecond grid (model objective: robust worst-world evidence time under estimates)"
        ba = budget_anchors(inv)
        scope = ("declared agent-plan scheduling model: the outcome set and its weights are declared priors "
                 "(p_ok), not observed counterfactuals; the robust objective depends only on the declared world set. "
                 "OPTIMAL is exact for this declared model, not for the physical agent environment"
                 if agent else "declared controlled benchmark-grounded scheduling model")
        in_scope = app["class"] in ("EXACT_MODEL_SUPPORTED", "FINITE_CAPACITY_NECESSARY_BOUNDS_SUPPORTED")
        reference = {
            "population": inv.category, "scope": scope, "applicability": app,
            "unsupported_assumptions": [r for r in app.get("reasons") or []],
            "objective": "robust", "units": units,
            "contingent_nonanticipative_optimum": {"status": exact.get("status"), "value": fraction_text(opt_q),
                                                   "seconds": exact_s, "actions": exact.get("actions"),
                                                   "scope": exact.get("scope"), "exact": exact.get("exact")},
            "perfect_information_reference": {"status": clair.get("status"), "value": fraction_text(clair_q),
                                              "definition": "max over declared worlds of the exact optimum when the "
                                                            "world is known in advance (clairvoyant; a lower "
                                                            "reference, not achievable online)"},
            "certified_lower_bound": {"status": lb.get("status"), "value": fraction_text(lb_value),
                                      "definition": "relaxation lower bound (capacity_bounds.lower_bounds): a "
                                                    "valid lower endpoint, never an optimum"},
            "budget": {"necessary_worst_case_mandatory": ba.get("mandatory_worst"),
                       "sufficient_union": ba.get("union"),
                       "note": "the mandatory charge is necessary for the worst declared outcome; the union charge is "
                               "sufficient for any policy; neither is a proven minimum sufficient budget under a deadline"},
            # A certified exact value is claimed only inside the supported scope; for APPROXIMATE_MODEL_ONLY
            # plans the optimum is optimal for the approximate declared model only (model_optimum_*).
            "exact_status": exact.get("status") if in_scope else None,
            "exact_value": fraction_text(opt_q) if in_scope else None,
            "model_optimum_status": (exact.get("status") if in_scope else
                                     f"{exact.get('status')}_FOR_APPROXIMATE_MODEL_ONLY"),
            "model_optimum_value": fraction_text(opt_q),
            "exact_seconds": exact_s, "lower_bound": fraction_text(lb_value),
            "lower_bound_status": lb.get("status"), "policies": policies, "checks": checks,
            "gap_B7_ms": None if opt_q is None or not in_scope or policies.get("B7", {}).get("value") is None
            else fraction_text(Fraction(policies["B7"]["value"]) - opt_q),
            "model_gap_B7_ms": None if opt_q is None or policies.get("B7", {}).get("value") is None
            else fraction_text(Fraction(policies["B7"]["value"]) - opt_q),
            "verifier": "capacity_flexible.optimum (exhaustive event-policy search, actions=auto)",
            "verification_mechanism": ("the optimal start table is replayed by the independent original verifier "
                                       "causal_capacity.verify_policy and the replayed value must equal the claimed "
                                       "optimum (assertion); no standalone certificate file is produced — the stored "
                                       "per-plan artifact contains the start table for re-verification"),
            "certificate_available": False}
        art = experiment_dir(ctx, EXPERIMENTS["E05b"]) / "references" / f"{inv.plan_id}.json"
        try:
            art.parent.mkdir(parents=True, exist_ok=True)
            atomic_write_json(art, _jsonable({"plan_id": inv.plan_id, "investigation_id": inv.investigation_id,
                                              "population": inv.category, "reference": reference,
                                              "optimal_start_table": exact.get("starts"),
                                              "plan_fingerprint": fingerprint([(a.id, a.tool, a.charge, a.pool,
                                                                                a.estimate, sorted(a.depends_on))
                                                                               for a in inv.actions])}))
            reference["artifact"] = str(art.relative_to(ctx.run_dir))
        except (OSError, ValueError):
            reference["artifact"] = None
        return {"status": status,
                "failure_reason": None if status == "COMPLETED" else f"exact reference: {exact.get('status')} {exact.get('reason','')}",
                "reference": reference,
                "timing": {"reference_seconds": exact_s}, "family": inv.family, "structure": inv.structure,
                "population_category": inv.category,
                "dataset": (inv.source or {}).get("dataset"), "question_id": (inv.source or {}).get("question_id")}
    return run


# ---- E6 behaviour analysis (records of E1/E2 of an input run)
def jobs_E06(ctx: Context) -> list[Job]:
    source = Path(ctx.input_run) if ctx.input_run else ctx.run_dir
    key = {"experiment": "E06", "method": "analysis", "variant": "-", "execution_mode": "TRACE_ANALYSIS",
           "input_run": str(source)}
    return [Job(key, {**key, "nonce": utc_now()}, lambda: behaviour_analysis(source, ctx))]


# E06 populations (2026-12-07 correction: E06 analysed only E01 and E02 records; it now covers every
# natural, frozen-plan, physical and replay population of the run and runs after all of them).
E06_POPULATIONS = ("E01", "E01P", "E01F", "E02L", "E03L", "E04L", "E08L", "E13L", "E02", "E03", "E04", "E08")


def behaviour_analysis(source: Path, ctx: Context | None = None) -> dict:
    from .applicability_analysis import comprehensive

    base = _legacy_behaviour(source)
    comp = comprehensive(source, E06_POPULATIONS, ctx)
    if base.get("status") == "COMPLETED" or comp["coverage"]["experiments_found"]:
        base["status"] = "COMPLETED"
        base["failure_reason"] = None
    base.setdefault("analysis", {})["comprehensive"] = comp
    return base


def _legacy_behaviour(source: Path) -> dict:
    rows = []
    for path in sorted(source.glob("*/E0[12]_*/raw_results.jsonl")):
        rows += [r for r in read_jsonl(path) if "_corrupt_line" not in r]
    natural = [r for r in rows if r.get("experiment") == "E01" and r["status"] in COMPLETED_STATUSES]
    cond = [r for r in rows if r.get("experiment") == "E02" and r["status"] in COMPLETED_STATUSES]
    strata = {"no_tool": 0, "single_tool": 0, "multi_tool": 0}
    for r in natural:
        calls = (r.get("cost") or {}).get("tool_calls") or 0
        strata["no_tool" if calls == 0 else "single_tool" if calls == 1 else "multi_tool"] += 1
    cond_strata = {"conditional_action": 0, "resource_contention": 0, "budget_constrained": 0, "parallel_ready": 0,
                   "unsupported_mathematical": 0}
    spec = adopted = unused = interventions = b7_count = 0
    obs_delay = []
    for r in cond:
        s = r.get("structure", "")
        if r.get("applicability") == "UNSUPPORTED_MATHEMATICAL_SCOPE":
            cond_strata["unsupported_mathematical"] += 1
        if "competition" in s or "resource_delayed" in s:
            cond_strata["resource_contention"] += 1
        if "budget" in s:
            cond_strata["budget_constrained"] += 1
        if "independent" in s:
            cond_strata["parallel_ready"] += 1
        if s not in ("independent_parallel", "no_improvement_possible"):
            cond_strata["conditional_action"] += 1
        c = r.get("cost") or {}
        spec += c.get("speculative_calls") or 0
        adopted += c.get("adopted_speculative") or 0
        unused += c.get("unused_speculative") or 0
        if r.get("method") == "B7":
            b7_count += 1
            interventions += bool((r.get("scheduling") or {}).get("activated"))
        for _, (st, fin) in ((r.get("timing") or {}).get("observation_times") or {}).items():
            obs_delay.append(st)
    from .metrics import describe

    return {"status": "COMPLETED" if rows else "MISSING_DEPENDENCY",
            "failure_reason": None if rows else f"no E01/E02 records under {source}",
            "analysis": {"records": len(rows), "natural_completed": len(natural), "conditional_completed": len(cond),
                         "natural_strata": strata, "conditional_strata": cond_strata,
                         "tools_per_question": describe((r.get("cost") or {}).get("tool_calls") for r in natural),
                         "speculative_calls": spec, "adopted_speculative": adopted,
                         "unused_speculative": unused,
                         "unused_note": "unused speculative outputs are not proof of unnecessary work",
                         "scheduler_intervention_rate": (interventions / b7_count) if b7_count else None,
                         "scheduler_intervention_denominator": b7_count,
                         "observation_start_s": describe(obs_delay),
                         "strata_definitions": STRATA_DEFINITIONS}}


STRATA_DEFINITIONS = {
    "no_tool": "natural run with zero physical tool calls",
    "single_tool": "natural run with exactly one physical tool call",
    "multi_tool": "natural run with two or more physical tool calls",
    "parallel_ready": "declared plan has >=2 mandatory actions with no mutual dependency (independent_parallel)",
    "conditional_action": "declared plan contains a guarded action (any structure except independent/no-improvement)",
    "resource_contention": "observation competes for a capacity-one service (competition / resource-delayed)",
    "budget_constrained": "binding_budget structure (TIGHT budget removes some speculation)",
    "unsupported_mathematical": "applicability class UNSUPPORTED_MATHEMATICAL_SCOPE",
}

JOBS: dict[str, Callable[[Context], list[Job]]] = {
    "E02L": jobs_E02L, "E03L": jobs_E03L, "E04L": jobs_E04L, "E08L": jobs_E08L,
    "E00": jobs_E00, "E01": jobs_E01, "E01P": jobs_E01P, "E02": jobs_E02, "E03": jobs_E03, "E04": jobs_E04, "E04b": jobs_E04b,
    "E05": jobs_E05, "E05b": jobs_E05b, "E06": jobs_E06, "E07": jobs_E07, "E08": jobs_E08, "E09": jobs_E09,
    "E10": jobs_E10, "E10b": jobs_E10b, "E11": jobs_E11, "E12": jobs_E12, "E13": jobs_E13, "E13b": jobs_E13b,
    "E01F": jobs_E01F, "E02F": jobs_E02F, "E13L": jobs_E13L,
}


# ------------------------------------------------------------------ execution
def experiment_dir(ctx: Context, exp: Experiment) -> Path:
    part = "main" if (ctx.suite == "main_paper" or (ctx.suite is None and exp.placement in ("main", "both"))) \
        else "supplementary"
    return ctx.run_dir / part / exp.directory


def plan(ctx: Context, eid: str) -> dict[str, Any]:
    from .run_identity import job_hardware

    jobs = live_order(JOBS[eid](ctx))
    if hardware := job_hardware():
        for job in jobs:
            if is_physical(job):
                job.fp["execution_hardware"] = hardware["fingerprint"]
    reuse = ctx.reuse()
    exp_dir = experiment_dir(ctx, EXPERIMENTS[eid])
    done = {r.get("rollout_key") for r in read_jsonl(exp_dir / "raw_results.jsonl")}
    pending = [j for j in jobs if j.run is not None and j.rollout_key not in done and not reuse.find(j.rollout_fingerprint)]
    # identical configurations inside this plan (e.g. budget levels resolving to one cap): executed once,
    # the others reuse that rollout at run time
    first: set = set()
    duplicates = 0
    for j in pending:
        if j.rollout_fingerprint in first:
            duplicates += 1
        first.add(j.rollout_fingerprint)
    new = len(pending) - duplicates
    reused = sum(1 for j in jobs if j.run is not None and reuse.find(j.rollout_fingerprint) is not None) + duplicates
    blocked: dict[str, int] = {}
    for j in jobs:
        if j.run is None:
            blocked[j.disposition] = blocked.get(j.disposition, 0) + 1
    return {"experiment": eid, "jobs": jobs, "total": len(jobs), "new": new, "reused": reused,
            "identical_within_plan": duplicates,
            "already_done": sum(1 for j in jobs if j.rollout_key in done), "blocked": blocked,
            "distinct_examples": len({(j.key.get("dataset"), j.key.get("question_id"), j.key.get("plan_id")) for j in jobs}),
            "methods": sorted({j.key.get("method") + ("" if j.key.get("variant") in (None, "-") else f"/{j.key['variant']}")
                               for j in jobs}),
            "execution_modes": dict(sorted(Counter(f"{j.key.get('execution_mode')}" + ("" if j.run is not None else
                                                   f" ({j.disposition})") for j in jobs).items())),
            "tool_calls_estimate": sum(j.est_tool_calls or 0 for j in jobs if j.run is not None) or None,
            "model_calls_estimate": model_call_estimate(eid, [j for j in pending]),
            "pending_jobs": len(pending)}


def model_call_estimate(eid: str, pending: list) -> dict[str, Any]:
    """Model inference expected for the rollouts that will execute (2026-12-07 correction).

    final_answer: one call per fixed-plan rollout with answer generation (exact upper bound);
    natural_agent: natural rollouts decide their own number of model requests (lower bound one per
    rollout; the exact number is unknown before execution); planner: E1P-F planner calls happen in
    the plan-generation stage before the campaign (one per candidate, counted there); judge: none
    unless a judge is configured and authorized.
    """
    answer = sum(1 for j in pending if j.key.get("execution_mode") == "FIXED_PLAN_LIVE" and j.est_model_calls)
    natural = sum(1 for j in pending if j.key.get("execution_mode") == "LIVE" and j.key.get("method") != "profile")
    out = {"final_answer_calls": answer, "natural_agent_rollouts": natural,
           "natural_agent_calls": ("unknown before execution (>= 1 per rollout; the agent decides)" if natural else 0),
           "planner_calls": "counted in the E1P-F plan-generation stage (one per candidate)" if eid == "E01F" else 0,
           "judge_calls": 0}
    out["known_minimum"] = answer + natural
    return out


def prepare_experiment(ctx: Context, eid: str, planned: dict) -> tuple[Path, Checkpoint]:
    """Experiment directory, resolved configuration, rollout manifest and checkpoint."""
    exp = EXPERIMENTS[eid]
    exp_dir = experiment_dir(ctx, exp)
    exp_dir.mkdir(parents=True, exist_ok=True)
    import yaml

    (exp_dir / "config.yaml").write_text(yaml.safe_dump({k: v for k, v in ctx.config.items()}, sort_keys=True))
    manifest = {"experiment": eid, "title": exp.title, "question": exp.question, "priority": exp.priority,
                "deployment": ctx.deployment, "replicas": ctx.replicas,
                "jobs": [{"rollout_key": j.rollout_key, "rollout_fingerprint": j.rollout_fingerprint, **_jsonable(j.key),
                          "disposition": j.disposition} for j in planned["jobs"]]}
    atomic_write_json(exp_dir / "manifest.json", manifest)
    if not (exp_dir / "population.json").exists():
        pop = population_manifest(ctx, eid)
        if pop:
            atomic_write_json(exp_dir / "population.json", pop)
    identity = {"sample_manifest": fingerprint([m["rollout_key"] for m in manifest["jobs"]])}
    return exp_dir, Checkpoint(exp_dir, ctx.config["_fingerprint"], resume=ctx.resume, identity=identity)


POPULATION_EXPERIMENTS = {"E02": "replay", "E02L": "physical", "E03": "replay", "E03L": "physical",
                          "E04": "replay", "E04L": "physical", "E08": "contention_replay", "E08L": "contention_physical",
                          "E13L": "physical", "E01F": "agent_generated"}


def population_for(ctx: Context, eid: str) -> list[Investigation]:
    s = ctx.samples(eid)
    if eid == "E01F":
        return agent_plan_population(ctx)[0] or []
    if eid in LIVE_BASE or eid == "E13L":
        return live_population(ctx, eid) if eid != "E13L" else selection_population(ctx, int(s.get("investigations", 12)))
    if eid == "E02":
        return conditional_population(ctx, s.get("per_family", 3), structures=s.get("structures"),
                                      families=s.get("families"))
    if eid == "E08":
        n = s.get("investigations", 12)
        return contention_population(ctx, n) if refined(ctx) else []
    return selection_population(ctx, s.get("investigations", 12))


def population_manifest(ctx: Context, eid: str) -> dict | None:
    """Structural description of a conditional population, written before execution: strata,
    budget anchors, deadline anchors/classes and (contention) the model-level A4 activation check."""
    if eid not in POPULATION_EXPERIMENTS or not (refined(ctx) or eid == "E01F"):
        return None
    from .workloads import STRATA, describe, quota_report

    res = ctx.config["resources"]
    caps = {k: v for k, v in res["default"].items() if k != "note"}
    rows = []
    cache_dir = ctx.run_dir / "_cache" / "describe"     # plans shared by E02/E03/E04/... are described once
    for inv in population_for(ctx, eid):
        key = fingerprint({"plan": inv.to_dict(), "caps": caps, "workers": res["workers"],
                           "per_worker": res["per_worker_cap"], "levels": ctx.config["deadlines"]["levels"],
                           "seconds": ctx.config["reference"]["exact_seconds"]})
        row = read_json(cache_dir / f"{key}.json")
        if row is None:
            try:
                row = describe(inv, capacities=caps, workers=res["workers"], per_worker=res["per_worker_cap"],
                               deadline_levels=ctx.config["deadlines"]["levels"],
                               seconds=ctx.config["reference"]["exact_seconds"])
                from .exhibits import jsonable

                atomic_write_json(cache_dir / f"{key}.json", jsonable(row))
            except Exception as exc:  # noqa: BLE001 - recorded, never silently dropped
                row = {"investigation_id": inv.investigation_id, "plan_id": inv.plan_id, "error": str(exc)[:300]}
        if eid in ("E08", "E08L") and "error" not in row:
            row["a4_model_activation"] = a4_activation(ctx, inv)
        rows.append(row)
    kind = POPULATION_EXPERIMENTS[eid]
    quotas = (ctx.config.get("workloads") or {}).get("quotas", {}).get(kind) or {}
    ok_rows = [r for r in rows if "error" not in r]
    return {"experiment": eid, "population_kind": kind, "plans": len(rows), "split": ctx.split,
            "strata_counts": {st: sum(1 for r in ok_rows if st in r["strata"]["members"]) for st in STRATA},
            "quota_report": quota_report(ok_rows, quotas) if quotas else None,
            "distinct_replay_budget_levels": dict(Counter(r["budget"]["distinct_replay_levels"] for r in ok_rows)),
            "budget_sensitive": sum(1 for r in ok_rows if r["budget"]["budget_sensitive"]),
            "timing_insensitive": sum(1 for r in ok_rows if r["deadline"]["timing_insensitive"]),
            "a4_model_activation": None if eid not in ("E08", "E08L") else
            sum(1 for r in ok_rows if (r.get("a4_model_activation") or {}).get("strengthened")),
            "rows": rows,
            "rule": "computed from the declared plans and frozen development estimates before execution; never "
                    "revised from observed results"}


def a4_activation(ctx: Context, inv: Investigation) -> dict:
    """Model-level check before physical execution: does level-E conditioned separation strengthen any
    reached decision state of B7 (estimated durations, each declared world, TIGHT deadline,
    operating-point budget, shared capacities), and does A4 (level B) dispatch differently?"""
    out = {"strengthened": False, "a4_dispatch_differs": False, "worlds": len(inv.worlds)}
    try:
        caps = ctx.config["resources"]["contention"].get("C4_shared") or ctx.config["resources"]["default"]
        settings, _ = settings_for(ctx, inv, budget_level=operating_point(ctx)["budget"], deadline_level="TIGHT",
                                   capacities=caps)
        est = {a.id: a.estimate for a in inv.actions}
        for w in range(len(inv.worlds)):
            b7 = replay_run(inv, BASELINES["B7"], settings, world=w, durations=est)
            rec = with_separation({"scheduling": b7["scheduling"], "_decisions": b7["decisions"]}, inv,
                                  BASELINES["B7"], settings)
            out["strengthened"] |= bool((rec["scheduling"].get("mechanism") or {}).get(
                "conditioned_separation_strengthened"))
            a4 = replay_run(inv, ABLATIONS["A4"][0], settings, world=w, durations=est)
            out["a4_dispatch_differs"] |= [e["action"] for e in a4["timeline"]] != [e["action"] for e in b7["timeline"]]
    except Exception as exc:  # noqa: BLE001
        out["error"] = f"{type(exc).__name__}: {exc}"[:300]
    return out


def is_physical(job: Job) -> bool:
    """A job that needs the GPU services (LIVE natural/profiling or FIXED_PLAN_LIVE)."""
    return job.run is not None and job.key.get("execution_mode") in ("LIVE", "FIXED_PLAN_LIVE")


def execute(ctx: Context, eid: str, planned: dict | None = None) -> dict[str, Any]:
    planned = planned or plan(ctx, eid)
    if len(ctx.replicas) > 1 and ctx.replica is None and any(is_physical(j) for j in planned["jobs"]):
        from .replicas import execute_replicated

        return execute_replicated(ctx, eid, planned)
    exp_dir, cp = prepare_experiment(ctx, eid, planned)
    reuse = ctx.reuse()
    counts = {"new": 0, "reused": 0, "skipped_done": 0, "blocked": 0, "not_executed": 0}
    from .progress import Progress

    progress = Progress(ctx, eid, planned)
    for job in planned["jobs"]:
        if cp.completed(job.rollout_key):
            counts["skipped_done"] += 1
            progress.tick(None, "skipped_done")
            continue
        if job.run is not None:
            progress.start_job(job, ctx.replica)
        rec, kind = run_job(ctx, eid, job, exp_dir, reuse)
        counts[kind] += 1
        cp.record(_jsonable(rec))
        reuse.add([rec])
        progress.tick(rec, kind)
    cp.close("COMPLETE" if not ctx.wall_exhausted() else "PARTIAL")
    progress.finish(counts)
    return counts


def classify_failure(exc: BaseException) -> tuple[str, str]:
    """Experimental disposition of an exception raised by a rollout (never silently dropped)."""
    text = f"{type(exc).__name__}: {exc}".lower()
    if "out of memory" in text or "cuda error" in text or "cudaoutofmemory" in text:
        return "TOOL_ERROR", "CUDA_OOM"
    if "timeout" in text or "timed out" in text:
        return "TIMEOUT", "TIMEOUT"
    if any(k in text for k in ("8222", "8223", "/v1", "model", "openai", "chat/completions")) and \
            any(k in text for k in ("connection", "refused", "unavailable", "503", "502")):
        return "MODEL_ERROR", "MODEL_UNAVAILABLE"
    if any(k in text for k in ("1810", "router", "/execute")):
        return "TOOL_ERROR", "ROUTER_FAILURE"
    if any(k in text for k in ("connection", "refused", "unavailable")):
        return "TOOL_ERROR", "SERVICE_UNAVAILABLE"
    if "plan" in text and ("invalid" in text or "cycle" in text):
        return "INVALID_PLAN", "INVALID_PLAN"
    if "tool" in text:
        return "TOOL_ERROR", "TOOL_PROCESS_FAILURE"
    return "PARTIAL", "UNCLASSIFIED_EXCEPTION"


def deployment_architecture(ctx: Context) -> str:
    """Physical execution architecture of the deployment (part of every physical rollout identity).

    Deployments with the same per-investigation resource contract (two_gpu_shared and
    four_gpu_replicated) share it, so their rollouts are comparable and reusable; a
    different architecture (e.g. dedicated tool GPUs) never matches."""
    from .services import load as load_services

    dep = (load_services().get("deployments") or {}).get(ctx.deployment) or {}
    return dep.get("architecture", ctx.deployment)


IDENTITY_FIELDS = ("dataset", "question_id", "dataset_revision", "row_position", "investigation_id")


def run_job(ctx: Context, eid: str, job: Job, exp_dir: Path, reuse: ReuseIndex) -> tuple[dict, str]:
    """Execute (or dispose, or reuse) one rollout; returns (record, counter name)."""
    base = base_record(ctx, eid, job)
    if job.run is None:
        rec = {**base, "status": job.disposition, "failure_reason": job.reason}
        kind = "blocked"
    elif ctx.wall_exhausted():
        rec = {**base, "status": "NOT_EXECUTED", "failure_reason": "campaign wall-clock budget reached"}
        kind = "not_executed"
    elif (prior := reuse.find(job.rollout_fingerprint)) is not None:
        rec = {**{k: v for k, v in prior.items() if not k.startswith("_")}, **base,
               **{k: prior[k] for k in ("status", "timing", "cost", "resources", "scheduling", "final_answer",
                                         "official_score", "correct", "trace_path", "deadline_met",
                                         "budget_respected", "joint_success", "failure_reason", "failure_class",
                                         "replica", "replica_endpoints") if k in prior},
               # identity of the executed example (2026-12-07 correction: the job key of a conditional
               # job carries no dataset/question id, and the blank base used to overwrite the source's)
               **{k: prior[k] for k in IDENTITY_FIELDS if base.get(k) is None and prior.get(k) is not None},
               "reused_from": {"run_id": prior.get("run_id"), "experiment": prior.get("experiment"),
                               "rollout_key": prior.get("rollout_key"),
                               "config_fingerprint": prior.get("rollout_fingerprint"),
                               "replica": prior.get("replica"), "deployment": prior.get("deployment")}}
        kind = "reused"
    else:
        began = time.monotonic()
        try:
            fields = job.run()
        except Exception as exc:  # noqa: BLE001 - every failure is a recorded disposition
            if ctx.strict:
                raise
            status, failure_class = classify_failure(exc)
            fields = {"status": status, "failure_class": failure_class,
                      "failure_reason": f"{type(exc).__name__}: {exc}"[:400]}
        fields.setdefault("timing", {})["wall_seconds_harness"] = round(time.monotonic() - began, 6)
        timeline, decisions = fields.pop("_timeline", None), fields.pop("_decisions", None)
        rec = {**base, **fields}
        if timeline is not None or decisions is not None:
            tpath = exp_dir / "execution_traces" / f"{job.rollout_key}.json"
            atomic_write_json(tpath, {"timeline": timeline, "decisions": decisions, "key": _jsonable(job.key)})
            rec["trace_path"] = str(tpath.relative_to(ctx.run_dir))
        kind = "new"
    errors = validate_record(rec)
    if errors:
        rec["schema_errors"] = errors
        if ctx.strict:
            raise ValueError(f"invalid record for {eid}: {errors}")
    return rec, kind


def base_record(ctx: Context, eid: str, job: Job) -> dict:
    k = job.key
    exp = EXPERIMENTS[eid]
    return blank_record(
        experiment=eid, run_id=ctx.run_dir.name, run_mode=ctx.mode, execution_mode=k.get("execution_mode", "TRACE_REPLAY"),
        rollout_key=job.rollout_key, rollout_fingerprint=job.rollout_fingerprint, population=exp.population,
        population_kind=k.get("population_category", exp.population), dataset=k.get("dataset"), dataset_revision=None,
        question_id=k.get("question_id"), plan_id=k.get("plan_id"), method=k.get("method"),
        variant=k.get("variant", "-"), backbone=k.get("backbone", ctx.config["models"]["primary"]),
        workers=k.get("workers"), seed=k.get("seed"), budget_level=k.get("budget_level"),
        deadline_level=k.get("deadline_level"), resource_config=k.get("resource_config"),
        model_fingerprint=fingerprint(ctx.config["models"]), tool_fingerprint=fingerprint(ctx.config["tools"]),
        scheduler_fingerprint=fingerprint(job.fp.get("policy") or k.get("method")),
        deployment=ctx.deployment if job.key.get("execution_mode") in ("LIVE", "FIXED_PLAN_LIVE") else None,
        replica=(k.get("replica") or ctx.replica or (ctx.replicas[0] if len(ctx.replicas) == 1 else None))
        if job.key.get("execution_mode") in ("LIVE", "FIXED_PLAN_LIVE") else None,
        status="NOT_EXECUTED", **{x: k[x] for x in ("perturbation", "investigation_id", "comparator", "tool",
                                                     "repetition", "item", "group_id", "base_plan_id",
                                                     "oracle_comparator", "note", "row_position", "plan_condition",
                                                     "operating_point", "b8_task") if x in k})


def _jsonable(value):
    return json.loads(json.dumps(value, default=lambda o: sorted(o) if isinstance(o, (set, frozenset)) else str(o)))


# ------------------------------------------------------------------ run-level identity
def write_run_identity(ctx: Context, selected: list[str], plans: dict) -> None:
    import yaml

    ctx.run_dir.mkdir(parents=True, exist_ok=True)
    for sub in ("main", "supplementary", "raw", "traces", "predictions", "certificates", "checkpoints", "logs",
                "tables", "figures", "statistics", "reports", "audits"):
        (ctx.run_dir / sub).mkdir(exist_ok=True)
    if not (ctx.run_dir / "starting_state.json").is_file():
        atomic_write_json(ctx.run_dir / "starting_state.json", {"created": utc_now(), "git": git_state(),
                                                                "command": ctx.command})
    atomic_write_json(ctx.run_dir / "source_identity.json", source_identity())
    (ctx.run_dir / "resolved_config.yaml").write_text(yaml.safe_dump(ctx.config, sort_keys=True))
    atomic_write_json(ctx.run_dir / "environment.json", environment(ctx))
    atomic_write_json(ctx.run_dir / "experiment_manifest.json",
                      {"selected": selected, "suite": ctx.suite, "mode": ctx.mode, "priority": ctx.priority,
                       "split": ctx.split, "campaign_profile": ctx.campaign_profile,
                       "duration_estimates": {**(ctx.estimates_meta or {}), "values": ctx.estimates()[0],
                                              "description": ctx.estimates()[1]},
                       "plans": {e: {k: v for k, v in p.items() if k != "jobs"} for e, p in plans.items()}})
    samples = {}
    for e, p in plans.items():
        samples[e] = sorted({json.dumps({k: j.key.get(k) for k in ("dataset", "question_id", "plan_id",
                                                                      "investigation_id")}, sort_keys=True)
                             for j in p["jobs"]})
    atomic_write_json(ctx.run_dir / "sample_manifest.json",
                      {e: [json.loads(s) for s in v] for e, v in samples.items()})


def environment(ctx: Context) -> dict:
    gpus = None
    try:
        gpus = subprocess.run(["nvidia-smi", "--query-gpu=index,memory.used,memory.total,utilization.gpu",
                               "--format=csv,noheader"], capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    import platform

    return {"python": platform.python_version(), "platform": platform.platform(), "gpus_read_only": gpus,
            "services": ctx.services(), "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
            "note": "read-only probes; this tool starts, stops or restarts no service"}


def new_context(args, *, suite: str | None) -> Context:
    from .config import load_config
    from .run_identity import new_run_id

    overrides = {}
    config = load_config(args.mode, suite, include_optional=getattr(args, "include_optional", False),
                         overrides=overrides)
    if getattr(args, "record_artifact_timing", False):
        config["record_artifact_timing"] = True
    root = Path(getattr(args, "output_dir", None) or REPO / OUTPUT_ROOT)
    run_id = getattr(args, "run_id", None) or getattr(args, "main_run", None) or new_run_id(args.mode, suite or "exp")
    run_dir = root / run_id
    if run_dir.exists() and not (getattr(args, "resume", False) or getattr(args, "main_run", None)) \
            and any(run_dir.glob("*/*/raw_results.jsonl")):
        raise SystemExit(f"{run_dir} already holds results; pass --resume (or a new --run-id). "
                         "Completed runs are never overwritten.")

    def split(v, cast=str):
        return None if v in (None, "") else [cast(x) for x in str(v).split(",") if x.strip()]
    return Context(
        run_dir=run_dir, mode=args.mode, suite=suite, config=config,
        execution_mode=getattr(args, "execution_mode", None), datasets=split(getattr(args, "datasets", None)),
        samples_per_dataset=getattr(args, "samples_per_dataset", None), methods=split(getattr(args, "methods", None)),
        variants=split(getattr(args, "variants", None)), models=split(getattr(args, "models", None)),
        workers=split(getattr(args, "workers", None), int), seeds=split(getattr(args, "seeds", None), int),
        max_wall_seconds=getattr(args, "max_wall_seconds", None), per_task_timeout=getattr(args, "per_task_timeout", None),
        max_workers=getattr(args, "max_workers", None), strict=getattr(args, "strict", False),
        include_optional=getattr(args, "include_optional", False),
        allow_external_search=getattr(args, "allow_external_search", False), resume=getattr(args, "resume", False),
        priority=getattr(args, "priority", "all") or "all", input_run=getattr(args, "input_run", None),
        execute_flag=bool(getattr(args, "execute", False)),
        command=" ".join(getattr(args, "_argv", []) or []),
        split=getattr(args, "split", None) or "test",
        estimates_profile=getattr(args, "estimates_profile", None),
        b8_inventory=getattr(args, "b8_inventory", None),
        b8_shard=getattr(args, "b8_shard", None),
        duration_profile=getattr(args, "duration_profile", None),
        duration_regime=getattr(args, "duration_regime", "warm_fixed_plan"),
        duration_vector=getattr(args, "duration_vector", "nominal"),
        concurrent_offline=bool(getattr(args, "concurrent_offline", False)),
        **_deployment_fields(args))


def _deployment_fields(args) -> dict:
    """Deployment and replicas from --deployment / --gpus / --replicas (services.yaml)."""
    from .replicas import deployment, deployment_for_gpus

    gpus = getattr(args, "gpus", None)
    name = getattr(args, "deployment", None) or (deployment_for_gpus([int(g) for g in str(gpus).split(",")])
                                                 if gpus else None)
    dep = deployment(name)
    replicas = list(dep["replicas"])
    if getattr(args, "replicas", None):
        want = [r for r in str(args.replicas).split(",") if r]
        bad = [r for r in want if r not in replicas]
        if bad:
            raise SystemExit(f"replicas {bad} are not part of deployment {dep['name']} ({replicas})")
        replicas = want
    return {"deployment": dep["name"], "replicas": replicas}
