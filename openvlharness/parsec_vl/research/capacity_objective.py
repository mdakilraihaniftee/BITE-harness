"""Single authoritative objective contract for capacity bounds, policies and certificates.

Every route that optimizes, bounds, certifies or replays an objective must call
``validate`` first and use the returned canonical ``Objective``.  The contract is
strict: fields that are meaningless for an objective are rejected rather than
silently ignored, because ignoring them in one route while using them in another
produced an invalid lower bound in Additional Phase 1 (see
docs/icaps2027/capacity_phase2/OBJECTIVE_CONTRACT_REPAIR.md).

Canonical modes
  expected        E[T] + lambda * E[C_1]      (lambda = model.penalty >= 0)
  mean            E[T]                        (expected completion, no expenditure)
  robust          max_w (T_w - a_w) / b_w     (common robust when a=0, b=1)
  affine_charge   robust value + lambda * E[C_1]
  lex             (robust value, E[C_1]) compared lexicographically

T_w is the evidence-ready completion of world w; C_1 is the first (global)
charge coordinate of the irreversibly acquired identities.  Probabilities are the
normalized positive world masses of the model; they cannot be overridden by a
query.
"""

from dataclasses import dataclass
from fractions import Fraction as Q

from .gated_tail_budget_certificate import fingerprint

EXACT = (int, Q)
SCALAR = ("robust", "affine_charge", "lex")
EXPECTED = ("expected", "mean")
MODES = EXPECTED + SCALAR
ALLOWED = {"objective", "offset", "slope"}
CONTRACT_VERSION = "capacity-objective-v2"


class ObjectiveContractError(ValueError):
    """A query that is not a single unambiguous supported objective."""


@dataclass(frozen=True)
class Objective:
    mode: str
    offset: tuple | None = None
    slope: tuple | None = None

    @property
    def scalar(self):
        return self.mode in SCALAR

    @property
    def charged(self):
        return self.mode in ("expected", "affine_charge", "lex")

    def query(self):
        """Canonical query dictionary used for every fingerprint binding."""
        if not self.scalar:
            return {"objective": self.mode}
        return {"objective": self.mode, "offset": self.offset, "slope": self.slope}

    def identity(self):
        return fingerprint({"version": CONTRACT_VERSION, **self.query()})


def _exact(x):
    return type(x) in EXACT


def validate(query, model):
    """Return the canonical objective or raise ObjectiveContractError.

    ``model`` is the original BackboneModel (its world count and masses are the
    only probability source).  Keys with value None are treated as absent.
    """
    if not isinstance(query, dict):
        raise ObjectiveContractError("QUERY_NOT_A_MAPPING")
    present = {k: v for k, v in query.items() if v is not None}
    unknown = set(present) - ALLOWED
    if unknown:
        raise ObjectiveContractError(f"UNSUPPORTED_QUERY_FIELDS:{sorted(unknown)}")
    mode = present.get("objective")
    if mode not in MODES:
        raise ObjectiveContractError(f"UNKNOWN_OBJECTIVE:{mode!r}")
    errors = model.errors()
    if errors:
        raise ObjectiveContractError(f"INVALID_MODEL:{errors}")
    m = len(model.worlds)
    if any(not _exact(w.mass) or w.mass <= 0 for w in model.worlds):
        raise ObjectiveContractError("PROBABILITY_CONTRACT")
    if not _exact(model.penalty) or model.penalty < 0:
        raise ObjectiveContractError("NEGATIVE_OR_INEXACT_EXPENDITURE_WEIGHT")
    if mode in EXPECTED:
        if "offset" in present or "slope" in present:
            raise ObjectiveContractError(
                "AFFINE_COEFFICIENTS_NOT_PART_OF_EXPECTED_OBJECTIVE"
            )
        return Objective(mode)
    offset = tuple(present.get("offset", (0,) * m))
    slope = tuple(present.get("slope", (1,) * m))
    if len(offset) != m or len(slope) != m:
        raise ObjectiveContractError("AFFINE_COEFFICIENT_LENGTH")
    if any(not _exact(x) for x in (*offset, *slope)):
        raise ObjectiveContractError("AFFINE_COEFFICIENT_NOT_EXACT_RATIONAL")
    if any(x <= 0 for x in slope):
        raise ObjectiveContractError("NONPOSITIVE_SLOPE")
    return Objective(mode, offset, slope)


def expected_charge(model, spend):
    return sum(p * c[0] for p, c in zip(model.mass(), spend))


def evaluate(objective, model, completion, spend):
    """The only objective evaluator: optimization, bounds and replay must agree."""
    if len(completion) != len(model.worlds) or len(spend) != len(model.worlds):
        raise ObjectiveContractError("EVALUATION_DIMENSION")
    charge = expected_charge(model, spend)
    if objective.mode == "mean":
        return sum(p * t for p, t in zip(model.mass(), completion))
    if objective.mode == "expected":
        return sum(p * t for p, t in zip(model.mass(), completion)) + (
            model.penalty * charge
        )
    worst = max(
        (t - a) / Q(b) for t, a, b in zip(completion, objective.offset, objective.slope)
    )
    if objective.mode == "robust":
        return worst
    if objective.mode == "affine_charge":
        return worst + model.penalty * charge
    return (worst, charge)


def scalar_value(objective, model, t, charge):
    """Objective of a scalar relaxation point (bottleneck t, expected charge)."""
    if not objective.scalar:
        raise ObjectiveContractError("SCALAR_VALUE_FOR_EXPECTED_OBJECTIVE")
    if objective.mode == "robust":
        return t
    if objective.mode == "affine_charge":
        return t + model.penalty * charge
    return (t, charge)


def common_robust(model):
    """The canonical maximum-completion objective used inside expected lifts."""
    m = len(model.worlds)
    return Objective("robust", (0,) * m, (1,) * m)
