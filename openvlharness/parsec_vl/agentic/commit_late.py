"""Bounded TIMED scheduling with independently verified conditional continuations."""

from __future__ import annotations

import math
import time
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass, replace
from fractions import Fraction

from ..research.capacity_conditioned import Engine
from ..research.capacity_joint_reference import search
from ..research.causal_capacity import dispatch_policy, verify_policy
from ..research.normalform_model import normalize, oracle
from .investigations import Investigation, to_capacity_problem
from .policies import BASELINES, Decision, Policy, TimedPolicyConfig, View
from .run_identity import fingerprint

INF = math.inf
TICK = 1000
MAX_CANDIDATES = 96
POLICY_STATES = 4000
Table = tuple[tuple[Fraction | float | int, ...], ...]


def duration_seconds(value: float) -> Fraction:
    """Round a declared positive duration up to the witness grid."""
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Witness durations must be finite and positive")
    return Fraction(math.ceil(Fraction(str(value)) * TICK), TICK)


def deadline_seconds(value: float) -> Fraction:
    """Round a deadline down so verification cannot admit a late completion."""
    return Fraction(math.floor(Fraction(str(value)) * TICK), TICK)


def timed_problem(inv: Investigation, durations: Mapping[str, float], *, capacities: dict,
                  workers: int, per_worker: int | None, budget: int | None):
    if (any(type(world.weight) is not int or world.weight <= 0 for world in inv.worlds)
            or any(type(action.charge) is not int or action.charge < 0 for action in inv.actions)
            or (budget is not None and (type(budget) is not int or budget < 0))):
        raise ValueError("The TIMED objective needs integer world weights, charges and budget")
    rounded = {action.id: duration_seconds(durations[action.id]) for action in inv.actions}
    return to_capacity_problem(inv, capacities=capacities, workers=workers, per_worker=per_worker,
                               budget=budget, dispatch="TIMED", durations=rounded)


@dataclass(frozen=True)
class Witness:
    starts: Table
    paid: tuple
    completion: tuple
    expected_charge: Fraction
    expected_completion: Fraction
    insurance_delay: Fraction

    @property
    def key(self) -> tuple:
        return self.expected_charge, self.expected_completion, -self.insurance_delay


def verify_witness(problem, starts: Table, deadline: Fraction) -> Witness | None:
    try:
        record = verify_policy(problem, starts, mode="mean")
    except ValueError:
        return None
    if max(record["observable_terminal_completion"], default=0) > deadline:
        return None
    model = problem.model
    masses = model.mass()
    insurance_delay = Fraction()
    for w, row in enumerate(starts):
        world = model.worlds[w]
        for i in record["paid"][w]:
            op = model.operations[i]
            if op.guard and any(row[p] + world.durations[p] > row[i] for p, _ in op.guard):
                insurance_delay += masses[w] * row[i]
    return Witness(starts, tuple(frozenset(row) for row in record["paid"]), record["completion"],
                   sum(m * charge[0] for m, charge in zip(masses, record["spend"], strict=True)),
                   sum(m * finish for m, finish in zip(masses, record["completion"], strict=True)),
                   insurance_delay)


def waiting_problem(problem):
    return replace(problem, model=replace(problem.model, operations=tuple(
        replace(op, speculative=False) if op.guard else op for op in problem.model.operations
    )))


def initial_witnesses(problem, deadline: Fraction) -> list[Witness]:
    candidates = []
    for order in ("protected", "critical", "information"):
        record = dispatch_policy(problem, order=order)
        if record["status"] == "CANDIDATE":
            witness = verify_witness(problem, record["starts"], deadline)
            if witness is not None:
                candidates.append(witness)
    return candidates


def capacity_free_witness(problem, deadline: Fraction) -> Witness | None:
    capacities, demands = problem.physical_resources()
    if any(sum(row[r] for row in demands) > cap for r, cap in enumerate(capacities)):
        return None
    normalized = normalize(problem.model, compact=True)
    record = oracle(normalized, (deadline,) * len(problem.model.worlds))
    if record["status"] != "FEASIBLE":
        return None
    return verify_witness(problem, record["original_starts"], deadline)


def structural_dates(problem, deadline: Fraction, level: str) -> tuple[dict, dict]:
    """Candidate dates from necessary facts for this deterministic model only."""
    engine = Engine(problem, (deadline,) * len(problem.model.worlds), level=level, rounds=4).run()
    summary = engine.summary()
    dates = {}
    for w in range(len(problem.model.worlds)):
        for i in summary["present"][w]:
            fact = engine.get("LATEST", w, i)
            if fact is not None:
                value = fact["value"]
                value = value.at(0) if hasattr(value, "at") else value
                if value != INF and value >= 0:
                    dates[w, i] = Fraction(value)
    return dates, {"status": summary["status"], "facts": summary["facts"], "latest_dates": len(dates),
                   "level": level, "basis": "declared witness durations"}


def improve_delays(problem, initial: Witness, deadline: Fraction, dates: dict) -> tuple[Witness, dict]:
    """Verify a finite set of edits to entire start tables, including joint edits."""
    model = problem.model
    best = initial
    checked = accepted = rejected = 0
    for _ in range(2):
        improved = False
        groups = defaultdict(set)
        epochs = defaultdict(set)
        for w, row in enumerate(best.starts):
            for i in best.paid[w]:
                op = model.operations[i]
                if op.guard and any(row[p] + model.worlds[w].durations[p] > row[i] for p, _ in op.guard):
                    groups[row[i], i].add((w, i))
                    epochs[row[i]].add((w, i))
        # An identical start for the same identity may be common across worlds. Move
        # all such starts together, including worlds where the action is required.
        for (start, i), group in groups.items():
            common = {(w, i) for w, row in enumerate(best.starts) if row[i] == start}
            group.update(common)
            epochs[start].update(common)
        base = best
        proposals = [(t, group) for (t, _), group in sorted(groups.items())]
        proposals += [(t, group) for t, group in sorted(epochs.items()) if len({i for _, i in group}) > 1]
        for start, group in proposals:
            if checked >= MAX_CANDIDATES:
                break
            events = {dates[key] for key in group if key in dates}
            for w, i in sorted(group):
                row, world = base.starts[w], model.worlds[w]
                events.add(deadline - world.durations[i])
                occupied = {row[j] for j in base.paid[w]} | {
                    row[j] + world.durations[j] for j in base.paid[w]
                }
                events.update(occupied)
                events.update(t - world.durations[i] for t in occupied)
            for candidate in sorted((t for t in events if start < t <= deadline), reverse=True):
                if checked >= MAX_CANDIDATES:
                    break
                checked += 1
                rows = [list(row) for row in base.starts]
                for w, i in sorted(group):
                    world, row = model.worlds[w], base.starts[w]
                    contradicted = any(row[p] + world.durations[p] <= candidate and world.outcomes[p] != want
                                       for p, want in model.operations[i].guard)
                    rows[w][i] = INF if contradicted else candidate
                witness = verify_witness(problem, tuple(map(tuple, rows)), deadline)
                if witness is None:
                    rejected += 1
                elif witness.key < best.key:
                    best = witness
                    accepted += 1
                    improved = True
        if not improved or checked >= MAX_CANDIDATES:
            break
    return best, {"verified_delay_checks": checked, "accepted_delay_improvements": accepted,
                  "rejected_delays": rejected}


def early_commit_witness(problem, late: Witness, deadline: Fraction) -> tuple[Witness, dict]:
    """Advance only matched speculative purchases while retaining every other start."""
    model = problem.model
    groups = defaultdict(set)
    for w, row in enumerate(late.starts):
        for i in late.paid[w]:
            if any(row[p] + model.worlds[w].durations[p] > row[i] for p, _ in model.operations[i].guard):
                groups[row[i], i].add((w, i))
    # Common starts are changed together. A subset would silently change history.
    for start, i in groups:
        groups[start, i].update((w, i) for w, row in enumerate(late.starts) if row[i] == start)
    best = late
    shifts = []
    checks = 0
    for (start, identity), group in sorted(groups.items()):
        if start == 0:
            continue
        dates = {0}
        for w, _ in group:
            row, world = best.starts[w], model.worlds[w]
            dates.update(row[j] + world.durations[j] for j in best.paid[w])
        for candidate in sorted(t for t in dates if t < start):
            if checks >= MAX_CANDIDATES:
                break
            checks += 1
            rows = [list(row) for row in best.starts]
            for w, i in group:
                rows[w][i] = candidate
            verified = verify_witness(problem, tuple(tuple(row) for row in rows), deadline)
            if verified is not None and verified.paid == late.paid:
                best = verified
                shifts.append({"action": model.operations[identity].identity, "early_s": float(candidate),
                               "late_s": float(start), "worlds": sorted(w for w, _ in group)})
                break
    return best, {"status": "VERIFIED_MATCHED_SHIFT" if shifts else "NO_FEASIBLE_TIMING_CONTRAST",
                  "checks": checks, "shifts": shifts,
                  "reason": None if shifts else ("verified resource/guard constraints prevented an earlier start"
                    if checks else "no speculative acquisition had an earlier candidate date")}


def charge_penalty(problem, deadline):
    weights = tuple(world.mass for world in problem.model.worlds)
    if any(type(weight) is not int or weight <= 0 for weight in weights):
        raise ValueError("Expected charge encoding requires positive integer world weights")
    total_weight = sum(weights)
    if problem.model.mass() != tuple(Fraction(weight, total_weight) for weight in weights):
        raise ValueError("Reference and witness use different world probabilities")
    return (max(deadline, 0) + 1) * total_weight


def witness_identity(witness: Witness | None) -> str | None:
    if witness is None:
        return None
    return fingerprint([[None if t == INF else str(Fraction(t)) for t in row] for row in witness.starts], 24)


def remaining_reservation(problem, witness: Witness, support: list[int], purchased: set[int]) -> int:
    """Reserve pathwise obligations once. Retried calls are fresh purchases."""
    model = problem.model
    return max((model.charge((model.worlds[w].required | witness.paid[w]) - purchased)[0]
                for w in support), default=0)


class CommitLatePolicy:
    def __init__(self, config: TimedPolicyConfig, inv: Investigation, *, capacities: dict,
                 workers: int, per_worker: int | None, settings) -> None:
        self.config = config
        self.inv = inv
        self.resources = {"capacities": capacities, "workers": workers, "per_worker": per_worker}
        self.fallback = Policy(BASELINES["B6R"], inv, **self.resources)
        self.settings = settings
        self.problem = None
        self.witness: Witness | None = None
        self.origin = 0.0
        self.compute_allowance = 0.0
        self.names: tuple[str, ...] = ()
        self.releases: dict[str, float] = {}
        self.probes = {a.id for a in inv.probes()}
        self.deadline = Fraction()
        self.mode = "UNINITIALIZED"
        self.reason: str | None = None
        self.initialization: dict = {}
        self.reserved_support: tuple = ()
        self.initial_witness: dict | None = None
        self.conditioned_witness: dict | None = None
        self.recovery_state: dict | None = None
        self.protected_paid: set[int] = set()
        self.counters = defaultdict(int)

    def invalidate(self, reason: str) -> None:
        if self.witness is not None:
            self.counters["witness_invalidated"] += 1
        self.witness = None
        self.releases.clear()
        self.mode = "PROTECTED_RECOVERY"
        self.reason = reason

    def protected_finish_at(self, aid: str) -> float | None:
        return self.releases.get(aid)

    def release_at(self, aid: str) -> float | None:
        # An early real probe may cancel a future acquisition after verification.
        # The remaining starts still follow their protected dates.
        return None if aid in self.probes else self.protected_finish_at(aid)

    def _cancel_observed_obligations(self, view: View) -> None:
        witness = self.witness
        candidates = {
            i for i, name in enumerate(self.names)
            if view.status[name] == "pending" and view.active(name) is False
            and any(i in witness.paid[w] for w in view.support)
        }
        model = self.problem.model
        conditioned = replace(self.problem, model=replace(model, worlds=tuple(model.worlds[w] for w in view.support)))
        proposed = tuple(tuple(INF if i in candidates else t for i, t in enumerate(witness.starts[w]))
                         for w in view.support)
        verified = verify_witness(conditioned, proposed, self.deadline)
        if verified is None:
            self.invalidate("OBSERVATION_REQUIRES_UNVERIFIED_CONTINUATION")
            return
        starts = list(witness.starts)
        paid = list(witness.paid)
        completion = list(witness.completion)
        for k, w in enumerate(view.support):
            starts[w], paid[w], completion[w] = verified.starts[k], verified.paid[k], verified.completion[k]
        self.witness = replace(verified, starts=tuple(starts), paid=tuple(paid), completion=tuple(completion))
        self.counters["early_cancellation_verified"] += len(candidates)

    def prepare(self, view: View, *, clock=None) -> None:
        if clock is not None:
            self.compute_allowance = float(self.settings.extra.get("compute_allowance_s", 0.0))
            if not math.isfinite(self.compute_allowance) or self.compute_allowance < 0:
                raise ValueError("Compute allowance must be finite and nonnegative")
        self._initialize(view)
        if clock is not None:
            self._protect_physical_origin(view, clock)
        if self.witness is not None:
            self.initial_witness = {"identity": witness_identity(self.witness),
                                    "expected_credits": float(self.witness.expected_charge),
                                    "expected_completion_s": self.origin + float(self.witness.expected_completion)}

    def _protect_physical_origin(self, view, clock):
        built = clock()
        timing = {"compute_started_s": view.t, "candidate_ready_s": built,
                  "compute_allowance_s": self.compute_allowance}
        self.initialization["physical_timing"] = timing
        if self.witness is None:
            return
        margin = self.initialization.get("margin_s", 0.0)
        original_deadline = view.deadline - self.settings.coordination_seconds - margin
        remaining = deadline_seconds(original_deadline - built)
        verified = verify_witness(self.problem, self.witness.starts, remaining)
        checked = clock()
        timing["verification_finished_s"] = checked
        if verified is None or checked + float(max(verified.completion)) > original_deadline:
            self.invalidate("COMPUTE_DELAY_INVALIDATED")
            return
        self.origin = checked
        self.deadline = deadline_seconds(original_deadline - checked)
        self.witness = verified
        timing["protected_origin_s"] = checked
        timing["relative_deadline_remaining_s"] = float(self.deadline)

    def _initialize(self, view: View) -> None:
        self.origin = view.t
        if view.deadline is None:
            self.invalidate("UNSUPPORTED_MODEL_NO_DEADLINE")
            return
        margin = float(self.settings.extra.get("commitment_margin_s", 0.0))
        if not math.isfinite(margin) or margin < 0:
            raise ValueError("Commitment margin must be finite and nonnegative")
        deadline = deadline_seconds(view.deadline - self.origin - self.settings.coordination_seconds
                                    - margin - self.compute_allowance)
        if deadline <= 0:
            self.invalidate("DEADLINE_ALREADY_MISSED" if view.t >= view.deadline else "FEASIBILITY_UNKNOWN")
            return
        self.deadline = deadline
        estimates = self.settings.extra.get("witness_durations_s", view.estimates)
        try:
            self.problem = timed_problem(self.inv, estimates, budget=view.budget_cap, **self.resources)
            self.problem.validate()
        except (KeyError, ValueError) as exc:
            self.initialization = {"model_error": str(exc)}
            self.invalidate("UNSUPPORTED_MODEL")
            return
        self.names = tuple(op.identity for op in self.problem.model.operations)
        self.initialization = {"dispatch_contract": "TIMED", "deadline_s": float(deadline),
                               "duration_basis": ("declared conservative vector"
                                                  if "witness_durations_s" in self.settings.extra else "nominal estimates"),
                               "durations_s": dict(zip(self.names,
                                                       map(float, self.problem.model.worlds[0].durations), strict=True)),
                               "margin_s": margin}
        if self.config.waiting_gate:
            waiting = initial_witnesses(waiting_problem(self.problem), deadline)
            if waiting:
                self.mode = "VERIFIED_WAITING"
                self.witness = min(waiting, key=lambda item: item.key)
                if self.config.early_commit:
                    self.initialization["early_commit"] = {"status": "NO_FEASIBLE_TIMING_CONTRAST",
                                                           "reason": "verified waiting has no insurance purchases"}
                self.counters["slack_aware_wait_selected"] += 1
                return
        candidates = initial_witnesses(self.problem, deadline)
        if self.config.structural_level:
            try:
                closure = capacity_free_witness(self.problem, deadline)
            except ValueError as exc:
                self.initialization["normal_form_status"] = str(exc)
            else:
                if closure is not None:
                    candidates.append(closure)
                    self.initialization["normal_form_status"] = "FEASIBLE_WITNESS"
        penalty = charge_penalty(self.problem, deadline)
        reference = search(self.problem, "expected", deadlines=(deadline,) * len(self.inv.worlds),
                           penalty=penalty, seconds=None, max_states=POLICY_STATES)
        self.initialization["bounded_search"] = {key: reference[key] for key in ("status", "states", "seconds")
                                                 if key in reference}
        if reference.get("starts") is not None:
            witness = verify_witness(self.problem, reference["starts"], deadline)
            self.initialization["bounded_search"]["incumbent"] = ("INVALID_WITNESS" if witness is None else
                "LIMIT_WITH_INCUMBENT" if reference["status"] == "LIMIT" else "VERIFIED_FEASIBLE")
            if witness is not None:
                candidates.append(witness)
        if not candidates:
            reason = "FEASIBILITY_UNKNOWN"
            if reference["status"] == "INFEASIBLE_PROVEN":
                if self.settings.extra.get("witness_model") == "empirical_p90":
                    reason = "EMPIRICAL_P90_MODEL_INFEASIBLE"
                elif "witness_durations_s" not in self.settings.extra:
                    reason = "PROVEN_INFEASIBLE"
            self.invalidate(reason)
            return
        self.witness = min(candidates, key=lambda item: item.key)
        dates = {}
        if self.config.structural_level:
            try:
                dates, deductions = structural_dates(self.problem, deadline, self.config.structural_level)
            except (ValueError, KeyError, ZeroDivisionError) as exc:
                deductions = {"status": "UNSUPPORTED_MODEL", "reason": str(exc)}
            self.initialization["deductions"] = deductions
        if self.config.delay_insurance:
            self.witness, changes = improve_delays(self.problem, self.witness, deadline, dates)
            self.initialization.update(changes)
        if self.config.early_commit:
            late_identity = witness_identity(self.witness)
            self.witness, early = early_commit_witness(self.problem, self.witness, deadline)
            self.initialization["early_commit"] = {**early, "late_witness": late_identity}
        self.mode = "VERIFIED_COMMIT_LATE"

    def decide(self, view: View) -> Decision:
        began = time.perf_counter()
        if self.mode == "UNINITIALIZED":
            self.prepare(view)
        if not view.support:
            self.invalidate("UNSUPPORTED_OBSERVATION_OUTCOME")
        if self.witness is not None:
            failed = any(view.status[a] == "failed" and a in self.inv.required(self.inv.worlds[w])
                         for a in self.names for w in view.support)
            if failed:
                self.invalidate("REQUIRED_EVIDENCE_UNAVAILABLE")
            elif any(view.status[a] == "running" and view.t >= stop
                     for a, stop in self.releases.items()):
                self.counters["duration_envelope_violation"] += 1
                self.invalidate("DURATION_ENVELOPE_VIOLATED")
        if self.witness is not None and view.outcomes and self.reserved_support != tuple(view.support):
            self._cancel_observed_obligations(view)
        if self.witness is None:
            return self._recover(view, began)

        witness = self.witness
        purchased = {i for i, name in enumerate(self.names) if name in view.started}
        reserve = remaining_reservation(self.problem, witness, view.support, purchased)
        if self.reserved_support and self.reserved_support != tuple(view.support):
            released = self.protected_paid - set().union(*(witness.paid[w] for w in view.support)) - purchased
            self.counters["cancelled_reservations"] += len(released)
        self.reserved_support = tuple(view.support)
        self.protected_paid = set().union(*(witness.paid[w] for w in view.support))
        selected, wakes = [], []
        for i, name in enumerate(self.names):
            if i in purchased:
                if view.status[name] == "running":
                    wakes.append(self.releases[name])
                continue
            dates = {witness.starts[w][i] for w in view.support}
            if min(dates) == INF:
                continue
            when = self.origin + float(min(dates))
            if when > view.t:
                wakes.append(when)
                continue
            if len(dates) != 1 or not view.ready(name) or view.active(name) is False:
                self.invalidate("WITNESS_OBSERVATION_OR_ARTIFACT_UNAVAILABLE")
                break
            stop = self.origin + float(dates.pop() + self.problem.model.worlds[0].durations[i])
            if stop <= view.t:
                self.invalidate("PROTECTED_START_MISSED")
                break
            selected.append((name, view.active(name) is None, "verified_timed_start"))
            self.releases[name] = stop
            wakes.append(stop)
        if self.witness is None:
            return self._recover(view, began)
        if view.budget_cap is not None and view.committed + reserve > view.budget_cap:
            return self._budget_recovery(view, began, reserve, "RESERVATION_EXCEEDS_REMAINING_BUDGET")
        indices = {i for i, name in enumerate(self.names) if any(a == name for a, _, _ in selected)}
        charge_due = sum(self.inv.by_id()[a].charge for a, _, _ in selected)
        after = remaining_reservation(self.problem, witness, view.support, purchased | indices)
        if view.budget_cap is not None and view.committed + charge_due + after > view.budget_cap:
            return self._budget_recovery(view, began, after, "JOINT_COMMITMENT_EXCEEDS_BUDGET")
        weights = self.problem.model.worlds
        mass = sum(weights[w].mass for w in view.support)
        residual = sum(weights[w].mass * self.problem.model.charge(witness.paid[w] - purchased)[0]
                       for w in view.support) / mass
        self.conditioned_witness = {"identity": witness_identity(witness), "support": list(view.support),
                                    "committed_credits": view.committed, "reservation_credits": reserve,
                                    "expected_residual_credits": residual,
                                    "expected_completion_s": self.origin + float(witness.expected_completion),
                                    "cancelled_insurance": self.counters["cancelled_reservations"]}
        self.counters["verified_epochs"] += 1
        self.counters["insurance_purchases_planned"] += sum(spec for _, spec, _ in selected)
        return Decision(selected, {"t": view.t, "support": list(view.support), "observations": dict(view.outcomes),
                                   "timed_mode": self.mode, "witness_status": "FEASIBLE_WITNESS",
                                   "scheduler_seconds": time.perf_counter() - began,
                                   "reason_codes": ["VERIFIED_WITNESS"], "planning": self.initialization,
                                   "reservation": reserve, "reservation_after_dispatch": after,
                                   "charge_due": charge_due, "committed": view.committed},
                        min(wakes, default=None))

    def _budget_recovery(self, view: View, began: float, reservation: int, reason: str) -> Decision:
        self.recovery_state = {"t": view.t, "committed": view.committed, "budget": view.budget_cap,
                               "reservation": reservation, "support": list(view.support),
                               "status": dict(view.status), "running": dict(view.worker_inflight)}
        self.invalidate(reason)
        return self._recover(view, began)

    def _recover(self, view: View, began: float) -> Decision:
        self.counters["fallback"] += 1
        decision = self.fallback.decide(view) if view.support else Decision([], {"reason_codes": ["MODEL_MISMATCH"]})
        spent = view.committed
        selected = []
        chosen = set()
        for aid, speculative, reason in decision.selected:
            if aid in chosen:
                self.counters["duplicate_fallback_refused"] += 1
                continue
            charge = self.inv.by_id()[aid].charge
            if view.budget_cap is not None and spent + charge > view.budget_cap:
                self.counters["unsafe_fallback_refused"] += 1
                continue
            spent += charge
            selected.append((aid, speculative, reason))
            chosen.add(aid)
        decision.selected = selected
        decision.trace.update({"timed_mode": self.mode, "witness_status": self.reason,
                               "planning": self.initialization, "reservation": 0, "recovery_state": self.recovery_state,
                               "scheduler_seconds": time.perf_counter() - began})
        return decision

    def summary(self) -> dict:
        return {**self.fallback.summary(), "timed": dict(self.counters), "timed_mode": self.mode,
                "witness_status": "FEASIBLE_WITNESS" if self.witness else self.reason,
                "witness_expected_charge": float(self.witness.expected_charge) if self.witness else None,
                "witness_expected_completion_s": float(self.witness.expected_completion) if self.witness else None,
                "initial_witness": self.initial_witness, "conditioned_witness": self.conditioned_witness,
                "planning": self.initialization}
