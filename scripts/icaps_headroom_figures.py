#!/usr/bin/env python3
"""Figures and tables for Track A (headroom) and Track D (recovery) from analysis outputs and raw records.

    python scripts/icaps_headroom_figures.py RUN_A [RUN_D]
Writes vector PDFs, PNG previews and Markdown/CSV tables. Weighted objectives
are labelled "ms-equivalent", never physical latency.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

COLORS = {"base": "#4C72B0", "selected": "#DD8452", "lookahead": "#55A868", "fixed": "#8172B3",
          "two_step": "#C44E52", "safe": "#55A868", "unsafe": "#C44E52"}


def save(fig, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path.with_suffix(".pdf"))
    fig.savefig(path.with_suffix(".png"), dpi=150)
    plt.close(fig)


def rows(path):
    with open(path) as handle:
        out = []
        for r in csv.DictReader(handle):
            out.append({k: _num(v) for k, v in r.items()})
        return out


def _num(v):
    if v in ("", None):
        return None
    if v in ("True", "False"):
        return v == "True"
    try:
        return float(v)
    except ValueError:
        return v


def label_points(ax, points):
    """Annotate scatter points, stacking labels of (near-)coincident points."""
    placed = []
    for name, x, y in points:
        k = sum(1 for px, py in placed if abs(px - x) < 2 and abs(py - y) < 2)
        ax.annotate(name, (x, y), xytext=(4, 7 * k), textcoords="offset points", fontsize=6)
        placed.append((x, y))


def md_table(path, header, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(x) for x in r) + " |" for r in body]
    path.with_suffix(".md").write_text("\n".join(lines) + "\n")
    with open(path.with_suffix(".csv"), "w", newline="") as handle:
        csv.writer(handle).writerows([header, *body])


def fmt(x, d=2):
    return "—" if x is None else (f"{x:.{d}f}" if isinstance(x, float) else str(x))


def track_a(run):
    fig_dir, tab_dir = run / "figures", run / "tables"
    s = json.loads((run / "analysis/summary.json").read_bytes())
    h = rows(run / "analysis/headroom_heldout.csv")
    larger = rows(run / "analysis/headroom_larger.csv") if (run / "analysis/headroom_larger.csv").exists() else []

    # 1 starvation witness (schematic of the declared fixed-obligation example)
    fig, ax = plt.subplots(figsize=(6, 2.6))
    ax.axis("off")
    ax.text(0.01, 0.85, "Remaining budget 3; one pending observation", fontsize=10, weight="bold")
    ax.text(0.01, 0.6, "World A requires  A1 → A2", fontsize=10)
    ax.text(0.01, 0.42, "World B requires  B1 → B2 → B3", fontsize=10)
    ax.text(0.01, 0.18, "Start A1 early: in B, A1 + B1 + B2 + B3 = 4 > 3  (starvation)", color=COLORS["unsafe"], fontsize=9)
    ax.text(0.01, 0.02, "Start B1 early: A needs B1 + A1 + A2 = 3; B reuses B1: 3  (affordable)", color=COLORS["safe"], fontsize=9)
    save(fig, fig_dir / "A01-starvation-witness")

    # 2 certified vs achievable intervals (relative, base)
    ordered = sorted(h, key=lambda r: r["Hcert_base"] / r["J_base"])
    fig, ax = plt.subplots(figsize=(7, 3.2))
    for k, r in enumerate(ordered):
        lo, hi = 100 * r["Hach_base"] / r["J_base"], 100 * r["Hcert_base"] / r["J_base"]
        ax.plot([k, k], [lo, hi], color="#999999", lw=0.8)
        ax.plot(k, lo, ".", color=COLORS["two_step"], ms=2.5)
    ax.axhline(2, ls="--", color="k", lw=0.7)
    ax.set_xlabel("Primary instances (sorted by certified upper headroom)")
    ax.set_ylabel("Headroom of protected base (% of J)")
    ax.set_title("Achievable (dot) to certified upper (bar end) headroom")
    save(fig, fig_dir / "A02-headroom-intervals")

    # 3 cheap-policy quality on adopted-exact instances
    exact = [r for r in h if r["adopted_exact"] is not None]
    fig, ax = plt.subplots(figsize=(6, 3))
    for p in ("base", "lookahead", "fixed", "selected"):
        gaps = sorted(100 * (r[f"J_{p}"] - r["adopted_exact"]) / r["adopted_exact"] for r in exact if r.get(f"J_{p}") is not None)
        ax.plot(range(len(gaps)), gaps, label=p, color=COLORS[p])
    ax.set_xlabel(f"Exact-solved primary instances (n={len(exact)}, sorted)")
    ax.set_ylabel("Gap to adopted optimum (%)")
    ax.legend()
    save(fig, fig_dir / "A03-cheap-policy-exact-gap")

    # 4 headroom by graph size
    sizes = sorted({int(r["operations"]) for r in h})
    fig, ax = plt.subplots(figsize=(6, 3))
    data_c = [[100 * r["Hcert_base"] / r["J_base"] for r in h if int(r["operations"]) == n] for n in sizes]
    data_a = [[100 * r["Hach_base"] / r["J_base"] for r in h if int(r["operations"]) == n] for n in sizes]
    ax.boxplot(data_c, positions=[i - 0.18 for i in range(len(sizes))], widths=0.3, patch_artist=True,
               boxprops={"facecolor": "#cccccc"})
    ax.boxplot(data_a, positions=[i + 0.18 for i in range(len(sizes))], widths=0.3, patch_artist=True,
               boxprops={"facecolor": COLORS["two_step"]})
    ax.set_xticks(range(len(sizes)), [str(n) for n in sizes])
    ax.set_xlabel("Operations")
    ax.set_ylabel("Base headroom (% of J)")
    ax.set_title("Grey: certified upper; red: achievable")
    save(fig, fig_dir / "A04-headroom-by-size")

    # 5 concentration of the selected policy's improvement over base
    gains = sorted((r["J_base"] - r["J_selected"] for r in h), reverse=True)
    total = sum(gains)
    cum, acc = [], 0.0
    for g in gains:
        acc += g
        cum.append(100 * acc / total)
    fig, ax = plt.subplots(figsize=(5, 3))
    ax.plot([100 * (i + 1) / len(gains) for i in range(len(gains))], cum, color=COLORS["selected"])
    ax.set_xlabel("Top fraction of instances (%)")
    ax.set_ylabel("Share of total improvement (%)")
    save(fig, fig_dir / "A05-gain-concentration")

    # 6 planning cost vs operational gain
    fig, ax = plt.subplots(figsize=(5, 3))
    ax.scatter([r["D_selected"] for r in h], [r["J_base"] - r["J_selected"] for r in h], s=8, color=COLORS["selected"])
    ax.set_xscale("symlog", linthresh=1)
    ax.set_yscale("symlog", linthresh=1)
    ax.set_xlabel("Serialized decision cost of selected (ms)")
    ax.set_ylabel("Operational gain over base (ms-eq)")
    save(fig, fig_dir / "A06-planning-cost-vs-gain")

    # 7 hindsight selectors
    hs = s["hindsight_heldout"]
    labels = ["always selected", "hindsight base|selected", "hindsight cheap", "hindsight all online"]
    vals = [hs["base_vs_selected"]["always_selected_improvement"], hs["base_vs_selected"]["mean_improvement_over_base"],
            hs["cheap_protected"]["mean_improvement_over_base"], hs["all_recorded_online"]["mean_improvement_over_base"]]
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.bar(labels, vals, color=["#DD8452", "#999999", "#999999", "#999999"])
    ax.set_ylabel("Mean serialized improvement over base (ms-eq)")
    ax.tick_params(axis="x", labelsize=7)
    save(fig, fig_dir / "A07-hindsight-selectors")

    # 8 model error vs search gain
    if "model_error" in s:
        me = s["model_error"]
        tags = list(me["per_condition"])
        fig, ax = plt.subplots(figsize=(7, 3))
        ax.bar(tags, [me["per_condition"][t]["strong_regret"]["mean"] for t in tags], color="#C44E52", label="model-error regret (strong)")
        ax.axhline(me["search_gain"]["mean"], color="#4C72B0", ls="--", label="search gain (base→strong, correct model)")
        ax.set_ylabel("ms-equivalent")
        ax.tick_params(axis="x", labelsize=7, rotation=30)
        ax.legend(fontsize=7)
        save(fig, fig_dir / "A08-model-error-vs-search")

    # 9 admission frontier
    adm = s.get("admission_heldout")
    if adm:
        fig, ax = plt.subplots(figsize=(5, 3.4))
        pts = []
        for rule, c in adm["confusion"].items():
            safe = c["TA"] + c["FR"]
            unsafe = c["FA"] + c["TR"]
            x = c["FR"] / safe if safe else 0
            y = c["FA"] / unsafe if unsafe else 0
            ax.scatter(100 * x, 100 * y, s=18)
            pts.append((rule, 100 * x, 100 * y))
        label_points(ax, pts)
        ax.set_xlabel("Affordable proposals rejected (%)")
        ax.set_ylabel("Unaffordable proposals admitted (%)")
        ax.set_title("Common-proposal admission frontier (primary)")
        save(fig, fig_dir / "A09-admission-frontier")

    # 10 runtime repeatability
    rt = run / "runtime/analysis.json"
    if rt.exists():
        r = json.loads(rt.read_bytes())
        diffs = [abs(p["signed_later_minus_earlier"]) for p in r["same_policy_pairs"]]
        fig, axes = plt.subplots(1, 2, figsize=(8, 3))
        axes[0].hist(diffs, bins=30, color="#4C72B0")
        axes[0].axvline(r["noise"]["tau_global_p95"], color="k", ls="--")
        axes[0].set_xlabel("|same-policy evidence-ready difference| (ms)")
        f = r["fidelity"]["archived"]
        names = ["2 ms", "global τ", "config τ"]
        vals = [100 * f[k]["agreement"] for k in ("2ms", "tau_global", "tau_config")]
        axes[1].bar(names, vals, color="#999999")
        axes[1].set_ylabel("Archived tie/direction agreement (%)")
        save(fig, fig_dir / "A10-runtime-repeatability")

    # tables
    hd = s["headroom_heldout"]
    order = ["EXACTLY CERTIFIED", "NEAR-OPTIMAL CERTIFICATE", "IMPROVEMENT DEMONSTRATED", "REFERENCE LIMIT REACHED", "REFERENCE TOO LOOSE"]
    body = []
    for key, counts in hd["classes_base"].items():
        body.append([key, *[counts.get(c, 0) for c in order]])
    md_table(tab_dir / "A-classification-base", ["stratum", *order], body)
    body = [[key, *[counts.get(c, 0) for c in order]] for key, counts in hd["classes_selected"].items()]
    md_table(tab_dir / "A-classification-selected", ["stratum", *order], body)
    if larger:
        hl = s["headroom_larger"]
        body = [[key, *[counts.get(c, 0) for c in order]] for key, counts in hl["classes_base"].items()]
        md_table(tab_dir / "A-classification-larger-base", ["stratum", *order], body)
    lad = hd["ladder"]["all"]
    md_table(tab_dir / "A-value-ladder", ["arm", "coverage", "mean J (ms-eq)"],
             [[k, v["coverage"], fmt(v["mean"])] for k, v in lad.items()])
    if adm:
        md_table(tab_dir / "A-admission-confusion", ["rule", "TA", "FA", "FR", "TR", "instances with unsafe admission"],
                 [[k, c["TA"], c["FA"], c["FR"], c["TR"], c["instances_with_unsafe_admission"]] for k, c in adm["confusion"].items()])
    if "model_error" in s:
        me = s["model_error"]
        md_table(tab_dir / "A-model-error", ["condition", "strong regret mean", "median", "fraction regret > search gain",
                                            "base sensitivity mean", "lookahead sensitivity mean"],
                 [[t, fmt(v["strong_regret"]["mean"]), fmt(v["strong_regret"]["median"]),
                   fmt(v["fraction_regret_exceeds_search_gain"], 3),
                   fmt(v["sensitivity"].get("base", {}).get("mean")), fmt(v["sensitivity"].get("lookahead", {}).get("mean"))]
                  for t, v in me["per_condition"].items()])


def track_d(run):
    fig_dir, tab_dir = run / "figures", run / "tables"
    s = json.loads((run / "analysis/summary.json").read_bytes())
    h = s["heldout"]
    # D1 schematic of the nonanticipativity witness
    fig, ax = plt.subplots(figsize=(6, 2.4))
    ax.axis("off")
    ax.text(0.01, 0.85, "Budget 2; a, b, q cost 1; q runs after a OR b and reveals the world", fontsize=9, weight="bold")
    ax.text(0.01, 0.62, "World A: requires {a, q}  (clairvoyant: a → q = 2)", fontsize=9)
    ax.text(0.01, 0.45, "World B: requires {b, q}  (clairvoyant: b → q = 2)", fontsize=9)
    ax.text(0.01, 0.2, "Nonanticipative: must commit to a or b before q; the wrong world then needs 3 > 2",
            color=COLORS["unsafe"], fontsize=9)
    ax.text(0.01, 0.02, "Per-world check: FEASIBLE; exact AND-OR and independent enumeration: INFEASIBLE", fontsize=8)
    save(fig, fig_dir / "D02-per-world-vs-nonanticipative")
    # safety-permissiveness
    fig, ax = plt.subplots(figsize=(5, 3.4))
    pts = []
    for m, c in h["confusion"].items():
        viable = c.get("TA", 0) + c.get("FR", 0)
        bad = c.get("FA", 0) + c.get("TR", 0)
        x, y = 100 * c.get("FR", 0) / viable, 100 * c.get("FA", 0) / bad
        ax.scatter(x, y, s=18)
        pts.append((m, x, y))
    label_points(ax, pts)
    ax.set_xlabel("Viable proposals rejected (%)")
    ax.set_ylabel("Nonviable proposals admitted (%)")
    ax.set_title("Track D held-out safety vs permissiveness")
    save(fig, fig_dir / "D05-safety-permissiveness")
    # computation
    methods = ["fresh", "incremental", "hybrid", "repair", "reuse"]
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.bar(methods, [h["query_ms"][m]["mean"] for m in methods], color="#999999", label="mean")
    ax.scatter(methods, [h["query_ms"][m]["p95"] for m in methods], color="k", label="p95", zorder=3)
    ax.set_ylabel("Admission computation per query (ms)")
    ax.legend()
    save(fig, fig_dir / "D06-repeated-admission-computation")
    # opportunity
    opp = h["opportunity"]
    pols = ["cheapest", "fastest", "combined", "fixed_route", "rollout1", "rollout2"]
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.bar(pols, [100 * opp[p]["mean_relative_regret"] for p in pols], color="#C44E52")
    ax.set_ylabel("Mean regret vs exact robust optimum (%)")
    ax.set_title("Alternative-fulfillment scheduling value (single worker)")
    ax.tick_params(axis="x", labelsize=7)
    save(fig, fig_dir / "D09-alternative-fulfillment-value")
    # scaling
    if "stress" in s:
        st = s["stress"]["root_ms_by_operations"]
        xs = sorted(int(k) for k in st)
        fig, ax = plt.subplots(figsize=(5, 3))
        ax.plot(xs, [st[str(x)]["mean"] for x in xs], "o-", label="mean")
        ax.plot(xs, [st[str(x)]["max"] for x in xs], "s--", label="max")
        ax.set_yscale("log")
        ax.set_xlabel("Operations")
        ax.set_ylabel("Exact root viability (ms)")
        ax.legend()
        save(fig, fig_dir / "D10-scalability")
    md_table(tab_dir / "D-admission-confusion", ["method", "TA", "FA", "FR", "TR", "instances with false-safe"],
             [[m, c.get("TA", 0), c.get("FA", 0), c.get("FR", 0), c.get("TR", 0), h["instances_with_false_safe"][m]]
              for m, c in h["confusion"].items()])
    md_table(tab_dir / "D-computation", ["method", "mean ms", "median ms", "p95 ms", "max ms"],
             [[m, fmt(v["mean"], 4), fmt(v["median"], 4), fmt(v["p95"], 4), fmt(v["max"], 2)] for m, v in h["query_ms"].items()])
    md_table(tab_dir / "D-opportunity", ["policy", "evaluated", "robust failures", "mean regret", "median regret", "optimal", ">=5%"],
             [[p, v["evaluated"], v["robust_failures"], fmt(v["mean_relative_regret"], 4), fmt(v["median_relative_regret"], 4),
               v["optimal"], v["regret_ge_5pct"]] for p, v in opp.items() if isinstance(v, dict)])


def main(argv):
    track_a(Path(argv[1]))
    if len(argv) > 2:
        track_d(Path(argv[2]))
    print("figures and tables written")


if __name__ == "__main__":
    main(sys.argv)
