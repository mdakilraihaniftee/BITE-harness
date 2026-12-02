"""Finite explicit-world single-revelation graphs for the offline closure study."""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class TailOperation:
    name: str
    duration: int | Fraction
    charge: int | Fraction = 1
    parents: tuple[int, ...] = ()
    gated: bool = False
    early: bool = False
    pool: int = 0
    actor: int = 0


@dataclass(frozen=True)
class TailWorld:
    weight: int | Fraction
    required: frozenset[int]


@dataclass(frozen=True)
class TailGraph:
    name: str
    operations: tuple[TailOperation, ...]
    worlds: tuple[TailWorld, ...]
    charge_weight: int | Fraction = 0
    workers: int | None = None
    capacities: tuple[int, ...] | None = None
    budgets: tuple[int | Fraction, ...] | None = None

    @property
    def tau(self):
        return self.operations[0].duration

    def probabilities(self):
        total = sum(Fraction(w.weight) for w in self.worlds)
        return tuple(Fraction(w.weight) / total for w in self.worlds)

    def charge(self, operations):
        ops = [self.operations[i] for i in operations]
        actors = len(self.budgets) - 1 if self.budgets else max(o.actor for o in self.operations) + 1
        return (sum(o.charge for o in ops), *(sum(o.charge for o in ops if o.actor == a) for a in range(actors)))

    def errors(self, *, loose=True, ample=True):
        if not self.operations or not self.worlds:
            return ("EMPTY_GRAPH_OR_SUPPORT",)
        errors = []
        ops = self.operations
        if len({op.name for op in ops}) != len(ops):
            errors.append("DUPLICATE_IDENTITY")
        exact = (int, Fraction)
        if type(self.charge_weight) not in exact or self.charge_weight < 0:
            errors.append("INVALID_CHARGE_WEIGHT")
        for i, operation in enumerate(ops):
            if (type(operation.duration) not in exact or operation.duration <= 0
                    or type(operation.charge) not in exact or operation.charge < 0
                    or type(operation.actor) is not int or operation.actor < 0
                    or type(operation.pool) is not int or operation.pool < 0):
                errors.append("INVALID_OPERATION")
            if (len(set(operation.parents)) != len(operation.parents)
                    or any(type(j) is not int or not 0 <= j < i for j in operation.parents)):
                errors.append("DEPENDENCIES_NOT_TOPOLOGICAL")
            if operation.early and not operation.gated:
                errors.append("EARLY_ON_UNGATED_OPERATION")
        if ops[0].parents or ops[0].gated:
            errors.append("REVEAL_NOT_AN_UNGATED_ROOT")
        for world in self.worlds:
            if (type(world.weight) not in exact or world.weight <= 0 or 0 not in world.required
                    or any(type(i) is not int or not 0 <= i < len(ops) for i in world.required)):
                errors.append("INVALID_WORLD")
                continue
            if any(not set(ops[i].parents) <= world.required for i in world.required):
                errors.append("REQUIREMENTS_NOT_DEPENDENCY_CLOSED")
            if any(not o.gated and i not in world.required for i, o in enumerate(ops)):
                errors.append("UNGATED_NONCOMMON_OPERATION")
        if set().union(*(w.required for w in self.worlds)) != set(range(len(ops))):
            errors.append("NEVER_REQUIRED_OPERATION")
        if errors:
            return tuple(dict.fromkeys(errors))
        if self.workers is not None:
            if type(self.workers) is not int or self.workers <= 0:
                errors.append("INVALID_WORKERS")
            elif ample and self.workers < len(ops):
                errors.append("UNVERIFIED_AMPLE_WORKERS")
        if self.capacities is not None:
            if any(type(k) is not int or k <= 0 for k in self.capacities) or max(o.pool for o in ops) >= len(self.capacities):
                errors.append("INVALID_POOLS")
            elif ample and any(sum(o.pool == p for o in ops) > c for p, c in enumerate(self.capacities)):
                errors.append("UNVERIFIED_AMPLE_POOLS")
        if self.budgets is not None:
            if (len(self.budgets) <= max(o.actor for o in ops) + 1
                    or any(type(b) not in exact or b < 0 for b in self.budgets)):
                errors.append("INVALID_BUDGET")
            elif loose:
                permissions = {i for i,o in enumerate(ops) if o.early}
                if any(c > b for world in self.worlds for c,b in
                       zip(self.charge(world.required | permissions), self.budgets, strict=True)):
                    errors.append("BINDING_OR_UNVERIFIED_BUDGET")
        return tuple(errors)
