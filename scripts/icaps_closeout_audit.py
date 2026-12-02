#!/usr/bin/env python3
"""Independent reduction of closeout raw records and finite-support witnesses."""

import json
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean

from icaps_closeout import DOC, POPULATIONS, PUBLICATION, ROOT, TRACK_A, cases, read, records
from openvlharness.parsec_vl.research.closeout import replay
from openvlharness.parsec_vl.research.experiments import digest, json_bytes, save
from openvlharness.parsec_vl.research.reference import State


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checkpoints(path):
    """Verify envelopes and actual raw payloads before reducing them."""
    summary = read(path / "results.json")
    meta = read(path / "identity.json")
    require(meta["identity"] == summary["identity"], f"{path.name}: identity mismatch")
    rows = summary["results"]
    seen = set()
    for row in rows:
        name = row["name"]
        require(name not in seen, f"{path.name}: duplicate instance {name}")
        seen.add(name)
        raw = read(path / "raw" / f"{name}.json")
        require(raw["identity"] == meta["identity"] and raw["instance"] == name and raw["result"] == row
                and raw["sha256"] == digest(json_bytes(row)), f"{path.name}: invalid checkpoint {name}")
    require(len(list((path / "raw").glob("*.json"))) == len(rows), f"{path.name}: extraneous raw records")
    return {row["name"]: row for row in rows}


def analytical(instance, world):
    scenario = instance.scenarios[world]
    required = [i for i, op in enumerate(instance.operations)
                if all(scenario.outcomes[src] == label for src, label in op.when)]
    finishes, pool = {}, Counter()
    for i in required:
        op = instance.operations[i]
        t = scenario.durations[i]
        finishes[i] = t + max((finishes[d] for d in op.dependencies), default=0)
        pool[op.pool] += t
    bounds = [max(finishes.values(), default=0), Q(sum(pool.values()), instance.workers)]
    bounds.extend(Q(work, instance.capacities[p]) for p, work in pool.items())
    return max(bounds) + instance.cost_weight * sum(instance.operations[i].cost for i in required)


def replay_evidence(instance, evidence, restrict=None):
    decisions = {}
    for world, path in evidence.items():
        events = path["events"] if isinstance(path, dict) else path
        starts = [None] * len(instance.operations)
        for event in events:
            state = State(event["time"], tuple(starts), tuple(event["observed"]), tuple(event["support"]))
            batch = tuple(event["batch"])
            require(state not in decisions or decisions[state] == batch, "World-correlated dispatch at same observable state")
            decisions[state] = batch
            for i in batch:
                require(starts[i] is None, "Duplicate operation in policy evidence")
                starts[i] = event["time"]
    score, regenerated = replay(instance, decisions.__getitem__, support=restrict)
    require(score is not None and set(map(int, evidence)) == set(regenerated), "Incomplete world support")
    for w, expected in regenerated.items():
        old = evidence[str(w)] if str(w) in evidence else evidence[w]
        candidate = expected if isinstance(old, dict) else expected["events"]
        require(json_bytes(candidate) == json_bytes(old), "Stored trace does not match independent replay")
    return score


def numeric_reference(instance, row, recorded, bounds, offline, supplement):
    require(row["policy_class"] == "ADOPTED_DEPENDENCY", "Incompatible reference class")
    require(row["objective_identity"] == f"expected_evidence_ready_ms+{instance.cost_weight}*global_charge",
            "Incompatible optimization objective")
    all_worlds = range(len(instance.scenarios))
    weights = [w.weight for w in instance.scenarios]
    norm = sum(weights)
    analytical_bounds = [analytical(instance, w) for w in all_worlds]
    weighted = lambda xs: sum(Q(v) * weight for v, weight in zip(xs, weights, strict=True)) / norm
    require(weighted(analytical_bounds) == Q(bounds["analytic"]), "Incorrect historical analytic bound")
    historical_per_world = []
    for w in all_worlds:
        ref = bounds["worlds"][str(w)]
        require(Q(ref["analytic"]) == analytical_bounds[w], "Incorrect archived per-world analytic root")
        exact = ref["status"] == "EXACT"
        require(not exact or Q(ref["exact"]) >= analytical_bounds[w], "Invalid exact relaxed result")
        historical_per_world.append(Q(ref["exact"]) if exact else analytical_bounds[w])
    require(weighted(historical_per_world) == Q(bounds["clairvoyant"]), "Wrong weighted archived PI relaxation")
    lower = list(map(Q, [bounds["analytic"], bounds["clairvoyant"]]))
    if bounds["root_shared"].get("value") is not None:
        require(bounds["root_shared"]["complete"], "Incomplete shared-root search supplied a bound")
        lower.append(Q(bounds["root_shared"]["value"]))
    arch = recorded["rows"]
    na_optima = []
    for arm in ("private", "adopted"):
        ext = bounds.get(f"{arm}_extended") or {}
        values = []
        if arch.get(arm, {}).get("status") == "EXACT":
            require(arch[arm]["completion"] == 1, "Infeasible archived optimum")
            values.append(Q(arch[arm]["objective_fraction"]))
        if ext.get("status") in {"EXACT", "ARCHIVED_EXACT"}:
            values.append(Q(ext["objective"]))
        require(len(set(values)) <= 1, "Conflicting exact references")
        lower.extend(values)
        if arm == "adopted":
            na_optima.extend(values)
    allowed_policies = ("base","wait","lookahead","conventional","generic","complete","short","anytime","selected","fixed")
    uppers = [Q(arch[p]["objective_fraction"]) for p in allowed_policies
              if arch.get(p, {}).get("status") == "EVALUATED" and arch[p]["completion"] == 1]
    uppers += [Q(x["objective"]) for p, x in offline.items()
               if p in {"one_step_generous", "two_step"} and x["status"] == "EVALUATED" and x["objective"] is not None]
    new_upper = min([*uppers, *na_optima])
    require(new_upper >= max(lower), "Historical bounds cross")
    if na_optima:
        require(new_upper == max(lower) == na_optima[0], "Optimum omitted from historical feasible portfolio")
    require(Q(row["historical_L"]) == max(lower), "Incorrect historical NA lower")
    require(Q(row["uncorrected_U"]) == min(uppers + ([Q(arch["adopted"]["objective_fraction"])]
             if arch.get("adopted", {}).get("status") == "EXACT" else [])), "Historical comparison value differs")
    require(bool(na_optima) == row["NA_exact_reference"], "Wrong exact NA coverage")

    pi_bounds, pi_upper = [], []
    for w in all_worlds:
        result = row["PI_worlds"][str(w)]
        lo = Q(result["lower"])
        hi = Q(result["upper"]) if result["upper"] is not None else None
        require(lo >= historical_per_world[w] and (hi is None or lo <= hi), "Invalid PI per-world endpoint ordering")
        if result["status"] == "EXACT":
            require(hi == lo, "False exact PI endpoint")
        else:
            require(lo == historical_per_world[w], "Unproven tightened PI lower bound")
        if hi is not None:
            require(replay_evidence(instance, {str(w): result["events"]}, (w,)) == hi, "Incorrect PI feasible path value")
        pi_bounds.append(lo)
        pi_upper.append(hi)

    na_hi = new_upper
    if row["replay"] is not None:
        witnessed = row["replay"]
        require(Q(witnessed["historical_upper"]) == new_upper, "Historical larger portfolio mismatch")
        na_hi = replay_evidence(instance, witnessed["worlds"])
        require(na_hi == Q(row["U_NA"]), "Incorrect nonanticipative replay value")
        require(replay_evidence(instance, witnessed["base_worlds"]) == Q(row["historical_base"]), "Base policy replay mismatch")
    else:
        require(na_hi == Q(row["U_NA"]), "Incorrect adopted upper aggregation")
    pi_lo = weighted(pi_bounds)
    pi_hi = min(weighted(pi_upper), na_hi) if None not in pi_upper else na_hi
    na_lo = max(max(lower), pi_lo)
    require((na_lo, pi_lo, pi_hi) == tuple(map(Q, (row["L_NA"], row["L_PI"], row["U_PI"]))), "Incorrect endpoint reduction")
    gap = (max(0, na_lo - pi_hi), na_hi - pi_lo)
    require(gap == tuple(map(Q, row["price_interval"])) and 0 <= gap[0] <= gap[1], "Invalid price interval")
    if supplement:
        v = replay_evidence(instance, supplement["worlds"])
        require(v == Q(supplement["upper"]) and na_lo <= v <= na_hi, "Invalid certificate reconstruction")
        na_hi, pi_hi = v, min(v, pi_hi)
    certificate_gap = na_hi - na_lo
    certainty = "EXACT_BOUND_MATCH" if not certificate_gap else "NEAR_OPTIMAL_CERTIFICATE" if (
        certificate_gap <= 100 and 50 * certificate_gap <= na_hi) else "VALID_NONZERO_GAP"
    return {"L_NA": na_lo, "U_NA": na_hi, "L_PI": pi_lo, "U_PI": pi_hi, "portfolio_U_historical": new_upper,
            "gap": (max(0, na_lo - pi_hi), na_hi - pi_lo), "certificate": certainty,
            "solver_NA": bool(na_optima)}


def classify_independent(instance, state, batch):
    ops = instance.operations
    budgets = (instance.budget, *instance.actor_budgets)
    paid, new = set(state["paid"]), set(state["paid"]) | set(batch)
    scenarios = [instance.scenarios[w] for w in state["support_ids"]]
    required = [{i for i, op in enumerate(ops) if all(w.outcomes[d] == value for d, value in op.when)} for w in scenarios]

    def charge(ids):
        actors = [sum(ops[i].cost for i in ids if ops[i].actor == a) for a in range(len(budgets) - 1)]
        return sum(actors), *actors

    def fits(ids):
        return all(x <= b for x, b in zip(charge(ids), budgets))

    obtained = state["observed"]
    definitely_ready = {i for i in state["ready"] if all(obtained[d] == value for d, value in ops[i].when)}
    p = sum(w.weight for w in scenarios)
    expected = [sum(Q(w.weight, p) * charge(new | need)[j] for w, need in zip(scenarios, required))
                for j in range(len(budgets))]
    decisions = {
        "hard": fits(new), "ready": fits(new | definitely_ready),
        "expected": all(c <= b for c, b in zip(expected, budgets)),
        "summed": fits(set.union(new, *required)), "robust": all(fits(new | need) for need in required),
    }
    already = charge(paid)
    for gamma in ("0.5", "0.75", "1", "1.5", "2", "3"):
        decisions[f"risk_{gamma}"] = fits(new) and all(
            sunk + Q(gamma) * (cost - sunk) <= budget for sunk, cost, budget in zip(already, expected, budgets))
    return decisions, definitely_ready


def admission_audit(instance, row):
    from openvlharness.parsec_vl.research.headroom import adopted_ref

    reference = adopted_ref(instance)
    observed_rows = row["shared_states"] + row["policy_only_states"]
    states_by_key = {
        State(st["time"], tuple(st["started"]), tuple(st["observed"]), tuple(st["support_ids"])): st
        for st in observed_rows
    }
    require(len(observed_rows) == len(states_by_key), "Duplicate observable state")
    for rule in next(iter(states_by_key.values()))["invariant"]:
        reachable = set()
        pending = [reference.initial()]
        while pending:
            state = pending.pop()
            if state in reachable or reference.complete(state):
                continue
            reachable.add(state)
            st = states_by_key[state]
            mandatory = [i for i in reference.ready(state) if reference.activation(i, state) is True]
            spec = [i for i in reference.ready(state) if i not in mandatory]
            accepted = []
            for i in (*mandatory, *spec):
                proposal = tuple(sorted((*accepted, i)))
                if not reference.fits(state, proposal):
                    continue
                if i in mandatory or classify_independent(instance, st, proposal)[0][rule]:
                    accepted.append(i)
            if accepted or state.running:
                pending.extend(child for _, child in reference.advance(state, tuple(sorted(accepted))))
        require(reachable == {s for s, v in states_by_key.items() if rule in v["reachable_rules"]},
                f"Unreproduced trajectory reachability for {rule}")
    states, proposals = 0, 0
    for key in ("shared_states", "policy_only_states"):
        for state in row[key]:
            require(tuple(i for i,t in enumerate(state["started"]) if t is not None) == tuple(state["paid"]),
                    "Invalid logged paid set")
            invariant, ready = classify_independent(instance, state, ())
            require(invariant == state["invariant"], "Invalid admission invariant")
            states += 1
            for proposal in state["records"]:
                batch = tuple(proposal["batch"])
                require(set(batch) <= set(state["ready"]), "Unready proposal")
                decisions, _ = classify_independent(instance, state, batch)
                require(decisions == proposal["common"] and proposal["truth"] == decisions["robust"], "Wrong common-state admission")
                spec = sorted(set(batch) - ready)
                require(spec == proposal["speculative"], "Wrong mandatory/spec classification")
                for rule in decisions:
                    current = set(batch) & ready
                    for i in spec:
                        admitted, _ = classify_independent(instance, state, current | {i})
                        if admitted[rule]:
                            current.add(i)
                    require((len(current) == len(batch)) == proposal["matched"][rule], "Wrong mandatory-first incremental label")
                proposals += 1
    return states, proposals


def portfolio_audit(run):
    dev = list(checkpoints(run / "portfolio_development").values())
    freeze = read(run / "portfolio_selector.json")
    spec = read(DOC / "analysis_protocol.json")["portfolio"]
    require(freeze["development_results"] == digest((run / "portfolio_development/results.json").read_bytes()),
            "Different portfolio development evidence")
    require(len(freeze["candidates"]) == len(spec["candidates"]) + sum(map(len, spec["feature_thresholds"].values()))
            * len(spec["candidates"]) * (len(spec["candidates"]) - 1), "Incomplete selector candidate grid")

    def value(row, rule, *, dev):
        key = rule["feature"]
        label = rule["low"] if key is None or row["features"][key] <= rule["threshold"] else rule["high"]
        if not dev:
            require(row["chosen"] == label, "Portfolio evaluated a non-frozen rule")
        p = row["policies"][label]
        return float(Q(p["operational"])) + p["decision_ms"] + (
            row["selection_overhead"].get(key, 0) if dev else row["selection_overhead"]["selected_rule_ms"])

    best = None
    for candidate in freeze["candidates"]:
        rule = candidate["rule"]
        score = mean(value(r, rule, dev=True) for r in dev)
        require(abs(score - candidate["serialized_mean"]) < 1e-7, "Wrong development scoring")
        if best is None or score < best[0]:
            best = score, rule
    require(best[1] == freeze["rule"], "Selector was not development-optimal")
    for pop in POPULATIONS:
        rows = checkpoints(run / f"portfolio_{pop}")
        expected = mean(value(r, freeze["rule"], dev=False) for r in rows.values())
        actual = read(run / f"portfolio_{pop}/summary.json")["portfolio_serialized"]
        require(abs(expected - actual) < 1e-7, "Wrong portfolio serialized evaluation")
    return {"selection_candidates_checked": len(freeze["candidates"]), "development_rows": len(dev)}


def audit(run):
    result = {}
    supplement = checkpoints(run / "certificate_supplement") | checkpoints(run / "near_certificate_supplement")
    for pop in POPULATIONS:
        manifests = cases(pop)
        refs = checkpoints(run / f"references_{pop}")
        archive = records(PUBLICATION / pop)
        bound = checkpoints(TRACK_A / f"bounds_{pop}")
        offline = checkpoints(TRACK_A / f"offline_{pop}")
        admission = checkpoints(run / f"admission_{pop}")
        cache = [numeric_reference(i, refs[i.name], archive[i.name], bound[i.name], offline[i.name]["rows"],
                                   supplement.get(i.name)) for i in manifests]
        totals = [admission_audit(i, admission[i.name]) for i in manifests]
        result[pop] = {"certificate_counts": dict(Counter(r["certificate"] for r in cache)),
                       "verified_NA_exact": sum(r["L_NA"] == r["U_NA"] for r in cache),
                       "verified_PI_exact": sum(r["L_PI"] == r["U_PI"] for r in cache),
                       "verified_joint_exact": sum(r["L_NA"] == r["U_NA"] and r["L_PI"] == r["U_PI"] for r in cache),
                       "zero_price": sum(r["gap"][1] == 0 for r in cache),
                       "positive_price": sum(r["gap"][0] > 0 for r in cache),
                       "sum_historical_upper": str(sum(r["portfolio_U_historical"] for r in cache)),
                       "states_checked": sum(s for s,p in totals), "proposals_checked": sum(p for s,p in totals)}
    result["portfolio"] = portfolio_audit(run)
    result["historical_recovery"] = {
        tier: len(checkpoints(run / "recovery" / tier)) for tier in ("analytical", "heldout")}
    from openvlharness.parsec_vl.research.recovery import Model, verify
    from openvlharness.parsec_vl.research.recovery_study import instances as recovery_instances

    closures = checkpoints(run / "information_closure")
    witnessed = 0
    for instance in recovery_instances("heldout"):
        record = closures[instance.name]
        model = Model(instance)
        for q in record["queries"]:
            paid = set(q["paid"]) | set(q["batch"])
            for branch in q["after"]:
                if branch["status"] == "INFORMATION_CLOSED_WITNESS_FOUND":
                    require(verify(instance, paid, branch["support"], branch["certificate"])[0],
                            "Unsound information-closure witness")
                    witnessed += 1
        if record["root"]["status"] == "INFORMATION_CLOSED_WITNESS_FOUND":
            require(verify(instance, (), model.root_support(), record["root"]["certificate"])[0],
                    "Unsound root information-closure witness")
    result["information_closure_records"] = len(closures)
    result["information_closure_branch_certificates"] = witnessed
    result["status"] = "PASS"
    save(run / "independent-audit.json", result)
    return result
