# PARSEC-VL — Final Experimental Refinement Following Independent Scientific Review

## ICAPS 2027 Main-Track Long Paper

## 1. Assignment and objective

We have completed the theoretical development, practical implementation, experimental infrastructure, four-GPU deployment, execution scripts, reporting system and progress monitoring for PARSEC-VL.

An independent reviewer has now evaluated the proposed experimental design before the final campaign.

The reviewer identified several experimental weaknesses that should be addressed before we spend substantial computational resources.

Your assignment is to implement the necessary experimental refinements so that the final experiments directly establish the relevance, effectiveness and limitations of PARSEC-VL as an agentic AI action-scheduling methodology.

**Do not change the completed mathematical methodology. Do not initiate another theoretical research phase.**

Focus on:

- Experimental workload design.
- Fair and sufficiently strong baselines.
- Methodological attribution.
- Agent-generated conditional plans.
- Meaningful budget and deadline conditions.
- Final answer generation and evaluation.
- Physical validation of scheduling mechanisms.
- Statistical validity.
- Computational efficiency.
- Reproducible execution scripts.

Reuse the existing experimental infrastructure wherever possible.

Do not execute the complete small or full confirmatory campaign yourself.

---

# PART I — PROJECT CONTEXT

## 2. Repository and research documents

Repository:

`/home/ai5377/BITE-harness`

Branch:

`icaps_27`

Practical experimental implementation:

`openvlharness/parsec_vl/agentic/`

Experiment scripts:

`scripts/parsec_vl/experiments/`

Configurations:

`configs/parsec_vl/experiments/`

Documentation:

`docs/icaps2027/agentic_experiments/`

Read the following existing reports:

- `docs/ICAPS2027_AGENTIC_EXPERIMENT_IMPLEMENTATION_REPORT.md`
- `docs/ICAPS2027_AGENTIC_LIVE_READINESS_REPORT.md`
- `docs/ICAPS2027_AGENTIC_FINAL_CAMPAIGN_READINESS.md`
- `docs/ICAPS2027_CAPACITY_PHASE4_FINAL_RESEARCH_REPORT.md`
- `docs/icaps2027/agentic_experiments/FINAL_COPY_PASTE_COMMANDS.md`
- The experimental design, scheduler definitions, ablation definitions, statistical protocol, sampling protocol and resource configuration.

Also read the independent review:

`PARSEC-VL — Review of the Final Agentic Experimental Design.md`

If the review file is not locally available, use the requirements in this assignment as its consolidated implementation specification.

The reviewer did not inspect the latest repository directly. Therefore, verify every suggested change against the actual implementation before applying it.

## 3. Original research foundation

PARSEC-VL is developed from OpenVLHarness.

Original paper:

https://arxiv.org/pdf/2610.26860

Original repository:

https://github.com/uclanlp/OpenVLHarness

Original evaluation datasets:

https://huggingface.co/datasets/uclanlp/OpenVLHarness-Evaluation-Datasets

The original harness enables visual reasoning agents to use external tools such as object grounding, segmentation, OCR, depth estimation, zooming and computation.

Our work extends this system toward intelligent coordination and scheduling of tool actions.

## 4. Final research motivation

Our principal research question is:

**How can AI agents coordinate their tool actions under incomplete information, execution deadlines, irreversible costs and limited computational resources?**

Agents may not know which actions will ultimately be required.

Waiting for observations avoids unnecessary work but can increase latency. Speculation may reduce latency but can consume resources that are needed for subsequent mandatory actions.

Shared computational resources can also delay observations, changing the timing and expenditure required to complete an investigation.

Our methodology uses information-aware scheduling, necessary acquisition deductions, latest-start reasoning, budget protection and resource-conditioned information reasoning to address these decisions.

The research principle is:

**Observe early, commit late, subject to the actual information, deadline, budget and resource constraints.**

The final paper should primarily concern agentic AI, with the mathematical scheduling methodology providing its theoretical foundation.

## 5. Preserve the final mathematical research

The existing research contains:

- Exact acquisition and deadline characterizations under supported ample-capacity assumptions.
- Minimum sufficient budget results under their declared assumptions.
- Necessary finite-capacity scheduling constraints.
- Resource-conditioned observation and information-separation deductions.
- Additional necessary acquisition implications.
- Certified optimization bounds.
- Independently verified original physical references.

Do not alter these mathematical results or their frozen implementation.

Remember:

- Exactness under ample capacity does not imply general finite-capacity exactness.
- A necessary lower bound is not a feasible schedule.
- A necessary budget bound is not necessarily sufficient under finite capacity.
- Offline exact optimization and scenario grouping are not currently online scheduling components.
- Mathematical bound improvements are not measured agent execution speedups.

---

# PART II — CURRENT IMPLEMENTATION AND REVIEW FINDINGS

## 6. Existing implementation

The following are already implemented:

- Natural VQA evaluation.
- Plan-enabled agent evaluation.
- Controlled physical and replay experiments.
- Baselines B0–B7.
- Ablations A0–A9.
- Final Phase-4 online scheduling adapter.
- Four-GPU execution using two independent replicas.
- Full E0 profiling pipeline.
- Configuration freezing.
- Checkpointing and resuming.
- Progress bars and live ETA.
- Automatic reports, statistical summaries, tables and figures.
- Four master campaign wrappers.

The latest reported regression contains 806 passing PARSEC-VL tests.

The complete small and full campaigns have not been executed.

## 7. Problems identified by the reviewer

The principal experimental problems are:

1. Natural agents rarely generate explicit conditional plans, so the proposed scheduling mechanism frequently cannot activate.

2. The previous natural evaluation allocated 1,500 rollouts to a population where much of the comparison may measure architecture and generic parallelism rather than our methodology.

3. In 22 of 24 development investigations, tight, moderate and loose budget levels coincide.

4. Many controlled plans include a possible outcome requiring every candidate action, limiting meaningful budget variation.

5. In 16 of 24 development investigations, waiting is already modeled optimal.

6. The previous B6 comparison does not isolate the benefit of structural deductions from simple future-budget reservation.

7. Fixed-plan experiments currently measure evidence completion without generating and scoring final VQA answers.

8. Capacity-conditioned information reasoning and A4 have not demonstrated practical activation.

9. Replay fidelity against physical execution has not been established.

10. The four-GPU throughput improvement and cross-tool contention on shared GPUs have not been measured.

These issues concern experimental validity and attribution. They do not require a new mathematical methodology.

---

# PART III — REVISED EXPERIMENTAL PROGRAM

## 8. Adopt the following principal experiment inventory

| ID | Experiment | Full target | Priority |
|---|---|---:|---|
| E0 | Physical profiling and calibration | Existing full profile plus targeted contention checks | P0 |
| E1 | Natural agent applicability and overhead | 120 questions | P0 |
| E1P-F | Frozen agent-generated conditional plans | Target 96 eligible plans | P0 |
| E1P-L | Complete live plan-enabled agent execution | 24 questions | P1 |
| E2L | Controlled benchmark-grounded physical execution | 32 plans | P0 |
| E2 | Controlled scheduling replay | 96 plans | P0 |
| E3 | Deductions × reservation factorial | Matched E1P-F/E2 populations | P0 |
| E4 | Structural budget and deadline sensitivity | Matched populations | P0 |
| E5 | Retained mathematical evidence | Existing evidence | P0 |
| E5b | Agent-grounded references and certificates | All supported principal plans | P0 |
| E6 | Applicability and mechanism analysis | All recorded executions | P0 |
| E8L | Physical resource-contention evaluation | 12 plans | P0 mechanism check |
| E8 | Resource-capacity replay evaluation | 48 plans | P1 |
| E11 | Latency uncertainty and failures | Representative replay population | P1 |
| E13 | Repeated physical timing measurements | 12 plans, three repetitions | P1 |

These sample counts are prospective design targets.

If an eligible population cannot be obtained, report the shortfall. Do not fabricate plans or repeatedly select examples based on favorable method performance.

Keep existing supplementary and optional experiments implemented.

---

# PART IV — NATURAL AGENT EVALUATION

## 9. Refine E1

Change the principal natural VQA evaluation from 300 to 120 distinct questions.

Use 20 questions from each of the six existing datasets:

- CountQA.
- FREAK-MCQ.
- V* Bench.
- RealWorldQA.
- SparBench-Tiny.
- MMSI-Bench.

Compare:

- B1: Original OpenVLHarness.
- B3: Ordinary multi-agent parallel execution.
- B6: Existing budget-aware greedy speculation.
- B7: Full PARSEC-VL.

This produces 480 principal natural rollout configurations.

B2 and B0 may remain available as optional supporting comparisons.

## 10. Preserve matched B6 comparisons

Run B6 on every selected natural question, not only questions where B7 activates or diverges.

Do not select baseline executions after observing the proposed method's behavior.

All four methods must receive the same benchmark identities.

## 11. Purpose of E1

E1 is now primarily an applicability, answer-quality and overhead experiment.

Measure:

- Official benchmark scores.
- End-to-end latency.
- Model tokens.
- Tool-call counts.
- Plan declaration rate.
- Valid plan rate.
- Adapter invocation.
- Supported-model rate.
- Meaningful deduction rate.
- Dispatch divergence between B6 and B7.
- Fallback frequency.
- Scheduler overhead.
- Budget and deadline compliance where applicable.

Natural-agent non-activation is a legitimate scientific result.

Do not attempt to improve natural plan frequency by silently changing the original prompt.

The explicitly plan-enabled population is evaluated separately.

---

# PART V — PRINCIPAL AGENTIC EXPERIMENT: E1P-F

## 12. Frozen agent-generated conditional plans

Introduce a principal experiment named E1P-F, or an equivalent clearly identified experiment.

This should become the main practical evaluation of our scheduling methodology.

The pipeline is:

1. Provide the original benchmark question and images to the existing agent.
2. Use a common planning prompt and action-plan interface.
3. Generate one conditional tool-action plan.
4. Validate and freeze the plan.
5. Execute the identical plan using every scheduling method.
6. Physically execute the selected tools.
7. Generate a final answer using only the evidence collected by that execution.
8. Score the final answer with the dataset's native evaluator.

This preserves genuine agent-generated planning while isolating scheduling as the changed variable.

## 13. Dataset population

Target 96 eligible plans across:

| Dataset family | Target eligible plans |
|---|---:|
| V* Bench — fine-grained inspection | 24 |
| CountQA or FSC-147 — counting | 24 |
| SparBench-Tiny — spatial reasoning | 24 |
| MMSI-Bench — multi-image reasoning | 24 |

Use available benchmark identities and existing loaders.

Before generating confirmatory plans, declare a fixed candidate sample, ordering, eligibility criteria and maximum generation-attempt count.

For example, prepare up to 36 candidates per family to target 24 eligible plans.

The exact candidate cap should be frozen using development-set planning success rates.

Report:

- All candidate questions.
- Plan-generation attempts.
- Generation failures.
- Invalid plans.
- Unsupported plans.
- Eligible plans.
- Final executed population.
- Eligibility rate per dataset.

Do not regenerate failed plans indefinitely.

Do not select plans based on whether B7 wins.

## 14. Plan eligibility

A plan should normally contain:

- At least two meaningful physical tool actions.
- At least one genuine observation-dependent action requirement.
- Valid dependencies.
- Valid input artifact bindings.
- Legal conditional guards.
- Supported physical tool calls.
- Declared possible outcomes.

Distinguish:

- Syntactically valid plans.
- Physically executable plans.
- Plans satisfying the mathematical model assumptions.
- Plans that are executable but outside exact theoretical scope.

Preserve unsupported cases and report their frequency.

Do not force every agent-generated plan into an artificial mathematical model.

## 15. Plan-generation fairness

Use:

- The same planner backbone.
- The same planning prompt.
- The same decoding configuration, preferably temperature 0.
- The same allowed tools.
- The same plan-validation procedure.

The planner must not receive:

- Ground-truth answers.
- Future tool results.
- The realized hidden outcome.
- An oracle-optimal schedule.
- The identity of the scheduler that will execute the plan.

Store the original plan-generation output, parsed plan, validation disposition, model tokens, generation time and plan hash.

All scheduling methods must load the identical frozen plan.

Report planning-inclusive latency as well as execution-only latency.

## 16. Principal comparison methods

Compare:

- B3: Ordinary parallel execution.
- B5: Eager speculation.
- B6: Budget-aware greedy speculation.
- B6R: Protected greedy speculation.
- B6D: Deduction-enabled greedy without reservation.
- B7: Full PARSEC-VL.

The new B6R and B6D definitions are specified below.

Where the true factorial full cell differs from B7, include that additional controlled cell.

## 17. Complete live plan-enabled execution

Preserve a smaller E1P-L experiment with approximately 24 questions.

In this track, each agent performs its own planning and execution through the complete live agent loop.

Compare B3, B6, B6R and B7 where supported.

This evaluates realistic end-to-end agent behavior, including the interaction between planning and scheduling.

Keep this separate from E1P-F, where the plan is frozen.

---

# PART VI — BASELINE AND FACTORIAL CORRECTIONS

## 18. Add B6R — protected greedy speculation

This is an essential strong baseline.

B6R must be:

**The existing B6 policy plus the existing scenario-aware affordability invariant, without the new structural deadline-conditioned acquisition deductions.**

Before committing a speculative action, protect enough remaining budget for the still-required operations in every compatible declared outcome.

Use only information available at the current decision point.

Do not access the realized future outcome.

Preserve:

- The original B6 priorities.
- The original B6 scoring.
- The original duration estimates.
- The original candidate set.
- The original physical resource limits.
- The original hard expenditure cap.

Only future-budget protection should change.

Add a regression based on the earlier budget-starvation development witness.

Verify that B6R prevents the known starvation behavior where the simple affordability invariant is sufficient.

Do not tune B6R to make it deliberately weaker than B7.

## 19. Add B6D — structural deductions without reservation

B6D should preserve the same B6 policy while enabling the relevant proposed structural deductions, such as:

- Necessary early acquisitions.
- Necessary latest-start windows.
- Relevant deadline-conditioned acquisition implications.

Disable additional future-budget reservation.

The global hard expenditure cap must remain active.

Do not allow unauthorized expenditure in any ablation.

## 20. Implement a clean 2 × 2 factorial

The principal factorial is:

| | Reservation off | Reservation on |
|---|---|---|
| Deductions off | B6 | B6R |
| Deductions on | B6D | Controlled full factorial cell |

The factorial full cell may be B7 only if every other setting is identical.

Audit the actual B7 implementation.

If B7 additionally changes joint completion-cost scoring, action priorities, propagation or another mechanism, then:

- Introduce an explicitly named controlled factorial full cell, such as B6DR.
- Preserve the original B7 unchanged.
- Compare B7 separately against B6DR.

This is mandatory for clean attribution.

Do not silently change B7 to make the factorial table convenient.

## 21. Factorial analysis

Measure the separate and combined effects of:

- Structural deductions.
- Future-budget reservation.

Analyze:

- Correct completion within budget.
- Correct completion within deadline.
- Joint success.
- Evidence-ready time.
- Final-answer latency.
- Unnecessary expenditure.
- Starvation incidence.
- Scheduler overhead.

Estimate the factorial interaction using paired plan-level differences and uncertainty intervals.

Do not assume the interaction must be positive.

An empirical interaction is not automatically proof of a theoretical result.

## 22. Existing ablations

Preserve A0–A9.

Prioritize the new factorial in the main paper.

Retain these supporting ablations:

- A1: No parallelism.
- A2: No speculation.
- A3: No information-aware acquisition reasoning.
- A4: No capacity-conditioned reasoning.
- A5: No joint completion-cost reasoning.
- A6: No critical-path priority.
- A7: No additional feedback propagation.
- A9: No future-budget reservation.

A8 remains NOT_APPLICABLE online.

Document exact differences between the factorial configurations and existing ablations.

Add tests proving that toggling one factorial factor does not silently change unrelated settings.

---

# PART VII — CONTROLLED WORKLOAD REDESIGN

## 23. Fix the degeneracy in the current controlled population

The previous workload generator often creates a world requiring every candidate action.

Under a shared robust budget, this can make the worst-case mandatory cost equal to the cost of acquiring every action.

Consequently, different budget levels collapse.

This prevents the budget sweep from testing meaningful trade-offs.

Construct additional controlled workload templates with genuinely different conditional requirement sets.

## 24. Realistic conditional structures

Use the existing tools and structures observed in agent-generated development plans.

Examples include:

### Fine-grained text inspection

An observation reveals whether:

- Full-image OCR is sufficient, or
- A localized region must be zoomed and inspected.

### Counting verification

An observation reveals whether:

- Initial object grounding provides sufficient counting evidence, or
- A distinct verification route is necessary.

### Spatial investigation

An observation determines which of several object-specific depth or geometric measurements is necessary.

### Multi-image reasoning

An observation determines which image-specific acquisitions or cross-view computations are required.

These are illustrative structures, not instructions to hard-code benchmark answers.

Ensure that alternative actions are actually distinct physical acquisitions and are not all necessary in one hidden outcome.

Verify that the observation can genuinely reveal which branch is required.

## 25. Preserve causal legality

Speculative actions must be executable using currently available inputs.

Do not allow an action requiring a future crop, grounding artifact or observation to execute before that artifact exists.

Do not treat a guard as already observed simply because its outcome can be inferred from a stored test trace.

If speculative results can themselves change the information state or determine future branch requirements, assess whether the plan is outside the supported theoretical assumptions.

Record this explicitly.

## 26. Structural strata

Implement outcome-independent structural classifications.

| Stratum | Definition |
|---|---|
| S-BUD | Full acquisition cost exceeds worst-case mandatory acquisition cost, creating potential budget pressure |
| S-SPEC | A supported model shows a positive opportunity for legal speculation |
| S-WAIT | Waiting is modeled optimal under the specified objective and conditions |
| S-PAR | Meaningful independent actions without conditional speculation |
| S-CONT | Shared-resource contention can delay a mandatory observation |

Classifications must be based on the declared plan, frozen development profile and supported model analysis.

Do not classify using observed B7 success or speedup on confirmatory executions.

For S-SPEC and S-WAIT, record whether the classification is exact, certified, heuristic or unknown.

Do not label waiting optimal solely because it matches one heuristic.

## 27. Controlled physical population

Prepare 32 benchmark-grounded physical investigations.

Target overlapping structural quotas:

- At least 12 S-BUD investigations.
- At least 8 S-SPEC investigations.
- Approximately 8 S-WAIT negative controls.
- Approximately 4 S-PAR investigations.

Construct a separate S-CONT population of approximately 12 investigations for E8L.

The quotas may overlap where appropriate.

Preserve diversity across counting, inspection, spatial reasoning and multi-image investigation.

## 28. Controlled replay population

Prepare 96 controlled plans for larger replay analysis.

The 32 physical plans should be identifiable within this population.

Prepare approximately 48 contention models for E8 replay.

Maintain stable plan identities, family labels, structural strata, generation rules and source benchmark identities.

## 29. Avoid favorable-case construction

The goal of controlled strata is to exercise mechanisms, not guarantee favorable outcomes.

Do not require B7 to outperform B6R as a condition for including a plan.

Retain:

- Waiting-optimal controls.
- Budget-insensitive controls.
- Cases where speculation is harmful.
- Cases where deductions produce no dispatch change.
- Cases where all legal methods have similar performance.
- Declared infeasible operating points.

Report controlled-stratum prevalence separately from the prevalence of these structures among naturally generated agent plans.

---

# PART VIII — BUDGET AND DEADLINE CALIBRATION

## 30. Structural budget anchors

For each supported plan, calculate:

1. Worst-case mandatory acquisition cost across the declared outcomes.
2. Cost of the union of all distinct candidate acquisitions.
3. Deadline-conditioned necessary budget bounds, where available.
4. Certified feasible budget levels, where independently established.

For the standard one-attempt additive-cost model, full-union cost provides a useful loose-budget anchor.

If repeated attempts, retries or other charges are included, account for them separately.

Do not treat every speculative acquisition as cost-free merely because it is affordable.

## 31. Budget levels

Define meaningful conditions such as:

### Tight

Worst-case mandatory acquisition cost.

This does not necessarily prohibit all speculation in every realized world, because some worlds may have remaining budget slack.

### Moderate

A prospectively chosen intermediate budget between mandatory and full-acquisition costs.

Where the exact ample-capacity theorem applies, its deadline-conditioned minimum budget may define a meaningful operating point.

Under finite capacity, use a certified feasible budget if available. Otherwise, identify the intermediate value as a calibrated experimental condition rather than a proven minimum sufficient budget.

### Loose

Enough budget to acquire every candidate physical action under the declared one-attempt model.

## 32. Prevent false budget diversity

For S-BUD cases, verify that tight is strictly below loose.

Three or five distinct integer-credit levels may not always exist.

Where requested levels coincide:

- Execute the identical configuration once.
- Reuse its results.
- Report the number of distinct budget conditions.
- Do not artificially invent extra budget levels.

Include genuinely budget-insensitive plans as negative controls.

## 33. Budget sensitivity

Physical evaluation:

- Two meaningful budget levels per relevant plan, selected prospectively.
- Additional levels only when necessary for the principal comparison.

Replay:

- Up to five distinct budget levels spanning the calibrated range.

Include a small, explicitly labeled infeasible-budget control population.

Do not combine these controls with the main feasible-task success denominator without disclosure.

## 34. Deadline anchors

Calculate:

- A perfect-information scheduling reference where supported.
- The waiting-policy completion time.
- Capacity-aware necessary completion floors.
- Independently feasible completion times where available.

Use the frozen E0 profile.

A suitable prospective deadline design includes tight, intermediate and loose targets relative to these quantities.

Ensure deadline levels are correctly ordered.

If the waiting and perfect-information times coincide, mark that plan as timing-insensitive rather than inventing a speculation opportunity.

A deadline above a necessary floor is not automatically feasible.

## 35. Evidence versus answer deadlines

Distinguish:

- Tool-evidence-ready deadline.
- Final-answer-ready deadline.
- Full question-to-answer deadline, including planning where relevant.

The scheduling theory principally concerns completion of required acquisitions.

Do not compare the tool-evidence completion time to an end-to-end answer deadline without accounting for model answering time.

For joint task success, explicitly declare the applicable deadline definition before execution.

## 36. Feasibility screening

Classify model-level conditions as:

- Certified infeasible.
- Certified feasible.
- Feasibility unresolved.
- Unsupported model.

Do not silently remove difficult cases based on observed execution failure.

Retain certified-infeasible conditions as a separate diagnostic stratum.

Never describe a necessary relaxation's acceptance as proof of original physical feasibility.

---

# PART IX — FINAL ANSWER GENERATION

## 37. Add final-answer generation to physical fixed-plan experiments

This is a mandatory refinement.

Existing FIXED_PLAN_LIVE experiments currently stop when evidence has been collected.

After physical execution, generate an actual answer using:

- The original benchmark question.
- The original images, if included in the common declared answer protocol.
- Only evidence legally collected and adopted by that execution.
- A fixed answer-generation prompt.
- The same backbone and decoding configuration across methods.

The answer model must not receive:

- Scheduler identity.
- Ablation identity.
- Ground-truth answer.
- Unexecuted branch results.
- Future observations.
- Results collected by another scheduling method.

Keep evidence presentation and token limits consistent.

## 38. Answer metrics

Record:

- Plan-generation time.
- Tool execution time.
- Evidence-ready time.
- Answer-generation time.
- Final-answer-ready time.
- Complete question-to-answer time.
- Physical resource-drain time.
- Final answer.
- Native benchmark score.
- Answer correctness where available.
- Evidence completeness.
- Budget compliance.
- Deadline compliance.

Evidence completeness and answer correctness must remain distinct.

If an arm fails to collect all evidence, preserve its failure.

Where the answer protocol permits a partial-evidence answer, report it separately and do not classify the investigation as successfully completed merely because the model guesses correctly.

## 39. Scoring

Use the existing official rule-based evaluators whenever possible.

For judge-based evaluation:

- Use the same declared judge across methods.
- Keep the judge blind to method identity.
- Disclose deviations from the upstream evaluation protocol.
- Do not enable paid calls without authorization.

Do not assign artificial answer accuracy to replay-only records.

---

# PART X — PHYSICAL PROFILING AND RESOURCE VALIDATION

## 40. Complete E0

The existing full deployment profile uses 280 physical tool requests across both replicas.

Run or prepare this calibration stage using development inputs only.

Collect:

- Warm and cold service times.
- Queueing delay.
- Median latency.
- P90 latency.
- Input dimensions.
- Number of images.
- GPU memory.
- Failure incidence.
- Resource demand.

Use the frozen profile for both online estimates and replay.

## 41. Measure the missing cross-tool contention

Within each replica, SAM3, OCR and Depth share the same perception GPU.

Conduct a bounded development measurement of:

- SAM3 alone.
- OCR alone.
- Depth alone.
- SAM3 and OCR concurrently.
- SAM3 and Depth concurrently.
- OCR and Depth concurrently.
- Three-tool concurrency only if memory safety is established.

Check actual service capacity and serialization.

Do not assume separately named service pools represent independent physical GPUs.

Where necessary, use the existing resource manager to enforce a common physical capacity constraint.

Do not trigger deliberate GPU OOM or interfere with unrelated workloads.

## 42. Measure deployment throughput

Conduct a small matched development comparison between:

- One execution replica.
- Two independent execution replicas.

Measure:

- Completed jobs per minute.
- Model and tool latency.
- Shared CPU interference.
- GPU utilization.
- Queueing delay.
- Errors.

This is infrastructure calibration, not a paper speedup result.

Do not claim a measured twofold throughput improvement without evidence.

---

# PART XI — CAPACITY-CONDITIONED MECHANISM VALIDATION

## 43. Targeted A4 investigation

The previous development population never showed a strengthened conditioned separation bound.

Create a small, prospective contention diagnostic population motivated by the existing mathematical resource-delayed-information witness.

Use:

- A mandatory information-producing action.
- Other legal resource-consuming actions.
- A conditional acquisition.
- A meaningful deadline or resource trade-off.
- Actual tool and physical resource constraints.

Run the supported model-level activation check before physical execution.

Compare:

- B3.
- B6.
- B6R.
- B7.
- A4 or the corresponding precisely controlled capacity-disabled variant.

## 44. Main E8 population

Prepare approximately:

- 12 physical contention plans.
- 48 replay contention models.

Include controls where contention does not change the necessary acquisition structure.

Record:

- Observation start and completion.
- Information availability.
- Shared-resource occupancy.
- Queueing.
- Conditioned separation deductions.
- Forced acquisitions.
- Dispatch divergence.
- Expenditure.
- Evidence-ready latency.
- Final-answer results where applicable.

## 45. Negative activation results

If A4 still has no effect, report it.

Do not repeatedly redesign the diagnostic until a favorable practical result appears.

The final mathematical capacity contribution may remain valid even if the physical deployment rarely exhibits its mechanism.

In that case, narrow the practical claim and retain the theoretical evidence.

Do not make practical success of A4 a universal requirement for running the remaining experiments.

---

# PART XII — REPLAY FIDELITY

## 46. Add a physical-versus-replay comparison

Replay currently supports many sensitivity and ablation results.

Before treating replay as representative of physical execution, measure its fidelity on the same 32 controlled plans selected for physical execution.

Match:

- Plan identity.
- Scheduler.
- Budget.
- Deadline.
- Resource configuration.
- Declared outcome conditions.
- Tool-duration model.

Where actual physical outcomes are reused for retrospective validation, label this explicitly.

Do not supply realized outcomes to the online scheduler before they would legitimately become available.

## 47. Distinguish two replay analyses

### Prospective replay

Uses frozen development distributions and declared possible outcomes.

This evaluates the scheduling policy under its model.

### Retrospective fidelity replay

Uses recorded physical durations or observed outcome information to examine how accurately the replay reproduces an actual execution.

This is a diagnostic, not a prospective online evaluation.

Report them separately.

## 48. Fidelity metrics

Calculate:

- Absolute and relative evidence-latency error.
- Median absolute percentage error where defined.
- Predicted timing-interval coverage.
- Budget-compliant evidence-completion agreement.
- Scheduling success agreement.
- Cohen's kappa where nondegenerate.
- Kendall rank agreement where defined.
- Paired method-difference sign agreement.

Record ties and undefined statistics explicitly.

An 80% sign-agreement target may be used as a prospectively declared diagnostic threshold, with uncertainty and sample counts.

Do not treat passing an arbitrary threshold as universal proof of replay validity.

## 49. No replay answer-quality fabrication

Replay alone cannot predict an answer to counterfactual evidence that was never supplied to a model.

Therefore:

- Evaluate evidence completion and scheduling outcomes in replay.
- Evaluate actual answer correctness only when an answer was generated and scored from the corresponding evidence.
- Do not copy a physical answer across replay arms that collect different evidence.

If replay fidelity is weak, present the sensitivity studies as model-based evidence rather than measured practical performance.

---

# PART XIII — MATHEMATICAL GROUNDING AND REFERENCE VALIDATION

## 50. Refine E5b

Extract supported scheduling models from the frozen agent-generated and controlled plans.

For each plan, record:

- Supported assumptions.
- Physical action identities.
- Dependencies.
- Declared possible outcomes.
- Observation semantics.
- Development-derived probabilities where applicable.
- Estimated durations.
- Costs.
- Resource demands.

Never construct the model's possible worlds from knowledge of the realized confirmatory outcome alone.

## 51. Reference comparisons

Where supported, compare:

- Legal B3 policy.
- Legal B6 policy.
- Legal B6R policy.
- Legal B7 policy.
- Certified lower bound.
- Independently exact original optimum, if tractable.
- Perfect-information reference.

Distinguish the clairvoyant reference from the original nonanticipative optimum.

Report expected and robust objectives separately.

Do not compare an expected-cost objective against a worst-case completion-time reference without an explicit justified relationship.

## 52. Original-schedule verification

Verify that every claimed feasible policy satisfies the original model's:

- Dependencies.
- Resource capacities.
- Budget constraints.
- Information constraints.
- Physical action eligibility.

Use complete or verified automatic action enumeration for exact references.

Do not treat restricted-action-space results as complete original optima.

## 53. Certificates and theorem scope

Use the existing certificate checkers within their supported contracts.

Add mutation tests where appropriate.

Do not claim every practical online schedule has a mathematical optimality certificate unless that certificate actually exists.

Normal-form transformations must operate on legal contingent policies with the required assumptions, not independently transform realized trajectories and assume the resulting collection remains nonanticipative.

Report theorem verification separately from practical scheduler performance.

A heuristic B7 policy is not guaranteed to attain every exact theoretical minimum merely because it uses necessary deductions.

## 54. Prevent future-information leakage

Add a regression test establishing that changing a stored realized outcome does not change the initial declared model or initial scheduler information when the prior plan and development estimates are identical.

Check that observations update the information state only after their actual availability.

---

# PART XIV — MECHANISM LOGGING AND ATTRIBUTION

## 55. Per-decision records

Extend the existing scheduler logs with explicit mechanism fields.

For each decision, record:

- Observable information state.
- Eligible actions.
- Speculative candidates.
- Remaining budget.
- Required future reservation.
- Structural deductions.
- Action priority.
- Selected action.
- Rejected action.
- Resource occupancy.
- Decision time.
- Reason code.

Suggested reason codes:

- READY_ACTION.
- GREEDY_SPECULATION.
- FORCED_EARLY_ACQUISITION.
- LATEST_START.
- RESERVATION_BLOCK.
- CONDITIONED_INFORMATION.
- INFEASIBILITY_DETECTED.
- RESOURCE_BLOCK.
- FALLBACK.

## 56. Starvation measurement

Record a starvation event when a required remaining action cannot execute because previous committed expenditure leaves insufficient budget.

Distinguish this from:

- An initially infeasible budget.
- Tool failure.
- Invalid plan.
- Timeout.
- Missing artifact.
- Other physical blocking.

## 57. Expenditure attribution

Where the controlled outcome definition supports it, classify paid actions as required or not required in the realized outcome.

For natural plans without a reliable required-action set, report unused adopted evidence or unused speculative outputs instead.

Do not equate unused evidence with provably unnecessary work.

## 58. Dispatch divergence

Compute whether B7 differs from:

- B3.
- B6.
- B6R.
- The relevant factorial control.

Distinguish:

- Adapter invocation.
- Deduction generation.
- Decision change.
- Actual physical dispatch change.
- Outcome difference.

Record the first observed divergence where possible.

A recorded reason code supports mechanism interpretation but does not by itself prove that a particular action caused the entire performance difference.

Use the controlled ablations for causal attribution.

---

# PART XV — STATISTICAL PROTOCOL

## 59. Freeze primary research endpoints

Before confirmatory execution, define a small number of principal endpoints.

Recommended:

### P1 — Joint task success

Correct answer, required evidence completion, budget compliance and deadline compliance.

Principal comparison: B7 versus B6R.

Primary population: prospectively declared budget-sensitive physical plans at a common tight operating condition.

### P2 — Unnecessary acquisition expenditure

Principal comparison: B7 versus B6 and B6R, with the exact primary contrast frozen in advance.

Population: supported controlled physical plans with known required-action sets.

### P3 — Execution latency

Principal comparison: B7 versus B6R.

Report complete end-to-end latency, evidence-ready latency and completion status.

If a latency non-inferiority claim is intended, prospectively declare a scientifically justified margin and a failure-aware statistical procedure.

Do not infer non-inferiority from a nonsignificant difference.

## 60. Statistical units

The independent unit is the benchmark question or frozen investigation plan.

Multiple:

- Scheduling methods.
- Outcomes.
- Budget levels.
- Deadline levels.
- Timing repetitions.

are nested measurements, not independent samples.

Preserve these dependencies during resampling.

## 61. Statistical implementation

Support:

- Paired effect estimates.
- Paired cluster bootstrap confidence intervals.
- Approximately 10,000 bootstrap resamples.
- Frozen statistical seed.
- Exact McNemar tests for paired binary comparisons when there is one independent paired outcome per question at the declared operating point.
- Cluster-aware paired analysis for multiple conditions per question.
- Appropriate paired cost and latency analysis.
- Holm correction across the predeclared primary hypothesis family.

Secondary comparisons should be clearly labeled exploratory or use an explicitly declared multiplicity correction.

Do not combine heterogeneous datasets or constructed and agent-generated populations without documenting the weighting and aggregation rule.

Report each population independently even if a pooled estimate is also provided.

## 62. Failures and timeouts

Retain every attempted execution.

For joint success, failures and timeouts count as unsuccessful.

For latency, do not report successful-only averages as the sole primary result.

Use a declared failure-aware or censoring-aware summary, with completion rates and successful-only latency as supporting measurements.

Do not assign a completed-task latency to an unfinished task.

## 63. Statistical limitations

The physical sample sizes are intended to identify substantial effects.

They may not support precise claims about small differences in accuracy or latency.

Report confidence intervals and detectable-effect limitations.

Do not interpret weak statistical power as evidence that two methods are equivalent.

---

# PART XVI — DEVELOPMENT PILOT AND CONFIRMATORY VALIDITY

## 64. Separate all development and confirmatory identities

The previous small population was nested inside the full population.

For this refinement, create an explicitly disjoint development population.

Use it for:

- Planner prompt verification.
- Conditional template design.
- Budget calibration.
- Deadline calibration.
- Profiling.
- A4 diagnostics.
- Replay fidelity checks.
- Baseline verification.

Do not reuse these examples as untouched confirmatory evidence.

## 65. Development pilot

After implementing the required changes, perform a bounded development pilot using approximately 8–12 distinct plans, subject to existing GPU authorization.

This is not the complete main-small campaign.

Use the pilot to verify:

- Frozen agent-generated planning.
- Final-answer generation.
- Native scoring.
- B6R and B6D.
- Factorial independence.
- Meaningful budget levels.
- Legal execution.
- Scheduling mechanism logging.
- Physical-versus-replay comparison.
- Exact-reference correctness.
- Resource accounting.
- Report generation.

Full development-only E0 profiling may be performed if required and covered by the existing resource authorization.

Do not execute the confirmatory population.

## 66. Readiness gates

Require:

- No unresolved experimental harness failures.
- Correct baseline and ablation definitions.
- No future-information leakage.
- Correct budget and resource accounting.
- Actual final-answer scoring where required.
- At least some meaningful conditional and budget-sensitive development structures.
- Correct separation of physical and replay evidence.
- Valid frozen configuration.

Record B7 versus B6R divergence and A4 activation as scientific diagnostics.

Do not require B7 to win, or require a particular divergence percentage, before permitting evaluation.

If no meaningful mechanism can be exercised, identify the reason and propose a bounded experimental correction or narrower claim.

Do not repeatedly tune the population based on favorable observed outcomes.

## 67. Freeze procedure

Create a versioned experimental freeze containing:

- Source fingerprints.
- Configuration files.
- Dataset revisions.
- Development and confirmatory identities.
- Candidate planning manifests.
- Plan-generation prompt.
- Eligibility rules.
- Controlled generator rules.
- Structural strata.
- Branch probabilities.
- E0 profile.
- Budget and deadline rules.
- Primary endpoints.
- Statistical procedures.
- Resource deployment.
- Baseline and ablation definitions.

Freeze the generation and analysis protocol before generating confirmatory plans.

Freeze the resulting validated plan manifest before comparing scheduling methods.

Any subsequent correction must be versioned and transparently documented.

---

# PART XVII — SUPPLEMENTARY EXPERIMENT PRIORITIES

## 68. Important supporting experiments

Retain by default:

- Extended methodological ablations.
- Deadline sensitivity.
- Capacity sensitivity.
- Detailed behavior and mechanism analysis.
- Robustness against latency uncertainty.
- Tool failure analysis.
- Repeated physical timing measurements.
- Complete mathematical reference evidence.

Use measured development latency distributions and failure observations where available.

Clearly distinguish measured variability from synthetic stress conditions.

## 69. Reduce unnecessary computation

Keep the following implemented but optional:

- Broad additional VQA benchmark expansion.
- Second-backbone evaluation.
- External search.
- Full official dataset evaluation.
- Complete external framework reproduction.
- Large worker-scaling campaigns.

These should not block the final principal evaluation.

B3 and B6 may be described as adapted scheduling comparators inspired by relevant literature, but must not be represented as exact reproductions of LLMCompiler or Speculative Actions unless such reproduction has actually been performed.

## 70. Physical timing repetitions

Use approximately 12 prospectively selected physical plans.

Repeat relevant B3, B6, B6R and B7 conditions three times where feasible.

Keep repetitions nested within their original plan identities.

Use these measurements to assess execution variability and the robustness of paired latency comparisons.

---

# PART XVIII — EFFICIENT FOUR-GPU EXECUTION

## 71. Preserve the current deployment

The existing two-replica deployment is:

Replica A:

- GPU 2: Qwen3-VL-8B.
- GPU 3: SAM3, OCR and Depth.

Replica B:

- GPU 0: Qwen3-VL-8B.
- GPU 1: SAM3, OCR and Depth.

Use all four GPUs only within the verified current authorization.

Preserve the existing isolated endpoints, checkpoints, service ownership checks and resource protections.

## 72. Computational fairness

Keep every matched question or plan's comparison arms on the same replica wherever possible.

Counterbalance execution order.

Use consistent cache and warm-up policies.

Do not share test-instance tool results between independent physical arms.

CPU-only replay and reference work may run concurrently if it does not materially interfere with physical timing.

Preserve all existing resume and checkpoint behavior.

## 73. Workload calculation

Recalculate the actual number of planned configurations after the refinements.

For example:

- E1: 120 questions × 4 methods = 480 natural rollouts.
- E1P-F: target 96 plans × 6 methods = 576 configurations at one operating point, before additional factorial cells, budget conditions, repetitions and reuse.
- E2L: 32 physical plans, with the declared method and operating-condition matrix.
- E2: 96 replay plans, with the declared sensitivity grid.

Do not reuse the old campaign counts.

Generate a detailed final manifest distinguishing:

- Distinct questions.
- Distinct generated plans.
- Physical rollouts.
- Planning calls.
- Answer-generation calls.
- Replay configurations.
- Exact-reference tasks.
- Reused configurations.
- Blocked or optional tasks.

Estimate runtime from measured development throughput.

Remember that the new final-answer step adds model inference time to physical fixed-plan evaluations.

---

# PART XIX — MASTER SCRIPTS AND COMMANDS

## 74. Preserve and update the four wrappers

Keep the existing scripts:

`scripts/parsec_vl/experiments/launchers/run_main_small.sh`

`scripts/parsec_vl/experiments/launchers/run_main_full.sh`

`scripts/parsec_vl/experiments/launchers/run_supplementary_small.sh`

`scripts/parsec_vl/experiments/launchers/run_supplementary_full.sh`

Update them to use the refined experimental program.

Do not create a second unrelated runner architecture.

## 75. Revised small campaigns

The small campaigns should use development or explicitly separate pilot identities.

They should contain approximately 10–12 identities per applicable population and preserve the principal comparison arms.

Automatically generate PILOT-labeled reports.

Do not pool these results into the final confirmatory analysis.

## 76. Revised full campaigns

The main-full wrapper should prioritize:

1. Frozen agent-generated physical evaluation.
2. Controlled physical evaluation.
3. Factorial ablations.
4. Budget and deadline comparisons.
5. Mathematical references.
6. Natural applicability evaluation.
7. Principal contention validation.
8. Mechanism and statistical analyses.

Perform E0 and configuration freeze before confirmatory execution.

Run the CPU-only supporting analysis concurrently where safe.

The supplementary-full wrapper should prioritize robustness, sensitivity, additional ablations and timing repetitions.

Optional experiments should require explicit enabling.

## 77. Individual experiment commands

Provide complete copy-paste commands for:

- Full E0 profiling.
- Development calibration.
- E1 natural evaluation.
- E1P-F plan generation.
- E1P-F plan validation.
- E1P-F physical execution.
- E1P-L complete live execution.
- E2/E2L.
- B6R and B6D comparisons.
- The complete factorial.
- E3 individual ablations.
- E4 budget sensitivity.
- E4b deadline sensitivity.
- E5/E5b.
- E6.
- E8/E8L.
- Replay-fidelity analysis.
- E11 robustness.
- E13 physical repetitions.
- Statistical analysis.
- Report generation.
- Scientific auditing.
- Resume.

Provide small and full commands where applicable.

Verify every documented argument.

## 78. Progress monitoring

Preserve the existing real-time progress system.

Extend it as needed to display:

- Plan-generation progress.
- Eligibility and validation counts.
- Physical execution progress.
- Answer-generation progress.
- Replay progress.
- Exact-reference progress.
- Completed, remaining, failed and reused jobs.
- Replica utilization.
- Dynamic ETA.

Do not introduce monitoring overhead that materially affects the measured latency.

---

# PART XX — AUTOMATIC REPORTING

## 79. Principal result exhibits

Prepare the following main-paper tables and figures from actual results.

### Main table — Agent-generated plan evaluation

Compare the principal methods on:

- Official answer score.
- Joint success.
- Evidence-ready latency.
- Final-answer latency.
- Tool credits.
- Unnecessary acquisitions.

### Controlled experiment table

Report the same metrics by structural stratum and overall population.

### Factorial table

Report the separate and combined effects of deductions and reservation.

### Budget–deadline figure

Show distinct calibrated operating points.

Distinguish physical measurements from replay curves.

### Mathematical grounding table

Report feasible objectives, certified bounds and exact-reference gaps.

### Applicability table

Report plan declaration, validity, adapter activation, dispatch divergence, starvation, fallback and scheduling overhead.

### Contention timeline

Generate a real physical timeline if the relevant mechanism is observed.

Do not invent a favorable timeline.

## 80. Supplementary reports

Generate:

- Full development profile.
- Replica throughput comparison.
- Cross-tool contention measurements.
- Candidate planning and eligibility inventory.
- Frozen plans and hashes.
- Complete per-dataset results.
- Complete per-stratum results.
- Additional ablations.
- Replay-fidelity analysis.
- Latency uncertainty and failure analysis.
- Timing repetition results.
- Existing mathematical evidence.
- Statistical analysis.
- Complete execution traces and reproducibility instructions.

Preserve the existing automatic report generation after every individual experiment.

---

# PART XXI — REQUIRED TESTS AND VERIFICATION

## 81. Add targeted regression tests

Include at least:

- B6R differs from B6 only through reservation.
- B6D differs from B6 only through the declared deductions.
- Factorial factors are independently controlled.
- Original B7 behavior is preserved.
- A world requiring every action is flagged budget-insensitive under the declared model.
- S-BUD plans have genuinely distinct tight and loose anchors.
- Duplicate integer budget conditions are reused correctly.
- Deadline conditions are correctly classified.
- Frozen plans are identical across arms.
- Invalid plans remain in the candidate inventory.
- Ground-truth answers are absent from planner inputs.
- Answer generation sees only legal adopted evidence.
- Fixture and replay answers are not falsely scored as physical answers.
- Actual answer scoring reproduces.
- Future-information leakage is prevented.
- Failed and timed-out runs retain their correct dispositions.
- Statistical resampling uses the correct plan-level units.
- Replay fidelity handles ties and undefined metrics.
- Shared physical GPU capacities are respected.
- Master-runner fail-fast behavior works when services are unavailable.
- Checkpoint and resume remain compatible.
- Progress reporting remains functional.

Rerun the relevant PARSEC-VL regression tests.

Do not modify frozen research tests to hide failures.

---

# PART XXII — REQUIRED FINAL DELIVERABLES

## 82. Final experimental refinement report

Create:

`docs/ICAPS2027_AGENTIC_EXPERIMENT_REFINEMENT_REPORT.md`

Include:

- Independent reviewer recommendations.
- Accepted recommendations.
- Modified recommendations and reasons.
- Remaining unsupported suggestions.
- Revised experimental motivation.
- Revised experiment inventory.
- Workload construction.
- Structural strata.
- Baseline definitions.
- Factorial definitions.
- Budget and deadline calibration.
- Final-answer evaluation.
- Replay fidelity.
- Physical contention validation.
- Development pilot results.
- Statistical protocol.
- Actual planned rollout counts.
- Measured throughput and runtime estimates.
- Remaining scientific limitations.

## 83. Development pilot report

Create:

`docs/ICAPS2027_AGENTIC_DEV_PILOT_REPORT.md`

Report:

- All attempted development identities.
- Actual execution modes.
- Physical and replay results.
- Plan validity.
- Baseline activation.
- Factorial activation.
- Budget diversity.
- Deadline feasibility.
- Final-answer scoring.
- A4 activation or non-activation.
- Replay fidelity.
- Errors.
- Audit results.
- Remaining blockers.

Label every result PILOT.

## 84. Update final command catalog

Update:

`docs/icaps2027/agentic_experiments/FINAL_COPY_PASTE_COMMANDS.md`

Include:

- All individual experiment commands.
- Small and full commands.
- Calibration commands.
- Frozen-plan preparation commands.
- Factorial and ablation commands.
- Replay-fidelity commands.
- Four master launchers.
- Resume commands.
- Monitoring commands.
- Report and audit commands.

The researcher should be able to execute the refined campaign directly without reconstructing configuration arguments.

## 85. Update protocol documentation

Update the existing:

- EXPERIMENT_DESIGN.md
- SAMPLING_PROTOCOL.md
- STATISTICAL_PROTOCOL.md
- SCHEDULER_METHODS.md
- ABLATION_DEFINITIONS.md
- RESOURCE_CONFIGURATION.md
- BUDGET_ACCOUNTING.md
- MAIN_PAPER_EXPERIMENTS.md
- SUPPLEMENTARY_EXPERIMENTS.md
- REPRODUCIBILITY.md
- FINAL_RESEARCHER_HANDOFF.md

Preserve historical reports and their original results.

## 86. Final structured completion summary

Return:

```text
OVERALL REFINED EXPERIMENTAL READINESS:

FROZEN MATHEMATICAL RESEARCH PRESERVED:
ORIGINAL B7 PRESERVED:

E1 NATURAL SAMPLE:
E1 MATCHED B6 COMPARISON:

E1P-F FROZEN PLAN PIPELINE:
CANDIDATE PLANNING MANIFEST:
PLAN ELIGIBILITY RATE:
E1P-L LIVE PIPELINE:

B6R PROTECTED GREEDY:
B6D DEDUCTION GREEDY:
CONTROLLED FACTORIAL FULL CELL:
FACTORIAL INDEPENDENCE VERIFIED:

CONTROLLED PHYSICAL PLAN POPULATION:
CONTROLLED REPLAY POPULATION:
S-BUD COUNT:
S-SPEC COUNT:
S-WAIT COUNT:
S-PAR COUNT:
S-CONT COUNT:

DISTINCT BUDGET LEVELS:
DEADLINE CLASSIFICATION:
INFEASIBLE CONTROL POPULATION:

FINAL ANSWER GENERATION:
NATIVE SCORING:
EVIDENCE AND ANSWER LATENCY SEPARATED:

FULL DEVELOPMENT PROFILE:
CROSS-TOOL CONTENTION MEASURED:
TWO-GPU VS FOUR-GPU THROUGHPUT:

A4 ACTIVATION:
CONDITIONED SEPARATION ACTIVATION:
PHYSICAL CONTENTION VALIDATION:

REPLAY FIDELITY:
ANSWER CORRECTNESS NOT FABRICATED IN REPLAY:

MATHEMATICAL REFERENCE VALIDATION:
CERTIFICATE CHECKING:
FUTURE-INFORMATION LEAKAGE TEST:

STARVATION LOGGING:
DISPATCH DIVERGENCE:
MECHANISM ATTRIBUTION:

PRIMARY ENDPOINTS FROZEN:
STATISTICAL PROTOCOL:
DEVELOPMENT-CONFIRMATORY SEPARATION:

MAIN SMALL PLANNED CONFIGURATIONS:
MAIN FULL PLANNED CONFIGURATIONS:
SUPPLEMENTARY SMALL PLANNED CONFIGURATIONS:
SUPPLEMENTARY FULL PLANNED CONFIGURATIONS:

ESTIMATED PHYSICAL EXECUTION TIME:
ESTIMATED TOTAL CAMPAIGN TIME:

TARGETED TEST RESULTS:
REGRESSION TEST RESULTS:
DEVELOPMENT PILOT AUDIT:

MAIN SMALL WRAPPER:
MAIN FULL WRAPPER:
SUPPLEMENTARY SMALL WRAPPER:
SUPPLEMENTARY FULL WRAPPER:
INDIVIDUAL EXPERIMENT COMMANDS:
PROGRESS MONITORING:
RESUME VERIFIED:

COMPLETE SMALL CAMPAIGN EXECUTED: NO
COMPLETE FULL CAMPAIGN EXECUTED: NO

REMAINING BLOCKERS:
KNOWN SCIENTIFIC LIMITATIONS:

RECOMMENDED FIRST COMMAND:
MAIN SMALL COMMAND:
MAIN FULL COMMAND:
SUPPLEMENTARY SMALL COMMAND:
SUPPLEMENTARY FULL COMMAND:
RESUME COMMAND:
MONITOR COMMAND:

FINAL REPORT LOCATION:
PILOT REPORT LOCATION:
COMMAND CATALOG LOCATION:
```

---

# PART XXIII — FINAL CONSTRAINTS

## 87. Preserve research and infrastructure

Do not:

- Change the mathematical methodology.
- Modify frozen theoretical evidence.
- Commit, push or reset the repository.
- Delete old experimental results.
- Introduce unauthorized paid calls.
- Download additional large models without approval.
- Use GPUs outside the verified allocation.
- Interfere with unrelated services.
- Launch the full confirmatory campaign.

## 88. Scientific responsibility

The revised experiment design must remain valid even if:

- Natural agents rarely expose plans.
- B6R performs as well as B7.
- Structural deductions provide little practical improvement.
- Capacity-conditioned reasoning rarely activates.
- Waiting is frequently preferable.
- Replay fidelity is weak.
- Some workload families provide no benefit.
- Scheduling overhead offsets the execution benefit.

Do not hide these outcomes.

The objective is to establish where the methodology helps, why it helps, and where its applicability is limited.

We are not designing experiments to guarantee positive results.

## 89. Final instruction

Implement this targeted experimental refinement using the existing PARSEC-VL system.

Prioritize the essential changes:

1. Frozen agent-generated conditional plans.
2. Final-answer generation and scoring.
3. Protected greedy baseline B6R.
4. Clean deductions-by-reservation factorial.
5. Nondegenerate conditional workload design.
6. Correct structural budget and deadline calibration.
7. Replay fidelity.
8. Capacity-mechanism diagnostics.
9. Statistical validity and complete reporting.

After implementation, conduct only the necessary development calibration, targeted tests and bounded development pilot.

Preserve the original mathematical methodology.

Deliver the updated individual experiment scripts, four master campaign wrappers, complete command catalog, development pilot evidence and final readiness report.

Stop after this preparation. The researcher will authorize and execute the complete confirmatory campaigns separately.