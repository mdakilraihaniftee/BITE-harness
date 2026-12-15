# BICAS-VL — FINAL END-TO-END MULTI-AGENT VALIDATION

The B9 algorithm-development cycle is complete. Preserve frozen B9 and all completed mathematical, modeled and physical evidence.

We have identified one important remaining paper-level limitation: the final B9 native experiments use declared conditional investigation plans rather than complete autonomous multi-agent trajectories.

Our original research objective was to improve tool-using vision-language agents. We must therefore establish that the final proposed scheduler works inside the original autonomous multi-agent execution harness.

This is an integration and experimental validation task, not a new algorithm-development cycle.

## 1. Preserve the research objective

The original agent receives visual questions and images, reasons about them, communicates with other agents, calls tools, observes results, makes further decisions and generates an answer.

BICAS-VL should optimize the scheduling of these actions under acquisition budgets, deadlines, dependencies, observations and resource constraints.

Do not change the underlying research problem, backbone or agent architecture to obtain better results.

Do not develop B10.

All experiments must run exclusively on PI. Do not access TIGRIS.

## 2. Inspect and reuse existing infrastructure

Inspect:

- `agentic/natural.py`
- `agentic/agent_plans.py`
- `agentic/suite.py`
- `agentic/datasets.py`
- `agentic/applicability_analysis.py`
- `agentic/elastic.py`
- `agentic/elastic_audit.py`
- `scripts/run_studio_dataset_task.py`
- Existing controller and PlanExecutor implementations.
- Original OpenVLHarness benchmark runners.
- E01, E01P, E01F and previous G05–G07 experiment infrastructure.

Recover the actual existing natural-agent execution route.

The archived natural.py supports B0–B7 but does not establish B9 integration. Implement the smallest necessary isolated integration adapter for frozen B9.

Frozen B9 scientific source:
`ac55de934d034a0e5a0491fc35410fb186875c59`

Do not modify the frozen B9 scheduling mechanism.

## 3. Experiment A: complete autonomous multi-agent trajectories

Run the complete agent loop starting from the original question and images.

The agents must independently:

- Reason about the task.
- Decide whether tools are necessary.
- Generate tool requests or conditional action plans.
- Communicate and coordinate.
- Observe actual tool results.
- Make subsequent decisions.
- Generate the final answer.

Do not supply handcrafted investigation plans, ground-truth answers, predetermined outcomes or required tool sequences.

Allow agents to answer without tools when appropriate.

Integrate B9 at the action-plan execution boundary. Return actual acquired evidence to the agent so reasoning can continue.

Support subsequent agent-generated plans within the same trajectory.

Use one global acquisition ledger across agents, plans, direct calls and retries. Do not reset budgets or deadlines when a new plan is submitted.

Where the generated plan is unsupported by B9's mathematical contract, apply an explicit, safe, consistently documented fallback. Do not silently change the generated plan to make B9 applicable.

Record actual scheduler activation.

## 4. Compared methods

Core comparison:

- Original OpenVLHarness B1.
- Multi-agent B3.
- Multi-agent B7.
- Multi-agent B8.
- Multi-agent B9.

Use identical multi-agent architecture, backbone, planning instructions, tool availability, decoding settings and scientific limits for the scheduler comparisons.

The original B1 system may require separate system-level reporting if its architecture or constraints differ.

Qualify the actual policy bindings. Historical natural B7 and controlled B7 may have different implementation semantics. Do not use the same method name to conceal a different algorithm.

If a method cannot be faithfully integrated, report that limitation instead of inventing an equivalent implementation.

Assess whether VTO-Elastic remains identical on the newly generated plans. Do not automatically transfer the earlier finite-population equivalence result to new agent-generated instances.

Include B9-EarlyCommit in the matched generated-plan study and, if its intervention can be faithfully preserved, the autonomous study.

## 5. Benchmark population

Use all eight principal benchmark families:

- CountQA
- FSC-147
- V*Bench
- FREAK-MCQ
- SparBench-Tiny
- ERQA
- MMSI-Bench
- MindCube-Tiny

Inspect the complete original OpenVLHarness benchmark registry and local dataset readiness.

Include additional compatible locally available benchmarks if time permits.

Freeze a deterministic population selection before observing B9 results.

Recommended core workload:

32 questions × 5 methods = 160 complete agent trajectories.

Prefer 64 questions if actual resources and measured trajectory throughput permit committing to that population before evaluation.

Do not select questions based on successful plan generation or favorable B9 results.

Use genuinely unexposed questions where historical exposure reconciliation establishes that they are independent.

Otherwise, describe the population as development or additional applicability evidence.

Do not discard no-tool cases, invalid generated plans or unsuccessful trajectories.

## 6. Scientific budgets and deadlines

The complete agent trajectory includes model reasoning, communication, planning and repeated tool execution.

Do not blindly reuse the short predefined-investigation evidence deadlines as whole-agent deadlines.

Establish common trajectory-level budgets and deadlines from the existing protocol or historical development evidence.

Freeze them before evaluation.

Clearly distinguish:

- Complete trajectory deadline.
- Individual scheduling-episode deadline.
- Tool-acquisition expenditure.
- Model inference and token expenditure.

Use the remaining global budget and time when admitting new plans.

Do not extend deadlines or reset budgets to favor B9.

Scope B9 mathematical guarantees to the supported verified scheduling episodes, not unrestricted future agent decisions.

## 7. Experiment B: matched AI-generated plans

Reuse the existing agent_plans.py and E01F infrastructure.

Generate plans from original questions and images without access to ground truth or scheduler outcomes.

Freeze the generated plans before execution.

Compare eligible identical plans using B3, B7, B8, B9 and B9-EarlyCommit under the original compatible operating-point rules.

Report the entire generation denominator:

- Questions submitted.
- Valid plans.
- Invalid plans.
- Conditional plans.
- Nonconditional plans.
- Supported plans.
- Unsupported plans.
- Successfully executed plans.

Do not repeatedly regenerate plans to obtain favorable eligibility.

This study establishes scheduling-specific performance independently of different agent reasoning trajectories.

## 8. Required correctness tests

Before launching the full campaign, establish:

- Real agent-to-B9 integration.
- Actual B9 activation.
- Correct tool-result feedback.
- Correct repeated planning.
- Shared global budget accounting.
- No duplicated acquisition charges.
- No hidden future information.
- No ground-truth leakage.
- Guard legality.
- Resource safety.
- Correct deadline accounting.
- Explicit fallback behavior.
- Compatibility with existing health-grace-v2 infrastructure.

Perform a small native smoke test on diverse benchmark families.

Preserve all results.

If the integration cannot be qualified within the available time, report the blocker. Do not redesign the entire agent framework.

## 9. Required metrics

Record complete trajectory-level:

- Answer accuracy.
- Correct answers within budget and deadline.
- End-to-end latency.
- Tool execution latency.
- Agent planning and reasoning latency.
- Committed acquisition credits.
- Tool call counts.
- Model requests and token usage.
- Agent communication.
- Number of declared plans.
- Number of B9-eligible plans.
- Number of actual B9 activations.
- Accepted elastic timing edits.
- Speculative acquisitions.
- Avoided acquisitions where justified by declared obligations.
- Budget violations.
- Deadline failures.
- Scientific failures.
- Fallbacks.

Do not classify an acquisition as globally unnecessary merely because the final answer was generated successfully.

Produce complete representative agent trajectories showing how the proposed scheduler affects actual agent behavior.

## 10. Execution priorities

P0: Qualify actual B9 integration into the original multi-agent harness.

P0: Complete the frozen autonomous trajectory comparison.

P1: Complete the matched AI-generated plan experiment.

P1: Include additional compatible benchmarks where time permits.

P2: Complete the previously planned independent controlled confirmation if it remains qualified and enough resources are available.

Do not rerun the completed B9 main campaign.

Do not run controlled native duration injection.

Do not introduce another research direction.

## 11. Autonomous engineering authorization

You may intelligently investigate alternative integration strategies if the first strategy is ineffective.

You may improve interfaces, accounting, instrumentation, execution adapters and operational reliability.

You must not change the frozen B9 algorithm, manipulate final populations, weaken baselines or alter the research objective.

Record every substantial decision and explain why it was necessary.

## 12. Immediate deliverables

Inspect the actual current repository and report:

1. Existing natural-agent readiness.
2. Exact integration changes required.
3. Available compatible benchmark inventory.
4. Proposed frozen experiment populations.
5. Actual method bindings.
6. Measured or evidence-based execution-time estimates.
7. Native qualification results.
8. One master launcher supporting preflight, status, resume and safe execution.
9. Exact terminal commands to start and monitor the campaign.

Prepare the launcher and validate it quickly. The researcher will initiate the full campaign.

The scientific goal is to establish that BICAS-VL is not merely a scheduler evaluated on supplied plans, but a practical action-scheduling mechanism that can operate inside autonomous tool-using vision-language agents.

Retain every genuine result, including cases where B9 provides no benefit.