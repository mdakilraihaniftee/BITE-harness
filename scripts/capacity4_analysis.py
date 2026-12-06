"""Phase 4 numerical freeze and reconciliation against Phase 3 r2.

Reads only stage results of the Phase 4 run (and the retained r2 run for the
comparison) and writes:
  RUN/FINAL_NUMBERS_FREEZE.json      every headline number with its source
  RUN/audits/reconciliation.json     per-record Phase 3 r2 vs Phase 4 differences
  RUN/tables/*.md                    Phase 4 tables
Also runs the Phase 3 exhibit pipeline on the Phase 4 run (NUMBERS_FREEZE.json,
tables, figures) so all inherited exhibits are regenerated from Phase 4 data.

Usage: python scripts/capacity4_analysis.py --out RUN
"""

import argparse
import copy
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
R2 = ROOT / "outputs/parsec_vl/icaps2027-capacity/additional-phase3-20261205-r2"
P2H = ROOT / "outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r3/historical-reconciliation/results.json"
CONF = ("tiny", "interaction", "broad")
ARMS = ("X6", "X7", "LD", "LE", "X9", "X10", "X11", "B4", "LB", "robust_root", "robust_X11")


def q(x):
    if x is None or isinstance(x, (dict, list, bool)):
        return None
    if x in ("inf", float("inf")):
        return None
    try:
        return Q(str(x))
    except (ValueError, ZeroDivisionError):
        return None


def gt(a, b):
    a, b = q(a), q(b)
    return a is not None and b is not None and a > b


def rows(run, name):
    p = run / name / "results.json"
    return json.loads(p.read_text())["rows"] if p.exists() else []


def aggregate(run):
    """The independent planner's aggregate (diagnostics_phase3/aggregate.py) on a run's own rows."""
    rs, pops = [], {}
    for s in CONF:
        rs.extend(r for r in rows(run, s) if r.get("status") == "EVALUATED")
        pops.update({r["id"]: r for r in json.loads((run / "populations" / f"{s}.json").read_text())})
    out = {}
    groups = [("all", rs)] + [(s, [r for r in rs if r["id"].startswith(s + "-")]) for s in ("tiny", "int", "broad")] + \
        [(s, [r for r in rs if pops[r["id"]]["origin"] == s]) for s in ("sampled", "structured")]
    for tag, rr in groups:
        g = [r for r in rr if q(r["X6"]) < q(r["expected_optimum"])]
        out[tag] = {"n": len(rr), "gaps": len(g), "arms": {
            k: {"strict": sum(q(r[k]) > q(r["X6"]) for r in rr),
                "closed": sum(q(r[k]) == q(r["expected_optimum"]) for r in g),
                "material_including_closed": sum(2 * (q(r[k]) - q(r["X6"])) >= q(r["expected_optimum"]) - q(r["X6"])
                                                 for r in g)} for k in ("X7", "X9", "X11")}}
    keys, struct = defaultdict(list), set()
    for r in rs:
        p = copy.deepcopy(pops[r["id"]]["problem"])
        g = p["model"]
        g.pop("identity", None)
        for o in g["operations"]:
            o.pop("identity", None)
        keys[json.dumps(p, sort_keys=True)].append(r["id"])
        k = (tuple((tuple(o["parents"]), tuple(tuple(x) for x in o["guard"]), o["speculative"]) for o in g["operations"]),
             tuple(g["backbone"]), tuple(tuple(w["required"]) for w in g["worlds"]),
             tuple(tuple(d) for d in p["demands"]), tuple(p["capacities"]), p["dispatch"],
             tuple(tuple((w["durations"][i], w["outcomes"][i]) == (v["durations"][i], v["outcomes"][i])
                         for i in g["backbone"]) for w in g["worlds"] for v in g["worlds"]))
        struct.add(k)
    out["numeric_models_without_names"] = len(keys)
    out["duplicate_groups"] = [v for v in keys.values() if len(v) > 1]
    out["labelled_structure_keys"] = len(struct)
    out["robust"] = {"old_gaps": sum(q(r["robust_root"]) < q(r["robust_optimum"]) for r in rs),
                     "strict": sum(q(r["robust_X11"]) > q(r["robust_root"]) for r in rs),
                     "closed": sum(q(r["robust_X11"]) == q(r["robust_optimum"]) and q(r["robust_root"]) <
                                   q(r["robust_optimum"]) for r in rs)}
    out["cuts"] = {"generated": sum(r["cuts_generated"] for r in rs), "validated": sum(r["cuts_validated"] for r in rs),
                   "confirmed": sum(r["cut_validation"].get("CONFIRMED", 0) for r in rs),
                   "invalid": sum(r["cut_validation"].get("INVALID", 0) for r in rs),
                   "limit": sum(r["cut_validation"].get("LIMIT", 0) for r in rs),
                   "certificates": sum(r["certificates_verified"] for r in rs),
                   "certificates_rejected": sum(r.get("certificates_rejected") or 0 for r in rs)}
    ev = rs
    both = [r for r in ev if q(r.get("X10")) is not None and q(r.get("LE")) is not None]
    b4 = [r for r in ev if q(r.get("B4")) is not None and q(r.get("LE")) is not None and not r.get("B4_full_problem")]
    out["baselines"] = {"X10_models": len(both), "LE>X10": sum(gt(r["LE"], r["X10"]) for r in both),
                        "X10>LE": sum(gt(r["X10"], r["LE"]) for r in both),
                        "B4_models_three_plus": len(b4), "LE>B4": sum(gt(r["LE"], r["B4"]) for r in both),
                        "B4>LE": sum(gt(r["B4"], r["LE"]) for r in both),
                        "LE>B4_all": sum(gt(r["LE"], r["B4"]) for r in ev),
                        "B4>LE_all": sum(gt(r["B4"], r["LE"]) for r in ev)}
    fam = defaultdict(lambda: {"n": 0, "gaps": 0, "X11_closed": 0, "X11_material": 0, "X9_material": 0})
    for r in rs:
        f = r.get("family") or "-"
        x = fam[f]
        x["n"] += 1
        if q(r["X6"]) < q(r["expected_optimum"]):
            x["gaps"] += 1
            x["X11_closed"] += q(r["X11"]) == q(r["expected_optimum"])
            x["X11_material"] += 2 * (q(r["X11"]) - q(r["X6"])) >= q(r["expected_optimum"]) - q(r["X6"])
            x["X9_material"] += 2 * (q(r["X9"]) - q(r["X6"])) >= q(r["expected_optimum"]) - q(r["X6"])
    out["families"] = dict(fam)
    return out


def compare_confirmatory(run):
    diff, same, n = [], Counter(), 0
    for s in CONF:
        old = {r["id"]: r for r in rows(R2, s)}
        for r in rows(run, s):
            n += 1
            o = old.get(r["id"], {})
            if r.get("status") != o.get("status"):
                diff.append({"id": r["id"], "field": "status", "r2": o.get("status"), "p4": r.get("status")})
                continue
            if r.get("status") != "EVALUATED":
                same["status_only"] += 1
                continue
            for k in ("expected_optimum", "robust_optimum") + ARMS:
                if q(r.get(k)) == q(o.get(k)):
                    same[k] += 1
                else:
                    diff.append({"id": r["id"], "field": k, "r2": o.get(k), "p4": r.get(k)})
    return {"attempted": n, "identical_by_field": dict(same), "differences": diff}


def historical(run):
    hh = rows(run, "historical")
    old = {r["id"]: r for r in rows(R2, "historical")}
    lim2 = [i for i, r in old.items() if str(r.get("status", "")).startswith("LIMIT")]
    ev = [r for r in hh if r.get("status") == "EVALUATED"]
    out = {"attempted": len(hh), "evaluated": len(ev),
           "process_limited": [r["id"] for r in hh if str(r.get("status", "")).startswith("LIMIT")],
           "unsupported": [r["id"] for r in hh if r.get("status") == "UNSUPPORTED"],
           "errors": [r.get("id") for r in hh if r.get("status") == "ERROR"],
           "previously_limited": lim2,
           "previously_limited_now": {i: next((r.get("status") for r in hh if r["id"] == i), None) for i in lim2},
           "improves_lower": [r["id"] for r in hh if r.get("improves_lower")],
           "closes_interval": [r["id"] for r in hh if r.get("closes_interval")],
           "violations": [r["id"] for r in hh if r.get("violation")],
           "X10_status": dict(Counter(str(r.get("X10_status")) for r in ev)),
           "component_rows": dict(Counter((r.get("component_status") or {}).get("row", "-") for r in ev))}
    for r in hh:
        if r["id"] == "closeout-fresh-031":
            out["closeout_fresh_031"] = {k: r.get(k) for k in ("lower", "new_lower", "upper", "X11", "X6", "known",
                                                                "improves_lower", "status", "phase3_lower")
                                         if k in r}
            out["closeout_fresh_031_all_numeric"] = {k: v for k, v in r.items() if isinstance(v, (str, int))
                                                     and q(v) is not None}
    return out


def historical_trust():
    d = json.loads(P2H.read_text())["rows"]
    cat = Counter()
    per = []
    for r in d:
        c = []
        if r.get("physical_replay_status") == "ORIGINAL_POLICY_FEASIBILITY_VERIFIED":
            c.append("ORIGINAL_POLICY_REPLAYED")
        if r.get("lower_bound_provenance") == "CAPACITY_RELAXATION":
            c.append("LOWER_BOUND_RECOMPUTED")
        if r.get("known_optimum_verification_status") == "REVERIFIED_BY_EXACT_ORIGINAL_REFERENCE":
            c.append("EXACT_REFERENCE_REPRODUCED")
        if r.get("known_optimum_verification_status") == "ARCHIVE_PROVENANCE_ONLY":
            c.append("KNOWN_VALUE_ARCHIVE_PROVENANCE")
        if r.get("stored_interval_exact"):
            c.append("MATCHING_ORIGINAL_INTERVAL")
        if r.get("stored_interval_exact") and r.get("lower_bound_provenance") == "CAPACITY_RELAXATION":
            c.append("SELF_CONTAINED_OPTIMALITY_CERTIFICATE")
        if not r.get("stored_interval_exact") and r.get("known_optimal_value") is None:
            c.append("UNRESOLVED")
        for x in c:
            cat[x] += 1
        per.append({"id": r["id"], "categories": c})
    known = sum(1 for r in d if r.get("known_optimal_value") is not None)
    return {"records": len(d), "categories": dict(cat), "known_optimal_value": known,
            "previously_known_optimum_flag": sum(1 for r in d if r.get("previously_known_optimum")),
            "matching_intervals": sum(1 for r in d if r.get("stored_interval_exact")),
            "positive_width": sum(1 for r in d if not r.get("stored_interval_exact")),
            "archive_only": sum(1 for r in d if r.get("known_optimum_verification_status") == "ARCHIVE_PROVENANCE_ONLY"),
            "no_exact_value": sum(1 for r in d if not r.get("stored_interval_exact") and r.get("known_optimal_value") is None),
            "verification_status": dict(Counter(str(r.get("known_optimum_verification_status")) for r in d)),
            "per_record": per}


def symbolic(run):
    sy = rows(run, "symbolic")
    props = [r for r in sy if str(r.get("property", "")).startswith("V")]
    ctr = [r for r in sy if str(r.get("property", "")).startswith("CONTROL")]
    witness_recs = [r for r in sy if r.get("structure")]
    out = {"rows": len(sy), "theorem_property": dict(Counter(r["answer"] for r in props)),
           "controls": dict(Counter(r["answer"] for r in ctr)),
           "by_property": {p: dict(Counter(r["answer"] for r in props if r["property"] == p))
                           for p in sorted({r["property"] for r in props})},
           "controls_by_property": {p: dict(Counter(r["answer"] for r in ctr if r["property"] == p))
                                    for p in sorted({r["property"] for r in ctr})},
           "structures": len({r.get("structure") for r in witness_recs}),
           "structure_keys": len({r.get("structure_key") for r in sy if r.get("structure_key")}),
           "v16_phase3_encoding": dict(Counter(r["answer"] for r in props if r["property"] == "V16")),
           "v16_excluded_theorem_property": dict(Counter(r["answer"] for r in props if r["property"] != "V16"))}
    v = rows(run, "v16_rerun")
    out["v16_repaired_rerun"] = dict(Counter(r.get("answer") for r in v))
    s4 = {r["id"]: r["rows"] for r in rows(run, "symbolic4")}
    out["phase4_targeted"] = {k: [(x.get("structure") or x.get("id"), x.get("property"), x.get("answer")) for x in vv]
                              for k, vv in s4.items()}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--skip-exhibits", action="store_true")
    a = ap.parse_args(argv)
    run = a.out
    N = {"schema": "capacity-phase4-numbers-v1", "run": run.name}
    if not a.skip_exhibits:
        import capacity3_exhibits as X

        N["phase3_pipeline_on_phase4_run"] = X.publish(run)
    agg4 = aggregate(run)
    agg_r2 = json.loads((R2 / "diagnostics_phase3" / "aggregate.json").read_text())
    N["aggregate"] = agg4
    N["aggregate_r2_diagnostic"] = agg_r2
    N["aggregate_identical_to_r2"] = {k: agg4.get(k) == agg_r2.get(k) for k in agg_r2}
    N["confirmatory_comparison"] = compare_confirmatory(run)
    smt = rows(run, "smt_strict")
    N["smt_strict"] = {"models": len(smt), "queries": 2 * len(smt),
                       "expected": dict(Counter(r.get("expected") for r in smt)),
                       "robust": dict(Counter(r.get("robust") for r in smt))}
    N["checks"] = {r["id"]: {"status": r["status"], "n": r["n"], "failures": r["failures"]} for r in rows(run, "checks")}
    N["counterexamples"] = rows(run, "counterexamples")
    N["legacy_certificates"] = rows(run, "legacy_certificates")
    nl = Path(run) / "legacy_certificates" / "normalized.json"
    N["legacy_certificates_reclassification_C22"] = json.loads(nl.read_text()) if nl.exists() else None
    N["historical"] = historical(run)
    N["historical_trust"] = {k: v for k, v in historical_trust().items() if k != "per_record"}
    N["symbolic"] = symbolic(run)
    co = rows(run, "corruption")
    N["corruption"] = {"rows": len(co), "controls": sum(1 for r in co if str(r.get("class", "")).startswith("CONTROL")),
                       "corruptions": sum(1 for r in co if not str(r.get("class", "")).startswith("CONTROL")),
                       "corruptions_rejected": sum(1 for r in co if not str(r.get("class", "")).startswith("CONTROL")
                                                   and r.get("detected")),
                       "controls_behaving": sum(1 for r in co if str(r.get("class", "")).startswith("CONTROL")
                                                and r.get("detected"))}
    sc = rows(run, "scaling")
    N["scaling_summary"] = {"attempted": len(sc), "status": dict(Counter(str(r.get("status")) for r in sc)),
                            "certificates": sum(r.get("certificates") or 0 for r in sc),
                            "certificates_verified": sum(r.get("certificates_verified") or 0 for r in sc),
                            "max_cut_loop_seconds": max((r.get("cut_loop_seconds") or 0 for r in sc), default=None),
                            "deep_64": next(({k: v for k, v in r.items() if not isinstance(v, (list, dict))}
                                             for r in sc if r["id"] == "scale3-deep-64-32-2-2"), None)}
    sc2 = {r["id"]: r for r in rows(R2, "scaling")}
    N["scaling_cut_loop_r2_vs_p4"] = [(r["id"], sc2.get(r["id"], {}).get("cut_loop_seconds"), r.get("cut_loop_seconds"),
                                       sc2.get(r["id"], {}).get("status"), r.get("status")) for r in sc]
    ps = rows(run, "psplib")
    N["psplib_summary"] = {"rows": len(ps), "errors": sum(1 for r in ps if r.get("status") == "ERROR"),
                           "improves_phase2": [f"{r['id']}/{r.get('overlay')}" for r in ps if r.get("improves_phase2")],
                           "improves_root_E": sum(1 for r in ps if gt(r.get("lower_E"), r.get("root_W3"))),
                           "E_beyond_B": sum(1 for r in ps if r.get("E_beyond_B")),
                           "violations": [f"{r['id']}/{r.get('overlay')}" for r in ps
                                          if r.get("violation_vs_retained_upper") or r.get("violation_vs_deterministic")],
                           "C12_tasks": [f"{r['id']}/{r.get('overlay')}" for r in ps if r["id"] in ("j3013_6", "j3029_8")]}
    (run / "audits").mkdir(exist_ok=True)
    (run / "audits" / "reconciliation.json").write_text(json.dumps(N["confirmatory_comparison"], indent=1,
                                                                   default=str) + "\n")
    (run / "FINAL_NUMBERS_FREEZE.json").write_text(json.dumps(N, indent=1, default=str) + "\n")
    print(json.dumps({k: N[k] for k in ("aggregate_identical_to_r2", "smt_strict", "checks", "corruption",
                                        "scaling_summary", "psplib_summary")}, indent=1, default=str)[:6000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
