"""Regenerate compact Phase 3 figures and machine-readable exhibits."""

from collections import defaultdict
from statistics import median

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from normalform_exhibits import PALETTE, bars, schedule, table
from tree_audit import rows

from openvlharness.parsec_vl.research.progressive_study import read


def render(out):
    audit = read(out / "independent_audit.json")
    folder = out / "figures"
    folder.mkdir(exist_ok=True)
    table_dir = out / "tables"
    table_dir.mkdir(exist_ok=True)
    scales = rows(out, "scaling")
    pre = rows(out, "legacy_regression")
    cases = rows(out, "fresh_benchmarks")
    mem = rows(out, "memory")
    graph = rows(out, "closure_compression")
    history = rows(out, "historical_certification")
    events = rows(out, "certificate_repair")
    tables = [
        ("legacy", pre),
        (
            "fresh",
            [
                {
                    key: r[key]
                    for key in (
                        "id",
                        "family",
                        "depth",
                        "nodes",
                        "terminal_width",
                        "max_degree",
                        "incidences",
                        "public",
                    )
                }
                for r in cases
            ],
        ),
        ("physical_refs", rows(out, "physical_reference")),
        (
            "frontiers",
            [
                {
                    k: r[k]
                    for k in (
                        "id",
                        "alpha",
                        "mode",
                        "status",
                        "objective",
                        "groups",
                        "removals",
                    )
                }
                for r in rows(out, "frontiers")
            ],
        ),
        ("scalar_replication", rows(out, "scalar_diagnostics")),
        ("mutations", events),
        (
            "legal_illegal",
            [
                {k: r[k] for k in ("trial", "id", "mode", "tree", "pairwise")}
                for r in rows(out, "certificate_falsification")
            ],
        ),
        (
            "historical",
            [
                {
                    k: r.get(k)
                    for k in (
                        "id",
                        "population",
                        "disposition",
                        "lower",
                        "permitted_negative",
                    )
                }
                for r in history
            ],
        ),
        (
            "closure",
            [
                {
                    "id": r["id"],
                    "legacy_arcs": r["legacy_arcs"],
                    "tree_arcs": r["tree"]["arcs"],
                    "paid_match": r["paid_match"],
                }
                for r in graph
            ],
        ),
        (
            "scaling",
            [
                {
                    "worlds": r["worlds"],
                    "id": r["id"],
                    "family": r["family"],
                    "rep": r["iteration"],
                    "tree": r["common"]["tree_sweep_s"],
                    "verify": r["common"]["verification_s"],
                    "paired": r["common"].get("pairwise_frontier_s"),
                }
                for r in scales
            ],
        ),
        ("memory", mem),
        ("audit", [{k: v} for k, v in audit.items() if k != "ratios"]),
    ]
    for i, (name, records) in enumerate(tables, 1):
        table(table_dir / f"{i:02d}_{name}", records)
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
    figs = 0

    def save(fig, name):
        nonlocal figs
        figs += 1
        fig.tight_layout()
        fig.savefig(
            folder / f"{figs:02d}_{name}.pdf",
            bbox_inches="tight",
            metadata={"CreationDate": None, "ModDate": None},
        )
        fig.savefig(
            folder / f"{figs:02d}_{name}.svg",
            bbox_inches="tight",
            metadata={"Date": None},
        )
        plt.close(fig)

    def schema(name, lines):
        fig, ax = plt.subplots(figsize=(6.5, 2.3))
        ax.axis("off")
        for k, (label, description) in enumerate(lines):
            ax.text(0.02, 0.88 - k * 0.22, label, color=PALETTE[k % 4], weight="bold")
            ax.text(0.34, 0.88 - k * 0.22, description)
        save(fig, name)

    fig, ax = plt.subplots()
    schedule(
        ax,
        (
            ("Mandatory probe", 0, 1, 0),
            ("Selected evidence", 1, 11, 1),
            ("Delayed probe", 2, 3, 3),
            ("Delayed evidence", 3, 13, 2),
        ),
    )
    save(fig, "normal_form")
    schema(
        "information_tree",
        (
            ("Root splits at 1", "Probe completion vs. survival"),
            ("Fast terminal", "Fast alternative is required"),
            ("Slow terminal", "Slow alternative is required"),
            ("Separation", "The split date is the least common ancestor date"),
        ),
    )
    schema(
        "greatest_forcing",
        (
            (
                "Deadline minus tail",
                "One exact start upper bound per mandatory incidence",
            ),
            ("Active subtree", "Dispatch at a split sees the children"),
            ("Propagate minima", "Emit one latest start for every world and job"),
        ),
    )
    schema(
        "physical_floor",
        (
            ("Leaf maximum", "Maximum physical release in a terminal block"),
            ("Sibling region", "Clip its largest release at the parent split"),
            ("Floor", "Largest release contribution plus the required tail"),
        ),
    )
    schema(
        "thresholds",
        (
            ("Common slope", "Maximum shifted tail per sibling region"),
            ("Heterogeneous slopes", "Maximum of exact lines on a sibling range"),
            ("Equal dates", "Remove the entire group before checking budget"),
        ),
    )
    schema(
        "nonanticipativity",
        (
            (
                "Before a split",
                "A finite start before the split fixes every start in that block",
            ),
            ("At the split", "Children may dispatch different operations"),
            ("Terminal block", "All starts must agree, including nonexecution"),
        ),
    )
    schema(
        "certificate",
        (
            ("Bind", "Original input, exact scope, actual observation batches"),
            (
                "Prove",
                "Physical tails, release and forcing recurrences, complete removals",
            ),
            (
                "Account and replay",
                "Expenditure and objective at every group, one selected replay",
            ),
        ),
    )
    schema(
        "complexity",
        (
            ("Polynomial", "Prescribed deadlines and common or affine bottlenecks"),
            ("Max closure", "Loose expected objective"),
            ("Strong hardness", "Binding expected objective and chance decision"),
        ),
    )
    fig, ax = plt.subplots()
    bars(ax, ("Expected", "Robust"), (3, 2), "Critical shared cap")
    save(fig, "critical_budgets")
    fig, ax = plt.subplots()
    for key, label, color in (
        ("tree_sweep_s", "Tree sweep", PALETTE[0]),
        ("pairwise_frontier_s", "Pairwise frontier", PALETTE[2]),
    ):
        by = defaultdict(list)
        for x in scales:
            if key in x["common"]:
                by[x["worlds"]].append(x["common"][key])
        ax.plot(
            sorted(by),
            [median(by[w]) for w in sorted(by)],
            marker="o",
            label=label,
            color=color,
        )
    ax.set(xscale="log", yscale="log", xlabel="Worlds", ylabel="Median wall seconds")
    ax.legend(frameon=False)
    save(fig, "matched_scaling")
    fig, ax = plt.subplots()
    for j, (family, points) in enumerate(
        sorted(
            {
                f: [r for r in audit["ratios"] if r["family"] == f]
                for f in {r["family"] for r in audit["ratios"]}
            }.items()
        )
    ):
        ax.scatter(
            [r["worlds"] for r in points],
            [r["ratio"] for r in points],
            label=family,
            color=PALETTE[j % 4],
            s=14,
        )
    ax.axhline(1, color="#777777", ls="--")
    ax.set(
        xscale="log",
        yscale="log",
        xlabel="Worlds",
        ylabel="Pairwise / tree elapsed time",
    )
    ax.legend(frameon=False)
    save(fig, "crossover")
    fig, ax = plt.subplots()
    for j, key in enumerate(("tree", "pairwise")):
        ax.scatter(
            [r["worlds"] for r in mem],
            [r["methods"][key]["peak_python_bytes"] / 2**20 for r in mem],
            label=key,
            color=PALETTE[j],
        )
    ax.set(xlabel="Worlds", ylabel="Tracked peak Python MiB")
    ax.legend(frameon=False)
    save(fig, "memory")
    biggest = max(scales, key=lambda x: (x["worlds"], x["jobs"]))
    fig, ax = plt.subplots()
    biggest_case = biggest["common"]
    bars(
        ax,
        ("Normalize", "Floors", "Sweep", "Issue", "Verify"),
        (
            biggest["tree_normalization_s"],
            biggest["tree_floors_s"],
            biggest_case["tree_sweep_s"],
            biggest_case["proof_construction_s"],
            biggest_case["verification_s"],
        ),
        "Wall seconds",
        horizontal=True,
    )
    save(fig, "verified_breakdown")
    fig, ax = plt.subplots()
    ax.scatter(
        [x["legacy_arcs"] for x in graph],
        [x["tree"]["arcs"] for x in graph],
        color=PALETTE[0],
    )
    limit = max(max(x["legacy_arcs"], x["tree"]["arcs"]) for x in graph)
    ax.plot((0, limit), (0, limit), ls="--", color=PALETTE[3])
    ax.set(xlabel="Legacy compact closure arcs", ylabel="Subtree closure arcs")
    save(fig, "closure_graph")
    fig, ax = plt.subplots()
    bars(
        ax,
        ("Direct and repaired", "Lower bound only"),
        (106, len(history) - 106),
        "Original cases",
    )
    save(fig, "historical_certification")
    fig, ax = plt.subplots()
    families = list(audit["families"])
    bars(
        ax,
        [k.replace("_", " ") for k in families],
        [audit["families"][k] for k in families],
        "Independent bases",
        horizontal=True,
    )
    save(fig, "adversarial_families")
    print(f"Rendered {len(tables)} tables and {figs} vector exhibits", flush=True)
