"""Explicit dependency and information classes layered on the archived solver."""

from __future__ import annotations

from dataclasses import replace

from .reference import FAIL, Reference


class MatchedReference(Reference):
    """Require adoption when configured and use timing-neutral instances for matching.

    Timings and completion order are retained in the state. In the invariant
    class, they are functions of past dispatches and declared durations, so
    neither observation identifies a world beyond its reported outcomes.
    """

    def __init__(self, instance, *, adopted=False, invariant=False, supported_guards=False, root_only=False):
        super().__init__(instance)
        if invariant and any(world.durations != instance.scenarios[0].durations for world in instance.scenarios):
            raise ValueError("Outcome matching requires world-invariant operation durations")
        self.adopted = adopted
        self.invariant = invariant
        self.supported_guards = supported_guards
        self.root_only = root_only

    def activation(self, i, state):
        active = super().activation(i, state)
        if active is None and self.supported_guards and all(i not in self.required[w] for w in state.support):
            return False
        return active

    def ready(self, state):
        ready = []
        for i, operation in enumerate(self.ops):
            if state.start[i] is not None:
                continue
            active = self.activation(i, state)
            if active is False or (active is None and (not operation.speculative
                                                       or (self.root_only and state.time != 0))):
                continue
            if any(state.observed[d] is None or (
                state.observed[d] == FAIL and (not self.supported_guards or self.ops[d].must_succeed)
            ) or (self.adopted and self.activation(d, state) is not True) for d in operation.dependencies):
                continue
            ready.append(i)
        return tuple(ready)

    def view(self, instance):
        return MatchedReference(instance, adopted=self.adopted, invariant=self.invariant,
                                supported_guards=self.supported_guards, root_only=self.root_only)


def invariant_times(instance):
    """A different workload with prior-mean durations, for parallel sensitivity."""
    total = sum(s.weight for s in instance.scenarios)
    durations = tuple(max(1, round(sum(s.weight * s.durations[i] for s in instance.scenarios) / total))
                      for i in range(len(instance.operations)))
    return replace(instance, scenarios=tuple(replace(s, durations=durations) for s in instance.scenarios))
