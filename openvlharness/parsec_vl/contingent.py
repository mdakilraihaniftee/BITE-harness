"""Opt-in host-declared conditional plans executed through PARSEC-VL."""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, replace
from math import isfinite
from queue import Empty, Queue
from time import monotonic, perf_counter
from uuid import uuid4

from .contingent_decision import Prospect, probe_prediction, rank_prefixes
from .conditional_rollout import BatchSpace, Planning, select
from .dag import Task, TaskStatus
from .plans import SPECULATION_SAFE, ActionPlan, Branch, PlanAction, PlanLimits, validate_plan
from .research.matched_reference import MatchedReference
from .research.reference import FAIL, Instance, Operation, Scenario, State

POLICIES = ("wait", "legacy", "static", "posterior", "lookahead", "protected", "rollout")


@dataclass(frozen=True)
class ConditionalAction:
    actor: str
    action: PlanAction
    estimate: float
    guards: tuple[tuple[str, str], ...] = ()
    speculate: bool = False
    probe: bool = False


@dataclass(frozen=True)
class ConditionalWorld:
    weight: int
    outcomes: Mapping[str, str]


@dataclass
class ContingentReport:
    status: str
    observations: dict[str, str]
    evidence: dict[str, dict]
    events: list[dict]
    tasks: list[dict]
    answer_seconds: float
    drain_seconds: float
    planning_seconds: float


@dataclass
class _Invocation:
    task: Task
    prepared: dict
    context: object
    offered: float
    local_result: object = None


def _validate(actions, worlds, runtimes, token, limits):
    by_id = {}
    branches = {}
    probes = {item.action.action_id for item in actions if item.probe}
    if not actions or not worlds or len(actions) > limits.max_actions:
        raise ValueError("Invalid conditional graph size")
    for world in worlds:
        if (type(world.weight) is not int or world.weight <= 0 or world.outcomes.keys() != probes
                or set(world.outcomes.values()) - {"ok", "failed"}):
            raise ValueError("Every world must declare all binary probe outcomes")
    for item in actions:
        action = item.action
        if (action.action_id in by_id or item.actor not in runtimes
                or not isfinite(item.estimate) or item.estimate <= 0
                or action.expect not in {None, "text", "image", "detections"}
                or (item.probe and (item.guards or not action.expect))
                or (item.speculate and (not item.guards or action.tool not in SPECULATION_SAFE))
                or any(parent not in by_id or by_id[parent].actor != item.actor for parent in action.depends_on)
                or any(source not in by_id or source not in probes or value not in {"ok", "failed"}
                       for source, value in item.guards)
                or len(dict(item.guards)) != len(item.guards)):
            raise ValueError(f"Invalid conditional action {action.action_id}")
        by_id[action.action_id] = item
        if item.actor not in branches:
            branches[item.actor] = Branch(f"{token}.{item.actor}", "declared", [], origin_type="host")
        branches[item.actor].actions.append(action)
    for actor, branch in branches.items():
        runtime = runtimes[actor]
        images = runtime.memory.state.images
        available = set(images.registry) | set(images.alias_to_ref or {})
        validate_plan(ActionPlan(token, actor, "host", [branch]), runtime.agent.capabilities, available, limits)
    required = {}
    for index, world in enumerate(worlds):
        row = frozenset(key for key, item in by_id.items()
                        if all(world.outcomes[source] == value for source, value in item.guards))
        if any(set(by_id[key].action.depends_on) - row for key in row):
            raise ValueError("Every required operation needs all of its prerequisites")
        required[index] = row
    return by_id, branches, required


class ContingentExecutor:
    def __init__(self, scheduler, runtimes, *, policy="lookahead", call_penalty=0.25,
                 limits=PlanLimits(), planning=None, evaluator=None):
        if (scheduler.budget is None or policy not in POLICIES
                or not isfinite(call_penalty) or call_penalty < 0):
            raise ValueError("Conditional execution requires a shared ledger and valid policy")
        self.scheduler = scheduler
        self.runtimes = runtimes
        self.policy = policy
        self.call_penalty = call_penalty
        self.limits = limits
        self.planning = planning or Planning()
        self.evaluator = evaluator
        if policy in {"protected", "rollout"} and (scheduler.necessary_slot_reserve or scheduler.speculative_limits):
            raise ValueError("Shared rollout requires unmodified scheduler worker and pool capacities")

    def execute(self, actions: Sequence[ConditionalAction],
                worlds: Sequence[ConditionalWorld]) -> ContingentReport:
        return _Execution(self, tuple(actions), tuple(ConditionalWorld(w.weight, dict(w.outcomes)) for w in worlds)).run()


class _Execution:
    def __init__(self, executor, actions, worlds):
        self.executor = executor
        self.scheduler = executor.scheduler
        self.manager = self.scheduler.budget.manager
        self.token = f"{self.scheduler.run_id}.conditional.{uuid4().hex}"
        self.worlds = worlds
        self.weights = tuple(w.weight for w in worlds)
        self.actions, self.branches, self.required = _validate(
            actions, worlds, executor.runtimes, self.token, executor.limits)
        self.keys = tuple(self.actions)
        self.index = {key: index for index, key in enumerate(self.keys)}
        self.pools = {key: self._runtime(key).pool(item.action) for key, item in self.actions.items()}
        if set(self.pools.values()) - self.scheduler.pools.capacities.keys():
            raise ValueError("A conditional action requires an unconfigured resource pool")
        self.pool_ids = {pool: index for index, pool in enumerate(self.scheduler.pools.capacities)}
        self.contexts = {actor: runtime.context(False) for actor, runtime in executor.runtimes.items()}
        self.support = tuple(self.required)
        self.observations = {}
        self.events = []
        self.attempts = []
        self.pending = {}
        self.private = {}
        self.visible = set()
        self.denied = set()
        self.finished = Queue()
        self.failure = None
        self.plan_seconds = 0.0
        self.budget_revision = None
        if executor.policy != "legacy":
            self._build_planning_model()

    def _runtime(self, key):
        return self.executor.runtimes[self.actions[key].actor]

    def _event(self, kind, **payload):
        self.events.append({"event": kind, "seconds": monotonic() - self.started, **payload})

    def _active(self, key):
        guard = self.actions[key].guards
        if any(source in self.observations and self.observations[source] != value for source, value in guard):
            return False
        if all(source in self.observations for source, _ in guard):
            return True
        return None if any(key in self.required[world] for world in self.support) else False

    def _eligible(self):
        return frozenset(key for key, item in self.actions.items()
                         if self._active(key) is True or (item.speculate and self._active(key) is None))

    def _occupied(self, selected):
        return Counter(self.pools[key] for key in (*self.pending, *selected))

    def _build_planning_model(self):
        self.actor_ids = tuple(dict.fromkeys(item.actor for item in self.actions.values()))
        self.nominal = tuple(max(1, round(self.actions[key].estimate * 1000)) for key in self.keys)
        self.model_ops = tuple(
            Operation(key, self.pool_ids[self.pools[key]], self.actor_ids.index(item.actor), 1,
                      tuple(self.index[dep] for dep in item.action.depends_on),
                      tuple((self.index[probe], value) for probe, value in item.guards),
                      item.speculate, not item.probe)
            for key, item in self.actions.items()
        )
        self.model_worlds = tuple(Scenario(world.weight, self.nominal,
                                           tuple(world.outcomes.get(key, "ok") for key in self.keys))
                                  for world in self.worlds)

    def _planning_frame(self):
        view = self.manager.tool_budget_view(self.token)
        self.budget_revision = view.revision
        capacities = dict(view.actor_capacities)
        instance = Instance(self.token, "host", self.model_ops, self.model_worlds,
                            tuple(self.scheduler.pools.capacities.values()), self.scheduler.workers,
                            view.global_capacity, tuple(capacities[actor] for actor in self.actor_ids),
                            round(self.executor.call_penalty * 1000))
        # Keep estimated residuals nonnegative even when a tool exceeds its
        # nominal duration. Real completion timestamps never narrow support.
        now = monotonic()
        starts, outcomes = [], []
        for key in self.keys:
            pending = self.pending.get(key)
            if pending is not None:
                age = min(self.nominal[self.index[key]] - 1, round((now - pending.offered) * 1000))
                starts.append(-age)
                outcomes.append(None)
            elif key in view.covered:
                starts.append(0)
                private = self.private.get(key)
                bad = private is not None and (private.task.status is not TaskStatus.COMPLETED or (
                    private.local_result is not None and not self._runtime(key).satisfied(
                        self.actions[key].action, private.local_result)))
                outcomes.append(self.observations.get(key, FAIL if bad else "ok"))
            else:
                starts.append(None)
                outcomes.append(None)
        state = State(0, tuple(starts), tuple(outcomes), self.support)
        model = MatchedReference(instance, adopted=True, invariant=True, supported_guards=True)
        space = BatchSpace(model, state, exclude={self.index[key] for key in self.denied})
        return model, state, space

    def _choose(self):
        frame = self._planning_frame() if self.executor.policy != "legacy" else None
        if self.executor.policy in {"protected", "rollout"}:
            model, state, space = frame
            config = self.executor.planning
            if self.executor.policy == "protected":
                config = replace(config, evaluate=False)
            decision = select(model, state, config, space=space, evaluator=self.executor.evaluator)
            self._event("rollout_decision", revision=self.budget_revision, running=len(self.pending),
                        support=list(self.support), **asdict(decision))
            return [self.keys[i] for i in decision.batch]
        selected = []
        occupied = self._occupied(selected)
        ready = [key for key, item in self.actions.items()
                 if key not in self.pending and key not in self.private and key not in self.visible
                 and key not in self.denied and all(parent in self.visible for parent in item.action.depends_on)]

        def add(key, speculative=False):
            pool = self.pools[key]
            reserve = self.scheduler.necessary_slot_reserve if speculative else 0
            if (occupied[pool] < self.scheduler.pools.capacities[pool]
                    and len(self.pending) + len(selected) < self.scheduler.workers - reserve
                    and (not speculative or self.scheduler.speculative_limits.get(pool, 1) > 0)
                    and affordable(key)):
                selected.append(key)
                occupied[pool] += 1

        def affordable(key):
            return frame is None or frame[2].allows(tuple(self.index[k] for k in (*selected, key)))

        for key in ready:
            if self._active(key) is True:
                add(key)
        if self.executor.policy == "wait":
            return selected
        optional = [key for key in ready if (self.actions[key].speculate and self._active(key) is None
                                             and affordable(key))]
        if self.executor.policy == "legacy":
            for key in optional:
                add(key, speculative=True)
            return selected
        probe_keys = [key for key in (*self.pending, *selected) if self.actions[key].probe]
        report_time = monotonic()

        def remaining(key):
            call = self.pending.get(key)
            return max(0.0, self.actions[key].estimate - (report_time - call.offered if call else 0.0))

        support = tuple(self.required) if self.executor.policy == "static" else self.support
        prospects = [
            Prospect(self.index[key], self.pool_ids[self.pools[key]], self.actions[key].estimate, 1,
                     max((remaining(probe) for probe, _ in self.actions[key].guards
                          if probe not in self.observations), default=0.0),
                     frozenset(world for world in support if key in self.required[world]))
            for key in optional
        ]
        prediction = None
        if self.executor.policy == "lookahead":
            prediction = probe_prediction(
                tuple(self.index[key] for key in probe_keys), support,
                lambda world, probe: self.worlds[world].outcomes[self.keys[probe]],
                lambda probe: remaining(self.keys[probe]))
        for index in rank_prefixes(prospects, support, self.weights, self.executor.call_penalty, next_probe=prediction,
                                  slots={self.pool_ids[pool]: cap - occupied[pool]
                                         for pool, cap in self.scheduler.pools.capacities.items()}):
            add(self.keys[index], speculative=True)
        return selected

    def _submit(self, keys):
        batch = []
        for key in keys:
            item = self.actions[key]
            runtime, action = self._runtime(key), item.action
            active_context = self.contexts[item.actor]
            speculative = self._active(key) is None
            context = runtime.context(True) if speculative else active_context
            args = runtime.bind(action, active_context)
            if isinstance(args, str):
                self.failure = f"{key}: {args}"
                return
            prepared = runtime.prepare(action, args, context, f"{self.token}.{key}")
            if prepared["failure"] is not None:
                self.failure = f"{key}: preparation_failed"
                return
            meta = {"plan_id": self.token, "action_id": key, "branch_id": self.branches[item.actor].branch_id,
                    "speculative": speculative, "tool_contract": self.token, "tool_operation": key,
                    "on_finish": self.finished.put}
            if self.budget_revision is not None:
                meta["budget_snapshot_revision"] = self.budget_revision
            if not speculative:
                runtime.on_submit(action, prepared, meta)
            task = Task(f"{self.token}.{key}.{len(self.attempts) + len(batch)}", action.tool,
                        body=lambda _, rt=runtime, a=action, p=prepared, c=context: rt.backend(a, p, c),
                        run_id=self.scheduler.run_id, agent_id=item.actor, resource_type=self.pools[key],
                        estimated_cost=item.estimate, metadata=meta)
            batch.append((key, _Invocation(task, prepared, context, monotonic())))
        self.scheduler.submit(call.task for _, call in batch)
        for key, call in batch:
            self.pending[key] = call
            self.attempts.append(call.task.task_id)
            self._event("offered", action=key, speculative=call.task.metadata["speculative"])

    def _publish(self, key, call):
        item = self.actions[key]
        result = call.local_result
        if call.task.status is not TaskStatus.COMPLETED:
            self.failure = f"{key}: {call.task.failure_reason}"
            return
        runtime = self._runtime(key)
        context = self.contexts[item.actor]
        announce = {"plan_id": self.token, "action_id": key, "branch": self.branches[item.actor], "task": call.task}
        if call.task.metadata["speculative"]:
            result = runtime.adopt(item.action, call.prepared, call.task.result, result, context, announce)
        else:
            result = runtime.commit(item.action, call.prepared, call.task.result, context, announce)
        satisfied = runtime.satisfied(item.action, result)
        if not result.ok or (not item.probe and not satisfied):
            self.failure = f"{key}: required_result_failed"
            return
        context.results[key] = result
        self.visible.add(key)
        self._event("published", action=key, adopted=call.task.metadata["speculative"])
        if item.probe:
            self.observations[key] = "ok" if satisfied else "failed"

    def _receive(self):
        batch = [self.finished.get()]
        while True:
            try:
                batch.append(self.finished.get_nowait())
            except Empty:
                break
        observed = dict(self.observations)
        for task in sorted(batch, key=lambda item: (item.timing.get("finish_time", 0), item.sequence)):
            key = task.metadata["action_id"]
            call = self.pending.pop(key)
            if task.status in (TaskStatus.CANCELLED, TaskStatus.FAILED) and not task.timing.get("budget_charged"):
                self._event("undispatched", action=key, reason=task.failure_reason)
                if task.metadata["speculative"]:
                    if self._active(key) is not True:
                        self.denied.add(key)
                    continue
            if not task.metadata["speculative"]:
                self._publish(key, call)
            else:
                if task.status is TaskStatus.COMPLETED and self._active(key) is not False:
                    call.local_result = self._runtime(key).commit(self.actions[key].action, call.prepared, task.result, call.context)
                self.private[key] = call
                self._event("private_result", action=key, status=task.status.value)
            if self.failure:
                return
        if self.observations != observed:
            self.support = tuple(world for world in self.support if all(
                self.worlds[world].outcomes[key] == value for key, value in self.observations.items()))
            if not self.support:
                self._event("observation", outcomes=dict(self.observations), support=[])
                self.failure = "observation_outside_support"
                return
            self.denied.clear()
            self.manager.update_tool_contract(self.token, frozenset(self.support), self._eligible())
            self._event("observation", outcomes=dict(self.observations), support=list(self.support))
            self.scheduler.cancel(call.task.task_id for key, call in self.pending.items() if self._active(key) is False)
        for key in tuple(self.private):
            if key not in self.visible and self._active(key) is True:
                self._publish(key, self.private[key])
                if self.failure:
                    return

    def run(self):
        self.started = monotonic()
        opened = self.manager.begin_tool_contract(
            self.token, {key: (item.actor, 1) for key, item in self.actions.items()}, self.required, self._eligible(),
            protect=self.executor.policy != "legacy")
        if not opened:
            return ContingentReport("initial_budget_infeasible", {}, {}, [], [], 0, 0, 0)
        try:
            while self.failure is None and any(self.required[w] - self.visible for w in self.support):
                began = perf_counter()
                keys = self._choose()
                self.plan_seconds += perf_counter() - began
                if (self.executor.policy in {"protected", "rollout"} and self.pending
                        and not self.finished.empty()):
                    self._event("planning_observation_arrived", revision=self.budget_revision)
                    self._receive()
                    continue
                if keys:
                    self._submit(keys)
                if self.failure is None:
                    if self.pending:
                        self._receive()
                    else:
                        self.failure = "no_admissible_action"
            answer = monotonic() - self.started
        finally:
            self.manager.stop_tool_contract(self.token)
            self.scheduler.cancel(self.attempts)
            self.scheduler.wait(self.attempts)
            self.scheduler.wait_drained(self.attempts)
            self.manager.end_tool_contract(self.token)
        records = {row["task_id"]: row for row in self.scheduler.records()}
        evidence = {actor: {key: result.data for key, result in context.results.items()}
                    for actor, context in self.contexts.items()}
        return ContingentReport(self.failure or "completed", self.observations, evidence, self.events,
                                [records[tid] for tid in self.attempts], answer, monotonic() - self.started,
                                self.plan_seconds)
