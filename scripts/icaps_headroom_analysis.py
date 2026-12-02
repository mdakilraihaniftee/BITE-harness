#!/usr/bin/env python3
"""Track A analysis: recomputation, headroom intervals, ladders, hindsight, model error, admission.

Reads only raw checkpoint records (archived publication study plus the
headroom run). It does not import the publication report aggregation.

    python scripts/icaps_headroom_analysis.py RUN
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from random import Random
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "outputs/parsec_vl/icaps2027-publication/final"
TOL = 1e-6
ONLINE = ("base", "wait", "lookahead", "conventional", "generic", "complete", "short", "anytime", "selected", "fixed")
CHEAP = ("base", "wait", "lookahead")


def load(path):
    return json.loads(Path(path).read_bytes())


def results(path):
    return {row["name"]: row for row in load(path)["results"]}


def ok(row):
    return row is not None and row.get("completion") == 1 and row.get("objective_ms") is not None


def quantiles(values):
    v = sorted(values)
    if not v:
        return {}
    q = lambda p: v[min(len(v) - 1, max(0, round(p * (len(v) - 1))))]
    return {"n": len(v), "mean": mean(v), "median": median(v), "q10": q(.1), "q25": q(.25), "q75": q(.75),
            "q90": q(.9), "min": v[0], "max": v[-1]}


def bootstrap(values, clusters=None, draws=4000, seed=11537):
    rng = Random(seed)
    if not values:
        return None
    if clusters is None:
        stats = sorted(mean(rng.choices(values, k=len(values))) for _ in range(draws))
    else:
        groups = defaultdict(list)
        for v, c in zip(values, clusters):
            groups[c].append(v)
        keys = list(groups)
        stats = []
        for _ in range(draws):
            sample = [x for k in rng.choices(keys, k=len(keys)) for x in groups[k]]
            stats.append(mean(sample))
        stats.sort()
    return [stats[int(0.025 * draws)], stats[int(0.975 * draws) - 1]]


def effect(diffs, clusters=None):
    out = quantiles(diffs)
    out.update({"wins": sum(d > TOL for d in diffs), "ties": sum(abs(d) <= TOL for d in diffs),
                "losses": sum(d < -TOL for d in diffs), "ci95_instance": bootstrap(diffs)})
    if clusters is not None:
        out["ci95_template_cluster"] = bootstrap(diffs, clusters)
    return out


def template(name):
    index = int(name[-3:])
    family, slack, cycle = index % 4, (index // 4) % 3, index // 12
    return family + 4 * ((cycle + slack) % 5)


# ------------------------------------------------------------------- history


def history(heldout):
    rows = list(heldout.values())
    base = [r["rows"]["base"]["objective_ms"] for r in rows]
    sel = [r["rows"]["selected"]["objective_ms"] for r in rows]
    bs = [r["rows"]["base"]["total_serial_ms"] for r in rows]
    ss = [r["rows"]["selected"]["total_serial_ms"] for r in rows]
    d = [b - s for b, s in zip(base, sel)]
    ds = [b - s for b, s in zip(bs, ss)]
    ties_loss = sum(abs(x) <= TOL and y < 0 for x, y in zip(d, ds))
    wins_loss = sum(x > TOL and y < 0 for x, y in zip(d, ds))
    positive = sorted(d, reverse=True)
    total = sum(positive)
    adopted = [r for r in rows if r["rows"]["adopted"]["status"] == "EXACT"]
    exact_gaps = {}
    for p in ("base", "lookahead", "fixed", "selected"):
        g = [r["rows"][p]["objective_ms"] - r["rows"]["adopted"]["objective_ms"] for r in adopted]
        rel = [x / r["rows"]["adopted"]["objective_ms"] for x, r in zip(g, adopted)]
        exact_gaps[p] = {"optimal": sum(abs(x) <= TOL for x in g), "n": len(g), "mean_relative": mean(rel),
                         "mean_absolute": mean(g)}
    both = [r for r in rows if r["rows"]["adopted"]["status"] == "EXACT" and r["rows"]["clairvoyant"]["status"] == "EXACT"]
    cert = sum(1 for r in rows if (r["rows"]["adopted"]["status"] == "EXACT" and
                                   abs(r["rows"]["base"]["objective_ms"] - r["rows"]["adopted"]["objective_ms"]) <= TOL)
               or (r["rows"]["clairvoyant"]["status"] == "EXACT" and
                   abs(r["rows"]["base"]["objective_ms"] - r["rows"]["clairvoyant"]["objective_ms"]) <= TOL))
    return {
        "n": len(rows), "operational_improvement": mean(d), "wins_ties_losses": [sum(x > TOL for x in d),
                                                                                  sum(abs(x) <= TOL for x in d),
                                                                                  sum(x < -TOL for x in d)],
        "serial_improvement_mean": mean(ds), "serial_improvement_median": median(ds),
        "serial_wins": sum(x > 0 for x in ds), "serial_losses": sum(x < 0 for x in ds),
        "ties_to_losses": ties_loss, "wins_to_losses": wins_loss, "loss_share_from_ties": ties_loss / (ties_loss + wins_loss),
        "serial_cost_base": mean(b - o for b, o in zip(bs, base)), "serial_cost_selected": mean(s - o for s, o in zip(ss, sel)),
        "hindsight_base_selected": mean(max(0, x) for x in ds),
        "hindsight_extra": mean(max(0, x) for x in ds) - mean(ds),
        "hindsight_extra_relative": (mean(max(0, x) for x in ds) - mean(ds)) / mean(sel),
        "concentration": {f"top{int(q*100)}": sum(positive[:round(q * len(rows))]) / total for q in (.1, .2, .3)},
        "exact_solved": len(adopted), "exact_gaps": exact_gaps,
        "adopted_vs_clairvoyant": {"n": len(both),
                                   "mean_ms": mean(r["rows"]["adopted"]["objective_ms"] - r["rows"]["clairvoyant"]["objective_ms"] for r in both),
                                   "mean_relative": mean((r["rows"]["adopted"]["objective_ms"] - r["rows"]["clairvoyant"]["objective_ms"])
                                                         / r["rows"]["adopted"]["objective_ms"] for r in both)},
        "base_optimality_certificates_archived": cert,
        "coverage": {k: sum(r["rows"][k]["status"] == "EXACT" for r in rows) for k in ("root_only", "adopted", "private", "clairvoyant")},
    }


# --------------------------------------------------------------- headroom


def lower_bound(bound, archive_row):
    """Return (L as Fraction, source label, used_fallback, adopted_exact)."""
    candidates = [(Fraction(bound["analytic"]), "analytic"), (Fraction(bound["clairvoyant"]), "clairvoyant")]
    if bound["root_shared"]["value"] is not None:
        candidates.append((Fraction(bound["root_shared"]["value"]), "root_shared"))
    fallback = any(w["status"] != "EXACT" for w in bound["worlds"].values())
    adopted = None
    for label in ("private", "adopted"):
        ext = bound.get(f"{label}_extended")
        if ext and ext.get("status") in ("EXACT", "ARCHIVED_EXACT") and ext.get("objective") is not None:
            candidates.append((Fraction(ext["objective"]), f"{label}_exact"))
            if label == "adopted":
                adopted = Fraction(ext["objective"])
    if archive_row is not None:
        for label in ("private", "adopted"):
            row = archive_row["rows"].get(label)
            if row and row.get("status") == "EXACT":
                candidates.append((Fraction(row["objective_fraction"]), f"{label}_exact"))
                if label == "adopted":
                    adopted = Fraction(row["objective_fraction"])
    value, source = max(candidates, key=lambda c: c[0])
    return value, source, fallback, adopted


def upper_bound(archive_row, offline, adopted_exact=None):
    candidates = []
    for p in ONLINE:
        row = archive_row["rows"].get(p)
        if ok(row) and row.get("status") == "EVALUATED" and row.get("objective_fraction"):
            candidates.append((Fraction(row["objective_fraction"]), p))
    for p, row in (offline or {}).items():
        if p in ("one_step_generous", "two_step") and row.get("status") == "EVALUATED" and row.get("objective") is not None:
            candidates.append((Fraction(row["objective"]), p))
    adopted = archive_row["rows"].get("adopted")
    if adopted and adopted.get("status") == "EXACT" and adopted.get("completion") == 1:
        archived_exact = Fraction(adopted["objective_fraction"])
        if adopted_exact is not None and archived_exact != adopted_exact:
            raise ValueError("Archived and extended adopted optima disagree")
        adopted_exact = archived_exact
    if adopted_exact is not None:
        candidates.append((adopted_exact, "adopted_exact"))
    return min(candidates, key=lambda c: c[0])


def classify(j, low, up, fallback, adopted_limited, relative, absolute):
    gap = float(j - low)
    if gap <= TOL:
        return "EXACTLY CERTIFIED"
    if gap <= 0.02 * float(j) and gap <= 100:
        return "NEAR-OPTIMAL CERTIFICATE"
    if float(j - up) > TOL:
        return "IMPROVEMENT DEMONSTRATED"
    if fallback or adopted_limited:
        return "REFERENCE LIMIT REACHED"
    return "REFERENCE TOO LOOSE"


def headroom(population, archive, bounds, offline, *, meaningful):
    rows = []
    violations = []
    for name, rec in archive.items():
        b = bounds.get(name)
        o = offline.get(name, {}).get("rows", {})
        low, source, fallback, adopted = lower_bound(b, rec if population == "heldout" else None)
        up, up_source = upper_bound(rec, o, adopted)
        adopted_limited = adopted is None
        if adopted is not None and up < adopted - Fraction(1, 10**6):
            violations.append((name, "upper below exact optimum"))
        for label, value in (("analytic", b["analytic"]), ("clairvoyant", b["clairvoyant"]),
                             ("root_shared", b["root_shared"]["value"])):
            if value is not None and adopted is not None and Fraction(value) > adopted:
                violations.append((name, f"{label} above exact optimum"))
        if low > up:
            violations.append((name, "lower above upper"))
        row = {"name": name, "family": rec.get("stratum") or rec.get("family"), "template": template(name),
               "operations": rec["factors"]["operations"], "worlds": rec["factors"]["worlds"],
               "actors": rec["factors"]["actors"], "root_ready": rec["factors"]["root_ready"],
               "tightness": rec["factors"]["global_tightness"], "jaccard": rec["factors"]["mean_required_jaccard"],
               "timing": rec["factors"]["early_to_optional_duration"], "L": float(low), "L_source": source,
               "L_fallback": fallback, "U": float(up), "U_source": up_source,
               "adopted_exact": float(adopted) if adopted is not None else None}
        for p in ("base", "selected", "lookahead", "fixed"):
            j = rec["rows"][p]
            if not ok(j):
                continue
            jv = Fraction(j["objective_fraction"]) if j.get("objective_fraction") else Fraction(j["objective_ms"])
            row[f"J_{p}"] = float(jv)
            row[f"Hach_{p}"] = float(jv - up)
            row[f"Hcert_{p}"] = float(jv - low)
            row[f"class_{p}"] = classify(jv, low, up, fallback, adopted_limited, *meaningful)
            gain = float(jv - up)
            row[f"meaningful_{p}"] = gain >= meaningful[0] * float(jv) or gain >= meaningful[1]
            if j.get("total_serial_ms") is not None:
                row[f"D_{p}"] = j["total_serial_ms"] - float(jv)
                row[f"ceiling_{p}"] = row[f"D_{p}"] + float(jv - low)
        for p, v in o.items():
            if v.get("objective") is not None:
                row[f"J_{p}"] = float(Fraction(v["objective"]))
        rows.append(row)
    return rows, violations


def summarize_classes(rows, policy, key="operations"):
    out = {"all": Counter(r[f"class_{policy}"] for r in rows if f"class_{policy}" in r)}
    for value in sorted({r[key] for r in rows}):
        out[f"{key}={value}"] = Counter(r[f"class_{policy}"] for r in rows if r[key] == value and f"class_{policy}" in r)
    return {k: dict(v) for k, v in out.items()}


def ladder(rows, archive):
    arms = ("serial", "parallel", "base", "lookahead", "fixed", "conventional", "generic", "selected",
            "one_step_generous", "two_step", "U", "adopted_exact", "L")
    table = {}
    for arm in arms:
        vals = []
        for r in rows:
            if arm in ("U", "L", "adopted_exact"):
                v = r.get(arm)
            elif arm == "serial":
                v = None
            elif arm == "parallel":
                w = archive[r["name"]]["rows"].get("wait")
                v = w["objective_ms"] if ok(w) else None
            else:
                v = r.get(f"J_{arm}") if f"J_{arm}" in r else (
                    archive[r["name"]]["rows"][arm]["objective_ms"] if ok(archive[r["name"]]["rows"].get(arm)) else None)
            if v is not None:
                vals.append((r["name"], v))
        table[arm] = {"coverage": len(vals), "mean": mean(v for _, v in vals) if vals else None}
    exact_rows = [r for r in rows if r["adopted_exact"] is not None]
    matched = {}
    for arm in ("wait", "base", "lookahead", "fixed", "selected", "two_step"):
        vals = [(r.get(f"J_{arm}") if f"J_{arm}" in r else archive[r["name"]]["rows"][arm]["objective_ms"]) for r in exact_rows]
        matched[arm] = mean(vals) if vals and None not in vals else None
    matched["adopted_exact"] = mean(r["adopted_exact"] for r in exact_rows) if exact_rows else None
    matched["n"] = len(exact_rows)
    return {"all": table, "exact_solved_matched": matched,
            "note": "wait = protected critical-path no-speculation (parallel mandatory); serial is not recorded in this archive"}


def spearman(x, y):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y)
    mx, my = mean(rx), mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else None


def structural(rows):
    gains = [r["Hach_base"] for r in rows]
    out = {"spearman_with_base_achievable_headroom": {}}
    for factor in ("operations", "worlds", "actors", "root_ready", "tightness", "jaccard", "timing"):
        pairs = [(r[factor], g) for r, g in zip(rows, gains) if r[factor] is not None]
        out["spearman_with_base_achievable_headroom"][factor] = spearman(*zip(*pairs)) if pairs else None
    for key in ("family", "operations", "worlds", "template"):
        groups = defaultdict(list)
        for r in rows:
            groups[r[key]].append(r)
        out[f"by_{key}"] = {str(k): {"n": len(v), "mean_achievable_base": mean(x["Hach_base"] for x in v),
                                    "mean_achievable_selected": mean(x["Hach_selected"] for x in v),
                                    "mean_certified_base": mean(x["Hcert_base"] for x in v),
                                    "positive_achievable_base": sum(x["Hach_base"] > TOL for x in v),
                                    "meaningful_base": sum(x["meaningful_base"] for x in v)}
                           for k, v in sorted(groups.items(), key=lambda kv: str(kv[0]))}
    positive = sorted((r["J_base"] - r["J_selected"] for r in rows), reverse=True)
    total = sum(positive)
    top = sorted(rows, key=lambda r: r["J_base"] - r["J_selected"], reverse=True)[:round(0.1 * len(rows))]
    out["top10_selected_gain"] = {"share": sum(positive[:len(top)]) / total if total else None,
                                  "family": dict(Counter(r["family"] for r in top)),
                                  "operations": dict(Counter(r["operations"] for r in top)),
                                  "worlds": dict(Counter(r["worlds"] for r in top)),
                                  "templates": dict(Counter(r["template"] for r in top))}
    return out


def hindsight(archive, offline):
    def serial(row, name):
        if not ok(row):
            return None
        if row.get("total_serial_ms") is not None:
            return row["total_serial_ms"]
        if row.get("evaluation_decision_work_ms") is not None:
            return row["objective_ms"] + row["evaluation_decision_work_ms"]  # upper approximation
        return None

    sets = {"base_vs_selected": ("base", "selected"), "cheap_protected": CHEAP,
            "all_recorded_online": ("base", "wait", "lookahead", "conventional", "generic", "complete", "short",
                                    "anytime", "selected")}
    out = {}
    for label, arms in sets.items():
        best, sel, base = [], [], []
        for name, rec in archive.items():
            vals = [serial(rec["rows"][a], name) for a in arms]
            vals = [v for v in vals if v is not None]
            best.append(min(vals))
            sel.append(serial(rec["rows"]["selected"], name))
            base.append(serial(rec["rows"]["base"], name))
        out[label] = {"label": "INSTANCE-LEVEL HINDSIGHT SELECTOR", "arms": list(arms),
                      "mean_improvement_over_base": mean(b - x for b, x in zip(base, best)),
                      "always_selected_improvement": mean(b - s for b, s in zip(base, sel))}
    return out


# --------------------------------------------------------------- model error


def model_error(rows):
    out = {}
    for policy in ("base", "strong", "lookahead"):
        out[policy] = {}
    search, regrets = [], defaultdict(list)
    per_condition = defaultdict(lambda: defaultdict(list))
    exceed = Counter()
    for case in rows:
        r = case["rows"]
        jb, js = r["correct"]["base"], r["correct"]["strong"]
        if not (ok(jb) and ok(js)):
            continue
        g = jb["objective_ms"] - js["objective_ms"]
        search.append(g)
        for tag, v in r.items():
            if tag == "correct":
                continue
            for policy in ("base", "strong", "lookahead"):
                if ok(v[policy]) and ok(r["correct"][policy]):
                    per_condition[tag][policy].append(v[policy]["objective_ms"] - r["correct"][policy]["objective_ms"])
            if ok(v["strong"]):
                rm = v["strong"]["objective_ms"] - js["objective_ms"]
                regrets[tag].append(rm)
                exceed[tag] += rm > g + TOL
    out = {"n": len(search), "search_gain": effect(search),
           "per_condition": {tag: {"strong_regret": effect(regrets[tag]),
                                   "fraction_regret_exceeds_search_gain": exceed[tag] / len(regrets[tag]) if regrets[tag] else None,
                                   "sensitivity": {p: quantiles(v) for p, v in per_condition[tag].items()},
                                   "robust_completion": {p: sum(ok(c["rows"][tag][p]) for c in rows) for p in ("base", "strong", "lookahead")}}
                             for tag in sorted(regrets)}}
    return out


# --------------------------------------------------------------- admission


def admission(rows):
    totals = Counter()
    per_instance = defaultdict(Counter)
    states = 0
    for case in rows:
        for st in case["dataset"]["rows"]:
            states += 1
            for key, value in st["counts"].items():
                if key.count(":") == 1:
                    totals[key] += value
                    per_instance[case["name"]][key] += value
    rules = sorted({k.split(":")[0] for k in totals})
    confusion = {}
    for rule in rules:
        c = {cell: totals[f"{rule}:{cell}"] for cell in ("TA", "FA", "FR", "TR")}
        safe = c["TA"] + c["FR"]
        unsafe = c["FA"] + c["TR"]
        confusion[rule] = {**c, "safe_admission_rate": c["TA"] / safe if safe else None,
                           "unsafe_admission_rate": c["FA"] / unsafe if unsafe else None,
                           "instances_with_unsafe_admission": sum(per_instance[n][f"{rule}:FA"] > 0 for n in per_instance)}
    traj = {}
    for rule in rules:
        runs = [case["trajectories"].get(rule) for case in rows if case["trajectories"].get(rule)]
        traj[rule] = {"robust_completion": sum(r["completion"] == 1 for r in runs), "n": len(runs),
                      "scenario_weighted_completion": mean(r["completion"] for r in runs) if runs else None,
                      "mean_waste": mean(r.get("waste", 0) for r in runs) if runs else None}
    robust = {c["name"]: c["trajectories"]["robust"] for c in rows}
    for rule in rules:
        common = [c for c in rows if ok(c["trajectories"].get(rule)) and ok(robust[c["name"]])]
        traj[rule]["mutually_complete"] = len(common)
        traj[rule]["objective_minus_robust_on_common"] = (mean(c["trajectories"][rule]["objective_ms"] - robust[c["name"]]["objective_ms"]
                                                                for c in common) if common else None)
    return {"states": states, "proposals": sum(totals[f"robust:{x}"] for x in ("TA", "FA", "FR", "TR")),
            "confusion": confusion, "trajectories": traj}


def choose_gamma(dev):
    gammas = [k for k in dev["confusion"] if k.startswith("risk_")]
    safe = [g for g in gammas if dev["confusion"][g]["FA"] == 0]
    if safe:
        return min(safe, key=lambda g: float(g.split("_")[1])), "smallest gamma with zero unsafe development admissions"
    best = min(gammas, key=lambda g: (dev["confusion"][g]["FA"], -dev["confusion"][g]["TA"]))
    return best, "minimum unsafe then maximum safe development admissions"


# --------------------------------------------------------------- main


def write_csv(path, rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def main(run):
    run = Path(run)
    out = run / "analysis"
    out.mkdir(exist_ok=True)
    heldout, larger = results(ARCHIVE / "heldout/results.json"), results(ARCHIVE / "larger/results.json")
    summary = {"history": history(heldout)}
    tiers = {t: results(run / t / "results.json") for t in ("bounds_heldout", "bounds_larger", "offline_heldout",
                                                            "offline_larger", "model_error", "admission_development",
                                                            "admission_heldout", "admission_larger")
             if (run / t / "results.json").exists()}
    violations = []
    for pop, archive, meaningful in (("heldout", heldout, (0.02, 100)), ("larger", larger, (0.03, 300))):
        if f"bounds_{pop}" not in tiers:
            continue
        rows, bad = headroom(pop, archive, tiers[f"bounds_{pop}"], tiers.get(f"offline_{pop}", {}), meaningful=meaningful)
        violations += bad
        write_csv(out / f"headroom_{pop}.csv", rows)
        clusters = [r["template"] for r in rows] if pop == "heldout" else None
        summary[f"headroom_{pop}"] = {
            "n": len(rows), "classes_base": summarize_classes(rows, "base"),
            "classes_selected": summarize_classes(rows, "selected"),
            "L_sources": dict(Counter(r["L_source"] for r in rows)),
            "U_sources": dict(Counter(r["U_source"] for r in rows)),
            "L_fallback": sum(r["L_fallback"] for r in rows),
            "adopted_exact_coverage": sum(r["adopted_exact"] is not None for r in rows),
            "achievable_base": effect([r["Hach_base"] for r in rows], clusters),
            "achievable_selected": effect([r["Hach_selected"] for r in rows], clusters),
            "certified_base": effect([r["Hcert_base"] for r in rows], clusters),
            "certified_selected": effect([r["Hcert_selected"] for r in rows], clusters),
            "relative_certified_base": quantiles([r["Hcert_base"] / r["J_base"] for r in rows]),
            "relative_achievable_base": quantiles([r["Hach_base"] / r["J_base"] for r in rows]),
            "meaningful_base": sum(r["meaningful_base"] for r in rows),
            "meaningful_selected": sum(r["meaningful_selected"] for r in rows),
            "ceiling_selected": quantiles([r["ceiling_selected"] for r in rows if "ceiling_selected" in r]),
            "two_step_minus_selected": effect([r["J_selected"] - r["J_two_step"] for r in rows if "J_two_step" in r], clusters
                                              if all("J_two_step" in r for r in rows) else None),
            "one_step_minus_selected": effect([r["J_selected"] - r["J_one_step_generous"] for r in rows if "J_one_step_generous" in r]),
            "ladder": ladder(rows, archive), "structure": structural(rows),
        }
    summary["hindsight_heldout"] = hindsight(heldout, tiers.get("offline_heldout"))
    summary["hindsight_larger"] = hindsight(larger, tiers.get("offline_larger"))
    if "model_error" in tiers:
        summary["model_error"] = model_error(list(tiers["model_error"].values()))
    for pop in ("development", "heldout", "larger"):
        key = f"admission_{pop}"
        if key in tiers:
            summary[key] = admission(list(tiers[key].values()))
    if "admission_development" in summary:
        summary["gamma_selected"] = choose_gamma(summary["admission_development"])
    summary["bound_violations"] = violations
    (out / "summary.json").write_text(json.dumps(summary, indent=1, default=str) + "\n")
    print(f"Wrote {out / 'summary.json'}; bound violations: {len(violations)}")
    return 0 if not violations else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
