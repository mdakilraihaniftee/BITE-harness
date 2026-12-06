"""Machine-readable execution-semantics ledger and A7 guard (Phase 4).

CAPABILITIES records, for each semantic feature, how each public interface
treats it.  Dispositions:

  EXACT        supported with an exactness proof inside the declared scope
  NECESSARY    supported as a necessary (relaxation) deduction only
  REJECTED     explicitly rejected with an UNSUPPORTED/ValueError disposition
  NOT_MODELED  outside the model; cannot be expressed
  UNAUDITED    accepted by the code but not covered by a Phase 4 proof; no claim

INFORMATION_EVENT (Outcome B, Phase 4 C-17).  Under the original replay
(normalform_model.validate_policy) an INFORMATION_EVENT policy may dispatch
at t > 0 only at its world's completion times, information events or common
releases, while a TIMED policy may dispatch at any time and observes the same
evidence under the same observation-before-dispatch convention.  Hence every
INFORMATION_EVENT policy is a TIMED policy of the same model.  Every
deduction of the conditioned engine/checker holds for all TIMED policies
meeting the query, so it holds for all INFORMATION_EVENT policies: those
facts are NECESSARY (valid but possibly weaker) for INFORMATION_EVENT.  The
exact references and the original-policy constructions are not proved for
INFORMATION_EVENT and reject it.

A7 (positive durations).  The inherited BackboneModel.errors() rejects
non-positive durations (INVALID_WORLD_FIELDS), so every path through
CapacityProblem.validate() enforces A7.  ``require_positive_durations`` is a
local, independent defense for entry points that do not otherwise validate.
"""

from fractions import Fraction as Q

INTERFACES = ("propagation_engine", "conditioned_checker", "cut_converter", "expected_relaxation",
              "joint_master", "exact_reference", "flexible_reference", "original_replay")

CAPABILITIES = {
    "TIMED dispatch": dict.fromkeys(INTERFACES, "EXACT") | {"propagation_engine": "NECESSARY",
                                                           "conditioned_checker": "NECESSARY",
                                                           "cut_converter": "NECESSARY",
                                                           "expected_relaxation": "NECESSARY",
                                                           "joint_master": "NECESSARY"},
    "LOCAL_COMPLETION_EVENT dispatch": {"propagation_engine": "NECESSARY", "conditioned_checker": "NECESSARY",
                                        "cut_converter": "NECESSARY", "expected_relaxation": "NECESSARY",
                                        "joint_master": "NECESSARY", "exact_reference": "EXACT",
                                        "flexible_reference": "NECESSARY", "original_replay": "EXACT"},
    "INFORMATION_EVENT dispatch": {"propagation_engine": "NECESSARY", "conditioned_checker": "NECESSARY",
                                   "cut_converter": "NECESSARY", "expected_relaxation": "NECESSARY",
                                   "joint_master": "NECESSARY", "exact_reference": "REJECTED",
                                   "flexible_reference": "REJECTED", "original_replay": "EXACT"},
    "public releases": {"propagation_engine": "REJECTED", "conditioned_checker": "REJECTED",
                        "cut_converter": "REJECTED", "expected_relaxation": "UNAUDITED",
                        "joint_master": "UNAUDITED", "exact_reference": "REJECTED",
                        "flexible_reference": "REJECTED", "original_replay": "EXACT"},
    "world-dependent backbone releases": {"propagation_engine": "REJECTED", "conditioned_checker": "REJECTED",
                                          "cut_converter": "REJECTED", "expected_relaxation": "UNAUDITED",
                                          "joint_master": "UNAUDITED", "exact_reference": "REJECTED",
                                          "flexible_reference": "REJECTED", "original_replay": "EXACT"},
    "zero or negative durations (A7)": dict.fromkeys(INTERFACES, "REJECTED"),
    "DEADLINE on non-mandatory identity": {"propagation_engine": "NOT_MODELED",
                                           "conditioned_checker": "REJECTED",
                                           "cut_converter": "REJECTED"},
    "EARLIEST/LATEST/ORDER/SEP certificate as master cut": {"cut_converter": "REJECTED"},
    "query-required optional identity (require = acquisition)": {"exact_reference": "EXACT"},
    "required and forbidden same pair": {"exact_reference": "EXACT"},
    "weighted-affine bottleneck + expected charge": {"exact_reference": "EXACT"},
    "lexicographic objective": {"exact_reference": "EXACT"},
    "observable termination / physical drain / host return objectives": dict.fromkeys(INTERFACES, "NOT_MODELED"),
}


def require_positive_durations(problem):
    """Independent A7 check (defense in depth); raises ValueError."""
    for w, world in enumerate(problem.model.worlds):
        for i, p in enumerate(world.durations):
            if not isinstance(p, (int, Q)) or isinstance(p, bool) or p <= 0:
                raise ValueError(f"A7_NONPOSITIVE_DURATION world {w} identity {i}")


def dispatch_disposition(problem, interface):
    key = f"{problem.dispatch} dispatch"
    return CAPABILITIES.get(key, {}).get(interface, "REJECTED")
