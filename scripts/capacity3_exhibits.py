"""Additional Phase 3 exhibits: NUMBERS_FREEZE.json, tables (CSV/JSON/MD/LaTeX) and
vector figures, all computed from stored raw stage results (never typed in)."""

import csv
import json
import statistics
import sys
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402

matplotlib.use("svg")
import matplotlib.pyplot as plt  # noqa: E402

S1, S2, S3, S4 = "#257de0", "#f47230", "#00b894", "#8e5cd9"
INK, INK2, GRID = "#191919", "#666666", "#e3e3e3"
plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
    "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none",
    "lines.linewidth": 2, "legend.frameon": False,
})
POPS = ("witness", "gaps", "flexible", "development", "tiny", "interaction", "broad")


def q(x):
    if x is None or isinstance(x, bool):
        return x
    if isinstance(x, list):
        return tuple(q(v) for v in x)
    if x == "inf":
        return float("inf")
    if isinstance(x, str):
        try:
            return Q(x)
        except ValueError:
            return x
    return Q(x) if isinstance(x, int) else x


def load(out, name):
    p = out / name / "results.json"
    return json.loads(p.read_text())["rows"] if p.exists() else []


def gt(a, b):
    a, b = q(a), q(b)
    return isinstance(a, Q) and isinstance(b, Q) and a > b


def fl(x):
    x = q(x)
    return float(x) if isinstance(x, Q) else None


def quant(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return {"n": 0}

    def at(p):
        return xs[min(len(xs) - 1, int(p * (len(xs) - 1) + 0.5))]

    return {"n": len(xs), "mean": statistics.fmean(xs), "median": statistics.median(xs), "q1": at(0.25),
            "q3": at(0.75), "p90": at(0.9), "p99": at(0.99), "max": xs[-1]}


def table(out, name, header, rows, caption):
    d = out / "tables"
    d.mkdir(parents=True, exist_ok=True)
    with open(d / f"{name}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    (d / f"{name}.json").write_text(json.dumps({"caption": caption, "header": header, "rows": rows}, indent=1,
                                               default=str))
    md = [f"**{caption}**", "", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    md += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    (d / f"{name}.md").write_text("\n".join(md) + "\n")

    def tex(x):
        return str(x).replace("_", r"\_").replace("%", r"\%").replace("&", r"\&").replace(">", r"$>$").replace("<", r"$<$")

    lines = [r"\begin{table}[t]", r"\centering", r"\small", r"\caption{" + tex(caption) + "}",
             r"\begin{tabular}{" + "l" * len(header) + "}", r"\toprule", " & ".join(tex(h) for h in header) + r" \\",
             r"\midrule"] + [" & ".join(tex(x) for x in r) + r" \\" for r in rows] + [r"\bottomrule", r"\end{tabular}",
                                                                                     r"\end{table}"]
    (d / f"{name}.tex").write_text("\n".join(lines) + "\n")


def save(fig, out, name):
    d = out / "figures"
    d.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(d / f"{name}.svg")
    fig.savefig(d / f"{name}.png", dpi=110)
    plt.close(fig)


# ------------------------------------------------------------------ numbers
def population_numbers(rows):
    ev = [r for r in rows if r.get("status") == "EVALUATED"]
    exact = [r for r in ev if r.get("expected_reference") == "OPTIMAL"]
    gap = [r for r in exact if gt(r.get("expected_optimum"), r.get("X6"))]
    imp = [r for r in ev if gt(r.get("X11"), r.get("X6"))]
    cls = Counter(r.get("gap_class") for r in exact if r.get("gap_class"))
    first = Counter(r.get("first_improving_arm") for r in imp)
    out = {
        "attempted": len(rows), "evaluated": len(ev),
        "unsupported": sum(1 for r in rows if r.get("status") in ("UNSUPPORTED", "PHASE1_UNSUPPORTED")),
        "errors": sum(1 for r in rows if r.get("status") == "ERROR"),
        "exact_reference": len(exact),
        "reference_limit": sum(1 for r in ev if r.get("expected_reference") == "LIMIT"),
        "positive_X6_gap": len(gap), "X11_above_X6": len(imp),
        "closed": cls.get("CLOSED", 0), "material": cls.get("MATERIAL", 0), "reduced": cls.get("REDUCED", 0),
        "unchanged": cls.get("UNCHANGED", 0), "no_old_gap": cls.get("NO_OLD_GAP", 0),
        "first_improving_arm": dict(first),
        "improved_by_level": {k: sum(1 for r in ev if gt(r.get(k), r.get("X6"))) for k in
                              ("LA", "LB", "LC", "X7", "LD", "LE", "X10", "B4")},
        "LE_above_LB": sum(1 for r in ev if gt(r.get("LE"), r.get("LB"))),
        "LE_above_B4": sum(1 for r in ev if gt(r.get("LE"), r.get("B4"))),
        "X10_above_LE": sum(1 for r in ev if gt(r.get("X10"), r.get("LE"))),
        "LE_above_X10": sum(1 for r in ev if gt(r.get("LE"), r.get("X10"))),
        "LE_above_LD": sum(1 for r in ev if gt(r.get("LE"), r.get("LD"))),
        "certificates_verified": sum(r.get("certificates_verified") or 0 for r in ev),
        "certificates_rejected": sum(r.get("certificates_rejected") or 0 for r in ev),
        "cuts_confirmed": sum((r.get("cut_validation") or {}).get("CONFIRMED", 0) for r in ev),
        "cuts_invalid": sum((r.get("cut_validation") or {}).get("INVALID", 0) for r in ev),
        "cuts_limit": sum((r.get("cut_validation") or {}).get("LIMIT", 0) for r in ev),
        "violations": [r["id"] for r in ev if r.get("violations")],
        "reduction_on_gaps": quant([fl(r.get("gap_reduction")) for r in gap]),
        "seconds": quant([r.get("seconds") for r in ev]),
        "phase3_seconds": quant([r.get("phase3_seconds") for r in ev]),
        "mechanism_active_LE": sum(1 for r in ev if (r.get("LE_engine_conflicts") or 0) + (r.get("LE_engine_implications") or 0) > 0),
        "robust_X11_above_root": sum(1 for r in ev if gt(r.get("robust_X11"), r.get("robust_root"))),
    }
    mech = Counter()
    for r in ev:
        m = r.get("mechanism_X5") or {}
        e, a = m.get("E") or {}, m.get("A") or {}
        if e:
            mech["models_with_orders"] += bool(e.get("orders"))
            mech["models_with_stronger_earliest"] += bool(e.get("stronger_earliest"))
            mech["models_with_stronger_separation"] += bool(e.get("stronger_separation_pairs"))
            mech["models_with_extra_acquisitions"] += bool(e.get("extra_acquisitions"))
            mech["models_newly_infeasible_at_X5"] += e.get("status") == "INFEASIBLE" and a.get("status") != "INFEASIBLE"
    out["mechanism_at_X5_point"] = dict(mech)
    fam = {}
    for r in ev:
        f = r.get("family") or r.get("origin") or "-"
        x = fam.setdefault(f, {"n": 0, "gap": 0, "improved": 0, "closed": 0})
        x["n"] += 1
        x["gap"] += gt(r.get("expected_optimum"), r.get("X6"))
        x["improved"] += gt(r.get("X11"), r.get("X6"))
        x["closed"] += r.get("gap_class") == "CLOSED"
    out["families"] = fam
    return out


def attribution(out):
    """Gap attribution by arm (Section 167): relaxation-only (max(X6,X9)), structural X7-only, and full X11.

    The classes use the frozen material rule; the 'first arm' says which ladder rung first exceeded X6.
    """
    def cls(old, new):
        if old <= 0:
            return "NO_OLD_GAP"
        if new <= 0:
            return "CLOSED"
        if (old - new) * 2 >= old:
            return "MATERIAL"
        return "REDUCED" if new < old else "UNCHANGED"

    res = {}
    for name in ("gaps", "development", "tiny", "interaction", "broad"):
        rows = [r for r in load(out, name) if r.get("status") == "EVALUATED"]
        if not rows:
            continue
        c = {"X11": Counter(), "relaxation_only_X9": Counter(), "structural_X7": Counter()}
        arm = Counter()
        closed_by = Counter()
        needs_groups = []
        for r in rows:
            opt, x6 = q(r.get("expected_optimum")), q(r.get("X6"))
            if opt is None or x6 is None:
                continue
            old = opt - x6
            if old <= 0:
                continue
            x9, x7, x11 = q(r.get("X9")) or x6, q(r.get("X7")) or x6, q(r.get("X11")) or x6
            k11, k9 = cls(old, opt - x11), cls(old, opt - max(x6, x9))
            c["X11"][k11] += 1
            c["relaxation_only_X9"][k9] += 1
            c["structural_X7"][cls(old, opt - max(x6, x7))] += 1
            arm[str(r.get("first_improving_arm"))] += 1
            if k11 == "CLOSED":
                closed_by[str(r.get("first_improving_arm"))] += 1
            if k9 not in ("CLOSED", "MATERIAL") and k11 in ("CLOSED", "MATERIAL"):
                needs_groups.append(r["id"])
        res[name] = {k: dict(v) for k, v in c.items()}
        res[name].update({"first_improving_arm": dict(arm), "closed_by_first_arm": dict(closed_by),
                          "closed_or_material_only_with_X10": needs_groups})
    conf = [res[n] for n in CONFIRMATORY if n in res]
    if conf:
        def pooled(key):
            tot = Counter()
            for P in conf:
                tot.update(P[key])
            return dict(tot)
        res["confirmatory_pooled"] = {k: pooled(k) for k in ("X11", "relaxation_only_X9", "structural_X7")}
    return res


def numbers(out):
    N = {"schema": "capacity-phase3-numbers-v1"}
    rs = load(out, "repair_scalar")
    if rs:
        good = [r for r in rs if str(r.get("certificate", "")).startswith("GLOBAL")]
        N["scalar"] = {"rows": len(rs), "verified": len(good),
                       "full_scan_fallback": sum(1 for r in good if r.get("full_scan_fallback")),
                       "modes": dict(Counter(m for r in good for m in r.get("modes", ()))),
                       "mutations": sum(r.get("mutations", 0) for r in good),
                       "mutations_rejected": sum(r.get("mutations_rejected", 0) for r in good),
                       "expected_query_rejected": sum(1 for r in good if r.get("expected_query_rejected")),
                       "forged_param063": next((r.get("forged_param063") for r in rs if r["id"] == "param-063"), None)}
    rf = load(out, "repair_flexible")
    if rf:
        N["flexible_reference"] = {
            "rows": len(rf), "robust_changed": [r["id"] for r in rf if r.get("robust_changed")],
            "expected_changed": [r["id"] for r in rf if r.get("expected_changed")],
            "joint_agrees": sum(1 for r in rf if r.get("robust_joint_agrees") and r.get("expected_joint_agrees")),
            "local_rows": sum(1 for r in rf if r.get("dispatch") == "LOCAL_COMPLETION_EVENT"),
            "local_required_only_differs": [r["id"] for r in rf if r.get("dispatch") == "LOCAL_COMPLETION_EVENT"
                                            and (q(r.get("robust_required_only")) != q(r.get("robust_repaired"))
                                                 or q(r.get("expected_required_only")) != q(r.get("expected_repaired")))],
            "affine_unsupported": sum(1 for r in rf if r.get("flexible_affine_status") == "UNSUPPORTED")}
    rx = load(out, "repair_fresh")
    if rx:
        N["fresh_x5"] = {"rows": len(rx), "X5_status": dict(Counter(r.get("X5_status") for r in rx)),
                         "retained_X5_status": dict(Counter(r.get("retained_X5_status") for r in rx)),
                         "X6_status": dict(Counter(r.get("X6_status") for r in rx)),
                         "X6_exact": sum(1 for r in rx if r.get("X6_exact")),
                         "X6_changed": [r["id"] for r in rx if r.get("X6_changed")],
                         "X6_increased": [r["id"] for r in rx if gt(r.get("X6"), r.get("retained_X6"))],
                         "X6_decreased": [r["id"] for r in rx if gt(r.get("retained_X6"), r.get("X6"))],
                         "lift_infinity_repairs": sum(r.get("lift_infinity_repairs", 0) for r in rx),
                         "models_with_lift_repair": sum(1 for r in rx if r.get("lift_infinity_repairs"))}
    rh = load(out, "repair_history")
    if rh:
        recs = [r for r in rh if r["id"] != "COUNTS" and not r["id"].startswith("FORGED")]
        N["history"] = {"records": len(recs),
                        "verified": sum(1 for r in recs if str(r["verification"]).startswith("HISTORICAL")),
                        "forged": next((r["verification"] for r in rh if r["id"].startswith("FORGED")), None),
                        "counts": next((dict((k, v) for k, v in r.items() if k != "positive_width_ids")
                                        for r in rh if r["id"] == "COUNTS"), None)}
    for name in POPS:
        rr = load(out, name)
        if rr:
            N[name] = population_numbers(rr)
    rw = load(out, "witness")
    if rw:
        N["witness"]["checks_passed"] = sum(r.get("checks_passed", 0) for r in rw)
        N["witness"]["checks_total"] = sum(r.get("checks_total", 0) for r in rw)
    rg = load(out, "gaps")
    if rg:
        from_ids = lambda grp: [r for r in rg if grp in (r.get("gap_group") or "")]  # noqa: E731
        N["gap_groups"] = {}
        for grp in ("substantive", "residual", "robust"):
            rr = from_ids(grp)
            if grp == "robust":
                N["gap_groups"][grp] = {
                    "n": len(rr), "closed": sum(1 for r in rr if q(r.get("robust_gap_new")) == 0),
                    "reduced": sum(1 for r in rr if gt(r.get("robust_gap_old"), r.get("robust_gap_new"))),
                    "rows": [(r["id"], r.get("robust_gap_old"), r.get("robust_gap_new")) for r in rr]}
            else:
                N["gap_groups"][grp] = {
                    "n": len(rr), "classes": dict(Counter(r.get("gap_class") for r in rr)),
                    "diagnoses": dict(Counter(c for r in rr for c in (r.get("diag_classes") or []))),
                    "first_arm": dict(Counter(r.get("first_improving_arm") for r in rr)),
                    "rows": [(r["id"], r.get("expected_optimum"), r.get("retained", {}).get("X6"), r.get("X6"),
                              r.get("X11"), r.get("gap_class"), r.get("first_improving_arm")) for r in rr]}
    rl = load(out, "lambda")
    if rl:
        N["lambda"] = [(r.get("lambda"), r.get("expected_optimum"), r.get("X6"), r.get("LD"), r.get("LE"),
                        r.get("analytic_optimum"), r.get("analytic_agrees")) for r in rl]
    hh = load(out, "historical")
    if hh:
        N["historical"] = {"rows": len(hh), "evaluated": sum(1 for r in hh if r.get("status") == "EVALUATED"),
                           "unsupported": sum(1 for r in hh if r.get("status") == "UNSUPPORTED"),
                           "limited": [r["id"] for r in hh if r.get("status") == "LIMIT_EXTERNAL_TASK_BUDGET"],
                           "improves_lower": [r["id"] for r in hh if r.get("improves_lower")],
                           "closes_interval": [r["id"] for r in hh if r.get("closes_interval")],
                           "violations": [r["id"] for r in hh if r.get("violation")],
                           "X11_above_X6": sum(1 for r in hh if gt(r.get("X11"), r.get("X6")))}
    ps = load(out, "psplib")
    if ps:
        ok = [r for r in ps if r.get("root_W3") is not None and r.get("lower_E") is not None]
        N["psplib"] = {"rows": len(ps), "evaluated": len(ok), "by_overlay": dict(Counter(r.get("overlay") for r in ps)),
                       "unsupported": sum(1 for r in ps if str(r.get("status", "")).startswith("UNSUPPORTED")),
                       "improves_root_B": sum(1 for r in ok if gt(r.get("lower_B"), r.get("root_W3"))),
                       "improves_root_E": sum(1 for r in ok if gt(r.get("lower_E"), r.get("root_W3"))),
                       "E_beyond_B": sum(1 for r in ok if r.get("E_beyond_B")),
                       "improves_phase2": sum(1 for r in ok if r.get("improves_phase2")),
                       "verified_conflicts_E": sum(r.get("verified_E") or 0 for r in ok),
                       "violations": [r["id"] for r in ok if r.get("violation_vs_retained_upper")
                                      or r.get("violation_vs_deterministic")],
                       "certificate_rejections": sum(1 for r in ok for lv in "BE"
                                                     if str(r.get(f"stop_{lv}", "")).startswith("CERTIFICATE_REJECTED")),
                       "stage_errors": [r.get("key") for r in ps if r.get("status") == "ERROR"]}
        sup = out / "audits" / "psplib_supplement.json"
        if sup.exists():
            srows = json.loads(sup.read_text())["rows"]
            N["psplib"]["supplement_C12"] = {
                "rows": len(srows),
                "improves_root_E": [f"{r['id']}/{r['overlay']}" for r in srows if gt(r.get("lower_E"), r.get("root_W3"))],
                "improves_root_B": [f"{r['id']}/{r['overlay']}" for r in srows if gt(r.get("lower_B"), r.get("root_W3"))],
                "improves_phase2": [f"{r['id']}/{r['overlay']}" for r in srows if r.get("improves_phase2")],
                "violations": [f"{r['id']}/{r['overlay']}" for r in srows if r.get("violation_vs_retained_upper")
                               or r.get("violation_vs_deterministic")]}
    sy = load(out, "symbolic")
    if sy:
        props = [r for r in sy if str(r.get("property", "")).startswith("V")]
        ctr = [r for r in sy if str(r.get("property", "")).startswith("CONTROL")]
        N["symbolic"] = {"distinct_structures": len({r.get("structure_key") for r in sy if r.get("structure_key")}),
                         "solver_invocations": sum(1 for r in sy if r.get("answer") not in ("VACUOUS",)),
                         "by_property": {p: dict(Counter(r["answer"] for r in props if r["property"] == p))
                                         for p in sorted({r["property"] for r in props})},
                         "controls": {p: dict(Counter(r["answer"] for r in ctr if r["property"] == p))
                                      for p in sorted({r["property"] for r in ctr})}}
    sc = load(out, "scaling")
    if sc:
        N["scaling"] = [{k: r.get(k) for k in ("id", "status", "worlds", "identities", "pools", "coords", "topology",
                                               "engine_E_seconds", "engine_E_facts", "implications_seconds",
                                               "certificates", "certificates_verified", "verification_seconds",
                                               "master_seconds", "cut_loop_seconds", "certificate_steps_max")}
                        for r in sc]
    co = load(out, "corruption")
    if co:
        N["corruption"] = {"rows": len(co), "detected": sum(1 for r in co if r["detected"]),
                           "classes": len({r["class"] for r in co if not r["class"].startswith("CONTROL")}),
                           "controls": sum(1 for r in co if r["class"].startswith("CONTROL"))}
    N["attribution"] = attribution(out)
    return N


# ------------------------------------------------------------------ tables
def tables(out, N):
    rw = load(out, "witness")
    table(out, "T01_correctness_repairs", ["repair", "evidence", "result"], [
        ["scalar certificate v2 (param-063 13/3)", "repair_scalar",
         f"{N.get('scalar', {}).get('verified')}/{N.get('scalar', {}).get('rows')} verified; forged: {str(N.get('scalar', {}).get('forged_param063'))[:60]}"],
        ["scalar mutations", "repair_scalar",
         f"{N.get('scalar', {}).get('mutations_rejected')}/{N.get('scalar', {}).get('mutations')} rejected"],
        ["Reference D local-event actions", "repair_flexible",
         f"changed robust {len(N.get('flexible_reference', {}).get('robust_changed', []))}, expected {len(N.get('flexible_reference', {}).get('expected_changed', []))}"],
        ["affine/lex reference objectives", "repair_flexible",
         f"{N.get('flexible_reference', {}).get('affine_unsupported')} refused per-subtree; frontier used"],
        ["X5 status redesign", "repair_fresh", json.dumps(N.get("fresh_x5", {}).get("X5_status"))],
        ["X5 infinity inference", "repair_fresh",
         f"{N.get('fresh_x5', {}).get('models_with_lift_repair')} models used the finite-horizon repair"],
        ["historical verifier", "repair_history",
         f"{N.get('history', {}).get('verified')}/{N.get('history', {}).get('records')} verified; forged {str(N.get('history', {}).get('forged'))[:50]}"],
    ], "Phase 2 correctness repairs and their independent evidence")
    table(out, "T02_certificate_scope", ["scope", "checker", "what it establishes"], [
        ["ORIGINAL_RESOURCE_ORDER_VERIFIED", "capacity_conditioned_check", "i completes before j starts in every original policy meeting D(t)"],
        ["ORIGINAL_OBSERVATION_EARLIEST_BOUND_VERIFIED", "capacity_conditioned_check", "observation start lower bound"],
        ["CONDITIONED_SEPARATION_LOWER_BOUND_VERIFIED", "capacity_conditioned_check", "first distinction date lower bound"],
        ["CONDITIONED_ACQUISITION_NECESSITY_VERIFIED", "capacity_conditioned_check", "identity executed in world w"],
        ["CONDITIONED_LATEST_START_VERIFIED", "capacity_conditioned_check", "start upper bound"],
        ["JOINT_DEADLINE_CHARGE_CONFLICT_VERIFIED", "capacity_conditioned_check", "no original policy meets D(t)"],
        ["EXPECTED_RELAXATION_OPTIMUM_VERIFIED", "verify_master_claim (exhaustive)", "master optimum (a valid lower bound)"],
        ["EXPECTED_RELAXATION_LOWER_BOUND_VERIFIED", "verify_group_claim", "scenario-group packing bound"],
        ["CERTIFIED_RATIONAL_BRACKET", "verify_bracket", "lower <= relaxation optimum <= upper"],
        ["ORIGINAL_POLICY_FEASIBILITY_VERIFIED", "causal_capacity.verify_policy", "replayed original policy value"],
        ["GLOBAL_SCALAR_ROOT_VERIFIED", "capacity_scalar_certificate v2", "exact relaxation scalar root"],
    ], "Certificate scopes (a weaker scope is never reported as a stronger one)")
    rows = []
    for r in rw:
        rows.append([r["id"], r.get("expected_optimum"), r.get("X6"), r.get("LC"), r.get("LD"), r.get("LE"),
                     r.get("X10"), r.get("B4"), f"{r.get('checks_passed')}/{r.get('checks_total')}"])
    table(out, "T03_witness_results", ["witness", "OPT", "X6", "C", "D", "E", "X10", "B4", "checks"], rows,
          "Designed analytical witnesses: exact optimum, hierarchy levels and hand-derived checks")
    gg = N.get("gap_groups", {})
    rows = [list(map(str, x)) for x in gg.get("substantive", {}).get("rows", []) + gg.get("residual", {}).get("rows", [])]
    table(out, "T04_gap_classifications", ["id", "OPT", "X6 (Phase 2)", "X6 (repaired)", "X11", "class", "first arm"],
          rows, "Population C: substantive and residual expected gaps after Phase 3")
    table(out, "T05_robust_gaps", ["id", "old robust gap", "new robust gap"],
          [list(map(str, x)) for x in gg.get("robust", {}).get("rows", [])], "Retained robust relaxation gaps")
    rows = []
    for name in ("witness", "gaps", "flexible", "development", "tiny", "interaction", "broad"):
        P = N.get(name)
        if not P:
            continue
        rows.append([name, P["evaluated"], P["exact_reference"], P["positive_X6_gap"], P["X11_above_X6"],
                     P["closed"], P["material"], P["reduced"], P["unchanged"], P["cuts_confirmed"], P["cuts_invalid"]])
    table(out, "T06_expected_hierarchy", ["population", "evaluated", "exact OPT", "X6 gap>0", "X11>X6", "closed",
                                          "material", "reduced", "unchanged", "cuts confirmed", "cuts invalid"], rows,
          "Expected bound hierarchy: X11 = max(X6, X9, X10) against exact original optima")
    rows = []
    for name in ("gaps", "flexible", "development", "tiny", "interaction", "broad"):
        P = N.get(name)
        if P:
            b = P["improved_by_level"]
            rows.append([name] + [b.get(k) for k in ("LA", "LB", "LC", "X7", "LD", "LE", "X10", "B4")] +
                        [P["LE_above_LB"], P["LE_above_LD"], P["LE_above_B4"], P["X10_above_LE"]])
    table(out, "T07_ablation", ["population", "A>X6", "B>X6", "C>X6", "X7>X6", "D>X6", "E>X6", "X10>X6", "B4>X6",
                                "E>B", "E>D", "E>B4", "X10>E"], rows,
          "Information-delay, joint-objective and grouping ablations (counts of strict improvements)")
    rows = []
    for name in ("gaps", "flexible", "development", "tiny", "interaction", "broad"):
        P = N.get(name)
        if P:
            m = P.get("mechanism_at_X5_point", {})
            rows.append([name, m.get("models_with_orders"), m.get("models_with_stronger_earliest"),
                         m.get("models_with_stronger_separation"), m.get("models_with_extra_acquisitions"),
                         m.get("models_newly_infeasible_at_X5"), P["mechanism_active_LE"]])
    table(out, "T08_mechanism_activity", ["population", "orders", "stronger earliest", "stronger separation",
                                          "extra acquisitions", "new infeasibility", "engine cuts in E loop"], rows,
          "Conditioned observation delays and additional necessary acquisitions at the X5 point (models)")
    rows = []
    for name in ("tiny", "interaction", "broad"):
        for f, x in sorted((N.get(name) or {}).get("families", {}).items()):
            rows.append([name, f, x["n"], x["gap"], x["improved"], x["closed"]])
    table(out, "T09_families", ["population", "family", "n", "X6 gap", "X11>X6", "closed"], rows,
          "Fresh confirmatory populations by family (sampled and designed reported separately)")
    if N.get("lambda"):
        table(out, "T10_lambda", ["lambda", "OPT", "X6", "D", "E", "analytic", "agrees"],
              [list(map(str, x)) for x in N["lambda"]], "Three-operation witness: expenditure-weight sensitivity")
    if N.get("historical"):
        H = N["historical"]
        table(out, "T11_historical", ["quantity", "value"], [[k, v if not isinstance(v, list) else len(v)]
                                                              for k, v in H.items()],
              "Historical positive-width intervals: Phase 3 strongest bound vs reconciled lower bound")
    if N.get("psplib"):
        table(out, "T12_external", ["quantity", "value"], [[k, json.dumps(v)] for k, v in N["psplib"].items()],
              "External PSPLIB-derived overlays (96): robust root vs level-E conditioned engine")
    if N.get("symbolic"):
        S = N["symbolic"]
        rows = [[p, json.dumps(c)] for p, c in S["by_property"].items()] + \
            [[p, json.dumps(c)] for p, c in S["controls"].items()]
        table(out, "T13_symbolic", ["property", "answers"], rows,
              f"Parameter-symbolic outcomes ({S['distinct_structures']} distinct structures, "
              f"{S['solver_invocations']} solver invocations)")
    if N.get("scaling"):
        table(out, "T14_runtime", ["layout", "worlds", "ids", "engine E s", "facts", "implications s", "certs",
                                   "verified", "verify s", "master s"],
              [[r["id"], r["worlds"], r["identities"], f"{r.get('engine_E_seconds') or 0:.3f}", r.get("engine_E_facts"),
                f"{r.get('implications_seconds') or 0:.3f}", r.get("certificates"), r.get("certificates_verified"),
                f"{r.get('verification_seconds') or 0:.3f}", f"{r.get('master_seconds') or 0:.3f}"]
               if r.get("status") != "LIMIT_EXTERNAL_TASK_BUDGET" else
               [r["id"], "LIMIT (PD-1, 1800 s)", "-", "-", "-", "-", "-", "-", "-", "-"] for r in N["scaling"]],
              "Scaling layouts: propagation, certificate and master overhead")
    co = load(out, "corruption")
    if co:
        table(out, "T15_corruptions", ["class", "artifact", "outcome", "detected"],
              [[r["class"], r["artifact"], r["outcome"], r["detected"]] for r in co],
              "Semantic corruption suite (Sections 23, 146)")
    rows = []
    for name in ("tiny", "interaction", "broad", "flexible"):
        P = N.get(name)
        if P:
            rows.append([name, P["attempted"], P["evaluated"], P["exact_reference"], P["reference_limit"],
                         P["unsupported"], P["errors"]])
    table(out, "T16_reference_coverage", ["population", "attempted", "evaluated", "exact", "limit", "unsupported",
                                          "errors"], rows, "Exact and bounded reference coverage")


# ------------------------------------------------------------------ figures
def figures(out, N):
    rl = load(out, "lambda")
    if rl:
        rl = sorted(rl, key=lambda r: q(r["lambda"]))
        x = [fl(r["lambda"]) for r in rl]
        fig, ax = plt.subplots(figsize=(4.6, 3.0))
        ax.plot(x, [fl(r.get("expected_optimum")) for r in rl], color=S1, marker="o", label="original optimum")
        ax.plot(x, [fl(r.get("LE")) for r in rl], color=S3, marker="s", linestyle="--", label="Phase 3 level E")
        ax.plot(x, [fl(r.get("X6")) for r in rl], color=S2, marker="^", label="Phase 2 X6")
        ax.axvline(0.5, color=INK2, linewidth=1, linestyle=":")
        ax.set_xlabel("acquisition weight lambda")
        ax.set_ylabel("expected objective")
        ax.set_title("Three-operation witness: forced-charge coupling")
        ax.legend()
        save(fig, out, "F01_witness_lambda")
        fig, ax = plt.subplots(figsize=(4.0, 3.0))
        fr = next((r.get("frontier") for r in rl if r.get("frontier")), None)
        if fr:
            pts = [(fl(a), fl(b)) for a, b in fr]
            ax.plot([p[0] for p in pts], [p[1] for p in pts], color=S1, marker="o", label="original frontier")
            ax.scatter([11 / 3], [7 / 3], color=S2, marker="^", s=40, zorder=3, label="X6 relaxed point (E[T]=11/3)")
            ax.set_xlabel("E[T]")
            ax.set_ylabel("E[c]")
            ax.set_title("Joint completion-charge frontier")
            ax.legend()
        save(fig, out, "F04_frontier")
    for name, fig_name, title in (("gaps", "F06_gap_diagnosis", "Population C"),
                                  ("interaction", "F14_gap_reduction_interaction", "Population F"),
                                  ("broad", "F14b_gap_reduction_broad", "Population G"),
                                  ("tiny", "F14c_gap_reduction_tiny", "Population D")):
        rr = [r for r in load(out, name) if r.get("expected_reference") == "OPTIMAL" and gt(r.get("expected_optimum"), r.get("X6"))]
        if not rr:
            continue
        fig, ax = plt.subplots(figsize=(4.6, 3.0))
        old = [fl(q(r["expected_optimum"]) - q(r["X6"])) for r in rr]
        new = [fl(q(r["expected_optimum"]) - q(r["X11"])) for r in rr]
        ax.scatter(old, new, s=22, color=S1, edgecolor="white", linewidth=0.8, zorder=3)
        top = max(old) * 1.05
        ax.plot([0, top], [0, top], color=INK2, linewidth=1)
        ax.plot([0, top], [0, top / 2], color=S2, linewidth=1, linestyle="--", label="50% reduction")
        ax.set_xlabel("old gap OPT - X6")
        ax.set_ylabel("new gap OPT - X11")
        ax.set_title(f"{title}: gap before vs after")
        ax.legend()
        save(fig, out, fig_name)
    rg = load(out, "gaps")
    if rg:
        fig, ax = plt.subplots(figsize=(4.6, 3.0))
        groups = ("substantive", "residual")
        classes = ("CLOSED", "MATERIAL", "REDUCED", "UNCHANGED", "NO_OLD_GAP")
        colors = (S3, S1, S4, S2, GRID)
        left = [0, 0]
        for c, col in zip(classes, colors):
            vals = [sum(1 for r in rg if g in (r.get("gap_group") or "") and r.get("gap_class") == c) for g in groups]
            ax.barh(groups, vals, left=left, color=col, label=c, edgecolor="white")
            left = [a + b for a, b in zip(left, vals)]
        ax.set_xlabel("models")
        ax.set_title("Residual vs substantive gaps after Phase 3")
        ax.legend(fontsize=7, loc="lower right")
        save(fig, out, "F07_residual_vs_substantive")
    rows = [(n, N[n]) for n in ("gaps", "flexible", "development", "tiny", "interaction", "broad") if N.get(n)]
    if rows:
        fig, ax = plt.subplots(figsize=(5.6, 3.2))
        keys = ("LB", "LC", "X7", "LD", "LE", "X10")
        width = 0.13
        for k, key in enumerate(keys):
            ax.bar([i + (k - 2.5) * width for i in range(len(rows))],
                   [P["improved_by_level"].get(key) or 0 for _, P in rows], width=width, label=key,
                   color=(INK2, S4, S2, S1, S3, "#d4a017")[k])
        ax.set_xticks(range(len(rows)))
        ax.set_xticklabels([n for n, _ in rows], rotation=20)
        ax.set_ylabel("models with strict improvement over X6")
        ax.set_title("Ordinary resource reasoning (B) vs conditioned levels (C-E) vs groups")
        ax.legend(fontsize=7, ncol=3)
        save(fig, out, "F12_ordinary_vs_information")
        fig, ax = plt.subplots(figsize=(5.2, 3.0))
        ax.bar([n for n, _ in rows], [P.get("mechanism_at_X5_point", {}).get("models_with_extra_acquisitions") or 0
                                      for _, P in rows], color=S1, label="extra acquisitions")
        ax.bar([n for n, _ in rows], [P.get("mechanism_at_X5_point", {}).get("models_with_stronger_separation") or 0
                                      for _, P in rows], color=S3, alpha=0.6, label="stronger separation")
        ax.set_ylabel("models (at the X5 point)")
        ax.set_title("Mechanism activity: forcing and separation strengthening")
        ax.tick_params(axis="x", rotation=20)
        ax.legend(fontsize=7)
        save(fig, out, "F08_forcing_frequency")
    allr = [r for n in ("flexible", "development", "tiny", "interaction", "broad") for r in load(out, n)
            if r.get("status") == "EVALUATED" and q(r.get("X6")) is not None and q(r.get("X11")) is not None]
    if allr:
        fig, ax = plt.subplots(figsize=(4.2, 3.2))
        ax.scatter([fl(r["X6"]) for r in allr], [fl(r["X11"]) for r in allr], s=14, color=S1, edgecolor="white",
                   linewidth=0.5, zorder=3)
        top = max(fl(r["X11"]) for r in allr)
        ax.plot([0, top], [0, top], color=INK2, linewidth=1)
        ax.set_xlabel("X6 (Phase 2)")
        ax.set_ylabel("X11 (Phase 3)")
        ax.set_title("X6 vs the Phase 3 hierarchy (all models)")
        save(fig, out, "F10_x6_vs_x11")
    hh = [r for r in load(out, "historical") if r.get("status") == "EVALUATED"]
    if hh:
        fig, ax = plt.subplots(figsize=(4.6, 3.0))
        ax.scatter([fl(r.get("lower")) for r in hh], [fl(r.get("X11")) for r in hh], s=18, color=S1, edgecolor="white",
                   zorder=3, label="Phase 3 X11")
        top = max(fl(r.get("upper")) or 0 for r in hh)
        ax.plot([0, top], [0, top], color=INK2, linewidth=1)
        ax.set_xlabel("reconciled lower bound")
        ax.set_ylabel("Phase 3 strongest bound")
        ax.set_title("Historical positive-width intervals")
        save(fig, out, "F15_historical")
    sc = load(out, "scaling")
    if sc:
        sc = [r for r in sc if r.get("worlds") is not None]  # budget-limited rows (PD-1) carry no measurements
        fig, ax = plt.subplots(figsize=(4.6, 3.0))
        xs = [r["worlds"] * r["identities"] for r in sc]
        ax.scatter(xs, [r.get("engine_E_seconds") or 0 for r in sc], color=S1, s=20, label="engine level E")
        ax.scatter(xs, [r.get("verification_seconds") or 0 for r in sc], color=S2, s=20, marker="^",
                   label="certificate verification")
        ax.set_xscale("log")
        ax.set_yscale("symlog", linthresh=1e-3)
        ax.set_xlabel("worlds x identities")
        ax.set_ylabel("seconds")
        ax.set_title("Verified computational overhead")
        ax.legend()
        save(fig, out, "F17_overhead")

# ------------------------------------------------- remaining sections 179/180 exhibits
CONFIRMATORY = ("tiny", "interaction", "broad")


def headline(N):
    """Pooled confirmatory numbers (preregistered populations D, F, G) for the report and demo."""
    pops = [N[n] for n in CONFIRMATORY if N.get(n)]
    gap = sum(P["positive_X6_gap"] for P in pops)
    closed = sum(P["closed"] for P in pops)
    material = sum(P["material"] for P in pops)
    out = {"confirmatory_populations": [n for n in CONFIRMATORY if N.get(n)],
           "evaluated": sum(P["evaluated"] for P in pops), "exact_reference": sum(P["exact_reference"] for P in pops),
           "positive_X6_gap": gap, "closed": closed, "material_not_closed": material,
           "closed_or_material": closed + material,
           "closed_or_material_share": str(Q(closed + material, gap)) if gap else None,
           "reduced": sum(P["reduced"] for P in pops), "unchanged": sum(P["unchanged"] for P in pops),
           "X11_above_X6": sum(P["X11_above_X6"] for P in pops),
           "violations": sum(len(P["violations"]) for P in pops),
           "certificates_verified": sum(P["certificates_verified"] for P in pops),
           "certificates_rejected": sum(P["certificates_rejected"] for P in pops),
           "cuts_confirmed": sum(P["cuts_confirmed"] for P in pops), "cuts_invalid": sum(P["cuts_invalid"] for P in pops)}
    g = N.get("gap_groups", {}).get("substantive")
    if g:
        out["phase2_substantive_gaps"] = {"n": g["n"], **g["classes"]}
    return out


def more_tables(out, N):
    reg = out / "theorem-register.json"
    if reg.exists():
        R = json.loads(reg.read_text())
        table(out, "T17_theorem_register", ["id", "statement", "status", "scope", "proof"],
              [[t["id"], t["statement"][:140], t["status"], t.get("scope", ""), t.get("proof", "")] for t in R["theorems"]],
              "Theorem register (status: THEOREM / PROPOSITION / BOUNDED_VERIFICATION / CONJECTURE / REFUTED)")
        table(out, "T18_assumption_ledger", ["assumption", "meaning", "used by"],
              [[a["id"], a["meaning"][:140], ", ".join(a.get("used_by", []))] for a in R.get("assumptions", [])],
              "Assumption ledger")
    H = N.get("history")
    if H:
        c = H.get("counts") or {}
        table(out, "T19_historical_reconciliation", ["quantity", "value"],
              [["records re-verified", f"{H['verified']}/{H['records']}"], ["forged exact interval", str(H["forged"])[:70]]] +
              [[k, v] for k, v in c.items()], "Historical evidence reconciliation (repaired verifier)")
    rw = load(out, "witness")
    rows = []
    for r in rw:
        m = (r.get("mechanism_LE") or {}).get("E") or {}
        mx = (r.get("mechanism_X5") or {}).get("E") or {}
        rows.append([r["id"], mx.get("orders"), mx.get("stronger_separation_pairs"), str(mx.get("max_separation_gain")),
                     mx.get("extra_acquisitions"), str(mx.get("extra_charge")), m.get("extra_acquisitions"), str(m.get("extra_charge"))])
    if rows:
        table(out, "T20_observation_delays_acquisitions",
              ["witness", "orders", "delayed pairs", "max delay", "extra acq. (X5 pt)", "extra charge (X5 pt)",
               "extra acq. (LE pt)", "extra charge (LE pt)"], rows,
              "Conditioned observation delays and additional necessary acquisitions on the designed witnesses (level E)")
    rows = []
    for name in ("gaps", "flexible", "development", "tiny", "interaction", "broad"):
        rr = [r for r in load(out, name) if r.get("status") == "EVALUATED"]
        if not rr:
            continue
        rows.append([name, len(rr), sum(1 for r in rr if (r.get("X7_engine_implications") or 0) > 0),
                     sum(1 for r in rr if (r.get("LE_engine_conflicts") or 0) > 0), sum(1 for r in rr if gt(r.get("X7"), r.get("X6"))),
                     sum(1 for r in rr if gt(r.get("LD"), r.get("LC"))), sum(1 for r in rr if gt(r.get("LE"), r.get("LD"))),
                     sum(r.get("X7_engine_implications") or 0 for r in rr), sum(r.get("LE_engine_conflicts") or 0 for r in rr)])
    table(out, "T21_joint_conflict_effectiveness",
          ["population", "models", "models w/ implication cuts", "models w/ engine conflicts", "X7>X6", "D>C", "E>D",
           "implication cuts", "conflict cuts"], rows, "Joint deadline-charge conflict effectiveness (verified cuts only)")
    rows = []
    for name in ("witness", "gaps", "flexible", "development", "tiny", "interaction", "broad"):
        rr = [r for r in load(out, name) if r.get("status") == "EVALUATED"]
        if rr:
            cv = Counter()
            for r in rr:
                cv.update(r.get("cut_validation") or {})
            rows.append([name, sum(r.get("cuts_generated") or 0 for r in rr), cv.get("CONFIRMED", 0), cv.get("LIMIT", 0),
                         cv.get("INVALID", 0), cv.get("UNSUPPORTED", 0)])
    table(out, "T22_fixed_deadline_reference",
          ["population", "engine cuts", "confirmed by reference", "reference limit", "invalid", "unsupported"], rows,
          "Fixed-deadline minimum-charge reference: semantic validation of every engine cut (up to 40 per model)")
    rows = []
    for name in ("witness", "gaps", "flexible", "development", "tiny", "interaction", "broad"):
        rr = [r for r in load(out, name) if r.get("status") == "EVALUATED"]
        if rr:
            m3 = [r for r in rr if (r.get("worlds") or 0) >= 3]
            rows.append([name, len(rr), len(m3), sum(1 for r in rr if gt(r.get("B4"), r.get("X6"))),
                         sum(1 for r in rr if gt(r.get("X10"), r.get("X6"))), sum(1 for r in rr if gt(r.get("X10"), r.get("LE"))),
                         sum(1 for r in rr if gt(r.get("LE"), r.get("B4"))), sum(1 for r in rr if gt(r.get("B4"), r.get("LE"))),
                         dict(Counter(r.get("X10_status") for r in rr))])
    table(out, "T23_pair_group_comparison",
          ["population", "models", "m>=3", "B4>X6", "X10>X6", "X10>E", "E>B4", "B4>E", "X10 status"], rows,
          "Pairwise (deadline-only B4) and scenario-group (X10) comparisons")
    neg = []
    for r in rw:
        if r["id"] in ("W02-delay-no-acquisition", "W15-dedicated-control", "W22-strict-local-event", "W23b-ambiguous-order-control",
                       "W24-pair-insufficient", "W25-packing", "W26-circular-control", "W27-ample-capacity"):
            neg.append([r["id"], r.get("expected_optimum"), r.get("X6"), r.get("B4"), r.get("LE"), r.get("X11"), r["description"][:90]])
    for grp, rows_ in (N.get("gap_groups") or {}).items():
        if grp == "substantive":
            for x in rows_["rows"]:
                if x[5] == "UNCHANGED":
                    neg.append([x[0], x[1], x[3], "", "", x[4], "Phase 2 substantive gap unchanged by Phase 3"])
    if N.get("psplib"):
        neg.append(["PSPLIB overlays", "", "", "", "", "", f"improves Phase 2 lower bound on {N['psplib']['improves_phase2']} of "
                    f"{N['psplib']['evaluated']} rows"])
    if N.get("historical"):
        neg.append(["historical intervals", "", "", "", "", "", f"improves reconciled lower bound on "
                    f"{len(N['historical']['improves_lower'])} of {N['historical']['evaluated']} evaluated"])
    table(out, "T24_negative_results", ["case", "OPT", "X6", "B4", "E", "X11", "finding"], neg, "Negative results and boundaries")
    lit = out / "literature-matrix.json"
    if lit.exists():
        L = json.loads(lit.read_text())
        table(out, "T25_prior_art", ["work", "area", "overlap", "difference"],
              [[x["work"], x["area"], x["overlap"][:100], x["difference"][:100]] for x in L["rows"]],
              "Closest-prior-art comparison (see LITERATURE_MATRIX.md)")
    ra = out / "REQUIREMENTS_ACCEPTANCE.json"
    if ra.exists():
        A = json.loads(ra.read_text())
        table(out, "T26_requirements_acceptance", ["requirement", "status", "evidence"],
              [[x["requirement"][:90], x["status"], x["evidence"][:90]] for x in A["requirements"]],
              "Requirements acceptance")


def more_figures(out, N):
    from openvlharness.parsec_vl.research.capacity_conditioned import Engine
    from openvlharness.parsec_vl.research.capacity_phase3_cases import three_op

    # F02 normalized vs conditioned observation timing (live from the frozen generator; data saved)
    p = three_op()
    data = []
    for t in (Q(3), Q(7, 2), Q(4), Q(9, 2), Q(5)):
        a = Engine(p, (t, Q(4)), level="A").run().summary()
        e = Engine(p, (t, Q(4)), level="E").run().summary()
        data.append({"D_A": str(t), "sep_normalized": str(a["sep0"][(0, 1)][0]),
                     "sep_conditioned": str(e["sep"][(0, 1)][0]) if (0, 1) in e["sep"] else None,
                     "K_present_in_B_level_A": 2 in a["present"][1], "K_present_in_B_level_E": 2 in e["present"][1]})
    d = out / "figures"
    d.mkdir(parents=True, exist_ok=True)
    (d / "F02_F03_data.json").write_text(json.dumps(data, indent=1) + "\n")
    fig, ax = plt.subplots(figsize=(4.6, 3.0))
    xs = [float(Q(x["D_A"])) for x in data]
    ax.plot(xs, [float(Q(x["sep_normalized"])) for x in data], color=S2, marker="^", label="normalized separation")
    ax.plot(xs, [float(Q(x["sep_conditioned"])) if x["sep_conditioned"] else None for x in data], color=S1, marker="o",
            label="capacity-conditioned separation")
    ax.set_xlabel("deadline D_A (D_B = 4)")
    ax.set_ylabel("earliest A/B distinction")
    ax.set_title("Three-operation witness: observation timing")
    ax.legend()
    save(fig, out, "F02_observation_timing")
    rw = {r["id"]: r for r in load(out, "witness")}
    ids = [i for i in ("W01-three-operation", "W04-resource-extra-acquisition", "W05-global-budget", "W14-shared-blocking",
                       "W16-non-unit-demands", "W17-two-resources", "W02-delay-no-acquisition", "W15-dedicated-control",
                       "W27-ample-capacity") if i in rw]
    if ids:
        fig, ax = plt.subplots(figsize=(5.4, 3.0))
        vals = [((rw[i].get("mechanism_X5") or {}).get("E") or {}).get("extra_acquisitions") or 0 for i in ids]
        ax.bar([i.split("-")[0] for i in ids], vals, color=[S1 if v else GRID for v in vals], edgecolor="white")
        ax.set_ylabel("additional forced acquisitions (level E)")
        ax.set_title("Resource-induced additional acquisition (controls in grey)")
        save(fig, out, "F03_resource_induced_acquisition")
        fig, ax = plt.subplots(figsize=(5.0, 3.0))
        for k, i in enumerate([x for x in ("W01-three-operation", "W18-feedback-chain", "W04-resource-extra-acquisition",
                                           "W14-shared-blocking") if x in rw]):
            r = rw[i]
            o = q(r.get("expected_optimum"))
            ys = [fl(q(r.get(lv)) / o) if q(r.get(lv)) is not None and o else None for lv in ("LA", "LB", "LC", "LD", "LE")]
            ax.plot(["A", "B", "C", "D", "E"], ys, marker="o", color=(S1, S2, S3, S4)[k], label=i.split("-")[0])
        ax.set_ylabel("bound / exact optimum")
        ax.set_xlabel("engine level")
        ax.set_title("Capacity-conditioned information propagation")
        ax.legend(fontsize=7)
        save(fig, out, "F05_propagation_levels")
        nids = [i for i in ("W02-delay-no-acquisition", "W22-strict-local-event", "W23b-ambiguous-order-control",
                            "W24-pair-insufficient", "W25-packing") if i in rw]
        if nids:
            fig, ax = plt.subplots(figsize=(5.6, 3.0))
            keys = (("expected_optimum", "OPT", INK2), ("X6", "X6", S2), ("B4", "B4", S4), ("LE", "E", S1), ("X11", "X11", S3))
            w = 0.16
            for k, (key, lab, col) in enumerate(keys):
                ax.bar([j + (k - 2) * w for j in range(len(nids))], [fl(rw[i].get(key)) or 0 for i in nids], width=w,
                       color=col, label=lab)
            ax.set_xticks(range(len(nids)))
            ax.set_xticklabels([i.split("-")[0] for i in nids])
            ax.set_ylabel("expected objective / bound")
            ax.set_title("Negative boundary examples")
            ax.legend(fontsize=7, ncol=5)
            save(fig, out, "F18_negative_boundaries")
    allr = [r for n in ("flexible", "development", "tiny", "interaction", "broad") for r in load(out, n)
            if r.get("status") == "EVALUATED" and r.get("expected_reference") == "OPTIMAL"]
    if allr:
        gains = [fl(((r.get("mechanism_X5") or {}).get("E") or {}).get("max_separation_gain")) or 0 for r in allr]
        fig, ax = plt.subplots(figsize=(4.6, 3.0))
        pos = [g for g in gains if g > 0]
        ax.hist(pos, bins=12, color=S1, edgecolor="white")
        ax.set_xlabel("max separation strengthening (level E vs normalized)")
        ax.set_ylabel("models")
        ax.set_title(f"Separation strengthening ({len(pos)} of {len(gains)} models)")
        save(fig, out, "F09_separation_strengthening")
        fig, ax = plt.subplots(figsize=(4.4, 3.2))
        b4 = [fl(q(r["expected_optimum"]) - q(r["B4"])) for r in allr if q(r.get("B4")) is not None and q(r.get("X11")) is not None]
        x11 = [fl(q(r["expected_optimum"]) - q(r["X11"])) for r in allr if q(r.get("B4")) is not None and q(r.get("X11")) is not None]
        ax.scatter(b4, x11, s=14, color=S1, edgecolor="white", linewidth=0.5, zorder=3)
        top = max(b4 + [1e-9])
        ax.plot([0, top], [0, top], color=INK2, linewidth=1)
        ax.set_xlabel("gap of deadline-only pair cuts (OPT - B4)")
        ax.set_ylabel("gap of joint hierarchy (OPT - X11)")
        ax.set_title("Deadline-only vs joint deadline-charge conflicts")
        save(fig, out, "F11_deadline_only_vs_joint")
        g3 = [r for r in allr if q(r.get("X10")) is not None and q(r.get("LE")) is not None]
        if g3:
            fig, ax = plt.subplots(figsize=(4.4, 3.2))
            ax.scatter([fl(q(r["expected_optimum"]) - q(r["LE"])) for r in g3], [fl(q(r["expected_optimum"]) - q(r["X10"])) for r in g3],
                       s=14, color=S3, edgecolor="white", linewidth=0.5, zorder=3)
            top = max(fl(q(r["expected_optimum"]) - q(r["LE"])) for r in g3) or 1
            ax.plot([0, top], [0, top], color=INK2, linewidth=1)
            ax.set_xlabel("gap of level E (OPT - E)")
            ax.set_ylabel("gap of group packing (OPT - X10)")
            ax.set_title(f"Scenario-group comparison ({len(g3)} models, m >= 3)")
            save(fig, out, "F13_group_comparison")
    ps = [r for r in load(out, "psplib") if r.get("root_W3") is not None and r.get("lower_E") is not None]
    if ps:
        fig, ax = plt.subplots(figsize=(4.6, 3.0))
        ax.scatter([fl(r.get("phase2_lower")) for r in ps], [fl(r.get("lower_E")) for r in ps], s=16, color=S1,
                   edgecolor="white", zorder=3, label="Phase 3 verified loop (E)")
        top = max(fl(r.get("deterministic_optimum")) or 0 for r in ps)
        ax.plot([0, top], [0, top], color=INK2, linewidth=1)
        ax.set_xlabel("Phase 2 lower bound")
        ax.set_ylabel("Phase 3 lower bound")
        ax.set_title("External PSPLIB-derived overlays")
        save(fig, out, "F16_external_overlays")


def publish(out):
    out = Path(out)
    N = numbers(out)
    (out / "NUMBERS_FREEZE.json").write_text(json.dumps(N, indent=1, default=str) + "\n")
    N["headline"] = headline(N)
    (out / "NUMBERS_FREEZE.json").write_text(json.dumps(N, indent=1, default=str) + "\n")
    tables(out, N)
    more_tables(out, N)
    figures(out, N)
    more_figures(out, N)
    print("exhibits written", len(list((out / "figures").glob("*.svg"))) if (out / "figures").exists() else 0,
          "figures", len(list((out / "tables").glob("*.md"))) if (out / "tables").exists() else 0, "tables")
    return N


if __name__ == "__main__":
    publish(Path(sys.argv[1]))
