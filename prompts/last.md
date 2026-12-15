# FINAL MASTER IMPLEMENTATION TASK: BICAS-VL for ICAPS 2027

## 1. Your role and ultimate objective

Act as a senior planning and scheduling researcher, mathematical optimization specialist, agentic AI engineer, experimental scientist, and HPC deployment engineer.

You are responsible for the final comprehensive development, correctness validation, experimental preparation, and deployment of our research paper:

**BICAS-VL: Budgeted Information-Aware Conditional Action Scheduling for Vision-Language Agents**

Target venue: **ICAPS 2027 Main Track — Long Paper**

Full-paper submission deadline: December 15, 2026, at 6:59 AM EST.

We have completed the original mathematical research, implemented B7, and finished a large main-paper experimental campaign on RIT TIGRIS. We subsequently conducted an extensive analysis of its results and obtained an independent research review.

Your task is to incorporate those findings, resolve the identified weaknesses, implement the improved methodology, and prepare the final comprehensive experimental campaign.

This should be our final substantial implementation cycle before submission.

The goal is to produce a method that is:

- Mathematically rigorous.
- Algorithmically substantive.
- Correct under its declared assumptions.
- Efficient in practical execution.
- Competitive against strong scheduling baselines.
- Applicable to meaningful vision-language agent investigations.
- Experimentally valid and reproducible.
- Portable across our PI cluster, TIGRIS and SPORC environments.

The desired outcome is a strong ICAPS long-paper contribution combining mathematical structure, an algorithm derived from that structure, and compelling empirical evidence.

**Do not change the research direction. Improve the existing research.**

Do not manufacture favorable experimental results, weaken baselines, silently change evaluation objectives, or claim improvements that have not been demonstrated.

We want the strongest genuine performance achievable within the existing research formulation.

---

# 2. Repository, existing implementation and supplied evidence

Repository:

https://github.com/mdakilraihaniftee/BITE-harness

Existing research branch:

`icaps_27`

Frozen commit used for the completed original TIGRIS main campaign:

`2379a2dcb46e71eef7a448e8710610c9a5d662c1`

Original campaign:

`tigris-main-20261210-022956`

Original campaign disposition:

`VERIFIED_WITH_WARNINGS`

Reported verification:

- 15 main experiment modules completed, excluding the earlier E0 calibration.
- 6,715 configurations accounted for.
- 1,746 assigned physical configuration records.
- 400 cross-experiment reused physical records.
- 1,346 non-reused physical configuration records.
- 794 non-reused fixed-plan physical configuration records.
- 2,395 recorded fixed-plan tool timing entries.
- 284 audit checks passed.
- Zero audit failures.
- One warning concerning the lack of A4 replay scheduling-trace effects.

The available materials include:

1. `BICAS-VL-scientific-review.zip`.
2. The previous assistant's detailed experimental diagnosis.
3. The independent reviewer report, `BICAS-VL — Independent Research Review for ICAPS 2027.md`.
4. The assistant's subsequent independent validation and mathematical corrections to the reviewer report.
5. Existing mathematical proof documents and computational certificates.
6. Existing experimental configurations, scripts, deployment tools and tests.
7. Existing PI cluster development results.
8. Completed TIGRIS main experimental records.
9. Supplementary campaign evidence, if available.

Read these materials carefully before implementation.

Independently verify important claims against the source code and raw records. Do not assume that either previous analysis is completely correct.

Where a reviewer recommendation conflicts with mathematical correctness, follow the corrected specification in this task and explicitly document the issue.

---

# 3. Standing requirements and restrictions

## 3.1 Preserve the original scientific evidence

The original B7 methodology and results must remain available.

- Do not overwrite original campaign outputs.
- Do not regenerate existing frozen agent plans in place.
- Do not modify original protocol fingerprints.
- Do not silently replace historical B7 with B8.
- Do not erase unfavorable results.
- Do not change running supplementary campaigns.
- Do not change the frozen checkout used by active cluster jobs.

Develop B8 in a separate branch or isolated worktree.

Maintain an explicit mapping between:

- Original B7 implementation.
- Corrected experimental infrastructure.
- Revised B8 implementation.
- New experiment results.

Where infrastructure corrections affect measurements, distinguish historical B7 results from B7 evaluated under the corrected common infrastructure.

## 3.2 Computational authorization

Initially perform source inspection, implementation and CPU-only development tests.

Do not launch expensive GPU experiments, download new models, invoke paid APIs, or submit large cluster campaigns without my authorization.

I intend to run the final experiments myself. Prepare everything necessary for me to execute them efficiently.

Do not commit or push changes without approval.

Do not print secrets, authentication tokens or private credentials.

## 3.3 Scientific integrity

The original test outcomes have already been inspected during development of B8. Consequently, they cannot constitute untouched confirmatory evidence for B8.

They may be used as:

- Historical B7 confirmatory evidence.
- B8 development evidence.
- Retrospective diagnostics.
- Duration-estimator training and validation data.
- Regression test evidence.

B8 confirmation must use a newly frozen population with verified non-overlap against previously accessed evaluation populations.

Do not describe a rerun on the old population as independent confirmation.

---

# 4. Preserve the original research problem and motivation

BICAS-VL addresses budgeted information-aware conditional action scheduling for vision-language agents.

Vision-language agents use tools such as:

- SAM3 object grounding and segmentation.
- OCR.
- Depth estimation.
- Camera trajectory estimation.
- Image zooming and cropping.
- Other existing perception and reasoning tools supported by the codebase.

The necessity of future actions depends on earlier observations.

Launching a speculative action may reduce latency, but it can irreversibly consume tool credits and occupy resources needed by other actions.

Waiting for information may avoid unnecessary expenditure but create deadline failures.

The scheduling problem therefore includes:

- Conditional action requirements.
- Irreversible acquisition costs.
- Hard budgets.
- Deadlines.
- Partial information.
- Nonanticipative policies.
- Shared renewable resources.
- Artifact availability.
- Precedence dependencies.
- Information-dependent decisions.
- The trade-off between observing, waiting and committing resources.

For example, a visual question asks:

"How many cars are parked in front of the shop named ABC?"

The agent may need storefront grounding, OCR, car grounding, zooming or depth estimation.

Some actions are independently executable. Others require artifacts from earlier calls. Additional OCR may be unnecessary once the shop name is identified. Depth estimation may be unnecessary when the spatial association is already clear.

The scheduler must determine when to acquire observations, reserve resources, execute necessary actions, and speculatively purchase uncertain actions.

Preserve this motivation and mathematical formulation.

Do not turn the project into a general VQA optimization system, model-training project, unrelated planning framework or generic stochastic scheduler.

---

# 5. Preserve and strengthen the existing mathematical contributions

Our existing mathematical research includes the following, within its precise supported scope:

## 5.1 Capacity-free theory

- Observe-early, commit-late normal form.
- Mandatory observation backbone.
- Greatest feasible latest-start tables.
- Least necessary irreversible acquisition sets.
- Coordinatewise minimum sufficient budgets.
- Progressive information refinement.
- Compact information-state representations.
- Exact results for supported robust and scalar objectives.
- Complexity results concerning loose and binding budgets.

## 5.2 Finite-capacity theory

- Necessary scheduling bounds.
- Resource-conditioned latest-start windows.
- Capacity-conditioned information separation.
- Additional necessary acquisitions caused by delayed information.
- Iterative structural deductions.
- Checkable mathematical certificates.

The central theoretical insight is that finite resource capacities can delay the earliest time when uncertain worlds become distinguishable.

This can force an irreversible purchase before information is available, including purchases in worlds where that action is ultimately unnecessary.

The existing research does not claim general exactness for arbitrary finite-capacity scheduling.

## 5.3 Retained computational evidence

The existing mathematical evidence includes:

- 324 confirmatory records.
- 318 supported instances.
- 636 strict-below SMT checks reported UNSAT.
- Structural-relaxation and exact-reference experiments.

Reported gap results include:

| Method | Exact closures | Closed or materially reduced |
|---|---:|---:|
| X7 | 24/106 | 29/106 |
| X9 | 50/106 | 68/106 |
| X11 | 74/106 | 88/106 |

Verify the exact definitions and raw evidence before reproducing these numbers.

Distinguish contributions from the original structural mechanism from generic scenario-group optimization.

Do not incorrectly attribute all X11 improvements to the original information-separation mechanism.

Preserve these theoretical experiments and their provenance.

---

# 6. Confirmed weaknesses of the original B7 methodology

The independent review identified important weaknesses that must be addressed.

## 6.1 Physical scheduling deadlines were too loose

In the original E02L physical experiments, the median completed investigation consumed approximately 30% of its deadline.

B3, B6R and B7 all completed evidence in 28 of 32 investigations.

All completed investigations met their deadlines.

The four unsuccessful investigations were associated with unsatisfied tool results, rather than completed evidence arriving too late.

Consequently, the original physical operating point provided limited opportunity for the distinctive deadline-driven mechanism to help.

Ordinary ready-action parallel execution achieved the same success with lower expenditure.

Do not remove this result. Explain it as evidence about a slack operating regime.

## 6.2 The original B7 buys deadline insurance too early

B7 launches mathematically forced acquisitions as soon as they become physically ready.

This is not equivalent to committing at the latest feasible time.

In four harmful-speculation investigations, B7 purchases one extra unnecessary action relative to B6R.

Those purchases explain the entire primary unnecessary-credit difference:

4 / 32 = 0.125 additional credits per investigation.

However, these purchases are not simply mathematical mistakes. Under the declared deterministic model, they protect deadlines in alternative worlds where waiting may be insufficient.

The problem is premature commitment under inaccurate estimates.

In three of the four observed traces, the distinguishing observation completed before the estimated latest start of the speculative action.

Timed commitment could potentially avoid those purchases.

This remains a counterfactual hypothesis until physically validated.

## 6.3 The duration model is inaccurate

Reported prospective replay results:

- Median absolute error: approximately 1.449 seconds.
- Median absolute percentage error: approximately 190.5%.
- Success agreement: approximately 71.05%.
- Nominal p10–p90 interval coverage: approximately 16.2%.

Retrospective replay using measured durations is much more accurate.

The duration model must therefore account for execution context.

A single tool-wide median or a single global scaling factor is insufficient.

## 6.4 The original exact-reference experiment misses the main mechanism

E05b constructs ReplaySettings without a deadline or budget.

B7's mathematical adapter consequently returns NO_DEADLINE.

The experiment is valid as an unconstrained robust-makespan comparison, but it does not evaluate the complete deadline-constrained acquisition mechanism.

Preserve the original E05b.

Add a corrected E05b-v2 that evaluates the actual constrained problem.

## 6.5 Deadline and budget calibration are not jointly consistent

The existing deadline anchors were computed independently of the paired binding budget.

This can produce operating points that no policy can satisfy.

The reviewer reports 22 of 96 replay models potentially affected. Independently verify this count using time-zero exact feasibility analysis.

Do not confuse initial infeasibility with infeasibility caused by earlier scheduling decisions.

There are also inconsistencies between millisecond-quantized reference durations and unquantized replay durations.

Fix these for the new protocol.

## 6.6 Structural mechanism attribution is confounded

The current shadow policy disables both structural deductions and budget reservation.

Changes caused by reservation can therefore be incorrectly attributed to mathematical deductions.

Implement independent mechanism comparisons.

## 6.7 Natural-agent execution rarely activates the scheduler

Reported original E01 natural-agent results:

| Metric | B1 | B3 | B6 | B7 |
|---|---:|---:|---:|---:|
| Correct answers | 57 | 53 | 56 | 54 |
| Examples | 120 | 120 | 120 | 120 |
| Mean latency, seconds | 31.74 | 62.49 | 86.83 | 81.64 |
| Mean tool calls | 1.18 | Approximately 5.98 | 7.27 | 7.08 |
| Mean model requests | 2.22 | 13.21 | 14.43 | 14.21 |

B7 invokes its mathematical plan adapter in zero of 120 natural questions.

In plan-enabled execution, it invokes the adapter in one of 24 questions, with no meaningful scheduling intervention.

The original natural integration is primarily a one-shot alternative-branch selection mechanism rather than the repeatedly updated action-level scheduler used in controlled experiments.

Do not claim that B8 improves natural agent execution unless this integration is actually implemented and validated.

## 6.8 Agent-generated plans are usually too simple

The original frozen candidate inventory contains 144 candidates:

- 34 eligible.
- 72 not conditional.
- 12 malformed.
- 10 invalid.
- 8 not physically executable.
- 8 with too few actions.

Most eligible plans contain only two actions and one guarded fallback.

All seven scheduling methods achieved the same reported answer correctness on those eligible plans.

The current plan language and conversion expose limited information-dependent structure.

Improve the integration conservatively, without artificially increasing plan complexity or forcing tools that are not needed.

---

# 7. Final proposed method: Verified Commit-Late BICAS-VL

Use B8 as the internal identifier of the revised method.

The paper title remains BICAS-VL.

The final methodology should implement the following principle:

**Observe early when compatible with resource feasibility, reserve the resources needed for potential obligations, and commit irreversible acquisitions only when a verified feasible continuation requires them.**

The method must distinguish:

1. Knowing that an acquisition is necessary in a mathematical model.
2. Knowing that it must occur before a deadline.
3. Knowing that it must occur before information arrives.
4. Knowing that it must occur immediately.
5. Knowing that postponement preserves a feasible continuation.

These are different concepts.

Do not treat a necessary condition as an automatically sufficient scheduling instruction.

The revised architecture consists of:

- Observable scheduling-state construction.
- Context-conditioned duration estimation.
- Existing structural mathematical deductions.
- Feasible-continuation construction and verification.
- Scenario-aware budget reservation.
- Timed commitment.
- Slack-aware non-speculative execution.
- Explicit fallback behavior.
- Event-driven replanning.

---

# 8. Formal scheduling model and objective

Preserve the existing investigation model and mathematical objects.

At a scheduling state s, maintain:

- Current observable time.
- Completed, pending, running, failed and cancelled actions.
- Observed tool outcomes.
- Remaining compatible worlds.
- Available input artifacts.
- Already committed credits.
- Remaining budget.
- Active resource allocations.
- Action dependencies.
- Pending commitments.
- Current verified continuation, if available.

The policy must use only observable information.

Never provide the policy with:

- The actual hidden world.
- Future tool results.
- Ground-truth answers.
- Future measured durations.
- Evaluation scores.
- Unobserved test labels.

## 8.1 Revised optimization hierarchy

For the new constrained evaluation, use the following hierarchy:

1. Hard budget compliance.
2. Deadline feasibility in every declared world when feasible.
3. Minimum expected irreversible expenditure among deadline-feasible policies.
4. Minimum expected completion time as a tie-breaker.

Treat this as a declared lexicographic objective.

Preserve the historical B7 objective and historical scoring separately.

If the existing reference implementation cannot optimize this complete objective exactly, do not substitute robust makespan and call it equivalent.

Use an exact constrained reference where supported, or report certified bounds and feasible policy values with correct labels.

## 8.2 Infeasible and uncertain states

Distinguish at least:

- FEASIBLE_WITNESS.
- PROVEN_INFEASIBLE.
- FEASIBILITY_UNKNOWN.
- AT_RISK.
- UNSUPPORTED_MODEL.
- DEADLINE_ALREADY_MISSED.
- REQUIRED_EVIDENCE_UNAVAILABLE.

The absence of a contradiction is not a proof of feasibility.

The absence of a feasible witness within a computation limit is not proof of infeasibility.

When the deadline cannot be protected, retain hard-budget safety and use a declared protected best-effort policy.

---

# 9. Implement three scheduling modes

## Mode A: Wait safely

Construct or evaluate a non-speculative continuation.

If it is verified to meet the deadline and budget in every declared compatible world, avoid discretionary speculative expenditure.

If the policy purchases exactly the required actions in each world, it attains the mandatory expenditure lower bound under nonnegative irreversible charges.

This should allow B8 to behave competitively in slack regimes where B3 is already effective.

Do not add speculation simply because there is spare budget.

## Mode B: Reserve and commit

If waiting cannot provide the required deadline protection:

1. Compute the existing mathematical deductions.
2. Identify potentially necessary insurance acquisitions.
3. Reserve the required expenditure.
4. Construct a feasible continuation.
5. Determine candidate commitment times.
6. Verify that delaying each commitment preserves the relevant obligations.
7. Dispatch only when required or when the protected commitment time is reached.
8. Reevaluate when an observation arrives.

The method should acquire information early, provided doing so does not invalidate resource feasibility.

## Mode C: Protected recovery

When the model is unsupported, the continuation becomes infeasible, or the configured deadline protection cannot be established:

- Preserve causality.
- Preserve hard-budget compliance.
- Preserve resource feasibility.
- Apply a declared fallback.
- Record precisely why the fallback occurred.
- Do not continue buying deadline insurance merely to improve activation statistics.

Use B6R or another explicitly defined protected policy as the fallback.

Do not claim modeled dominance over B6R merely because the fallback locally resembles B6R.

---

# 10. Context-conditioned duration estimator

Implement a small, practical estimator before introducing unnecessarily complex machine-learning models.

Recommended initial features:

- Tool identity.
- Original image versus derived crop.
- Actual input image resolution.
- Number of input images.
- Available query characteristics.
- Warm/cold service state.
- Cache policy.
- Resource concurrency.
- Execution backend.
- Hardware fingerprint.
- Elapsed duration of running actions.

Only use features available at decision time.

Do not infer unavailable input sizes from unrelated original-image dimensions.

If crop dimensions or other important features are absent from existing evidence, collect the missing metadata in a small development calibration campaign.

## 10.1 Hierarchical estimates

For each action, provide:

- Optimistic duration estimate d_lo.
- Nominal duration estimate d_nom.
- Conservative duration estimate d_hi.

Initially use empirical quantiles such as p10, p50 and p90, with a documented hierarchical backoff.

For example:

1. Tool × input kind × actual input-size bin.
2. Tool × input kind.
3. Tool identity.
4. Validated deployment-specific fallback.

Choose minimum cell sample sizes before final evaluation.

Record sample counts, uncertainty, estimation source and fallback level.

## 10.2 Development data and leakage protection

Use existing non-reused physical development traces.

Split by original question or investigation group, not individual tool invocation.

Keep related arms and reused configurations together.

Do not train on the independent B8 confirmation population.

Maintain separate profiles for materially different hardware environments.

## 10.3 Residual duration

For running operations, use elapsed-conditioned estimates rather than automatically setting the remaining duration to 1 ms when the nominal duration has expired.

Implement explicit behavior when the observed elapsed duration exceeds the calibration range.

A zero theoretical lower bound, conservative empirical fallback and nominal remaining estimate must be distinguished.

If the mathematical engine requires positive durations, document and test a sound relaxation rather than introducing an arbitrary positive lower bound that might invalidate a proof.

## 10.4 Calibration evaluation

Report:

- MAE.
- Median absolute percentage error.
- Absolute-error quantiles.
- Signed error and systematic bias.
- Prediction interval coverage.
- Interval width.
- Per-tool and per-context results.
- Plan-level joint interval coverage, where meaningful.
- Hardware-specific calibration results.

Use a proposed initial diagnostic gate of at least 70% held-out marginal coverage for nominal p10–p90 intervals, compared with the original approximately 16% coverage.

Do not inflate intervals indefinitely just to satisfy coverage.

Report the trade-off between interval width and usefulness.

Empirical quantiles are not guaranteed physical bounds.

---

# 11. Mathematical correction: timed duration-relaxation lemma

Develop and validate the following statement.

Under the timed, start-independent, world-invariant-duration model, with identical obligations, guards, charges, releases and resource capacities, a componentwise decrease in durations cannot destroy the feasibility of an existing policy's start-table and paid-set projection, provided the policy may emulate the original observation schedule.

A policy in the shorter-duration model can reproduce the original start times and deliberately defer information usage until the corresponding virtual completion dates.

Resource intervals shrink, prerequisite completion is no later, and irreversible charges remain unchanged.

Consequently, valid necessary acquisition facts, latest-start facts and infeasibility certificates derived under a relaxed lower-duration model transfer to a longer-duration model under these assumptions.

Important restrictions:

- This argument does not automatically hold under a strict LOCAL_COMPLETION_EVENT-only contract.
- The emulation may require timer-triggered decisions.
- Durations must not introduce additional information distinguishing worlds unless that channel is explicitly modeled.
- Physical duration variability, cache effects and contention must not be presented as satisfying these assumptions automatically.
- An empirical lower quantile is not a guaranteed lower bound.

Add a formal proof document and counterexamples for unsupported conditions.

Test the statement using independently verified small models.

Do not assume that the sets of facts produced by two incomplete deduction engines must be nested. Test semantic validity of derived facts, not merely output-set inclusion.

---

# 12. Separate necessary facts from sufficient witnesses

The revised method must distinguish three objects.

| Object | Meaning |
|---|---|
| Lower-duration necessary facts | Universal necessary conditions under the supported model |
| Conservative feasible witness | An explicit verified continuation |
| Nominal policy evaluation | Estimated performance of feasible alternatives |

The existing mathematical engine produces necessary conditions.

It does not automatically produce a sufficient finite-capacity policy.

A latest-start bound of 4 seconds establishes that a feasible policy must start the action no later than 4 seconds.

It does not establish that starting at 4 seconds is feasible.

The resource might be occupied. A required artifact might not exist. Another deadline-critical action might be blocked.

Therefore, never treat a necessary latest-start bound as a verified commitment time.

---

# 13. Verified commitment-time implementation

Implement timed commitment using an explicitly supported dispatch contract.

Timer events extend the current practical completion-event loop.

Review the existing TIMED mathematical contract and independent policy verifier carefully.

Do not assume that a solver whose enumeration uses event-driven dominance can automatically optimize every new adaptive timer policy without reviewing its objective and assumptions.

## 13.1 Capacity-free supported case

Where the exact normal-form assumptions hold, use the existing greatest latest-start table and least-acquisition characterization directly.

Use the theory to derive commitment times and required reservation.

## 13.2 Finite-capacity case

Use an explicit feasible continuation witness.

Generate a bounded set of candidate commitment times from:

- Current time.
- Necessary latest-start bounds.
- Verified incumbent start times.
- Scheduled resource-release times.
- Predicted observation-completion dates.
- Other justified event dates.

Verify each candidate under the declared model.

Do not use unrestricted bisection on a presumed monotone safe-start predicate.

Under finite capacity, the safe-start set can be disconnected.

For example, starting an action at time zero may be feasible, starting at time 0.5 may block a critical action, and starting at time 2 may be feasible again.

Add this counterexample as a regression test.

Do not fall back to an unverified latest-start bound when verification fails.

## 13.3 Conservative continuation semantics

Verifying an adaptive greedy policy under one upper-duration vector does not prove that the same greedy policy succeeds under every faster realization.

Earlier completions can change greedy dispatch order and resource contention.

Where claiming conditional duration-envelope safety, retain a verified conservative schedule or contingent policy that protects its starts and resource intervals.

The actual execution may emulate that policy using virtual observation dates.

Exploit earlier observations only after verifying the revised continuation.

If the duration envelope is violated or the actual outcome falls outside the modeled support, invalidate the affected witness and enter the declared risk or fallback mode.

## 13.4 Multiple commitments

Check delayed acquisitions jointly, not only independently.

Two individually feasible commitments may be jointly infeasible because of shared capacity or budget.

The verifier must check the complete selected continuation.

---

# 14. Scenario-aware reservation without double counting

Implement reservation as a separate accounting object.

Reservation must not be counted as physical expenditure.

For each compatible world w, define:

- Remaining mandatory actions M_w.
- Remaining insurance obligations I_w from the verified policy.
- Already purchased actions P.

Use the union of obligations, avoiding double counting.

A suitable reservation expression is:

R(s) = max over compatible worlds of the sum of charges of actions in (M_w union I_w) excluding already purchased actions.

Use the actual action charges rather than merely counting action identities.

For retries or repeated purchases, account for charge-per-attempt semantics explicitly.

An action already paid for must not be reserved again unless a retry legitimately incurs another charge.

A new purchase is admissible only when:

- It is physically legal.
- Its charge fits the hard budget.
- The remaining protected obligations can still be funded.
- Its resource use does not invalidate the retained witness.

Reservation can be released when observations prove the corresponding action unnecessary.

Log reservations, releases and committed expenditures separately.

---

# 15. Final B8 scheduling algorithm

Implement a practical bounded method, not an unnecessarily large general-purpose search framework.

Conceptual pseudocode:

```python
def decide_b8(state):
    validate_observable_state(state)

    estimates = duration_estimator(state)

    necessary = derive_necessary_facts(
        state,
        durations=estimates.lower
    )

    if necessary.proven_infeasible:
        return protected_best_effort(
            state,
            reason="PROVEN_INFEASIBLE"
        )

    waiting_policy = construct_non_speculative_policy(
        state,
        estimates
    )

    if verify_continuation(
        waiting_policy,
        state,
        estimates.conservative
    ):
        return execute_verified_waiting_policy(
            waiting_policy
        )

    incumbent = construct_verified_incumbent(
        state,
        estimates
    )

    if not incumbent.verified:
        return protected_at_risk_policy(state)

    candidates = generate_commitment_candidates(
        state=state,
        incumbent=incumbent,
        necessary_facts=necessary
    )

    best = incumbent

    for candidate in candidates:
        if not verify_continuation(
            candidate,
            state,
            estimates.conservative
        ):
            continue

        if modeled_objective(candidate) < \
           modeled_objective(best):
            best = candidate

    reserve_remaining_obligations(best)

    return {
        "dispatch": best.immediate_actions,
        "wakeup": best.next_verified_timer,
        "continuation": best,
        "mode": "VERIFIED_COMMIT_LATE"
    }
```

This pseudocode is conceptual. You must implement it consistently with the existing architecture.

A feasible incumbent may come from:

- Exact capacity-free construction.
- An existing feasible conservative policy.
- Protected greedy continuation.
- Immediate insurance acquisition.
- Another independently verified candidate.

Where B6R itself is infeasible, do not describe it as a feasible incumbent.

Preserve a previously verified continuation across replanning epochs when still applicable.

Do not discard the incumbent merely because a later search is interrupted.

Optional limited rollout over a small set of alternative dispatches is acceptable if development results justify its computational cost.

Full exponential search is not required for this final implementation.

---

# 16. Event-driven physical and replay execution

Implement timer support in both replay and physical execution.

Required event types:

- Action completion.
- Tool failure.
- Observation availability.
- Timer wake-up.
- Deadline/risk event where applicable.
- Stale commitment cancellation.
- Retry eligibility.

At a timer date, reevaluate the current observable state.

When an observation and timer occur at exactly the same logical time, process the observation before deciding whether to acquire insurance.

Required behavior:

- No busy polling.
- Use monotonic wall-clock timing in physical execution.
- Maintain resource and budget invariants.
- Handle timers even when no operation is running.
- Prevent stale timers from triggering invalid purchases.
- Prevent zero-time event loops.
- Avoid recursive safe-start verification calling the same unrestricted scheduler indefinitely.
- Include scheduling and verification overhead in appropriate physical latency metrics.
- Measure actual timer wake-up delay.
- Use a development-calibrated commitment margin.

A fixed 50 ms margin may be evaluated as an initial development setting, but must not be assumed universally safe or selected after observing confirmation outcomes.

Use consistent event ordering across reference, replay and physical implementations.

---

# 17. Correct residual-model and observation handling

Review `phase4_adapter.py`, `live_tools.py` and associated investigation conversion.

## 17.1 Failed required actions

Do not treat a permanently failed required action as successfully completed simply because it is excluded from a relaxed model.

A relaxation may omit that operation when deriving certain lower bounds, but the physical evidence obligation remains unsatisfied.

Maintain separate model and executor status.

Distinguish:

- Retry permitted.
- Retry exhausted.
- Required artifact unavailable.
- Alternative evidence path available.
- Investigation infeasible under current obligations.

## 17.2 Observation semantics

Distinguish:

- Successful positive observation.
- Successful negative observation.
- Unsatisfied evidence condition.
- Missing required artifact.
- Invalid tool response.
- Transport or backend failure.
- Timeout.
- Unsupported observation outcome.

For example, an OCR call returning no text may provide legitimate negative evidence. It does not automatically satisfy an obligation requiring readable text.

Preserve the original scientific evidence semantics and test every change.

## 17.3 Support-world consistency

If an observed outcome is inconsistent with every declared world, do not silently retain the previous support and continue as though the model were valid.

Record a model mismatch and use a declared recovery path.

## 17.4 Failure attribution

Classify equivalent physical events consistently across methods.

Count budget starvation only when there is appropriate evidence of a budget-related refusal.

Do not classify a tool outcome failure as starvation solely because the method uses reservation.

---

# 18. Improve natural-agent integration conservatively

The primary P0 goal is a correct common scheduling core for:

- Controlled fixed-plan physical execution.
- Frozen agent-generated plans.
- Deterministic evaluation.
- Trace replay.

However, we should improve the existing natural integration wherever it can be done safely within the remaining time.

## P0 natural correctness fixes

- Fix cumulative budget accounting for appended alternative branches.
- Use actual action charges.
- Pass actual remaining budgets when available.
- Use validated resource capacities.
- Do not invent a hard MODERATE deadline when the natural task has no declared deadline.
- Record whether a valid conditional plan reaches the scheduler.
- Distinguish unsupported, nonconditional and genuinely conditional plans.
- Reduce demonstrably redundant calls without compromising evidence obligations.

## P1 unified integration

If feasible, route supported explicit natural plans through the same B8 action-level scheduling core.

Use existing interfaces and plan schemas wherever possible.

Avoid extra planning-model requests unless necessary.

All relevant comparison methods must receive the same planning capabilities, prompts and inputs.

Preserve direct answering and ordinary incremental tool use when conditional planning is unnecessary.

Do not force all natural questions into complex tool plans.

If full event-level integration cannot be validated before the deadline, retain the original natural evaluation as an applicability study and explicitly report the limitation.

Do not launch a large new natural-agent campaign for an unvalidated integration.

## P2 richer plan language

Only implement broader observation-dependent plan syntax if the P0 and P1 work has passed validation and sufficient time remains.

Do not introduce a new unsupported planning language merely to create more favorable scheduling opportunities.

---

# 19. Fix mechanism attribution and instrument every decision

Implement separate mechanism counters for:

- Mathematical adapter invocation.
- Supported model.
- Necessary acquisition deduction.
- Latest-start deduction.
- Capacity-conditioned strengthening.
- Proven infeasibility.
- Verified feasibility.
- Reservation changed the dispatch.
- Structural deduction changed the dispatch.
- Information priority changed the dispatch.
- Timer delayed acquisition.
- Observation cancelled a reservation.
- Insurance physically purchased.
- Insurance proved unnecessary.
- Slack-aware waiting selected.
- Verification accepted a delayed commitment.
- Verification rejected a delayed commitment.
- Fallback.
- Duration-envelope violation.
- Timer wake-up delay.
- Search or verification overhead.

Perform independent shadow comparisons:

1. Identical policy with deductions disabled.
2. Identical policy with reservation disabled.
3. Identical policy with information priority disabled.
4. Identical policy with timer commitment disabled.
5. Level E versus Level B deductions.
6. Identical policy with feasibility-guided improvements disabled.

Keep common policy settings fixed when attributing one component.

Do not attribute reservation-driven decisions to structural deductions.

Log dispatch sets and the reasons for differences.

Instrumentation should not materially alter the scheduling decisions.

---

# 20. Baseline and ablation requirements

Preserve all relevant existing baselines.

## 20.1 Core comparison methods

| Method | Description |
|---|---|
| B0 | Backbone-only, where supported |
| B1 | Original OpenVLHarness |
| B2 | Sequential execution |
| B3 | Ready-action parallel execution |
| B4 | Existing critical-path scheduler |
| B5 | Eager speculation |
| B6 | Budget-aware selective greedy speculation |
| B6R | Protected greedy with future-budget reservation |
| B6D | Structural deductions without reservation |
| B6DR | Structural deductions with reservation |
| B7 | Original proposed BICAS-VL |
| B8 | Verified Commit-Late BICAS-VL |

Do not weaken B6R.

## 20.2 New necessary controls

Implement suitable new identifiers for:

| Method | Purpose |
|---|---|
| B7-T | Original B7 plus timed commitment, with all other components held fixed where possible |
| B6DR-T | Structural deductions and reservation plus timing |
| B6R-T | Generic protected timed scheduling without the distinctive structural deductions |
| B8-NoDed | B8 without structural deductions |
| B8-LevelB | B8 using precedence-only or normalized information deductions |
| B8-NoTimer | B8 without delayed commitment |
| B8-E0 | B8 using original E0 duration estimates |
| B8-NoWait | B8 without the slack-aware waiting gate |
| B8-NoReserve | Reservation ablation, preserving the hard cap |
| B8-NoVerify | Diagnostic heuristic ablation; never claim verified feasibility for it |
| B8-Rollout | Optional limited continuation improvement |

Some combinations may be scientifically redundant or unsupported.

Use an explicit registry and documented applicability rules.

Do not fabricate an ablation by assigning two names to identical configurations.

## 20.3 Fair comparisons

All relevant methods must share:

- Input questions.
- Conditional plans.
- Tool capabilities.
- Model backbone.
- Resource capacities.
- Budget.
- Deadline.
- Duration information where applicable.
- Cache policy.
- Answer-generation procedure.
- Execution conditions.

A generic timer-capable and slack-aware baseline is essential.

Otherwise, B8 could appear better merely because it is allowed to make decisions at timer epochs.

Use equal computation limits when comparing bounded verification or search mechanisms.

Clearly separate comparisons that preserve historical B7 from comparisons that share corrected common infrastructure.

---

# 21. Correct reference optimization and operating-point construction

Implement E05b-v2.

For a fixed budget B, calculate the constrained robust minimum completion time:

T_star(B) = minimum worst-world completion among legal nonanticipative policies respecting B.

Use the existing independent optimization and verification machinery where supported.

Inspect:

- `research/capacity_flexible.py`
- `research/causal_capacity.py`
- `research/capacity_joint_reference.py`
- `research/capacity_bounds.py`
- Existing exact, SMT and CP-SAT reference implementations.
- `agentic/reference.py`

Extend wrappers rather than unnecessarily rewriting existing exact solvers.

## 21.1 Reference requirements

Report:

- Exact feasibility status.
- Budget.
- Deadline.
- Robust completion time.
- Expected paid credits.
- Expected completion time.
- Verified feasible policy.
- Certified lower bound.
- Exact optimum where supported.
- Optimality gap where meaningful.
- Dispatch contract.
- Solver time.
- Search states.
- Limit and unsupported dispositions.

Do not call a computation-limited solution exact.

Do not interpret NO_CONTRADICTION as feasible.

Do not use clairvoyant per-world schedules as nonanticipative feasible references.

## 21.2 Jointly feasible operating points

Construct deadlines from budget-constrained reference anchors.

For example, when both anchors are finite:

D = T_star(B) + alpha × (T_wait(B) − T_star(B)).

Declare alpha before confirmatory evaluation.

If the waiting and optimal anchors coincide, retain the case as a no-improvement control with a justified timing margin.

If no feasible policy exists, classify the case as an infeasible control.

Do not silently discard it.

Use consistent quantization and overhead accounting.

For the conservative duration model, distinguish nominal feasibility from upper-model feasibility.

---

# 22. Comprehensive benchmark and workload design

I want a diverse, comprehensive experiment campaign using the multiple datasets, benchmark questions and investigation structures already available in the codebase.

Do not rely on one favorable dataset or one hand-selected investigation structure.

## 22.1 Existing main benchmarks

Inspect and retain the existing supported datasets, including:

- CountQA.
- FREAK-MCQ.
- V*Bench.
- RealWorldQA.
- SparBench-Tiny.
- MMSI-Bench.

Use the repository's exact dataset identifiers and local paths.

## 22.2 Existing supplementary benchmarks

Inspect the available supplementary datasets, including:

- FSC147 validation.
- FSCD-LVIS.
- ERQA.
- MindCubeBench.
- EmbSpatialBench.
- HallusionBench.
- FREAK-VQA.
- PixmoCount.
- ODinW13.

Verify actual availability, dataset adapters, scoring procedures and asset completeness.

Do not request new large downloads unnecessarily.

## 22.3 Investigation families

Cover the existing families:

- Grounding and counting.
- Inspection and OCR.
- Spatial and depth reasoning.
- Multi-image reasoning.

Also inventory any other supported families already present.

Do not invent unsupported benchmark categories.

## 22.4 Conditional scheduling structures

Cover all meaningful existing structures, including:

- Balanced conditional branches.
- Rare-failure branches.
- Likely-failure branches.
- Harmful speculation.
- Useful speculation.
- Waiting preferable.
- Binding budget.
- Independent parallel actions.
- Shared-resource blocking.
- Resource-delayed observations.
- Contended conditional branches.
- Multiple conditional branches.
- No-improvement controls.
- Initially infeasible controls.
- Tool-failure scenarios.
- Duration-overrun scenarios.

Use the repository's exact existing structure definitions.

The purpose is to evaluate the algorithm across the full range of meaningful scheduling regimes.

---

# 23. Independent confirmation population

Construct a new population using previously unexamined question IDs and investigation IDs.

The existing main campaign, pilot runs, calibration workloads and inspected supplementary results must be included in the exclusion inventory.

Check non-overlap using:

- Dataset identifier.
- Stable question identifier.
- Original image identifier where relevant.
- Investigation identifier.
- Normalized question or content fingerprint where needed.

Do not rely only on numerical offsets.

## 23.1 Initial confirmation target

Use approximately 64 new controlled investigations as the initial proposed physical confirmation target.

A balanced starting design is:

- 16 grounding/counting investigations.
- 16 inspection/OCR investigations.
- 16 spatial/depth investigations.
- 16 multi-image investigations.

Within each family, cover a diverse selection of the supported conditional structures.

Determine the final sample size using development evidence, precision requirements and measured runtime before freezing.

If resources allow, expand to 96 or 128 genuinely independent investigations under the same predeclared sampling design.

Do not expand or stop based on observed significance.

## 23.2 World distribution

For controlled studies, stratify using permissible predeclared dataset characteristics when meaningful.

Do not assume dataset ground truth perfectly predicts tool outcomes.

Report actual realized guard distributions.

Never retain or exclude questions based on whether B8 succeeds.

Separate:

- Representative benchmark sampling.
- Deliberately stratified mechanism studies.
- Synthetic mathematical witnesses.

These populations answer different scientific questions.

## 23.3 Operating points

At minimum, include:

- Jointly feasible tight-budget/moderate-deadline condition.
- Jointly feasible moderate-budget/tight-deadline condition.
- Slack-deadline control.
- Infeasible control.

The first two should receive physical validation.

The broader budget/deadline grid may be evaluated through CPU replay and exact references.

---

# 24. Final experiment registry

Preserve the existing experiment registry, extend it for B8, and provide an unambiguous mapping between original and revised experiments.

## 24.1 Calibration

| Experiment | Required evaluation |
|---|---|
| E00-v2 | Hardware-specific contextual tool-duration calibration |
| E00-COMP | Cross-node and cross-replica comparability |
| E00-INTERVAL | Duration prediction and interval calibration |
| E00-CONT | Physical tool contention and concurrency behavior |

## 24.2 Main scientific experiments

| Experiment | Required evaluation |
|---|---|
| E01-v2 | Natural applicability and end-to-end VQA, only after valid integration |
| E01F-v2 | Common frozen agent-generated conditional plans |
| E01P-v2 | Common plan-enabled execution, if supported |
| E02-v2 | World-complete controlled replay |
| E02L-v2 | Physical conditional scheduling |
| E02F-v2 | Prospective and retrospective fidelity |
| E03-v2 | Mechanism and methodological ablations |
| E03L-v2 | Principal physical ablations |
| E04-v2 | Joint budget/deadline trade-offs |
| E04L-v2 | Physical binding-condition comparisons |
| E05 | Retained original mathematical evidence |
| E05b-v2 | Correct constrained exact-reference evaluation |
| E06-v2 | Applicability, decisions and mechanism attribution |
| E08-v2 | Resource-conditioned scheduling |
| E08L-v2 | Physical shared-resource contention |

## 24.3 Supplementary experiments

Retain or extend the existing supplementary modules:

| Experiment | Required evaluation |
|---|---|
| E03 extended | Additional component ablations |
| E04b | Deadline sensitivity |
| E07 | Worker and resource scaling |
| E08 extended | Resource contention sensitivity |
| E09 | Available backbone evaluation |
| E10 | Additional existing benchmark datasets |
| E11 | Robustness and tool failures |
| E13 | Repeated seeds |
| E13L | Physical timing repetitions |

Do not claim multi-backbone generalization if only one backbone is evaluated.

Do not claim physical multi-GPU scaling from replay-only worker-scaling experiments.

## 24.4 New mechanism-focused experiments

Add compact experiments for:

- Timed commitment versus immediate commitment.
- Capacity-conditioned versus precedence-only deductions.
- Generic timed scheduling versus mathematical timed scheduling.
- Necessity versus verified sufficiency.
- Duration envelope violations.
- Slack-aware switching.
- Reservation release after information acquisition.
- Search/verification overhead.
- Timer accuracy.
- Exact modeled commitment-time validation.
- Regime maps across budgets, deadlines and duration scales.

Reuse existing experiment machinery whenever possible.

---

# 25. World-complete evaluation

For every supported deterministic conditional investigation, evaluate each declared world separately.

The policy must remain nonanticipative.

Use only the declared prior weights, not realized test outcomes, to calculate expected quantities.

Report:

- Worst-world completion.
- Expected completion.
- Robust deadline compliance.
- World-weighted deadline miss rate.
- Expected committed credits.
- Expected unnecessary credits.
- Worst-world budget feasibility.
- Evidence completion in every world.
- Per-world paid sets.
- Deadline insurance acquired.
- Insurance avoided after observation.
- Exact or certified optimality gaps.

Include nominal deterministic durations and predeclared duration-perturbation models.

Separate controlled perturbation experiments from actual physical execution.

Do not present synthetic-duration speedups as measured physical speedups.

Reproduce the reviewer's reported world-complete diagnostic comparison where possible, and explicitly document any differences in models, weights or timing semantics.

---

# 26. Primary and secondary statistical endpoints

Freeze endpoints before independent confirmation.

The primary evaluation should focus on scheduling rather than relying entirely on final answer correctness.

Recommended primary outcomes:

## P1: Robust modeled deadline feasibility

Whether the policy meets the required deadline in every declared world.

Primary comparison: B8 versus B6R, with additional comparison against the generic timed baseline.

## P2: Irreversible expenditure

Committed and unnecessary credits, interpreted jointly with completion and deadline success.

Do not reward incomplete policies merely because they spend fewer credits.

## P3: Physical joint scheduling success

Required evidence complete AND budget respected AND deadline met.

Evaluate especially at the predeclared binding operating point.

Secondary outcomes:

- Native-scored answer correctness.
- End-to-end answer latency.
- Evidence-ready latency.
- Physical drain time.
- Scheduler and verifier computation.
- Deadline misses.
- Budget starvation.
- Tool errors.
- Duration-model calibration.
- Mechanism intervention rates.
- Optimality gaps.
- Physical and modeled Pareto trade-offs.

## Statistical requirements

- Use paired comparisons.
- Use the original investigation or question as the primary grouping unit.
- Do not count reused records as independent replications.
- Preserve matched method configurations.
- Handle failures consistently.
- Report effect sizes and uncertainty intervals.
- Use justified exact tests for paired binary outcomes.
- Use appropriate paired inference for expenditure outcomes.
- Apply declared multiple-comparison corrections.
- Report assumptions behind permutation or sign-flip tests.
- Do not claim non-inferiority without a justified margin and valid inferential procedure.
- Do not claim equivalence from non-significance.

Preserve all original frozen B7 statistics.

Any additional original-result sensitivity analysis must be labeled accordingly.

---

# 27. Development validation and acceptance gates

Do not launch the full campaign immediately after implementation.

Implement the following gates.

## G0 — Evidence and repository audit

- Verify the frozen baseline commit.
- Verify original result integrity.
- Inventory available datasets and experiment modules.
- Identify existing deployment capabilities.
- Reproduce the important reviewer findings.
- Identify any contradictory evidence.

## G1 — Mathematical and executor correctness

- Validate all new proof assumptions.
- Pass unit and property tests.
- Pass B7 regression tests.
- Verify timer semantics.
- Verify resource and budget invariants.
- Verify necessary-versus-sufficient distinctions.
- Verify the duration-relaxation lemma's supported scope.

## G2 — Retrospective development behavior

Use the original 96 controlled models and relevant physical traces.

Evaluate whether B8:

- Avoids identifiable premature purchases.
- Preserves or improves modeled feasibility where supported.
- Reduces unnecessary speculation in slack regimes.
- Does not introduce illegal dispatches.
- Provides meaningful structural interventions.
- Performs competitively against B6R and generic timed scheduling.

Report failures honestly.

If B8 does not improve the intended behavior, diagnose the cause before spending substantial GPU resources.

Do not repeatedly tune on confirmation outcomes.

## G3 — Duration calibration

- Measure held-out contextual duration prediction.
- Compare against the original E0 model.
- Evaluate interval coverage and width.
- Verify elapsed-conditioned residuals.
- Record hardware-specific performance.

## G4 — Cross-platform physical pilot

After authorization, execute a small development pilot on available environments.

Include examples covering:

- Early observation.
- Late observation.
- Harmful speculation.
- Useful speculation.
- Binding budget.
- Resource contention.
- Missing artifact.
- Timer cancellation.

Use the same scientifically meaningful configurations.

Measure real campaign throughput and resource use.

## G5 — Independent confirmation freeze

Freeze:

- Source identity.
- B8 configuration.
- Estimator profile.
- Commitment margins.
- Dispatch contract.
- Population.
- Baselines.
- Operating points.
- Primary endpoints.
- Statistical analysis.
- Hardware provenance.
- Execution ordering.
- Reuse rules.

Only after this gate should the full independent confirmation be submitted.

---

# 28. Mandatory correctness tests

Implement extensive automated tests.

At minimum:

| Test | Expected behavior |
|---|---|
| Original B7 regression | Historical behavior remains reproducible |
| Early observation | Unnecessary reserved insurance is cancelled |
| Late observation | Required insurance launches at a verified time |
| Observation at timer boundary | Observation processed first |
| Multiple timers | Jointly feasible behavior |
| Stale timer | Cancelled or recomputed |
| Timer with no running operations | Executor wakes correctly |
| Budget reservation | No double counting |
| Weighted charges | Actual charges respected |
| Retry accounting | Charge-per-attempt semantics respected |
| Simultaneous commitments | Joint budget feasibility |
| Resource contention | No capacity violation |
| Artifact readiness | No launch before required input exists |
| Nonmonotone safe-start example | No invalid bisection assumption |
| Upper-duration witness | Verified under declared assumptions |
| Faster-duration scheduling anomaly | No unsupported adaptive safety claim |
| Duration overrun | Witness invalidated or risk declared |
| Unsupported outcome | Explicit model mismatch |
| Permanently failed obligation | Not considered completed |
| Initially infeasible model | Correct classification |
| Policy-induced infeasibility | Distinguished from initial infeasibility |
| Deadline quantization | Consistent across reference and replay |
| Nonanticipativity | No future-world information leakage |
| Exact-reference evaluation | Matching objective and dispatch contract |
| Generic timed baseline | Fair timer capability |
| Estimator split | No question-group leakage |
| Physical reuse | Not counted as independent replication |
| Distributed merge | No missing, duplicate or mismatched records |
| Infrastructure retry | Correctly separated from scientific failure |
| Hardware mismatch | Reuse or resume rejected where invalid |

Add exhaustive small-instance tests where computationally feasible.

Include counterexamples, not only cases where the proposed method is expected to work well.

---

# 29. Mathematical contribution verification and proof polishing

Prepare a dedicated technical report for the revised method.

Include:

1. Existing theoretical statements and their precise assumptions.
2. Timed duration-relaxation lemma.
3. Restricted commit-late safety proposition.
4. Necessary versus sufficient distinction.
5. Verified resource-continuation interpretation.
6. Budget reservation invariant.
7. Nonanticipativity argument.
8. Behavior when assumptions fail.
9. Computational complexity.
10. Supported and unsupported model classes.

The finite-capacity commit-late proposition must not claim that every necessary latest-start bound is attainable.

If claiming conditional feasibility for duration envelopes, explain exactly how the conservative policy is emulated and when its guarantees cease to apply.

The mathematical engine's deductions should provide a genuine algorithmic role, not merely decorative priority scores.

Distinguish standard properties of verification, rollout or search from genuinely new mathematical contributions.

Generate a theory-to-algorithm mapping table.

Human proof review remains pending unless actually performed by a qualified human.

Do not label automated proof checks as human review.

Also prepare a precise related-work comparison checklist for endogenous-information scheduling, including Colvin and Maravelias.

Do not claim broad originality without examining the relevant full literature.

---

# 30. Maximum safe GPU utilization

This requirement is very important.

Implement an efficient hardware-aware execution system that uses as much available or allocated GPU capacity as scientifically and operationally safe.

I have access to:

- Our PI cluster.
- RIT TIGRIS.
- RIT SPORC.

The implementation must work across all three.

Do not hardcode the final campaign to exactly two or four GPUs.

Support arbitrary validated worker counts, including:

- One GPU.
- Two GPUs.
- Three GPUs.
- Four GPUs.
- Larger counts where resources and deployment validation permit.

However, GPU count and complete service-replica count are not necessarily identical.

A GPU allocation should be used according to the actual model and tool memory requirements.

## 30.1 Resource discovery

Implement or extend resource discovery to report:

- Cluster identity.
- CPU architecture.
- Available or allocated GPU count.
- GPU model.
- GPU UUID.
- GPU memory capacity.
- Currently usable memory.
- Existing GPU processes where permitted.
- Driver version.
- CUDA compatibility.
- CPU and RAM allocation.
- Local scratch availability.
- Shared storage availability.
- Service placement options.

Use Slurm-allocated resources on TIGRIS and SPORC.

Respect CUDA_VISIBLE_DEVICES.

Never treat another user's GPU allocation as an available resource.

On the PI cluster, only use authorized available devices.

Never terminate unrelated jobs or processes to obtain GPUs.

## 30.2 Replica placement

Implement a hardware-aware placement planner.

Support validated layouts such as:

- One complete colocated replica per suitable high-memory GPU.
- Separate model and tool GPUs.
- Multiple independent complete replicas.
- Shared-tool arrangements only when validated for contention and measurement fairness.
- Dedicated calibration or profiling allocations when useful.

If three of four GPUs are available, attempt to use all three productively.

For example:

- Three independent replicas if each GPU can safely host the entire stack.
- One two-GPU replica plus a validated independent workload on the third GPU.
- Another validated asymmetric model/tool placement.

Do not pretend that every GPU can host a complete replica.

Do not silently reduce model precision, context limits or scientific settings merely to fit more replicas.

If a GPU cannot safely contribute, report the reason.

## 30.3 Hardware-specific memory safety

Measure and validate:

- Peak allocated GPU memory.
- Peak reserved memory.
- Model weights.
- KV-cache requirements.
- Tool-service peaks.
- Concurrent invocation memory.
- GPU utilization.
- Service health.
- OOM risk.
- Startup memory transients.

Require a physical smoke and memory gate before using a new layout for scientific production.

---

# 31. PI cluster deployment

The existing PI environment includes a four-L40S configuration and a previously validated two-GPU-per-replica layout.

Inspect the current actual hardware and availability rather than assuming every GPU is free.

Preserve the pinned model and service configurations.

Extend the existing PI launchers to support:

- Explicit GPU selection.
- Automatic authorized free-device detection.
- Hardware-aware placement.
- One or multiple replicas.
- Independent worker dispatch.
- CPU experiments concurrent with GPU execution.
- Resume.
- Strict merge.
- Telemetry.
- Graceful cleanup.

Where three GPUs are available, test whether a validated asymmetric configuration or additional useful workload can safely utilize the third.

Do not force the GH200 colocated layout onto L40S GPUs.

Keep the PI deployment compatible with existing development environments.

---

# 32. TIGRIS deployment

TIGRIS uses ARM64 GH200 infrastructure.

Preserve the previously verified native recovery path, offline wheel bundles, model assets, compiler configuration and hardware validation.

The existing validated deployment supports one complete colocated tool/model stack on one GH200 allocation.

Extend the current distributed implementation from its restricted worker-count assumptions to arbitrary supported worker counts.

In particular, support three independent GH200 workers when requested and when Slurm allocations are available.

## TIGRIS requirements

- Native ARM64 environment.
- Existing verified Python and uv setup.
- Existing vLLM/CUDA compatibility corrections.
- Existing verified cuSPARSELt exception handling.
- Existing pinned model revisions.
- Existing optional DA3 dependency patches.
- Existing GCC/G++ Triton compiler configuration.
- Offline assets and manifests.
- Hardware-specific ready fingerprint.
- Physical smoke.
- Full calibration where required.
- Cross-node comparability.
- Distributed manifest.
- Independent GPU workers.
- Separate CPU work.
- Strict merge.

Generalize cross-node comparability to the actual number of validated worker allocations.

Do not reuse a two-node comparability receipt to claim a new three- or four-node layout is already verified.

An identical logical replica label does not establish identical physical node identity.

Preserve physical allocation metadata for each worker.

---

# 33. SPORC deployment

SPORC uses x86_64 GPU infrastructure with hardware classes that may include A100 and H100 GPUs.

Inspect the current available environment.

Preserve the existing x86_64 locked software deployment.

Do not assume ARM64 wheels or environments are reusable on SPORC.

Implement:

- Hardware-class discovery.
- Memory-fit validation.
- Correct model/tool placement.
- A100-specific validation.
- H100-specific validation.
- Separate calibration profiles where necessary.
- Slurm submission.
- CPU and GPU execution.
- Distributed checkpointing.
- Strict scientific merge.

For smaller-memory A100 devices, carefully validate the original model context requirements and coexistence with tools.

Do not silently reduce context or change model precision.

If the original settings cannot fit on a particular device, either use a validated split placement or mark the configuration unsupported.

Do not pool heterogeneous timing results without explicit experimental strata and valid comparability evidence.

---

# 34. Efficient distributed campaign execution

The final campaign must minimize wasted compute while preserving scientific validity.

## 34.1 Immutable dispatch manifests

Before execution, freeze:

- All experiment configurations.
- Paired comparison groups.
- Reuse fingerprints.
- Hardware requirements.
- Duration profiles.
- Assigned or available work units.
- Source identity.
- Protocol identity.

Support arbitrary numbers of validated workers.

Avoid repartitioning already completed work.

If implementing elastic worker assignment, use stable immutable work units with safe leases and exactly-once acceptance semantics.

If that is too risky, use a fixed manifest per phase and allow safe resume of unfinished shards.

Do not introduce an unverified distributed execution mechanism simply to support dynamic scaling.

## 34.2 Balanced sharding

Balance work using estimated workload duration, not only configuration count.

The original TIGRIS workers each had 873 configurations but completed at different times.

Use development timing information to estimate the cost of:

- Natural VQA.
- Fixed-plan physical scheduling.
- Agent-plan generation.
- Long-context model generation.
- Timing repetitions.
- Different benchmark families.

Keep matched experimental groups together where appropriate.

Keep reusable identical configurations together to avoid duplicated execution.

Counterbalance method execution order inside groups.

## 34.3 CPU/GPU concurrency

Run independent CPU work concurrently with GPU experiments when appropriate:

- Exact references.
- Replay.
- World-complete evaluation.
- Mathematical verification.
- Statistical analysis.
- Regime maps.
- Report generation.

Fix the previously observed CPU-only endpoint environment failure.

CPU-only jobs should initialize a safe non-serving configuration when schema verification requires endpoint variables.

Do not accidentally contact unavailable services.

CPU jobs must not reserve GPU resources unnecessarily.

## 34.4 Checkpoint and recovery

Support:

- Atomic result writes.
- Per-configuration fingerprints.
- Incremental checkpointing.
- Graceful interruption.
- Safe restart.
- Retrying infrastructure failures.
- Preserving scientific failures.
- Resuming only unfinished work.
- Strict duplicate detection.
- Missing-record detection.
- Source and hardware identity validation.

Do not restart an entire successful GPU shard because a CPU or merge job failed.

## 34.5 Scheduling efficiency

Minimize repeated model and tool startup.

Where scientifically compatible, execute multiple experiment modules under one validated service allocation.

Avoid unnecessary model reloads.

Use explicit warmup and cache policies.

Do not allow uncontrolled concurrent experiments to contaminate physical timing comparisons.

Keep throughput-optimized execution and isolated latency measurements distinct when necessary.

---

# 35. Common cross-platform interface

Provide one consistent top-level experimental interface across PI, TIGRIS and SPORC.

Prefer extending the existing repository launchers and deployment architecture.

Avoid three unrelated implementations.

Required capabilities:

- Detect environment.
- Validate installation.
- Verify datasets and model assets.
- Discover or accept authorized GPU selections.
- Produce a placement plan.
- Preview experiment counts.
- Preview computational requirements.
- Run CPU-only development validation.
- Run physical smoke.
- Run hardware calibration.
- Compare replicas.
- Prepare independent confirmation.
- Launch physical workers.
- Launch CPU experiments.
- Monitor progress.
- Resume unfinished work.
- Merge results.
- Run strict audits.
- Generate scientific tables and figures.
- Export a compact review archive.

Provide copy-and-paste commands for all three environments.

Commands must match the actual implemented CLI.

Do not give hypothetical commands for nonexistent launchers.

Provide separate examples for one, two, three and four available GPUs where scientifically supported.

---

# 36. Campaign execution profiles

Implement explicit profiles so I can choose the most appropriate workload based on remaining submission time.

## Profile A — Development

- CPU regression.
- Mathematical tests.
- Original-model retrospective replay.
- Estimator calibration.
- Small physical pilot.

## Profile B — Core confirmation

- Newly frozen controlled investigations.
- Principal comparison methods.
- Two meaningful physical operating points.
- Correct constrained references.
- World-complete replay.
- Main mechanism ablations.
- Strict analysis.

## Profile C — Full main-paper campaign

Include the full revised main experiment registry and diverse existing main datasets.

Execute every scientifically applicable module.

## Profile D — Essential supplementary

Include the most valuable additional ablations, robustness, deadline sensitivity, contention and timing repetitions.

## Profile E — Complete supplementary

Include the remaining supported supplementary benchmark and methodological evaluations.

## Profile F — Full available campaign

Main-paper plus essential and complete supplementary experiments.

Include optional natural integration evaluations only if their implementation gates pass.

Do not automatically launch the entire dataset population if it cannot reasonably finish before the deadline.

Provide a separate all-available-examples option if supported, together with honest compute estimates.

The full available campaign must not silently omit scientifically important modules.

Report any deferred, unsupported, blocked or not-applicable configurations.

---

# 37. Deadline-aware execution planning

The deadline is close.

Build a practical runtime estimator from actual measured development and pilot throughput.

Include:

- Queue delays where observable.
- Environment startup.
- Model startup.
- Service verification.
- E0 calibration.
- Plan generation.
- Physical fixed-plan execution.
- Natural VQA execution.
- CPU references.
- Replay.
- Merging.
- Final auditing.
- Report generation.
- Recovery overhead.

Do not estimate the entire campaign using only early fast experiment modules.

Do not confuse summed GPU allocation time with elapsed wall time.

Do not treat Slurm walltime limits as expected runtime.

For context:

- The original main physical workers completed in approximately 5h28m and 6h24m.
- The original natural experiments were much slower than the small fixed-plan scheduling runs.
- The reviewer estimated approximately 3.7 seconds per recorded E02L harness run, but this excludes important campaign overhead.

Use actual new pilot evidence to estimate the revised campaign.

Provide a table such as:

| Phase | Configurations | GPU workers | Estimated GPU-hours | Estimated wall time | Priority |
|---|---:|---:|---:|---:|---|

Include separate estimates for one, two, three and four validated workers.

Identify the critical path.

If time becomes constrained, prioritize the predeclared core confirmation and scientific validity rather than attempting a huge incomplete campaign.

Do not dynamically stop based on favorable significance.

---

# 38. Monitoring and progress reporting

Fix the original continuous-monitor issue that assumed a merged `campaign_progress.json` existed before the distributed merge.

Provide robust monitoring for:

- Preparation.
- CPU execution.
- GPU workers.
- Shards.
- Pending work.
- Completed work.
- Scientific failures.
- Infrastructure failures.
- Current experiment.
- Current benchmark.
- Throughput.
- Runtime estimates.
- Service health.
- GPU memory.
- GPU utilization.
- Checkpoint status.
- Merge eligibility.
- Audit status.

The monitor must not crash merely because the final combined progress file does not yet exist.

Provide a snapshot mode and continuous mode.

Do not require keeping a fragile interactive SSH shell alive to preserve the campaign.

Where available, support persistent orchestration or independent Slurm submission dependencies.

Ensure a disconnected terminal does not lose submitted job IDs or recovery instructions.

Write durable submission receipts.

---

# 39. Required scientific reports and result tables

Automatically produce publication-ready tables from raw results.

Do not manually insert favorable numbers.

Every reported value should be traceable to a raw record and configuration fingerprint.

## Table 1 — Campaign inventory

| Experiment | Planned | Executed | Reused | Failed | Blocked | N/A | Audited |
|---|---:|---:|---:|---:|---:|---:|---|

## Table 2 — Benchmark coverage

| Dataset | Family | Questions | Eligible plans | Conditional plans | Physical records |
|---|---|---:|---:|---:|---:|

## Table 3 — Main scheduling performance

| Method | Evidence completion | Deadline success | Joint success | Credits | Unnecessary credits | Evidence latency |
|---|---:|---:|---:|---:|---:|---:|

## Table 4 — End-to-end agent performance

| Dataset | Method | Native score | Latency | Tool calls | Model requests | Scheduler activation |
|---|---|---:|---:|---:|---:|---:|

## Table 5 — Primary statistical comparisons

| Endpoint | Treatment | Control | Effect | CI | Raw p | Adjusted p | Matched units |
|---|---|---|---:|---|---:|---:|---:|

## Table 6 — Exact-reference performance

| Method | Supported models | Feasible | Exact optimal cases | Mean gap | Median gap | Worst gap |
|---|---:|---:|---:|---:|---:|---:|

## Table 7 — Methodological ablations

| Variant | Joint success | Credits | Deadline misses | Evidence latency | Scheduler overhead |
|---|---:|---:|---:|---:|---:|

## Table 8 — Theory-specific mechanism evidence

| Mechanism | Invocation | Deduction | Dispatch change | Useful intervention | Unnecessary purchase avoided |
|---|---:|---:|---:|---:|---:|

## Table 9 — Duration calibration

| Hardware | Tool/context | Samples | Original MdAPE | Revised MdAPE | Coverage | Interval width |
|---|---|---:|---:|---:|---:|---:|

## Table 10 — Resource contention

| Condition | Method | Completion | Deadline success | Credits | Latency | Peak resource use |
|---|---|---:|---:|---:|---:|---:|

## Table 11 — Robustness

| Failure/noise condition | Method | Success | Failure | Recovery | Credits | Latency |
|---|---|---:|---:|---:|---:|---:|

## Table 12 — Cross-platform execution

| Platform | Hardware | GPU count | Layout | Throughput | Peak memory | Wall time | Audit |
|---|---|---:|---|---:|---:|---:|---|

## Table 13 — Computational overhead

| Method | Adapter time | Verification time | Decision time | Timer delay | Total overhead |
|---|---:|---:|---:|---:|---:|

## Table 14 — Mathematical evidence

| Result | Supported scope | Verified instances | Certificates | Status | Limitations |
|---|---|---:|---:|---|---|

## Table 15 — Claims and supporting evidence

| Proposed paper claim | Supporting experiment/theorem | Status | Required qualification |
|---|---|---|---|

Generate machine-readable CSV and JSON, readable Markdown, and LaTeX-compatible tables.

Include appropriate figures for:

- Budget/deadline performance.
- Pareto trade-offs.
- Regime maps.
- Optimality gaps.
- Duration calibration.
- Mechanism activation.
- Resource-conditioned strengthening.
- Timed commitment behavior.
- Physical execution latency.
- Computational overhead.
- Per-dataset performance.

Report negative and null findings explicitly.

---

# 40. Review archive and artifact export

The previous broad report archive accidentally collected approximately 11 GB of data.

Do not repeat that mistake.

Implement a compact scientific export using an explicit file allowlist.

Include:

- Main result summaries.
- Raw merged JSONL records.
- Statistical results.
- Per-experiment findings.
- Relevant execution decisions and compact timing traces.
- Frozen manifests.
- Duration profiles.
- Plan inventories.
- Verification reports.
- Mathematical validation summaries.
- Source commit and hardware provenance.
- Compact relevant logs.
- SHA256 manifest.

Exclude:

- Model weights.
- Entire datasets.
- Virtual environments.
- Embedded image payloads.
- Base64 image artifacts.
- Redundant shard copies.
- Large irrelevant generation payloads.
- Credentials.

Provide:

1. A small human-readable report bundle.
2. A compact scientific-evidence ZIP.
3. An optional deeper trace archive for specific diagnostics.

Report archive sizes and verify integrity.

Do not blindly collect every JSON file.

---

# 41. Required final implementation reports

Before declaring the system ready, provide the following documents.

## A. Implementation report

- Original problems.
- Changes implemented.
- Files changed.
- New algorithms.
- Old behavior preserved.
- New behavior.
- Test evidence.
- Known limitations.

## B. Mathematical validation report

- Statements.
- Assumptions.
- Proofs.
- Counterexamples.
- Independent reference checks.
- Certificate scope.
- Unsupported cases.
- Remaining human review.

## C. Development results report

- Retrospective comparisons.
- B7 regression.
- B8 performance.
- B6R comparison.
- Generic timed baseline comparison.
- Structural mechanism contribution.
- Duration calibration.
- Failure diagnosis.
- Overhead.

## D. Experiment design report

- Population.
- Benchmarks.
- Structures.
- Operating points.
- Baselines.
- Ablations.
- Statistical endpoints.
- Data-leakage checks.
- Reuse rules.
- Exact configuration counts.

## E. Cross-platform deployment report

Separate sections for PI, TIGRIS and SPORC.

Include:

- Verified environments.
- Required assets.
- GPU placement.
- Hardware support.
- Smoke results.
- Calibration.
- Commands.
- Known limitations.
- Runtime and throughput estimates.

## F. Final execution guide

Provide copy-and-paste instructions for:

- Preflight.
- Environment validation.
- Available GPU discovery.
- Placement selection.
- Preview.
- Smoke.
- Calibration.
- Core confirmation.
- Full main campaign.
- Essential supplementary campaign.
- Complete supplementary campaign.
- Monitoring.
- Recovery.
- Merge.
- Audit.
- Compact result export.

## G. Final readiness assessment

Provide an honest readiness rating for:

- Mathematical correctness.
- Algorithmic correctness.
- Practical scheduling performance.
- Experimental validity.
- Reproducibility.
- PI deployment.
- TIGRIS deployment.
- SPORC deployment.
- Full campaign readiness.

Distinguish implemented, CPU-tested, physically tested, scientifically validated and production-ready.

Do not call an untested environment production-ready.

---

# 42. Implementation sequence and priorities

Follow this order.

## Phase 1 — P0: Audit and preserve

- Inspect original repository and evidence.
- Preserve the frozen B7 campaign.
- Validate the reviewer findings.
- Identify exact implementation changes.
- Prepare the isolated development worktree.

## Phase 2 — P0: Scheduling correctness

- Implement verified commit-late B8.
- Implement timer events.
- Implement scenario-aware reservation.
- Implement necessity/sufficiency separation.
- Implement slack-aware scheduling.
- Correct residual model handling.
- Correct failure attribution.
- Add correctness and regression tests.

## Phase 3 — P0: Mathematical and reference validation

- Validate the timed duration-relaxation lemma.
- Validate restricted commitment guarantees.
- Implement corrected constrained references.
- Correct deadline quantization.
- Implement joint budget/deadline feasibility screening.
- Validate against independent exact models.

## Phase 4 — P0: Duration model

- Fit contextual estimates.
- Validate grouped held-out prediction.
- Add residual-duration handling.
- Record deployment-specific profiles.

## Phase 5 — P0: Scientific experiments

- Implement world-complete evaluation.
- Implement strong generic timed baselines.
- Implement relevant ablations.
- Prepare independent population.
- Freeze endpoints.
- Generate report tables automatically.

## Phase 6 — P0: Cross-platform deployment

- Extend PI launchers.
- Extend TIGRIS distributed workers.
- Extend SPORC deployment.
- Support hardware-aware arbitrary GPU counts.
- Implement safe monitoring and recovery.
- Produce exact execution commands.

## Phase 7 — P1: Natural-agent improvements

- Fix existing integration issues.
- Implement common scheduling integration where feasible.
- Validate applicability.
- Reduce demonstrably redundant orchestration.
- Do not allow risky changes here to delay the core scheduling validation.

## Phase 8 — Final readiness

- Complete development tests.
- Produce experiment previews.
- Provide realistic runtime estimates.
- Identify all remaining blockers.
- Request authorization for physical development validation and full production execution.

---

# 43. Final acceptance criteria

The method is ready for the final comprehensive campaign only when the following conditions are satisfied:

1. Original B7 evidence remains intact.
2. New B8 code passes regression and correctness tests.
3. Timer semantics are correct.
4. No causality violations are detected.
5. No hard-budget violations are detected.
6. No resource-capacity violations are detected.
7. Necessary facts are not confused with sufficient witnesses.
8. Duration assumptions are explicitly recorded.
9. Verified commitment behavior is independently tested.
10. Strong generic timed baselines are available.
11. Contextual duration estimation is evaluated.
12. Correct constrained references are available.
13. Joint feasibility is screened.
14. Independent confirmation populations are frozen.
15. Statistical analysis is frozen.
16. All relevant experimental configurations have explicit dispositions.
17. Distributed execution supports the validated available GPU count.
18. PI deployment is tested or explicitly marked pending.
19. TIGRIS deployment is tested or explicitly marked pending.
20. SPORC deployment is tested or explicitly marked pending.
21. Resume and strict merge are validated.
22. Scientific summaries are automatically reproducible.

Performance goals are to:

- Reduce premature unnecessary acquisitions.
- Preserve hard-budget and resource safety.
- Improve modeled policy quality.
- Improve deadline compliance where the mechanism is relevant.
- Demonstrate the distinct value of information-aware mathematical deductions.
- Improve practical execution relative to strong baselines where feasible.

These are goals, not guaranteed results.

Do not keep modifying the algorithm after examining the independent confirmatory outcomes.

---

# 44. Final instructions to the coding agent

I want a complete and careful final implementation cycle.

Preserve our research direction, paper title and original mathematical contributions.

Use the independent reviewer's feedback, but incorporate the mathematical corrections in this specification.

In particular:

- Do not treat necessary latest starts as sufficient commitment times.
- Do not use unsafe general bisection.
- Do not claim that upper-duration replay guarantees arbitrary adaptive physical execution.
- Do not confuse reservation with expenditure.
- Do not claim that empirical quantiles are hard duration bounds.
- Do not use separate per-world clairvoyant policies as a nonanticipative solution.
- Do not overstate novelty.
- Do not weaken B6R or generic timed baselines.
- Do not alter the original confirmatory evidence.

Implement the strongest practical version of Verified Commit-Late BICAS-VL that can be correctly developed, tested and scientifically evaluated before the submission deadline.

Design experiments across diverse existing benchmarks and investigation structures, using multiple independently selected examples.

Use available and authorized GPU resources efficiently, including odd GPU counts where hardware placement supports them.

Ensure that the implementation can run on PI, TIGRIS and SPORC with appropriate architecture-specific environments and hardware-specific calibration.

Prioritize correctness and credible evidence over unnecessary complexity.

At the end of your work, provide:

1. A complete implementation summary.
2. The revised method's mathematical and algorithmic description.
3. A detailed test summary.
4. Development performance tables.
5. The final experiment design and configuration counts.
6. All three deployment guides.
7. Exact copy-and-paste commands.
8. Expected runtime and resource requirements.
9. The complete list of blockers and limitations.
10. A final readiness assessment.

If any component cannot be completed or validated, state exactly what remains, why it remains, and whether it blocks the core scientific contribution.

Do not claim everything works perfectly simply because tests pass.

Our objective is a strong, mathematically rigorous, experimentally valid, reproducible ICAPS 2027 main-track long paper built upon the existing BICAS-VL research.
