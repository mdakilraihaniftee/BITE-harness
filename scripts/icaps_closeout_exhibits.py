#!/usr/bin/env python3
"""Generate checked closeout tables, statistics, and publication figures."""

import csv
import math
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean, median

from icaps_closeout import POPULATIONS, PUBLICATION, TRACK_A, read, records
from icaps_closeout_audit import checkpoints
from openvlharness.parsec_vl.research.experiments import save
from icaps_headroom_analysis import effect, spearman

F = Fraction


def certified_rows(run, population):
    reference = checkpoints(run / f"references_{population}")
    arch = records(PUBLICATION / population)
    offline = records(TRACK_A / f"offline_{population}")
    portfolio = records(run / f"portfolio_{population}")
    admission = records(run / f"admission_{population}")
    supplement = (records(run / "certificate_supplement") | records(run / "near_certificate_supplement")
                  if population == "larger" else {})
    for name, row in reference.items():
        low, up, pi_low, pi_up = map(F, (row["L_NA"], row["U_NA"], row["L_PI"], row["U_PI"]))
        historical = row["replay"]["historical_upper"] if row["replay"] else row["historical_U"]
        arm = row["U_NA_source"]
        if name in supplement:
            up = F(supplement[name]["upper"])
            pi_up = min(up, pi_up)
            arm = supplement[name]["winner"]
        gap = up - low
        near = 50 * gap <= up and gap <= 100
        status = "EXACT_BOUND_MATCH" if gap == 0 else "NEAR_OPTIMAL_CERTIFICATE" if near else "VALID_NONZERO_GAP"
        info = (max(F(), low - pi_up), up - pi_low)
        info_status = ("PROVEN_ZERO" if info[1] == 0 else "POSITIVE_LOWER" if info[0] > 0
                       else "NEAR_ZERO_UPPER" if info[1] <= 1 else "UNRESOLVED")
        a = arch[name]["rows"]
        p = portfolio[name]
        chosen = p["policies"][p["chosen"]]
        f = row["factors"]
        ad = admission[name]["shared_states"]
        base = F(a["base"]["objective_fraction"])
        off = [F(v["objective"]) for v in offline[name]["rows"].values() if v["objective"] is not None]
        offline_best = min(off)
        selected = F(a["selected"]["objective_fraction"])
        cheap = min(F(p["policies"][policy]["operational"]) for policy in ("base", "lookahead", "fixed_canonical"))
        cert = row["base_certificate"]
        yield {"name": name, "population": population, "template": row["template"], "operations": f["operations"],
               "initial_ready_width": f["root_ready"], "worlds": f["worlds"], "guards": f["guards"],
               "overlap": f["mean_required_jaccard"], "budget_tightness": f["global_tightness"],
               "lower_NA": float(low), "upper_NA": float(up), "lower_PI": float(pi_low), "upper_PI": float(pi_up),
               "lower_NA_fraction": str(low), "upper_NA_fraction": str(up),
               "lower_PI_fraction": str(pi_low), "upper_PI_fraction": str(pi_up),
               "exact_tolerance_ms": 0, "price_lower": float(info[0]), "price_upper": float(info[1]), "price_status": info_status,
               "pi_exact": pi_low == pi_up, "na_exact": low == up, "na_exact_solver": row["NA_exact_reference"],
               "joint_exact": low == up and pi_low == pi_up, "certificate": status, "base_certificate": cert,
               "historical_base_certificate": row["historical_base_certificate"],
               "upper_policy": arm, "historical_upper": float(F(historical)), "objective": row["objective_identity"],
               "lower_derivation": row["historical_L_source"] if F(row["historical_L"]) >= pi_low else "matched_PI",
               "policy_class": row["policy_class"], "upper_validation": "full-support independent replay" if row["replay"]
               else "exact historical solver or finite-support historical policy evaluation",
               "absolute_gap": float(gap), "relative_gap": float(gap / up) if up else 0,
               "base": float(base), "bounded_rollout_gain": float(base - selected),
               "bounded_rollout_serialized_gain_archived": a["base"]["total_serial_ms"] - a["selected"]["total_serial_ms"],
               "cheap_hindsight_gain": float(base - cheap), "offline_gain": float(base - offline_best),
               "achievable_headroom": float(base - F(historical)), "verified_replay_headroom": float(base - up),
               "certified_headroom": float(base - low), "portfolio_gain": float(base - F(chosen["operational"])),
               "portfolio_serialized_gain": float(base) + p["policies"]["base"]["decision_ms"]
                   - (float(F(chosen["operational"])) + chosen["decision_ms"] + p["selection_overhead"]["selected_rule_ms"]),
               "portfolio_policy": p["chosen"], "portfolio_deliberation_ms": chosen["decision_ms"] + p["selection_overhead"]["selected_rule_ms"],
               "selected_reference_limits": sum(v["status"] != "EXACT" for v in row["PI_worlds"].values()),
               "selected_deadlines": sum(value for key,value in a["selected"].get("status_counts",{}).items() if "deadline" in key),
               "admission_proposals": sum(s["proposals"] for s in ad),
               "summed_safe_rejected": sum(s["counts"].get("summed:FR",0) for s in ad),
               "hard_unsafe_admitted": sum(s["counts"].get("hard:FA",0) for s in ad),
               "meaningful_historical_gain": (base - F(historical) >= (100 if population == "heldout" else 300)
                or (base - F(historical)) / base >= (F(2,100) if population == "heldout" else F(3,100)))}


def group_summary(rows, group_fields):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[f] for f in group_fields)].append(row)
    fields = ("base", "historical_upper", "achievable_headroom", "verified_replay_headroom", "certified_headroom",
              "bounded_rollout_gain", "bounded_rollout_serialized_gain_archived", "portfolio_gain", "portfolio_serialized_gain",
              "portfolio_deliberation_ms", "offline_gain", "cheap_hindsight_gain", "price_lower", "price_upper")
    counts = ("na_exact", "na_exact_solver", "pi_exact", "joint_exact", "meaningful_historical_gain", "admission_proposals",
              "summed_safe_rejected", "hard_unsafe_admitted", "selected_reference_limits", "selected_deadlines")
    results = []
    for keys, items in sorted(groups.items()):
        results.append({**dict(zip(group_fields, keys)), "n": len(items),
            "template_count": len({i["template"] for i in items}),
            **{f"mean_{k}": mean(r[k] for r in items) for k in fields},
            **{k: sum(r[k] for r in items) for k in counts},
            **{k: sum(r["price_status"] == k for r in items) for k in ("PROVEN_ZERO", "NEAR_ZERO_UPPER", "POSITIVE_LOWER", "UNRESOLVED")},
            **{f"base_{c}": sum(r["base_certificate"] == c for r in items)
               for c in ("EXACT_BOUND_MATCH","NEAR_OPTIMAL_CERTIFICATE","VALID_NONZERO_GAP")},
            **{f"certificate_{c}": sum(r["certificate"] == c for r in items)
               for c in ("EXACT_BOUND_MATCH","NEAR_OPTIMAL_CERTIFICATE","VALID_NONZERO_GAP")},
            })
    return results


def write_csv(path, rows):
    if not rows:
        return
    columns = list(dict.fromkeys(key for row in rows for key in row))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def latex(path, columns, rows):
    def fmt(value):
        if isinstance(value, float):
            return f"{value:.2f}"
        return str(value).replace("_", r"\_").replace("%", r"\%").replace("&", r"\&")

    fmt_row = lambda values: " & ".join(map(fmt, values)) + r" \\" + "\n"
    path.write_text(r"\begin{tabular}{" + "l" + "r" * (len(columns) - 1) + "}\n" + r"\toprule" + "\n"
                    + fmt_row(columns) + r"\midrule" + "\n" + "".join(fmt_row(row) for row in rows)
                    + r"\bottomrule" + "\n" + r"\end{tabular}" + "\n")


def figures(run, rows, summary):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colors = ("#0072B2", "#E69F00", "#009E73", "#CC79A7", "#D55E00")
    directory = run / "figures"
    directory.mkdir(exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})

    def output(fig, name):
        for ext in ("pdf", "png"):
            fig.savefig(directory / f"{name}.{ext}", bbox_inches="tight", dpi=200)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.3, 2.4))
    ax.axis("off")
    ax.text(.02, .56, "Pay probe q\nCost 1", va="center", bbox={"edgecolor":colors[0],"facecolor":"white"})
    for y, label in ((.79,"World A, evidence a"),(.35,"World B, evidence b")):
        ax.annotate(f"{label}\nCost 1", xy=(.25,.56), xytext=(.36,y),
                    arrowprops={"arrowstyle":"<-","color":colors[0]}, ha="left", va="center")
    ax.text(.69,.8,"Budget 2 in every world", weight="bold")
    ax.text(.69,.55,"Hard cap accepts q + a.\nWorld B then needs 3 charges.", va="center", color=colors[4])
    ax.text(.69,.27,"Scenario-wise protection waits.\nThe observed branch fits 2 charges.", va="center", color=colors[2])
    output(fig, "01-budget-starvation")

    a = read(run / "admission_heldout/summary.json")["views"]
    for view, name in (("trajectory_matched_spec","02-admission-frontier"),
                       ("invariant_holds","admission-invariant"), ("archived_common","admission-common"),
                       ("trajectory_matched","admission-matched-all")):
        fig, ax = plt.subplots(figsize=(5.7,3.3))
        points = defaultdict(list)
        no_unsafe = []
        for key, rec in a[view].items():
            if key == "ready":
                continue
            safe, unsafe = rec["TA"] + rec["FR"], rec["FA"] + rec["TR"]
            if not safe or not unsafe:
                no_unsafe.append(key.replace("risk_", "γ="))
                continue
            points[(rec["FA"]/unsafe,rec["TA"]/safe)].append(key)
        for (x,y), keys in points.items():
            color = colors[2] if "robust" in keys else colors[4] if "summed" in keys else colors[0]
            ax.scatter(x, y, color=color)
            names = {"robust":"Scenario-wise", "summed":"Summed reserve", "hard":"Hard cap", "expected":"Expected"}
            label = " / ".join(names[key] if key in names else key.replace("risk_","γ=") for key in keys)
            offset = (-4,-13) if "hard" in keys else (-4,5) if x > .88 else (4,5)
            ax.annotate(label, (x,y), xytext=offset, textcoords="offset points",
                        ha="right" if x > .88 else "left", fontsize=7)
        titles = {
            "trajectory_matched_spec": "Mandatory-first speculative offers (n=4,700)",
            "archived_common": "Original common-state offers (n=8,578)",
            "trajectory_matched": "Matched mandatory-first offers (n=8,578)",
            "invariant_holds": "Rule-specific invariant-conditioned offers",
        }
        if no_unsafe:
            ax.text(.98,.08,"Undefined unsafe-admission rate: " + ", ".join(no_unsafe),
                    ha="right", fontsize=7, transform=ax.transAxes)
        ax.set(xlim=(-.04,1.09), ylim=(-.05,1.10), xlabel="Unsafe proposals admitted / unsafe proposals",
               ylabel="Affordable proposals admitted / affordable proposals", title=titles[view])
        output(fig, name)

    fig, ax = plt.subplots(figsize=(6.3,3.3))
    metrics = ("mean_cheap_hindsight_gain", "mean_bounded_rollout_gain", "mean_portfolio_gain",
               "mean_offline_gain", "mean_certified_headroom")
    x = list(range(len(metrics)))
    for i, row in enumerate(summary["populations"]):
        ax.bar([k + (i-.5)*.34 for k in x], [row[m] for m in metrics], width=.34,
               color=colors[i], label=f'{row["population"]} (n={row["n"]})')
    ax.set_xticks(x, ["Cheap\nceiling","Bounded\nrollout","Frozen\nportfolio","Offline\nrollout","Certified\nceiling"])
    ax.set_ylabel("Mean improvement over base (ms-equivalent)")
    ax.axhline(0, color="#444444", linewidth=.7)
    ax.legend(frameon=False)
    output(fig, "03-headroom")

    fig, axes = plt.subplots(1,2,figsize=(6.7,3.1),sharey=False)
    for ax, pop in zip(axes, POPULATIONS):
        items = sorted([r for r in rows if r["population"] == pop], key=lambda r:(r["price_upper"],r["price_lower"]))
        xs = list(range(1,len(items)+1))
        ax.fill_between(xs, [r["price_lower"] for r in items], [r["price_upper"] for r in items],
                        color=colors[0], alpha=.25, label="Information value interval")
        ax.scatter([i for i,r in zip(xs,items) if r["joint_exact"]],
                   [r["price_upper"] for r in items if r["joint_exact"]], color=colors[0], s=7, label="Joint exact")
        ax.scatter(xs, [r["base"]-r["upper_NA"] for r in items], color=colors[1], alpha=.6, s=8,
                   label="Base gap lower endpoint")
        label = "Primary" if pop == "heldout" else "Larger"
        ax.set(title=f"{label} (n={len(items)})")
    axes[0].set_ylabel("Weighted objective difference (ms-equivalent)")
    axes[-1].legend(frameon=False, fontsize=7)
    fig.supxlabel("Instance rank by upper bound on information value", fontsize=9)
    fig.subplots_adjust(bottom=.17, wspace=.28)
    output(fig, "04-price-of-uncertainty")

    fresh = run / "structural_generalization/summary.json"
    if fresh.exists():
        values = read(fresh)["cell_averages"]
        fig, axes = plt.subplots(1,2,figsize=(6.7,3.1),sharey=True)
        for ax, wide in zip(axes, ("narrow","wide")):
            for i, (overlap, spec) in enumerate((("low",False),("low",True),("high",False),("high",True))):
                records = [r for r in values if r["width"]==wide and r["overlap"]==overlap and r["speculation"]==spec]
                ax.plot([r["size"] for r in records], [r["base_achievable_headroom"] for r in records],
                        marker="o", color=colors[i], linestyle="-" if spec else "--",
                        label=f'{overlap} overlap, {"speculation" if spec else "control"}')
            ax.set(title=wide.title(), xlabel="Operations")
        axes[0].set_ylabel("Base achievable headroom (ms-equivalent)")
        axes[1].legend(frameon=False, fontsize=6)
        output(fig, "05-structural-generalization")


def run_exhibits(run):
    rows = [r for p in POPULATIONS for r in certified_rows(run,p)]
    tables = run / "tables"
    tables.mkdir(exist_ok=True)
    write_csv(tables / "instance_certificates.csv", rows)
    summary = {"populations": group_summary(rows, ("population",)), "sizes": group_summary(rows, ("population","operations")),
               "templates": group_summary(rows, ("population","template"))}
    write_csv(tables / "population_summary.csv", summary["populations"])
    write_csv(tables / "size_summary.csv", summary["sizes"])
    write_csv(tables / "template_summary.csv", summary["templates"])
    admission_rows = []
    for pop in POPULATIONS:
        admission = read(run / f"admission_{pop}/summary.json")
        admission_rows += [{"population": pop, "view": view, "policy": policy, **vals}
                           for view, rules in admission["views"].items() for policy, vals in rules.items()]
    write_csv(tables / "admission_confusion.csv", admission_rows)
    for view in ("invariant_holds", "trajectory_matched", "policy_reachable"):
        write_csv(tables / f"admission_{view}.csv", [r for r in admission_rows if r["view"] == view])
    ports = []
    for pop in POPULATIONS:
        port = read(run / f"portfolio_{pop}/summary.json")
        ports += [{"population": pop, "policy": name, **item} for name,item in port["constants"].items()]
        ports.append({"population":pop,"policy":"frozen portfolio","serialized_mean":port["portfolio_serialized"],
                      "operational_mean":port["portfolio_operational"]})
    write_csv(tables / "portfolio_computation.csv", [{**r, "included_deliberation_ms":r["serialized_mean"]-r["operational_mean"]} for r in ports])
    summary["associations"] = {}
    summary["paired"] = {}
    summary["paired_relative_to_base"] = {}
    for pop in POPULATIONS:
        items = [r for r in rows if r["population"]==pop]
        labels = [r["template"] for r in items]
        summary["paired"][pop] = {p: effect([r[p] for r in items],labels)
                                  for p in ("bounded_rollout_gain","bounded_rollout_serialized_gain_archived","portfolio_serialized_gain","offline_gain")}
        summary["paired_relative_to_base"][pop] = {
            p: effect([r[p] / r["base"] for r in items],labels)
            for p in ("bounded_rollout_gain","bounded_rollout_serialized_gain_archived","portfolio_serialized_gain","offline_gain")}
        summary["associations"][pop] = {}
        for feature in ("operations","initial_ready_width","overlap","budget_tightness","guards"):
            valid = [r for r in items if r[feature] is not None]
            if len(set(r[feature] for r in valid)) > 1:
                summary["associations"][pop][feature] = {
                    "achievable_headroom": spearman([r[feature] for r in valid],[r["achievable_headroom"] for r in valid]),
                    "price_upper": spearman([r[feature] for r in valid],[r["price_upper"] for r in valid])}
        meaningful = [r for r in items if r["meaningful_historical_gain"]]
        summary["associations"][pop]["meaningful_template_counts"] = dict(Counter(r["template"] for r in meaningful))
        summary["associations"][pop]["operational_headroom_exceeds_information"] = sum(
            r["verified_replay_headroom"] > r["price_upper"] for r in items)
    latex(tables / "headroom.tex", ("Population","n","Exact","Near only","PI exact","Zero PI","Mean base gap"),
          [(r["population"],r["n"],r["certificate_EXACT_BOUND_MATCH"],r["certificate_NEAR_OPTIMAL_CERTIFICATE"],
            r["pi_exact"],r["PROVEN_ZERO"],r["mean_achievable_headroom"]) for r in summary["populations"]])
    latex(tables / "admission.tex", ("Policy","Safe yes","Unsafe yes","Safe no","Unsafe no"),
          [(r["policy"],r["TA"],r["FA"],r["FR"],r["TR"]) for r in admission_rows
           if r["population"]=="heldout" and r["view"]=="trajectory_matched"])
    old = read(run / "historical_reanalysis/analysis/summary.json")
    for dest, source in (("model_error",old["model_error"]),("production_timing",read(run/"production_timing/summary.json")),
                         ("verification",read(run/"independent-audit.json"))):
        save(tables / f"{dest}.json",source)
    routes = run / "supplementary_route_study/summary.json"
    if routes.exists():
        save(tables / "track_d.json", read(routes))
    fresh = run / "structural_generalization/summary.json"
    if fresh.exists():
        write_csv(tables / "fresh_factorial.csv",read(fresh)["cell_averages"])
    save(run / "study_summary.json", summary)
    figures(run, rows, summary)
