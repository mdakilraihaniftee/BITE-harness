"""Derive numerical summaries and publication exhibits directly from run records."""

import csv
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
from random import Random
from statistics import median

from capacity_audit import rows

from openvlharness.parsec_vl.research.normalform_historical import load_archive
from openvlharness.parsec_vl.research.normalform_study import wire_json
from openvlharness.parsec_vl.research.progressive_study import fingerprint, read, write


def qs(values):
    a = sorted(Q(v) for v in values)
    if not a:
        return {}
    return dict(
        zip(
            ("min", "q25", "median", "q75", "q90", "max"),
            (
                a[0],
                a[(len(a) - 1) // 4],
                median(a),
                a[(len(a) - 1) * 3 // 4],
                a[(len(a) - 1) * 9 // 10],
                a[-1],
            ),
        )
    )


def paired_median(values, seed):
    if not values:
        return None
    random = Random(seed)
    boot = sorted(median(random.choices(values, k=len(values))) for _ in range(2000))
    return median(values), boot[50], boot[1949]


def population_summary(data, seed):
    bound = [r for r in data if r.get("lower") is not None]
    match = [r for r in bound if r.get("upper") is not None]
    diffs = [Q(r["old_gap"]) - Q(r["new_gap"]) for r in match]
    refs = Counter(
        (r.get("independent") or {}).get("status", "NOT_ATTEMPTED") for r in data
    )
    energy = Counter()
    for r in data:
        for arm in r.get("energy", ()):
            energy[(arm["level"], arm["result"]["status"])] += 1
    return {
        "attempts": len(data),
        "statuses": Counter(r["status"] for r in data),
        "lower": len(bound),
        "upper": len(match),
        "strengthened_previous": sum(
            Q(r["lower"]) > Q(r.get("previous_normal", r["bounds"]["normal"]))
            for r in bound
        ),
        "capacity_strengthens_phase2": sum(
            Q(r.get("capacity_lower", r["lower"]))
            > Q(r.get("previous_normal", r["bounds"]["normal"]))
            for r in bound
        ),
        "strengthens_retained_closeout_lower": sum(
            r.get("retained_lower") is not None
            and Q(r["lower"]) > Q(r["retained_lower"])
            for r in bound
        ),
        "standalone_capacity_matches": sum(
            r.get("standalone_capacity_match", False) for r in bound
        ),
        "new_policy_covers": sum(r.get("new_policy_upper") is not None for r in bound),
        "improves_retained_closeout_upper": sum(
            r.get("retained_upper") is not None
            and r.get("upper") is not None
            and Q(r["upper"]) < Q(r["retained_upper"])
            for r in bound
        ),
        "final_above_simple": sum(
            Q(r["lower"]) > Q(r["bounds"]["simple"]) for r in bound
        ),
        "combined_above_simple": sum(
            Q(r["bounds"]["combined"]) > Q(r["bounds"]["simple"]) for r in bound
        ),
        "strict_information_lift": sum(
            r["bounds"]["information_lift"] is not None
            and Q(r["bounds"]["information_lift"]) > Q(r["bounds"]["combined"])
            for r in bound
        ),
        "strict_information_final": sum(
            r["bounds"]["information_lift"] is not None
            and Q(r["bounds"]["information_lift"])
            > max(
                Q(r["bounds"]["combined"]),
                Q(r.get("previous_normal", r["bounds"]["normal"])),
            )
            for r in bound
        ),
        "old_gap": qs(r["old_gap"] for r in match),
        "new_gap": qs(r["new_gap"] for r in match),
        "relative_gap": qs(
            (Q(r["upper"]) - Q(r["lower"])) / Q(r["lower"])
            for r in match
            if Q(r["lower"]) > 0
        ),
        "paired_gap_reduction": paired_median(diffs, seed),
        "strict_gap_reduction": sum(x > 0 for x in diffs),
        "reference": refs,
        "energy_query_dispositions": {" / ".join(k): v for k, v in energy.items()},
        "runtime_seconds": qs(r["seconds"] for r in bound),
    }


def table_write(out, name, fields, data):
    dest = out / "tables"
    dest.mkdir(exist_ok=True, parents=True)
    with (dest / f"{name}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(fields)
        writer.writerows(data)
    with (dest / f"{name}.md").open("w") as f:
        f.write("| " + " | ".join(fields) + " |\n")
        f.write("| " + " | ".join("---" for _ in fields) + " |\n")
        for row in data:
            f.write("| " + " | ".join(str(v) for v in row) + " |\n")
    with (dest / f"{name}.tex").open("w") as f:

        def esc(text):
            return str(text).replace("_", r"\_").replace("%", r"\%").replace("&", r"\&")

        f.write(r"\begin{tabular}{" + "l" + "r" * (len(fields) - 1) + "}\n")
        f.write(
            r"\toprule"
            + "\n"
            + " & ".join(map(esc, fields))
            + r" \\"
            + "\n"
            + r"\midrule"
            + "\n"
        )
        for row in data:
            f.write(" & ".join(map(esc, row)) + r" \\" + "\n")
        f.write(r"\bottomrule" + "\n" + r"\end{tabular}" + "\n")


def stats(out):
    stages = (
        "analytical",
        "development",
        "tiny",
        "heldout",
        "historical",
        "optional-information",
        "symbolic",
        "scaling",
        "workflows",
        "external",
    )
    data = {s: rows(out, s) for s in stages if (out / s / "results.json").exists()}
    historical = data["historical"]
    heldout = data["heldout"]
    groups = {
        s: data[s] for s in ("development", "tiny", "heldout", "historical", "scaling")
    }
    groups.update(
        {
            k: [r for r in historical if r["population"] == k]
            for k in ("fresh", "larger")
        }
    )
    groups["retained-heldout"] = [r for r in historical if r["population"] == "heldout"]
    proto = read(out / "protocol.json")
    summaries = {k: population_summary(v, proto["seed"]) for k, v in groups.items()}
    families = sorted({r["id"].split("-")[0] for r in heldout})
    family = {
        k: population_summary(
            [r for r in heldout if r["id"].startswith(k + "-")], proto["seed"]
        )
        for k in families
    }
    manifest = read(out / "manifest.json")["fresh"]
    distinct = len(
        {
            fingerprint(item | {"model": item["model"] | {"identity": ""}})
            for item in manifest
        }
    )
    shapes = len(
        {
            fingerprint(
                (
                    [(op["parents"], op["guard"]) for op in x["model"]["operations"]],
                    [w["required"] for w in x["model"]["worlds"]],
                    x["model"]["backbone"],
                    x["capacities"],
                    x["demands"],
                    x["dispatch"],
                )
            )
            for x in manifest
        }
    )
    policies = {}
    for pop in ("heldout", "historical"):
        dataset = data[pop]
        policy = {}
        for order in ("protected", "mandatory", "critical", "latest", "informed"):
            available = []
            strict = 0
            worse = 0
            pairs = 0

            def arm_value(r, arm):
                v = r.get("policies", {}).get(arm, {})
                return v.get("value", v.get("replay", {}).get("objective"))

            for r in dataset:
                x, y = arm_value(r, order), arm_value(r, "protected")
                if x is not None:
                    available.append(x)
                if x is not None and y is not None:
                    pairs += 1
                    strict += Q(x) < Q(y)
                    worse += Q(x) > Q(y)
            policy[order] = {
                "verified": len(available),
                "vs_protected_better": strict,
                "vs_protected_worse": worse,
                "paired": pairs,
            }
        policies[pop] = policy
    _, old = load_archive()
    prior = {r["name"]: r for r in old["larger"]}
    cross = []
    for r in groups["larger"]:
        if r["upper"] is None:
            continue
        original = prior[r["id"]]
        previous = (
            Q(original["U_NA"]) - Q(original["L_NA"])
            if original["U_NA"] is not None
            else None
        )
        cross.append(
            {
                "id": r["id"],
                "prior_interval_width": previous,
                "phase1_interval_width": Q(r["new_gap"]),
                "prior_lower": Q(original["L_NA"]),
                "prior_upper": original["U_NA"],
                "new_lower": r["lower"],
                "new_upper": r["upper"],
            }
        )
    logical = Counter(
        (r.get("ablation", {}).get("flexible_common_floor_at_pi")) for r in heldout
    )
    logic = {str(k): v for k, v in logical.items()}
    opts = data["optional-information"]
    external_data = data.get("external", [])
    sensitivity = [
        r["ablation"]["probability"]
        for r in heldout
        if "probability" in r.get("ablation", {})
    ]
    result = {
        "headline": {
            "historical_attempts": len(historical),
            "historical_strengthened": summaries["historical"][
                "capacity_strengthens_phase2"
            ],
            "historical_above_closeout_lower": summaries["historical"][
                "strengthens_retained_closeout_lower"
            ],
            "historical_policies": summaries["historical"]["upper"],
            "heldout_rows": len(heldout),
            "heldout_distinct_models": distinct,
            "heldout_structural_signatures": shapes,
            "heldout_stronger_than_simple": summaries["heldout"]["final_above_simple"],
            "heldout_strict_information": summaries["heldout"][
                "strict_information_lift"
            ],
        },
        "populations": summaries,
        "heldout_families": family,
        "policy_pairs": policies,
        "larger_closeout_comparison": cross,
        "larger_prior_margin": qs(
            r["prior_interval_width"]
            for r in cross
            if r["prior_interval_width"] is not None
        ),
        "larger_width_change": qs(
            r["prior_interval_width"] - r["phase1_interval_width"]
            for r in cross
            if r["prior_interval_width"] is not None
        ),
        "analytical": Counter(r["family"] for r in data["analytical"]),
        "optional": {
            "feasible": sum(r["S7"] == "SAT" for r in opts),
            "total": len(opts),
        },
        "external": {
            "status": Counter(r["reference"]["status"] for r in external_data),
            "overlay": Counter(r["overlay"]["status"] for r in external_data),
            "overlay_gap": qs(
                Q(r["overlay"]["upper"]) - Q(r["overlay"]["lower"])
                for r in external_data
                if "upper" in r["overlay"]
            ),
        },
        "symbolic": read(out / "audits/independent.json")["symbolic"]
        if (out / "audits/independent.json").exists()
        else {},
        "flexible_symbolic": logic,
        "probability": {
            "pairs": len(sensitivity),
            "reversal_changes_incumbent_value": sum(
                Q(x["mild"]["upper"]) != Q(x["reversed"]["upper"]) for x in sensitivity
            ),
            "absolute_change": qs(
                abs(Q(x["mild"]["upper"]) - Q(x["reversed"]["upper"]))
                for x in sensitivity
            ),
        },
        "stage_wall_seconds": {
            s: read(out / s / "results.json").get("wall_seconds") for s in data
        },
        "trace_grounded": {
            r["id"]: r["result"].get("verification", r["result"].get("status"))
            for r in data["workflows"]
        },
    }
    return result, data


def tables(out, summary, data):
    pops = summary["populations"]
    table_write(
        out,
        "original_coverage",
        (
            "Population",
            "Cases",
            "Valid lower",
            "Verified upper",
            "Exact Phase 2",
            "Exact closeout or reference",
            "New known",
            "Newly resolved",
        ),
        [
            (
                k,
                p["attempts"],
                p["lower"],
                p["upper"],
                p["statuses"].get("PREVIOUSLY_CERTIFIED_OPTIMUM", 0),
                p["statuses"].get("PREVIOUSLY_CERTIFIED_CLOSEOUT_OPTIMUM", 0),
                p["statuses"].get("NEW_CERTIFICATE_OF_PREVIOUSLY_KNOWN_OPTIMUM", 0),
                p["statuses"].get("NEWLY_RESOLVED_ORIGINAL_OPTIMUM", 0),
            )
            for k, p in pops.items()
            if k not in ("development", "heldout", "scaling", "tiny")
        ],
    )
    table_write(
        out,
        "lower_bound_comparison",
        (
            "Population",
            "N",
            "Above previous",
            "Above simple",
            "Combined above simple",
            "Strict resource lift",
        ),
        [
            (
                k,
                p["lower"],
                p["strengthened_previous"],
                p["final_above_simple"],
                p["combined_above_simple"],
                p["strict_information_lift"],
            )
            for k, p in pops.items()
        ],
    )
    table_write(
        out,
        "certificate_gaps",
        ("Population", "N", "Old median", "New median", "New Q90", "New maximum"),
        [
            (
                k,
                p["upper"],
                p["old_gap"].get("median"),
                p["new_gap"].get("median"),
                p["new_gap"].get("q90"),
                p["new_gap"].get("max"),
            )
            for k, p in pops.items()
        ],
    )
    table_write(
        out,
        "heldout_families",
        ("Family", "Cases", "Finite intervals", "Strict resource lift", "Exact CP"),
        [
            (
                k,
                p["attempts"],
                p["upper"],
                p["strict_information_lift"],
                p["reference"].get("EXACT_OPTIMAL", 0),
            )
            for k, p in summary["heldout_families"].items()
        ],
    )
    table_write(
        out,
        "causal_policy_comparison",
        ("Population", "Policy", "Verified", "Pairable", "Better", "Worse"),
        [
            (
                p,
                k,
                v["verified"],
                v["paired"],
                v["vs_protected_better"],
                v["vs_protected_worse"],
            )
            for p, a in summary["policy_pairs"].items()
            for k, v in a.items()
        ],
    )
    table_write(
        out,
        "exact_references",
        ("Population", "Status", "Count"),
        [
            (p, k, v)
            for p in ("tiny", "heldout", "historical")
            for k, v in pops[p]["reference"].items()
        ]
        + [
            ("PSPLIB original J30", k, v)
            for k, v in summary["external"]["status"].items()
        ],
    )
    table_write(
        out,
        "energy_dispositions",
        ("Population", "Ablation and result", "Count"),
        [
            (p, k, v)
            for p in ("tiny", "heldout", "scaling")
            for k, v in pops[p]["energy_query_dispositions"].items()
        ],
    )
    table_write(
        out,
        "optional_and_symbolic",
        ("Experiment", "Completion count"),
        list(summary["symbolic"].items())
        + [
            ("Test Cover schedulable", summary["optional"]["feasible"]),
            ("Test Cover total", summary["optional"]["total"]),
        ],
    )
    table_write(
        out,
        "computation_time",
        ("Stage", "Wall seconds"),
        [
            (k, f"{s:.3f}")
            for k, s in summary["stage_wall_seconds"].items()
            if s is not None
        ],
    )
    table_write(
        out,
        "larger_previous_intervals",
        (
            "Original ID",
            "Earlier width",
            "Phase 1 width",
            "Earlier L",
            "Earlier U",
            "New L",
            "New U",
        ),
        [tuple(r.values()) for r in summary["larger_closeout_comparison"]],
    )
    table_write(
        out,
        "psplib",
        (
            "Original",
            "Official optimum",
            "Independent status",
            "Overlay L",
            "Overlay U",
        ),
        [
            (
                r["id"],
                r["published_optimum"],
                r["reference"]["status"],
                r["overlay"].get("lower"),
                r["overlay"].get("upper"),
            )
            for r in data.get("external", ())
        ],
    )
    table_write(
        out,
        "negative_results",
        ("Claim or scope", "Disposition"),
        [
            ("Shared-resource normal form", "Unsafe as an original schedule"),
            (
                "Capacity-by-energy alone",
                "Necessary; finite feasible upper requires replay",
            ),
            ("General W/k completion", "False for demand-two jobs on capacity three"),
            (
                "Pairwise task conflict test",
                "False for three disjoint unit obligations under cap two",
            ),
            ("General finite-capacity exactness", "Unresolved"),
            ("Original upper unresolved", "pub-larger-009"),
            ("Production inference", "No new physical run or production claim"),
        ],
    )


def figures(out, summary, data):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    dest = out / "figures"
    dest.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "pdf.fonttype": 42,
            "savefig.dpi": 170,
        }
    )

    def chart(name, xs, ys, ylabel="Instances", *, color="#285785", horizontal=False):
        fig, ax = plt.subplots(figsize=(6.6, 3.6), layout="constrained")
        if horizontal:
            ax.barh(xs, ys, color=color)
            ax.set_xlabel(ylabel)
        else:
            ax.bar(xs, ys, color=color)
            ax.set_ylabel(ylabel)
        save(name, fig)

    def save(name, fig):
        for fmt in ("pdf", "png"):
            fig.savefig(
                dest / f"{name}.{fmt}",
                metadata={"Creator": "PARSEC-VL capacity artifact"},
            )
        plt.close(fig)

    def pairs(name, first, second, labels):
        fig, ax = plt.subplots(figsize=(4.6, 4.2), layout="constrained")
        xs, ys = list(map(float, first)), list(map(float, second))
        hi = max([*xs, *ys, 1])
        ax.plot([0, hi], [0, hi], "--", color="#7b8792", linewidth=1)
        ax.scatter(xs, ys, s=16, color="#145d77", alpha=0.63)
        ax.set(xlabel=labels[0], ylabel=labels[1])
        save(name, fig)

    h = [r for r in data["historical"] if r["upper"] is not None]
    f = [r for r in data["heldout"] if "lower" in r]
    pairs(
        "01_archived_lower_bounds",
        [Q(r["previous_normal"]) for r in h],
        [Q(r["lower"]) for r in h],
        ("Phase 2 normalized lower bound", "Capacity-aware lower bound"),
    )
    pairs(
        "02_archived_gap",
        [Q(r["old_gap"]) for r in h],
        [Q(r["new_gap"]) for r in h],
        ("Previous L with fixed verified U", "New certified absolute gap"),
    )
    hist = summary["populations"]
    labels = ("fresh", "retained-heldout", "larger")
    statuses = (
        "PREVIOUSLY_CERTIFIED_OPTIMUM",
        "PREVIOUSLY_CERTIFIED_CLOSEOUT_OPTIMUM",
        "NEW_CERTIFICATE_OF_PREVIOUSLY_KNOWN_OPTIMUM",
        "NEWLY_RESOLVED_ORIGINAL_OPTIMUM",
    )
    fig, ax = plt.subplots(figsize=(6.6, 3.6), layout="constrained")
    low = [0] * len(labels)
    for s, name, c in zip(
        statuses,
        (
            "Phase 2",
            "Closeout or exact reference",
            "New certificate of known optimum",
            "Previously unresolved optimum",
        ),
        ("#245582", "#8c9ab5", "#549488", "#cc7a33"),
    ):
        n = [hist[k]["statuses"].get(s, 0) for k in labels]
        ax.bar(labels, n, bottom=low, label=name, color=c)
        low = [a + b for a, b in zip(low, n)]
    ax.set_ylabel("Original exact intervals")
    ax.legend(frameon=False, fontsize=8)
    save("03_exact_coverage", fig)
    fig, ax = plt.subplots(figsize=(6.4, 3.2), layout="constrained")
    values = sorted(float(Q(r["new_gap"])) for r in h if r["population"] == "larger")
    ax.step(
        values,
        [(i + 1) / len(values) for i in range(len(values))],
        where="post",
        color="#245582",
    )
    ax.set(
        xlabel=f"Absolute certified gap ({len(values)} larger instances)",
        ylabel="Cumulative proportion",
    )
    save("04_larger_gap_distribution", fig)

    witness = rows(out, "smoke")[-1]["cut"]
    a, b = (float(Q(x)) for x in witness["interval"])
    fig, ax = plt.subplots(figsize=(6.4, 3.3), layout="constrained")
    ax.axvspan(a, b, color="#f4caa5", alpha=0.75, label="Certified interval")
    for i, (_, e, q, p, _) in enumerate(witness["jobs"]):
        e, q, p = (float(Q(x)) for x in (e, q, p))
        ax.plot([e, q + p], [i, i], color="#95a9bd", linewidth=7, solid_capstyle="butt")
        if q < e + p:
            ax.plot(
                [q, e + p], [i, i], color="#145d77", linewidth=7, solid_capstyle="butt"
            )
    ax.set(
        yticks=[0, 1, 2],
        yticklabels=["Probe", "Branch A", "Branch B"],
        xlabel="Original physical time",
    )
    ax.legend(frameon=False, loc="lower right")
    save("05_shared_compulsory_witness", fig)
    pairs(
        "06_ordinary_and_information",
        [Q(r["bounds"]["simple"]) for r in f],
        [Q(r["lower"]) for r in f],
        ("Strongest simple normalized/PI bound", "Capacity-aware bound"),
    )
    energy = hist["heldout"]["energy_query_dispositions"]
    chart(
        "07_required_work_ablation",
        ["Mandatory only", "Forced purchases", "Timed windows"],
        [
            energy.get(x + " / COMPULSORY_INTERVAL_INFEASIBLE", 0)
            for x in ("mandatory", "acquisition", "temporal")
        ],
        "Verified interval violations",
    )
    p = summary["policy_pairs"]["historical"]
    chart(
        "08_original_causal_policies",
        list(p),
        [v["verified"] for v in p.values()],
        "Verified original upper bounds",
        horizontal=True,
    )
    scale = [r for r in data["scaling"] if "seconds" in r]
    fig, ax = plt.subplots(figsize=(6.4, 3.5), layout="constrained")
    ax.scatter(
        [r["worlds"] * r["operations"] for r in scale],
        [r["seconds"] for r in scale],
        s=24,
        color="#145d77",
    )
    ax.set(
        xlabel="Worlds × operation identities",
        ylabel="Per-case elapsed seconds",
        xscale="log",
        yscale="log",
    )
    save("09_scaling", fig)
    s = summary["optional"]
    chart(
        "10_test_cover_validation",
        ["Schedulable", "Infeasible"],
        [s["feasible"], s["total"] - s["feasible"]],
    )
    conflict = rows(out, "smoke")[2]
    chart(
        "11_higher_order_conflict",
        ["Pair union", "Triple union", "After one test"],
        [
            len(conflict["conflicts"][0]) - 1,
            len(conflict["conflicts"][0]),
            max(map(len, conflict["partition"]["blocks"])),
        ],
        "Unit obligations",
    )
    plans = [
        b
        for r in data["tiny"]
        if (r.get("restricted_list") or {}).get("status") == "PROVED_RESTRICTED_SCOPE"
        for b in r["restricted_list"]["bounds"]
    ]
    if plans:
        pairs(
            "12_restricted_completion",
            [Q(x["planned"]) for x in plans],
            [Q(x["cap_bound"]) for x in plans],
            ("Planned evidence time", "Proved finite-capacity bound"),
        )
    ex = data.get("external", ())
    if ex:
        pairs(
            "13_psplib_overlay",
            [Q(r["overlay"]["lower"]) for r in ex if "lower" in r["overlay"]],
            [Q(r["overlay"]["upper"]) for r in ex if "upper" in r["overlay"]],
            ("Overlay robust lower", "Overlay verified robust upper"),
        )
    chart(
        "14_symbolic_coverage",
        list(summary["symbolic"]),
        list(summary["symbolic"].values()),
        "Completed queries",
    )


def publish(out, action):
    summary, data = stats(out)
    write(out / "NUMBERS_FREEZE.json", wire_json(summary))
    if action in ("report", "tables"):
        tables(out, summary, data)
    if action in ("report", "figures"):
        figures(out, summary, data)
    print("Published", action, summary["headline"], flush=True)
    return summary


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("report", "tables", "figures"))
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    publish(a.out, a.action)
