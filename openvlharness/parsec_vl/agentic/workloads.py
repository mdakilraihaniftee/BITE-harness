"""Refined controlled workloads (refinement 2026-12-06): nondegenerate conditional templates,
structural strata, structural budget/deadline anchors and model-level feasibility screening.

Why: under the original templates the worst declared world usually required every action
(mandatory worst-case charge = full union), so TIGHT, MODERATE and LOOSE collapsed to one
budget (22/24 development investigations). The ``conditional_branch`` templates below give
each declared outcome its own, genuinely different requirement set: an observation reveals
whether an observation-bound route (which consumes the observation's output, so it can never
be speculated) or a distinct recovery route (built from inputs available before the
observation, so it may be speculated) is needed. No outcome requires both routes, so the
union strictly exceeds the worst-case mandatory charge (stratum S-BUD).

Everything here uses the declared plan, the frozen development estimates and the supported
model analysis only. Nothing reads a realized confirmatory outcome, a method's result or a
speedup; strata are fixed before execution and never revised from results.

Declared credit rule (``CREDIT_RULE``): one local credit per CPU call (Zoom), two per GPU
perception call (grounding, OCR, depth, camera). It applies to the refined templates only;
retained templates keep their original charges (recorded per action in every plan).
"""

from __future__ import annotations

from dataclasses import replace
from typing import Any

from .investigations import (QUADRANTS, TOOLS, Action, Investigation, PlanInvalid, World, generate, grounding_query,
                             reference_times, to_capacity_problem, validate)

CREDIT_RULE = {"Zoom_In_Tool": 1, "Visual_Grounding_Tool": 2, "OCR_Tool": 2, "Depth_Estimation_Tool": 2,
               "Camera_Trajectory_Tool": 2}
CREDIT_RULE_TEXT = "1 credit per CPU call (Zoom), 2 per GPU perception call (grounding, OCR, depth, camera)"
GENERATOR_VERSION = "refined_v2"
BRANCH_VARIANTS = {   # (weight of the observation-ok world, weight of the observation-failed world)
    "balanced": (1, 1), "rare_fail": (4, 1), "likely_fail": (1, 3), "contended": (1, 1)}

# Per-family case schedule (24 cases). The first 8 cases of every family form the physical
# population (32 plans); all 24 form the replay population (96 plans), so every physical plan is
# identifiable inside the replay population. Retained templates are kept as controls
# (waiting-optimal, budget-insensitive, harmful speculation, no scheduling freedom).
REFINED_SCHEDULE = (
    "conditional_branch:balanced", "waiting_preferable", "conditional_branch:likely_fail", "independent_parallel",
    "conditional_branch:rare_fail", "harmful_speculation", "conditional_branch:contended", "no_improvement_possible",
    "conditional_branch:balanced", "useful_speculation", "conditional_branch:likely_fail", "observation_dependent",
    "conditional_branch:rare_fail", "binding_budget", "conditional_branch:contended",
    "resource_delayed_observation:shared_blocking", "conditional_branch:balanced", "multi_conditional",
    "conditional_branch:likely_fail", "shared_resource_competition", "conditional_branch:rare_fail",
    "waiting_preferable", "conditional_branch:contended", "resource_delayed_observation",
)
PHYSICAL_CASES = 8
# Contention population (E8 replay 12 per family = 48; E8L physical = first 3 per family = 12).
# Includes controls where contention does not change the necessary acquisition structure.
CONTENTION_SCHEDULE = (
    "conditional_branch:contended", "resource_delayed_observation:shared_blocking", "independent_parallel",
    "resource_delayed_observation", "shared_resource_competition", "waiting_preferable",
    "conditional_branch:contended", "useful_speculation", "conditional_branch:balanced",
    "resource_delayed_observation:shared_blocking", "shared_resource_competition", "independent_parallel",
)
CONTENTION_PHYSICAL_CASES = 3
STRATA = ("S-BUD", "S-SPEC", "S-WAIT", "S-PAR", "S-CONT")


# ---------------------------------------------------------------- templates
def branch_template(family: str, query: str, image_count: int, est: dict, variant: str) -> tuple[list, list, str]:
    """Two mutually exclusive routes behind one observation ``p`` (grounding of the queried object).

    * ``p`` ok  -> observation-bound route: crop at the detected box, then the family's inspection
      tool on the crop (consumes ``p``'s output: never speculative);
    * ``p`` failed -> recovery route from inputs that exist at time 0 (speculation-safe).
    ``contended`` adds a mandatory grounding action on another image/worker that shares the single
    grounding service with ``p`` (structure S-CONT: contention can delay the observation).
    """
    G, O, Z, D = "Visual_Grounding_Tool", "OCR_Tool", "Zoom_In_Tool", "Depth_Estimation_Tool"
    img1 = "input_image_1"
    img2 = "input_image_2" if image_count >= 2 else "input_image_1"

    def A(i, tool, args, deps=(), worker="worker_1", probe=False, guards=(), spec=False):
        return Action(i, tool, dict(args), tuple(deps), worker, probe, tuple(guards), spec,
                      float(est[tool]), CREDIT_RULE[tool], TOOLS[tool]["pool"], TOOLS[tool]["expect"])

    ok, failed = (("p", "ok"),), (("p", "failed"),)
    p = A("p", G, {"image_id": img1, "query": query}, probe=True)
    inspect = {"inspection_ocr": O, "grounding_counting": G, "spatial_depth": D, "multi_image": D}[family]
    bound_args = {"image_id": "$z.image", **({"query": query} if inspect == G else {})}
    bound = [A("z", Z, {"image_id": img1, "coords": "$p.boxes_normalized.0"}, ["p"], guards=ok),
             A("v", inspect, bound_args, ["z"], guards=ok)]
    if family == "inspection_ocr":        # text not localized: read two halves
        recovery = [A("za", Z, {"image_id": img1, "coords": QUADRANTS["top_half"]}, worker="worker_2", guards=failed, spec=True),
                    A("ra", O, {"image_id": "$za.image"}, ["za"], worker="worker_2", guards=failed, spec=True),
                    A("zb", Z, {"image_id": img1, "coords": QUADRANTS["bottom_half"]}, worker="worker_3", guards=failed, spec=True),
                    A("rb", O, {"image_id": "$zb.image"}, ["zb"], worker="worker_3", guards=failed, spec=True)]
        note = "Text inspection: a localized crop-and-read if the region is found, otherwise read both halves."
    elif family == "grounding_counting":  # no detections: count on two tiles
        recovery = [A("za", Z, {"image_id": img1, "coords": QUADRANTS["top_half"]}, worker="worker_2", guards=failed, spec=True),
                    A("ra", G, {"image_id": "$za.image", "query": query}, ["za"], worker="worker_2", guards=failed, spec=True),
                    A("zb", Z, {"image_id": img1, "coords": QUADRANTS["bottom_half"]}, worker="worker_3", guards=failed, spec=True),
                    A("rb", G, {"image_id": "$zb.image", "query": query}, ["zb"], worker="worker_3", guards=failed, spec=True)]
        note = "Counting verification: verify on a crop of the detections, otherwise count on two tiles."
    elif family == "spatial_depth":       # object not found: full depth map plus a central crop
        recovery = [A("df", D, {"image_id": img1}, worker="worker_2", guards=failed, spec=True),
                    A("zc", Z, {"image_id": img1, "coords": QUADRANTS["center"]}, worker="worker_3", guards=failed, spec=True),
                    A("dc", D, {"image_id": "$zc.image"}, ["zc"], worker="worker_3", guards=failed, spec=True)]
        note = "Spatial investigation: object-specific depth if the object is found, otherwise full-scene depth."
    else:                                 # multi-image: object absent in view 1 -> acquire from view 2
        recovery = [A("g2", G, {"image_id": img2, "query": query}, worker="worker_2", guards=failed, spec=True),
                    A("d2", D, {"image_id": img2}, worker="worker_3", guards=failed, spec=True)]
        note = "Multi-image reasoning: crop-and-measure in view 1 if found, otherwise acquire view 2."
    acts = [p] + bound + recovery
    if variant == "contended":
        acts.append(A("m", G, {"image_id": img2, "query": "object"}, worker="worker_4"))
        note += " Contended: a mandatory grounding call shares the single grounding service with the observation."
    w_ok, w_failed = BRANCH_VARIANTS[variant]
    return acts, [World("found", w_ok, {"p": "ok"}), World("not_found", w_failed, {"p": "failed"})], note


def generate_refined(family: str, structure: str, case: int, example: dict, estimates: dict,
                     estimates_source: str) -> Investigation:
    base, _, variant = structure.partition(":")
    if base != "conditional_branch":
        inv = generate(family, structure, case, example, estimates, estimates_source)
        inv.extra = {**inv.extra, "generator": GENERATOR_VERSION, "template_origin": "retained"}
        return inv
    query = grounding_query(example.get("question", ""), family)
    acts, worlds, note = branch_template(family, query, int(example.get("image_count", 1)), estimates, variant)
    inv = Investigation(
        investigation_id=f"{family}-{case:02d}-{base}-{variant}", family=family, structure=base,
        category="controlled_benchmark_grounded",
        source={k: example.get(k) for k in ("dataset", "question_id", "row_position", "image_count", "dataset_revision")},
        question=example.get("question", "")[:500], actions=acts, worlds=worlds,
        notes=note + " Controlled benchmark-grounded workload (declared template); not natural agent behaviour.",
        estimates_source=estimates_source,
        extra={"variant": variant, "generator": GENERATOR_VERSION, "template_origin": "refined",
               "credit_rule": CREDIT_RULE_TEXT})
    validate(inv)
    return inv


# ---------------------------------------------------------------- structural analysis
def _antichain(inv: Investigation) -> int:
    """Largest set of pairwise independent actions (greedy over the transitive closure)."""
    by = inv.by_id()
    anc: dict[str, set] = {}

    def ancestors(aid: str) -> set:
        if aid not in anc:
            anc[aid] = set()
            for d in by[aid].depends_on:
                anc[aid] |= {d} | ancestors(d)
        return anc[aid]
    chosen: list[str] = []
    for a in inv.actions:
        if all(a.id not in ancestors(c) and c not in ancestors(a.id) for c in chosen):
            chosen.append(a.id)
    return len(chosen)


def budget_anchors(inv: Investigation) -> dict[str, Any]:
    """Structural budget anchors under the declared one-attempt additive credit model."""
    mand, union = inv.mandatory_charge_worst(), inv.total_charge()
    replay = sorted({int(mand + round(k * (union - mand) / 4)) for k in range(5)})
    return {"mandatory_worst": mand, "union": union, "tight": mand, "loose": union,
            "moderate": int(mand + round(0.5 * (union - mand))), "replay_levels": replay,
            "distinct_replay_levels": len(replay),
            "infeasible_control": mand - 1 if mand >= 1 else None,
            "budget_sensitive": union > mand,
            "deadline_conditioned_budget_bound": None,
            "deadline_conditioned_note": "no certified deadline-conditioned budget bound is available for finite-"
                                         "capacity models in the supported checkers; MODERATE is a calibrated "
                                         "experimental condition, not a proven minimum sufficient budget",
            "retries_or_repeated_attempts": "not included (one-attempt model); retries are charged separately in E11"}


def clairvoyant_time(inv: Investigation, *, capacities: dict, workers: int, per_worker: int | None,
                     seconds: float = 10.0) -> dict[str, Any]:
    """Perfect-information reference: max over worlds of the exact optimum knowing that world."""
    from .reference import exact_optimum

    vals = []
    for w in inv.worlds:
        problem = to_capacity_problem(inv, capacities=capacities, workers=workers, per_worker=per_worker, worlds=[w])
        r = exact_optimum(problem, {"objective": "robust"}, seconds=seconds)
        if r["status"] != "OPTIMAL":
            return {"value": None, "status": r["status"]}
        vals.append(float(r["value"]))
    return {"value": round(max(vals), 6), "status": "OPTIMAL"}


def deadline_anchors(inv: Investigation, refs: dict, levels: dict, *, clairvoyant: dict | None = None) -> dict:
    """Deadline levels and their model-level classification (development estimates only)."""
    from .investigations import deadline_for

    eps = 1e-6
    t_opt, t_wait = float(refs["T_opt"]), float(refs["T_wait"])
    exact = refs.get("T_opt_source") == "exact_robust_optimum"
    out = {"T_opt": t_opt, "T_wait": t_wait, "T_opt_source": refs.get("T_opt_source"),
           "T_clairvoyant": (clairvoyant or {}).get("value"),
           "timing_insensitive": t_wait - t_opt <= eps, "levels": {}}
    prev = None
    ordered = True
    for name in levels:
        d = deadline_for(name, refs, levels)
        if d < t_opt - eps:
            cls = "CERTIFIED_INFEASIBLE" if exact else "FEASIBILITY_UNRESOLVED"
        elif exact:
            cls = "CERTIFIED_FEASIBLE_MODEL"
        else:
            cls = "FEASIBILITY_UNRESOLVED"
        out["levels"][name] = {"deadline_s": d, "classification": cls}
        if prev is not None and d < prev - eps:
            ordered = False
        prev = d
    out["levels_ordered"] = ordered
    out["note"] = ("CERTIFIED_FEASIBLE_MODEL: the exact robust optimum of the declared model under development "
                   "estimates meets the deadline in every declared world; physical durations are stochastic, so this "
                   "is not a guarantee of physical feasibility. A deadline above a necessary floor is not "
                   "automatically feasible.")
    return out


def strata(inv: Investigation, refs: dict, *, capacities: dict) -> dict[str, Any]:
    """Outcome-independent structural classification (declared plan + development estimates)."""
    by = inv.by_id()
    guarded_spec = [a.id for a in inv.actions if a.speculative_ok and a.guards]
    t_opt, t_wait = float(refs["T_opt"]), float(refs["T_wait"])
    exactness = ("exact" if refs.get("T_opt_source") == "exact_robust_optimum" else
                 "heuristic" if refs.get("T_opt_source") else "unknown")
    out: dict[str, Any] = {}
    out["S-BUD"] = {"member": inv.total_charge() > inv.mandatory_charge_worst(), "basis": "exact",
                    "detail": f"union {inv.total_charge()} vs worst-case mandatory {inv.mandatory_charge_worst()}"}
    spec_gain = t_wait - t_opt
    out["S-SPEC"] = {"member": bool(guarded_spec) and spec_gain > 1e-6, "basis": exactness if guarded_spec else "exact",
                     "detail": f"robust objective: T_wait {t_wait:.3f}s vs T_opt {t_opt:.3f}s "
                               f"({len(guarded_spec)} speculation-safe guarded actions)"}
    out["S-WAIT"] = {"member": bool(guarded_spec) and spec_gain <= 1e-6,
                     "basis": exactness if guarded_spec else "exact",
                     "detail": ("no speculation decision exists" if not guarded_spec else
                                "waiting (no speculation) attains the robust optimum" if spec_gain <= 1e-6 else
                                "speculation improves the robust objective")}
    single = len(inv.worlds) == 1
    out["S-PAR"] = {"member": single and not guarded_spec and _antichain(inv) >= 2, "basis": "exact",
                    "detail": f"single declared outcome, largest independent action set {_antichain(inv)}"}
    cont = []
    for p in inv.probes():
        for a in inv.actions:
            if a.id == p.id or a.probe or a.guards or a.pool != p.pool:
                continue
            if all(by[d].probe for d in a.depends_on) and int(capacities.get(p.pool, 1)) < 2:
                cont.append((p.id, a.id))
    cont += [(p.id, o.id) for p in inv.probes() for o in inv.probes()
             if p.id < o.id and p.pool == o.pool and int(capacities.get(p.pool, 1)) < 2]
    out["S-CONT"] = {"member": bool(cont), "basis": "exact",
                     "detail": f"mandatory work sharing a unit-capacity service with an observation: {cont}"}
    out["members"] = [s for s in STRATA if out[s]["member"]]
    out["objective"] = ("S-SPEC / S-WAIT use the robust (worst declared world) evidence-ready time without a budget "
                        "constraint; 'exact' = exact robust optimum (complete automatic action enumeration)")
    return out


def describe(inv: Investigation, *, capacities: dict, workers: int, per_worker: int | None, deadline_levels: dict,
             seconds: float = 30.0, with_clairvoyant: bool = True) -> dict[str, Any]:
    """Full structural record of one plan (written to the population manifest before execution)."""
    refs = reference_times(inv, capacities=capacities, workers=workers, per_worker=per_worker, seconds=seconds)
    clair = clairvoyant_time(inv, capacities=capacities, workers=workers, per_worker=per_worker) \
        if with_clairvoyant else None
    return {"investigation_id": inv.investigation_id, "plan_id": inv.plan_id, "family": inv.family,
            "structure": inv.structure + (f":{inv.extra['variant']}" if inv.extra.get("variant") else ""),
            "template_origin": inv.extra.get("template_origin", "original"),
            "dataset": (inv.source or {}).get("dataset"), "question_id": (inv.source or {}).get("question_id"),
            "actions": len(inv.actions), "worlds": [(w.name, w.weight) for w in inv.worlds],
            "strata": strata(inv, refs, capacities=capacities),
            "budget": budget_anchors(inv),
            "deadline": deadline_anchors(inv, refs, deadline_levels, clairvoyant=clair)}


def refined_population(examples: dict[str, list[dict]], estimates_for, schedule: tuple, per_family: int,
                       families: list) -> list[Investigation]:
    """Family x case -> investigation with structure ``schedule[case]`` (declared, outcome-blind)."""
    out = []
    for family in families:
        for case, example in enumerate(examples.get(family, [])[:per_family]):
            est, src = estimates_for(example)
            out.append(generate_refined(family, schedule[case % len(schedule)], case, example, est, src))
    return out


def quota_report(rows: list[dict], quotas: dict) -> dict[str, Any]:
    counts = {s: sum(1 for r in rows if s in r["strata"]["members"]) for s in STRATA}
    return {"counts": counts, "quotas": quotas,
            "shortfalls": {s: q - counts.get(s, 0) for s, q in quotas.items() if counts.get(s, 0) < q},
            "note": "quotas are structural targets checked before execution; plans are never added or removed "
                    "because of observed method performance"}
