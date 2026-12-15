# BICAS-VL — FINAL METHODOLOGICAL CORRECTION, IMPLEMENTATION, VALIDATION AND EXPERIMENTAL CAMPAIGN FOR ICAPS 2027

## 1. Your role and overall objective

Act as a senior research engineer, mathematical optimization researcher, conditional planning and scheduling specialist, vision-language agent researcher, experimental scientist, and HPC deployment engineer.

You are responsible for completing the final implementation and validation cycle of our existing ICAPS 2027 research project.

Paper title:

**BICAS-VL: Budgeted Information-Aware Conditional Action Scheduling for Vision-Language Agents**

Target venue:

**ICAPS 2027 Main Track — Long Paper**

Our working submission deadline is December 15, 2026, at 6:59 AM Eastern Time. Confirm this against the conference's official deadline information if necessary.

This is the final major implementation cycle before submission.

The objective is to establish the strongest scientifically valid mathematical, algorithmic and experimental contribution possible within the existing BICAS-VL research direction.

We want:

- A mathematically defensible scheduling algorithm.
- Correct implementation of the existing theory.
- Improved scheduling performance against strong baselines where supported.
- Fair attribution of any performance improvements.
- Robust, independently verified modeled evaluations.
- Real physical execution evidence.
- Diverse benchmark-grounded experiments.
- Efficient GPU utilization.
- Complete reproducibility.
- Publication-ready result tables.

Do not introduce another unrelated research direction.

Do not optimize the experiment population, metrics, baseline definitions or reporting to artificially manufacture favorable results.

A negative or inconclusive result must remain visible.

Our goal is a strong research paper, not merely a favorable benchmark table.

---

# PART A — EXISTING REPOSITORY, MATERIALS AND RESEARCH CONTEXT

## 2. Repository and worktree information

Existing repository:

`/home/ai5377/BITE-harness`

GitHub:

`https://github.com/mdakilraihaniftee/BITE-harness.git`

Historical branch:

`icaps_27`

Historical frozen B7 revision:

`2379a2dcb46e71eef7a448e8710610c9a5d662c1`

Current B8 development branch:

`icaps_27-b8`

Current isolated B8 worktree:

`/tmp/bite-bicas-vl-b8`

Existing B8 development artifacts:

`/tmp/bicas-b8-development.8Fudre/`

Existing reusable deployment infrastructure:

- `/home/ai5377/rc-kit`
- `/home/ai5377/deployment-guides`

Read the actual repository, current worktree, research documents, implementation reports and execution guides before modifying anything.

Do not assume that the current B8 worktree has been published.

Determine its actual Git status and preserve every existing modification.

Immediately create a durable backup of the current B8 worktree and its scientific evidence outside `/tmp`.

The original historical B7 implementation and result directories must remain intact.

## 3. Required research materials

Inspect the following materials wherever available:

1. `BICAS-VL-B8-source.patch`
2. `BICAS-VL-B8-scientific-evidence.zip`
3. `BICAS-VL-B8-development-traces.zip`
4. `BICAS-VL-B8-reports.zip`
5. `BICAS-VL-scientific-review.zip`
6. `BICAS-VL — Independent Research Review for ICAPS 2027.md`
7. `BICAS-VL B8 — Final Independent Review(1).md`
8. The consolidated final research assistant analysis.
9. The existing Phase 1–4 mathematical research reports.
10. The original PI and TIGRIS experimental reports.

The final independent review and this consolidated implementation specification are the controlling research requirements.

Where this prompt corrects an earlier recommendation, follow this prompt.

Important source directories include:

- `openvlharness/parsec_vl/agentic/`
- `openvlharness/parsec_vl/research/`
- `scripts/parsec_vl/experiments/`
- `scripts/sporc/`
- `scripts/tigris/`
- `rc/`
- `tests/parsec_vl/`
- `docs/icaps2027/`
- `docs/icaps2027/b8/`

Locate the actual modules rather than assuming every suggested file path is exact.

## 4. Preservation and authorization requirements

Before beginning:

- Preserve the frozen B7 source revision.
- Preserve historical B7 results and their manifests.
- Preserve the current B8 development artifacts.
- Record the source identity and tracked/untracked modifications.
- Write all new results to new versioned output directories.
- Do not modify existing frozen research results.
- Do not expose credentials or secrets.
- Do not alter unrelated projects or shared environments.
- Do not download new models or datasets unnecessarily.
- Do not commit or push before the required publication approval.
- Do not launch GPU jobs or expensive campaigns before explicit GPU authorization.

Complete the CPU implementation, tests, previews and readiness reports first.

Prepare the full physical execution workflow so the operator can authorize and launch it immediately after reviewing the evidence.

---

# PART B — RESEARCH PROBLEM AND EXISTING MATHEMATICAL CONTRIBUTION

## 5. Preserve the existing research motivation

BICAS-VL studies budgeted information-aware conditional action scheduling for vision-language agents.

Vision-language agents acquire evidence through tools such as:

- Visual grounding.
- OCR.
- Depth estimation.
- Camera estimation.
- Image zoom and cropping.
- Other supported perception operations.

The necessity of future actions can depend on information produced by earlier operations.

Waiting for information can avoid unnecessary irreversible expenditure.

Speculating before information becomes available can reduce completion time but consume limited credits and shared computational resources.

The fundamental problem includes:

- Partial information.
- Nonanticipative scheduling.
- Conditional action requirements.
- Irreversible acquisition costs.
- Hard budgets.
- Deadlines.
- Precedence constraints.
- Artifact dependencies.
- Renewable resource capacities.
- Information availability.
- Shared-resource contention.

Our research is not simply parallel execution of independent tool calls.

It studies when an action must be acquired, whether information can safely be obtained first, when irreversible commitment becomes necessary, and whether a feasible conditional continuation remains available.

## 6. Preserve the existing theoretical framework

Retain the supported mathematical contributions already developed in the earlier research phases.

### Capacity-free theory

- Observe-early, commit-late normal form.
- Mandatory observation backbones.
- Greatest feasible latest-start tables.
- Least necessary acquisition sets.
- Coordinatewise minimum sufficient budgets.
- Progressive information refinement.
- Compact information-state representations.
- Exact characterizations for supported objective formulations.
- Complexity distinctions.

### Finite-capacity theory

- Necessary scheduling bounds.
- Resource-conditioned latest-start windows.
- Capacity-conditioned information separation.
- Additional forced acquisitions caused by delayed information.
- Irreversible acquisition coupling.
- Iterative structural deductions.
- Joint deadline–charge bounds.
- Independently checkable certificates.

The main finite-capacity insight remains:

Shared resources can delay the time at which uncertain worlds become distinguishable. This can force irreversible acquisitions before the information determining their necessity becomes available.

Do not claim general exactness for arbitrary finite-capacity conditional scheduling.

Preserve all theorem assumptions, restrictions, counterexamples and verification evidence.

The existing retained theoretical evidence includes:

- 324 confirmatory records.
- 318 supported instances.
- 636 strict-below SMT checks reported UNSAT.
- Existing structural-relaxation and exact-reference evaluations.

Among the previously reported remaining expected-objective gaps:

| Structural method | Exact closures | Closed or reduced gaps |
|---|---:|---:|
| X7 | 24 | 29 |
| X9 | 50 | 68 |
| X11 | 74 | 88 |

These historical results must be verified against their original receipts before inclusion in new reports.

Do not represent all X11 improvements as purely structural improvements; some arise from generic scenario-group optimization.

The final implementation should establish a precise theory-to-algorithm connection without introducing unsupported new mathematical claims.

---

# PART C — VERIFIED FINDINGS FROM THE TWO REVIEWS

## 7. Historical B7 experimental weaknesses

The original full TIGRIS campaign:

`tigris-main-20261210-022956`

completed with:

`VERIFIED_WITH_WARNINGS`

Important reported historical evidence:

- 15 main experimental modules, excluding earlier E0 calibration.
- 6,715 configurations accounted for.
- 1,746 assigned physical configurations.
- 400 reused physical records.
- 1,346 non-reused physical configurations.
- 794 non-reused fixed-plan physical configurations.
- 2,395 fixed-plan action timing entries.
- 284 successful audit checks.
- Zero audit failures.
- One ineffective-ablation warning.

These original results revealed several problems.

### 7.1 Insufficient physical scheduling tension

In the historical E02L experiment, median evidence-ready time was approximately 30% of the available deadline.

B3, B6R and B7 completed evidence in 28 of 32 investigations.

All completed investigations met their deadlines.

The experiment therefore did not establish a meaningful physical advantage for speculation or advanced conditional scheduling.

Tool failures and incomplete evidence must be distinguished from genuine deadline misses.

### 7.2 Premature irreversible purchases

B7 often converts necessary-acquisition facts directly into immediate action dispatch.

In four harmful-speculation investigations, B7 acquired one additional unnecessary action relative to B6R.

These cases explain the primary historical expenditure difference.

In three of these four cases, the distinguishing observation reportedly arrived before the estimated latest permissible launch of the unnecessary acquisition.

This suggests a potentially useful physical commit-late mechanism.

It does not establish that B8 would have saved those credits.

### 7.3 Duration-estimation weakness

Historical prospective replay reported:

- Median absolute error: 1.449 seconds.
- Median absolute percentage error: 190.5%.
- Success agreement: approximately 71.05%.
- Prediction interval coverage: approximately 16.2%.

Measured-duration retrospective replay performed substantially better.

### 7.4 Inadequate constrained references

Original E05b did not evaluate the paired hard-budget and deadline conditions needed to exercise the distinctive scheduling mechanism.

The B7 mathematical adapter consequently returned `NO_DEADLINE`.

The revised experiment must provide exact references under the intended joint constraints.

### 7.5 Natural-agent applicability

The original natural B7 experiment produced:

- 54 correct answers out of 120.
- Mean latency of approximately 81.64 seconds.
- No declared conditional plans.
- Zero meaningful mathematical scheduling interventions in the primary natural-agent population.

The eligible frozen agent-generated population is also structurally limited:

- 34 eligible plans out of 144 candidates.
- 32 eligible plans contain two actions.
- Two contain three actions.
- Every eligible plan contains one guarded action.

Therefore, do not claim that B8 improves unrestricted natural-agent reasoning unless a separate valid integration establishes that result.

---

## 8. Current B8 implementation status

The existing Verified Commit-Late BICAS-VL implementation already contains:

- Verified TIMED conditional policies.
- Reservation accounting separate from expenditure.
- A verified non-speculative waiting gate.
- Bounded conditional-policy search.
- Independent witness verification.
- Timer-triggered replay and fixed-plan execution.
- Observation-triggered cancellation.
- Witness invalidation.
- Protected B6R fallback.
- Constrained TIMED references.
- World-complete modeled evaluation.
- A grouped duration estimator.
- Independent-population freezing machinery.
- TIGRIS support for positive worker counts, including odd counts.

The coding agent previously reported 143 selected regression tests passing.

The independent reviewer additionally reconstructed 192 worlds and observed identical B7 launch timelines under the frozen and patched implementations.

Keep these historical regression tests and strengthen their reproducibility.

The current B8 implementation remains development software.

It does not yet have native physical confirmation or a complete production B8 registry.

---

## 9. Independently verified B8 development evidence

The two reviews established:

- 96 development investigations.
- Eight benchmark datasets.
- Four investigation families.
- 1,112 plan/method/condition records.
- 2,256 world-level execution records.
- Zero duplicate plan/method/condition records.
- Zero recorded hard-budget violations.
- Consistent recorded weighted cost and completion summaries.

### 9.1 Original modeled performance

| Method | Pure modeled deadline success | Including recorded scheduler overhead |
|---|---:|---:|
| B3 | 45/96 | 45/96 |
| B6R | 64/96 | 64/96 |
| B7 | 68/96 | 66/96 |
| B6R-T | 96/96 | 96/96 |
| B8 | 96/96 | 96/96 |
| B8-LevelB | 96/96 | 96/96 |
| B8-NoTimer | 96/96 | 96/96 |
| B8-NoWait | 96/96 | 89/96 |

These are historical development results, not independent confirmation.

They must be preserved even if the corrected results differ.

### 9.2 Distinct-anchor investigations

Among 43 investigations where the waiting and optimal deadline anchors differ:

| Method | Robust deadline success |
|---|---:|
| B3 | 0/43 |
| B6R | 15/43 |
| B7 | 19/43 |
| B6R-T | 43/43 |
| B8 | 43/43 |
| Exact event-driven reference | 43/43 |

The remaining 53 investigations have coincident anchors.

### 9.3 Important new finding

The final independent reviewer evaluated exact optimization under the original `LOCAL_COMPLETION_EVENT` contract.

The exact event-driven reference:

- Meets all 43 distinct-anchor deadlines.
- Matches the exact TIMED reference's minimum expected credits on all 96 development plans.

This changes our interpretation.

The existing modeled improvement primarily demonstrates verified conditional optimization outperforming greedy scheduling.

It does not establish an incremental benefit from timer capability or structural deductions.

### 9.4 Expenditure

B8 versus B6R:

- Both succeed in 64 investigations.
- B8 alone succeeds in 32.
- Conditional expenditure difference among jointly successful cases: approximately −0.317 credits.
- Unconditional mean expenditure difference: approximately +0.039 credits.

B8 versus B7:

- Both succeed in 68 investigations.
- B8 alone succeeds in 28.
- Conditional expenditure difference: approximately −0.298 credits.
- Unconditional mean expenditure difference: approximately −0.083 credits.

Do not report the conditional savings as unconditional improvements.

### 9.5 Structural attribution

B8, B6R-T and B8-LevelB have identical action identities, start times, finish times and charges across all 139 corresponding plan/condition records, covering 282 world traces per method.

The structural engine generates approximately 44.6 facts on average across 98 applicable joint-anchor world records.

Nevertheless, these facts do not change the final schedules.

Mean scheduling computation:

| Method | Mean computation |
|---|---:|
| B3 | 0.22 ms |
| B6R | 0.29 ms |
| B7 | 15.30 ms |
| B6R-T | 15.86 ms |
| B8 | 20.36 ms |

B8's recorded computation p95 is approximately 108.6 ms, with a maximum around 156 ms.

The full B8 implementation incurs additional computation without demonstrating better modeled decisions than the generic optimizer on this population.

### 9.6 Operating-point limitation

The binding deadlines are anchored using the same exact search machinery that the online B8 optimizer invokes.

This is acceptable for controlled reference-based evaluation, but the result does not establish physical scheduling robustness or superiority to an independent optimizer.

Retain reference-anchored conditions and add a predeclared deadline sensitivity analysis.

---

# PART D — FINAL METHODOLOGICAL DECISION

## 10. Retain Verified Commit-Late BICAS-VL

Continue using method identifier B8.

Do not create B9 or redesign the entire architecture.

The final B8 architecture should contain:

1. Observable residual-state construction.
2. Hardware-specific contextual duration lookup.
3. Verified non-speculative waiting.
4. Bounded verified conditional-policy optimization.
5. Optional certified structural guidance.
6. Independent witness verification.
7. Reservation without premature expenditure.
8. Verified commitment dates.
9. Observation-triggered cancellation.
10. Timer-triggered commitment.
11. Runtime witness validity monitoring.
12. Verified recovery or protected fallback.

The principal practical hypothesis is now:

A verified commit-late policy can exploit early information availability to avoid unnecessary irreversible acquisitions while maintaining a feasible continuation under its declared model.

This hypothesis must be evaluated against a matched early-commit control.

The distinctive mathematical mechanism must also be evaluated through a separate computational study.

Do not require the structural mechanism to improve an already exact objective value on small problems.

It may instead improve:

- Time to a verified feasible solution.
- Search-state efficiency.
- Infeasibility detection.
- Optimality proof rates.
- Bounded solution quality.
- Certificate generation.

---

## 11. Final objective and mathematical semantics

Maintain pathwise hard-budget feasibility as a constraint.

For feasible supported instances, the intended optimization hierarchy is:

1. Meet required evidence obligations and worldwise deadlines.
2. Minimize expected irreversible expenditure.
3. Minimize expected completion time.
4. Prefer later unnecessary-risk commitments among otherwise appropriate verified candidates.

The last preference is a verified refinement, not automatically a globally optimized objective.

Let integer world weights be \(m_w\), total weight be \(W\), integer charges be \(C_w\), completion time be \(T_w\), and declared deadline be \(D\).

For a discrete supported model, the existing scalar penalty encoding can represent expected-expenditure priority over expected completion when:

- Charges use the declared integer cost units.
- World weights use the declared integer mass representation.
- All candidate feasible policies satisfy the same worldwise deadline.
- The penalty exceeds the largest possible lower-priority completion difference after accounting for the minimum nonzero expenditure increment.

Audit the existing penalty:

\[
\lambda=(D+1)W.
\]

Check the actual units, discretization and normalization used by both the online and reference implementations.

Assert the assumptions rather than silently relying on them.

Where they fail, either use a correctly justified exact representation or return `UNSUPPORTED_MODEL`.

Do not round arbitrary fractional values merely to satisfy assertions.

Separate the following status fields:

- Feasibility verified.
- Charge optimality proved.
- Completion optimality proved.
- Delay refinement verified.
- Global delay optimality proved, if genuinely available.

A successful waiting gate may establish pathwise minimum expenditure when all mandatory evidence obligations are fixed and only those actions are acquired.

It does not automatically establish globally minimum completion time among all charge-minimal policies.

An OPTIMAL search status establishes optimality only for the actual objective and policy class searched.

---

# PART E — P0 CORRECTNESS IMPLEMENTATION

## 12. T1 — Deterministic world-complete policy evaluation

This is the first release-blocking correction.

### Confirmed defect

In:

`plan-dcee60dc28fd`

Investigation:

`grounding_counting-14-conditional_branch-contended`

Under B8-NoWait:

- Both worlds launch probe p at time 0.
- Probe p becomes observable at approximately 1.574 seconds.
- In the found world, speculative action za is not launched.
- In the not-found world, za launches at approximately 1.251 seconds.

The two executions differ before distinguishing information becomes available.

One search reports OPTIMAL after approximately 43.9 ms; the other reports LIMIT after approximately 87.1 ms.

The likely cause is the wall-clock-limited optimizer being invoked independently in each world.

This is a deterministic policy consistency defect, not established hidden-world leakage.

### Required implementation

Inspect:

- `commit_late.py`
- `world_complete.py`
- `timed_reference.py`
- `capacity_joint_reference.py`
- Replay initialization and decision-state representation.

Implement deterministic policy construction.

For modeled evaluation:

- Remove wall-clock stopping from the policy-defining search.
- Use reproducible work/state limits.
- Default state budget: 4,000, subject to existing supported interfaces.
- Use stable ordering and deterministic tie-breaking.
- Initialize a common policy once for the same plan, condition and method.
- Share it across compatible worlds.
- If residual replanning occurs, reuse a common decision for the same complete observable state.
- Measure computation time separately from the modeled decision identity.

Do not merely increase the existing 80 ms time limit.

Implement a complete nonanticipativity audit.

Compare decisions across all worlds at every relevant event epoch, including:

- Dispatch decisions.
- Reservation-dependent decisions.
- Timer commitments.
- Information availability.
- Resource state.
- Observable completion and survival information where the model supports it.

The audit must recognize legitimate differences in observable histories, rather than requiring identical execution after worlds become distinguishable.

### Mandatory tests

- Repeat initialization at least 50 times and obtain identical policy identities.
- Artificially slow the computation clock without changing deterministic decisions.
- Vary world traversal order without changing the policy.
- Reproduce and correct the specific affected investigation.
- Validate every modeled arm.
- Include a deliberately forged anticipative trace and confirm rejection.
- Fail robust deterministic reporting on any nonanticipativity violation.

Required acceptance:

**100% valid cross-world prefix consistency on all supported deterministic evaluation records.**

---

## 13. T2 — Fail-safe execution, reservation and budget accounting

Inspect the two existing `AssertionError` paths in B8 `decide()`.

Replace production crashes with explicit scientific and operational dispositions.

For unexpected budget or reservation inconsistencies:

1. Invalidate the current witness.
2. Record the reason and observable state.
3. Reconcile committed expenditure and running obligations.
4. Attempt a permitted verified recovery.
5. Otherwise use protected fallback only if its dispatch remains within the hard budget.
6. If no safe action exists, terminate with an explicit unresolved or infeasible disposition.

Do not blindly fall back to B6R if doing so could violate the remaining budget.

Preserve:

- Irreversible expenditure.
- Reservations.
- Already purchased actions.
- Running operations.
- Required artifacts.
- Conditioned remaining support.
- Retry charges under the existing acquisition accounting contract.

Handle:

- Backend failures.
- Successful negative observations.
- Missing artifacts.
- Refused dispatch.
- Unsupported outcomes.
- Empty support.
- Timeouts.
- Duplicate requests.
- Failed required actions.
- Partial completion.

A successful empty grounding or OCR result must be treated according to the declared observation semantics, not automatically as an infrastructure failure.

Do not allow failed obligations to disappear from the evidence requirement.

Mandatory tests:

- Forced budget inconsistency.
- Cancellation after a negative observation.
- Empty support.
- Failed mandatory action.
- Retry accounting.
- Resource reservation with running actions.
- Unsafe fallback refusal.
- No duplicate scientific charge.

Required acceptance:

- Zero recorded budget violations.
- No unhandled production assertion.
- Every failure classified explicitly.
- Historical B7 behavior unchanged.

---

## 14. T3 — Initial and residual witness summaries

The existing cancellation implementation can update the start table and paid set while retaining stale objective summaries.

Separate:

- Original witness.
- Original predicted expenditure.
- Original predicted completion.
- Current conditioned witness.
- Current remaining reservation.
- Current expected residual expenditure.
- Already committed expenditure.
- Current expected completion.
- Cancelled insurance commitments.
- Actual execution outcome.

After each accepted cancellation or residual policy modification, independently verify the complete affected table and update the corresponding summary.

Use conditioned probabilities consistently.

Do not overwrite original planning receipts.

Add regression tests that compare each updated summary with a fresh independent verification.

---

## 15. T4 — Exact objective validation and bounded incumbents

Inspect the online and reference objective implementations.

Add assertions and tests for:

- Cost units.
- World mass representation.
- Integer encoding requirements.
- Equality of total world mass between components.
- Time quantization.
- Budget constraints.
- Deadline constraints.
- Objective normalization.
- Lexicographic ordering.

Where a bounded optimizer returns LIMIT but exposes a feasible incumbent:

- Independently verify the incumbent.
- Compare it with other verified candidates.
- Retain it when appropriate.
- Do not label it OPTIMAL.

Where no verified feasible incumbent exists:

- Distinguish proven infeasibility from unknown feasibility.

Required statuses include equivalents of:

- `OPTIMAL`
- `VERIFIED_FEASIBLE`
- `LIMIT_WITH_INCUMBENT`
- `FEASIBILITY_UNKNOWN`
- `PROVEN_INFEASIBLE`
- `UNSUPPORTED_MODEL`
- `INVALID_WITNESS`

Do not collapse LIMIT into UNSAT.

Add small exhaustive objective tests and fractional-weight refusal or correctly supported normalization tests.

---

# PART F — P0 COMPARATORS AND CAUSAL ATTRIBUTION

## 16. T5 — Preserve strong baseline definitions

The primary physical comparison must contain six arms.

| Method | Definition |
|---|---|
| B3 | Existing ready-action parallelism |
| B6R | Existing protected greedy scheduler |
| B7 | Frozen historical BICAS-VL |
| VTO | Existing B6R-T, verified timed optimizer without structural guidance |
| B8 | Final Verified Commit-Late BICAS-VL |
| B8-EarlyCommit | Matched early-commitment control |

VTO is the generic verified timed optimizer and structural ablation.

Do not weaken its optimization, verification, waiting, timing or reservation machinery.

Preserve the historical B6R-T alias in existing result readers.

Rename the misleading `B8-NoTimer` label to:

`B8-NoDelayRefine`

Preserve backward compatibility.

The existing ablation disables additional delay refinement, not timer functionality.

Retain:

- B8-LevelB.
- B8-NoWait.
- B8-NoDelayRefine.

Use them for modeled and supplementary mechanism studies.

---

## 17. Implement B8-EarlyCommit correctly

This is a mandatory new comparator.

### Purpose

Isolate the physical effect of delayed irreversible commitment.

The comparator should not be another weaker greedy policy.

B8 and B8-EarlyCommit must share, as far as the matched experiment permits:

- Initial conditional model.
- Duration information.
- Budget.
- Deadline.
- Resource capacities.
- Candidate construction.
- Verification.
- Common initial acquisition obligations.
- Initial verified policy skeleton.
- Retry and failure semantics.
- Observation interpretation.
- Cancellation logic for observations already available.

The intended difference is the timing of designated insurance commitments.

B8 preserves verified later commitments.

EarlyCommit moves those commitments to earlier jointly verified dates.

Do not independently rerun unrelated search procedures that produce different policy skeletons and then attribute every difference to timing.

### Required implementation

Construct a common verified witness.

Produce:

- A verified late-commit variant.
- A verified early-commit variant.

Every accepted timing modification must preserve:

- Nonanticipativity.
- Precedence.
- Resource feasibility.
- Hard-budget feasibility.
- Required evidence.
- Deadline feasibility.
- Appropriate matched acquisition semantics.

Do not assume independently feasible individual shifts remain jointly feasible.

Verify the complete modified table.

Do not use general bisection over start dates without establishing the required monotonicity.

If a matched early shift is unavailable, record:

- No feasible timing contrast.
- Unchanged matched control.
- The reason why.

Keep these cases in the declared evaluation population.

Do not selectively remove them.

### Mathematical interpretation

For an unnecessary acquisition a, define:

- \(t_E(a)\): early commitment date.
- \(t_L(a)\): late commitment date.
- \(R_a\): time at which sufficient information establishes that a is unnecessary.
- \(c_a\): acquisition cost.

Under a common verified policy skeleton, common observation timing, matched outcomes and appropriate event ordering, the relevant saving event is:

\[
t_E(a)<R_a\leq t_L(a).
\]

The matched expected savings expression is:

\[
\mathbb E[C_E-C_L]
=
\sum_a c_a
\Pr(a\text{ unnecessary},t_E(a)<R_a\leq t_L(a)).
\]

This expression is only justified under the stated matched assumptions.

In physical execution, earlier acquisition can change shared-resource contention and observation timing.

Therefore, do not claim unconditional pathwise physical dominance.

Treat the physical saving as a testable hypothesis.

### Required tests

- Observation resolves before both commitment dates.
- Observation resolves between the two dates.
- Observation resolves after both dates.
- Acquisition is genuinely required.
- Acquisition is unnecessary.
- Simultaneous observation and timer event.
- Multiple jointly interacting commitments.
- Shared-resource shift conflict.
- No feasible early shift.
- Budget and reservation preservation.

On the 96 historical development plans, verify whether modeled charges remain equal between matched variants.

Do not alter the population or algorithm to force equality if the matching assumptions fail.

Instead, diagnose the difference and mark the affected comparison accurately.

Before physical confirmation, require a valid comparator construction and a complete attribution receipt.

---

# PART G — P0 DURATION ESTIMATION AND PHYSICAL TIMING

## 18. T6 — Integrate the duration estimator into production scheduling

The existing contextual estimator is evaluated separately and is not fully connected to B8 decisions.

The current calibration used PI L40S measurements.

The physical confirmation is intended for TIGRIS GH200.

Do not apply PI timing estimates directly to TIGRIS as though the platforms were equivalent.

### Historical calibration findings

| Metric | Tool-only comparator | Contextual estimator |
|---|---:|---:|
| Held-out interval coverage | 78.1% | 82.8% |
| Median absolute percentage error | 8.35% | 5.53% |
| Mean absolute error | 1.533s | 1.365s |

Grounding is the largest reported source of error.

| Tool | MAE | Coverage |
|---|---:|---:|
| Grounding | 5.666s | 71.4% |
| OCR | 0.159s | 78.6% |
| Depth | 0.055s | 92.9% |
| Camera trajectory | 0.562s | 75.0% |
| Zoom | 0.040s | 92.9% |

Grounding accounts for approximately 91% of the aggregate reported absolute error.

Its reported p90 absolute error is around 36 seconds.

These numbers were verified from aggregate calibration records, not independently refitted from raw predictions.

### Required data collection

Locate the original 2,395 historical TIGRIS fixed-plan timing entries.

Extract relevant records from:

- E02L.
- E01F.
- E03L.
- E04L.
- E08L.
- Relevant E0 profiles.
- Additional explicitly authorized development calibration calls.

Check provenance, duplicates, reuse, hardware identity and timing semantics.

Do not treat reused timing records as independent measurements.

Do not discard slow calls, scientific failures or unfavorable observations.

Document missing or censored timings.

### Contextual features

Investigate supported features such as:

- Tool capability.
- Original image versus crop.
- Pixel dimensions.
- Megapixel range.
- Dataset.
- Grounding request characteristics.
- Number of images.
- Cache state.
- Warmup state.
- Tool concurrency.
- Resource contention.
- Backend queueing.

Do not include features that become known only after dispatch or depend on hidden outcomes.

Use a defensible hierarchical backoff for sparse contexts.

### Split discipline

Group related observations by:

- Original question.
- Original image.
- Investigation.
- Related source identity.

Prevent grouped identities from crossing fitting and held-out partitions.

All calibration and pilot identities must be excluded from independent confirmation.

### Required profile

Produce a serialized, versioned and fingerprinted duration profile containing:

- Nominal estimates, initially p50.
- Conservative empirical estimates, initially p90.
- Contextual backoff.
- Sample counts.
- Supported contexts.
- Unsupported-context handling.
- Elapsed-conditioned residual duration estimates where supported.
- Hardware fingerprint.
- Deployment topology.
- Tool and model revision identities.
- Training population hash.
- Calibration code and configuration hash.

Integrate the profile into:

- The actual B8 witness construction.
- VTO.
- B8-EarlyCommit.
- Other appropriate baseline estimates.
- Constrained reference construction.
- Operating-point generation.
- Modeled replay.
- Production manifests.

All arms must have access to equivalent duration information.

Where timed methods use a conservative witness vector and historical baselines use nominal estimates, record the distinction and include a common-duration sensitivity comparison so the effect is not misattributed.

### Required evaluation

Report:

- Tool-only comparison.
- Contextual estimator.
- Per-tool prediction error.
- Bias.
- Interval coverage.
- Interval width.
- Grouped sample counts.
- Plan-level prospective prediction.
- Plan-level envelope coverage.
- Grounding long-tail analysis.
- Hardware-specific results.

Export individual held-out predictions.

Empirical p90 estimates are not mathematical upper bounds.

Do not describe them as guaranteed duration limits.

---

## 19. T7 — Correct the physical timing contract

The current implementation establishes a witness time origin before scheduling computation completes.

Actual dispatch happens later.

The existing default commitment margin is zero.

This can invalidate tight witnesses before their first action is launched.

### Required timing semantics

Define and record:

1. Investigation clock origin.
2. Scheduling computation start.
3. Scheduling computation finish.
4. Witness verification finish.
5. Reservation creation.
6. Actual irreversible credit commitment.
7. Physical submission.
8. Backend execution start, where observable.
9. Backend response.
10. Required artifact readiness.
11. Observation availability to the scheduler.
12. Evidence adoption.
13. Resource release.
14. Scheduled timer date.
15. Actual timer wake-up.
16. Actual dispatch.
17. Evidence-ready completion.
18. Final answer-ready completion.

Use consistent monotonic clocks within a run.

Separate evidence-ready deadline from final VLM answer latency.

Do not reset the scientific deadline clock after optimization, verification or service delay.

### Compute allowance and timing margin

Before constructing a witness, account for:

- Already elapsed time.
- Declared computation allowance.
- Dispatch coordination.
- Timer lateness.
- Artifact preparation.
- Observation adoption.

Measure the relevant delay distributions on development runs.

Choose and freeze a justified timing margin.

A pilot-calibrated high quantile may be useful, but it is not a physical guarantee.

After policy construction, re-verify the table against actual elapsed time and the remaining deadline.

Include already running operations and their residual occupancy.

If the table is no longer feasible, record:

`COMPUTE_DELAY_INVALIDATED`

or a more precise supported disposition.

Do not silently continue with an invalid witness.

### Early completions

The existing TIMED emulation may intentionally hold early results until their protected availability dates.

This can preserve model-relative safety but introduce latency.

Measure:

- Backend completion.
- Physical artifact readiness.
- Virtual protected availability.
- Actual observation release.
- Delay caused by protected hold-back.

Do not conceal this delay.

Verified left-shifting of the residual policy is an optional improvement, not a prerequisite for the initial physical pilot.

### Required tests

- Artificially slow optimizer.
- Initial dispatch delayed beyond a tight witness.
- Early backend completion.
- Late artifact readiness.
- Late timer.
- Overlapping running actions.
- Duration-envelope violation.
- Unexpected observation.
- Verified residual recovery.
- Budget-preserving fallback.

The following theorem limitation must be maintained:

Duration-relaxation emulation applies only under the declared TIMED contract and its appropriate assumptions. It does not automatically transfer to a local-completion-only event contract.

---

# PART H — P0 EXACT REFERENCES AND OPERATING POINTS

## 20. T8 — Complete joint budget/deadline reference evaluation

Inspect and extend:

- `timed_reference.py`
- Existing exact conditional references.
- `capacity_joint_reference.py`
- Operating-point generation.
- Development experiment scripts.

For every supported investigation, compute or attempt:

1. Exact TIMED constrained robust makespan.
2. Exact non-speculative waiting reference.
3. Exact TIMED minimum expected expenditure at the paired deadline and budget.
4. Exact event-driven constrained reference.
5. Reference witness verification.
6. Unsupported or limited-search disposition.

Use the same conditional model, costs, durations and capacity assumptions.

Do not use different quantization or hidden rounding across methods.

Where practical, independently validate the reference using exhaustive small-instance enumeration or existing SMT/CP machinery.

Record when online and reference evaluations share solver code.

Do not describe them as fully independent implementations when they are not.

## 21. Operating-point construction

For a fixed budget \(B\), let:

- \(D_{\mathrm{opt}}(B)\) be the verified optimum makespan.
- \(D_{\mathrm{wait}}(B)\) be the verified waiting reference.

For supported finite distinct anchors, define:

\[
D_\alpha(B)=D_{\mathrm{opt}}(B)+
\alpha\big(D_{\mathrm{wait}}(B)-D_{\mathrm{opt}}(B)\big).
\]

Use consistent time quantization and independently re-verify the resulting operating point.

The primary proposed conditions are:

### OP1 — Tight budget, moderate deadline

- Existing justified tight-budget construction.
- \(\alpha=1/2\).

### OP2 — Moderate budget, tight deadline

- Existing justified moderate-budget construction.
- \(\alpha=1/4\).

An alternative \(\alpha=1/8\) may be predeclared for a single development-only regime adjustment if the pilot shows insufficient timing pressure.

Do not make baseline failure a requirement.

Do not tighten the deadline repeatedly until B3 or another comparator loses.

Use a separate reference-based sensitivity grid to evaluate the dependence on operating-point construction.

Possible additional controls:

- Slack deadline.
- Coincident anchors.
- Tight jointly feasible deadline.
- Proven infeasible condition.
- Moderate and relaxed budget conditions.

Check each operating point under both nominal and conservative duration vectors.

A p50-feasible operating point may be infeasible under p90.

Keep these distinctions visible.

Do not force jointly infeasible cases into the ordinary feasible-population estimand.

Predeclare separate categories for:

- `JOINTLY_FEASIBLE`
- `NO_IMPROVEMENT_CONTROL`
- `INFEASIBLE_CONTROL`
- `REFERENCE_LIMIT`
- `UNSUPPORTED_MODEL`

Every claimed jointly feasible operating point must carry a verified witness.

---

# PART I — INDEPENDENT POPULATION AND EXPERIMENTAL DESIGN

## 22. T9 — Construct a genuinely independent population

Inspect:

- `confirmation.py`
- `b8_population.py`
- Existing dataset inventories.
- Historical campaign manifests.
- Development and calibration records.

Construct a complete exclusion ledger covering:

- Historical main experiments.
- Historical supplementary experiments.
- PI pilots.
- TIGRIS pilots.
- E0 calibration.
- B8 development.
- Duration fitting and validation.
- Previously examined questions and images.
- Other accessed populations that could influence the new methodology.

Use:

- Dataset identity.
- Question ID.
- Investigation ID.
- Full content hash.
- Original-image SHA-256.
- Related-source identity where available.

If complete historical coverage cannot be established, report the limitation.

Do not claim independence merely because a new run ID is used.

### Required benchmark diversity

Use the existing eight benchmark datasets:

| Investigation family | Datasets |
|---|---|
| Grounding/counting | CountQA, FSC147 |
| Inspection/OCR | V*Bench, FREAK-MCQ |
| Spatial/depth | SparBench-Tiny, ERQA |
| Multi-image reasoning | MMSI-Bench, MindCubeBench |

Primary confirmation target:

| Family | Investigations |
|---|---:|
| Grounding/counting | 16 |
| Inspection/OCR | 16 |
| Spatial/depth | 16 |
| Multi-image | 16 |
| Total | 64 |

Target eight investigations per dataset.

Preserve diverse conditional structures where supported.

Select questions through a deterministic predeclared sampling rule, such as stable hashing with a declared seed and structural quotas.

Do not inspect method-specific confirmation outcomes to decide whether a question should be included.

Keep controls and unsupported cases under their declared classifications.

If a dataset cannot satisfy the independent quota, use a predeclared replacement rule or report the shortfall.

### Two-stage freeze

First freeze:

- Eligibility rules.
- Exclusion ledger.
- Independent identity population.
- Plan-generation rules.

After development-only calibration and pilot corrections, but before confirmatory execution, freeze:

- Final code revision.
- Exact generated plans.
- Duration profile.
- Operating-point rule.
- Method configurations.
- Timing margins.
- Statistical endpoints.
- Missing-data and failure handling.
- Final configuration population.
- Execution-order rule.
- Predicted cancellation opportunities.

Do not use confirmatory outcomes to revise the freeze.

---

# PART J — FINAL EXPERIMENT REGISTRY

## 23. T10 — Implement a complete B8 production registry

The current full launchers still primarily describe the historical B7 protocol.

Create a versioned B8 registry using the existing experiment architecture.

Reuse existing experiment identifiers where their semantics remain unchanged.

For changed protocols, provide explicit versioning and a mapping to the historical modules.

Do not overwrite historical B7 results.

Provide four clearly identified execution modes:

1. Development.
2. Physical pilot.
3. Core main confirmation.
4. Essential and complete supplementary expansion.

The registry must produce an exact dry-run inventory with:

- Experiments.
- Benchmark identities.
- Methods.
- Operating points.
- Modeled worlds.
- Physical configuration count.
- CPU tasks.
- GPU tasks.
- Reference tasks.
- Expected reuse, if permitted.
- Dependency ordering.
- Requested replicas.
- Output locations.

Do not describe approximate design counts as exact executable counts.

---

## 24. Main experiment M01 — Corrected modeled development

Re-run all 96 historical development investigations under the corrected deterministic evaluation protocol.

Minimum arms:

- B3.
- B6R.
- B7.
- VTO.
- B8.
- B8-EarlyCommit.
- B8-NoDelayRefine.
- B8-NoWait.

Retain B8-LevelB as an additional mechanism arm.

Include:

- Original nominal operating points for historical reproduction.
- TIGRIS-calibrated nominal conditions.
- Conservative conditions.
- Slack and coincident-anchor controls.
- Joint budget/deadline sensitivity.
- Exact TIMED and event references.

Report original versus corrected results separately.

Primary measurements:

- Robust world-complete evidence success.
- Deadline success.
- Pathwise budget compliance.
- Expected expenditure.
- Expected unnecessary expenditure.
- Worst-case completion.
- Expected completion.
- Scheduler computation.
- Reference gap.
- Nonanticipativity audit.
- Verified policy dispositions.

The original 96/96 value is not an acceptance requirement.

A corrected lower value must be retained and explained.

---

## 25. Main experiment M02 — Physical duration calibration

Produce the hardware-specific calibration and validation described in Section 18.

This experiment must be completed before independent physical confirmation.

Its principal purpose is to establish whether the declared contextual duration model is useful for prospective scheduling.

Produce:

- Per-tool prediction tables.
- Individual held-out records.
- Grounding-tail analysis.
- Nominal and conservative profiles.
- Plan-level joint coverage.
- Fingerprinted model artifacts.
- Explicit uncertainty and backoff records.

Use historical TIGRIS measurements where valid to minimize new GPU work.

---

## 26. Main experiment M03 — Physical development pilot

Run eight independent-of-confirmation development investigations.

Target coverage:

- Two investigations per family.
- Representative tool types.
- Multiple guarded structures.
- Resource and timing interactions.

Physical arms:

- B3.
- B6R.
- B7.
- VTO.
- B8.
- B8-EarlyCommit.

Two operating points.

Target:

\[
8\times6\times2=96
\]

physical configurations.

Do not reuse these pilot outcomes as independent confirmation.

### Required pilot measurements

- Evidence success.
- Physical deadline success.
- Native answer correctness.
- Committed expenditure.
- Unnecessary expenditure.
- Reservations.
- Cancelled insurance.
- Actual commitment timing.
- Witness validity.
- Fallback and recovery.
- Dispatch delay.
- Timer lateness.
- Artifact readiness.
- Observation adoption.
- Resource occupancy.
- Full configuration wall time.
- Service initialization.
- GPU memory.
- Service health.
- Throughput.

### Pilot acceptance gate

Require:

1. Zero unhandled crashes.
2. Zero hard-budget violations.
3. Complete required timing instrumentation.
4. Valid plan and policy identities.
5. Strict audit success.
6. No invalid witness executed as though verified.
7. Evidence that the full native service stack works.
8. Acceptable physical witness validity.

Use at most 20% B8 witness invalidation as the initial diagnostic readiness target proposed by the reviewer.

Report the actual uncertainty of this estimate on the small pilot population.

If invalidation is excessive, diagnose the reason and make a bounded development-only correction.

Do not tune by deleting unfavorable pilot observations.

### Scheduling-tension check

Record whether OP2 produces real timing pressure.

The reviewer's suggestion that B3 misses at least two of eight pilot deadlines is a diagnostic, not a mandatory success criterion.

Do not count tool failures as deadline pressure.

If the regime remains too slack, the single predeclared alternative operating-point rule may be evaluated.

Retain both pilot regimes and their results.

---

## 27. Main experiment M04 — Independent physical confirmation

After passing the CPU and physical gates and receiving production authorization, execute the frozen 64-plan independent population.

Physical arms:

1. B3.
2. B6R.
3. B7.
4. VTO.
5. B8.
6. B8-EarlyCommit.

Operating points:

- OP1.
- OP2.

Target:

\[
64\times6\times2=768
\]

physical configurations.

Run all six methods for a given investigation on the same qualified replica.

Counterbalance method order with a frozen Latin-square or other balanced deterministic design.

Counterbalance operating-point order where practical.

Control cache and warmup semantics consistently.

Do not reuse one method's physical result to claim another method's timing.

Preserve the original native model and tool-scoring procedures.

### Required measurements

For each configuration, record:

- Question and plan identity.
- Hardware and worker identity.
- Method.
- Operating point.
- Realized observations.
- Declared model support.
- Evidence completeness.
- Deadline compliance.
- Budget compliance.
- Native answer.
- Native score.
- Total credits.
- Unnecessary credits.
- Reservations.
- Cancelled acquisitions.
- Tool calls.
- Failed calls.
- Retry costs.
- Witness status.
- Solver status.
- Computation overhead.
- Evidence-ready latency.
- Answer-ready latency.
- Timing-envelope violations.
- Infrastructure attempts.
- Scientific disposition.

The complete matched population must be merged and audited.

No post-hoc exclusion of unfavorable scientific results.

---

## 28. Main experiment M05 — Independent modeled companion

Evaluate the same frozen 64 independent investigations under the deterministic model.

Use:

- Nominal TIGRIS duration vector.
- Conservative TIGRIS duration vector.

Run the same six primary arms under both operating points.

Target:

\[
64\times6\times2\times2=1536
\]

plan/method/condition configurations before world expansion.

Include exact TIMED and event-driven references.

Keep modeled and physical results in separate tables.

Do not insert measured physical durations into the prospective model and call the resulting replay a prospective prediction.

Measured-duration retrospective replay is a separate analysis.

---

## 29. Main experiment M06 — Commit-late mechanism attribution

This is one of the most important new scientific experiments.

Compare B8 against its matched EarlyCommit control.

For each investigation, report:

- Whether a valid early-versus-late timing contrast exists.
- Number of planned insurance commitments.
- Number of actual early observation opportunities.
- Number of unnecessary acquisitions cancelled.
- Predicted acquisition saving.
- Actual acquisition saving.
- Any extra acquisitions caused by runtime effects.
- Differences in evidence success.
- Differences in deadline success.
- Differences in latency.
- Resource-interference changes.

Before confirmation, estimate the likely savings and discordant-plan count using development duration distributions.

Freeze the prediction and uncertainty.

Where appropriate, estimate the event:

\[
t_E(a)<R_a\leq t_L(a)
\]

for unnecessary acquisitions.

The physical experiment must test the prediction, not retrospectively construct it from confirmation outcomes.

If few meaningful cancellation opportunities are predicted, record that the comparison may be underpowered.

Do not select only investigations predicted to favor B8.

---

# PART K — P1 DISTINCTIVE STRUCTURAL COMPUTATIONAL STUDY

## 30. T13 — Certificate-guided search

The reviewer and research assistant agree that structural guidance should be investigated, but should not block the primary physical campaign.

Implement it as a separate CPU study, in parallel with GPU preparation where possible.

Reuse the existing search machinery.

Do not develop a new general-purpose optimizer.

### Motivation

The present implementation mostly applies structural deductions after generic optimization.

On small development instances, the generic optimizer frequently already reaches the optimum.

This explains the identical B8, Level B and VTO decisions.

Investigate structural facts before and during search.

### Supported hints

Inspect the existing interfaces for:

- `require`
- `forbid`
- `deadlines`
- `caps`
- Search-state limits.

Potential sound guidance includes:

- Cross-world forced acquisitions.
- Necessary latest-start caps.
- Certified necessary-presence facts.
- Capacity-conditioned information separation.
- Remaining-budget deductions.
- Root infeasibility certificates.
- Proven lower bounds.
- Capacity-free exact shortcuts where applicable.

Ordinary mandatory action presence may already be enforced by the generic optimizer.

Do not count redundant constraints as a distinctive improvement merely because they are supplied twice.

When safe pruning is unavailable, use the fact for heuristic prioritization without claiming pruning soundness.

### Mathematical requirements

Every pruning fact must have:

- Identified theorem or proof justification.
- Model assumptions.
- Dispatch contract.
- Duration assumptions.
- Resource assumptions.
- Certificate or verification receipt where applicable.

Default to the exact searched model.

Transfer a fact across duration vectors only when its precise statement is covered by the proven relaxation lemma.

Do not assume every necessary fact transfers under arbitrary duration changes.

A necessary latest-start bound does not establish attainability.

A necessary acquisition does not establish immediate dispatch necessity.

Verifying that one unpruned optimum satisfies a new hint is a useful regression check, not sufficient proof of universal pruning soundness.

Add exhaustive small-instance checks.

### Comparator variants

1. VTO without structural guidance.
2. VTO with pre-search Level B guidance.
3. VTO with pre-search Level E guidance.
4. Existing B8 post-search refinement.

Hold constant:

- Input conditional models.
- Duration vectors.
- Budgets.
- Deadlines.
- Dispatch contract.
- Candidate rules.
- Generic search machinery.
- Independent verification.
- Starting incumbents.

### Computation budgets

Use predeclared state budgets:

- 250.
- 1,000.
- 4,000.

Also evaluate matched total computation budgets where feasible.

Total computation must include:

- Deduction generation.
- Certificate construction.
- Search.
- Candidate verification.
- Refinement.

Do not give the structural method uncounted preprocessing time.

### Populations

Use:

- Existing 96 development investigations.
- Relevant search-active modeled cases.
- Retained finite-capacity theoretical witnesses.
- Supported larger conditional models already present in the repository.

The population rule must be fixed before running the comparison.

Do not select only examples on which structural guidance performs well.

Keep theoretical witness experiments separate from benchmark-grounded application experiments.

### Measurements

Report:

- Verified feasible policy rate.
- Time to first verified feasible policy.
- Search states.
- Pruned states.
- Root infeasibility detections.
- OPTIMAL proof rate.
- Best verified objective.
- Reference gap.
- Final policy differences.
- Total computation.
- Deduction computation.
- Verification computation.
- Certificate usefulness.

### Interpretation

If structural guidance reduces states or computation without changing final objective, report a computational advantage.

If structural guidance improves bounded solution quality, report the supported algorithmic advantage.

If it improves neither, report the null result.

Do not keep modifying populations, budgets or search limits merely to produce a positive structural finding.

Do not allow this P1 experiment to delay the complete P0 physical campaign.

---

## 31. T14 — Optional verified residual recovery and left-shifting

Investigate this only if development evidence shows substantial potential benefit.

When an existing witness becomes invalid:

- Construct the current observable residual state.
- Preserve irreversible expenditure.
- Preserve actual running operations.
- Preserve required artifacts and residual support.
- Attempt a verified new continuation.
- Fall back safely if none is available.

On early action completion, attempt a verified left-shift of the remaining schedule.

The modified table must be verified as a whole.

Do not invalidate timer semantics or increase expenditure simply to reduce latency.

A recovery mechanism must not conceal the original witness invalidation.

Freeze the final choice before confirmation.

If this refinement is not validated in time, retain the protected existing recovery and report its limitation.

---

## 32. T15 — B8-Event comparison

Add an optional modeled comparator:

`B8-Event`

Use the same generic verified search pipeline under:

`LOCAL_COMPLETION_EVENT`

Disable timer-only decision epochs consistently.

Do not emulate timer decisions through arbitrary extra event injection.

Compare against the exact event-driven reference.

This comparator isolates policy-class effects from differences in greedy policy quality.

Where B8-Event and TIMED B8 tie, report the tie.

Where the TIMED policy class provides an advantage on retained theoretical instances, explain the supported mechanism.

---

# PART L — STATISTICAL ANALYSIS

## 33. Freeze the primary endpoints before confirmation

Use plan-level paired analysis.

Do not treat worlds, action calls, retries or cross-experiment reused results as independent sample units.

### E1 — B8 versus B6R under OP2

Primary hierarchical paired comparison.

Compare each plan using:

1. Joint valid evidence and deadline success, with hard-budget compliance.
2. Unnecessary irreversible expenditure.
3. Evidence-ready latency.

Define exact failure and tie handling before execution.

Report:

- Wins.
- Losses.
- Ties.
- Paired win probability or ratio.
- Confidence interval.
- Exact sign test.

### E2 — B8 versus B8-EarlyCommit

Primary mechanism comparison across both operating points.

Aggregate paired unnecessary-credit differences at the plan level.

Use a predeclared exact paired test.

Also report:

- Joint evidence/deadline success difference.
- Hierarchical success–cost outcomes.
- Mean total expenditure.
- Mean unnecessary expenditure.
- Cancellation opportunities.
- Actual cancellations.
- Timing contrast availability.

Lower expenditure caused by incomplete execution must not be interpreted as successful commit-late behavior.

If the development prediction indicates insufficient discordant cases, declare the endpoint potentially underpowered before confirmation.

The reviewer suggests eight predicted discordant plans as an initial diagnostic. Perform a proper sensitivity-based power calculation rather than treating this count as sufficient proof of power.

### E3 — B8 versus B7 under OP1

Use the same predeclared hierarchical paired outcome as E1.

### Multiplicity

Use Holm adjustment across the three declared primary tests.

Freeze:

- Test directions.
- Significance level.
- Tie handling.
- Confidence interval method.
- Multiplicity family.
- Failure treatment.
- Missing-data procedure.

Do not change endpoint definitions after observing confirmation results.

If E2 is declared descriptive or underpowered, apply the predeclared multiplicity handling rather than opportunistically changing the test family.

### Secondary analyses

Include:

- B8 versus VTO.
- B8 versus B3.
- Native answer correctness.
- Resource efficiency.
- Scheduler overhead.
- Fallback rates.
- Evidence-ready latency.
- Answer-ready latency.
- Per-family results.
- Per-dataset results.
- Modeled versus physical agreement.

Per-family analyses with only 16 plans should primarily be descriptive.

### Cost reporting

Always report unconditional expenditure with success and failure outcomes.

Conditional-on-joint-success cost may appear as an additional diagnostic, not as the sole primary cost metric.

Produce success–cost trade-off tables and figures.

---

# PART M — ESSENTIAL AND COMPLETE SUPPLEMENTARY CAMPAIGNS

## 34. Essential supplementary experiments

Prepare the following modules using the corrected B8 implementation.

| ID | Experiment | Purpose |
|---|---|---|
| S01 | Joint budget/deadline sensitivity | Demonstrate behavior across operating regimes |
| S02 | Exact reference and optimality gaps | Establish constrained model-relative quality |
| S03 | Waiting and delay ablations | Isolate verified waiting and timing refinement |
| S04 | Structural computational study | Measure distinctive mathematical guidance |
| S05 | Duration calibration details | Quantify prediction uncertainty and tail behavior |
| S06 | Prospective and retrospective replay fidelity | Explain modeled-to-physical differences |
| S07 | Runtime validity and fallback analysis | Establish operational limitations |
| S08 | Reproducibility and regression evidence | Preserve scientific and implementation validity |

Reuse already generated core evidence where the analysis legitimately permits it.

Do not duplicate physical inference simply to regenerate an analysis table.

Distinguish reused analysis evidence from independent physical repetitions.

## 35. Optional complete supplementary expansion

Implement runnable support for the following, in the declared execution priority order:

1. Three total timing repetitions on 16 frozen confirmation plans for B8, B6R and B3, accounting for existing repetitions where valid.
2. Additional replay-fidelity analysis.
3. B8-Event modeled evaluation.
4. Frozen agent-generated plan evaluation.
5. Resource-contention experiments.
6. Additional existing benchmark populations.
7. PI replication using a PI-specific calibrated profile.
8. SPORC replication if natively qualified and useful.

Preserve the original full supplementary campaign design as historical context.

Do not automatically rerun all historical modules if they do not answer a new research question.

The final complete registry should make additional scientifically relevant experiments executable without changing the frozen core methodology.

Natural-agent B8 integration is P2 unless it can be completed without risking the core campaign.

Do not claim natural-agent improvement from fixed-plan experiments alone.

---

# PART N — HPC DEPLOYMENT AND EXECUTION

## 36. Platform priorities

The implementation must remain compatible with:

1. PI cluster.
2. RIT TIGRIS.
3. RIT SPORC.

However, distinguish software compatibility from native scientific validation.

### Primary production platform: TIGRIS

Use TIGRIS as the default physical confirmation candidate.

The historical complete B7 service stack has already run on one GH200 per replica.

Reuse the validated:

- ARM64 environment.
- Existing recovery bundles.
- Model snapshots.
- Dataset assets.
- Native compiler configuration.
- rc-kit infrastructure.
- Existing service supervisor.
- Existing shared-cache architecture.

Do not repeat all earlier environment recovery work unless a specific compatibility change requires it.

### PI

Use PI for:

- CPU development.
- Mathematical solver experiments.
- Structural guidance studies.
- Reference generation.
- Population construction.
- Regression tests.
- Statistical analysis.
- Authorized optional GPU smoke.

Preserve the existing L40S model/tool split.

### SPORC

Maintain the x86-64 launcher and package-lock compatibility.

Prepare the SPORC fallback instructions.

Do not delay TIGRIS confirmation merely to establish a second physical platform.

SPORC requires its own native deployment checks and calibration before physical results can be considered valid.

Never claim untested platform readiness.

---

## 37. TIGRIS paths and existing infrastructure

Repository base:

`/shared/rc/defake/agentic_security/BITE-harness`

Existing environment:

`$HOME/venvs/BITE-harness-tigris`

Shared Hugging Face cache:

`/shared/rc/defake/agentic_security/.cache/huggingface`

Existing recovery bundles:

- `bite-tigris-recovery-46fa239`
- `bite-tigris-recovery-cu129-delta`

Existing account:

`defake`

Partition:

`tigris`

Previously used QOS:

`coll_golisano_college_of_computing_and_information_sciences`

Inspect the actual live account and environment configuration.

Preserve the known-compatible native compiler and CUDA stack.

Do not introduce new CUDA package changes without a demonstrated need.

Use a separate reviewed B8 checkout or another safe deployment arrangement so the historical frozen B7 checkout remains available.

Do not alter a checkout or environment while jobs are using it.

---

## 38. Efficient use of all safely available GPUs

The researcher prioritizes minimum total completion time.

Implement resource discovery and replica selection that use all useful, safely available and authorized GPUs when this improves the expected audited finish time.

### TIGRIS

One qualified GH200 allocation supports one complete colocated replica.

Support:

- One worker.
- Two workers.
- Three workers.
- Four workers.
- Larger positive worker counts if validated and permitted.

Preserve the existing arbitrary-positive-shard support.

Use independent one-GPU jobs rather than unnecessarily requiring one large synchronized allocation.

Each worker must have:

- Compatible native environment.
- Matching deployment fingerprint.
- Validated service stack.
- Compatible calibration.
- Appropriate cross-node E0 comparability receipt.

Keep all matched arms of an investigation on one worker.

Do not split a matched investigation across unrelated hardware platforms.

### PI

The historical complete deployment uses two GPUs per replica.

If four GPUs are available, use two complete validated replicas.

If three GPUs are available, do not assume three independent complete replicas can run.

Investigate a safe supported asymmetric allocation only if it can preserve the original model, memory, timing and scientific configuration.

Otherwise use the maximum validated number of complete replicas.

### SPORC

Use supported complete model/tool GPU splits.

Respect actual GPU types, memory and Slurm allocation.

Do not silently reduce:

- BF16 precision.
- Model revisions.
- Qwen context length.
- Image preprocessing.
- Tool semantics.
- Scientific settings.

### Worker selection

Estimate total campaign completion using:

- Queue waiting.
- Environment readiness.
- Service initialization.
- Calibration requirements.
- Pilot-measured accepted configurations per wall hour.
- Expected slowest shard.
- CPU task duration.
- Merge and audit duration.

Prefer the allocation that minimizes verified completion time, rather than the one with the largest nominal GPU count.

The reviewer's approximately 50-minute harness estimate for 768 runs is preliminary.

Measure end-to-end throughput from the actual pilot before producing a production estimate.

Do not confuse tool execution time with complete configuration wall time.

---

## 39. T11 — Fix the two historical TIGRIS production defects

### CPU-only protocol verification

The historical CPU stage failed because required service endpoint variables were absent during protocol verification.

Inspect the path through:

- `freeze.py`
- `agent_plans.py`
- `live_tools.py`
- `bootstrap.py`
- Distributed CPU dispatch.

Implement a correct offline schema/protocol verification path.

Prefer removing unnecessary live service construction from static verification where scientifically valid.

If explicit offline endpoint placeholders are used, ensure the CPU path cannot accidentally perform inference or connect to an unintended service.

Do not simply suppress all configuration errors.

Reproduce the original failure in a test.

### Distributed monitoring

The historical monitor failed because `campaign_progress.json` did not exist before merge.

Handle absent merged files correctly.

Use available per-worker dispatch and checkpoint state.

Distinguish:

- Pending.
- Initializing.
- Running.
- Completed.
- Failed.
- Missing.
- Unknown.
- Awaiting merge.

Do not falsely report a completed campaign when only workers have completed.

Provide monitoring commands that work from initial submission through strict audit.

---

## 40. Checkpoint, resume and strict merge

Reuse the existing checkpoint architecture.

Required behavior:

- Deterministic configuration identities.
- Durable per-worker records.
- Atomic or recoverable append.
- Safe interrupted-write handling.
- Registered Slurm job identities.
- Infrastructure retry accounting.
- Scientific result preservation.
- Idempotent resume.
- Duplicate detection.
- Missing-record detection.
- Wrong-shard detection.
- Hardware compatibility verification.

Resume only unfinished or explicitly retryable infrastructure-failed configurations.

Do not rerun a scientifically unfavorable completed outcome until it becomes favorable.

Predeclare retry limits and scientific/infrastructure classification.

Strict merge must reject:

- Missing required configurations.
- Duplicate scientific records.
- Wrong source revision.
- Wrong profile.
- Wrong population.
- Incompatible deployment.
- Incompatible operating-point rule.
- Wrong method configuration.
- Invalid scientific accounting.

A failed worker must not silently trigger model inference from the CPU merge stage.

---

# PART O — MANDATORY VALIDATION GATES

## 41. Gate G0 — Preservation and baseline integrity

Before implementation:

- Historical B7 source preserved.
- Historical campaign outputs preserved.
- Current B8 patch preserved.
- Existing reports and evidence archived.
- Actual source identity recorded.
- No unrelated project changes.

## 42. Gate G1 — CPU correctness

Before any physical pilot:

- Existing relevant regression tests pass.
- New mandatory tests pass.
- Full relevant B7 regression passes on the reconstructed 192-world comparison.
- Explain any reproduction differences against older archived traces.
- Deterministic policy identity established.
- Cross-world nonanticipativity checks pass on every supported record.
- Hard-budget accounting passes.
- Exact objective assumptions verified.
- EarlyCommit matching semantics verified.
- Reference witnesses verified.
- TIGRIS duration profile available.
- Individual calibration predictions exported.
- Historical CPU verification failure fixed.
- Registry dry run passes.
- Compact report generated.

Do not require an improvement in headline success rate as a correctness gate.

Report whatever the corrected development evaluation establishes.

## 43. Gate G2 — Native physical readiness

Run the authorized native B8 smoke and development pilot.

Require:

- Complete model/tool service startup.
- Correct GPU residency.
- Compatible native runtime.
- Valid timing instrumentation.
- No unhandled crashes.
- Zero hard-budget violations.
- Correct native evidence and answer scoring.
- Recorded compiler and hardware identity.
- Correct witness verification.
- Acceptable physical invalidation behavior.
- Explicit resource and deadline diagnostics.
- Strict pilot audit.

Test B3, B6R, B7, VTO, B8 and EarlyCommit where the smoke design supports them.

A successful native score of zero is still a valid scored outcome.

Do not treat answer correctness as an operational readiness requirement.

If the pilot shows a specific correctable defect, allow a bounded correction using development evidence.

Do not expand this into another unlimited tuning cycle.

## 44. Gate G3 — Confirmation release

Before confirmation:

- G1 and G2 passed.
- Final source revision reviewed.
- Publication approved.
- Independent exclusion ledger verified.
- Population frozen.
- Final duration profile frozen.
- Operating points frozen.
- All six methods frozen.
- Statistical endpoints frozen.
- Cancellation prediction frozen.
- Configuration inventory generated.
- Execution order frozen.
- Worker and hardware requirements verified.
- Core launcher dry run passes.
- Researcher explicitly authorizes production GPU execution.

Any later methodology correction must create a distinct version and preserve prior evidence.

## 45. Gate G4 — Final evidence release

After physical execution:

- All expected configurations accounted for.
- Scientific failures retained.
- Infrastructure failures identified.
- All worker records merged.
- Strict audit passes.
- All primary and secondary tables generated.
- Frozen statistical script executed.
- Main and supplementary claims audited.
- Compact evidence archive generated.
- Checksums verified.
- Reproduction commands available.

Do not mark the campaign complete before the merge and audit finish.

---

# PART P — REQUIRED TABLES AND REPORTING

## 46. Automatically generate publication-ready tables

Generate Markdown and CSV versions, machine-readable JSON, and LaTeX tables where practical.

Do not create only verbose text logs.

### Table 1 — Corrected modeled comparison

| Method | Plans | Robust success | Budget violations | Mean credits | Unnecessary credits | Completion | Scheduler time | Reference gap |

### Table 2 — Exact references

| Population | TIMED feasibility | Event feasibility | TIMED optimal charge | Event optimal charge | Objective difference | Unsupported/limited |

### Table 3 — Physical main results

| Method | Operating point | Evidence success | Joint deadline success | Accuracy | Mean credits | Unnecessary credits | Evidence latency | Answer latency |

### Table 4 — Paired statistical results

| Endpoint | Comparison | Wins | Losses | Ties | Effect estimate | 95% CI | Raw p-value | Holm-adjusted p-value |

### Table 5 — Commit-late mechanism

| Method | Matched opportunities | Early observations | Cancelled insurance | Unnecessary credits | Deadline success | Witness invalidation |

### Table 6 — Benchmark diversity

| Dataset | Family | Attempted plans | Supported plans | Completed configurations | Scientific failures | Physical outcomes |

### Table 7 — Structural computational contribution

| Variant | State budget | Feasible rate | OPTIMAL rate | Mean states | Total computation | Objective gap | Certificate count |

### Table 8 — Duration calibration

| Tool | Profile | Training groups | Held-out groups | MAE | Bias | Median percentage error | Coverage | Interval width |

### Table 9 — Physical witness validity

| Method | Initial valid witnesses | Compute-delay invalidations | Duration overruns | Artifact delays | Resource mismatches | Fallbacks |

### Table 10 — HPC execution

| Platform | Workers | GPUs | Queue time | Initialization | Execution time | Throughput | Memory | Audit status |

### Table 11 — Scientific claim status

| Claim | Evidence | Supported scope | Limitation | Final disposition |

### Table 12 — Complete campaign inventory

| Experiment | Expected configurations | Completed | Scientific failures | Infrastructure failures | Missing | Audit status |

Every reported number must trace to a raw record or verified retained artifact.

Include denominators, units and evidence labels.

Separate:

- Historical results.
- Development results.
- Corrected modeled results.
- Physical pilot.
- Independent confirmation.
- Optional replication.

---

# PART Q — IMPLEMENTATION PRIORITIES AND STOPPING RULE

## 47. P0 mandatory implementation sequence

Execute in the following order.

### Stage 1 — Preserve and inspect

- Read the final reviewer report.
- Read this implementation specification.
- Preserve existing source and evidence.
- Audit the actual code paths.
- Produce a concise implementation mapping.

### Stage 2 — Core correctness

- T1 deterministic evaluation.
- T2 safe failure and budget handling.
- T3 witness summaries.
- T4 objective validation.
- T5 comparator implementation.

### Stage 3 — Physical-model integration

- T6 TIGRIS duration calibration and integration.
- T7 physical timing semantics.
- Corrected modeled development.
- Gate G1.

### Stage 4 — Production experiment infrastructure

- T8 exact references and operating points.
- T9 population freezing.
- T10 final registry and analysis.
- T11 CPU verification and monitor corrections.
- Dry runs.

### Stage 5 — Native validation

- Authorized native smoke.
- Authorized 96-configuration physical pilot.
- Pilot analysis.
- Bounded development-only corrections if necessary.
- Gate G2.

### Stage 6 — Final release

- Freeze the final protocol.
- Prepare and review the publication.
- Obtain explicit production approval.
- Gate G3.
- Execute the independent 768-configuration physical campaign.
- Execute the modeled companion.
- Merge and strictly audit.

### Stage 7 — Final reporting

- Generate all primary tables.
- Generate essential supplementary tables.
- Run the frozen statistical analysis.
- Produce final scientific evidence.
- Provide manuscript-ready claims and limitations.

## 48. P1 work in parallel

Use available CPU resources for:

- Structural guidance study.
- Existing mathematical witnesses.
- Exact event-driven references.
- B8-Event.
- Certificate checks.
- Equal-compute comparisons.
- Optional residual recovery and left-shifting.
- Additional replay analysis.

Time-box this work so it does not delay the P0 physical campaign.

Do not delay physical readiness merely because structural guidance has not demonstrated a positive effect.

## 49. P2 defer if necessary

Do not prioritize:

- A new general-purpose optimizer.
- New model backbones.
- New model downloads.
- Richer natural-agent planning languages.
- A complete natural-agent redesign.
- New unrelated benchmark acquisition.
- Unnecessary HPC infrastructure rewrites.
- Elaborate monitoring dashboards.
- Unneeded multi-platform replication.

These are not required for the core paper contribution.

---

## 50. Deadline-aware execution plan

Use the following target milestones, adjusting based on measured readiness rather than promising guaranteed completion.

| Date | Target |
|---|---|
| December 10 | Preservation, deterministic evaluation, objective fixes, EarlyCommit |
| December 11 | TIGRIS calibration, physical timing, CPU validation, registry and pilot |
| December 12 | Final freeze and independent physical confirmation |
| December 13 | Final analysis, supplementary evidence, manuscript preparation |
| December 14 | Final proof, claims and reproducibility audit |
| December 15 | Submission deadline |

If Gate G2 has not passed by Saturday noon, evaluate the reduced-scope submission path.

If the independent confirmation cannot be completed and analyzed by Sunday noon, preserve the partial execution evidence and prioritize a scientifically honest paper.

Do not bypass readiness gates because the deadline is approaching.

### Reduced-scope alternative

The paper can retain:

- Existing supported mathematical theory.
- Corrected deterministic development evaluation.
- Exact TIMED and event references.
- Verified waiting and commitment analysis.
- Structural computational results if available.
- Historical B7 physical null results.
- Explicit B8 physical limitations.

Do not claim physical B8 superiority without completed valid evidence.

Do not conceal the absence of incremental structural benefit.

---

# PART R — MATHEMATICAL AND SCIENTIFIC CLAIM AUDIT

## 51. Claims permitted only within supported scope

The final implementation and research report should support carefully scoped claims about:

- Exact capacity-free characterization.
- Sound finite-capacity necessary conditions.
- Resource-conditioned information separation.
- Irreversible acquisition coupling.
- Verified conditional-policy construction.
- Supported model-relative budget and deadline feasibility.
- Correctly verified waiting policies.
- Reproducible modeled improvements over greedy schedulers.
- Physical outcomes actually demonstrated by confirmation.
- Computational structural-guidance improvements actually measured.

## 52. Claims not automatically permitted

Do not claim:

- General finite-capacity exactness.
- Unconditional physical deadline guarantees.
- Online global expenditure optimality.
- Global commit-late optimality from finite delay edits.
- Structural superiority when VTO matches B8.
- A modeled advantage from timers when event-driven exact optimization ties.
- Physical superiority from deterministic replay alone.
- Natural-agent improvement without natural-agent evidence.
- Guaranteed prediction intervals from empirical quantiles.
- Mathematical originality based only on the existence of an implementation.
- Statistical superiority from selected subsets.

If structural guidance produces no benefit, state that clearly.

If EarlyCommit and B8 perform identically physically, state that clearly.

If the proposed method loses on some metrics, retain those results.

## 53. Mathematical proof and prior-work handoff

Prepare a concise human-review package containing:

- NF.
- T1.
- C2.
- T3.4.
- Duration-relaxation lemma.
- Objective scalarization.
- Waiting-gate scope.
- Commit-late matched-policy proposition.
- Relevant counterexamples.
- Structural pruning soundness arguments.

Identify exactly what is machine-checked, independently reviewed and still awaiting human proof review.

The manuscript requires a precise full-text comparison with relevant conditional scheduling and endogenous information acquisition work, including Colvin and Maravelias.

Do not make a priority or first-of-its-kind claim without sufficient literature evidence.

The coding implementation must not invent an originality verdict.

---

# PART S — FINAL REQUIRED DELIVERABLES

## 54. Source and implementation deliverables

Provide:

1. Complete reviewed source diff.
2. Persistent isolated B8 checkout.
3. Exact changed-file inventory.
4. Implementation decisions.
5. Regression tests.
6. Mathematical verification tests.
7. Determinism and nonanticipativity tests.
8. EarlyCommit tests.
9. Physical timing tests.
10. Platform compatibility tests.
11. Updated execution registry.
12. Updated deployment documentation.

## 55. Required documentation

Create or update appropriate documents under:

`docs/icaps2027/b8/`

Suggested documents:

- `FINAL_IMPLEMENTATION_REPORT.md`
- `FINAL_METHODOLOGY.md`
- `MATHEMATICAL_SCOPE_AND_PROOFS.md`
- `NONANTICIPATIVITY_VALIDATION.md`
- `EARLY_COMMIT_CONTROL.md`
- `TIGRIS_DURATION_CALIBRATION.md`
- `PHYSICAL_TIMING_VALIDATION.md`
- `STRUCTURAL_GUIDANCE_STUDY.md`
- `FINAL_EXPERIMENTAL_PROTOCOL.md`
- `INDEPENDENT_POPULATION_FREEZE.md`
- `STATISTICAL_ANALYSIS_PLAN.md`
- `MAIN_RESULTS.md`
- `SUPPLEMENTARY_RESULTS.md`
- `FINAL_EXECUTION_GUIDE.md`
- `FINAL_CLAIMS_AUDIT.md`
- `REMAINING_LIMITATIONS.md`

Adapt names to the actual existing documentation structure.

Avoid generating unnecessary duplicate reports.

## 56. Operator command catalog

Provide exact copy-and-paste commands for:

### PI

- Current environment activation.
- CPU regression tests.
- Corrected development study.
- Exact references.
- Structural guidance.
- Optional GPU smoke.
- Main and supplementary launch where qualified.
- Monitoring.
- Resume.
- Audit.
- Result export.

### TIGRIS

- SSH login.
- Reviewed checkout preparation.
- Existing asset and cache verification.
- B8 readiness fingerprint.
- CPU recovery or revalidation.
- Native B8 smoke.
- Physical pilot.
- E0 comparability.
- Worker selection.
- Core main campaign.
- Modeled companion.
- Essential supplementary campaign.
- Optional complete supplementary campaign.
- Monitoring.
- Checkpoint resume.
- Strict merge.
- Strict audit.
- Result export.

### SPORC

- Environment setup and compatibility checks.
- Native validation prerequisites.
- Supported replica launch.
- Calibration.
- Main and supplementary commands.
- Monitoring and recovery.

The catalog must identify what has been tested and what remains conditional.

Do not provide invented commands for nonexistent interfaces.

Test CPU previews and launcher argument validation before publishing the catalog.

Provide a simple master workflow for authorized execution so the researcher does not need to manually launch dozens of independent experiment scripts.

Preserve separate approval gates before confirmatory execution.

---

## 57. Compact reviewer evidence archives

The original result collection transferred an unnecessary 11 GB report archive.

Avoid this.

Produce compact scientific evidence containing:

- Manifests.
- Checksums.
- Frozen populations.
- Exclusion ledgers.
- Method configurations.
- Duration profiles.
- Individual held-out predictions.
- Operating-point receipts.
- Verification witnesses.
- World-level outcomes.
- Physical action timing records.
- Statistical results.
- Publication-ready tables.
- Audit summaries.
- Relevant source patch.

Do not include model weights, entire image datasets, duplicated artifacts, unnecessary GPU logs or generated large binary files.

Suggested archives:

- `BICAS-VL-FINAL-source-and-tests.zip`
- `BICAS-VL-FINAL-mathematical-evidence.zip`
- `BICAS-VL-FINAL-modeled-evidence.zip`
- `BICAS-VL-FINAL-physical-evidence.zip`
- `BICAS-VL-FINAL-calibration.zip`
- `BICAS-VL-FINAL-reports.zip`

Use compressed JSONL or other appropriate formats for raw scientific records.

Generate a checksum manifest.

State the exact archive sizes and persistent absolute paths.

---

# PART T — REQUIRED FINAL RESPONSE FROM THE CODING AGENT

## 58. Report completed work, not intentions

Your implementation response must contain the following sections.

### A. Executive outcome

State:

- What was implemented.
- What was validated.
- What remains pending.
- Whether Gate G1 passed.
- Whether physical execution is authorized and ready.

### B. Mathematical changes

Explain:

- Nonanticipativity correction.
- Objective correctness.
- Waiting-gate scope.
- Verified commitment semantics.
- EarlyCommit control.
- Structural guidance.
- Proven assumptions and remaining limitations.

### C. Source changes

Provide:

- Changed-file table.
- Main functions.
- Tests.
- Source identity.
- Persistent patch location.

### D. Corrected development results

Provide complete comparison tables.

Compare against the original development evidence.

Do not suppress regressions or negative results.

### E. Structural mechanism results

Provide:

- Search-state results.
- Computation.
- Feasible/optimal rate.
- Objective gaps.
- Certificate usefulness.
- Whether the structural contribution is actually demonstrated.

### F. Duration calibration

Provide:

- TIGRIS profile provenance.
- Per-tool predictions.
- Grounding-tail findings.
- Held-out prediction export.
- Plan-level coverage.
- Hardware fingerprint.

### G. Experiment inventory

Provide exact counts of:

- Modeled investigations.
- Physical pilot configurations.
- Independent physical configurations.
- CPU reference tasks.
- Essential supplementary configurations.
- Optional complete supplementary configurations.
- GPU workers.

### H. Physical readiness

Report:

- PI readiness.
- TIGRIS readiness.
- SPORC readiness.
- Actual validation performed.
- Remaining blockers.
- Measured throughput where available.
- Queue estimates where available.

Separate observed measurements from projections.

### I. Execution instructions

Provide concise copy-and-paste operator commands.

### J. Evidence deliverables

Provide actual persistent artifact paths, archive sizes and hashes.

### K. Final scientific assessment

State which claims are supported.

Identify unresolved mathematical originality and proof-review tasks.

Give a go/no-go recommendation for:

- Publication of the source.
- Native physical pilot.
- Independent confirmation.
- Complete supplementary campaign.

Do not claim that unfinished or unexecuted tasks have been completed.

---

# FINAL IMPLEMENTATION INSTRUCTION

This is the last major implementation cycle.

Do not restart the research project.

Do not simply produce another planning document.

Inspect the existing source, implement the mandatory corrections, run the CPU tests and corrected development evaluations, establish the duration-profile and reference machinery, finish the experiment registry, and prepare the native physical campaign.

Use the existing mathematical theory as a substantive contribution.

Preserve the strong generic optimizer.

Measure the distinctive structural benefit rather than assuming it.

Implement the matched EarlyCommit comparison correctly.

Prioritize a valid independent physical evaluation over unnecessary additional experiment volume.

Prepare the complete main, essential supplementary and optional complete supplementary workflows.

Use the maximum number of safely validated available GPU replicas when this improves total completion time.

Maintain PI, TIGRIS and SPORC compatibility, while prioritizing TIGRIS for the independent physical confirmation.

Preserve every historical result.

Maintain scientific integrity even if the final outcomes do not favor B8.

Complete the work through the authorized validation stage and provide exact commands, evidence, tables and remaining approval requirements.

The ultimate deliverable is a scientifically defensible, reproducible and experimentally validated BICAS-VL contribution suitable for our ICAPS 2027 long-paper submission.
