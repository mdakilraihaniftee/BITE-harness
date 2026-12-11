"""E1P-F: frozen agent-generated conditional plans (refinement §12-17).

Pipeline (each stage writes its own files; nothing is overwritten):

1. ``candidates``  — a declared, outcome-blind candidate manifest: the first ``cap`` questions of
   each family dataset in the frozen benchmark order (test split: confirmatory; development split:
   disjoint pilot block). Fixed before any plan is generated.
2. ``generate``    — one planning call per candidate with the common planning prompt
   (``PLANNER_PROMPT``), the existing action-plan interface (``plans.PLAN_TOOL_SCHEMA``), the same
   backbone and temperature 0. The planner sees the public question and images only (ground truth
   sealed by ``datasets.public_example``), never tool results, outcomes, an oracle schedule or the
   scheduler that will execute the plan. At most ``MAX_ATTEMPTS`` planning attempt per candidate; a
   transport error may be retried ``TRANSPORT_RETRIES`` times (that is not regeneration of a
   failed plan). The raw output, parsed plan, disposition, tokens, time and hash are stored.
3. ``classify``    — eligibility (§14), keeping every candidate in the inventory: syntactically
   valid, physically executable, inside the supported model, meaningful (>= 2 tool actions with
   >= 1 GPU perception tool) and conditional (>= 1 observation-dependent requirement).
4. ``freeze``      — eligible plans become frozen ``Investigation`` files plus ``index.json``; the
   manifest hash is recorded in ``FROZEN.json``. Every method then loads the identical plan.

Plans are never selected, repaired or regenerated because of how any method performs on them.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

from . import datasets as ds
from . import sampling
from .checkpoints import atomic_write_json, read_json
from .investigations import TOOLS, PlanInvalid, from_agent_plan, to_capacity_problem
from .run_identity import fingerprint, utc_now

FAMILY_DATASETS = {"inspection": "VStarBench", "counting": "CountQA", "spatial": "SparBench_tiny",
                   "multi_image": "MMSIBench_wo_circular"}
MAX_ATTEMPTS = 1
TRANSPORT_RETRIES = 2
GPU_TOOLS = {"Visual_Grounding_Tool", "OCR_Tool", "Depth_Estimation_Tool", "Camera_Trajectory_Tool"}
P_OK_PRIOR = 0.8
PLANNER_PROMPT = (
    "You plan tool use for a visual question. Look at the question and the image(s), then call "
    "Execute_Action_Plan exactly once with the tool actions that should be run to gather evidence for the answer. "
    "Give the main actions, and if the main approach might not produce usable evidence (for example the object "
    "is not found or no text is read), give an alternative: a different way to obtain the same evidence that is "
    "used only if the main approach does not achieve its goal. Use only the listed tools. Refer to images as "
    "input_image_1, input_image_2, ...; write \"$<id>.boxes_normalized.0\" for the first box found by a grounding "
    "action and \"$<id>.image\" for a Zoom crop, and list that action in depends_on. Do not answer the question.")
PLANNER_DECODING = {"temperature": 0.0, "top_p": 1.0, "seed": 0, "max_tokens": 1024}
# Planner protocol v2 (development pilot correction, 2026-12-06): the planner request carries the
# deployed tools' own function schemas next to Execute_Action_Plan, as the natural agent sees them
# (the canonical plan schema declares ``arguments`` as a bare object). v1 omitted them, and every
# development plan used an argument name the tools reject. The call is still forced to the plan tool.
PLANNER_PROTOCOL_VERSION = 2
PLANNER_TOOLS = ("OCR_Tool", "Visual_Grounding_Tool", "Zoom_In_Tool", "Depth_Estimation_Tool")  # = PLAN_TOOL_SCHEMA list
_SCHEMAS: list | None = None


def tool_schemas() -> list[dict]:
    """Function schemas of the deployed plan tools (from the agent configuration; no service call)."""
    global _SCHEMAS
    if _SCHEMAS is None:
        from openvlharness.capabilities import depth, grounding, ocr, zoom

        capabilities = (ocr.Capability, grounding.Capability, zoom.Capability, depth.Capability)
        if tuple(cap.name for cap in capabilities) != PLANNER_TOOLS:
            raise RuntimeError("Static planner schemas differ from the declared tools")
        _SCHEMAS = [cap.schema for cap in capabilities]
    return _SCHEMAS
ELIGIBILITY_RULES = {
    "syntactically_valid": "tool call present, canonical plan parses, investigations.validate accepts it "
                           "(unique ids, known tools, bindings listed in depends_on, acyclic, depth <= 3, <= 8 actions)",
    "physically_executable": "every tool is a deployed live tool, every referenced input image exists, and every "
                             "action's argument names are accepted by the tool's schema with its required arguments "
                             "present (binding strings are resolved at execution)",
    "model_supported": "to_capacity_problem converts the plan and the normal-form model reports no errors",
    "meaningful": ">= 2 tool actions, at least one of them a GPU perception tool",
    "conditional": ">= 1 action whose requirement depends on an observation (an alternative branch)",
    "eligible": "all of the above",
    "worlds": f"declared prior p_ok={P_OK_PRIOR} for the primary goal (not observed counterfactuals)",
}
DISPOSITIONS = ("GENERATION_FAILED", "MALFORMED", "INVALID", "NOT_PHYSICALLY_EXECUTABLE", "UNSUPPORTED_MODEL",
                "TOO_FEW_ACTIONS", "NOT_CONDITIONAL", "ELIGIBLE")


def prompt_identity() -> str:
    from openvlharness.parsec_vl.plans import PLAN_TOOL_SCHEMA

    body = json.dumps({"prompt": PLANNER_PROMPT, "decoding": PLANNER_DECODING, "tool": PLAN_TOOL_SCHEMA,
                       "protocol_version": PLANNER_PROTOCOL_VERSION, "tool_schemas": tool_schemas(),
                       "max_attempts": MAX_ATTEMPTS, "rules": ELIGIBILITY_RULES}, sort_keys=True)
    return hashlib.sha256(body.encode()).hexdigest()


# ---------------------------------------------------------------- 1. candidates
def candidates(cap: int, *, split: str = "test", families: list | None = None) -> dict[str, Any]:
    offset = sampling.FULL_BLOCK if split == "development" else 0
    rows = []
    for family in families or list(FAMILY_DATASETS):
        name = FAMILY_DATASETS[family]
        pop = sampling.population([name], cap, offset_units=offset)
        for k, ex in enumerate(pop["examples"][:cap]):
            rows.append({"candidate_id": f"{family}-{k:02d}", "family": family, "dataset": name, "order": k,
                         "question_id": ex["question_id"], "row_position": ex["row_position"],
                         "image_count": ex.get("image_count", 1), "dataset_revision": ds.revision(name)})
    body = {"split": split, "offset_units": offset, "cap_per_family": cap, "families": families or list(FAMILY_DATASETS),
            "family_datasets": FAMILY_DATASETS, "selection_rule": "first `cap` units of the frozen outcome-blind "
            "benchmark order (seed 654) per family dataset; declared before any plan is generated",
            "max_attempts": MAX_ATTEMPTS, "transport_retries": TRANSPORT_RETRIES, "candidates": rows,
            "planner_prompt_sha256": prompt_identity(), "created_at": utc_now()}
    body["manifest_fingerprint"] = fingerprint({k: v for k, v in body.items() if k != "created_at"})
    return body


# ---------------------------------------------------------------- 2. planning
def planner_messages(items: list[dict]) -> list[dict]:
    """Planner input: public question and images only (no answer, no results, no scheduler)."""
    from .answering import question_parts

    return [{"role": "system", "content": PLANNER_PROMPT}, {"role": "user", "content": question_parts(items)}]


def extract_plan(message: dict) -> tuple[dict | None, str | None]:
    """Canonical plan arguments from the planner message (tool call, else a JSON object in text)."""
    from openvlharness.parsec_vl.plans import normalize_simple_plan

    raw = None
    for call in message.get("tool_calls") or []:
        fn = call.get("function") or {}
        if fn.get("name") == "Execute_Action_Plan":
            raw = fn.get("arguments")
            break
    if raw is None:
        text = message.get("content") or ""
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end <= start:
            return None, "no Execute_Action_Plan call"
        raw = text[start:end + 1]
    try:
        args = json.loads(raw) if isinstance(raw, str) else dict(raw)
    except (TypeError, ValueError) as exc:
        return None, f"arguments are not JSON: {exc}"[:200]
    if not isinstance(args, dict):
        return None, "arguments are not an object"
    return normalize_simple_plan(args) if "steps" in args else args, None


def generate_one(cand: dict, image_dir: Path) -> dict[str, Any]:
    from openvlharness.parsec_vl.plans import PLAN_TOOL_SCHEMA

    from .answering import chat

    items, meta = ds.public_example(cand["dataset"], int(cand["row_position"]), image_dir)
    messages = planner_messages(items)
    attempt, transport = 0, []
    out: dict[str, Any] = {"candidate_id": cand["candidate_id"], "attempts": 0}
    while True:
        attempt += 1
        try:
            r = chat(messages, tools=[*tool_schemas(), PLAN_TOOL_SCHEMA],
                     tool_choice={"type": "function", "function": {"name": "Execute_Action_Plan"}},
                     decoding=PLANNER_DECODING)
            break
        except Exception as exc:  # noqa: BLE001 - transport failures are retried a bounded number of times
            transport.append(f"{type(exc).__name__}: {exc}"[:200])
            if attempt > TRANSPORT_RETRIES:
                out.update(attempts=1, transport_errors=transport, disposition="GENERATION_FAILED",
                           reason="planning call failed")
                return out
            time.sleep(2.0)
    plan, err = extract_plan(r["message"])
    out.update(attempts=MAX_ATTEMPTS, transport_errors=transport, raw_message=r["message"], usage=r["usage"],
               generation_seconds=r["seconds"], finish_reason=r["finish_reason"], model=r["model"],
               question_prompt_sha256=meta.get("prompt_sha256"), planner_prompt_sha256=prompt_identity(),
               parsed_plan=plan, parse_error=err)
    if plan is None:
        out.update(disposition="MALFORMED", reason=err)
    out["raw_sha256"] = hashlib.sha256(json.dumps(r["message"], sort_keys=True).encode()).hexdigest()
    return out


# ---------------------------------------------------------------- 3. eligibility
def convert(plan: dict, *, investigation_id: str, estimates: dict, p_ok: float, source: dict, question: str):
    """E1P-F conversion of an agent ``Execute_Action_Plan`` (canonical form) into the declared model.

    Plan semantics (``parsec_vl.plans``): an alternative is needed only when the primary branch does
    not achieve its goal. The observation that decides this is the EARLIEST checkable action
    (expect ``detections`` or ``text``) on the goal's dependency chain (the goal itself when no
    earlier action is checkable): if it fails, the downstream primary chain cannot proceed and the
    alternative is required; if it succeeds, the primary chain is required.

    * the observation is the probe (outcome ok/failed by its declared expect rule);
    * primary actions downstream of it are guarded on (probe, ok) — they consume its output, so they
      are never speculative; other primary actions are unguarded (mandatory);
    * alternative actions are guarded on (probe, failed) and speculation-safe when their inputs exist
      before the observation (no binding to primary outputs);
    * worlds use the declared prior ``p_ok`` (development estimate), never the realized outcome.

    Limitation (reported): a later primary action failing after a successful observation is a tool
    failure in this model, not a trigger of the alternative. ``investigations.from_agent_plan`` (used
    by natural B7) is unchanged.
    """
    from .investigations import BINDING, Action, Investigation, World, validate

    raw = [a for a in (plan.get("actions") or []) if isinstance(a, dict)]
    if not raw:
        raise PlanInvalid("agent plan has no actions")
    for a in raw:
        if "id" not in a or "tool" not in a:
            raise PlanInvalid("every action needs an id and a tool")
        if a["tool"] not in TOOLS:
            raise PlanInvalid(f"unsupported tool {a['tool']}")
    ids = [a["id"] for a in raw]
    goal = plan.get("goal") if plan.get("goal") in ids else ids[-1]
    deps = {a["id"]: [d for d in (a.get("depends_on") or [])] for a in raw}
    inferred: list[dict] = []
    for a in raw:
        for v in (a.get("arguments") or {}).values():
            m = BINDING.match(v) if isinstance(v, str) else None
            if m and m.group(1) not in deps[a["id"]]:
                # Same rule as the existing plan interface (parsec_vl.plans): an unambiguous
                # "$<id>.<value>" argument is an explicit data dependency; it is added and recorded.
                deps[a["id"]].append(m.group(1))
                inferred.append({"action": a["id"], "depends_on": m.group(1)})
    anc, stack = set(), list(deps.get(goal, []))
    while stack:
        x = stack.pop()
        if x not in anc and x in deps:
            anc.add(x)
            stack += deps[x]
    chain = [i for i in ids if i in anc] + [goal]
    expect = {a["id"]: a.get("expect") or TOOLS[a["tool"]]["expect"] for a in raw}
    probe = next((i for i in chain if expect[i] in ("detections", "text") and
                  not any(d in chain for d in deps[i])), goal)
    down, stack = set(), [probe]
    while stack:                                       # descendants of the observation
        x = stack.pop()
        for i in ids:
            if x in deps[i] and i not in down:
                down.add(i)
                stack.append(i)
    has_alt = bool(plan.get("alternatives"))
    acts = []
    for k, a in enumerate(raw):
        i = a["id"]
        is_probe = i == probe
        guards = (((probe, "ok"),) if (i in down and has_alt) else ())
        acts.append(Action(i, a["tool"], dict(a.get("arguments") or {}), tuple(deps[i]),
                           "worker_1", is_probe or (i in deps.get(probe, []) and False), guards, False,
                           float(estimates.get(a["tool"], 1.0)), 1, TOOLS[a["tool"]]["pool"], expect[i]))
    # Prerequisites of the observation are mandatory single-outcome observations (probes depend only on probes).
    pre, stack = set(), list(deps.get(probe, []))
    while stack:
        x = stack.pop()
        if x not in pre:
            pre.add(x)
            stack += deps.get(x, [])
    acts = [Action(**{**a.__dict__, "probe": True}) if a.id in pre else a for a in acts]
    for index, alt in enumerate(plan.get("alternatives") or [], 1):
        local = {item.get("id") for item in alt.get("actions") or [] if isinstance(item, dict)}

        def rename(value, _local=local, _index=index):
            m = BINDING.match(value) if isinstance(value, str) else None
            if m and m.group(1) in _local:
                return f"$alt{_index}_{m.group(1)}.{m.group(2)}"
            return value
        for item in alt.get("actions") or []:
            if not isinstance(item, dict) or item.get("tool") not in TOOLS or "id" not in item:
                raise PlanInvalid(f"alternative {index}: malformed or unsupported action {item}")
            args = {k: rename(v) for k, v in (item.get("arguments") or {}).items()}
            binds_primary = any(BINDING.match(v) and not v.startswith(f"$alt{index}_") for v in args.values()
                                if isinstance(v, str))
            alt_deps = [f"alt{index}_{d}" if d in local else d for d in item.get("depends_on") or ()]
            for v in args.values():
                m = BINDING.match(v) if isinstance(v, str) else None
                if m and m.group(1) not in alt_deps:
                    alt_deps.append(m.group(1))
                    inferred.append({"action": f"alt{index}_{item['id']}", "depends_on": m.group(1)})
            acts.append(Action(f"alt{index}_{item['id']}", item["tool"], args,
                               tuple(alt_deps), f"worker_{1 + index}",
                               False, ((probe, "failed"),), TOOLS[item["tool"]]["speculation_safe"] and not binds_primary,
                               float(estimates.get(item["tool"], 1.0)), 1, TOOLS[item["tool"]]["pool"],
                               item.get("expect") or TOOLS[item["tool"]]["expect"]))
    probes = [a.id for a in acts if a.probe]
    weight_ok = max(1, min(9, round(p_ok * 10)))
    base = {p: "ok" for p in probes}
    worlds = [World("goal_ok", weight_ok, dict(base))]
    if has_alt:
        worlds.append(World("goal_failed", 10 - weight_ok, {**base, probe: "failed"}))
    inv = Investigation(investigation_id, "agent_generated", "agent_plan", "agent_generated", source or {}, question,
                        acts, worlds, notes=f"E1P-F conversion: observation {probe}; worlds use declared prior "
                        f"p_ok={p_ok}.", estimates_source="declared prior",
                        extra={"observation": probe, "goal": goal, "inferred_dependencies": inferred})
    validate(inv)
    return inv


def classify(cand: dict, gen: dict, estimates: dict, estimates_source: str) -> dict[str, Any]:
    flags = {k: False for k in ("syntactically_valid", "physically_executable", "model_supported", "meaningful",
                                "conditional")}
    if gen.get("disposition") in ("GENERATION_FAILED", "MALFORMED"):
        return {**flags, "disposition": gen["disposition"], "reason": gen.get("reason"), "eligible": False}
    plan = gen["parsed_plan"]
    try:
        inv = convert(plan, investigation_id=f"agentplan-{cand['candidate_id']}", estimates=estimates,
                      p_ok=P_OK_PRIOR, question=str(cand.get("question", ""))[:500],
                      source={k: cand.get(k) for k in ("dataset", "question_id", "row_position",
                                                         "image_count", "dataset_revision")})
    except (PlanInvalid, KeyError, TypeError, ValueError) as exc:
        return {**flags, "disposition": "INVALID", "reason": f"{type(exc).__name__}: {exc}"[:300], "eligible": False}
    flags["syntactically_valid"] = True
    inv.estimates_source = estimates_source
    images = {f"input_image_{i}" for i in range(1, int(cand.get("image_count") or 1) + 1)}
    bad_img = [a.id for a in inv.actions if isinstance(a.arguments.get("image_id"), str)
               and not a.arguments["image_id"].startswith("$") and a.arguments["image_id"] not in images]
    from .live_tools import LIVE_TOOLS

    bad_tool = [a.id for a in inv.actions if a.tool not in LIVE_TOOLS]
    schemas = {sc["function"]["name"]: sc["function"]["parameters"] for sc in tool_schemas()}
    bad_args = []
    for a in inv.actions:
        params = schemas.get(a.tool)
        if params is None:
            continue
        hidden = sorted(set(a.arguments) - set(params.get("properties") or {}))
        missing = sorted(set(params.get("required") or []) - set(a.arguments))
        if hidden or missing:
            bad_args.append({"action": a.id, "unsupported": hidden, "missing": missing})
    flags["physically_executable"] = not bad_img and not bad_tool and not bad_args
    try:
        errors = to_capacity_problem(inv, capacities={"gpu_sam3": 1}, workers=4).model.errors()
    except (ValueError, KeyError) as exc:
        errors = [str(exc)]
    flags["model_supported"] = not errors
    flags["meaningful"] = len(inv.actions) >= 2 and any(a.tool in GPU_TOOLS for a in inv.actions)
    flags["conditional"] = any(a.guards for a in inv.actions)
    order = ["physically_executable", "model_supported", "meaningful", "conditional"]
    codes = {"physically_executable": "NOT_PHYSICALLY_EXECUTABLE", "model_supported": "UNSUPPORTED_MODEL",
             "meaningful": "TOO_FEW_ACTIONS", "conditional": "NOT_CONDITIONAL"}
    failed = [k for k in order if not flags[k]]
    reason = {"physically_executable": f"unknown images {bad_img}, tools {bad_tool} or arguments {bad_args}"[:300],
              "model_supported": f"model errors {errors}"[:300], "meaningful": "fewer than 2 tool actions or no GPU tool",
              "conditional": "no observation-dependent requirement (no alternative)"}
    return {**flags, "disposition": codes[failed[0]] if failed else "ELIGIBLE",
            "reason": reason[failed[0]] if failed else None, "eligible": not failed,
            "investigation": inv.to_dict(), "plan_id": inv.plan_id,
            "plan_sha256": hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest(),
            "actions": len(inv.actions), "guarded_actions": sum(1 for a in inv.actions if a.guards),
            "speculative_ok_actions": sum(1 for a in inv.actions if a.speculative_ok),
            "mandatory_worst": inv.mandatory_charge_worst(), "union": inv.total_charge()}


# ---------------------------------------------------------------- 4. freeze
def build(out_dir: Path, *, cap: int, split: str, estimates: dict, estimates_source: str,
          estimates_fingerprint: str | None, families: list | None = None, progress=None,
          reuse_generations: Path | None = None) -> dict[str, Any]:
    """Run stages 1-4 into a NEW directory (refuses an existing frozen manifest).

    ``reuse_generations``: an earlier manifest directory whose stored planner outputs are copied
    (never regenerated) when its candidate manifest and planner prompt identity are identical; used
    for a versioned re-classification after a harness correction."""
    out_dir = Path(out_dir)
    if (out_dir / "FROZEN.json").exists():
        raise SystemExit(f"{out_dir} already holds a frozen plan manifest; plans are never regenerated in place")
    (out_dir / "generation").mkdir(parents=True, exist_ok=True)
    (out_dir / "plans").mkdir(exist_ok=True)
    manifest = read_json(out_dir / "candidates.json") or candidates(cap, split=split, families=families)
    reused = 0
    if reuse_generations:
        src = Path(reuse_generations)
        prior = read_json(src / "candidates.json") or {}
        if prior.get("manifest_fingerprint") != manifest["manifest_fingerprint"]:
            raise SystemExit(f"{src}: candidate manifest differs; generations cannot be reused")
        for cand in manifest["candidates"]:
            g = read_json(src / "generation" / f"{cand['candidate_id']}.json")
            dst = out_dir / "generation" / f"{cand['candidate_id']}.json"
            if g and not dst.exists():
                if g.get("planner_prompt_sha256") not in (None, prompt_identity()):
                    raise SystemExit(f"{src}: planner prompt identity differs for {cand['candidate_id']}")
                atomic_write_json(dst, g)
                reused += 1
    atomic_write_json(out_dir / "candidates.json", manifest)
    inventory = []
    for i, cand in enumerate(manifest["candidates"]):
        gpath = out_dir / "generation" / f"{cand['candidate_id']}.json"
        gen = read_json(gpath)                      # resume: a stored generation is never repeated
        if gen is None:
            gen = generate_one(cand, out_dir / ".images")
            atomic_write_json(gpath, gen)
        cand_q = {**cand, "question": ds.public_example(cand["dataset"], int(cand["row_position"]),
                                                        out_dir / ".images")[1].get("public_question", "")}
        verdict = classify(cand_q, gen, estimates, estimates_source)
        row = {**cand, "disposition": verdict["disposition"], "reason": verdict.get("reason"),
               **{k: verdict[k] for k in ("syntactically_valid", "physically_executable", "model_supported",
                                          "meaningful", "conditional", "eligible")},
               "plan_id": verdict.get("plan_id"), "plan_sha256": verdict.get("plan_sha256"),
               "actions": verdict.get("actions"), "guarded_actions": verdict.get("guarded_actions"),
               "mandatory_worst": verdict.get("mandatory_worst"), "union": verdict.get("union"),
               "generation_seconds": gen.get("generation_seconds"), "usage": gen.get("usage"),
               "raw_sha256": gen.get("raw_sha256"),
               "inferred_dependencies": ((verdict.get("investigation") or {}).get("extra") or {}).get("inferred_dependencies")}
        if verdict.get("eligible"):
            atomic_write_json(out_dir / "plans" / f"{cand['candidate_id']}.json",
                              {**verdict["investigation"], "extra": {**(verdict["investigation"].get("extra") or {}),
                                                                     "candidate_id": cand["candidate_id"],
                                                                     "planning_seconds": gen.get("generation_seconds"),
                                                                     "planning_usage": gen.get("usage"),
                                                                     "plan_sha256": verdict["plan_sha256"]}})
        inventory.append(row)
        if progress:
            progress(i + 1, len(manifest["candidates"]), row)
    eligible = [r for r in inventory if r["eligible"]]
    by_family = {}
    for r in inventory:
        f = by_family.setdefault(r["family"], {"candidates": 0, "eligible": 0, "dispositions": {}})
        f["candidates"] += 1
        f["eligible"] += int(r["eligible"])
        f["dispositions"][r["disposition"]] = f["dispositions"].get(r["disposition"], 0) + 1
    for f in by_family.values():
        f["eligibility_rate"] = round(f["eligible"] / f["candidates"], 4) if f["candidates"] else None
    index = {"population": "agent_generated", "plans": [{"file": f"plans/{r['candidate_id']}.json",
                                                          "plan_id": r["plan_id"], "candidate_id": r["candidate_id"],
                                                          "family": r["family"], "dataset": r["dataset"]}
                                                         for r in eligible]}
    atomic_write_json(out_dir / "index.json", index)
    summary = {"split": split, "candidates": len(inventory), "eligible": len(eligible), "by_family": by_family,
               "dispositions": {d: sum(1 for r in inventory if r["disposition"] == d) for d in DISPOSITIONS},
               "eligibility_rules": ELIGIBILITY_RULES, "planner_prompt_sha256": prompt_identity(),
               "estimates_source": estimates_source, "estimates_fingerprint": estimates_fingerprint,
               "reused_generations_from": str(reuse_generations) if reuse_generations else None,
               "reused_generations": reused,
               "inferred_dependencies": sum(1 for r in inventory if r.get("inferred_dependencies"))}
    atomic_write_json(out_dir / "inventory.json", {"summary": summary, "candidates": inventory})
    frozen = {"frozen_at": utc_now(), "candidate_manifest_fingerprint": manifest["manifest_fingerprint"],
              "plan_manifest_fingerprint": fingerprint([(p["candidate_id"], p["plan_id"]) for p in index["plans"]]),
              "plan_files_sha256": {p["candidate_id"]: hashlib.sha256((out_dir / p["file"]).read_bytes()).hexdigest()
                                    for p in index["plans"]},
              "summary": summary}
    atomic_write_json(out_dir / "FROZEN.json", frozen)
    return frozen


def load(plans_dir: Path, target_per_family: int | None = None) -> tuple[list, dict]:
    """Frozen agent plans (identical for every method) and the verified freeze record.

    ``target_per_family`` keeps the first N eligible plans of each family in the frozen candidate
    order (outcome-blind: the order was fixed before generation; no scheduler result is consulted)."""
    from .investigations import Investigation

    plans_dir = Path(plans_dir)
    frozen = read_json(plans_dir / "FROZEN.json")
    if not frozen:
        raise SystemExit(f"{plans_dir}: no FROZEN.json (run the E1P-F plan preparation first)")
    index = read_json(plans_dir / "index.json")
    invs = []
    kept: dict[str, int] = {}
    for p in sorted(index["plans"], key=lambda q: q["candidate_id"]):
        if target_per_family is not None:
            if kept.get(p["family"], 0) >= target_per_family:
                continue
            kept[p["family"]] = kept.get(p["family"], 0) + 1
        path = plans_dir / p["file"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != frozen["plan_files_sha256"][p["candidate_id"]]:
            raise SystemExit(f"{path} changed after the freeze; frozen plans are immutable")
        invs.append(Investigation.from_dict(json.loads(path.read_text())))
    return invs, frozen


def main(argv: list[str] | None = None) -> int:
    import argparse

    from .run_identity import REPO

    ap = argparse.ArgumentParser(description="E1P-F: generate, validate and freeze agent-generated plans")
    ap.add_argument("--output-dir", required=True, help="NEW directory for the frozen plan manifest")
    ap.add_argument("--split", choices=("test", "development"), required=True)
    ap.add_argument("--cap-per-family", type=int, required=True,
                    help="candidate cap per family (declared before generation; e.g. 36 full, 3 pilot)")
    ap.add_argument("--families", help="comma-separated subset of " + ",".join(FAMILY_DATASETS))
    ap.add_argument("--estimates-profile", help="frozen E0 duration_estimates.json (plan duration estimates)")
    ap.add_argument("--candidates-only", action="store_true", help="write the candidate manifest and stop")
    ap.add_argument("--reuse-generations", help="earlier manifest directory: copy its stored planner outputs "
                                                "(identical candidates and prompt) instead of calling the planner")
    a = ap.parse_args(argv)
    out = Path(a.output_dir)
    out = out if out.is_absolute() else REPO / out
    fams = [f for f in (a.families or "").split(",") if f] or None
    if a.candidates_only:
        out.mkdir(parents=True, exist_ok=True)
        if (out / "candidates.json").exists():
            raise SystemExit(f"{out}/candidates.json exists (never overwritten)")
        atomic_write_json(out / "candidates.json", candidates(a.cap_per_family, split=a.split, families=fams))
        print(f"candidate manifest: {out / 'candidates.json'}")
        return 0
    from .suite import DEFAULT_ESTIMATES, ESTIMATES_SOURCE

    est, src, fp = dict(DEFAULT_ESTIMATES), ESTIMATES_SOURCE, None
    if a.estimates_profile:
        from .natural import profile_estimates

        prof = profile_estimates(a.estimates_profile)
        fp = prof["fingerprint"]
        est.update(prof["medians"])
        src = f"E00 development profile {a.estimates_profile} (fingerprint {str(fp)[:12]})"
    from . import progress as P

    def tick(i, n, row):
        print(f"[plans] {i}/{n} {row['candidate_id']}: {row['disposition']}", flush=True)
        tick.eligible = getattr(tick, "eligible", 0) + int(row["eligible"])
        P.set_stage("E01F plan generation", i, n, {"eligible": tick.eligible})
    frozen = build(out, cap=a.cap_per_family, split=a.split, estimates=est, estimates_source=src,
                   estimates_fingerprint=fp, families=fams, progress=tick,
                   reuse_generations=(Path(a.reuse_generations) if Path(a.reuse_generations).is_absolute()
                                      else REPO / a.reuse_generations) if a.reuse_generations else None)
    s = frozen["summary"]
    print(json.dumps({"eligible": s["eligible"], "candidates": s["candidates"], "dispositions": s["dispositions"],
                      "by_family": {k: (v["eligible"], v["candidates"]) for k, v in s["by_family"].items()}}, indent=1))
    print(f"frozen plan manifest: {out / 'FROZEN.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
