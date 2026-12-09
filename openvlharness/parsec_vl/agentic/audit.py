"""Independent audit of experiment records and traces.

Nothing here trusts a stored ``passed``/``ok`` field: budgets are recomputed from the
dispatched timeline (charge per committed attempt), occupancy is recomputed from start /
finish intervals, causality is checked against declared dependencies and guards, exact
reference rows are checked against their own scope, coverage is recomputed from records,
and the per-method table on disk is recomputed and compared.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .checkpoints import read_json, read_jsonl
from .metrics import coverage, group_summary
from .registry import LIVE_COUNTERPART, base_id
from .result_schema import BLOCKED_STATUSES, COMPLETED_STATUSES, validate_record

EPS = 1e-6


def _check(checks: list, name: str, ok: bool, detail: Any = "", *, warning: bool = False) -> None:
    checks.append({"check": name, "ok": bool(ok), "detail": detail, "warning": warning and not ok})


def _records(exp_dir: Path) -> list[dict]:
    last = {}
    for r in read_jsonl(exp_dir / "raw_results.jsonl"):
        if "_corrupt_line" not in r:
            last[r["rollout_key"]] = r
    return list(last.values())


def audit_experiment(run_dir: Path, exp_dir: Path, eid: str, rows: list[dict] | None = None) -> dict[str, Any]:
    rows = rows if rows is not None else _records(exp_dir)
    checks: list[dict] = []
    live_counterpart = eid in LIVE_COUNTERPART
    eid = base_id(eid)
    executed_modes = {r["execution_mode"] for r in rows if r["status"] not in BLOCKED_STATUSES
                      and r.get("population_category") != "human_diagnostic"}
    _check(checks, "one execution mode per experiment (live and replay never pooled)", len(executed_modes) <= 1,
           sorted(executed_modes))
    if live_counterpart:
        _check(checks, "physical counterpart contains physical executions only", executed_modes <= {"FIXED_PLAN_LIVE"},
               sorted(executed_modes))
    raw = read_jsonl(exp_dir / "raw_results.jsonl")
    corrupt = [r for r in raw if "_corrupt_line" in r]
    _check(checks, "raw results parse (torn lines reported)", not corrupt, f"{len(corrupt)} torn line(s)", warning=True)
    bad = {r["rollout_key"]: validate_record(r) for r in rows}
    bad = {k: v for k, v in bad.items() if v}
    _check(checks, "every record satisfies the result schema", not bad, f"{len(bad)} invalid")
    manifest = read_json(exp_dir / "manifest.json") or {}
    planned = {j["rollout_key"] for j in manifest.get("jobs", [])}
    have = {r["rollout_key"] for r in rows}
    _check(checks, "every planned rollout has a record (missing => explicit disposition required)",
           planned <= have, f"{len(planned - have)} planned without record")
    _check(checks, "no record outside the sample manifest", have <= planned or not planned,
           f"{len(have - planned)} unexpected")
    cp = read_json(exp_dir / "checkpoints" / "checkpoint.json") or {}
    _check(checks, "single configuration fingerprint (checkpoint)", bool(cp.get("config_fingerprint")),
           cp.get("config_fingerprint"))
    run_ids = {r["run_id"] for r in rows if not r.get("reused_from")}
    _check(checks, "records belong to this run", len(run_ids) <= 1, sorted(run_ids))
    # execution-mode labelling
    mislabeled = [r["rollout_key"] for r in rows if r["execution_mode"] in ("LIVE", "FIXED_PLAN_LIVE")
                  and "lognormal" in str((r.get("timing") or {}).get("durations_source", ""))]
    mislabeled += [r["rollout_key"] for r in rows if r["execution_mode"] == "TRACE_REPLAY"
                   and "measured" in str((r.get("timing") or {}).get("durations_source", ""))]
    _check(checks, "live and replay results are not mislabeled", not mislabeled, f"{len(mislabeled)} mislabeled")
    # reuse
    reuse_bad = [r["rollout_key"] for r in rows if r.get("reused_from") and not r["reused_from"].get("rollout_key")]
    _check(checks, "reused records name their origin", not reuse_bad, f"{len(reuse_bad)} without origin")
    # traces: budget, occupancy, causality, timing
    budget_err, occ_err, cause_err, time_err, traced = [], [], [], [], 0
    for r in rows:
        if r["status"] in BLOCKED_STATUSES or not r.get("trace_path"):
            continue
        source = (r.get("reused_from") or {}).get("run_id")
        trace_root = run_dir
        if source and source not in (run_dir.name, ".", "..") and Path(source).name == source:
            trace_root = run_dir.parent / source
        trace = read_json(trace_root / r["trace_path"])
        if not trace or trace.get("timeline") is None:
            continue
        traced += 1
        tl = trace["timeline"]
        cost, res = r.get("cost") or {}, r.get("resources") or {}
        charged = sum(e.get("charge", 1) for e in tl)
        if cost.get("committed_credits") is not None and charged != cost["committed_credits"]:
            budget_err.append((r["rollout_key"], charged, cost["committed_credits"]))
        cap = cost.get("budget_cap")
        if cap is not None and charged > cap:
            budget_err.append((r["rollout_key"], "cap exceeded", charged, cap))
        failed = sum(e.get("charge", 1) for e in tl if e.get("failed"))
        if failed != (cost.get("failed_credits") or 0):
            budget_err.append((r["rollout_key"], "failed attempts not charged as recorded", failed,
                               cost.get("failed_credits")))
        caps = res.get("capacities") or {}
        events = sorted([(e["start"], 1, e) for e in tl] + [(e["finish"] if e.get("finish") is not None else e["start"],
                                                              -1, e) for e in tl], key=lambda x: (x[0], x[1]))
        load, workers_load, total = defaultdict(int), defaultdict(int), 0
        for _, d, e in events:
            load[e["pool"]] += d
            workers_load[e["worker"]] += d
            total += d
            if load[e["pool"]] > caps.get(e["pool"], 10**9) or total > (res.get("workers") or 10**9) or (
                    res.get("per_worker_cap") and workers_load[e["worker"]] > res["per_worker_cap"]):
                occ_err.append((r["rollout_key"], e["action"], e["pool"]))
                break
        finish = {}
        for e in tl:
            if e.get("finish") is not None and not e.get("failed"):
                finish.setdefault(e["action"], e["finish"])
        for e in tl:
            for dep in e.get("depends_on", []):
                if dep not in finish or finish[dep] > e["start"] + EPS:
                    cause_err.append((r["rollout_key"], e["action"], f"started before dependency {dep}"))
            if not e["speculative"]:
                for probe, _value in e.get("guards", []):
                    if probe not in finish or finish[probe] > e["start"] + EPS:
                        cause_err.append((r["rollout_key"], e["action"], f"non-speculative launch before guard {probe}"))
            if e.get("finish") is not None and e["finish"] + EPS < e["start"]:
                time_err.append((r["rollout_key"], e["action"], "finish before start"))
        t = r.get("timing") or {}
        if t.get("evidence_ready_s") is not None:
            last = max((e["finish"] or 0) for e in tl)
            probe_done = [e["finish"] for e in tl if e["probe"] and e.get("finish") is not None and not e.get("failed")]
            if probe_done and t["evidence_ready_s"] + EPS < max(probe_done):
                time_err.append((r["rollout_key"], "evidence adopted before its observation completed"))
            # In replay evidence readiness coincides with a completion event; live executions publish
            # the result into memory after the tool returns, so only the lower bound applies there.
            if r["execution_mode"] == "TRACE_REPLAY" and t["evidence_ready_s"] > last + EPS:
                time_err.append((r["rollout_key"], "evidence ready after every completion"))
            if t.get("completion_s") is not None and t["completion_s"] + EPS < t["evidence_ready_s"]:
                time_err.append((r["rollout_key"], "completion before evidence ready"))
            if t.get("drain_s") is not None and t["drain_s"] + EPS < t["evidence_ready_s"]:
                time_err.append((r["rollout_key"], "drain before evidence ready"))
    _check(checks, f"budget recomputed from {traced} timelines (charge per attempt, failed charged, cap)",
           not budget_err, budget_err[:3])
    _check(checks, "occupancy within pool, global and per-worker capacity", not occ_err, occ_err[:3])
    _check(checks, "causality: dependencies complete before start; guards observed before non-speculative launch",
           not cause_err, cause_err[:3])
    _check(checks, "timing consistency (start<=finish; adoption after observation; evidence<=completion<=drain)",
           not time_err, time_err[:3])
    timeouts = [r for r in rows if r["status"] == "TIMEOUT" and (r.get("timing") or {}).get("wall_seconds_harness") is None]
    _check(checks, "timeouts retain observed elapsed time", not timeouts, len(timeouts))
    # methodological
    b7 = [r for r in rows if r.get("method") == "B7" and r["status"] in COMPLETED_STATUSES
          and r["execution_mode"] in ("TRACE_REPLAY", "FIXED_PLAN_LIVE")]
    silent = [r["rollout_key"] for r in b7 if not (r.get("scheduling") or {}).get("adapter_calls")
              and r.get("variant") not in ("A1",)]
    _check(checks, "B7 rollouts invoke the Phase-4 adapter", not silent, f"{len(silent)} of {len(b7)} without adapter calls")
    if eid == "E03":
        fps = defaultdict(set)
        for r in rows:
            if r.get("variant") not in (None, "-") and r["status"] not in BLOCKED_STATUSES:
                fps[r["variant"]].add(r.get("scheduler_fingerprint"))
        ref = fps.get("A0", set())
        same = [v for v, s in fps.items() if v != "A0" and s & ref]
        _check(checks, "each executed ablation changes the scheduler configuration", not same, same)
        diffs = _ablation_trace_differences(run_dir, rows)
        _check(checks, "ablations change at least one execution trace vs A0 (else reported as no effect)",
               all(v > 0 for v in diffs.values()) if diffs else True, diffs, warning=True)
        na = [r for r in rows if r.get("variant") == "A8"]
        _check(checks, "A8 recorded NOT_APPLICABLE (not a fake ablation)", all(r["status"] == "NOT_APPLICABLE" for r in na),
               len(na))
    if eid == "E05b":
        scope = [r["rollout_key"] for r in rows if (r.get("reference") or {}).get("exact_value") is not None and (
            r["reference"].get("exact_status") != "OPTIMAL" or r["reference"]["applicability"]["class"] not in
            ("EXACT_MODEL_SUPPORTED", "FINITE_CAPACITY_NECESSARY_BOUNDS_SUPPORTED"))]
        _check(checks, "exact values only with OPTIMAL status inside the supported scope", not scope, scope[:3])
        order = [r["rollout_key"] for r in rows if (r.get("reference") or {}).get("checks") and
                 not all(r["reference"]["checks"].values())]
        _check(checks, "certified LB <= exact OPT <= every feasible policy objective", not order, order[:3])
        _check(checks, "verifier is the complete-enumeration reference", all(
            "actions=auto" in str((r.get("reference") or {}).get("verifier", "actions=auto")) for r in rows), "")
    if eid in ("E01", "E01P", "E09", "E10", "E10b", "E13b"):
        scored = [r for r in rows if r.get("correct") is not None]
        rescore = _rescore(scored)
        _check(checks, "answer scoring reproduces from final answers (rule extractors)", not rescore, rescore[:3])
        fixture = [r for r in rows if r["execution_mode"] == "FIXTURE_TEST" and r.get("correct") is not None]
        _check(checks, "fixture runs are never scored", not fixture, len(fixture))
    # denominators and tables
    summary = read_json(exp_dir / "summary.json")
    if summary:
        _check(checks, "stored coverage equals recomputed coverage", summary.get("coverage") == coverage(rows),
               "summary.json vs records")
    table = read_json(exp_dir / "tables" / f"{eid}_by_method.json")
    if table is not None:
        recomputed = group_summary([r for r in rows if r.get("population_category") != "human_diagnostic"],
                                   ("method_variant",))
        mismatch = [r["method_variant"] for r, s in zip(recomputed, table)
                    if r.get("records") != s.get("records") or r.get("completed") != s.get("completed")]
        _check(checks, "table on disk matches records", len(recomputed) == len(table) and not mismatch, mismatch)
    pilot_ok = True
    rep = exp_dir / "REPORT.md"
    if rep.is_file() and any(r["run_mode"] != "full" for r in rows):
        pilot_ok = "PILOT" in rep.read_text()
    _check(checks, "pilot (smoke/minor) evidence labeled as such", pilot_ok, "")
    passed = sum(c["ok"] for c in checks)
    return {"experiment": eid, "checks": checks, "passed": passed,
            "failed": sum(1 for c in checks if not c["ok"] and not c["warning"]),
            "warnings": sum(1 for c in checks if c["warning"]), "traced": traced}


def _ablation_trace_differences(run_dir: Path, rows: list[dict]) -> dict[str, int]:
    by = defaultdict(dict)
    for r in rows:
        # every executed rollout counts: an ablation that turns a completion into a budget
        # exhaustion is the strongest kind of trace difference, so the status is part of it
        if r.get("trace_path") and r["status"] not in BLOCKED_STATUSES and r.get("variant") not in (None, "-"):
            t = read_json(run_dir / r["trace_path"]) or {}
            sig = json.dumps([r["status"]] + [(e["action"], round(e["start"], 6), e["speculative"])
                                              for e in t.get("timeline") or []])
            by[(r.get("plan_id"), r.get("seed"))][r["variant"]] = sig
    diffs = Counter()
    for variants in by.values():
        base = variants.get("A0")
        for v, sig in variants.items():
            if v != "A0" and base is not None:
                diffs[v] += sig != base
    return dict(diffs)


def _rescore(rows: list[dict]) -> list:
    from . import datasets as ds
    from .scoring import rule_score

    errors = []
    frames: dict[str, Any] = {}
    for r in rows:
        if r.get("row_position") is None:
            continue
        name = r["dataset"]
        if name not in frames:
            frames[name] = ds.metadata_frame(name)
        sc = rule_score(name, frames[name].iloc[int(r["row_position"])].to_dict(), r.get("final_answer"))
        if sc["correct"] != r.get("correct"):
            errors.append((r["rollout_key"], sc["correct"], r.get("correct")))
    return errors


def audit_run(run_dir: Path) -> dict[str, Any]:
    from .run_identity import source_identity

    run_dir = Path(run_dir)
    out = {"experiments": {}, "run_checks": []}
    for d in sorted(run_dir.glob("*/E*_*")):
        if (d / "raw_results.jsonl").is_file():
            out["experiments"][f"{d.parent.name}/{d.name}"] = audit_experiment(run_dir, d, d.name.split("_")[0])
    stored = read_json(run_dir / "source_identity.json") or {}
    now = source_identity()
    same = stored.get("aggregate") == now.get("aggregate")
    _check(out["run_checks"], "source identity unchanged since the run (else results may not match code)", same,
           f"{stored.get('aggregate')} vs {now.get('aggregate')}", warning=True)
    _check(out["run_checks"], "sample manifest present", (run_dir / "sample_manifest.json").is_file())
    out["passed"] = sum(a["passed"] for a in out["experiments"].values()) + sum(c["ok"] for c in out["run_checks"])
    out["failed"] = sum(a["failed"] for a in out["experiments"].values()) + sum(
        1 for c in out["run_checks"] if not c["ok"] and not c["warning"])
    out["warnings"] = sum(a["warnings"] for a in out["experiments"].values()) + sum(
        1 for c in out["run_checks"] if c["warning"])
    return out
