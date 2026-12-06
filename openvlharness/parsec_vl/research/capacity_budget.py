"""Cooperative time/work budgets for the capacity research stack (Phase 4, C-11).

Phase 3 checked its time limits only between search nodes, and a single node
could enumerate every subset of the eligible operations.  A nominal 10 s
group-reference call therefore ran for more than 30 minutes (C-11).

A ``Budget`` is checked *inside* every potentially expensive loop
(eligible-subset enumeration, action batches, recursive expansion, frontier
combination, master nodes, scenario-group subsets, basis enumeration, inner
relaxation calls).  It uses the monotonic clock (``time.monotonic``).
``child(seconds)`` propagates the REMAINING budget to a nested call: the
child's deadline is the earlier of the parent's deadline and ``now + seconds``,
and every unit of work charged to the child is also charged to the parent, so
entering a subproblem never resets the global budget.

Exhaustion raises ``TimeLimit`` or ``WorkLimit`` (both ``BudgetExceeded``).
Callers convert them into a structured limited disposition (see STATUSES);
nothing here interrupts external library calls (OR-Tools, z3), so no hard
real-time guarantee is claimed.  A process-level task budget in the runner
remains as defense in depth.
"""

from math import inf
from time import monotonic

#: Structured statuses for a result component.  Only the first four may feed
#: the final combined lower bound, and only with the meaning given here.
STATUSES = {
    "EXACT": "exact optimum of the stated (possibly relaxed) problem; usable as its lower bound",
    "VALID_LOWER_BOUND": "proved lower bound on the original optimum; usable",
    "CERTIFIED_BRACKET": "independently checked [lower, upper] bracket; lower end usable",
    "FEASIBLE_INCUMBENT": "replayed original feasible policy; an UPPER bound only, never a lower bound",
    "TIME_LIMIT": "cooperative time budget exhausted; contributes nothing",
    "WORK_LIMIT": "cooperative work budget exhausted; contributes nothing",
    "PARTIAL_COMPONENTS": "row with at least one limited component; its completed components keep their status",
    "UNSUPPORTED": "outside the proved scope of the component; contributes nothing",
    "ERROR": "exception; contributes nothing",
}
BOUND_STATUSES = frozenset({"EXACT", "VALID_LOWER_BOUND", "CERTIFIED_BRACKET"})


class BudgetExceeded(Exception):
    status = "LIMIT"


class TimeLimit(BudgetExceeded):
    status = "TIME_LIMIT"


class WorkLimit(BudgetExceeded):
    status = "WORK_LIMIT"


class Budget:
    """Monotonic deadline + work counter, with parent propagation."""

    __slots__ = ("deadline", "work_limit", "work", "parent", "started", "stride", "_n")

    def __init__(self, seconds=None, work=None, *, parent=None, stride=64):
        now = monotonic()
        self.started = now
        own = now + seconds if seconds is not None and seconds != inf else inf
        self.deadline = min(own, parent.deadline) if parent is not None else own
        self.work_limit = work if work is not None else inf
        self.work = 0
        self.parent = parent
        self.stride = max(1, int(stride))
        self._n = 0

    def child(self, seconds=None, work=None):
        """A nested budget that can never outlive this one."""
        return Budget(seconds, work, parent=self, stride=self.stride)

    def remaining(self):
        return max(0.0, self.deadline - monotonic()) if self.deadline != inf else inf

    def elapsed(self):
        return monotonic() - self.started

    def charge(self, n=1):
        """Charge n work units; raise when the work or time budget is exhausted.

        The clock is read every ``stride`` units (and always when a deadline has
        been set and stride == 1) to keep the check cheap inside tight loops.
        """
        b = self
        while b is not None:
            b.work += n
            if b.work > b.work_limit:
                raise WorkLimit()
            b = b.parent
        self._n += n
        if self._n >= self.stride:
            self._n = 0
            self.check_time()

    def check_time(self):
        if self.deadline != inf and monotonic() > self.deadline:
            raise TimeLimit()

    def check(self, n=1):
        self.charge(n)


def ensure(budget, seconds=None, work=None):
    """The caller's budget narrowed to (seconds, work), or a fresh one."""
    if budget is None:
        return Budget(seconds, work)
    return budget.child(seconds, work)


def limited(exc, **extra):
    """Structured record for a cooperative limit."""
    return {"status": "LIMIT", "disposition": getattr(exc, "status", "LIMIT")} | extra
