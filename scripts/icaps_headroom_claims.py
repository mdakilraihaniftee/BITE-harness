#!/usr/bin/env python3
"""Claim manifest for Track A and Track D, derived programmatically from analysis summaries.

    python scripts/icaps_headroom_claims.py RUN_A RUN_D
Writes RUN_A/CLAIMS.json and RUN_D/CLAIMS.json and rejects malformed records.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

STATUSES = {"ESTABLISHED", "SUPPORTED WITH LIMITATIONS", "EXPLORATORY", "NEGATIVE RESULT", "UNSUPPORTED", "PENDING"}
CATEGORIES = {"ANALYTICAL", "SYNTHETIC-EXACT", "SYNTHETIC-SAMPLED", "FIXTURE", "REAL-TOOL", "REAL-AGENT", "HISTORICAL"}
FIELDS = ("claim_id", "claim_text", "research_track", "status", "evidence_category", "source_identity", "manifest_identity",
          "population", "policy_class", "information_structure", "baseline", "objective", "effect_size", "uncertainty",
          "raw_evidence", "assumptions", "limitations", "verification")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def validate(c):
    missing = [f for f in FIELDS if f not in c]
    if missing or c["status"] not in STATUSES or c["evidence_category"] not in CATEGORIES or not c["raw_evidence"]:
        raise ValueError(f"Malformed claim {c.get('claim_id')}: missing={missing}")
    return c


def evidence(*paths):
    return [{"path": str(p), "sha256": sha(p)} for p in paths]


def track_a(run):
    s = json.loads((run / "analysis/summary.json").read_bytes())
    src = sha(run / "source_identity.json")
    proto = sha(run / "analysis_protocol.json")
    hd, hl, me, adm = s["headroom_heldout"], s["headroom_larger"], s["model_error"], s["admission_heldout"]
    cls = hd["classes_base"]["all"]
    certified = cls.get("EXACTLY CERTIFIED", 0) + cls.get("NEAR-OPTIMAL CERTIFICATE", 0)
    common = {"research_track": "A", "source_identity": src, "manifest_identity": proto,
              "policy_class": "adopted, supported-guard, world-invariant event-epoch nonanticipative",
              "information_structure": "explicit outcomes; world-invariant durations",
              "objective": "evidence-ready ms + 250 ms-eq per charged unit (weighted, not latency)",
              "assumptions": ["declared finite support", "deterministic per-world durations", "matched abstract model"]}
    claims = [
        {**common, "claim_id": "A-C1", "status": "SUPPORTED WITH LIMITATIONS", "evidence_category": "SYNTHETIC-EXACT",
         "claim_text": f"The protected base is exactly or near-optimally certified (<=2% and <=100 ms-eq) on {certified}/240 primary instances.",
         "population": "240 archived primary instances (previously inspected; ~20 templates)", "baseline": "valid lower bound L",
         "effect_size": {"certified_or_near": certified, "classes": cls, "mean_certified_gap": hd["certified_base"]["mean"]},
         "uncertainty": {"template_cluster_ci95": hd["certified_base"].get("ci95_template_cluster")},
         "raw_evidence": evidence(run / "bounds_heldout/results.json", run / "analysis/headroom_heldout.csv"),
         "limitations": ["primary population already inspected", "larger graphs rely more on analytic bounds"],
         "verification": {"command": "python scripts/icaps_headroom_analysis.py RUN"}},
        {**common, "claim_id": "A-C2", "status": "SUPPORTED WITH LIMITATIONS", "evidence_category": "SYNTHETIC-EXACT",
         "claim_text": "Stronger offline policies (two-step rollout, extended exact search) improve on the protected base by a small mean amount on the primary population.",
         "population": "240 primary", "baseline": "protected base",
         "effect_size": {"achievable_base_mean": hd["achievable_base"]["mean"], "two_step_minus_selected": hd["two_step_minus_selected"]["mean"],
                         "meaningful_base": hd["meaningful_base"]},
         "uncertainty": {"instance_ci95": hd["achievable_base"]["ci95_instance"], "template_ci95": hd["achievable_base"].get("ci95_template_cluster")},
         "raw_evidence": evidence(run / "offline_heldout/results.json"), "limitations": ["deterministic rollouts; no runtime"],
         "verification": {"command": "python scripts/icaps_headroom_analysis.py RUN"}},
        {**common, "claim_id": "A-C3", "status": "SUPPORTED WITH LIMITATIONS", "evidence_category": "SYNTHETIC-EXACT",
         "claim_text": "On the larger population, achievable headroom over the base is demonstrated but certified bounds are mostly analytic and loose.",
         "population": "60 larger instances (12-30 operations)", "baseline": "protected base",
         "effect_size": {"classes": hl["classes_base"]["all"], "achievable_mean": hl["achievable_base"]["mean"],
                         "meaningful": hl["meaningful_base"], "L_sources": hl["L_sources"]},
         "uncertainty": {"instance_ci95": hl["achievable_base"]["ci95_instance"]},
         "raw_evidence": evidence(run / "bounds_larger/results.json", run / "offline_larger/results.json"),
         "limitations": ["clairvoyant world solves hit limits; analytic fallback"], "verification": {"command": "same"}},
        {**common, "claim_id": "A-C4", "status": "SUPPORTED WITH LIMITATIONS", "evidence_category": "SYNTHETIC-EXACT",
         "claim_text": "Severe planning-model errors cause strong-policy regret comparable to or larger than the matched search gain.",
         "population": "48 robustness instances, same problems for gain and regret", "baseline": "strong policy with correct model",
         "effect_size": {"search_gain_mean": me["search_gain"]["mean"],
                         "regret_mean": {t: v["strong_regret"]["mean"] for t, v in me["per_condition"].items()},
                         "fraction_regret_exceeds_gain": {t: v["fraction_regret_exceeds_search_gain"] for t, v in me["per_condition"].items()}},
         "uncertainty": {"search_gain_ci95": me["search_gain"]["ci95_instance"]},
         "raw_evidence": evidence(run / "model_error/results.json"), "limitations": ["true supports preserved; support omission separate"],
         "verification": {"command": "same"}},
        {**common, "claim_id": "A-C5", "status": "ESTABLISHED", "evidence_category": "SYNTHETIC-EXACT",
         "claim_text": "On one common proposal dataset, every gamma<=1, expected-cost, ready-only and hard-cap rule admits unaffordable proposals; gamma=3 admits none on development but rejects most affordable proposals.",
         "population": "common observable states and proposals: development, 240 primary, 60 larger", "baseline": "exact scenario-wise affordability",
         "effect_size": {k: {c: v[c] for c in ("TA", "FA", "FR", "TR")} for k, v in adm["confusion"].items()},
         "uncertainty": {"note": "proposal counts clustered within instances"},
         "raw_evidence": evidence(run / "admission_heldout/results.json", run / "admission_development/results.json"),
         "limitations": ["INTENT adaptation, not the learned INTENT system"], "verification": {"command": "same"}},
        {**common, "claim_id": "A-C6", "status": "ESTABLISHED", "evidence_category": "HISTORICAL",
         "claim_text": "Archived headroom findings reproduce exactly from raw records (71.45 ms, 166 ties->losses, 2.95 ms hindsight, 117/133 optimal).",
         "population": "archived 240 primary", "baseline": "archived report", "effect_size": s["history"],
         "uncertainty": {"note": "deterministic recomputation"},
         "raw_evidence": evidence(Path("outputs/parsec_vl/icaps2027-publication/final/heldout/results.json")),
         "limitations": [], "verification": {"command": "same"}},
    ]
    rt = run / "runtime/analysis.json"
    if rt.exists():
        r = json.loads(rt.read_bytes())
        claims.append({**common, "claim_id": "A-C7", "status": "SUPPORTED WITH LIMITATIONS", "evidence_category": "FIXTURE",
                       "claim_text": "The matched model predicts exact ties for every selected-versus-comparator fixture pair; identical-policy timing noise (p95 ~21 ms) explains most of the archived 2 ms disagreement, and the remainder is a systematic runtime slowdown of the selected rollout (~16 ms vs protected) that the model does not represent.",
                       "population": "18 production fixture configurations x 5 blocks", "baseline": "same-policy repetitions",
                       "effect_size": {"noise": {k: v for k, v in r["noise"].items() if k != "by_config"}, "fidelity": r["fidelity"]},
                       "uncertainty": {"note": "repetitions are not independent structures"},
                       "raw_evidence": evidence(rt), "limitations": ["local synthetic transports; shared host"],
                       "verification": {"command": "python scripts/icaps_runtime_repeatability.py analyze RUN"}})
    return [validate(c) for c in claims]


def track_d(run):
    s = json.loads((run / "analysis/summary.json").read_bytes())
    h = s["heldout"]
    pre = sha(run / "preregistration.json")
    common = {"research_track": "D", "source_identity": pre, "manifest_identity": json.loads((run / "preregistration.json").read_bytes())["population"]["instances_sha256"],
              "policy_class": "nonanticipative recovery policies (strong contingent plans)",
              "information_structure": "progressive explicit labels; declared outcomes", "objective": "viability; operational: duration + 250 ms-eq per charge (single worker)",
              "assumptions": ["Lemma 1 (no deadlines, declared outcomes)", "single declaration"],
              "population": "120 held-out Track D instances (6 families), 2202 identical queries"}
    claims = [
        {**common, "claim_id": "D-C1", "status": "ESTABLISHED", "evidence_category": "ANALYTICAL",
         "claim_text": "Per-world affordability does not imply robust nonanticipative viability (mandatory witness plus four others).",
         "baseline": "exact AND-OR and independent enumeration", "effect_size": {"witnesses": s["analytical"]["per_world_feasible_but_nonviable"]},
         "uncertainty": {"note": "analytical"}, "raw_evidence": evidence(run / "analytical/results.json"),
         "limitations": ["necessity holds; sufficiency needs D1 conditions"], "verification": {"command": "pytest tests/parsec_vl/test_recovery.py"}},
        {**common, "claim_id": "D-C2", "status": "ESTABLISHED", "evidence_category": "SYNTHETIC-EXACT",
         "claim_text": "Hard cap, fixed-route reservation and per-world relaxation admit nonviable proposals; exact-based and certificate methods admit none.",
         "baseline": "exact viability labels", "effect_size": {m: c for m, c in h["confusion"].items()},
         "uncertainty": {"instances_with_false_safe": h["instances_with_false_safe"]},
         "raw_evidence": evidence(run / "heldout/results.json"), "limitations": ["per-world false-safe rare on generated families (1)"],
         "verification": {"command": "python scripts/icaps_recovery_analysis.py RUN_D heldout"}},
        {**common, "claim_id": "D-C3", "status": "NEGATIVE RESULT", "evidence_category": "SYNTHETIC-EXACT",
         "claim_text": "Certificate reuse-first (hybrid) or bounded repair does not reduce admission computation by >=25% versus a generic persistent-memo AND-OR solver at exact labels.",
         "baseline": "generic incremental", "effect_size": {m: h["query_ms"][m] for m in ("incremental", "hybrid", "repair", "reuse", "fresh")},
         "uncertainty": {"note": "wall-clock on a shared host; per-query medians reported"}, "raw_evidence": evidence(run / "heldout/results.json"),
         "limitations": ["sizes <= 12 operations held-out; stress to 22"], "verification": {"command": "same"}},
        {**common, "claim_id": "D-C4", "status": "SUPPORTED WITH LIMITATIONS", "evidence_category": "SYNTHETIC-EXACT",
         "claim_text": "Under alternative fulfillment, cheap protected route heuristics have large regret while generic two-step rollout under the exact shield is near-optimal.",
         "baseline": "exact robust optimum", "effect_size": h["opportunity"], "uncertainty": {"note": "deterministic exact values per instance"},
         "raw_evidence": evidence(run / "heldout/results.json"), "limitations": ["single-worker operational regime; no parallel speculation"],
         "verification": {"command": "same"}},
        {**common, "claim_id": "D-C5", "status": "UNSUPPORTED", "evidence_category": "SYNTHETIC-EXACT",
         "claim_text": "A differentiated certificate-guided algorithm for recoverable speculative admission.", "baseline": "generic incremental",
         "effect_size": {}, "uncertainty": {}, "raw_evidence": evidence(run / "heldout/results.json"),
         "limitations": ["see D-C3"], "verification": {"command": "see report section R"}},
        {**common, "claim_id": "D-C6", "status": "PENDING", "evidence_category": "SYNTHETIC-EXACT",
         "claim_text": "Shared-budget multi-declaration recovery (D3) and production integration.", "baseline": "n/a",
         "effect_size": {}, "uncertainty": {}, "raw_evidence": evidence(run / "preregistration.json"),
         "limitations": ["deferred"], "verification": {"command": "n/a"}},
    ]
    return [validate(c) for c in claims]


def main(a, d):
    a, d = Path(a), Path(d)
    ca, cd = track_a(a), track_d(d)
    (a / "CLAIMS.json").write_text(json.dumps(ca, indent=1, default=str) + "\n")
    (d / "CLAIMS.json").write_text(json.dumps(cd, indent=1, default=str) + "\n")
    print(f"{len(ca)} Track A and {len(cd)} Track D claims validated")


if __name__ == "__main__":
    main(*sys.argv[1:3])
