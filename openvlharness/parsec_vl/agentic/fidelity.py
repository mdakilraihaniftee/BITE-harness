"""Physical-versus-replay fidelity (refinement §46-49).

For every completed physical controlled execution (FIXED_PLAN_LIVE) the same plan, scheduler,
budget, deadline and resource configuration are replayed twice:

* **prospective replay** — frozen development estimates and the declared outcome distribution
  (``PROSPECTIVE_DRAWS`` seeded draws of lognormal durations and declared worlds): the scheduling
  model's prediction before any physical observation. Its 10th-90th percentile interval gives the
  predicted timing-interval coverage; its median is the point prediction.
* **retrospective fidelity replay** — the physically measured durations (first attempt of each
  launched action; development estimate for actions that were never launched) and the observed
  outcome. A DIAGNOSTIC of how well the replay mechanics reproduce the execution; never presented
  as a prospective online evaluation. The realized outcome is used only by the executor (it
  reveals probe outcomes at their completion), never handed to the scheduler earlier.

Metrics: absolute / relative evidence-latency error, median absolute percentage error, interval
coverage, budget-compliant evidence-completion agreement and Cohen's kappa (when non-degenerate),
scheduling-success agreement, Kendall rank agreement of methods within a configuration, and the
sign agreement of paired method differences. Ties and undefined statistics are counted
explicitly. Replay never produces answers (``answering.REPLAY_ANSWER_POLICY``).
"""

from __future__ import annotations

import statistics as st
from collections import defaultdict
from typing import Any

PROSPECTIVE_DRAWS = 20
SIGN_AGREEMENT_TARGET = 0.80     # prospectively declared diagnostic threshold (not proof of validity)


def measured_durations(inv, timeline: list) -> dict[str, float]:
    out = {a.id: a.estimate for a in inv.actions}
    seen = set()
    for e in timeline or []:
        if e["action"] in seen or e.get("finish") is None:
            continue
        seen.add(e["action"])
        out[e["action"]] = max(1e-6, float(e["finish"]) - float(e["start"]))
    return out


def replay_pair(inv, cfg, settings, rec: dict, timeline: list) -> dict[str, Any]:
    from .replay import actual_durations, realized_world, run

    pros = []
    for s in range(PROSPECTIVE_DRAWS):
        r = run(inv, cfg, settings, world=realized_world(inv, 1000 + s), durations=actual_durations(inv, 1000 + s))
        pros.append(r)
    lat = sorted(r["timing"]["evidence_ready_s"] for r in pros if r["timing"]["evidence_ready_s"] is not None)
    world_name = rec.get("realized_world")
    widx = next((i for i, w in enumerate(inv.worlds) if w.name == world_name), None)
    retro = None
    if widx is not None:
        rr = run(inv, cfg, settings, world=widx, durations=measured_durations(inv, timeline))
        retro = {"evidence_ready_s": rr["timing"]["evidence_ready_s"], "evidence_complete": rr["evidence_complete"],
                 "joint_success": rr["joint_success_evidence"], "budget_respected": rr["budget_respected"],
                 "committed_credits": rr["cost"]["committed_credits"]}

    def q(p):
        return lat[min(len(lat) - 1, int(p * len(lat)))] if lat else None
    return {"prospective": {"median_s": q(0.5), "p10_s": q(0.1), "p90_s": q(0.9), "draws": len(pros),
                            "completion_rate": sum(r["evidence_complete"] for r in pros) / len(pros),
                            "joint_success_rate": sum(r["joint_success_evidence"] for r in pros) / len(pros)},
            "retrospective": retro,
            "retrospective_label": "RETROSPECTIVE FIDELITY DIAGNOSTIC (measured durations and observed outcome)"}


def _kappa(a: list[bool], b: list[bool]) -> float | None:
    n = len(a)
    if n == 0:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if abs(1 - pe) < 1e-12 else (po - pe) / (1 - pe)


def _kendall(x: list[float], y: list[float]) -> tuple[float | None, int]:
    conc = disc = ties = 0
    for i in range(len(x)):
        for j in range(i + 1, len(x)):
            dx, dy = x[i] - x[j], y[i] - y[j]
            if abs(dx) < 1e-9 or abs(dy) < 1e-9:
                ties += 1
            elif (dx > 0) == (dy > 0):
                conc += 1
            else:
                disc += 1
    return (None if conc + disc == 0 else (conc - disc) / (conc + disc)), ties


def metrics(pairs: list[dict]) -> dict[str, Any]:
    """Aggregate fidelity metrics over (physical, replay) pairs; undefined values reported as such."""
    out: dict[str, Any] = {"pairs": len(pairs)}
    for kind in ("prospective", "retrospective"):
        errs, apes, cov, agree_a, agree_b = [], [], [], [], []
        undefined = 0
        for p in pairs:
            phys = p["physical"]["evidence_ready_s"]
            if kind == "prospective":
                pred = p["replay"]["prospective"]["median_s"]
                lo, hi = p["replay"]["prospective"]["p10_s"], p["replay"]["prospective"]["p90_s"]
                ok_pred = p["replay"]["prospective"]["joint_success_rate"] >= 0.5
            else:
                r = p["replay"]["retrospective"]
                if r is None:
                    undefined += 1
                    continue
                pred, lo, hi, ok_pred = r["evidence_ready_s"], None, None, bool(r["joint_success"])
            agree_a.append(bool(p["physical"]["joint_success"]))
            agree_b.append(ok_pred)
            if phys is None or pred is None:
                undefined += 1
                continue
            errs.append(abs(pred - phys))
            if phys > 0:
                apes.append(abs(pred - phys) / phys)
            if lo is not None and hi is not None:
                cov.append(lo <= phys <= hi)
        out[kind] = {
            "n_latency": len(errs), "undefined": undefined,
            "mean_abs_error_s": round(st.mean(errs), 4) if errs else None,
            "median_abs_error_s": round(st.median(errs), 4) if errs else None,
            "mdape": round(st.median(apes), 4) if apes else None,
            "interval_coverage": round(sum(cov) / len(cov), 4) if cov else None,
            "success_agreement": round(sum(x == y for x, y in zip(agree_a, agree_b)) / len(agree_a), 4) if agree_a else None,
            "cohen_kappa": None if len(set(agree_a)) < 2 and len(set(agree_b)) < 2 else _kappa(agree_a, agree_b),
            "kappa_note": "undefined when both raters are constant (degenerate)" if len(set(agree_a)) < 2 and
                          len(set(agree_b)) < 2 else None}
    # Method ranks and paired differences within one configuration (plan, budget, deadline, resources).
    groups: dict[tuple, dict[str, dict]] = defaultdict(dict)
    for p in pairs:
        groups[p["config"]][p["method"]] = p
    taus, tie_total, signs, sign_ties, undefined = [], 0, [], 0, 0
    for g in groups.values():
        ms = sorted(m for m in g if g[m]["physical"]["evidence_ready_s"] is not None and
                    g[m]["replay"]["prospective"]["median_s"] is not None)
        if len(ms) >= 2:
            tau, ties = _kendall([g[m]["physical"]["evidence_ready_s"] for m in ms],
                                 [g[m]["replay"]["prospective"]["median_s"] for m in ms])
            tie_total += ties
            if tau is None:
                undefined += 1
            else:
                taus.append(tau)
        for a, b in (("B7", "B6R"), ("B7", "B6"), ("B7", "B3"), ("B6R", "B6")):
            if a in ms and b in ms:
                dp = g[a]["physical"]["evidence_ready_s"] - g[b]["physical"]["evidence_ready_s"]
                dr = g[a]["replay"]["prospective"]["median_s"] - g[b]["replay"]["prospective"]["median_s"]
                if abs(dp) < 1e-6 or abs(dr) < 1e-6:
                    sign_ties += 1
                else:
                    signs.append((dp > 0) == (dr > 0))
    out["kendall_tau_mean"] = round(st.mean(taus), 4) if taus else None
    out["kendall_configs"] = len(taus)
    out["kendall_undefined"] = undefined
    out["kendall_ties"] = tie_total
    out["sign_agreement"] = round(sum(signs) / len(signs), 4) if signs else None
    out["sign_pairs"] = len(signs)
    out["sign_ties"] = sign_ties
    out["sign_agreement_target"] = SIGN_AGREEMENT_TARGET
    out["sign_agreement_meets_target"] = None if not signs else out["sign_agreement"] >= SIGN_AGREEMENT_TARGET
    out["interpretation"] = ("diagnostic only: passing the declared threshold is not universal proof of replay "
                             "validity; with weak fidelity, replay sensitivity studies are model-based evidence")
    return out
