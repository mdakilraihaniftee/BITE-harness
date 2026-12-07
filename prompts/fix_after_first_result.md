# PARSEC-VL — Final Codebase Corrections Following Small Campaign Analysis

## 1. Objective

The complete main-paper SMALL_PILOT campaign has finished.

An independent analysis of its raw results, statistical reports, execution logs and audit artifacts has identified several implementation, statistical and reporting defects.

Your assignment is to investigate, verify and correct these issues before the full confirmatory campaign.

**Do not change the final mathematical methodology or the original B7 scheduling policy.**

This is a targeted correctness and reproducibility assignment, not another experimental redesign or theoretical research phase.

## 2. Repository and experimental results

Repository:

`/home/ai5377/BITE-harness`

Branch:

`icaps_27`

Completed small campaign:

`outputs/parsec_vl/icaps2027-agentic-experiments/main-small-20261207-010840/`

Relevant implementation:

- `openvlharness/parsec_vl/agentic/`
- `scripts/parsec_vl/experiments/`
- `configs/parsec_vl/experiments/`
- `tests/parsec_vl/`

Read the existing experimental refinement report, development pilot report, statistical protocol and final command catalog.

Inspect the original server-side small campaign results directly. Do not rely exclusively on the summaries below.

## 3. Preserve existing scientific findings

The small campaign produced the following preliminary findings:

- All 15 experiments finished.
- 1,258 result configurations were recorded.
- The strict audit reported 283 passes, one failure and one warning.
- B7 and B6R achieved identical evidence completion and joint success in the principal controlled physical experiment.
- Budget reservation improved evidence completion by 50 percentage points.
- Structural deductions showed no established incremental effect.
- Natural B7 execution produced no declared plans across 12 questions.
- Only five of 16 generated conditional plans were eligible.
- Capacity-conditioned reasoning produced no established physical benefit.
- Prospective replay fidelity remained weak.

These are legitimate scientific outcomes.

Do not modify the methodology, prompts, budgets, deadlines, workload selection, eligibility rules or primary endpoints merely to improve these outcomes.

---

# PART I — MANDATORY CORRECTNESS FIXES

## 4. Fix E01P result-schema failure

Priority: P0.

The strict audit reports:

`E01P_plan_enabled_vqa: every record satisfies the result schema — FAILED`

Independent inspection suggests that all 48 E01P records use:

```text
population_kind: plan_enabled_benchmark
```

This value appears to be absent from the permitted result-schema enumeration.

### Required actions

1. Reproduce the schema failure using the original raw records.
2. Identify the precise schema definition and validation path.
3. Register `plan_enabled_benchmark` as a legitimate population category if this is consistent with the intended schema semantics.
4. Check all downstream consumers, including aggregation, statistics, reporting, auditing, filtering and plotting.
5. Ensure that E01P remains distinct from ordinary natural VQA and frozen-plan evaluation.
6. Preserve the original raw records.

Do not weaken the schema validator or disable the failing audit.

### Acceptance criteria

- All 48 existing E01P records validate correctly.
- The 36 executed configurations and 12 NOT_APPLICABLE configurations retain their original dispositions.
- The E01P audit reports zero failures.
- A regression test reproduces the old defect and verifies the correction.

This correction should not require new GPU execution.

## 5. Fix factorial statistical survivorship bias

Priority: P0 — scientifically critical.

Independent analysis found that the E03L factorial report includes only six plans, although all four factorial configurations exist for 12 plans.

The omitted plans appear to be those where B6 and B6D fail.

This excludes precisely the cases where budget reservation provides its principal benefit.

The resulting factorial report incorrectly suggests a zero reservation effect.

### Required actions

Inspect the complete statistical pipeline, particularly:

- Factorial grouping.
- Method and variant matching.
- Completion-status filtering.
- Missing-value handling.
- Paired analysis.
- Bootstrap resampling.
- Report generation.

For binary outcomes such as evidence completion and joint success, include every valid attempted plan with the required matched configurations.

FAILED, PARTIAL and TIMEOUT outcomes must not be excluded simply because execution was unsuccessful.

For expenditure, use the actual recorded expenditure, including expenditure incurred by failed runs.

For starvation, retain every applicable attempted configuration.

For latency, follow the frozen failure-aware statistical protocol. Do not fabricate completion times for unfinished investigations.

Handle infrastructure-invalid records, genuinely missing configurations and NOT_APPLICABLE arms separately.

### Factorial configuration

| Deductions | Reservation | Method |
|---|---|---|
| Off | Off | B6 |
| Off | On | B6R |
| On | Off | B6D |
| On | On | B6DR |

B7 remains a separate method containing the additional information-priority component.

### Expected diagnostic

The independent E02L calculation produced:

- Reservation effect on evidence completion: +0.50.
- Reservation effect on joint answer success: +0.25.
- Structural deduction effect: 0.
- Interaction effect: 0.

Do not hard-code these values.

Recompute E02L and E03L independently from their actual raw records. Differences between separate physical executions may be legitimate.

### Acceptance criteria

- All 12 applicable matched E03L plans enter the binary-outcome factorial analysis.
- Failed scheduling arms remain in the denominator.
- Endpoint-specific sample sizes are explicitly reported.
- Every exclusion has a documented reason.
- Factorial effects and confidence intervals regenerate correctly.
- Add a regression fixture containing six complete matched plans and six matched plans with unsuccessful arms.

Audit the remaining statistical functions for similar survivorship bias.

## 6. Verify all three primary endpoints

Priority: P0.

The frozen primary endpoints compare B7 against B6R on the specified E2L operating condition:

- TIGHT budget.
- MODERATE deadline.

Preserve the frozen endpoint definitions and hypothesis family.

Verify:

- Correct plan pairing.
- Correct structural-stratum filtering.
- Inclusion of unsuccessful attempted runs.
- Exact McNemar calculations.
- Failure-aware latency analysis.
- Cluster bootstrap implementation.
- Holm correction.
- Confidence intervals.
- Handling of degenerate all-zero differences.
- Handling of missing and not-applicable configurations.

Confirm that zero discordant pairs do not produce a claim of statistical equivalence.

Report the actual number of matched plans contributing to each endpoint.

Do not change the primary operating point after observing the pilot outcomes.

---

# PART II — THEORY-TO-AGENT EVALUATION COVERAGE

## 7. Extend E05b to actual frozen agent-generated plans

Priority: P0.

The intended E05b experiment connects the theoretical methodology to practical agent-generated plans.

However, none of the five eligible E01F plan identities appears in the small-run E05b results.

The existing E05b population consists of controlled benchmark-grounded investigations.

This leaves a gap between the principal agentic experiment and the mathematical reference evaluation.

### Required actions

Extend E05b to accept the frozen E01F plan manifest.

For every eligible agent-generated plan:

1. Validate its compatibility with the mathematical model.
2. Construct the declared scheduling model without future-information leakage.
3. Preserve its original plan identity and fingerprint.
4. Compute supported feasible scheduling objectives.
5. Compute certified lower bounds.
6. Compute an independent exact original reference where tractable.
7. Compute the perfect-information reference where supported.
8. Report unsupported assumptions explicitly.

Compare B3, B6, B6R and B7 where appropriate.

Keep these two populations separate:

- Controlled benchmark-grounded scheduling models.
- Actual agent-generated scheduling models.

Do not merge them into one unexplained aggregate.

### Mathematical correctness

Do not confuse:

- Realized-world optimum with contingent-policy optimum.
- Clairvoyant optimum with nonanticipative optimum.
- Relaxation lower bound with original optimum.
- Necessary budget with sufficient budget.
- Approximate solver results with certified exact results.

Use complete supported action enumeration.

Only claim OPTIMAL when the solver and model scope justify it.

Store per-plan reference artifacts and certificate information where supported. If no standalone certificate exists, report the actual verification mechanism rather than claiming certificate availability.

### Acceptance criteria

- All five existing frozen agent-generated plans appear in an E05b eligibility inventory.
- Every supported plan receives its reference evaluation.
- Unsupported plans remain visible with reasons.
- The main-full runner automatically evaluates its frozen E01F plans.
- No new model inference is required for this correction.

## 8. Fix incomplete E06 behavior and applicability analysis

Priority: P0.

The existing E06 analysis appears to consume only 48 natural records and 96 replay records.

It omits several experiments central to the paper's motivation.

Moreover, E06 currently executes before E01P finishes.

### Required actions

Refactor E06 to analyze all relevant completed experimental populations, including:

- E01 — Natural agents.
- E01F — Frozen agent-generated plans.
- E01P — Live plan-enabled agents.
- E02L — Physical conditional scheduling.
- E03L — Physical ablations.
- E04L — Physical budget sensitivity.
- E08L — Physical resource contention.
- Relevant replay populations.

Execute E06 after all experiments on which it depends have finished.

Alternatively, support incremental analysis followed by a complete final regeneration.

### Required measurements

For each applicable experiment and method, report:

- Number of attempted examples.
- Number of declared plans.
- Valid plan rate.
- Mathematical applicability rate.
- Adapter invocation rate.
- Deduction generation rate.
- Meaningful scheduling intervention rate.
- Planned launch-order divergence.
- Actual physical dispatch divergence.
- Reservation activation.
- Starvation incidence.
- Capacity-conditioned activation.
- Speculation frequency.
- Speculative result adoption.
- Fallback frequency.
- Scheduler overhead.
- Model and tool usage.

Keep denominators explicit.

For example, report:

- Activation among all attempted questions.
- Activation among questions declaring plans.
- Activation among mathematically supported plans.

Do not treat adapter invocation as evidence of practical methodological contribution.

### Acceptance criteria

The regenerated E06 report includes every relevant existing small-run population and distinguishes their execution modes.

---

# PART III — METRICS AND ATTRIBUTION

## 9. Verify joint-success definitions

Priority: P0.

Audit the definitions of:

- `joint_success_answer`
- Evidence completion.
- Answer correctness.
- Budget compliance.
- Deadline compliance.
- Overall investigation completion.

Verify their consistency with the frozen protocol.

The intended metrics must distinguish:

1. Correct answer regardless of execution outcome.
2. Successful completion of the required evidence.
3. Correct answer within budget.
4. Correct answer within the applicable deadline.
5. Correct answer with successful evidence completion and both resource constraints satisfied.

If the current primary endpoint does not implement its documented definition, treat this as a protocol-conformance defect.

Preserve the historical computed values and report the correction explicitly.

Do not silently redefine an endpoint after observing results.

### Required reporting

Generate a failure decomposition identifying:

- Incorrect answer.
- Missing evidence.
- Budget failure.
- Deadline failure.
- Tool failure.
- Invalid plan.
- Timeout.

Allow overlapping failure reasons where appropriate.

The observed 25% controlled joint-success rate should not be described as low answer accuracy unless the native scoring records independently establish that interpretation.

## 10. Verify starvation classification

Priority: P0.

The latest implementation reportedly requires unnecessary expenditure greater than zero before recording STARVATION.

This condition may be necessary in some cases but is not sufficient to establish that unnecessary expenditure caused the failure.

Inspect the causal accounting.

Distinguish:

- Initially infeasible budget.
- Budget insufficiency caused by unnecessary speculative commitments.
- Mandatory tool failures.
- Retry expenditure.
- Missing artifacts.
- Invalid plans.
- Deadline expiry.
- Other failures.

Where possible, verify that the required remaining work would have been affordable without the unnecessary expenditure.

Record ambiguous cases explicitly rather than forcing a causal classification.

Add targeted regression tests.

Do not alter scheduling behavior as part of this diagnostic correction.

## 11. Improve mechanism attribution

Priority: P1.

Some current decision records appear insufficient to distinguish structural deductions from reservation effects.

Ensure that mechanism logging separately identifies:

- Forced early acquisition.
- Latest-start reasoning.
- Structural infeasibility detection.
- Capacity-conditioned information reasoning.
- Information priority.
- Future-budget reservation.
- Generic greedy speculation.
- Ordinary ready-action execution.

For B7 versus B6R, distinguish:

- Different internal deductions.
- Different priority values.
- Different planned launch ordering.
- Different actual action sets.
- Different physical launch times.
- Different outcomes.

Where possible, log the first genuinely different decision and the responsible component.

Do not infer causal performance improvement solely from the presence of a reason code.

---

# PART IV — DEADLINE AND REPLAY DIAGNOSTICS

## 12. Report modeled versus realized deadline pressure

Priority: P1.

The independent small-run analysis found that ordinary parallel B3 meets all 12 E02L physical deadlines, despite some plans being modeled as requiring speculation to meet tighter timing objectives.

Observed evidence-ready times appear to range from approximately 6% to 72% of the allowed deadlines.

This may help explain why structural deductions produce little practical benefit.

### Required actions

For every supported physical plan, report:

- Frozen estimated completion time.
- Perfect-information reference.
- Modeled waiting-policy completion time.
- Modeled speculation opportunity.
- Configured deadline.
- Realized evidence-ready time.
- Realized deadline slack.
- Evidence-ready time divided by deadline.
- Modeled deadline-pressure class.
- Realized deadline-pressure diagnostic.

Distinguish:

- Model-predicted binding conditions.
- Physically observed binding conditions.
- Timing-insensitive investigations.

The realized classification is retrospective analysis only.

Do not use it to alter the confirmatory sample or primary population.

Verify that evidence-ready time and the configured evidence deadline use compatible clocks and timing origins.

Do not recalibrate the frozen deadlines simply because current methods meet them.

## 13. Investigate prospective replay fidelity

Priority: P1.

The latest small campaign reports approximately:

- Prospective MdAPE: 99.9%.
- Prospective interval coverage: 13.7%.
- Cohen's kappa: 0.125.
- Kendall rank agreement: 0.039.
- Paired sign agreement: 57.1%.
- Retrospective MdAPE: 3.6%.

These results are substantially below the intended prospective fidelity target.

Investigate whether there are actual implementation defects involving:

- Time-unit conversion.
- Profile lookup.
- Input-size matching.
- Tool identity mapping.
- Queueing versus service time.
- Warm versus cold execution.
- Timing origin.
- Actual versus estimated action counts.
- Replay and physical plan pairing.
- Failure handling.
- Duplicate or missing records.

Verify the reported 136 matched physical/replay pairs against the complete eligible physical population.

Report the reasons for any excluded records.

If a genuine implementation defect is found, correct it and recompute the fidelity analysis.

If the weak fidelity is simply a limitation of the duration model, preserve and report the negative finding.

Do not fit the profile to the same physical test observations and then describe the resulting fidelity as prospective validation.

Maintain separate prospective and retrospective analyses.

---

# PART V — EXECUTION ACCOUNTING AND MONITORING

## 14. Reconcile execution and result-reuse counts

Priority: P0 for reporting correctness.

The terminal monitor reports:

- Total configurations: 1,258.
- Executed: 974.
- Reused: 232.
- Not applicable: 52.

Independent inspection suggests the raw records contain approximately 348 reuse references, with 858 applicable records lacking reuse references.

Investigate this discrepancy directly.

Possible explanations include:

- Cross-experiment reuse.
- Nested reuse references.
- Per-experiment versus campaign-level counters.
- Reuse introduced during aggregation.
- Duplicate provenance references.
- Incorrect progress-event classification.

Do not assume that every record containing a reuse reference represents a distinct reused physical execution.

### Required accounting

Reconcile:

- Total planned configurations.
- Distinct configuration fingerprints.
- Newly executed configurations.
- Within-experiment reuse.
- Cross-experiment reuse.
- Resumed completed configurations.
- Blocked configurations.
- NOT_APPLICABLE configurations.
- Failed attempted configurations.
- Actual tool requests.
- Actual model requests.

Document the accounting identity used by the monitor.

A terminal 100% progress status means all configurations reached a terminal disposition. It does not mean every scientific execution succeeded.

Ensure the monitor clearly distinguishes campaign completion from successful task completion.

### Acceptance criteria

The progress report, execution plan, raw records and aggregate report reconcile under an explicit provenance-based accounting rule.

Add regression tests for nested and cross-experiment reuse.

## 15. Fix expected model-call accounting

Priority: P1.

The execution preview reports zero model calls for physical fixed-plan experiments, although these experiments generate final answers using a model.

Correct the preview accounting.

Where applicable, distinguish:

- Planner inference calls.
- Final-answer inference calls.
- Natural-agent inference calls.
- Judge calls.
- Unknown dynamically determined calls.

Do not report zero merely because an accurate count is unavailable.

Also investigate why B1 token counts are missing for all 12 natural questions.

If the original harness does not expose token usage reliably, report unavailable rather than zero.

Do not modify the underlying B1 reasoning behavior to obtain token statistics.

## 16. Verify analysis dependencies and execution ordering

Priority: P0.

Ensure that:

- E05b agent-plan references run after frozen plans are available.
- E02F runs after the relevant physical populations finish.
- E06 runs after E01P and all other applicable populations.
- Primary endpoint analysis runs after all required records exist.
- Final report generation runs after statistical analysis.
- Strict auditing checks the final regenerated artifacts.

Preserve safe CPU/GPU concurrency.

Do not introduce unnecessary GPU idle time while executing independent CPU analysis.

## 17. Enforce fail-fast behavior for strict audits

Priority: P0.

The small campaign reached 100% completion despite the final strict audit reporting one failure.

Inspect whether the wrapper propagates the strict audit's nonzero exit status.

The master runner must not advertise a fully verified successful campaign if a required strict audit fails.

Use separate statuses such as:

- EXECUTION_FINISHED
- AUDIT_FAILED
- VERIFIED
- VERIFIED_WITH_WARNINGS

Ensure the terminal monitor and final reports reflect the actual audit disposition.

Add tests showing that a required audit failure produces a clear final failure status.

Do not discard the completed experimental data.

---

# PART VI — SUPPLEMENTARY EXECUTION EFFICIENCY

## 18. Review default supplementary workload

Priority: P1.

The current supplementary-full campaign includes:

- 546 broader benchmark natural rollouts.
- 180 configurations involving the already available backbone.
- 360 blocked second-backbone configurations.

These substantially increase runtime while providing limited direct evidence for the principal research contribution.

Keep these experiments implemented.

Provide a clearly documented essential supplementary execution option prioritizing:

- Extended methodological ablations.
- Deadline sensitivity.
- Resource-capacity sensitivity.
- Robustness.
- Tool-failure sensitivity.
- Physical timing repetitions.
- Detailed mechanism analysis.

Broader benchmarks and single-backbone-only E9 configurations should remain separately selectable.

Do not silently alter the existing frozen main-paper campaign.

Document the complete and essential supplementary workload counts and runtime estimates.

---

# PART VII — VALIDATE EXISTING SMALL RESULTS WITHOUT RERUNNING

## 19. Preserve original results

Do not overwrite or delete:

`outputs/parsec_vl/icaps2027-agentic-experiments/main-small-20261207-010840/`

Preserve:

- Original raw results.
- Original trajectories.
- Original freezes.
- Original statistical reports.
- Original audits.
- Original execution logs.

Create a versioned correction or reanalysis directory that records:

- Parent run identity.
- Original result fingerprints.
- Corrected implementation fingerprints.
- Correction reasons.
- Regenerated statistical outputs.
- Regenerated audits.
- Differences from original reports.

Distinguish historical execution provenance from corrected analysis provenance.

Do not pretend the original experiments executed under the corrected source version.

## 20. Reanalyze the existing small campaign

Using the corrected implementation:

1. Validate every existing raw record.
2. Recompute the primary endpoints.
3. Recompute E02L factorial effects.
4. Recompute E03L factorial effects.
5. Regenerate E01P reports.
6. Extend E05b to supported frozen agent-generated plans.
7. Regenerate comprehensive E06 analysis.
8. Recompute joint-success and failure decompositions.
9. Recompute deadline-pressure diagnostics.
10. Verify replay fidelity.
11. Reconcile execution accounting.
12. Regenerate paper tables and figures.
13. Execute the complete strict audit.

Most of this should require only CPU execution.

Do not rerun the complete small campaign.

If a correction genuinely requires fresh physical execution, explain precisely why, and request authorization before running it. Prefer existing development data, fixtures and targeted tests wherever possible.

---

# PART VIII — REGRESSION TESTS

## 21. Required new tests

Add targeted regression tests covering:

- E01P population-schema validity.
- Inclusion of unsuccessful factorial arms.
- Endpoint-specific factorial denominators.
- Correct factorial main effects and interaction.
- Primary endpoint pairing.
- Failure-aware latency.
- Zero-discordance statistical cases.
- Agent-generated plan inclusion in E05b.
- Correct reference-model scope.
- Comprehensive E06 experiment coverage.
- E06 dependency ordering.
- Joint-success semantics.
- Starvation causal accounting.
- Modeled versus realized deadline separation.
- Replay and physical record matching.
- Model-call preview accounting.
- Within-experiment and cross-experiment reuse.
- Progress-counter reconciliation.
- Strict audit failure propagation.
- Preservation of original result fingerprints.
- Versioned reanalysis and correction provenance.

Run:

```bash
python -m pytest -q tests/parsec_vl
```

Report the complete test results.

The previous regression reported 835 passed and nine skipped.

Do not modify frozen mathematical tests merely to make the regression pass.

---

# PART IX — FINAL FULL-CAMPAIGN READINESS

## 22. Verify the full campaign without executing it

After the corrections:

- Verify both execution replicas.
- Verify the existing E0 profile.
- Verify the development/confirmatory population separation.
- Verify the frozen primary endpoints remain unchanged.
- Verify the original B7 policy remains unchanged.
- Verify every principal experiment remains available.
- Preview the full main campaign.
- Preview the essential supplementary campaign.
- Preview the complete supplementary campaign.

Check:

- Actual configuration counts.
- Supported and blocked conditions.
- Planning and answer-inference requirements.
- CPU/GPU execution order.
- Result reuse.
- Estimated wall time.
- Freeze enforcement.
- Resume compatibility.
- Final audit behavior.

Do not generate or execute confirmatory agent plans during the preview.

Do not launch the full campaign.

## 23. Preserve four-GPU efficiency

Retain the existing deployment:

- Replica A: Qwen on GPU 2, tools on GPU 3.
- Replica B: Qwen on GPU 0, tools on GPU 1.

Use only currently authorized GPUs.

Keep matched experimental arms on the same replica.

Preserve isolated checkpoints and safe execution concurrency.

Do not start additional services or download models.

---

# PART X — REQUIRED DOCUMENTATION AND HANDOFF

## 24. Create a final correction report

Create:

`docs/ICAPS2027_AGENTIC_SMALL_RUN_CORRECTIONS.md`

Include:

1. Original small-campaign findings.
2. Confirmed implementation defects.
3. Findings that could not be reproduced.
4. Root cause of each confirmed defect.
5. Files and functions modified.
6. Regression tests added.
7. Original versus corrected statistical results.
8. Original versus corrected audit results.
9. E05b agent-generated plan coverage.
10. E06 expanded analysis coverage.
11. Corrected execution accounting.
12. Replay fidelity findings.
13. Remaining scientific limitations.
14. Full-campaign readiness.
15. Exact execution commands.

## 25. Update the command catalog

Update:

`docs/icaps2027/agentic_experiments/FINAL_COPY_PASTE_COMMANDS.md`

Provide exact copy-paste commands for:

- Reanalyzing the completed small campaign.
- Auditing the corrected small results.
- Running the complete main-full campaign.
- Running individual principal experiments.
- Running essential supplementary experiments.
- Running all supplementary experiments.
- Monitoring execution.
- Resuming execution.
- Generating final reports.

Include updated runtime estimates.

Preserve the existing four master wrappers.

Do not create a competing experimental framework.

## 26. Required final completion summary

Return the following structured summary:

```text
OVERALL FULL-CAMPAIGN READINESS:

ORIGINAL MATHEMATICAL METHODOLOGY PRESERVED:
ORIGINAL B7 PRESERVED:
FROZEN PRIMARY ENDPOINTS PRESERVED:
ORIGINAL SMALL RESULTS PRESERVED:

E01P SCHEMA FAILURE REPRODUCED:
E01P SCHEMA FAILURE FIXED:
E01P VALID RECORDS:

FACTORIAL SURVIVORSHIP BIAS CONFIRMED:
FACTORIAL ANALYSIS CORRECTED:
E02L FACTORIAL SAMPLE SIZE:
E03L FACTORIAL SAMPLE SIZE:
CORRECTED RESERVATION EFFECT:
CORRECTED DEDUCTION EFFECT:
CORRECTED INTERACTION EFFECT:

PRIMARY ENDPOINT P1:
PRIMARY ENDPOINT P2:
PRIMARY ENDPOINT P3:

E05b CONTROLLED PLAN COVERAGE:
E05b AGENT-GENERATED PLAN COVERAGE:
EXACT REFERENCE VALIDATION:

E06 EXPERIMENT COVERAGE:
E06 DEPENDENCY ORDER CORRECTED:

JOINT-SUCCESS SEMANTICS VERIFIED:
STARVATION ACCOUNTING VERIFIED:
MECHANISM ATTRIBUTION:

DEADLINE-PRESSURE DIAGNOSTICS:
PROSPECTIVE REPLAY FIDELITY:
RETROSPECTIVE REPLAY FIDELITY:

TOTAL RESULT CONFIGURATIONS:
ACTUALLY EXECUTED CONFIGURATIONS:
REUSED CONFIGURATIONS:
NOT_APPLICABLE CONFIGURATIONS:
ACCOUNTING RECONCILED:

EXPECTED MODEL-CALL ACCOUNTING:
STRICT AUDIT FAILURE PROPAGATION:

ORIGINAL AUDIT:
CORRECTED AUDIT:
NEW REGRESSION TESTS:
COMPLETE REGRESSION RESULTS:

MAIN FULL PREVIEW:
MAIN FULL ESTIMATED RUNTIME:
ESSENTIAL SUPPLEMENTARY PREVIEW:
ESSENTIAL SUPPLEMENTARY ESTIMATED RUNTIME:
COMPLETE SUPPLEMENTARY ESTIMATED RUNTIME:

COMPLETE SMALL CAMPAIGN RERUN: NO
FULL CAMPAIGN EXECUTED: NO

REMAINING IMPLEMENTATION BLOCKERS:
REMAINING SCIENTIFIC LIMITATIONS:

CORRECTED ANALYSIS DIRECTORY:
CORRECTION REPORT:
UPDATED COMMAND CATALOG:

RECOMMENDED FULL EXECUTION COMMAND:
RECOMMENDED ESSENTIAL SUPPLEMENTARY COMMAND:
RESUME COMMAND:
MONITOR COMMAND:
```

---

# PART XI — NONNEGOTIABLE RESEARCH CONSTRAINTS

## 27. Do not change scientific outcomes

The following observations are not implementation defects by themselves:

- B7 matches B6R.
- B3 consumes fewer credits.
- Structural deductions have no measurable effect.
- Capacity-conditioned reasoning rarely activates.
- Natural agents rarely produce plans.
- Agent-generated plans are simple.
- Prospective replay fidelity is poor.
- Answer accuracy is low.

Investigate whether measurement or implementation errors exist.

If no genuine error exists, retain these findings exactly as observed.

Do not:

- Weaken B6R or B3.
- Modify B7 to outperform the baselines.
- Select easier or more favorable questions.
- Change budget or deadline settings based on observed outcomes.
- Remove unsuccessful experiments.
- Change primary endpoints after seeing results.
- Misrepresent replay performance as physical performance.
- Claim mathematical or practical guarantees outside their supported assumptions.

## 28. Operational constraints

Do not:

- Commit, push or reset.
- Delete existing results.
- Overwrite original freezes.
- Modify frozen mathematical evidence.
- Download models.
- Start paid external services.
- Interfere with unrelated GPU workloads.
- Execute the complete small campaign again.
- Execute the confirmatory full campaign.

## 29. Final instruction

Complete the targeted corrections, regenerate the existing small-run analyses and verify the full-campaign preview.

Prioritize scientific correctness over additional experimental breadth.

The final goal is a correctly audited, statistically valid and reproducible experimental framework that can evaluate PARSEC-VL honestly, regardless of whether the confirmatory results are positive or negative.

Once these corrections are complete, stop.

The researcher will execute the final confirmatory campaign separately.