"""EXACT_REFERENCE for agent-grounded investigation models (E5b) and deadline anchors.

Wraps the frozen independent references of the final research:

* ``research.capacity_flexible.optimum`` — exact original optimum of decomposable
  objectives (robust worst-world completion, expected completion) by exhaustive
  event-policy search, replayed by the independent verifier ``causal_capacity.verify_policy``;
* ``research.capacity_bounds.lower_bounds`` — certified necessary lower bounds.

Defensive contract (Phase 4 independent audit): requesting the *restricted* action
enumeration (``actions="required"``) can produce wrong exactness claims under
LOCAL_COMPLETION_EVENT. This wrapper accepts only ``auto`` or ``all`` and raises
``RestrictedEnumerationRefused`` otherwise; a restricted-space optimum is never reported
as an original optimum. A time or work limit is reported as LIMIT with no value
(never as optimal); certified lower bounds stay valid lower endpoints.
"""

from __future__ import annotations

import time
from fractions import Fraction
from typing import Any

ALLOWED_ACTIONS = ("auto", "all")
# The comparator OR-Tools of the frozen research (ortools==9.14.6206, pip --target install;
# see docs/icaps2027/capacity_phase4/FINAL_REPRODUCIBILITY.md). Appended to sys.path only if
# ``ortools`` is not importable, so it never shadows the environment's own packages.
ORTOOLS_VERSION = "9.14.6206"
PERSISTENT_ORTOOLS_PATH = f"~/.cache/parsec-vl/ortools-{ORTOOLS_VERSION}"
DEFAULT_ORTOOLS_PATH = "/tmp/parsec-budgeted-ortools"   # legacy location (cleared on reboot)
ORTOOLS_RECOVERY = (f"python -m pip install --target {PERSISTENT_ORTOOLS_PATH} ortools=={ORTOOLS_VERSION}  "
                    "# only if both locations are missing; never run automatically")


def ortools_candidates(path: str | None = None) -> list[str]:
    import os

    out = [path, os.environ.get("PARSEC_ORTOOLS_PATH"), os.path.expanduser(PERSISTENT_ORTOOLS_PATH),
           DEFAULT_ORTOOLS_PATH]
    return [p for i, p in enumerate(out) if p and p not in out[:i]]


def ensure_ortools(path: str | None = None) -> dict[str, Any]:
    """Make OR-Tools importable without installing anything.

    Search order: explicit path, ``PARSEC_ORTOOLS_PATH``, the persistent cache
    (``~/.cache/parsec-vl/ortools-9.14.6206``), the legacy ``/tmp`` target. The directory is
    *appended* to ``sys.path`` so the virtual environment's numpy keeps precedence.
    """
    import importlib
    import os
    import sys

    try:
        mod = importlib.import_module("ortools")
        return {"available": True, "version": getattr(mod, "__version__", None), "source": mod.__file__}
    except ImportError:
        pass
    tried = []
    for cand in ortools_candidates(path):
        tried.append(cand)
        if not os.path.isdir(os.path.join(cand, "ortools")):
            continue
        if cand not in sys.path:
            sys.path.append(cand)
        try:
            mod = importlib.import_module("ortools")
            return {"available": True, "version": getattr(mod, "__version__", None), "source": mod.__file__,
                    "path": cand}
        except ImportError as exc:
            return {"available": False, "reason": f"{cand}: {exc}", "recovery": ORTOOLS_RECOVERY}
    return {"available": False, "reason": f"ortools not importable; searched {tried}", "recovery": ORTOOLS_RECOVERY}


class RestrictedEnumerationRefused(ValueError):
    pass


def exact_optimum(problem, query: dict, *, seconds: float = 30.0, max_states: int = 400_000,
                  actions: str = "auto") -> dict[str, Any]:
    if actions not in ALLOWED_ACTIONS:
        raise RestrictedEnumerationRefused(
            f"actions={actions!r} is a restricted enumeration; exactness is only claimed for {ALLOWED_ACTIONS}")
    from ..research.capacity_flexible import optimum

    began = time.perf_counter()
    try:
        result = optimum(problem, query, seconds=seconds, max_states=max_states, actions=actions)
    except Exception as exc:  # noqa: BLE001 - a limit or contract error is a disposition, not a crash
        name = type(exc).__name__
        status = "LIMIT" if name in ("Limit", "BudgetExceeded", "WorkLimit") else "ERROR"
        return {"status": status, "reason": f"{name}: {exc}"[:300], "seconds": time.perf_counter() - began}
    if result.get("status") == "OPTIMAL" and not result.get("exact", False):
        # Defense in depth: never surface a non-exact optimum as exact.
        return {"status": "NOT_EXACT", "reason": "reference reported a non-exact scope",
                "seconds": result.get("seconds")}
    return result


def lower_bound(problem, *, mode: str = "expected", seconds: float = 0.5) -> dict[str, Any]:
    from ..research.capacity_bounds import lower_bounds

    ensure_ortools()
    began = time.perf_counter()
    note = None
    try:
        out = lower_bounds(problem, mode=mode, cp_seconds=seconds)
    except ModuleNotFoundError as exc:
        # The optional CP refinement needs OR-Tools; the remaining certified bounds
        # (physical per-world bounds, tree relaxation) are still valid lower endpoints.
        note = f"CP refinement unavailable ({exc}); certified non-CP bounds only"
        try:
            out = lower_bounds(problem, mode=mode, cp_seconds=0)
        except Exception as inner:  # noqa: BLE001
            return {"status": "ERROR", "reason": f"{type(inner).__name__}: {inner}"[:300]}
    except Exception as exc:  # noqa: BLE001
        return {"status": "ERROR", "reason": f"{type(exc).__name__}: {exc}"[:300]}
    return {"status": "OK", "raw": out, "seconds": time.perf_counter() - began, "note": note}


def _value(x) -> Fraction | None:
    if x is None:
        return None
    if isinstance(x, Fraction):
        return x
    try:
        return Fraction(x).limit_denominator(10**9)
    except (TypeError, ValueError):
        return None


def best_lower(raw: Any) -> Fraction | None:
    """Largest certified lower-bound value in a ``lower_bounds`` result.

    Uses the result's own ``combined`` bound and, when solved to optimality, its augmented
    relaxation value; falls back to a structure-tolerant walk for other result shapes.
    """
    if isinstance(raw, dict) and raw.get("combined") is not None:
        values = [_value(raw["combined"])]
        aug = raw.get("augmented") or {}
        if aug.get("status") == "OPTIMAL" and _value(aug.get("value")) is not None:
            values.append(_value(aug["value"]))
        return max(v for v in values if v is not None)
    values: list[Fraction] = []

    def walk(node):
        if isinstance(node, dict):
            for key, val in node.items():
                if key in ("value", "bound", "lower", "lb", "best") and _value(val) is not None:
                    values.append(_value(val))
                else:
                    walk(val)
        elif isinstance(node, (list, tuple)):
            for item in node:
                walk(item)
    walk(raw)
    return max(values) if values else None


def fraction_text(x) -> str | None:
    if x is None:
        return None
    x = Fraction(x)
    return f"{x.numerator}/{x.denominator}"


def policy_objective(inv, config, settings, *, objective: str) -> dict[str, Any]:
    """Deterministic model objective of a feasible online policy (estimates as durations).

    Evaluated by replaying the policy in every declared world with the model's own
    (estimated) durations: ``robust`` = max_w T_w, ``expected`` = sum_w p_w T_w. These are
    model objective values (upper endpoints when the policy completes in every world),
    never live latencies.
    """
    from .replay import run

    durations = {a.id: a.estimate for a in inv.actions}
    total = sum(w.weight for w in inv.worlds)
    times = []
    for i, w in enumerate(inv.worlds):
        r = run(inv, config, settings, world=i, durations=durations)
        if r["status"] != "COMPLETED" or r["timing"]["evidence_ready_s"] is None:
            return {"status": r["status"], "value": None}
        times.append((w.weight, Fraction(round(r["timing"]["evidence_ready_s"] * 1_000_000), 1_000_000)))
    if objective == "robust":
        value = max(t for _, t in times)
    else:
        value = sum(Fraction(wt, total) * t for wt, t in times)
    return {"status": "FEASIBLE", "value": value}
