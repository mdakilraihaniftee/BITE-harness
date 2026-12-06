"""Render the numbered Phase 2 tables and vector figures from retained data."""

import csv
import json
from collections import Counter, defaultdict
from fractions import Fraction as Q
from statistics import median

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from openvlharness.parsec_vl.research.normalform_study import read, write

PALETTE = ("#174969", "#1F8271", "#B95837", "#626981")


def number(x):
    return float(Q(x)) if x is not None else float("nan")


def compact(x):
    if isinstance(x, (dict, list, tuple)):
        return json.dumps(x, separators=(",", ":"), ensure_ascii=False)
    if x is None:
        return ""
    return str(x)


def table(path, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    write(path.with_suffix(".json"), rows)
    with path.with_suffix(".csv").open("w", newline="") as file:
        w = csv.DictWriter(file, fields)
        w.writeheader()
        w.writerows({k: compact(v) for k, v in r.items()} for r in rows)

    def latex(x):
        return "".join(
            {
                "\\": r"\textbackslash{}",
                "&": r"\&",
                "%": r"\%",
                "_": r"\_",
                "#": r"\#",
                "{": r"\{",
                "}": r"\}",
                "$": r"\$",
                "^": r"\^{}",
                "~": r"\~{}",
            }.get(c, c)
            for c in compact(x)
        )

    # Keep the publication fragments narrow. Full exact values remain in CSV and JSON.
    columns = fields[:5]
    with path.with_suffix(".tex").open("w") as file:
        file.write("\\begin{tabular}{" + "l" * len(columns) + "}\n\\toprule\n")
        file.write(" & ".join(map(latex, columns)) + " \\\\\n\\midrule\n")
        for row in rows:
            file.write(
                " & ".join(latex(compact(row.get(k))[:110]) for k in columns)
                + " \\\\\n"
            )
        file.write("\\bottomrule\n\\end{tabular}\n")


def bars(ax, labels, values, unit, *, horizontal=False):
    indices = range(len(values))
    if horizontal:
        ax.barh(indices, values, color=[PALETTE[i % len(PALETTE)] for i in indices])
        ax.set_yticks(list(indices), labels)
        ax.invert_yaxis()
        ax.set_xlabel(unit)
    else:
        ax.bar(indices, values, color=[PALETTE[i % len(PALETTE)] for i in indices])
        ax.set_xticks(list(indices), labels, rotation=20, ha="right")
        ax.set_ylabel(unit)


def schedule(ax, rows):
    for y, (label, start, end, kind) in enumerate(rows):
        ax.broken_barh(
            [(start, end - start)], (y - 0.29, 0.58), facecolor=PALETTE[kind]
        )
    ax.set_yticks(range(len(rows)), [x[0] for x in rows])
    ax.invert_yaxis()
    ax.set_xlabel("Time")


def render(out):
    tables, figures = out / "tables", out / "figures"
    tables.mkdir(exist_ok=True)
    figures.mkdir(exist_ok=True)
    stages = {p.parent.name: read(p)["rows"] for p in out.glob("*/results.json")}
    audit = read(out / "independent_audit.json")
    hist = stages["historical"]
    fresh = stages["fresh_benchmarks"]
    benchmark_rows = read(out / "generation_manifest.json")["fresh_benchmarks"]
    w = {r["id"]: r for r in stages["witnesses"]}
    b = {r["id"]: r for r in stages["timing"]}
    old = stages["capacity_repair"]
    prior = [
        {"work": name, "related_result": result}
        for name, result in (
            ("Möhring et al.", "Time-indexed closure and min cut"),
            ("Hunsberger and Posenato", "Causal conditional temporal network"),
            ("Radivojević and Brewer", "Symbolic control-dependent speculation"),
            ("Blackwell", "Comparison of experiments"),
            ("Vayanos et al.", "Decision-dependent information"),
            ("Chance-constrained makespan", "Chance scheduling complexity"),
        )
    ]
    sets = [
        ("assumptions", read(out / "ASSUMPTIONS.json")),
        ("theorems", read(out / "THEOREM_REGISTER.json")),
        (
            "witnesses",
            [
                {
                    "id": r["id"],
                    "status": r["status"],
                    "objective": r.get("result", {}).get("objective"),
                }
                for r in w.values()
            ],
        ),
        (
            "boundaries",
            [
                {"id": r["id"], **{k: v for k, v in r.items() if k != "id"}}
                for r in b.values()
            ],
        ),
        (
            "flexible_normalization",
            [
                {
                    "id": r["id"],
                    "flexible": r["independent_flexible"]["status"],
                    "fixed": r["strategy_fixed"]["status"],
                    "delayed": r["strategy_delayed"]["status"],
                    "dominated": r["dominated"] is not None,
                }
                for r in stages["normalization"]
            ],
        ),
        (
            "timing_information",
            read(out / "information/historical_timing.json")["rows"],
        ),
        (
            "event_contracts",
            [
                {"contract": "TIMED", "expected": 11, "robust": 11},
                {"contract": "INFORMATION_EVENT", "expected": 11, "robust": 11},
                {
                    "contract": "LOCAL_COMPLETION_EVENT",
                    "expected": "23/2",
                    "robust": 12,
                },
            ],
        ),
        (
            "deadlines",
            [
                {
                    "id": r["id"],
                    "query": r["query"],
                    "status": r["status"],
                    "reference": r["exhaustive"]["status"],
                }
                for r in stages["deadline_audit"]
            ],
        ),
        (
            "bottleneck",
            [
                {
                    "id": r["id"],
                    "alpha": r["alpha"],
                    "robust": r["arms"]["robust"]["result"].get("objective"),
                    "affine_charge": r["arms"]["affine_charge"]["result"].get(
                        "objective"
                    ),
                    "lex": r["arms"]["lex"]["result"].get("objective"),
                }
                for r in fresh
                if "arms" in r
            ],
        ),
        (
            "frontiers",
            [
                {
                    "id": r["id"],
                    "alpha": r["alpha"],
                    "arm": r["arm"],
                    "certificate": r["certificate"],
                    "breakpoints": len(r["breakpoints"]),
                }
                for r in stages["frontier"]
            ],
        ),
        (
            "chance",
            [
                {
                    "id": r["id"],
                    "clique": r["clique_exists"],
                    "target": r["target"],
                    "physical": r["cp_sat"]["objective"],
                }
                for r in stages["hardness"]
            ],
        ),
        (
            "positive_weight",
            [
                {
                    "id": r["id"],
                    "alpha": r["alpha"],
                    "weight": r["penalty"],
                    "strict_affine_loss": r["strict_affine_loss"],
                    "binding": r["binding_at_floor"],
                    "changes_optimizer": r["charge_sensitive"],
                }
                for r in fresh
                if "arms" in r
            ],
        ),
        ("diversity", [x["factors"] for x in benchmark_rows]),
        ("information_value", stages["information"]),
        (
            "critical_budgets",
            [{"id": x["id"], **x["budget"]} for x in b.values() if "budget" in x],
        ),
        (
            "translation",
            [
                {
                    "id": r["id"],
                    "population": r["population"],
                    "worlds": r["worlds"],
                    "conditions": r["checks"],
                    "reasons": r["reasons"],
                    "bound": r["normalized_lower"],
                }
                for r in hist
            ],
        ),
        (
            "original_certificates",
            [
                {
                    "id": r["id"],
                    "population": r["population"],
                    "objective": r["normalized_lower"],
                    "replay": r["replay"]["event_reference_status"],
                }
                for r in hist
                if "replay" in r
            ],
        ),
        (
            "repairs",
            [
                {
                    "id": r["id"],
                    "group": r["group"],
                    "restricted": r["arms"]["restricted"]["status"],
                    "full": r["arms"]["full"]["status"],
                }
                for r in old
            ],
        ),
        (
            "scaling",
            [
                {
                    "id": r["id"],
                    "worlds": r["factors"]["worlds"],
                    "trial": r["repetition"],
                    "method": k,
                    "status": v["status"],
                    "seconds": v["wall_s"],
                }
                for r in stages["scaling"]
                for k, v in r["arms"].items()
            ],
        ),
        (
            "reference_limits",
            [
                {"study": name, "kind": k, "count": v}
                for name in ("normalization_flexible", "dynamic")
                for k, v in audit[name].items()
            ],
        ),
        ("literature", prior),
        (
            "negative_findings",
            [
                {"id": r["id"], "limitation": r.get("proof", r.get("scope", r["id"]))}
                for r in b.values()
                if r["id"].startswith(
                    (
                        "hidden",
                        "capacity",
                        "optional",
                        "start-dependent",
                        "guard-disabled",
                    )
                )
            ],
        ),
        ("claim_mapping", read(out / "CLAIMS.json")),
    ]
    for i, (name, rows) in enumerate(sets, 1):
        table(tables / f"{i:02d}_{name}", rows)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.figsize": (6.5, 3.4),
            "svg.fonttype": "none",
        }
    )
    figures_written = 0

    def save(fig, name):
        nonlocal figures_written
        figures_written += 1
        fig.tight_layout()
        for extension in ("pdf", "svg"):
            metadata = (
                {"CreationDate": None, "ModDate": None, "Creator": "Phase 2 evidence"}
                if extension == "pdf"
                else {"Date": None}
            )
            fig.savefig(
                figures / f"{figures_written:02d}_{name}.{extension}",
                bbox_inches="tight",
                metadata=metadata,
            )
        plt.close(fig)

    fig, ax = plt.subplots()
    schedule(
        ax,
        (
            ("Virtual probe", 2, 3, 3),
            ("Virtual required", 2, 12, 3),
            ("Earliest physical probe", 0, 1, 0),
            ("Latest feasible required", 2, 12, 1),
        ),
    )
    ax.axvline(1, ls="--", color=PALETTE[2], label="Physical separation")
    ax.legend(frameon=False, loc="lower right")
    save(fig, "observe_early_commit_late")

    fig, ax = plt.subplots()
    schedule(
        ax,
        (
            ("Observation 1", 0, 1, 0),
            ("Dependent observation", 1, 2, 0),
            ("Residual prerequisite", 0, 3, 1),
            ("Residual evidence", 3, 6, 1),
        ),
    )
    ax.axvline(2, ls="--", color=PALETTE[2])
    save(fig, "backbone_reduction")

    fig, ax = plt.subplots()
    schedule(
        ax, (("Early physical trace", 0, 1, 0), ("Delayed virtual trace", 2, 3, 3))
    )
    ax.annotate(
        "Same one-tick elapsed observation",
        xy=(1, 0),
        xytext=(2.2, 0.35),
        arrowprops={"arrowstyle": "->"},
    )
    save(fig, "virtual_history")

    fig, ax = plt.subplots()
    schedule(ax, (("Short world's probe", 0, 1, 0), ("Long world's probe", 0, 2, 1)))
    ax.axvline(
        1, ls="--", color=PALETTE[2], label="Completion or survival separates worlds"
    )
    ax.legend(frameon=False)
    save(fig, "survival_timing")

    fig, ax = plt.subplots()
    schedule(
        ax,
        (
            ("Timed long-world tail", 1, 11, 0),
            ("Information-event tail", 1, 11, 1),
            ("Strict local-event tail", 2, 12, 2),
        ),
    )
    save(fig, "event_counterexample")

    fig, ax = plt.subplots()
    ax.hlines(0, 0, 2, color=PALETTE[0])
    ax.scatter([0, 1, 2], [0, 0, 0], c=PALETTE[:3])
    for x, label in (
        (0, "Tail latest start"),
        (1, "Separation"),
        (2, "Required deadline"),
    ):
        ax.annotate(
            label, (x, 0), xytext=(0, 20), textcoords="offset points", ha="center"
        )
    ax.set_ylim(-0.1, 0.2)
    ax.set_yticks([])
    ax.set_xlabel("Illustrative deadline coordinates")
    save(fig, "separation_tail")

    points = w["survival"]["bottleneck"]["frontier"]
    fig, ax = plt.subplots()
    ax.step(
        [number(r["scalar"]) for r in points] + [12],
        [number(r["charge"]) for r in points] + [2],
        where="post",
        color=PALETTE[0],
    )
    ax.set(xlabel="Deadline", ylabel="Minimum expected expenditure")
    save(fig, "scalar_sweep")

    points = max(stages["frontier"], key=lambda r: len(r["breakpoints"]))["breakpoints"]
    fig, ax = plt.subplots()
    for i in range(len(points[0]["minimum_total_budget"])):
        ax.step(
            [number(r["scalar"]) for r in points],
            [number(r["minimum_total_budget"][i]) for r in points],
            where="post",
            color=PALETTE[i % 4],
            label=f"Budget coordinate {i + 1}",
        )
    ax.set(xlabel="Scalar deadline", ylabel="Minimum sufficient budget")
    ax.legend(frameon=False)
    save(fig, "minimum_budget_frontier")

    fig, ax = plt.subplots()
    labels = (
        "Common or affine maximum",
        "Maximum + expected cost",
        "Lexicographic maximum",
        "Chance deadline",
        "Expected value",
    )
    descriptions = (
        "Exact polynomial sweep",
        "Exact polynomial sweep",
        "Exact polynomial sweep",
        "Strongly NP-complete decision",
        "Inherited hardness",
    )
    for y, (a, c) in enumerate(zip(labels, descriptions)):
        ax.text(0.01, y, a, va="center")
        ax.text(0.56, y, c, va="center", color=PALETTE[0 if y < 3 else 2])
    ax.set(ylim=(4.5, -0.5))
    ax.axis("off")
    save(fig, "complexity_map")

    fig, ax = plt.subplots()
    xy = ((0, 0), (1, 0), (0.5, 0.8))
    for i, (x, y) in enumerate(xy):
        ax.text(
            x,
            y,
            f"v{i + 1}",
            ha="center",
            va="center",
            bbox={"boxstyle": "circle", "facecolor": "white", "edgecolor": PALETTE[0]},
        )
        j = (i + 1) % 3
        ax.plot((x, xy[j][0]), (y, xy[j][1]), color=PALETTE[0], zorder=-1)
    ax.text(1.4, 0.8, "Edge world requires both endpoints", color=PALETTE[0])
    ax.text(1.4, 0.45, "Dummy world reserves two charges", color=PALETTE[2])
    ax.text(1.4, 0.1, "Early vertex purchases imply a clique", color=PALETTE[1])
    ax.set(xlim=(-0.15, 3.1), ylim=(-0.15, 1))
    ax.axis("off")
    save(fig, "chance_clique")

    fig, ax = plt.subplots()
    crit = b["strict-critical-caps"]["budget"]["critical"]
    bars(ax, list(crit), [v[0] for v in crit.values()], "Minimum cap")
    save(fig, "critical_budgets")

    fig, ax = plt.subplots()
    counts = [
        len(hist),
        sum(r["lower_bound_valid"] for r in hist),
        audit["historical"]["direct_or_repaired"],
    ]
    bars(
        ax,
        ("Inspected", "Verified lower bound", "Original exact certificate"),
        counts,
        "Historical instances",
        horizontal=True,
    )
    save(fig, "historical_pipeline")

    fig, ax = plt.subplots()
    paired = [r for r in hist if r["population"] == "heldout" and r["archived_optimum"]]
    gaps = [
        number(r["archived_optimum"]) - number(r["normalized_lower"]) for r in paired
    ]
    ax.hist(gaps, bins=18, color=PALETTE[0])
    ax.set(xlabel="Archived adopted value minus normalized lower bound", ylabel="Cases")
    save(fig, "historical_bound_gaps")

    fig, ax = plt.subplots()
    fam = Counter(x["factors"]["family"] for x in benchmark_rows)
    bars(
        ax,
        [k.replace("_", " ") for k in fam],
        list(fam.values()),
        "Independent base graphs",
        horizontal=True,
    )
    save(fig, "fresh_coverage")

    fig, ax = plt.subplots()
    arms = defaultdict(list)
    for row in stages["scaling"]:
        for arm, value in row["arms"].items():
            if value["status"] == "OPTIMAL":
                key = row["factors"]["worlds"]
                arms[arm].append((key, value["wall_s"]))
                if value.get("verification_s", 0):
                    arms["frontier verification"].append((key, value["verification_s"]))
    for i, (arm, timings) in enumerate(arms.items()):
        m = sorted({k for k, _ in timings})
        ax.plot(
            m,
            [median(t for k, t in timings if k == x) for x in m],
            marker="o",
            label=arm,
            color=PALETTE[i % 4],
            ls="--" if i >= 4 else "-",
        )
    ax.set(
        xscale="log",
        yscale="log",
        xlabel="Worlds",
        ylabel="Median wall seconds on completed cases",
    )
    ax.legend(frameon=False, fontsize=7)
    save(fig, "scaling")

    fig, ax = plt.subplots()
    bars(
        ax,
        ("Equal-bound recovered", "Strict-gap controls rejected"),
        (
            audit["repair"]["full"]["FOUND_CERTIFIED_ORIGINAL_OPTIMUM"],
            audit["repair"]["full"]["NO_ORIGINAL_MATCH"],
        ),
        "Original cases",
        horizontal=True,
    )
    save(fig, "capacity_repair")
    print(
        f"Rendered {len(sets)} tables and {figures_written} vector exhibits", flush=True
    )
