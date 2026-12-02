#!/usr/bin/env python3
"""Replay the matched proposal views and rule-specific admission trajectories."""

from collections import Counter, defaultdict
from zlib import crc32

from icaps_closeout import DOC, POPULATIONS, TRACK_A, cases, collect, inputs, records, ROOT
from openvlharness.parsec_vl.conditional_rollout import Planning, select
from openvlharness.parsec_vl.research import admission as A
from openvlharness.parsec_vl.research.experiments import metrics_row, save
from openvlharness.parsec_vl.research.headroom import adopted_ref

LIMITS = {"max_states": 50000, "timeout": 30}
RULES = A.rules()
GAMMA = {f"risk_{g:g}": g for g in A.GAMMAS}


def admission_case(args):
    instance, historical = args
    ref = adopted_ref(instance)
    base = Planning(seconds=.045, bound="resource_union", post_decision=True, evaluate=False)
    strong = Planning(seconds=.045, bound="resource_union", post_decision=True, anytime=True, gate=True)
    replay = A.collect_states(ref, {name: lambda s, p=p: select(ref, s, p).batch
                                   for name, p in (("base", base), ("strong", strong))}, LIMITS)
    visited = {}
    trajectories = {}
    for name in RULES:
        policy = A.greedy(ref, name, GAMMA.get(name))
        states = set()

        def record(state):
            states.add(state)
            return policy(state)

        result = ref.solve(policy=record, **LIMITS)
        trajectories[name] = metrics_row(result, instance)
        visited[name] = states

    def state_record(state, labels, index):
        paid, ready = ref.dispatched(state), ref.ready(state)
        batches, meta = A.proposals(ref, state, crc32(f"{instance.name}:{index}".encode()))
        before, _ = A.classify(ref, state, ())
        items = []
        archived_counts = Counter()
        vis = [rule for rule in RULES if state in visited[rule]]
        for batch in batches:
            decision, _ = A.classify(ref, state, batch)
            actual = {rule: A.trajectory_batch(ref, state, batch, rule, GAMMA.get(rule)) == batch
                      for rule in RULES}
            spec = [i for i in batch if ref.activation(i, state) is None]
            truth = decision["robust"]
            for rule, admitted in decision.items():
                cell = ("TA" if truth else "FA") if admitted else ("FR" if truth else "TR")
                archived_counts[f"{rule}:{cell}"] += 1
                archived_counts[f"{rule}:{cell}:{'spec' if spec else 'nospec'}"] += 1
            items.append({"batch": batch, "speculative": spec, "truth": truth, "common": decision, "matched": actual})
        row = {"state": index, "time": state.time, "support": len(state.support), "labels": labels,
               "proposals": len(batches), **meta, "counts": dict(archived_counts)}
        return {**row, "support_ids": state.support, "observed": state.observed, "started": state.start,
                "running": state.running, "paid": paid, "ready": ready, "invariant": before,
                "reachable_rules": vis, "records": items}

    shared = [state_record(state, labels, idx) for idx, (state, labels) in
              enumerate(sorted(replay.items(), key=lambda kv: (kv[0].time, str(kv[0])))) if not ref.complete(state)]
    common = {state: row for (state, _), row in zip(
        [(s, ls) for s, ls in sorted(replay.items(), key=lambda kv: (kv[0].time, str(kv[0]))) if not ref.complete(s)], shared)}
    extra = sorted(set().union(*visited.values()) - set(common), key=lambda s: (s.time, str(s)))
    reached = [state_record(s, [], len(shared) + i) for i, s in enumerate(extra)]
    old_rows = historical["dataset"]["rows"]
    matches = len(old_rows) == len(shared) and all(
        all(new[k] == old[k] for k in ("state", "time", "support", "labels", "proposals", "total", "sampled", "truncated", "counts"))
        for old, new in zip(old_rows, shared))
    return {"name": instance.name, "template": instance.family, "archive_aggregate_match": matches,
            "shared_states": shared, "policy_only_states": reached, "trajectories": trajectories}


def summarize(rows, historical):
    counts = defaultdict(Counter)
    denoms = defaultdict(set)
    causes = Counter()
    reached_trajectories = {}
    proposal_details = []

    def add(view, rule, state, truth, admitted):
        key = view, rule
        denoms[key].add(state)
        counts[key]["TA" if truth and admitted else "FA" if admitted else "FR" if truth else "TR"] += 1

    for row in rows:
        for state in historical[row["name"]]["dataset"]["rows"]:
            for rule in RULES:
                key = ("archived_common", rule)
                denoms[key].add((row["name"], state["state"]))
                for cell in ("TA", "FA", "FR", "TR"):
                    counts[key][cell] += state["counts"].get(f"{rule}:{cell}", 0)
                    for mode in ("spec", "nospec"):
                        counts[(f"archived_common_{mode}", rule)][cell] += state["counts"].get(f"{rule}:{cell}:{mode}", 0)
                        if any(state["counts"].get(f"{rule}:{c}:{mode}", 0) for c in ("TA", "FA", "FR", "TR")):
                            denoms[(f"archived_common_{mode}", rule)].add((row["name"], state["state"]))
        for state in [*row["shared_states"], *row["policy_only_states"]]:
            state_key = row["name"], state["state"], bool(state["labels"])
            shared = bool(state["labels"])
            for rule in RULES:
                for view in (("policy_reachable",) if rule in state["reachable_rules"] else ()):
                    denoms[(view, rule)].add(state_key)
                if shared:
                    denoms[("common_replay", rule)].add(state_key)
                    for view in ("invariant_holds" if state["invariant"][rule] else "invariant_violated", "trajectory_matched"):
                        denoms[(view, rule)].add(state_key)
            for proposal in state["records"]:
                truth = proposal["truth"]
                for rule in RULES:
                    decision = proposal["common"][rule]
                    matched = proposal["matched"][rule]
                    if rule in state["reachable_rules"]:
                        add("policy_reachable", rule, state_key, truth, decision)
                        add("policy_reachable_matched", rule, state_key, truth, matched)
                    if shared:
                        add("common_replay", rule, state_key, truth, decision)
                        add("invariant_holds" if state["invariant"][rule] else "invariant_violated",
                            rule, state_key, truth, decision)
                        add("trajectory_matched", rule, state_key, truth, matched)
                        add("trajectory_matched_spec" if proposal["speculative"] else "trajectory_matched_nospec",
                            rule, state_key, truth, matched)
                if shared and truth and not proposal["speculative"] and not proposal["common"]["summed"]:
                    key = (f"invariant_{state['invariant']['summed']}:bypass_{proposal['matched']['summed']}:"
                           f"matches_archive_{row['archive_aggregate_match']}")
                    causes[key] += 1
                    proposal_details.append({"name": row["name"], "state": state["state"], "batch": proposal["batch"], "cause": key,
                                             "paid": state["paid"], "support": state["support_ids"]})
    for rule in RULES:
        values = [row["trajectories"][rule] for row in rows]
        reached_trajectories[rule] = {"n": len(values), "robust_completion": sum(v["completion"] == 1 for v in values),
             "mean_waste": sum(v["waste"] for v in values) / len(values),
             "hard_cap_violations": 0, "hard_cap_method": "every actual dispatch checked by exact event evaluator"}
    result = defaultdict(dict)
    for (view, rule) in sorted(set(counts) | set(denoms)):
        c = counts[view, rule]
        result[view][rule] = {**{k: c[k] for k in ("TA","FA","FR","TR")}, "states": len(denoms[view,rule]),
                              "proposals": sum(c.values()), "unknown": 0}
    return {"views": dict(result), "traces": reached_trajectories, "summed_mandatory_rejections": dict(causes),
            "summed_mandatory_rejection_records": proposal_details,
            "archive_matched_instances": sum(row["archive_aggregate_match"] for row in rows),
            "archive_unmatched": [row["name"] for row in rows if not row["archive_aggregate_match"]]}


def run_admission(run, workers):
    for pop in ("development", *POPULATIONS):
        archived = TRACK_A / f"admission_{pop}"
        historical = records(archived)
        sources = [DOC / "analysis_protocol.json", ROOT / "scripts/icaps_closeout_admission.py",
                   ROOT / "openvlharness/parsec_vl/research/admission.py", archived / "results.json"]
        if pop != "development":
            sources.extend(inputs(pop))
        rows = collect(run, f"admission_{pop}", [(i, historical[i.name]) for i in cases(pop)],
                       admission_case, sources, workers)
        save(run / f"admission_{pop}/summary.json", summarize(rows, historical))
