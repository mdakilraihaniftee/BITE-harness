#!/usr/bin/env python3
"""Independent numerical audit of Track A and Track D principal results (§178).

    python scripts/audit_icaps_headroom.py RUN_A RUN_D

Reconstructs principal quantities directly from raw checkpoint files with its
own code (no import of the analysis or report modules) and cross-checks them
against analysis/summary.json and CLAIMS.json. Writes RUN_A/audit.json and
exits nonzero on any discrepancy.
"""

from __future__ import annotations

import glob
import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "outputs/parsec_vl/icaps2027-publication/final"
TOL = 1e-6


def raw(path_glob):
    out = {}
    for path in sorted(glob.glob(str(path_glob))):
        if "failure" in path:
            continue
        rec = json.loads(Path(path).read_bytes())
        out[rec["instance"]] = rec["result"]
    return out


def fr(x):
    return Fraction(x) if isinstance(x, str) else Fraction(x).limit_denominator(10**9)


def archive_rows(population):
    return {r["name"]: r for r in json.loads((ARCHIVE / population / "results.json").read_bytes())["results"]}


def lower(bound, arch):
    values = [fr(bound["analytic"]), fr(bound["clairvoyant"])]
    if bound["root_shared"]["value"] is not None:
        values.append(fr(bound["root_shared"]["value"]))
    exact = None
    for label in ("private", "adopted"):
        ext = bound.get(f"{label}_extended") or {}
        if ext.get("objective"):
            values.append(fr(ext["objective"]))
            exact = fr(ext["objective"]) if label == "adopted" else exact
        if arch and arch["rows"][label].get("status") == "EXACT":
            values.append(fr(arch["rows"][label]["objective_fraction"]))
            exact = fr(arch["rows"][label]["objective_fraction"]) if label == "adopted" else exact
    fallback = any(w["status"] != "EXACT" for w in bound["worlds"].values())
    return max(values), exact, fallback


def upper(arch, offline):
    values = []
    for p in ("base", "wait", "lookahead", "conventional", "generic", "complete", "short", "anytime", "selected", "fixed"):
        row = arch["rows"].get(p)
        if row and row.get("completion") == 1 and row.get("objective_ms") is not None:
            values.append(fr(row["objective_fraction"]) if row.get("objective_fraction") else fr(row["objective_ms"]))
    for v in offline.values():
        if v.get("objective"):
            values.append(fr(v["objective"]))
    if arch["rows"].get("adopted", {}).get("status") == "EXACT":
        values.append(fr(arch["rows"]["adopted"]["objective_fraction"]))
    return min(values)


def classes(run, population, use_archive_exact):
    arch = archive_rows(population)
    bounds = raw(run / f"bounds_{population}/raw/*.json")
    offline = raw(run / f"offline_{population}/raw/*.json")
    counts, violations = {}, 0
    for name, rec in arch.items():
        low, exact, fallback = lower(bounds[name], rec if use_archive_exact else None)
        up = upper(rec, offline[name]["rows"])
        j = fr(rec["rows"]["base"]["objective_fraction"])
        if exact is not None and (low > exact or up < exact - Fraction(1, 10**6)):
            violations += 1
        gap = float(j - low)
        if gap <= TOL:
            c = "EXACTLY CERTIFIED"
        elif gap <= 0.02 * float(j) and gap <= 100:
            c = "NEAR-OPTIMAL CERTIFICATE"
        elif float(j - up) > TOL:
            c = "IMPROVEMENT DEMONSTRATED"
        elif fallback or exact is None:
            c = "REFERENCE LIMIT REACHED"
        else:
            c = "REFERENCE TOO LOOSE"
        counts[c] = counts.get(c, 0) + 1
    return counts, violations


def main(run_a, run_d):
    A, D = Path(run_a), Path(run_d)
    sa = json.loads((A / "analysis/summary.json").read_bytes())
    sd = json.loads((D / "analysis/summary.json").read_bytes())
    checks = []

    def check(name, mine, reported, tol=1e-6):
        if isinstance(mine, dict):
            ok = mine == reported
        else:
            ok = reported is not None and abs(float(mine) - float(reported)) <= tol * max(1, abs(float(mine)))
        checks.append({"check": name, "audit": mine, "reported": reported, "ok": ok})

    for pop, use in (("heldout", True), ("larger", False)):
        counts, violations = classes(A, pop, use)
        check(f"{pop}: base headroom classes", counts, sa[f"headroom_{pop}"]["classes_base"]["all"])
        check(f"{pop}: bound violations", violations, 0)

    held = archive_rows("heldout")
    gain = [h["rows"]["base"]["total_serial_ms"] - h["rows"]["selected"]["total_serial_ms"] for h in held.values()]
    check("hindsight base|selected (serialized, ms-eq)", sum(max(0, g) for g in gain) / len(gain),
          sa["hindsight_heldout"]["base_vs_selected"]["mean_improvement_over_base"])
    op = [h["rows"]["base"]["objective_ms"] - h["rows"]["selected"]["objective_ms"] for h in held.values()]
    check("archived operational improvement", sum(op) / len(op), sa["history"]["operational_improvement"])

    me = raw(A / "model_error/raw/*.json")
    g = [r["rows"]["correct"]["base"]["objective_ms"] - r["rows"]["correct"]["strong"]["objective_ms"] for r in me.values()]
    check("model error: matched search gain mean", sum(g) / len(g), sa["model_error"]["search_gain"]["mean"])
    j = [r["rows"]["joint"]["strong"]["objective_ms"] - r["rows"]["correct"]["strong"]["objective_ms"] for r in me.values()]
    check("model error: joint regret mean", sum(j) / len(j), sa["model_error"]["per_condition"]["joint"]["strong_regret"]["mean"])
    incomplete = sum(r["rows"][t][p]["completion"] != 1 for r in me.values() for t in r["rows"] for p in r["rows"][t])
    check("model error: incomplete runs", incomplete, 0)

    adm = raw(A / "admission_heldout/raw/*.json")
    for rule in ("hard", "expected", "risk_3", "summed", "robust"):
        fa = sum(st["counts"].get(f"{rule}:FA", 0) for r in adm.values() for st in r["dataset"]["rows"])
        check(f"admission held-out {rule} unsafe admissions", fa, sa["admission_heldout"]["confusion"][rule]["FA"])

    off = raw(A / "offline_heldout/raw/*.json")
    check("offline held-out: one-step deadlines", sum(r["rows"]["one_step_generous"]["deadlines"] for r in off.values()), 0)
    check("offline held-out: two-step incomplete decisions", sum(r["rows"]["two_step"]["incomplete_decisions"] for r in off.values()), 0)
    offl = raw(A / "offline_larger/raw/*.json")
    larger_deadlines = sum(r["rows"]["one_step_generous"]["deadlines"] for r in offl.values())
    larger_incomplete = sum(r["rows"].get("two_step", {}).get("incomplete_decisions", 0) for r in offl.values())
    checks.append({"check": "offline larger: one-step deadlines / two-step incomplete (reported, not a pass condition)",
                   "audit": [larger_deadlines, larger_incomplete], "reported": "recorded", "ok": True})

    rt = json.loads((A / "runtime/analysis.json").read_bytes())
    diffs = sorted(abs(p["signed_later_minus_earlier"]) for p in rt["same_policy_pairs"])
    tau = diffs[min(len(diffs) - 1, int(round(0.95 * (len(diffs) - 1))))]
    check("runtime global tau (p95)", tau, rt["noise"]["tau_global_p95"])

    dh = raw(D / "heldout/raw/*.json")
    for m in ("hard", "fixed_route", "per_world", "incremental", "reuse", "hybrid"):
        fa = 0
        for r in dh.values():
            for s in r.get("sequences", []):
                for q in s["queries"]:
                    got = q[m] is True or q[m] == "CERTIFIED_ADMISSIBLE"
                    fa += got and q["exact"] != "CERTIFIED_ADMISSIBLE"
        check(f"Track D held-out {m} false-safe", fa, sd["heldout"]["confusion"][m].get("FA", 0))
    times = [q["incremental_ms"] for r in dh.values() for s in r.get("sequences", []) for q in s["queries"]]
    check("Track D held-out incremental mean ms", sum(times) / len(times), sd["heldout"]["query_ms"]["incremental"]["mean"])
    reuse_fr = sum(1 for r in dh.values() for s in r.get("sequences", []) for q in s["queries"]
                   if q["exact"] == "CERTIFIED_ADMISSIBLE" and q["reuse"] != "CERTIFIED_ADMISSIBLE")
    check("Track D held-out reuse viable rejected", reuse_fr, sd["heldout"]["confusion"]["reuse"].get("FR", 0))

    for path in (A / "CLAIMS.json", D / "CLAIMS.json"):
        if path.exists():
            claims = json.loads(path.read_bytes())
            for c in claims:
                for ev in c["raw_evidence"]:
                    p = Path(ev["path"])
                    p = p if p.is_absolute() else ROOT / p
                    import hashlib
                    ok = p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == ev["sha256"]
                    checks.append({"check": f"claim {c['claim_id']} evidence hash {ev['path']}", "audit": ok, "reported": True, "ok": ok})
    bad = [c for c in checks if not c["ok"]]
    (A / "audit.json").write_text(json.dumps({"checks": checks, "discrepancies": len(bad)}, indent=1, default=str) + "\n")
    for c in checks:
        print(("OK  " if c["ok"] else "FAIL") + f" {c['check']}: audit={c['audit']} reported={c['reported']}")
    print(f"{len(checks)} checks, {len(bad)} discrepancies")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
