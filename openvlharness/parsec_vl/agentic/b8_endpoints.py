"""B8 paired primary endpoint analysis on one row per physical task."""

from math import comb, sqrt
from statistics import mean

from .result_schema import scientific_terminal

ANALYSIS_RULE = "b8-e2-v3-success-count-then-common-success-cost"


def exact_sign(wins, losses):
    n = wins + losses
    return min(1.0, 2 * sum(comb(n, k) for k in range(min(wins, losses) + 1)) / 2 ** n) if n else 1.0


def proportion_interval(success, total):
    if not total:
        return None
    z = 1.959963984540054
    p = success / total
    center = (p + z * z / (2 * total)) / (1 + z * z / total)
    width = z * sqrt((p * (1 - p) + z * z / (4 * total)) / total) / (1 + z * z / total)
    return [max(0, center - width), min(1, center + width)]


def signed_test(values):
    wins = sum(v > 0 for v in values)
    losses = sum(v < 0 for v in values)
    n = wins + losses
    return {"wins": wins, "losses": losses, "ties": len(values) - n,
            "conditional_win_fraction": wins / n if n else None,
            "conditional_win_wilson_95": proportion_interval(wins, n),
            "two_sided_exact_sign_p": exact_sign(wins, losses)}


def _joint(row):
    joint = all(row.get(key) is True for key in ("evidence_complete", "deadline_met", "budget_respected"))
    if row.get("joint_success") is not joint:
        raise ValueError("Physical joint success differs from evidence/deadline/budget")
    return joint


def _cost(row):
    value = (row.get("attribution") or {}).get("unnecessary_credits")
    if type(value) is not int or value < 0:
        raise ValueError("Successful physical record needs counted unnecessary credits")
    return value


def _preference(a, b):
    if _joint(a) != _joint(b):
        return int(_joint(a)) - int(_joint(b))
    if not _joint(a):
        return 0
    left, right = _cost(a), _cost(b)
    if left != right:
        return right - left
    x, y = a["timing"]["evidence_ready_s"], b["timing"]["evidence_ready_s"]
    return round(y - x, 6)


def primary_endpoints(results):
    rows = {}
    for row in results:
        if not scientific_terminal(row):
            raise ValueError("Incomplete infrastructure record requires resume before primary analysis")
        _joint(row)
        key = row["plan_id"], row["operating_point"], row["method"]
        if key in rows:
            raise ValueError(f"Duplicate matched B8 endpoint {key}")
        rows[key] = row
    plans = sorted({key[0] for key in rows})
    data = {
        "E1": signed_test([_preference(rows[p, "OP2", "B8"], rows[p, "OP2", "B6R"]) for p in plans]),
        "E3": signed_test([_preference(rows[p, "OP1", "B8"], rows[p, "OP1", "B7"]) for p in plans]),
    }
    mechanism, success, complete = [], [], []
    expenditure = {"B8": [], "B8-EarlyCommit": []}
    unnecessary = {method: [] for method in expenditure}
    secondary = []
    for plan in plans:
        pairs = [(rows[plan, point, "B8"], rows[plan, point, "B8-EarlyCommit"]) for point in ("OP1", "OP2")]
        changes = [int(_joint(late)) - int(_joint(early)) for late, early in pairs]
        success.extend(changes)
        costs = [_cost(early) - _cost(late) for late, early in pairs if _joint(late) and _joint(early)]
        complete.extend(costs)
        if len(costs) == 2:
            secondary.append(mean(costs))
        mechanism.append(sum(changes) or (sum(costs) if costs else 0))
        for pair in pairs:
            for method, row in zip(expenditure, pair, strict=True):
                paid = (row.get("cost") or {}).get("committed_credits")
                if type(paid) is not int or paid < 0:
                    raise ValueError("Every terminal physical row requires recorded committed credits")
                expenditure[method].append(paid)
                unneeded = (row.get("attribution") or {}).get("unnecessary_credits")
                if type(unneeded) is int and unneeded >= 0:
                    unnecessary[method].append(unneeded)
    data["E2"] = {**signed_test(mechanism), "joint_success_difference": mean(success) if success else None,
                  "unconditional_expenditure": {method: {"n": len(paid), "committed_mean": mean(paid) if paid else None,
                    "unnecessary_n": len(unnecessary[method]),
                    "unnecessary_mean_when_identifiable": mean(unnecessary[method]) if unnecessary[method] else None}
                    for method, paid in expenditure.items()},
                  "mean_unnecessary_credits_saved_both_points_successful": mean(secondary) if secondary else None,
                  "eligible_plans": len(plans), "complete_point_pairs": len(complete),
                  "secondary_jointly_successful_plans": len(secondary),
                  "missing_or_incomplete_plans": 0}
    adjusted = 0.0
    for rank, (_, entry) in enumerate(sorted(data.items(), key=lambda item: item[1]["two_sided_exact_sign_p"])):
        adjusted = max(adjusted, min(1.0, (3 - rank) * entry["two_sided_exact_sign_p"]))
        entry["holm_p"] = adjusted
    return {"schema": "b8-paired-endpoints-v3", "rule": ANALYSIS_RULE, "analysis_unit": "plan",
            "test": "two-sided exact sign", "win_fraction_ci": "conditional Wilson 95%",
            "multiplicity": "Holm across E1/E2/E3 at 0.05", "plans": len(plans), "endpoints": data}


def physical_tables(results):
    from collections import defaultdict

    groups = defaultdict(list)
    for row in results:
        for key in (("ALL", row["operating_point"], row["method"]),
                    (row["dataset"], row["operating_point"], row["method"])):
            groups[key].append(row)
    return [{"dataset": dataset, "point": point, "method": method, "n": len(rows),
             "joint_successes": sum(map(_joint, rows)),
             "mean_committed_credits": mean(r["cost"]["committed_credits"] for r in rows),
             "witness_invalidated": sum((r.get("scheduling") or {}).get("witness_status")
                                        not in (None, "FEASIBLE_WITNESS") for r in rows)}
            for (dataset, point, method), rows in sorted(groups.items())]
