"""Per-rollout result schema, status dispositions and execution-mode labels."""

from __future__ import annotations

from typing import Any

import jsonschema

from . import SCHEMA_VERSION

EXECUTION_MODES = ("LIVE", "FIXED_PLAN_LIVE", "TRACE_REPLAY", "EXACT_REFERENCE", "FIXTURE_TEST", "RETAINED_EVIDENCE",
                   "TRACE_ANALYSIS")
RUN_MODES = ("smoke", "minor", "full")
STATUSES = (
    "COMPLETED", "COMPLETED_INCORRECT", "COMPLETED_WITH_FALLBACK", "PARTIAL", "TIMEOUT", "BUDGET_EXHAUSTED",
    "TOOL_ERROR", "MODEL_ERROR", "INVALID_PLAN", "UNSUPPORTED_DATASET", "UNSUPPORTED_MODEL",
    "UNSUPPORTED_THEORETICAL_SCOPE", "MISSING_DEPENDENCY", "AUTHORIZATION_REQUIRED", "SKIPPED_BY_PRIORITY",
    "NOT_EXECUTED", "NOT_APPLICABLE",
)
COMPLETED_STATUSES = ("COMPLETED", "COMPLETED_INCORRECT", "COMPLETED_WITH_FALLBACK")
BLOCKED_STATUSES = ("MISSING_DEPENDENCY", "AUTHORIZATION_REQUIRED", "UNSUPPORTED_DATASET", "UNSUPPORTED_MODEL",
                    "SKIPPED_BY_PRIORITY", "NOT_EXECUTED", "NOT_APPLICABLE")
APPLICABILITY = ("EXACT_MODEL_SUPPORTED", "FINITE_CAPACITY_NECESSARY_BOUNDS_SUPPORTED", "APPROXIMATE_MODEL_ONLY",
                 "UNSUPPORTED_MATHEMATICAL_SCOPE", "INVALID_PLAN")
VERIFICATION_LEVELS = ("IMPLEMENTED_AND_LIVE_SMOKE_VERIFIED", "IMPLEMENTED_AND_REPLAY_VERIFIED",
                       "IMPLEMENTED_AND_FIXTURE_VERIFIED", "IMPLEMENTED_BUT_EXTERNAL_DEPENDENCY_BLOCKED",
                       "PARTIALLY_IMPLEMENTED", "NOT_IMPLEMENTED")
# ``plan_enabled_benchmark`` (E01P, 2026-12-07 correction): natural benchmark questions answered by a live
# agent that is prompted to declare action plans. Distinct from ``natural_benchmark`` (E01, no plan
# encouragement) and from ``agent_generated`` (E01F, frozen offline plans executed by fixed-plan runs).
POPULATION_KINDS = ("natural_benchmark", "plan_enabled_benchmark", "controlled_benchmark_grounded", "agent_generated",
                    "human_diagnostic", "retained_mathematical", "agent_grounded_model", "tool_profile",
                    "trace_analysis")

# Infrastructure dispositions (2026-12-07 correction). These records say nothing about a scheduling
# method: the deployment failed (service unreachable, router/model unavailable, out of memory). They
# are excluded from scientific denominators with an explicit reason, and they are never reused as a
# result of another configuration (a rerun is legitimate). Every other executed terminal disposition
# (COMPLETED*, PARTIAL, TIMEOUT, BUDGET_EXHAUSTED, INVALID_PLAN, a TOOL_ERROR of the plan's own tool
# result) is a scientific outcome: it stays in every denominator and is reused like a success.
INFRASTRUCTURE_FAILURE_CLASSES = ("CUDA_OOM", "MODEL_UNAVAILABLE", "ROUTER_FAILURE", "SERVICE_UNAVAILABLE",
                                  "TOOL_PROCESS_FAILURE", "UNCLASSIFIED_EXCEPTION")


def infrastructure_invalid(record: dict) -> bool:
    """True for a record whose outcome reflects the deployment, not the method (see above)."""
    return record.get("failure_class") in INFRASTRUCTURE_FAILURE_CLASSES


def scientific_terminal(record: dict) -> bool:
    """An executed configuration with a terminal scientific disposition (reusable, in denominators)."""
    return record.get("status") not in BLOCKED_STATUSES and not infrastructure_invalid(record)

REQUIRED_FIELDS = (
    "schema", "experiment", "run_id", "run_mode", "execution_mode", "rollout_key", "rollout_fingerprint",
    "population", "population_kind", "dataset", "dataset_revision", "question_id", "plan_id", "method", "variant",
    "backbone", "workers", "seed", "budget_level", "deadline_level", "resource_config", "model_fingerprint",
    "tool_fingerprint", "scheduler_fingerprint", "status", "final_answer", "official_score", "correct",
    "timing", "cost", "resources", "scheduling", "fallback", "failure_reason", "trace_path", "certificate_path",
)

RECORD_SCHEMA = {
    "type": "object",
    "required": list(REQUIRED_FIELDS),
    "properties": {
        "schema": {"const": SCHEMA_VERSION},
        "execution_mode": {"enum": list(EXECUTION_MODES)},
        "run_mode": {"enum": list(RUN_MODES)},
        "status": {"enum": list(STATUSES)},
        "population_kind": {"enum": list(POPULATION_KINDS)},
        "correct": {"type": ["boolean", "null"]},
        "timing": {"type": "object"},
        "cost": {"type": "object"},
        "resources": {"type": "object"},
        "scheduling": {"type": "object"},
        "fallback": {"type": "object"},
        "workers": {"type": ["integer", "null"]},
    },
}
_validator = jsonschema.Draft202012Validator(RECORD_SCHEMA)


def blank_record(**fields: Any) -> dict[str, Any]:
    record: dict[str, Any] = {key: None for key in REQUIRED_FIELDS}
    record.update({"schema": SCHEMA_VERSION, "timing": {}, "cost": {}, "resources": {}, "scheduling": {},
                   "fallback": {"active": False, "reason": None}, "correct": None, "reused_from": None})
    record.update(fields)
    return record


def validate_record(record: dict) -> list[str]:
    return [f"{'/'.join(map(str, e.path)) or '<root>'}: {e.message}" for e in _validator.iter_errors(record)]


def completion_status(correct: bool | None, fallback: bool) -> str:
    """Completion status for a finished rollout; correctness is a separate field."""
    if fallback:
        return "COMPLETED_WITH_FALLBACK"
    return "COMPLETED_INCORRECT" if correct is False else "COMPLETED"
