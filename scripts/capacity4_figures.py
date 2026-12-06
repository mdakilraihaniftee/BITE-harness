"""Phase 4 publication figure (Figure 1, the W01 running example) and publication tables.

    python scripts/capacity4_figures.py --out RUN

Figure values are computed live (scripts/capacity3_demo.py steps 4-5 on the current source) and from
RUN/lambda/results.json (exact reference optima).  Writes RUN/figures/w01_figure.{pdf,png,svg} and
RUN/figures/w01_figure_data.json (the plotted numbers, for the table view and the audit).
Tables: RUN/tables/publication_table{1,2,3}.md from FINAL_NUMBERS_FREEZE.json.
"""

import argparse
import contextlib
import io
import json
import sys
import tempfile
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
S1, S2 = "#257de0", "#f47230"  # categorical slots 1-2 (validated reference palette): capacity-free, capacity-conditioned


def live_values():
    import capacity3_demo as D3

    with tempfile.TemporaryDirectory(prefix="capacity4-fig-") as tmp, contextlib.redirect_stdout(io.StringIO()):
        st = {x["step"]: x for x in D3.demo(Path(tmp))}
    r4 = st[4]["result"]
    sep_n = Q(str(r4["normalized_earliest_separation_A_B"][0]))
    sep_c = Q(str(r4["conditioned_physical_separation_A_B"][0]))
    paid_a = len(r4["present_identities_level_A"][1])
    paid_e = len(r4["present_identities_level_E"][1])
    return {"separation": {"capacity_free": str(sep_n), "capacity_conditioned": str(sep_c)},
            "paid_identities_world_B": {"capacity_free": paid_a, "capacity_conditioned": paid_e}}


def figure(out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    vals = live_values()
    lam = json.loads((out / "lambda/results.json").read_text())["rows"]
    pts = sorted((Q(str(r["lambda"])), Q(str(r["expected_optimum"]))) for r in lam if r.get("status") == "EVALUATED")
    vals["frontier_reference"] = [[str(a), str(b)] for a, b in pts]
    vals["closed_form"] = "OPT(lambda) = min{11/3 + 3 lambda, 4 + 7/3 lambda}; transition lambda = 1/2"
    vals["frontier_agrees"] = all(b == min(Q(11, 3) + 3 * a, 4 + Q(7, 3) * a) for a, b in pts)
    plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.edgecolor": INK2,
                         "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "pdf.fonttype": 42,
                         "svg.fonttype": "none"})
    fig, ax = plt.subplots(1, 3, figsize=(7.0, 2.1), gridspec_kw={"width_ratios": [1, 1, 1.6]})
    labels = ["capacity-free\n(normalized)", "capacity-\nconditioned"]
    for a, key, title, unit in ((ax[0], "separation", "(a) earliest A/B separation", "time"),
                                (ax[1], "paid_identities_world_B", "(b) identities paid in world B", "count")):
        v = [float(Q(str(vals[key]["capacity_free"]))), float(Q(str(vals[key]["capacity_conditioned"])))]
        bars = a.bar([0, 1], v, width=0.55, color=[S1, S2], linewidth=0)
        for b, x in zip(bars, v):
            a.text(b.get_x() + b.get_width() / 2, x + 0.08, f"{x:g}", ha="center", va="bottom", color=INK, fontsize=8)
        a.set_xticks([0, 1], labels, fontsize=7)
        a.set_title(title, fontsize=8, color=INK, loc="left")
        a.set_ylabel(unit, fontsize=7)
        a.set_ylim(0, max(v) * 1.3)
        a.yaxis.grid(True, color=GRID, linewidth=0.6)
        a.set_axisbelow(True)
        for sp in ("top", "right"):
            a.spines[sp].set_visible(False)
    a = ax[2]
    xs = [i / 100 for i in range(0, 401)]
    early = [11 / 3 + 3 * x for x in xs]
    wait = [4 + 7 / 3 * x for x in xs]
    a.plot(xs, early, color=INK2, linewidth=1, linestyle=(0, (4, 2)))
    a.plot(xs, wait, color=INK2, linewidth=1, linestyle=(0, (1, 1.5)))
    a.plot(xs, [min(e, w) for e, w in zip(early, wait)], color=INK, linewidth=2)
    a.scatter([float(p) for p, _ in pts], [float(v) for _, v in pts], s=20, color="white", edgecolor=INK,
              linewidth=1.1, zorder=3, label="exact reference optimum")
    a.axvline(0.5, color=INK2, linewidth=0.8, linestyle=":")
    a.text(0.53, 4.0, "λ = 1/2", color=INK2, fontsize=7)
    a.text(2.6, 11 / 3 + 3 * 2.6 + 1.2, "launch early: 11/3 + 3λ", color=INK2, fontsize=7, ha="right")
    a.text(2.6, 4 + 7 / 3 * 2.6 - 1.6, "wait: 4 + 7λ/3", color=INK, fontsize=7, ha="left")
    a.set_title("(c) OPT(λ), expected time + λ·charge", fontsize=8, color=INK, loc="left")
    a.set_xlabel("λ (charge weight)", fontsize=7)
    a.set_xlim(0, 4.1)
    a.yaxis.grid(True, color=GRID, linewidth=0.6)
    a.set_axisbelow(True)
    a.legend(frameon=False, fontsize=7, loc="lower right")
    for sp in ("top", "right"):
        a.spines[sp].set_visible(False)
    fig.tight_layout(pad=0.4, w_pad=1.0)
    (out / "figures").mkdir(exist_ok=True)
    for ext in ("pdf", "png", "svg"):
        kw = {"dpi": 300} if ext == "png" else {}
        fig.savefig(out / "figures" / f"w01_figure.{ext}", metadata={"Creator": None, "Producer": None}
                    if ext == "pdf" else ({"Creator": None} if ext == "svg" else None), **kw)
    (out / "figures/w01_figure_data.json").write_text(json.dumps(vals, indent=1) + "\n")
    print("figure", vals)


def tables(out):
    N = json.loads((out / "FINAL_NUMBERS_FREEZE.json").read_text())
    agg = N["aggregate"]
    (out / "tables").mkdir(exist_ok=True)

    def t(rows, head):
        return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] +
                         ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]) + "\n"

    cohorts = [(k, agg[k]) for k in ("all", "sampled", "structured") if k in agg]
    keys = sorted({kk for _, v in cohorts for kk in v})
    (out / "tables/publication_table1.md").write_text(
        "# Table 1. Confirmatory records (from FINAL_NUMBERS_FREEZE.json: aggregate)\n\n" +
        t([[k] + [v.get(kk, "-") for kk in keys] for k, v in cohorts], ["cohort"] + keys))
    b = agg.get("baselines", {})
    (out / "tables/publication_table2.md").write_text(
        "# Table 2. Comparators on models with three or more worlds (aggregate.baselines)\n\n" +
        t([[k, v] for k, v in b.items()], ["comparison", "count / denominator"]))
    g = N.get("gaps") or agg.get("families") or {}
    (out / "tables/publication_table3.md").write_text(
        "# Table 3. Retrospective gaps and family concentration\n\n```json\n" + json.dumps(g, indent=1) + "\n```\n")
    print("tables written")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--no-tables", action="store_true")
    a = ap.parse_args()
    figure(a.out)
    if not a.no_tables:
        tables(a.out)
