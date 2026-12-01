"""A finite declaration of future tool obligations, guarded by the ledger lock."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ToolBudgetView:
    """Budget coordinates after removing unrelated usage, with covered IDs."""

    revision: int
    global_capacity: int
    actor_capacities: tuple[tuple[str, int], ...]
    covered: frozenset[str]


@dataclass
class ToolObligations:
    token: str
    operations: dict[str, tuple[str, int]]
    required: dict[int, frozenset[str]]
    eligible: frozenset[str]
    protect: bool
    pending: set[str] = field(default_factory=set)
    paid: set[str] = field(default_factory=set)
    stopped: bool = False
    revision: int = 0

    def remaining(self, proposed: str | None) -> tuple[int, dict[str, int]]:
        covered = self.paid | self.pending
        if proposed is not None:
            covered.add(proposed)
        global_max = 0
        actor_max: dict[str, int] = {}
        for required in self.required.values():
            actor_sum: dict[str, int] = {}
            for operation in required - covered:
                actor, amount = self.operations[operation]
                actor_sum[actor] = actor_sum.get(actor, 0) + amount
            global_max = max(global_max, sum(actor_sum.values()))
            for actor, amount in actor_sum.items():
                actor_max[actor] = max(actor_max.get(actor, 0), amount)
        return global_max, actor_max
