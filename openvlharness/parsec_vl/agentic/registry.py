"""Experiment registry: identity, research question, priority, placement and populations."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Experiment:
    id: str
    directory: str
    title: str
    question: str
    priority: str                 # P0 | P1 | P2
    placement: str                # main | supplementary | both
    modes: tuple                  # execution modes the implementation supports
    population: str
    optional: bool = False        # never runs without an explicit flag
    script: str = ""


EXPERIMENTS = {e.id: e for e in (
    Experiment("E00", "E00_system_profile", "System readiness and tool profiling",
               "Is the system integrated, and are scheduling parameters grounded in actual tool behaviour?",
               "P0", "both", ("LIVE", "FIXTURE_TEST"), "tool_profile", script="exp00_system_profile.py"),
    Experiment("E01", "E01_natural_vqa", "Natural end-to-end benchmark evaluation",
               "Does PARSEC-VL help natural agent execution on the original benchmarks?",
               "P0", "main", ("LIVE", "FIXTURE_TEST"), "natural_benchmark", script="exp01_natural_vqa.py"),
    Experiment("E01P", "E01P_plan_enabled_vqa", "Plan-enabled agent evaluation",
               "When the agent is encouraged to declare action plans, does the Phase-4 plan executor (B7) improve "
               "on the budget-aware greedy scheduler (B6) and on non-speculative plan execution (B3)?",
               "P0", "main", ("LIVE", "FIXTURE_TEST"), "plan_enabled_benchmark", script="exp01p_plan_enabled_vqa.py"),
    Experiment("E02", "E02_conditional_execution", "Real-tool conditional action scheduling",
               "Does PARSEC-VL improve realistic conditional tool scheduling over ordinary and speculative baselines?",
               "P0", "main", ("FIXED_PLAN_LIVE", "TRACE_REPLAY"), "controlled_benchmark_grounded",
               script="exp02_conditional_execution.py"),
    Experiment("E03", "E03_ablation", "Methodological ablation",
               "Which PARSEC-VL components produce measurable differences?",
               "P0", "both", ("FIXED_PLAN_LIVE", "TRACE_REPLAY"), "controlled_benchmark_grounded",
               script="exp03_ablation.py"),
    Experiment("E04", "E04_budget_tradeoff", "Budget trade-off",
               "Does PARSEC-VL manage time, correctness and limited expenditure better than speculative baselines?",
               "P0", "main", ("TRACE_REPLAY", "FIXED_PLAN_LIVE"), "controlled_benchmark_grounded",
               script="exp04_budget_tradeoff.py"),
    Experiment("E04b", "E04b_deadline_sensitivity", "Deadline sensitivity",
               "How does deadline tightness change joint success and expenditure?",
               "P1", "supplementary", ("TRACE_REPLAY", "FIXED_PLAN_LIVE"), "controlled_benchmark_grounded",
               script="exp04b_deadline_sensitivity.py"),
    Experiment("E05", "E05_theory_validation", "Retained mathematical evidence",
               "What does the completed theoretical research establish (retained, verified evidence)?",
               "P0", "both", ("RETAINED_EVIDENCE",), "retained_mathematical", script="exp05_theory_validation.py"),
    Experiment("E05b", "E05b_agent_grounded_reference", "Agent-grounded exact references",
               "How close are practical policies to certified bounds and exact optima on agent action graphs?",
               "P0", "both", ("EXACT_REFERENCE",), "agent_grounded_model",
               script="exp05b_agent_grounded_reference.py"),
    Experiment("E06", "E06_behavior_analysis", "Agent behaviour and applicability",
               "How often do real agent executions offer scheduling opportunities, and when does the method act?",
               "P0", "both", ("TRACE_ANALYSIS",), "trace_analysis", script="exp06_behavior_analysis.py"),
    Experiment("E07", "E07_agent_scaling", "Agent scalability",
               "How does the number of workers affect performance and overhead at fixed capacity and budget?",
               "P1", "supplementary", ("TRACE_REPLAY", "FIXED_PLAN_LIVE"), "controlled_benchmark_grounded",
               script="exp07_agent_scaling.py"),
    Experiment("E08", "E08_resource_contention", "Shared-resource contention",
               "Does resource-delayed information force earlier acquisitions, and does PARSEC-VL exploit it?",
               "P0", "both", ("FIXED_PLAN_LIVE", "TRACE_REPLAY"), "controlled_benchmark_grounded",
               script="exp08_resource_contention.py"),
    # Physical (FIXED_PLAN_LIVE) counterparts of the principal controlled experiments on a
    # prospectively declared live subpopulation. Separate experiments, so live and replay
    # evidence are never pooled in one summary, comparison or table.
    Experiment("E02L", "E02L_conditional_execution_live", "Physical conditional action scheduling",
               "On physical tools, does PARSEC-VL improve conditional scheduling over ordinary and speculative "
               "baselines?", "P0", "main", ("FIXED_PLAN_LIVE",), "controlled_benchmark_grounded",
               script="exp02_conditional_execution.py"),
    Experiment("E03L", "E03L_ablation_live", "Physical principal ablations",
               "On physical tools, which principal PARSEC-VL components change execution?",
               "P0", "main", ("FIXED_PLAN_LIVE",), "controlled_benchmark_grounded", script="exp03_ablation.py"),
    Experiment("E04L", "E04L_budget_tradeoff_live", "Physical budget trade-off",
               "On physical tools, how do methods trade time against limited expenditure at representative budgets?",
               "P0", "main", ("FIXED_PLAN_LIVE",), "controlled_benchmark_grounded",
               script="exp04_budget_tradeoff.py"),
    Experiment("E08L", "E08L_resource_contention_live", "Physical shared-resource contention",
               "On physical tools, does resource-delayed information force earlier acquisitions?",
               "P0", "main", ("FIXED_PLAN_LIVE",), "controlled_benchmark_grounded",
               script="exp08_resource_contention.py"),
    # Refinement 2026-12-06 (independent review).
    Experiment("E01F", "E01F_frozen_agent_plans", "Frozen agent-generated conditional plans (E1P-F)",
               "On the identical frozen plan generated by the agent, executed physically and answered from legally "
               "collected evidence, how do B3, B5, B6, B6R, B6D, B6DR and B7 compare?",
               "P0", "main", ("FIXED_PLAN_LIVE",), "agent_generated", script="exp01f_frozen_agent_plans.py"),
    Experiment("E02F", "E02F_replay_fidelity", "Physical-versus-replay fidelity",
               "How accurately does replay reproduce the physical controlled executions (prospective and "
               "retrospective)?", "P0", "main", ("TRACE_ANALYSIS",), "trace_analysis",
               script="exp02f_replay_fidelity.py"),
    Experiment("E13L", "E13L_physical_repetitions", "Repeated physical timing measurements",
               "How variable are physical executions, and are paired latency comparisons robust to it?",
               "P1", "supplementary", ("FIXED_PLAN_LIVE",), "controlled_benchmark_grounded",
               script="exp13l_physical_repetitions.py"),
    Experiment("E09", "E09_backbone_generalization", "Backbone generalization",
               "Is the scheduling approach tied to one vision-language backbone?",
               "P1", "supplementary", ("LIVE",), "natural_benchmark", script="exp09_backbone_generalization.py"),
    Experiment("E10", "E10_extended_benchmarks", "Broader benchmark evaluation",
               "Does the system generalize across additional visual reasoning domains?",
               "P1", "supplementary", ("LIVE", "FIXTURE_TEST"), "natural_benchmark",
               script="exp10_extended_benchmarks.py"),
    Experiment("E10b", "E10b_search_benchmarks", "Search-intensive benchmarks (optional)",
               "Does the system help search-intensive multimodal tasks (authorized external search only)?",
               "P2", "supplementary", ("LIVE",), "natural_benchmark", optional=True,
               script="exp10b_search_benchmarks.py"),
    Experiment("E11", "E11_robustness", "Robustness and failure analysis",
               "How do scheduling decisions behave when execution assumptions are imperfect?",
               "P1", "supplementary", ("TRACE_REPLAY",), "controlled_benchmark_grounded",
               script="exp11_robustness.py"),
    Experiment("E12", "E12_external_comparators", "External method comparisons (adapted)",
               "How do adapted external execution strategies compare within the matched harness?",
               "P2", "supplementary", ("TRACE_REPLAY",), "controlled_benchmark_grounded", optional=True,
               script="exp12_external_comparators.py"),
    Experiment("E13", "E13_multiseed", "Repeated seeds",
               "How repeatable are results across declared seeds?",
               "P1", "supplementary", ("TRACE_REPLAY", "LIVE"), "controlled_benchmark_grounded",
               script="exp13_multiseed.py"),
    Experiment("E13b", "E13b_full_dataset", "Full-dataset expansion (optional)",
               "Do conclusions hold on complete compact benchmarks?",
               "P2", "supplementary", ("LIVE",), "natural_benchmark", optional=True, script="exp13b_full_dataset.py"),
)}

PRIORITY_ORDER = {"P0": 0, "P1": 1, "P2": 2}
LIVE_COUNTERPART = {"E02L": "E02", "E03L": "E03", "E04L": "E04", "E08L": "E08"}


def base_id(eid: str) -> str:
    """Analysis identity: a physical counterpart is analysed like its base experiment."""
    return LIVE_COUNTERPART.get(eid, eid)


def experiment(eid: str) -> Experiment:
    key = eid.upper().replace("EXP", "E")
    if len(key) == 2 or (len(key) == 3 and key[2].isalpha()):
        key = f"E0{key[1:]}"
    for k in EXPERIMENTS:
        if k.upper() == key:
            return EXPERIMENTS[k]
    raise KeyError(f"unknown experiment {eid}")


def allowed(eid: str, priority: str) -> bool:
    """``--priority P0`` -> P0 only; ``P1`` -> P0+P1; ``all`` -> everything."""
    if priority in (None, "all", "ALL"):
        return True
    return PRIORITY_ORDER[EXPERIMENTS[eid].priority] <= PRIORITY_ORDER[priority.upper()]
