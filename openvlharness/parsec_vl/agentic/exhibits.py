"""Tables (CSV / JSON / Markdown / LaTeX) and headless figures (PDF + PNG) from records only.

Figures are drawn from the actual records of the experiment directory; an exhibit with no
completed data is written as an explicit "no data" note, never as a placeholder curve.
Colors follow the entity (method), never its rank; a legend is always present for two or
more series and markers/line styles give a second, non-color encoding.
"""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path
from typing import Any

os.environ.setdefault("MPLBACKEND", "Agg")

PALETTE = {"B7": "#257de0", "A0": "#257de0", "B3": "#f47230", "B6": "#00b894", "B5": "#f2a600", "B2": "#ee7fac",
           "B1": "#008a17", "B4": "#6a4ce2", "B0": "#ec4647", "A1": "#f47230", "A2": "#00b894", "A3": "#f2a600",
           "A4": "#ee7fac", "A5": "#008a17", "A6": "#6a4ce2", "A7": "#ec4647", "A9": "#666666"}
MARKERS = {"B7": "o", "A0": "o", "B3": "s", "B6": "^", "B5": "D", "B2": "v", "B1": "P", "B4": "X", "B0": "*"}
LABELS = {"B0": "Backbone only", "B1": "Original OpenVLHarness", "B2": "Multi-Agent Sequential",
          "B3": "Ready-action parallel", "B4": "Critical-path", "B5": "Eager speculation", "B6": "Budget-aware greedy",
          "B7": "PARSEC-VL"}


def write_table(rows: list[dict], directory: Path, name: str, *, caption: str = "", columns: list | None = None) -> dict:
    directory.mkdir(parents=True, exist_ok=True)
    columns = columns or (list(rows[0]) if rows else [])
    paths = {}
    with open(directory / f"{name}.csv", "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            writer.writerow({c: _fmt(r.get(c)) for c in columns})
    paths["csv"] = str(directory / f"{name}.csv")
    (directory / f"{name}.json").write_text(json.dumps(rows, indent=1, default=str))
    paths["json"] = str(directory / f"{name}.json")
    (directory / f"{name}.md").write_text(markdown(rows, columns, caption))
    paths["md"] = str(directory / f"{name}.md")
    (directory / f"{name}.tex").write_text(latex(rows, columns, caption, name))
    paths["tex"] = str(directory / f"{name}.tex")
    return paths


def _fmt(v):
    if isinstance(v, float):
        return f"{v:.4g}"
    if isinstance(v, (dict, list)):
        return json.dumps(v, default=str)
    return "" if v is None else v


def markdown(rows: list[dict], columns: list, caption: str = "") -> str:
    if not rows:
        return f"{caption}\n\n_No records._\n"
    out = (f"{caption}\n\n" if caption else "") + "| " + " | ".join(columns) + " |\n|" + "---|" * len(columns) + "\n"
    for r in rows:
        out += "| " + " | ".join(str(_fmt(r.get(c))) for c in columns) + " |\n"
    return out


def latex(rows: list[dict], columns: list, caption: str, label: str) -> str:
    esc = lambda s: str(s).replace("_", r"\_").replace("%", r"\%").replace("&", r"\&").replace("#", r"\#")  # noqa: E731
    body = " \\\\\n".join(" & ".join(esc(_fmt(r.get(c))) for c in columns) for r in rows) or r"\multicolumn{1}{c}{No records}"
    return ("\\begin{table}[t]\n\\centering\\small\n"
            f"\\caption{{{esc(caption)}}}\\label{{tab:{esc(label)}}}\n"
            f"\\begin{{tabular}}{{{'l' * len(columns)}}}\n\\toprule\n"
            + " & ".join(esc(c) for c in columns) + " \\\\\n\\midrule\n" + body + " \\\\\n\\bottomrule\n\\end{tabular}\n\\end{table}\n")


def _plt():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "lines.linewidth": 2,
                         "pdf.fonttype": 42})
    return plt


def save(fig, directory: Path, name: str) -> dict:
    directory.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(directory / f"{name}.pdf")
    fig.savefig(directory / f"{name}.png", dpi=200)
    import matplotlib.pyplot as plt

    plt.close(fig)
    return {"pdf": str(directory / f"{name}.pdf"), "png": str(directory / f"{name}.png")}


def no_data(directory: Path, name: str, reason: str) -> dict:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{name}.NO_DATA.md"
    path.write_text(f"# {name}\n\nNo figure was drawn: {reason}\n")
    return {"no_data": str(path)}


def level_plot(summary: list[dict], directory: Path, name: str, *, level_key: str, levels: list[str],
               measures: list[tuple[str, str]], mode_label: str, title: str) -> dict:
    """Small multiples: one panel per measure, x = declared level, one line per method."""
    rows = [r for r in summary if r.get(level_key) in levels]
    if not rows:
        return no_data(directory, name, "no completed records for the declared levels")
    plt = _plt()
    fig, axes = plt.subplots(1, len(measures), figsize=(3.2 * len(measures), 2.8))
    axes = axes if len(measures) > 1 else [axes]
    methods = sorted({r["method_variant"] for r in rows}, key=lambda m: (m != "B7", m))
    for ax, (key, label) in zip(axes, measures):
        for m in methods:
            pts = [(levels.index(r[level_key]), r.get(key), r.get("records")) for r in rows if r["method_variant"] == m]
            pts = sorted(p for p in pts if p[1] is not None)
            if not pts:
                continue
            ax.plot([p[0] for p in pts], [p[1] for p in pts], color=PALETTE.get(m, "#444444"),
                    marker=MARKERS.get(m, "o"), markersize=6, label=f"{m} {LABELS.get(m, '')}".strip())
        ax.set_xticks(range(len(levels)), levels)
        ax.set_ylabel(label)
        ax.set_xlabel(level_key.replace("_", " "))
        # Zero-anchored axes: small absolute differences are not visually inflated.
        ax.set_ylim(bottom=0, top=1.05 if "rate" in key else None)
    axes[0].legend(fontsize=7, frameon=False)
    fig.suptitle(f"{title} [{mode_label}]", fontsize=9)
    return save(fig, directory, name)


def method_points(summary: list[dict], directory: Path, name: str, *, key: str, label: str, mode_label: str,
                  title: str, group_key: str | None = None) -> dict:
    rows = [r for r in summary if r.get(key) is not None]
    if not rows:
        return no_data(directory, name, f"no completed records with {key}")
    plt = _plt()
    groups = sorted({r.get(group_key) for r in rows}, key=str) if group_key else [None]
    methods = sorted({r["method_variant"] for r in rows}, key=lambda m: (m != "B7", m))
    fig, ax = plt.subplots(figsize=(max(3.5, 0.9 * len(groups) * max(1, len(methods)) / 2), 2.8))
    width = 0.8 / max(1, len(methods))
    for i, m in enumerate(methods):
        xs, ys = [], []
        for g_i, g in enumerate(groups):
            vals = [r[key] for r in rows if r["method_variant"] == m and r.get(group_key) == g] if group_key else \
                [r[key] for r in rows if r["method_variant"] == m]
            if vals:
                xs.append(g_i + (i - (len(methods) - 1) / 2) * width)
                ys.append(vals[0])
        ax.bar(xs, ys, width=width * 0.9, color=PALETTE.get(m, "#444444"), label=f"{m} {LABELS.get(m, '')}".strip(),
               edgecolor="white", linewidth=1)
    if group_key:
        ax.set_xticks(range(len(groups)), [str(g) for g in groups], rotation=20, ha="right")
    else:
        ax.set_xticks([])
    ax.set_ylabel(label)
    ax.legend(fontsize=7, frameon=False)
    ax.set_title(f"{title} [{mode_label}]", fontsize=9)
    return save(fig, directory, name)


def timeline(traces: list[tuple[str, dict]], directory: Path, name: str, *, mode_label: str, title: str,
             selection_rule: str) -> dict:
    """Gantt of actual (replayed or measured) executions: one panel per method, rows = pools."""
    traces = [(m, t) for m, t in traces if t and t.get("timeline")]
    if not traces:
        return no_data(directory, name, "no execution timeline recorded for the selected case")
    plt = _plt()
    fig, axes = plt.subplots(len(traces), 1, figsize=(6.2, 1.5 + 1.1 * len(traces)), sharex=True)
    axes = axes if len(traces) > 1 else [axes]
    for ax, (method, trace) in zip(axes, traces):
        tl = trace["timeline"]
        pools = sorted({e["pool"] for e in tl})
        for e in tl:
            y = pools.index(e["pool"])
            end = e["finish"] if e.get("finish") is not None else e["start"]
            color = "#ec4647" if e.get("failed") else ("#f2a600" if e["speculative"] else "#257de0")
            ax.barh(y, end - e["start"], left=e["start"], height=0.6, color=color, edgecolor="white", linewidth=1)
            ax.text(e["start"] + 0.01, y, e["action"] + ("*" if e["probe"] else ""), va="center", fontsize=7,
                    color="#191919")
        ready = trace.get("evidence_ready_s")
        if ready is not None:
            ax.axvline(ready, color="#191919", linewidth=1, linestyle="--")
        ax.set_yticks(range(len(pools)), pools)
        ax.set_title(f"{method} {LABELS.get(method, '')}", fontsize=8, loc="left")
    axes[-1].set_xlabel("time (s); * = observation; orange = speculative; dashed = evidence ready")
    fig.suptitle(f"{title} [{mode_label}]\n{selection_rule}", fontsize=8)
    return save(fig, directory, name)


def distribution(values: dict[str, list[float]], directory: Path, name: str, *, label: str, mode_label: str,
                 title: str) -> dict:
    values = {k: v for k, v in values.items() if v}
    if not values:
        return no_data(directory, name, "no measured values")
    plt = _plt()
    fig, ax = plt.subplots(figsize=(max(3.0, 1.1 * len(values)), 2.8))
    keys = sorted(values)
    ax.boxplot([values[k] for k in keys], showfliers=True)
    ax.set_xticks(range(1, len(keys) + 1), [f"{k}\n(n={len(values[k])})" for k in keys], fontsize=7)
    ax.set_ylabel(label)
    ax.set_title(f"{title} [{mode_label}]", fontsize=9)
    return save(fig, directory, name)


def jsonable(x: Any) -> Any:
    return json.loads(json.dumps(x, default=str))
