"""Practical scheduling adapter for the final (Phase 4) capacity-conditioned method.

At every decision epoch (time 0 and each completion event, the
LOCAL_COMPLETION_EVENT dispatch contract) the adapter builds the *residual*
capacity model of the investigation from the scheduler's observable state only:

* support      = declared worlds consistent with the probe outcomes observed so far;
* operations   = actions not yet completed; running actions keep their estimated
                 residual duration (estimate - elapsed, at least 1 ms) and charge 0
                 (already committed); actions whose guards are contradicted in every
                 support world and that have not started are dropped;
* deadline     = D - t for every support world; budget = cap - committed;
* resources    = declared pools, global tool slots and per-worker slots.

Every real continuation from this state is a policy of the residual model (running
actions correspond to launches at residual time 0), so the residual model's policy set
is a superset of the real one and every necessary statement the engine derives for it
holds for the real execution. The adapter then runs
``research.capacity_conditioned.Engine`` (level E by default; level B is the
"normalized information timing" ablation A4; level D the single-pass ablation A7) and
returns:

* ``status``          NO_CONTRADICTION | INFEASIBLE (rule) | UNSUPPORTED | NO_DEADLINE | DEADLINE_PASSED
* ``forced``          not-yet-launched actions the engine proves PRESENT in some support
                      world where they are not required (FORCE: their launch must precede
                      the first possible distinction, so it is common to the support):
                      necessary early (speculative) acquisitions;
* ``latest_start``    LATEST(w, o) for not-started actions, min over support worlds, as
                      absolute times (necessary latest-start windows);
* ``present``         per support world, the engine's necessary acquisition sets;
* proof metadata      engine level, facts, rounds, rules used, computation seconds.

These are necessary conditions only. The adapter never dispatches anything: the policy
chooses among physically legal actions and the executor re-checks causality, artifact
readiness, resource capacity and the hard budget before every dispatch.
"""

from __future__ import annotations

import time
from fractions import Fraction
from math import inf
from typing import Any

from .investigations import Investigation, to_capacity_problem


def _num(value) -> float | None:
    if value is None:
        return None
    try:
        v = value.at(0) if hasattr(value, "at") else value
    except Exception:  # noqa: BLE001
        return None
    if v == inf:
        return inf
    return float(v)


class Phase4Adapter:
    def __init__(self, inv: Investigation, *, capacities: dict[str, int], workers: int, per_worker: int | None,
                 level: str = "E", rounds: int = 20) -> None:
        self.inv = inv
        self.capacities = dict(capacities)
        self.workers = workers
        self.per_worker = per_worker
        self.level = level
        self.rounds = rounds
        self.calls = 0
        self.seconds = 0.0

    def analyze(self, *, t: float, deadline: float | None, status: dict[str, str], started: dict[str, float],
                support: list[int], committed: int, budget_cap: int | None,
                estimates: dict[str, float] | None = None) -> dict[str, Any]:
        began = time.perf_counter()
        self.calls += 1
        out: dict[str, Any] = {"level": self.level, "status": None, "forced": [], "latest_start": {},
                               "present": {}, "rule": None, "facts": 0, "rounds": 0, "operations": 0,
                               "support": list(support)}
        try:
            if deadline is None:
                out["status"] = "NO_DEADLINE"
                return out
            remaining = deadline - t
            if remaining <= 0:
                out["status"] = "DEADLINE_PASSED"
                return out
            inv = self.inv
            worlds = [inv.worlds[i] for i in support]
            if not worlds:
                out["status"] = "UNSUPPORTED"
                out["rule"] = "EMPTY_SUPPORT"
                return out
            by = inv.by_id()
            required_any = set().union(*(inv.required(w) for w in worlds))
            exclude = set()
            for aid, st in status.items():
                if st in ("done", "failed", "cancelled"):
                    exclude.add(aid)
                elif st == "pending" and aid not in required_any:
                    exclude.add(aid)  # contradicted everywhere: irrelevant now
            # Excluding a completed probe removes its guard entries (all support worlds agree on it).
            est = dict(estimates or {})
            durations = {}
            charges = {}
            for aid, a in by.items():
                base = est.get(aid, a.estimate)
                if status.get(aid) == "running":
                    durations[aid] = max(0.001, base - (t - started.get(aid, t)))
                    charges[aid] = 0
                else:
                    durations[aid] = base
            # Probes that already finished leave the model; a remaining action that depends
            # on a finished action has that dependency dropped by the conversion.
            remaining_budget = None if budget_cap is None else max(0, budget_cap - committed)
            problem = to_capacity_problem(inv, capacities=self.capacities, workers=self.workers,
                                          per_worker=self.per_worker, budget=remaining_budget,
                                          durations=durations, charges=charges, worlds=worlds,
                                          exclude=frozenset(exclude))
            errors = problem.model.errors()
            if errors:
                out["status"] = "UNSUPPORTED"
                out["rule"] = ",".join(errors)
                return out
            from ..research.capacity_conditioned import Engine

            q = Fraction(max(1, round(remaining * 1000)), 1000)
            engine = Engine(problem, (q,) * len(worlds), level=self.level, rounds=self.rounds).run()
            summary = engine.summary()
            names = [op.identity for op in problem.model.operations]
            out["operations"] = len(names)
            out["facts"] = summary["facts"]
            out["rounds"] = summary["rounds"]
            out["orders"] = summary["orders"]
            if summary["status"] == "INFEASIBLE":
                out["status"] = "INFEASIBLE"
                out["rule"] = summary["infeasible_rule"]
                return out
            out["status"] = "NO_CONTRADICTION"
            present = summary["present"]
            forced = set()
            latest: dict[str, float] = {}
            for k, w in enumerate(worlds):
                req = inv.required(w)
                ids = sorted(names[o] for o in present[k])
                out["present"][w.name] = ids
                for o in present[k]:
                    aid = names[o]
                    if aid not in req and status.get(aid) == "pending":
                        forced.add(aid)
                for o, aid in enumerate(names):
                    fact = engine.get("LATEST", k, o)
                    value = _num(fact["value"]) if fact else None
                    if value is not None and value != inf and status.get(aid) == "pending":
                        latest[aid] = min(latest.get(aid, inf), t + value)
            out["forced"] = sorted(forced)
            out["latest_start"] = {k: round(v, 6) for k, v in sorted(latest.items())}
            return out
        except (ValueError, KeyError, ZeroDivisionError) as exc:
            out["status"] = "UNSUPPORTED"
            out["rule"] = f"{type(exc).__name__}: {exc}"[:200]
            return out
        finally:
            spent = time.perf_counter() - began
            self.seconds += spent
            out["seconds"] = round(spent, 6)


def mechanism_profile(inv: Investigation, *, deadline: float, capacities: dict[str, int], workers: int,
                      per_worker: int | None, budget: int | None) -> dict[str, Any]:
    """Time-0 deductions at every engine level (activation diagnostics; offline)."""
    status = {a.id: "pending" for a in inv.actions}
    rows = {}
    for level in ("A", "B", "C", "D", "E"):
        adapter = Phase4Adapter(inv, capacities=capacities, workers=workers, per_worker=per_worker, level=level)
        r = adapter.analyze(t=0.0, deadline=deadline, status=status, started={},
                            support=list(range(len(inv.worlds))), committed=0, budget_cap=budget)
        rows[level] = {"status": r["status"], "rule": r["rule"], "forced": r["forced"],
                       "latest_windows": len(r["latest_start"]), "facts": r["facts"], "seconds": r["seconds"]}
    rows["capacity_conditioned_extra_forced"] = sorted(set(rows["E"]["forced"]) - set(rows["B"]["forced"]))
    rows["iterated_extra_forced"] = sorted(set(rows["E"]["forced"]) - set(rows["D"]["forced"]))
    return rows


def conditioned_separation(inv: Investigation, decisions: list[dict], *, capacities: dict[str, int], workers: int,
                           per_worker: int | None) -> dict[str, Any]:
    """Offline: does capacity-conditioned reasoning (level E) derive more than normalized
    information timing (level B) at the decision states actually reached?

    Re-runs the level-B adapter on each recorded observable state of a level-E run and
    compares forced acquisitions, latest-start windows and infeasibility. Runs after the
    rollout, so it never adds time to a measured execution.
    """
    level_b = Phase4Adapter(inv, capacities=capacities, workers=workers, per_worker=per_worker, level="B")
    compared, stronger, extra_forced, tighter, infeasible_only_e = 0, 0, set(), 0, 0
    for d in decisions or []:
        ded, state = d.get("deductions"), d.get("state")
        if not ded or not state or ded.get("level") != "E" or ded.get("status") not in ("NO_CONTRADICTION",
                                                                                         "INFEASIBLE"):
            continue
        b = level_b.analyze(t=d["t"], deadline=state["deadline"], status=state["status"], started=state["started"],
                            support=d["support"], committed=state["committed"], budget_cap=state["budget_cap"],
                            estimates=state["estimates"])
        compared += 1
        more = False
        if ded["status"] == "INFEASIBLE" and b["status"] != "INFEASIBLE":
            infeasible_only_e += 1
            more = True
        if ded["status"] == "NO_CONTRADICTION" and b["status"] == "NO_CONTRADICTION":
            extra = set(ded.get("forced", [])) - set(b.get("forced", []))
            if extra:
                extra_forced |= extra
                more = True
            for aid, v in (ded.get("latest_start") or {}).items():
                vb = (b.get("latest_start") or {}).get(aid)
                if vb is None or v < vb - 1e-9:
                    tighter += 1
                    more = True
        stronger += int(more)
    return {"epochs_compared": compared, "epochs_stronger_than_level_B": stronger,
            "forced_only_at_level_E": sorted(extra_forced), "tighter_latest_starts": tighter,
            "infeasible_only_at_level_E": infeasible_only_e, "strengthened": stronger > 0 if compared else None}
