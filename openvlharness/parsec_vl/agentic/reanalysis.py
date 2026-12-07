"""Versioned reanalysis of a completed campaign under corrected analysis code (no new inference).

    python -m openvlharness.parsec_vl.agentic.reanalysis --parent <run-dir> --version v1

This writes ``<parent>-reanalysis-<version>/`` next to the parent and never modifies the parent.
The parent's file fingerprints are recorded before the reanalysis and verified again afterwards.

* ``main/`` and the run metadata are copied. ``traces/`` (natural-agent trajectories) is a
  symlink to the parent, used read-only.
* Every ``raw_results.jsonl`` keeps its verbatim original as ``raw_results.original.jsonl``. The
  corrected records carry a ``correction`` provenance list (field, original, corrected, reason).
  Corrected fields: schema validity, identity of reused records, B1 usage recovered from the
  stored trajectories, outcome attribution under the corrected starvation rule, and
  ``joint_success_answer`` when evidence, budget or deadline already failed.
* E05b is recomputed on CPU under the corrected implementation. It covers the controlled
  population plus the frozen agent plans, with per-plan reference artifacts. E06 is recomputed
  over every population. Both carry the reanalysis run id, so they never pass as records of the
  original execution. Physical, natural and replay experiments are not re-executed.
* Statistics, reports and the strict audit are regenerated. ``REANALYSIS.md`` and
  ``reanalysis/*.json`` hold the provenance, the corrections, the diagnostics and a diff against
  the original statistics and audit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any

from .checkpoints import atomic_write_json, read_json, read_jsonl
from .registry import EXPERIMENTS
from .result_schema import validate_record

REPO = Path(__file__).resolve().parents[3]
CORRECTION_VERSION = "2026-12-07-small-run-corrections"
RECOMPUTED = ("E05b", "E06")
COPY_EXCLUDE = {"traces", "_cache"}
CORRECTIONS = {
    "schema_population_kind": "E01P records carry population_kind plan_enabled_benchmark, absent from the schema "
                              "enum; the kind is now registered (the validator is unchanged otherwise)",
    "reuse_identity": "a reused record lost dataset/question_id because the blank job key overwrote the source's "
                      "identity; this split matched units in pair_key and caused factorial survivorship bias",
    "b1_usage": "B1 tool calls, model requests and tokens were read from keys the single-agent result does not "
                "have (reported 0 / unavailable); recovered from the stored trajectory and usage records",
    "starvation_rule": "unnecessary expenditure > 0 was treated as sufficient for STARVATION; the corrected rule "
                       "requires the refused required work to be affordable without that expenditure and records "
                       "ambiguous cases",
    "joint_success_answer_failed_execution": "joint_success_answer was None when the answer was unscored although "
                                             "evidence, budget or deadline had already failed; by definition it is "
                                             "False then",
}


# --------------------------------------------------------------------------- fingerprints
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_fingerprints(root: Path, *, follow: bool = False) -> dict[str, str]:
    root = Path(root)
    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_symlink() and not follow:
            continue
        if p.is_file():
            out[str(p.relative_to(root))] = sha256_file(p)
    return out


def digest(fps: dict[str, str]) -> str:
    return hashlib.sha256(json.dumps(fps, sort_keys=True).encode()).hexdigest()


def implementation_fingerprints() -> dict[str, str]:
    base = REPO / "openvlharness" / "parsec_vl" / "agentic"
    return {str(p.relative_to(REPO)): sha256_file(p) for p in sorted(base.glob("*.py"))}


# --------------------------------------------------------------------------- context
def reanalysis_context(parent: Path, target: Path):
    import yaml

    from .suite import Context

    launch = ((read_json(parent / "campaign_launch.json") or {}).get("launches") or [{}])[-1]
    manifest = read_json(parent / "experiment_manifest.json") or {}
    cfg = yaml.safe_load((parent / "resolved_config.yaml").read_text())
    profile = launch.get("profile") or (manifest.get("duration_estimates") or {}).get("profile")
    return Context(run_dir=target, mode=cfg.get("mode", manifest.get("mode", "minor")),
                   suite=manifest.get("suite", "main_paper"), config=cfg,
                   split=launch.get("split") or manifest.get("split") or "test",
                   estimates_profile=profile, deployment=launch.get("deployment") or "two_gpu_shared",
                   replicas=["A"], resume=True)


# --------------------------------------------------------------------------- record corrections
def _note(rec: dict, cid: str, field: str, before: Any, after: Any) -> None:
    rec.setdefault("correction", []).append({"id": cid, "field": field, "original": before, "corrected": after,
                                             "reason": CORRECTIONS[cid], "version": CORRECTION_VERSION})


def correct_records(target: Path, attribution: dict[str, dict]) -> dict[str, Any]:
    from .natural import single_agent_usage
    from .suite import IDENTITY_FIELDS

    files = sorted(p for p in target.glob("*/E*_*/raw_results.jsonl"))
    by_key: dict[tuple, dict] = {}
    originals: dict[Path, list[dict]] = {}
    for p in files:
        orig = p.with_name("raw_results.original.jsonl")
        if not orig.exists():
            shutil.copy2(p, orig)
        rows = [r for r in read_jsonl(orig) if "_corrupt_line" not in r]
        originals[p] = rows
        for r in rows:
            by_key[(r.get("experiment"), r.get("rollout_key"))] = r
    counts: dict[str, int] = {k: 0 for k in CORRECTIONS}
    for p, rows in originals.items():
        out = []
        for r0 in rows:
            r = json.loads(json.dumps(r0))
            eid = r.get("experiment")
            # identity of reused records
            src = r.get("reused_from") or {}
            prior = by_key.get((src.get("experiment"), src.get("rollout_key"))) if src else None
            if prior:
                for k in IDENTITY_FIELDS:
                    if r.get(k) is None and prior.get(k) is not None:
                        _note(r, "reuse_identity", k, None, prior[k])
                        r[k] = prior[k]
                        counts["reuse_identity"] += 1
            # B1 usage from the stored single-agent trajectory
            if r.get("method") in ("B0", "B1") and eid in ("E01", "E01P") and r.get("trace_path"):
                tp = Path(r["trace_path"])
                tp = tp if tp.is_absolute() else target / tp
                res = read_json(tp)
                if res:
                    u = single_agent_usage(res)
                    cost = r.setdefault("cost", {})
                    for field, val in (("tool_calls", u["tool_calls"]), ("model_requests", u["model_requests"]),
                                       ("output_tokens", u["completion_tokens"]), ("prompt_tokens", u["prompt_tokens"])):
                        if cost.get(field) != val:
                            _note(r, "b1_usage", f"cost.{field}", cost.get(field), val)
                            cost[field] = val
                    cost["usage_source"] = u["source"]
                    counts["b1_usage"] += 1
            # outcome attribution (starvation) recomputed from the stored trace
            new = attribution.get(f"{r.get('rollout_key')}|{eid}")
            if new is not None and not r.get("reused_from"):
                old = r.get("attribution") or {}
                if old.get("failure_class") != new.get("failure_class") or old.get("starvation") != new.get("starvation"):
                    _note(r, "starvation_rule", "attribution.failure_class", old.get("failure_class"),
                          new.get("failure_class"))
                    counts["starvation_rule"] += 1
                r["attribution"] = new
            elif r.get("reused_from") and prior and prior.get("rollout_key"):
                new = attribution.get(f"{prior['rollout_key']}|{prior.get('experiment')}")
                if new is not None:
                    if (r.get("attribution") or {}).get("failure_class") != new.get("failure_class"):
                        _note(r, "starvation_rule", "attribution.failure_class",
                              (r.get("attribution") or {}).get("failure_class"), new.get("failure_class"))
                        counts["starvation_rule"] += 1
                    r["attribution"] = new
            # joint answer endpoint is False when execution already failed
            if "joint_success_answer" in r and r.get("joint_success_answer") is None and any(
                    r.get(k) is False for k in ("evidence_complete", "budget_respected", "deadline_met")):
                _note(r, "joint_success_answer_failed_execution", "joint_success_answer", None, False)
                r["joint_success_answer"] = False
                counts["joint_success_answer_failed_execution"] += 1
            # schema validity under the registered population kind
            if r.get("schema_errors"):
                errs = validate_record({k: v for k, v in r.items() if k not in ("schema_errors", "correction")})
                if not errs:
                    _note(r, "schema_population_kind", "schema_errors", r["schema_errors"], None)
                    r.pop("schema_errors")
                    counts["schema_population_kind"] += 1
                else:
                    r["schema_errors"] = errs
            out.append(r)
        with open(p, "w", encoding="utf-8") as fh:
            for r in out:
                fh.write(json.dumps(r, default=str) + "\n")
    return counts


# --------------------------------------------------------------------------- recompute E05b / E06
def recompute(ctx, eid: str) -> dict:
    from .suite import execute, experiment_dir, plan

    d = experiment_dir(ctx, EXPERIMENTS[eid])
    keep = d / "original_execution"
    keep.mkdir(exist_ok=True)
    for name in ("raw_results.jsonl", "checkpoints"):
        src = d / name
        if src.exists() and not (keep / name).exists():
            shutil.move(str(src), str(keep / name))
        elif src.exists():
            shutil.rmtree(src) if src.is_dir() else src.unlink()
    planned = plan(ctx, eid)
    return execute(ctx, eid, planned)


# --------------------------------------------------------------------------- diff
def _endpoint_view(p: dict) -> dict:
    out = {}
    eps = (p or {}).get("endpoints") or {}
    holm = ((p or {}).get("holm") or {}).get("adjusted") or {}
    for name, e in (eps.items() if isinstance(eps, dict) else []):
        res = e.get("result") or {}
        out[name] = {"records": e.get("records"), "matched_units": e.get("matched_units"),
                     "plans_in_population": e.get("plans_in_population"), "p_holm": holm.get(name),
                     **{k: res.get(k) for k in ("p_value", "treatment_only", "control_only", "degenerate",
                                                 "interpretation", "mean_diff", "median_diff", "ci", "groups", "units",
                                                 "exclusions") if k in res}}
    return out


def _factorial_view(run: Path) -> dict:
    out = {}
    for f in sorted(run.glob("main/*/factorial.json")):
        data = read_json(f) or {}
        eid = f.parent.name.split("_")[0]
        rows = {}
        for meas, v in (data.get("measures") or {}).items():
            eff = v.get("effects") or {}
            rows[meas] = {"units": v.get("units"), "attempted_units": v.get("attempted_units"),
                          "excluded": len(v.get("excluded_units") or []), "exclusions": v.get("exclusions"),
                          **{k: {"mean": round(e["mean"], 4), "ci": [round(x, 4) for x in e["ci"]]}
                             for k, e in eff.items()}}
        fal = data.get("failure_aware_latency")
        if fal:
            rows["failure_aware_latency"] = {
                "cells": {m: {k: c[k] for k in ("attempted", "completed", "failure_aware_median_s")}
                          for m, c in fal["cells"].items()},
                "contrasts": {k: {"units": c.get("units"), "median_diff": str(c.get("median_diff")),
                                  "ci": [str(x) for x in c.get("ci") or []]} for k, c in fal["contrasts"].items()}}
        out[eid] = rows
    return out


def write_diff(parent: Path, target: Path) -> dict:
    pa = read_json(parent / "audits" / "run_audit.json") or {}
    ta = read_json(target / "audits" / "run_audit.json") or {}

    def fails(a):
        return sorted(f"{e}: {c['check']}" for e, ea in (a.get("experiments") or {}).items()
                      for c in ea.get("checks") or [] if not c["ok"] and not c.get("warning"))

    def warns(a):
        return sorted(f"{e}: {c['check']}" for e, ea in (a.get("experiments") or {}).items()
                      for c in ea.get("checks") or [] if not c["ok"] and c.get("warning"))
    return {"audit": {"original": {k: pa.get(k) for k in ("passed", "failed", "warnings")},
                      "corrected": {k: ta.get(k) for k in ("passed", "failed", "warnings")},
                      "original_failures": fails(pa), "corrected_failures": fails(ta),
                      "original_warnings": warns(pa), "corrected_warnings": warns(ta)},
            "primary_endpoints": {"original": _endpoint_view(read_json(parent / "statistics" / "PRIMARY_ENDPOINTS.json")),
                                  "corrected": _endpoint_view(read_json(target / "statistics" / "PRIMARY_ENDPOINTS.json"))},
            "factorial": {"original": _factorial_view(parent), "corrected": _factorial_view(target)}}


# --------------------------------------------------------------------------- progress record
def restore_progress(parent: Path, target: Path) -> None:
    """The campaign progress files describe the ORIGINAL execution. The CPU recomputation of E05b/E06
    writes its own progress, so it is kept as *.reanalysis.* and the original files are restored with
    the corrected audit's disposition stated on top."""
    from .progress import audit_disposition

    audit = read_json(target / "audits" / "run_audit.json") or {}
    disp = audit_disposition(audit)
    for name in ("CAMPAIGN_PROGRESS.md", "campaign_progress.json"):
        cur = target / name
        if cur.exists():
            shutil.copy2(cur, target / name.replace(".", ".reanalysis.", 1))
    orig = read_json(parent / "campaign_progress.json") or {}
    orig["reanalysis"] = {"of": parent.name, "recomputed_on_cpu": list(RECOMPUTED), "corrected_audit":
                          {k: audit.get(k) for k in ("passed", "failed", "warnings")}, "disposition": disp,
                          "note": "progress counters below are those of the original execution (monitor rule "
                                  "before the correction); see reanalysis/accounting.json for the provenance-based "
                                  "accounting"}
    orig["disposition"] = disp
    atomic_write_json(target / "campaign_progress.json", orig)
    md = (parent / "CAMPAIGN_PROGRESS.md").read_text() if (parent / "CAMPAIGN_PROGRESS.md").exists() else ""
    (target / "CAMPAIGN_PROGRESS.md").write_text(
        f"> **Reanalysis of `{parent.name}`** — corrected strict audit {audit.get('passed')} pass / "
        f"{audit.get('failed')} fail / {audit.get('warnings')} warn; disposition **{disp}**. The progress below is "
        "the ORIGINAL execution's record (its executed/reused counters used the monitor rule before the "
        "correction: 116 cross-experiment reuses were counted as executed; see reanalysis/accounting.json). "
        "The CPU recomputation's own progress is CAMPAIGN_PROGRESS.reanalysis.md.\n\n" + md)


# --------------------------------------------------------------------------- main
def reanalyse(parent: Path, version: str, *, fidelity_draws: int = 20) -> Path:
    from . import correction_analysis as C
    from .applicability_analysis import comprehensive
    from .reporting import aggregate
    from .runner import refinalize
    from .suite import E06_POPULATIONS, agent_plan_reference_inventory

    parent = parent.resolve()
    target = parent.with_name(f"{parent.name}-reanalysis-{version}")
    if target.exists():
        raise SystemExit(f"{target} exists; choose a new --version (reanalyses are never overwritten)")
    print(f"[reanalysis] fingerprinting parent {parent.name} (all files, including traces) ...", flush=True)
    before = tree_fingerprints(parent)
    target.mkdir()
    for p in parent.iterdir():
        if p.name in COPY_EXCLUDE:
            continue
        if p.is_dir():
            shutil.copytree(p, target / p.name, symlinks=True)
        else:
            shutil.copy2(p, target / p.name)
    (target / "traces").symlink_to(parent / "traces", target_is_directory=True)
    impl = implementation_fingerprints()
    ctx = reanalysis_context(parent, target)
    print("[reanalysis] rebuilding the declared populations (frozen profile, development split) ...", flush=True)
    invs = C.investigation_index(ctx)
    starv = C.starvation_reaccounting(target, invs)
    counts = correct_records(target, starv.pop("corrected"))
    print(f"[reanalysis] record corrections: {counts}", flush=True)
    rec = {}
    for eid in RECOMPUTED:
        print(f"[reanalysis] recomputing {eid} under the corrected implementation (CPU only) ...", flush=True)
        rec[eid] = recompute(ctx, eid)
    print("[reanalysis] diagnostics ...", flush=True)
    rd = target / "reanalysis"
    rd.mkdir()
    by_eid = {e: C.records(target, e) for e in ("E01", "E01P", "E01F", "E02L", "E03L", "E04L", "E08L")}
    diag = {
        "outcome_semantics": {e: C.outcome_semantics(r) for e, r in by_eid.items() if r},
        "failure_decomposition": {e: C.failure_decomposition(r) for e, r in by_eid.items() if r},
        "deadline_pressure": C.deadline_pressure(target),
        "starvation": starv,
        "divergence": C.divergence_summary(target),
        "accounting": C.accounting(parent),
        "fidelity": C.fidelity_reconciliation(ctx, target, invs, draws=fidelity_draws),
        "e06_coverage": comprehensive(target, E06_POPULATIONS)["coverage"],
        "e05b_agent_plan_inventory": agent_plan_reference_inventory(ctx),
    }
    diag["accuracy_interpretation"] = {e: C.accuracy_interpretation(v) for e, v in diag["outcome_semantics"].items()}
    for k, v in diag.items():
        atomic_write_json(rd / f"{k}.json", v)
    print("[reanalysis] regenerating statistics, reports and the strict audit ...", flush=True)
    out = refinalize(target)
    aggregate(out["ctx"], out["results"], suite="main_paper")
    restore_progress(parent, target)
    after = tree_fingerprints(parent)
    unchanged = before == after
    diff = write_diff(parent, target)
    atomic_write_json(rd / "diff_vs_original.json", diff)
    prov = {"reanalysis_of": parent.name, "parent_path": str(parent), "version": version,
            "correction_version": CORRECTION_VERSION, "new_model_inference": False, "physical_execution": False,
            "parent_fingerprint_digest_before": digest(before), "parent_fingerprint_digest_after": digest(after),
            "parent_unchanged": unchanged, "parent_files": len(before),
            "parent_source_identity": read_json(parent / "source_identity.json"),
            "corrected_implementation": impl, "corrected_implementation_digest": digest(impl),
            "corrections": CORRECTIONS, "record_corrections": counts, "recomputed": {e: rec[e] for e in rec},
            "recomputed_note": "E05b and E06 records in this directory were computed by the corrected implementation "
                               "(run_id = this reanalysis); every other record was executed by the original campaign "
                               "under the original source, and only its derived fields listed in `correction` differ",
            "e02f": "E02F records are the original analysis (fidelity code unchanged); the reconciliation and "
                    "decomposition are in reanalysis/fidelity.json"}
    atomic_write_json(rd / "provenance.json", prov)
    atomic_write_json(rd / "parent_fingerprints.json", before)
    (target / "REANALYSIS.md").write_text(report_md(prov, diff, diag))
    print(f"[reanalysis] parent unchanged: {unchanged}; audit {diff['audit']['corrected']} -> {target}", flush=True)
    if not unchanged:
        raise SystemExit("parent run changed during the reanalysis: investigate before using these results")
    return target


def report_md(prov: dict, diff: dict, diag: dict) -> str:
    a = diff["audit"]
    L = [f"# Reanalysis of `{prov['reanalysis_of']}` ({prov['version']})", "",
         "Corrected analysis of the completed SMALL PILOT campaign (development split). No model inference and no "
         "physical execution were performed. The original run is untouched "
         f"(parent fingerprints verified unchanged: **{prov['parent_unchanged']}**, {prov['parent_files']} files).", "",
         "The original experiments were executed under the original source; only the derived fields listed in each "
         "record's `correction` and the recomputed CPU analyses (E05b, E06) come from the corrected implementation.",
         "", "## Corrections applied to stored records", "", "| Correction | Records | Reason |", "|---|---:|---|"]
    L += [f"| {k} | {prov['record_corrections'].get(k, 0)} | {v} |" for k, v in prov["corrections"].items()]
    L += ["", "## Audit", "", f"- original: {a['original']}; failures: {a['original_failures'] or 'none'}",
          f"- corrected: {a['corrected']}; failures: {a['corrected_failures'] or 'none'}",
          f"- corrected warnings: {a['corrected_warnings'] or 'none'}", "", "## Primary endpoints (corrected)", ""]
    for k, v in (diff["primary_endpoints"]["corrected"] or {}).items():
        L.append(f"- **{k}**: {json.dumps(v, default=str)}")
    L += ["", "## Factorial (original vs corrected)", ""]
    for eid in sorted(set(diff["factorial"]["original"]) | set(diff["factorial"]["corrected"])):
        L.append(f"- {eid} original: `{json.dumps(diff['factorial']['original'].get(eid), default=str)}`")
        L.append(f"- {eid} corrected: `{json.dumps(diff['factorial']['corrected'].get(eid), default=str)}`")
    acc = diag["accounting"]
    L += ["", "## Accounting", "", f"- identity: `{json.dumps(acc['identity'])}`",
          f"- monitor: `{json.dumps(acc['monitor'])}`", f"- discrepancy: `{json.dumps(acc['monitor_discrepancy'])}`",
          f"- rule: {acc['accounting_rule']}", "", "## Diagnostics", "",
          "See `reanalysis/*.json`: outcome_semantics, failure_decomposition, deadline_pressure, starvation, divergence, "
          "accounting, fidelity, e06_coverage, e05b_agent_plan_inventory, diff_vs_original, provenance.", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Versioned reanalysis of a completed campaign (never modifies it).")
    p.add_argument("--parent", required=True, help="completed run directory or run id")
    p.add_argument("--version", default="v1")
    p.add_argument("--fidelity-draws", type=int, default=20)
    a = p.parse_args(argv)
    parent = Path(a.parent)
    if not parent.is_dir():
        parent = REPO / "outputs" / "parsec_vl" / "icaps2027-agentic-experiments" / a.parent
    if not (parent / "resolved_config.yaml").is_file():
        raise SystemExit(f"{parent} is not a run directory")
    target = reanalyse(parent, a.version, fidelity_draws=a.fidelity_draws)
    audit = read_json(target / "audits" / "run_audit.json") or {}
    return 1 if audit.get("failed") else 0


if __name__ == "__main__":
    sys.exit(main())
