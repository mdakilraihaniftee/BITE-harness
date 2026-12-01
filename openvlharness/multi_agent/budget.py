"""Concurrency-safe global and actor-local resource accounting."""

from __future__ import annotations

import threading
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

from .obligations import ToolBudgetView, ToolObligations


@dataclass(frozen=True)
class Reservation:
    granted: bool
    resource: str
    agent_id: str
    amount: int
    reason: str | None = None


class BudgetManager:
    """Atomically reserve model, tool, and communication resources."""

    def __init__(
        self,
        global_limits: dict[str, int],
        actor_limits: dict[str, dict[str, int]],
        event_sink: Callable[..., Any] | None = None,
    ) -> None:
        self.global_limits = dict(global_limits)
        self.actor_limits = {key: dict(value) for key, value in actor_limits.items()}
        self.global_used = {key: 0 for key in self.global_limits}
        self.actor_used = {
            actor: {key: 0 for key in limits}
            for actor, limits in self.actor_limits.items()
        }
        self.measured = {"generated_tokens": 0, "estimated_cost": None}
        # Accounting counters (per resource): refused reservations, and
        # reservations returned before the work was dispatched.
        self.rejected: dict[str, int] = {}
        self.released: dict[str, int] = {}
        self._lock = threading.Lock()
        self._event_sink = event_sink
        self._tool_contract: ToolObligations | None = None

    def begin_tool_contract(self, token: str, operations: dict[str, tuple[str, int]],
                            required: dict[int, frozenset[str]], eligible: frozenset[str], *,
                            protect: bool = True) -> bool:
        """Register one contract for the shared tool ledger and check initial solvency."""
        if (not token or not required or not eligible <= operations.keys()
                or any(not row <= operations.keys() for row in required.values())
                or any(type(amount) is not int or amount <= 0 for _, amount in operations.values())):
            raise ValueError("Invalid tool obligations")
        with self._lock:
            if self._tool_contract is not None:
                raise RuntimeError("A tool contract is already active on this ledger")
            contract = ToolObligations(token, dict(operations), dict(required), eligible, protect)
            if protect and not self._covers(contract, None, "", 0):
                return False
            self._tool_contract = contract
            return True

    def update_tool_contract(self, token: str, support: frozenset[int],
                             eligible: frozenset[str]) -> None:
        """Publish an observation revision before releasing further work."""
        with self._lock:
            contract = self._contract(token)
            if (contract.stopped or not support or not support <= contract.required.keys()
                    or not eligible <= contract.operations.keys()):
                raise ValueError("Invalid tool obligation revision")
            contract.required = {world: contract.required[world] for world in support}
            contract.eligible = eligible
            contract.revision += 1

    def tool_budget_view(self, token: str) -> ToolBudgetView:
        """Copy the planning projection without holding the lock during planning."""
        with self._lock:
            contract = self._contract(token)
            covered = frozenset(contract.pending | contract.paid)
            resource = "tool_calls"
            actor_total: dict[str, int] = {}
            actor_covered: dict[str, int] = {}
            for operation, (actor, amount) in contract.operations.items():
                actor_total[actor] = actor_total.get(actor, 0) + amount
                if operation in covered:
                    actor_covered[actor] = actor_covered.get(actor, 0) + amount
            cap = self.global_limits.get(resource)
            global_capacity = (cap - self.global_used[resource] + sum(actor_covered.values())
                               if cap is not None else sum(actor_total.values()))
            actors = []
            for actor, total in actor_total.items():
                cap = self.actor_limits.get(actor, {}).get(resource)
                capacity = (cap - self.actor_used[actor][resource] + actor_covered.get(actor, 0)
                            if cap is not None else total)
                actors.append((actor, capacity))
            return ToolBudgetView(contract.revision, global_capacity, tuple(actors), covered)

    def stop_tool_contract(self, token: str) -> None:
        with self._lock:
            self._contract(token).stopped = True

    def end_tool_contract(self, token: str) -> None:
        with self._lock:
            if self._contract(token).pending:
                raise RuntimeError("Tool reservations must drain before closing their contract")
            self._tool_contract = None

    def _contract(self, token: str) -> ToolObligations:
        contract = self._tool_contract
        if contract is None or contract.token != token:
            raise RuntimeError("Tool contract is no longer active")
        return contract

    def _covers(self, contract: ToolObligations, operation: str | None, actor: str, amount: int) -> bool:
        global_need, actor_need = contract.remaining(operation)
        resource = "tool_calls"
        global_limit = self.global_limits.get(resource)
        if global_limit is not None and self.global_used[resource] + amount + global_need > global_limit:
            return False
        if amount:
            actor_need[actor] = actor_need.get(actor, 0) + amount
        return all(resource not in self.actor_limits.get(owner, {})
                   or self.actor_used[owner][resource] + need <= self.actor_limits[owner][resource]
                   for owner, need in actor_need.items())

    def _tool_denial(self, actor: str, amount: int, token: str | None, operation: str | None) -> str | None:
        contract = self._tool_contract
        if token is not None:
            if contract is None or contract.token != token or contract.stopped or operation not in contract.eligible:
                return "stale_tool_operation"
            if contract.operations[operation] != (actor, amount):
                return "invalid_tool_operation"
            if operation in contract.pending or operation in contract.paid:
                return "duplicate_tool_operation"
        if contract is not None and contract.protect and not self._covers(contract, operation, actor, amount):
            return "contingent_budget"
        return None

    def reserve(self, agent_id: str, resource: str, amount: int = 1, *,
                contract_token: str | None = None, operation: str | None = None,
                snapshot_revision: int | None = None) -> Reservation:
        if type(amount) is not int or amount <= 0:
            raise ValueError("Budget reservation amount must be a positive integer")
        if (contract_token is None) != (operation is None) or (contract_token and resource != "tool_calls"):
            raise ValueError("A contract operation must identify a tool charge")
        with self._lock:
            contract = self._tool_contract
            stale_snapshot = (snapshot_revision is not None and contract is not None
                              and snapshot_revision != contract.revision)
            global_limit = self.global_limits.get(resource)
            actor_limit = self.actor_limits.get(agent_id, {}).get(resource)
            if (
                global_limit is not None
                and self.global_used.get(resource, 0) + amount > global_limit
            ):
                result = Reservation(False, resource, agent_id, amount, "global_limit")
            elif (
                actor_limit is not None
                and self.actor_used[agent_id].get(resource, 0) + amount > actor_limit
            ):
                result = Reservation(False, resource, agent_id, amount, "actor_limit")
            elif resource == "tool_calls" and (reason := self._tool_denial(agent_id, amount, contract_token, operation)):
                result = Reservation(False, resource, agent_id, amount, reason)
            else:
                if global_limit is not None:
                    self.global_used[resource] = (
                        self.global_used.get(resource, 0) + amount
                    )
                if actor_limit is not None:
                    self.actor_used[agent_id][resource] = (
                        self.actor_used[agent_id].get(resource, 0) + amount
                    )
                result = Reservation(True, resource, agent_id, amount)
                if contract_token is not None:
                    self._contract(contract_token).pending.add(operation)
                if contract is not None and resource == "tool_calls":
                    contract.revision += 1
            if not result.granted:
                self.rejected[resource] = self.rejected.get(resource, 0) + amount
            global_remaining = (
                global_limit - self.global_used.get(resource, 0)
                if global_limit is not None
                else None
            )
            actor_remaining = (
                actor_limit - self.actor_used.get(agent_id, {}).get(resource, 0)
                if actor_limit is not None
                else None
            )
        if self._event_sink:
            self._event_sink(
                agent_id,
                "BUDGET_UPDATED",
                {
                    "resource": resource,
                    "amount": amount,
                    "granted": result.granted,
                    "reason": result.reason,
                    "global_remaining": global_remaining,
                    "actor_remaining": actor_remaining,
                    **({"contract_token": contract_token, "operation": operation} if contract_token else {}),
                    **({"snapshot_revision": snapshot_revision, "snapshot_stale": stale_snapshot}
                       if snapshot_revision is not None else {}),
                },
                summary=(
                    f"Reserved {amount} {resource.replace('_', ' ')}."
                    if result.granted
                    else f"Denied {resource.replace('_', ' ')} reservation: {result.reason}."
                ),
                status="completed" if result.granted else "failed",
            )
        return result

    def settle_tool_operation(self, token: str, operation: str) -> bool:
        with self._lock:
            contract = self._contract(token)
            if contract.stopped or operation not in contract.eligible:
                return False
            contract.pending.remove(operation)
            contract.paid.add(operation)
            return True

    def release(self, agent_id: str, resource: str, amount: int = 1, *, reason: str = "not_dispatched",
                contract_token: str | None = None, operation: str | None = None) -> None:
        """Return a granted reservation whose work was never dispatched.

        Only for work that did not start (e.g. cancelled while queued). Work
        that was dispatched keeps its charge, including failed calls; this is
        the runtime's non-refundable cost policy.
        """
        if type(amount) is not int or amount <= 0:
            raise ValueError("Budget release amount must be a positive integer")
        if (contract_token is None) != (operation is None):
            raise ValueError("A contract release must identify a tool charge")
        with self._lock:
            contract = self._contract(contract_token) if contract_token is not None else None
            if contract is not None and (resource != "tool_calls" or operation not in contract.pending
                                         or contract.operations[operation] != (agent_id, amount)):
                raise RuntimeError("Only pending contract operations can be refunded")
            global_limit = self.global_limits.get(resource)
            actor_limit = self.actor_limits.get(agent_id, {}).get(resource)
            if global_limit is not None:
                if self.global_used.get(resource, 0) < amount:
                    raise RuntimeError(f"release of {amount} {resource} exceeds the reserved global amount")
            if actor_limit is not None:
                if self.actor_used[agent_id].get(resource, 0) < amount:
                    raise RuntimeError(f"release of {amount} {resource} exceeds {agent_id}'s reserved amount")
            # Validate both balances before mutating either: a rejected actor
            # release must not silently refund another actor's global charge.
            if global_limit is not None:
                self.global_used[resource] -= amount
            if actor_limit is not None:
                self.actor_used[agent_id][resource] -= amount
            if contract is not None:
                contract.pending.remove(operation)
            if self._tool_contract is not None and resource == "tool_calls":
                self._tool_contract.revision += 1
            self.released[resource] = self.released.get(resource, 0) + amount
            global_remaining = global_limit - self.global_used.get(resource, 0) if global_limit is not None else None
        if self._event_sink:
            self._event_sink(
                agent_id,
                "BUDGET_UPDATED",
                {"resource": resource, "amount": amount, "granted": True, "released": True,
                 "reason": reason, "global_remaining": global_remaining},
                summary=f"Released {amount} unused {resource.replace('_', ' ')} reservation.",
                status="completed",
            )

    def remaining(self, agent_id: str, resource: str) -> int | None:
        """Smallest remaining global/actor allowance for a resource (None = unlimited)."""
        with self._lock:
            values = []
            if resource in self.global_limits:
                values.append(
                    self.global_limits[resource] - self.global_used.get(resource, 0)
                )
            actor_limit = self.actor_limits.get(agent_id, {}).get(resource)
            if actor_limit is not None:
                values.append(
                    actor_limit - self.actor_used.get(agent_id, {}).get(resource, 0)
                )
            return min(values) if values else None

    def used(self, agent_id: str, resource: str) -> int:
        with self._lock:
            return self.actor_used.get(agent_id, {}).get(resource, 0)

    def record_usage(self, usage: dict[str, Any]) -> None:
        def token_total(value: Any) -> int:
            if not isinstance(value, dict):
                return 0
            total = 0
            for key, item in value.items():
                if key in {
                    "completion_tokens",
                    "output_tokens",
                    "generated_tokens",
                } and isinstance(item, int):
                    total += item
                elif isinstance(item, dict):
                    total += token_total(item)
            return total

        with self._lock:
            self.measured["generated_tokens"] += token_total(usage)

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "global": {
                    key: {
                        "limit": limit,
                        "used": self.global_used.get(key, 0),
                        "remaining": limit - self.global_used.get(key, 0),
                    }
                    for key, limit in self.global_limits.items()
                },
                "actors": {
                    actor: {
                        key: {
                            "limit": limit,
                            "used": self.actor_used[actor].get(key, 0),
                            "remaining": limit - self.actor_used[actor].get(key, 0),
                        }
                        for key, limit in limits.items()
                    }
                    for actor, limits in self.actor_limits.items()
                },
                "measured": dict(self.measured),
                "counters": {"rejected": dict(self.rejected), "released": dict(self.released)},
            }


class AgentBudgetGuard:
    def __init__(self, manager: BudgetManager, agent_id: str) -> None:
        self.manager = manager
        self.agent_id = agent_id
        # Optional per-call ceiling on model requests (e.g. one bounded
        # coordinator reassessment), applied on top of actor/global limits.
        self._call_cap: int | None = None
        self._call_used = 0

    def reserve(self, resource: str) -> bool:
        if resource == "model_requests" and self._call_cap is not None:
            if self._call_used >= self._call_cap:
                return False
            granted = self.manager.reserve(self.agent_id, resource).granted
            self._call_used += int(granted)
            return granted
        return self.manager.reserve(self.agent_id, resource).granted

    @contextmanager
    def capped(self, model_requests: int):
        """Limit the model requests one bounded call may use."""
        self._call_cap, self._call_used = max(0, model_requests), 0
        try:
            yield self
        finally:
            self._call_cap, self._call_used = None, 0
