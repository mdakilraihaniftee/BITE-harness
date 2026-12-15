# BICAS-VL — FINAL AUTONOMOUS RESEARCH DEVELOPMENT, VERIFIED ELASTIC EXECUTION, EXPERIMENTAL VALIDATION, AND ICAPS 2027 RELEASE AUTHORIZATION

## 0. Your role

Act as a senior autonomous research scientist, mathematical optimization researcher, automated planning and scheduling expert, systems engineer, and scientific software developer.

You are responsible for the final research-improvement cycle of:

**BICAS-VL: Budgeted Information-Aware Conditional Action Scheduling for Vision-Language Agents**

The implementation historically uses PARSEC-VL and BITE-harness.

This is not an ordinary coding task.

You must understand the mathematical research problem, investigate why the current implementation underperforms, develop a scientifically justified improvement, implement and validate it, execute the necessary experiments, critically analyze the results, and prepare reproducible evidence suitable for an ICAPS main-track research paper.

You are authorized to reason independently and improve your implementation strategy when the initial approach is ineffective.

Do not merely execute the instructions mechanically.

However, your autonomy is constrained by the original research objective, mathematical correctness, frozen experimental conditions, fair comparisons, reproducibility, and the stopping rules below.

This is the final authorized algorithm-development cycle.

The objective is to produce the strongest scientifically defensible version of BICAS-VL, not to obtain favorable benchmark numbers at any cost.

---

# PART I — ORIGINAL RESEARCH OBJECTIVE AND NON-NEGOTIABLE INVARIANTS

## 1. Understand the actual scientific problem

The central research problem is:

How should a vision-language agent schedule costly, irreversible information-acquisition actions when the necessity of those actions depends on observations that become available during execution, subject to deadline, budget, resource, precedence, guard, and nonanticipativity constraints?

The underlying mechanism is:

1. The agent must acquire information through tool actions.
2. Some acquisitions are required only in particular possible worlds.
3. The agent does not initially know which world is realized.
4. Informative observations distinguish possible worlds.
5. Resource contention and temporal dependencies can delay those observations.
6. A deadline can force an acquisition to be committed before its necessity is known.
7. Such premature acquisition may consume irreversible expenditure unnecessarily.
8. A suitable conditional scheduler should observe early, commit late when valuable, and speculate only when justified by feasibility.

This is the scientific core.

The application setting is vision-language agents using tools such as grounding, depth estimation, OCR, cropping, zooming, and camera operations.

The research contribution is not a new vision-language model.

It is a mathematically structured information-aware conditional scheduling method with practical verified execution.

## 2. Preserve the original research direction

Do not replace the existing research with:

- A different VQA task.
- A new benchmark objective.
- Fine-tuning a different backbone.
- Prompt engineering as the primary contribution.
- A new unrestricted agent architecture.
- A generic parallel tool executor unrelated to information acquisition.
- A different scheduling problem.
- A new stochastic decision framework unrelated to our existing model.
- An accuracy-optimization project.
- A new research direction requiring a fundamentally different paper.

Preserve the BICAS-VL paper identity and scientific motivation.

Internal implementation names may change, but the research problem must not.

## 3. Preserve the optimization objective

Retain the existing optimization objective.

Subject to hard model-relative feasibility constraints:

1. Respect all declared hard acquisition budgets.
2. Respect all declared hard evidence deadlines.
3. Respect guards, precedence, renewable capacity, and nonanticipativity.
4. Minimize expected irreversible acquisition expenditure.
5. Subject to the expenditure objective, minimize expected completion time.

Commitment delay is a verified information-protection refinement, not an independently proven globally optimal third objective.

Do not change the objective to reward latency alone.

Do not sacrifice expenditure protection merely to obtain faster execution.

Do not claim that every bounded search computes the global optimum.

Distinguish:

- Mathematical feasibility.
- Verified incumbent quality.
- Search completeness.
- Optimality.
- Model-relative certificates.
- Actual physical outcomes.

## 4. Preserve the existing theoretical contribution

Retain the authoritative mathematical framework and theorem register, including:

- NF: timed normal-form characterization.
- T1: greatest deadline/start table.
- LA: least acquisition sets.
- MB: minimum sufficient budgets.
- C2: transfer of necessary acquisition presence and latest starts under finite capacity.
- T3.1: resource-order deductions.
- T3.2: resource-conditioned information-separation bounds.
- T3.4: forced-acquisition deductions.
- T3.7 and T3.8: joint deadline–charge cuts.
- T4.1–T4.3: scoped certificates, conversion, and expected-objective lower bounds.
- W01: explicit contention-induced acquisition forcing.

The capacity-free exact characterization remains scoped to its stated timed assumptions.

Finite-capacity deductions remain necessary conditions and sound lower bounds, not a general exact solution.

Do not silently strengthen existing theorem claims.

The final execution improvement should connect these theoretical ideas more clearly to actual agent behavior.

---

# PART II — CURRENT EVIDENCE AND WHY A FINAL REVISION IS NECESSARY

## 5. Frozen B8 release

Repository:

https://github.com/mdakilraihaniftee/BITE-harness

Frozen B8 branch:

`icaps_27-b8`

Frozen B8 commit:

`c083cd73a679c54b48a96279e2da73e0ed32f937`

Preserve this revision as an immutable scientific baseline.

The PI implementation includes a local hardware compatibility patch and the corrected health-grace-v2 operational adapter.

Verify all actual bindings before starting.

Do not assume that the published Git revision alone identifies every native execution component.

## 6. Retained mathematical evidence

The existing evidence includes:

- 318 concrete exact-reference records.
- 313 distinct numeric configurations.
- 183 labeled structural signatures.
- 636 strict-below SMT UNSAT results.
- 1,157 verified certificates.
- 479 checked cuts.

The combined X11 bound closes or materially reduces 88 of 106 previously positive reference gaps, including 74 full closures.

The isolated structural mechanism accounts for only part of the combined improvement.

The strongest combined result also includes generic scenario-grouping contributions.

Retain the negative findings:

- No improvement over the strongest retained PSPLIB bounds on 96 records.
- No full closure of 57 historical positive-width intervals.
- LE stronger than generic X10 in 20/165 records and weaker in 30/165.
- No general finite-capacity exactness theorem.
- No established universal structural computational speedup.

Earlier mathematical and encoding errors were discovered, repaired, and independently rechecked.

Preserve both the corrected results and the correction history.

Human proof review remains an outstanding requirement.

## 7. Retained B8 modeled evidence

The corrected modeled development study contains:

- 2,979 plan/method/point records.
- 5,994 world-level records.
- 3,393 shared-prefix checks.
- Zero recorded hard-budget violations.

The earlier modeled robust success results on 96 investigations were:

| Method | OP1 | OP2 |
|---|---:|---:|
| B3 | 45/96 | 45/96 |
| B6R | 64/96 | 73/96 |
| B7 | 68/96 | 77/96 |
| VTO | 96/96 | 96/96 |
| B8 | 96/96 | 96/96 |
| EarlyCommit | 96/96 | 96/96 |

These are earlier modeled operating-point results, not the later conservative native v3 regime.

B8 and VTO produced identical modeled launch timelines on the reported population.

The structural machinery did not establish a distinctive runtime advantage.

Do not manufacture a new claim of structural superiority.

## 8. Completed B8 native physical study

The complete historical development population contains:

- 64 investigations.
- Eight datasets.
- Eight investigations per dataset.
- Six methods.
- Two operating points.
- 768 audited configurations.

The eight datasets are:

- CountQA.
- FSC-147.
- V*Bench.
- FREAK-MCQ.
- SparBench-Tiny.
- ERQA.
- MMSI-Bench.
- MindCube-Tiny.

The actual source identifiers may use different capitalization or repository-specific names. Resolve them through the frozen dataset registry.

The full native results are:

| Method | Joint success | Native correct, originally recorded | Mean credits | Unnecessary credits | Mean evidence latency | Mean answer latency |
|---|---:|---:|---:|---:|---:|---:|
| B3 | 103/128 | 56/128 | 4.406 | 0.000 | 3.062 s | 3.775 s |
| B6R | 105/128 | 59/128 | 5.219 | 0.781 | 3.069 s | 3.822 s |
| B7 | 105/128 | 58/128 | 5.219 | 0.781 | 2.903 s | 3.667 s |
| VTO | 104/128 | 58/128 | 4.531 | 0.125 | 11.237 s | 11.628 s |
| B8 | 104/128 | 59/128 | 4.555 | 0.148 | 11.196 s | 11.573 s |
| EarlyCommit | 106/128 | 58/128 | 5.047 | 0.625 | 10.923 s | 11.143 s |

All configurations respected their declared budgets.

The original answer-accuracy results contain a FREAK-MCQ missing-label defect that must be repaired or reported separately.

The physical scheduling outcomes are not invalidated by that scoring defect.

## 9. Existing positive mechanism evidence

The original three prespecified paired endpoints were:

| Endpoint | Wins | Losses | Ties | Holm-adjusted p |
|---|---:|---:|---:|---:|
| E1: B8 vs B6R | 25 | 28 | 11 | 0.820205 |
| E2: B8 vs EarlyCommit | 17 | 2 | 45 | 0.002186 |
| E3: B8 vs B7 | 23 | 30 | 11 | 0.820205 |

E2 establishes a statistically significant delayed-commitment mechanism effect on the exposed development population.

Across the 128 matched B8/EarlyCommit configurations:

- B8 saved 63 total credits.
- B8 saved 61 unnecessary credits.
- B8 was cheaper in 41 configurations.
- B8 tied in 87 configurations.
- B8 was never more expensive.

The 64 configurations with a verified commitment-timing contrast account for all observed expenditure differences.

The remaining 64 no-contrast controls have identical expenditure.

The two E2 losses occurred because B8 had fewer joint successes.

Preserve this distinction.

The new B9 method must not destroy the information-aware commitment mechanism that produced this result.

## 10. The actual weakness of B8

The original B8 method is much slower than the simpler dynamic baselines.

This is predominantly an execution-design problem.

The implementation constructs a conservative verified timed witness and then:

- Holds non-probe artifacts until their protected modeled finish dates.
- Retains absolute start dates even when prerequisite work finishes early.
- Fails to systematically reclaim the resulting execution slack.

Consequently, the executor waits even after the information it needs has become available.

The complete physical traces contain approximately 631.4 cumulative seconds of protected B8 action holds.

These are action-interval sums, not necessarily additive wall-clock delay.

The observed mean B8 answer latency is approximately 3.16 times B7's.

This is the principal practical weakness that the final revision should address.

## 11. The B8–VTO equivalence problem

Independent analysis established:

- Identical initial witness identities in 128/128 native matched configurations.
- Identical reconstructed root start tables in 128/128 plan-points.
- 64 waiting-policy roots and 64 commit-late roots.
- No demonstrated root-decision improvement from the additional structural guidance on this population.

This does not establish universal algorithmic equivalence on arbitrary scheduling instances.

It does establish that a distinctive structural runtime advantage is unsupported here.

The final research contribution must not depend on claiming that B8 or B9 outperforms a generic optimizer that constructs the same policy.

The structural theory is valuable through its exact characterizations, necessary deductions, and certificates.

Its runtime computational benefit remains unestablished.

## 12. Duration-model findings

Across the complete native experiment:

- 2,716 measured action instances.
- 80 observed conservative-envelope exceedances.
- Approximately 2.95% action-level exceedance.
- Median measured duration approximately 0.159 times the conservative envelope.
- Maximum observed ratio approximately 4.81.

The v3 envelope uses the fixed investigation-level multiplier approximately 2.456629.

It is an empirical conservative profile, not a guaranteed physical upper bound.

The successful v3 pilot had zero B8 witness invalidations in 16 configurations.

The complete main population had:

| Final B8 witness status | Count |
|---|---:|
| Feasible witness retained | 95 |
| Duration envelope violated | 13 |
| Required evidence unavailable | 14 |
| Retry required | 6 |

There were 33 invalidations across 128 B8 configurations.

Of the 13 duration-envelope violations, nine still achieved joint success.

All six methods shared the same 20 evidence-incomplete plan-point groups.

Therefore:

- Scheduling improvements cannot automatically fix unavailable visual evidence.
- Most physical failures are not uniquely caused by B8.
- A general residual optimizer should not be introduced merely to address failures that scheduling cannot solve.

## 13. New independent stress findings

The reviewer reconstructed the same 128 plan-points, covering 252 world-level executions, under progressively stronger duration stress.

The following are modeled results from the frozen source and preliminary elastic prototype:

| Duration condition | B3 deadline successes | B6R/B7 successes | Verified B8 successes | Elastic prototype successes |
|---|---:|---:|---:|---:|
| Nominal | 252 | 252 | 252 | 252 |
| 25% toward envelope | 252 | 252 | 252 | 252 |
| 50% toward envelope | 252 | 252 | 252 | 252 |
| 75% toward envelope | 250 | 252 | 252 | 252 |
| Full envelope | 174 | 205 | 252 | 252 |

The ordinary physical duration regime rarely exercises the value of verified protection.

The stress study demonstrates that its model-relative guarantee has substantial value when durations approach the envelope.

At the full envelope, verified execution consumes approximately 0.50 additional credits per world-run relative to B3 but avoids 78 deadline failures.

This illustrates the intended acquisition–deadline trade-off.

Preserve and reproduce these results.

Do not change the frozen physical deadlines merely to make the new method win.

## 14. Preliminary elastic-execution results

The research assistant implemented and executed:

`BICAS-VL-elastic-witness-poc.py`

The associated output is:

`BICAS-VL-elastic-witness-poc-results.txt`

The reviewer independently reproduced these results, and the research assistant subsequently reproduced them again.

Nominal modeled durations:

| Endpoint | Protected B8 | Elastic prototype |
|---|---:|---:|
| World-level configurations | 252 | 252 |
| Mean completion latency | 11.443310 s | 1.899762 s |
| Mean expenditure | 5.134921 | 5.134921 |
| Completed | 252 | 252 |
| Budget violations | 0 | 0 |
| Deadline violations | 0 | 0 |

Additional observations:

- 244 faster configurations.
- Zero slower configurations in this idealized replay.
- Zero additional acquisition expenditure.
- 512 accepted timing edits.

At the full conservative duration vector:

- Both methods achieve mean completion 12.240222 s.
- Both consume mean expenditure 5.626984.
- All 252 world-level configurations complete.

Historical replay on 95 witness-retaining B8 configurations:

- Actual native evidence-ready mean: 11.242047 s.
- Reconstructed protected B8: 11.227515 s.
- Elastic counterfactual: 2.114011 s.
- Identical mean expenditure: 4.315789 credits.
- 90 faster configurations.
- Zero slower or more expensive configurations.

These are preliminary modeled and retrospective counterfactual results.

They exclude actual native online-verification overhead.

They do not establish native B9 performance.

They cannot reproduce physical changes in contention, service timing, cache behavior, or failure rates caused by different dispatch times.

The purpose of this final cycle is to determine whether the substantial predicted improvement transfers to correct native execution.

---

# PART III — FINAL RESEARCH AUTHORIZATION AND AUTONOMY

## 15. Final proposed method

Implement the final version under the internal name:

**B9 — Information-Protected Elastic Execution**

The public research identity remains BICAS-VL.

The central method is:

Construct the original verified conditional acquisition witness, preserve its information-aware commitment protection, and adapt its remaining execution dates to observed early completions only through independently verified legal continuations.

The new method must not become an unrelated optimizer.

The original root witness construction is retained.

The principal improvement occurs during execution.

## 16. Mandatory research components

The final method must support:

1. Actual-completion artifact adoption.
2. Immutable execution-prefix representation.
3. Guard-aware cancellation of uncommitted unnecessary acquisitions.
4. Verified advancement of universally required actions.
5. Verified quiescent suffix translation.
6. Information-protection checks.
7. Per-world acquisition and modeled completion checks.
8. Independent continuation verification.
9. History-version and timing-slack protection.
10. Explicit duration-overrun detection.
11. Budget-safe handling of execution exceptions.
12. Complete event-level auditability.

You may choose a simpler subset of the optional timing transformations if development evidence demonstrates that it achieves the objective more safely.

For example, immediate artifact release plus one verified transformation may be preferable to a more complicated combination of edits.

However, all correctness and information-protection requirements remain mandatory.

## 17. Autonomous problem solving

You are authorized to investigate and improve the strategy.

If the first implementation:

- Fails verification.
- Introduces avoidable waiting.
- Consumes excessive computation.
- Creates stale scheduling decisions.
- Misses incumbent dispatch opportunities.
- Mishandles early observations.
- Fails under resource contention.
- Loses expenditure protection.
- Introduces excessive physical latency.

Then do not simply stop with a generic failure report.

Identify the actual underlying cause.

Develop a scientifically justified alternative within the original objective.

Test it on the authorized development workload.

Retain or reject it based on evidence.

Examples of permitted alternatives include:

- Different ordering of verified timing edits.
- Incremental construction of the residual model.
- Sound reuse of previous verification work.
- More efficient representation of compatible world support.
- Better handling of simultaneous events.
- More conservative verification admission.
- Prioritizing imminent verified dispatch over optional computation.
- Using only mandatory-action advancement if suffix translation is unsafe.
- Using only suffix compression if local advancement is ineffective.
- Reducing the number of candidate verifications when equivalence can be established.
- A conservative release-only executor as a bounded alternative.
- Simplifying optional overrun recertification.

The coding agent may discover a better design than the research assistant's preliminary proposal.

That is encouraged when supported by rigorous evidence.

## 18. Boundaries on autonomous experimentation

The following are prohibited:

- Changing the research objective.
- Changing the mathematical task to a different problem.
- Changing benchmark labels to obtain better performance.
- Changing budgets or deadlines after observing unfavorable outcomes.
- Recalibrating the duration envelope to make B9 win.
- Weakening B3, B6R, B7, VTO, or EarlyCommit.
- Removing difficult cases from the final population.
- Selecting a favorable subset after seeing B9 outcomes.
- Reading future world information.
- Exploiting unobserved future action durations.
- Introducing hidden tool-result caches available only to B9.
- Counting retries as free acquisitions.
- Backdating actions.
- Discarding negative scientific outcomes.
- Reclassifying scientific failures as infrastructure failures.
- Repeating final experiments until significant results appear.
- Concealing failed implementation variants.
- Developing a new large structural branch-and-bound framework.
- Developing a general dynamic-controllability algorithm.
- Developing a different VLM or agent architecture.

Do not interpret the instruction to improve research quality as authorization to optimize the final evaluation data.

## 19. Bounded development strategy

Evaluate the supplied elastic design first.

If necessary, explore up to two materially distinct alternative elastic strategies after recording the failure or limitation of the preceding strategy.

Additional ordinary bug fixes do not count as new scientific strategies, but they must be logged.

Do not launch an unlimited algorithm search.

Before trying each alternative, record:

- Observed problem.
- Hypothesized cause.
- Proposed modification.
- Mathematical justification.
- Expected effect on expenditure, latency, and feasibility.
- Exact development experiments to be used.
- Conditions for retaining or rejecting it.

Select the final design before native qualification.

After native qualification, allow at most one documented implementation-correction rerun of the same qualification population.

Do not retune the algorithm merely because a correctly implemented method produces disappointing scientific results.

Once the full native main campaign begins, freeze the method permanently for this paper.

## 20. Selection criteria

When several CPU-developed strategies satisfy all correctness requirements, prefer the strategy that:

1. Preserves mathematical correctness and complete auditability.
2. Preserves budget, causal, and resource safety.
3. Preserves or improves legitimate irreversible-expenditure protection.
4. Achieves the best failure-aware completion performance, including computational overhead.
5. Is simpler and operationally more reliable.
6. Requires less unnecessary verification work.

Do not select a method solely because it performs fewer verifier calls.

Do not force exact equality of expenditure with B8 if a verified transformation legally avoids additional unnecessary purchases without compromising the original model or obligations.

However, any observed expenditure change must be explained and independently audited.

The core objective remains improved acquisition–latency–feasibility trade-offs.

---

# PART IV — SOURCE REPOSITORY, ISOLATION, AND EVIDENCE

## 21. PI cluster environment

All new native experiments should run on PI.

Current known PI project root:

`/home/ai5377/BITE-harness`

Current B8 campaign:

`/home/ai5377/BITE-harness/outputs/b8-final-pi-complete-campaign`

The cluster has four NVIDIA L40S GPUs arranged as two complete inference/tool replicas.

Existing deployment roles include:

- Qwen3-VL.
- SAM3.
- DA3.
- OCR.
- Camera-related tooling.
- Local zoom.
- Tool routers.

Retain the qualified deployments and hardware allocation structure.

Do not introduce new GPU work on TIGRIS.

Historical TIGRIS data transfer is authorized only for exposure reconciliation and recovery of existing scientific metadata or frozen agent-generated plans.

Do not assume a successful current service-health check merely because the previous campaign passed.

Verify current process ownership, GPU placement, endpoint health, and scientific bindings.

## 22. Isolate the final implementation

Create a separate B9 branch or isolated worktree based on the frozen B8 release and the verified native compatibility components.

Suggested identifiers:

- Branch: `icaps_27-b9`
- Isolated worktree: a separate B9 checkout.
- Persistent campaign directory:

`/home/ai5377/BITE-harness/outputs/b9-final-icaps-campaign`

These are proposed names. You may choose safer unique names if necessary.

Do not overwrite:

- The frozen B8 source.
- The current B8 campaign directory.
- Historical B7 outputs.
- Existing scientific archives.
- Existing raw results.
- Existing freeze manifests.
- Existing supplementary results.

If the B8 supplementary or CPU campaigns are still running, do not modify their active source trees, processes, outputs, or GPU allocations.

Develop B9 independently on CPU.

Wait for confirmed GPU availability before starting B9 native work.

Do not run competing campaigns on the same GPUs.

## 23. Required input evidence

Locate and verify the following where available:

- `BICAS-VL-ICAPS2027-CURRENT-SCIENTIFIC-EVIDENCE.zip`
- `BICAS-VL-interim-recomputed-physical.csv`
- `BICAS-VL-elastic-witness-poc.py`
- `BICAS-VL-elastic-witness-poc-results.txt`
- `BICAS-VL — final review and B9 design.md`
- The research assistant's subsequent mathematical corrections.
- Reviewer scripts `stress.py`, `mixed.py`, and `nfres.py`, if available.
- The final B8 native physical archive.
- Completed B8 supplementary and CPU archives.
- Mathematical proof and certificate archives.
- Frozen v3 calibration profile.
- Historical exposure inventories.

The comprehensive B8 evidence archive was reported as:

- Size: 77,692,106 bytes.
- SHA-256: `07a2618d3cb995659645a3a6c9ef76abd824b5b9c75eee25bbe0f0a191534059`

The complete main native archive was:

`PI-main-20261212T010100893400.zip`

SHA-256:

`f0a1a0540e9771b25c31fd80028eb4c3bed7608808318577658f6ccf85b420b3`

Verify the actual files.

If a standalone reviewer script is unavailable, reconstruct the experiment from the documented protocol and clearly identify the reconstruction.

Do not claim that an unavailable script was executed.

## 24. Relevant source inspection

Inspect the actual current implementation before modifying it.

Likely relevant files include:

- `openvlharness/parsec_vl/agentic/commit_late.py`
- `openvlharness/parsec_vl/agentic/live_tools.py`
- `openvlharness/parsec_vl/agentic/replay.py`
- `openvlharness/parsec_vl/agentic/policies.py`
- `openvlharness/parsec_vl/agentic/world_complete.py`
- `openvlharness/parsec_vl/agentic/timed_reference.py`
- `openvlharness/parsec_vl/agentic/scoring.py`
- `openvlharness/parsec_vl/agentic/b8_registry.py`
- `openvlharness/parsec_vl/research/causal_capacity.py`
- `openvlharness/parsec_vl/research/capacity_conditioned.py`
- `openvlharness/parsec_vl/research/normalform_model.py`

Also inspect:

- Existing plan schemas.
- Tool result adoption.
- Physical resource tracking.
- Reservation ledgers.
- Deadline origins.
- The health-grace-v2 runtime adapter.
- Native worker checkpointing.
- Existing strict audit mechanisms.
- Supplementary contention execution routes.

Do not assume that archived line numbers match the current checkout.

Confirm all actual call paths.

Produce a short source architecture map showing where B9 must integrate.

---

# PART V — MATHEMATICAL CONTRACT OF B9

## 25. Separate the two kinds of time

The existing problem partly arises because conservative modeled action durations are used as mandatory physical waiting times.

Distinguish:

1. Declared conservative duration used for model-relative feasibility.
2. Actual committed action start.
3. Actual physical completion.
4. Actual artifact availability.
5. Actual legal observation/adoption.
6. Actual physical resource release.
7. Future verified dispatch dates.

Do not use one timestamp for every purpose unless their equivalence is explicitly established.

The declared duration envelope remains unchanged.

Actual early completion may create execution slack.

That slack can be used only by a verified legal continuation.

## 26. Immutable execution history

At each decision epoch, construct an immutable execution history containing:

- Current monotonic elapsed time.
- Every committed acquisition identity.
- Every attempt identity.
- Actual commitment time.
- Acquisition charge.
- Resource-admission time.
- Actual dispatch/submission time.
- Completion status.
- Actual artifact-ready time.
- Actual resource-release time.
- Observed probe outcome.
- Currently adopted evidence.
- Failed attempts.
- Running actions.
- Reserved and actually occupied resources.
- Remaining compatible worlds.
- Remaining legal obligations.
- Total committed expenditure.
- Original budget.
- Original deadline.
- Initial witness identity.
- Current incumbent witness.
- Current history version.
- Frozen duration-profile identity.
- Current exceptional execution state, if any.

Every commitment is irreversible.

Do not refund credits because a subsequent observation makes an already committed action unnecessary.

Reservations are not commitments.

Releasing an uncommitted reservation is not cancelling already dispatched physical work.

Retries must have distinct attempt identities and charges.

## 27. Residual conditional model

At time t, the residual model must be derived only from the observable history.

Use:

- The currently compatible support.
- Fixed actual starts for previously started actions.
- Observed completion information for completed actions.
- Conservative unfinished-action bounds.
- Real running-action occupancy.
- Already incurred expenditure.
- Remaining budget.
- Original deadline.
- Remaining required obligations.
- Legal guards and available artifacts.

If world probabilities are used for expected-objective calculations, renormalize over the compatible support correctly.

Do not replace unknown remaining durations with their eventual observed values.

Do not use information from a future outcome or hidden realized world.

An unfinished action may not be represented as having completed in the past.

If its declared upper duration has been exceeded, leave the original verified regime explicitly.

## 28. Corrected duration-monotonicity result

Do not adopt the reviewer's original lemma verbatim.

A fixed table does not necessarily remain valid merely because all action durations decrease.

Earlier observations can make a previously legal speculative acquisition explicitly guard-false before its scheduled start.

The production theorem must incorporate guard-aware dispatch and legal cancellation of contradicted uncommitted rows.

Required test:

- Probe p starts at zero.
- Its original duration is four.
- Conditional acquisition g starts speculatively at time two.
- g is required only for outcome `ok`.
- The realized probe completes at time one with a guard-false outcome.

The original table may be verified under its conservative duration.

After shortening the probe duration, executing g at time two is no longer legal.

The revised execution must remove g when legally avoidable.

Use this as a verifier-backed regression test.

If a required obligation would be removed through cancellation, reject that cancellation or classify the plan as inconsistent.

Do not silently drop required actions.

## 29. Guard cancellation and descendants

When an observed outcome contradicts an uncommitted acquisition:

- Remove that acquisition only if legally avoidable.
- Propagate cancellation through dependencies that genuinely require it.
- Preserve any remaining required obligation with a valid alternative dependency or producer.
- Preserve all previously committed charges.
- Preserve all already running actions.
- Do not treat an already dispatched tool as cancelled merely because its output is no longer needed.

For the current parent-closed single-producer plan contract, cancellation may imply descendant closure.

For richer dependency graphs, use their actual dependency semantics.

Do not blindly delete every graph descendant if alternative legal producers exist.

Require the residual verifier to confirm that all remaining required obligations are preserved.

## 30. Universally required versus universally paid

This distinction is essential.

An action paid for in every current witness row is not necessarily an action that is genuinely required in every remaining possible world.

Only advance an action through the mandatory-action rule if it is **universally required** under the currently compatible support, including legitimate required dependency closure.

Do not advance an action merely because:

- It appears in every paid set.
- Its resource is idle.
- It occurs in the current witness.
- It was purchased by another method.
- The simulator knows it will eventually be useful.

Require actual guard legality and artifact readiness.

Add the following regression counterexample:

- A mandatory probe p has conservative duration four.
- An optional unguarded acquisition a is scheduled at time three.
- The actual probe finishes at time one.
- No remaining evidence is needed.
- The protected executor terminates without purchasing a.
- A naive advancement rule moves a to time zero.

The advanced policy can pass a static table check yet consume unnecessary expenditure relative to actual protected execution.

The final B9 advancement rule must reject this transformation.

## 31. Information-protection invariant

For every still-unresolved speculative acquisition g and each relevant distinguishing probe p, protect the commitment lead:

`lead(p, g) = planned_start(g) - start(p)`

An elastic edit must not make g occur earlier relative to p.

When p has already started, use its immutable actual start.

When p has completed, use the actual observed availability and guard state.

When p has not started, use the verified planned date.

If more than one probe can resolve an acquisition's necessity, preserve every relevant unresolved information relationship.

For the supported direct-guard model, the guard-probe relationships may be sufficient.

For more general conditional models, explicitly identify the appropriate information-separation events.

If the available implementation cannot establish a complete protection relationship, use the conservative option:

Do not advance that unresolved speculative acquisition.

The method should advance information and necessary work, not prematurely advance insurance.

## 32. Per-world continuation checks

For every currently compatible world w, a timing-only candidate must satisfy:

- Previously committed acquisitions remain present in the historical ledger.
- Required future obligations remain covered.
- The candidate introduces no new acquisition outside the permitted incumbent or root acquisition set.
- Candidate remaining expenditure does not increase.
- Candidate modeled completion does not increase relative to the appropriate valid incumbent under the same residual model.
- Guards and resource constraints remain satisfied.
- Information protection remains valid.

Use per-world checks rather than merely comparing expected expenditure.

A lower expectation can conceal increased expenditure in a particular realized world.

For timing-only transformations, preserve paid sets unless an independently verified legal cancellation reduces them.

Exceptional recovery behavior must be reported separately and may legitimately differ, subject to hard-budget and causal safety.

## 33. Scope of mathematical guarantees

The principal new theorem should establish verified continuation preservation under explicit assumptions.

It may establish a root-relative guarantee such as:

The realized acquired set is contained in the corresponding verified root paid set, and modeled completion remains bounded, provided the declared timing, resource, success, and information assumptions hold.

Do not automatically claim stronger dominance over the actual physical execution of protected B8.

The protected executor may itself avoid some acquisitions contained in its pessimistic root witness.

A root-relative expenditure guarantee is not identical to a comparison against actual B8 purchases.

A stronger protected-execution dominance result requires explicit additional assumptions concerning:

- Valid guard filtering.
- Universally required advancement.
- Early termination.
- Fixed action outcomes.
- Appropriate duration behavior.
- Physical resource interference.
- Observation availability.
- Computational overhead.
- Dispatch timing.

Only state and publish the strongest result that can actually be proved.

## 34. Duration information

Do not intentionally use duration as a new source of statistical information about the hidden world.

Actual completion times must be part of the observable history for causal auditing.

The scheduler may respond to an action being complete and an artifact being available.

It must not introduce a learned inference model that predicts the hidden world from duration patterns.

This would require additional assumptions and change the intended research scope.

## 35. Verification authority

Reuse the existing independent verifier where sound.

The verifier must not simply approve a continuation because the online scheduler generated it.

If the existing verifier assumes a fresh deterministic instance, implement a sound residual adapter.

Verify that the adapter correctly represents:

- Immutable historical commitments.
- Completed action timing.
- Running occupancy.
- Existing costs.
- Remaining support.
- Remaining obligations.
- Future dispatch constraints.

If these semantics cannot be represented soundly by the existing verifier, do not claim residual verification merely by calling it.

Implement the minimum independently justified adapter or additional checks.

Any change to the frozen original verifier must be isolated, justified, independently tested, and explicitly documented.

Preserve original mathematical verification results.

---

# PART VI — ALGORITHMIC IMPLEMENTATION

## 36. Root witness

Retain the original frozen B8 root witness construction.

Preserve:

- Existing common-policy construction.
- Waiting-gate behavior.
- Verified timed search.
- Existing deterministic state limits.
- Existing delay refinement.
- Existing root witness identity.
- Existing matched EarlyCommit witness construction.

Do not introduce a new root optimizer in this cycle.

If the archived implementation uses constants such as `TICK = 1000`, `MAX_CANDIDATES = 96`, and `POLICY_STATES = 4000`, verify their actual values and preserve them.

Do not change root search limits to favor B9.

## 37. Immediate legal artifact adoption

Under the B9 execution path, remove unnecessary protected non-probe artifact withholding.

An artifact should become available to the scheduler when it is actually ready and legally adoptable.

Do not introduce an unconditional release rule that ignores:

- Tool completion.
- Artifact materialization.
- Guard validity.
- Dependency availability.
- Required processing.
- Resource occupancy.

The original B8 `release_at` behavior must remain unchanged for the frozen B8 method.

Use a new method-specific implementation path.

Removing holds does not mean that all subsequent actions may immediately dispatch.

Their dispatch must follow a verified continuation.

## 38. Event-driven execution loop

Implement a clear event-driven scheduler.

Relevant events include:

- Actual tool completion.
- Actual artifact readiness.
- Observed probe outcome.
- Verified dispatch date.
- Resource release.
- Duration-envelope boundary.
- Verification completion.
- Scientific tool failure.
- Infrastructure interruption.

Use deterministic and auditable event ordering.

When completion and dispatch occur at the same timestamp, process the relevant completed observation before deciding whether to commit an acquisition.

This preserves the original observation-before-dispatch convention.

Simultaneous events must have deterministic semantics.

Do not rely on arbitrary asynchronous callback ordering to determine whether an irreversible purchase occurs.

## 39. Candidate transformation A1: quiescent suffix compression

When:

- No relevant action is still running.
- Previously committed actions remain fixed.
- No future release constraint prevents an earlier start.
- Remaining obligations are well-defined.
- Resource constraints permit the translation.
- The information-protection relationship is preserved.

Consider shifting the unstarted continuation earlier as a common block.

Do not move historical starts.

Do not move future starts before the actual current dispatch opportunity.

Do not alter relative unresolved information timing.

Verify the candidate.

Accept only if all mathematical and timing invariants hold.

Do not assume that every world's terminal completion decreases by exactly the translation amount.

The general required property is that the appropriate modeled completion does not increase.

For this final cycle, independently verify every accepted suffix translation rather than introducing a verifier-skipping optimization.

## 40. Candidate transformation A2: advance universally required work

When an uncommitted action:

- Is required in every remaining compatible world.
- Has satisfied guards.
- Has available required artifacts.
- Has a legal physical resource start.
- Can be advanced without reducing information protection.
- Does not invalidate required future commitments.

Consider an earlier start.

Prioritize genuinely informative mandatory probes when doing so is feasible and verified.

Then consider other universally required work.

The exact candidate ordering may be optimized during CPU development.

However, every accepted candidate must satisfy the same verification contract.

Never advance an unresolved speculative purchase merely to fill idle resources.

## 41. Candidate selection

At each eligible event:

1. Ingest the actual history.
2. Apply legal guard filtering.
3. Check whether the incumbent remains meaningful under the actual state.
4. Determine whether sufficient time exists to attempt optional improvement.
5. Construct a bounded candidate.
6. Apply inexpensive structural legality checks.
7. Independently verify the candidate.
8. Recheck per-world expenditure and completion.
9. Recheck information protection.
10. Recheck actual current resource state.
11. Recheck candidate freshness and timing.
12. Atomically adopt the verified continuation if still valid.
13. Otherwise retain a valid incumbent or enter the explicitly declared exception path.

Do not block imminent mandatory dispatch while exploring optional candidates.

## 42. Use of structural mathematical facts

The existing theory should inform the execution rules.

For example:

- Universally required acquisitions identify safe advancement candidates.
- Information-separation relationships identify protected speculative commitments.
- Scoped necessary conditions explain why certain purchases cannot simply be removed.
- Existing certificates explain model-relative infeasibility or lower bounds.

However, do not build a large new structural search engine.

The reviewer found no demonstrated root-policy change from structural guidance on this population.

The tested residual waiting-gate strategy also produced no additional benefit.

Those findings justify narrowing this final implementation.

If a small, sound structural check naturally supports candidate construction, it may be used.

But:

- Record its exact mathematical scope.
- Do not reuse stale timing-dependent deductions.
- Do not claim structural speedup without measured evidence.
- Do not attribute generic verifier behavior exclusively to the proposed mathematics.

---

# PART VII — REAL EXECUTION TIME, ATOMICITY, AND STALE CERTIFICATES

## 43. This is a mandatory correctness component

The preliminary prototype assumes exact instantaneous scheduling decisions.

The native runtime does not.

Verification consumes time.

Dispatch consumes time.

Timers may wake late.

Artifacts may require processing.

Physical resource admission may be delayed.

These effects must not be ignored.

## 44. Deadline-aware verification admission

Before starting optional candidate construction or verification, determine the earliest pending protected dispatch or mandatory handling boundary.

Estimate the time needed for:

- Candidate construction.
- Independent verification.
- Commit handling.
- Dispatch.

Attempt optional verification only when sufficient slack exists.

A conceptual admission condition is:

`now + verification_allowance + dispatch_allowance <= next_protected_boundary`

The actual implementation must also ensure that an unexpectedly long verification cannot silently destroy the incumbent.

Do not assume that a p99 computation time is a hard upper bound.

If optional computation runs asynchronously, it must not block the event and dispatch path.

If safe preemption or asynchronous verification is unavailable, use a conservative admission rule and treat missed timing as explicit invalidation.

Do not hide a missed incumbent dispatch.

## 45. Mandatory stale-verification counterexample

Add the following test:

- Current time: 1.000 seconds.
- Existing incumbent requires a protected dispatch at 1.010 seconds.
- Optional verification takes 30 ms.
- No new observation arrives.
- The history version remains unchanged.
- Verification returns at 1.030 seconds.

The candidate is too late.

More importantly, the original incumbent's dispatch opportunity may already have passed.

The runtime must not simply claim that retaining the incumbent remains safe.

Expected behavior:

- Avoid beginning the optional computation when the admission rule identifies insufficient slack; or
- Ensure the incumbent dispatch proceeds independently; or
- Explicitly invalidate the timing certificate and enter the declared exception path.

History-version checks alone are insufficient.

## 46. Atomic candidate commitment

Every candidate continuation must carry:

- History version.
- Incumbent version.
- Support identity.
- Ledger identity.
- Resource-state identity.
- Verification timestamp.
- Relevant timing boundaries.
- Candidate start dates.
- Verification receipt.

Before adoption, verify that:

- No incompatible history change occurred.
- No relevant observation was omitted.
- No new commitment invalidates the candidate.
- No resource state changed incompatibly.
- No required start window has passed.
- New dispatch dates remain legal.

Use an atomic compare-and-swap or equivalent serialized commit mechanism.

If the candidate is stale, discard it.

If the old incumbent remains valid, retain it.

If the old incumbent is no longer valid, do not silently use it.

## 47. Existing timing allowances

The frozen v3 protocol uses:

- Initial computation allowance: 50 ms.
- Commitment timing margin: 180 ms.

Do not silently add another independent 50 ms deadline extension for every scheduling event.

All online computation consumes actual time within the original deadline.

Future verified dates must account for real scheduling and dispatch delay.

Use conservative rounding when necessary:

- Unfinished modeled durations round upward.
- Deadline limits round downward.
- Actual completed timing must not be understated.
- No action is backdated.

If the actual runtime can certify a dispatch window rather than an exact timestamp, establish its semantics independently.

A launch window must protect:

- Precedence.
- Observation ordering.
- Guard legality.
- Resource capacity.
- Remaining deadline feasibility.

Do not treat an unverified timing tolerance as a mathematical guarantee.

If a fully robust launch-window verification is too complex for this cycle, explicitly separate:

1. Exact-time idealized mathematical results.
2. Actual native dispatch measurements and detected timing deviations.

That is scientifically acceptable.

---

# PART VIII — OVERRUNS, FAILURES, AND BUDGET-SAFE RECOVERY

## 48. Mandatory overrun detection

The original duration envelope is empirical.

Some actions exceed it.

Create an explicit overrun event at each relevant conservative finish boundary.

At the boundary:

- Process simultaneous valid completion events first.
- Determine whether the action remains unfinished.
- If it remains unfinished, mark the original duration-envelope violation.
- Do not release unavailable artifacts.
- Do not assume unresolved guard outcomes.
- Do not remove actual running resource occupancy.
- Preserve committed expenditure.
- Prevent any dispatch that depends on unavailable information.

Overrun handling must occur before an affected dependent or speculative decision uses invalid assumptions.

Do not wait indefinitely for another unrelated event.

## 49. Mandatory exceptional execution path

The simplest acceptable B9 design detects overruns correctly and enters the existing frozen budget-safe B8 recovery behavior.

Preserve the original fallback scientific semantics wherever applicable.

In particular:

- Do not modify fallback costs to favor B9.
- Do not refund already incurred charges.
- Do not reinterpret a failed action as successful.
- Do not claim that the original witness remains valid.
- Do not declare mathematical infeasibility merely because recovery cannot find a continuation.

Record:

- Original witness invalidation.
- Actual failure or overrun reason.
- Recovery entry time.
- Remaining budget.
- Recovery dispatches.
- Resulting expenditure.
- Evidence completion.
- Deadline outcome.

## 50. Optional single conditional recertification

If implementation and CPU correctness permit, test one bounded conditional residual recertification for an overrun.

The reviewer suggested:

`revised_total_bound = elapsed + 1.0 * original_envelope_duration`

This is approximately twice the original bound when detected at the boundary.

The multiplier is a fixed development-derived heuristic, not a guaranteed physical upper bound.

If enabled:

- Freeze the rule before qualification.
- Revise each affected action at most once.
- Preserve the original overrun flag.
- Verify the residual model using the revised conditional assumption.
- Tag successful recertification separately.
- If the revised bound is exceeded or verification fails, use frozen recovery.

Do not erase the original envelope violation.

Do not claim retroactive validity of the original certificate.

If this component adds substantial correctness or implementation complexity, disable it before qualification and retain the simpler frozen fallback.

Do not build general residual reoptimization during this cycle.

## 51. Failure taxonomy

Distinguish at least:

- `FEASIBLE_WITNESS`
- `ELASTIC_VERIFIED_CONTINUATION`
- `DURATION_ENVELOPE_VIOLATED`
- `CONDITIONAL_ENVELOPE`
- `REQUIRED_EVIDENCE_UNAVAILABLE`
- `RETRY_REQUIRED`
- `COMPUTE_DELAY_INVALIDATED`
- `STALE_CANDIDATE_REJECTED`
- `INCUMBENT_TIMING_INVALIDATED`
- `FALLBACK`
- Scientific tool error.
- Infrastructure interruption.
- Unsupported or inapplicable configuration.

Names may follow the existing schema.

Preserve actual semantic distinctions.

A scientifically valid tool error is not an infrastructure error.

An action that returns unsatisfied evidence is not automatically a transport failure.

Do not rerun genuine scientific failures.

---

# PART IX — STRONG BASELINES AND MECHANISM CONTROLS

## 52. Preserve frozen methods

Retain original implementations of:

- B3: ready-action non-speculative reference.
- B6R: budget-reservation dynamic reference.
- B7: previous information-aware dynamic scheduler.
- B8: frozen protected verified execution.
- VTO: generic verified timed optimizer.
- B8-EarlyCommit: existing matched historical control.

Any changes necessary for shared operational compatibility must be documented and applied fairly.

Do not change the scientific behavior of the frozen baselines.

Run regression comparisons against the retained frozen outputs.

Ignore nondeterministic execution metadata when testing scientific decision identity, but do not ignore actual differences in decisions, costs, witness status, or feasibility.

## 53. B9

The proposed final method combines:

- The frozen verified root witness.
- Immediate legal artifact adoption.
- Information-protected elastic continuation.
- Independent verification.
- Explicit exceptional execution handling.

## 54. VTO-Elastic

Implement or construct a verified reference for:

**VTO-Elastic**

It uses:

- Generic VTO root witness construction.
- The same B9 elastic execution mechanism.
- The same independent verifier.
- The same computational restrictions.
- The same operational conditions.
- No additional BICAS-VL structural-search guidance.

Test equivalence to B9.

There are two possible outcomes.

### Outcome A: implementation-level identity on the selected inventory

If:

- The root witnesses are identical.
- The runtime is the same.
- Candidate construction is identical.
- Decision settings are identical.
- Recovery semantics are identical.
- Computational limits are equivalent.
- No method-specific scientific branch remains.

Then duplicate physical execution may be unnecessary for that inventory.

Report the exact alias or identity relationship.

Do not claim that finite CPU test agreement proves universal equivalence.

### Outcome B: scientifically meaningful differences

If decisions, root construction, computation, timing, or recovery differ in a way relevant to the claims, retain VTO-Elastic as an additional physical comparison method.

Do not omit a distinct strong baseline merely because it increases the workload.

If the only difference is separately measurable root preparation overhead, report that transparently and decide whether a physical control is required before freezing the inventory.

## 55. B9-EarlyCommit

Implement a matched mechanism intervention:

**B9-EarlyCommit**

It must use:

- The same root witness skeleton except for verified earlier commitment interventions.
- The same elastic execution mechanism.
- The same information and tool availability.
- The same physical resource rules.
- The same verification budget.
- The same failure classification.
- The same answer-generation path.

Do not force a knowingly guard-false action.

Do not introduce an artificial waste action.

The intervention should move an eligible unresolved acquisition earlier relative to information, where that intervention is legal and verified.

Crucially, preserve the intended timing contrast through subsequent elastic execution.

A generic retiming transformation must not accidentally erase the experimental distinction.

Record:

- Whether a timing intervention was feasible.
- Planned commitment contrast.
- Actual commitment contrast.
- Relevant observed information time.
- Whether the intervention was realized.
- Whether no contrast remained.
- Whether the acquisition was actually unnecessary.
- Committed and avoided expenditure.

The contrast/no-contrast classification must follow the frozen intervention semantics, not be selected after observing a favorable cost result.

Keep the no-contrast controls.

---

# PART X — MANDATORY SCORING CORRECTION

## 56. FREAK-MCQ defect

The independent reviewer discovered that all eight FREAK-MCQ investigations in the main exported ground-truth file had missing answers and empty choice mappings.

The scoring implementation compared extracted predictions against the missing answer representation.

This produced universal false correctness values.

This is an evaluation-data defect, not established poor model performance.

Fix the reporting and, where possible, the underlying label extraction.

## 57. Ground-truth recovery

Recover the correct labels only from the exact original benchmark revision used by the frozen question identities.

Verify:

- Dataset revision.
- Question identity.
- Original question content.
- Image identity where necessary.
- Answer.
- Choice mapping.
- Label encoding.
- Any dataset-specific scorer conventions.

Do not obtain answers from the model itself.

Do not infer labels from observed predictions.

Do not change benchmark questions.

Apply the same corrected scoring procedure uniformly to all methods.

Use retained raw model answers so that new GPU inference is not required merely to correct scoring.

Preserve the original defective scoring outputs as historical artifacts.

Produce versioned corrected scoring outputs.

If labels cannot be recovered reliably, mark these configurations `UNSCORABLE` for answer accuracy.

Keep their scheduling outcomes in the scheduling analysis.

## 58. Audit every dataset

Check all eight benchmark adapters for:

- Missing answers.
- Empty or malformed choices.
- Invalid choice labels.
- Incorrect numeric parsing.
- Missing question identity.
- Duplicate identity.
- Dataset revision mismatches.
- Scorer failures.
- Unexpected answer normalization.
- False positive and false negative scoring behavior.

Include known positive and negative answer controls for each scoring family.

Distinguish:

- Scorable answer accuracy.
- Missing-label coverage.
- Joint correct-answer-and-scheduling-success.
- All-configurations scheduling success.

Do not report unscorable cases as incorrect answers without an explicit justified metric definition.

Freeze the corrected scorer and its version before the B9 evaluation.

This is a separate evaluation correction, not part of the B9 scheduling mechanism.

---

# PART XI — GENERIC VALIDATION ACROSS DIVERSE BENCHMARKS AND STRUCTURES

## 59. Do not specialize the algorithm to the main 64 plans

The algorithm must not be implemented through dataset-specific scheduling heuristics.

Do not write special B9 rules such as:

- If CountQA, use a particular timing rule.
- If FREAK-MCQ, skip an acquisition.
- If a particular plan ID occurs, select a known profitable schedule.
- If a dataset historically failed, avoid the difficult branch.

The scheduler must operate on the general plan representation.

Use:

- Action requirements.
- Guards.
- Observation structure.
- Resource demands.
- Costs.
- Dependencies.
- Observable history.
- Verified timing.

Dataset identity may be used for experimental stratification, not for method-specific scheduling decisions.

## 60. Benchmark diversity

Use all eight available dataset families in the principal native comparison:

| Dataset | Relevant practical workload diversity |
|---|---|
| CountQA | Counting and conditional visual acquisition |
| FSC-147 | Object counting and grounding-related evidence |
| V*Bench | Visual search and localization |
| FREAK-MCQ | Fine-grained visual reasoning and choice-based evaluation |
| SparBench-Tiny | Spatial evidence and conditional acquisitions |
| ERQA | Embodied or spatial reasoning evidence |
| MMSI-Bench | Multi-view and spatial information |
| MindCube-Tiny | Multi-view or spatial reasoning |

Use the actual frozen plan contents to determine which tool and mechanism families are represented.

Do not assume that the dataset name alone guarantees a particular action pattern.

Produce a coverage matrix showing:

- Number of unique investigations.
- Action count.
- World count.
- Guard count.
- Dependency depth.
- Tool types.
- Resource demands.
- Conditional obligations.
- Speculative acquisitions.
- No-speculation controls.
- Distinct timing contrasts.
- Shared-resource contention.
- Multi-resource requirements.
- Required evidence types.

## 61. Generic synthetic validation

In addition to the historical visual investigations, construct small deterministic scheduling instances using the existing model schema.

Use these to exercise cases not adequately represented by the physical dataset.

Include:

- Single informative probe.
- Multiple informative probes.
- Multiple possible outcomes.
- Conditional branches.
- Parent-closed required action sets.
- Deep dependency chains.
- Independent actions.
- Multiple renewable resources.
- Resource capacity one.
- Capacity greater than one.
- Resource contention that delays observation.
- Cases requiring speculative insurance.
- Cases where no speculation is necessary.
- Infeasible hard budget.
- Infeasible hard deadline.
- Exactly feasible deadline.
- Observation at the same time as a candidate commitment.
- Different feasible and infeasible start dates.
- Shared-prefix worlds.
- Optional unguarded work.
- Future release constraints.
- Multiple outstanding commitments.
- Failed actions and retries, according to the supported runtime contract.

Use existing exact-reference infrastructure where applicable.

Do not replace the real visual benchmark study with synthetic examples.

Synthetic validation is for correctness, mechanism isolation, and generality of the scheduling idea.

## 62. Broader existing development evidence

Where the existing frozen 96-investigation development population remains available, use it for broader CPU regression and validation.

The main native development population remains the original 64 investigations.

The earlier 96-plan population and any additional accessed plans must remain classified as development exposure.

Do not call them independent confirmation.

Do not fabricate new benchmark-specific labels.

If a plan lies outside the formally supported model, record the unsupported reason rather than forcing execution.

---

# PART XII — COMPLETE CPU CORRECTNESS GATE

## 63. Original regression suite

Before authorizing any native B9 experiment:

- Run all relevant original B8 tests.
- Verify frozen B7 scientific behavior.
- Verify frozen B8 behavior.
- Verify frozen VTO behavior.
- Verify original root witness construction.
- Verify original matched EarlyCommit behavior.
- Verify original mathematical reference results relevant to the modified path.
- Confirm that B9-only changes do not alter existing method behavior.

Do not compare wall-clock fields for byte identity when they are inherently nondeterministic.

Compare scientific outputs, decisions, identities, charges, witness semantics, and deterministic model results.

## 64. Reproduce the preliminary prototype

Re-run the supplied prototype where available.

Then run the production B9 implementation on the same modeled input semantics.

Compare:

- Nominal duration vector.
- Conservative duration vector.
- Historical measured-duration replay.
- Paid sets.
- Completion.
- Accepted timing edits.
- Rejected edits.
- Shared-history checks.
- Resource legality.
- Guard legality.
- Deadline and budget outcomes.

Production B9 may have additional safety constraints and real computation overhead.

It need not reproduce every idealized prototype latency exactly.

Explain every material discrepancy.

Separate:

- Idealized zero-overhead algorithmic simulation.
- Computation-inclusive modeled execution.
- Historical trace replay.
- Actual native physical execution.

Do not mix these categories in one table without labels.

## 65. Duration-stress evaluation

Use the frozen nominal and v3 conservative action-duration vectors.

For in-envelope stress levels, define:

`d_s = d_nominal + s * (d_envelope - d_nominal)`

Use the following fixed levels:

- s = 0
- s = 0.25
- s = 0.50
- s = 0.75
- s = 0.90
- s = 1.00

Also evaluate explicit beyond-envelope conditions:

- All durations at 1.25 times the envelope.
- One action at a time at 1.5 times the envelope.
- Overrun of informative probes.
- Overrun of dependent actions.
- Overrun during candidate verification.
- Overrun near a protected commitment boundary.

Document how interpolation and rounding are performed.

Confirm nominal durations are compatible with the assumed envelope when making in-envelope claims.

Do not silently clip values without reporting the affected cases.

Use all 128 main plan-points and all declared worlds.

Reproduce the earlier modeled results where semantics match.

Include B3, B6R, B7, B8, B9, and B9-EarlyCommit.

Include VTO-Elastic when required by its identity assessment.

For beyond-envelope cases, successful recovery is not guaranteed.

The required outcome is safe and explicit handling, not artificial 100% deadline success.

## 66. Mixed-duration tests

Use fixed and preregistered seeds to generate heterogeneous action-duration vectors.

Include:

- Actions finishing very early.
- Actions close to their conservative bounds.
- Asymmetric slowdowns.
- Different completion orders.
- Multiple simultaneous completions.
- Mixed per-world duration realizations.
- Early completion while another action remains running.
- Delayed observation despite other available resources.
- Cases where no beneficial timing edit exists.

Use at least three fixed random seeds.

Do not rely only on continuous random draws.

Construct deliberately shared observable prefixes with different hidden future durations and outcomes.

These are essential for meaningful nonanticipativity checks.

## 67. Nonanticipativity audit

Audit decisions using the full observable history, including:

- Actual committed action history.
- Observable completion events.
- Observation outcomes.
- Available artifacts.
- Actual resource information.
- Current elapsed time.
- Known operational state that the scheduler is permitted to use.

Two executions with identical observable histories must not select different decisions merely because the hidden future differs.

A test comparing different histories does not establish nonanticipativity.

Generate explicit common-history tests.

Use at least 400 meaningful world-pair test comparisons across the mixed-duration suite where possible.

Report:

- Number of generated world pairs.
- Number of genuinely matching observable prefixes.
- Number of compared decision epochs.
- Number of violations.
- Cases with no comparable nontrivial prefix.

Require zero genuine causal violations.

## 68. Mandatory adversarial counterexamples

Implement and execute the following minimum counterexample suite.

### C1 — Non-quiescent translation

A pending probe is still running.

A naive suffix translation would move a guarded acquisition ahead of the information required to justify it.

The unsafe edit must be rejected.

### C2 — Future release constraint

A resource or action has a future release time.

A common earlier translation would violate that release time.

Reject the candidate.

### C3 — Duration overrun

A probe exceeds its conservative bound, and a conditional dispatch is due at that bound.

Do not assume the probe outcome.

Detect the overrun before unsafe dispatch.

### C4 — Advancement ordering

Advancing one mandatory action can occupy a resource needed by an informative probe.

Verify that candidate acceptance preserves the intended information protection and all affected future constraints.

Do not assume probe-first ordering alone is a proof.

### C5 — Expected expenditure conceals pathwise increase

A candidate lowers expected expenditure while increasing the paid set in one compatible world.

Reject it under timing-only per-world monotonicity.

### C6 — Stale verification

An observation changes the history while candidate verification is in progress.

Reject the obsolete candidate.

### C7 — Incumbent dispatch expires during verification

No observation changes the history, but the original dispatch boundary passes.

Prevent the optional computation from invalidating the incumbent, or explicitly handle the timing invalidation.

### C8 — Contradicted guard and descendant closure

An early probe outcome makes a pending acquisition illegal.

Remove only legally avoidable work.

Preserve required alternative obligations.

### C9 — Physical contention anomaly

Advancing an action increases the duration of another physically concurrent action.

In the model, this is represented as a changed realization or overrun.

Do not claim unconditional physical dominance.

### C10 — Duration as observable history

Different completion times are observable.

Audit identical full histories correctly without using future information.

### C11 — Guard-aware duration monotonicity

Shortening a probe duration makes a formerly speculative scheduled action explicitly guard-false.

The unchanged table must not be executed blindly.

### C12 — Universally paid but unnecessary action

An optional unguarded acquisition appears in every current paid set but protected execution would terminate before buying it.

Do not advance it through the universally required rule.

### C13 — Multiple unresolved guard probes

A speculative acquisition depends on several relevant observations.

An edit protects one information relationship but advances the purchase relative to another.

Reject it.

### C14 — Running resource release

An action's artifact is ready before the modeled release, but actual resource release has not occurred.

Do not over-admit another action.

### C15 — Retry accounting

A failed paid attempt is followed by a retry.

Both charges must be represented separately.

### C16 — Verification timeout

A candidate verification cannot finish within the allowed computation conditions.

Do not claim feasibility or infeasibility from an incomplete verification.

### C17 — Equal-timestamp observation and commitment

An observation and an acquisition commitment are due at the same time.

Apply the observation-before-dispatch convention correctly.

### C18 — Early terminal completion

Required evidence becomes complete while optional paid-set entries remain in the future.

Do not introduce unnecessary acquisitions merely to execute the entire root table.

### C19 — False guard after irreversible dispatch

A speculative action was already committed before a guard-false outcome arrived.

Preserve its cost and actual resource usage.

### C20 — Root preparation exceeds allowance

Root witness construction takes longer than the original computation allowance.

Do not backdate starts or extend the original deadline silently.

Add further counterexamples whenever the implementation reveals new hazards.

## 69. Independent exact-reference checks

Reuse the existing TIMED and applicable event-driven reference implementations.

For small generated instances:

- Verify the root witness.
- Verify accepted residual candidates.
- Check feasibility against exact references.
- Check per-world paid-set constraints.
- Check actual resource use.
- Check modeled completion.

Do not equate exact TIMED optimization with unrestricted dynamically controllable uncertain-duration policies.

Report the policy class being compared.

Use mathematical counterexamples where exact-start feasibility is nonmonotone.

Do not assume that earlier or later starts are always feasible merely because a neighboring start time is feasible.

## 70. Offline re-verification

Every committed B9 continuation must produce a replayable verification record.

An independent offline audit must reconstruct the relevant residual problem from:

- Frozen source.
- Frozen plan.
- Immutable history.
- Recorded envelope.
- Current support.
- Actual prefix.
- Candidate continuation.
- Ledger.
- Resource state.

The offline auditor must be able to verify the continuation without trusting the online acceptance flag.

Require all accepted verified continuations to pass offline re-verification.

Exceptional fallback decisions must pass their own hard-budget, causal, and resource safety audit.

Do not label fallback actions as verified continuations when they are not.

## 71. CPU gate exit criteria

The CPU gate passes only when:

- Frozen B8/B7/VTO regression succeeds.
- All mandatory safety counterexamples behave correctly.
- No hard-budget violations occur.
- No causal violations occur.
- No logical resource-capacity violations occur.
- No backdated dispatch is accepted.
- No stale candidate is committed.
- Required obligations are preserved.
- Every accepted continuation independently re-verifies.
- Overruns are explicitly detected and handled.
- The method demonstrates meaningful modeled latency improvement.
- Expenditure protection is preserved under the supported in-envelope test conditions.
- Computational overhead is measured.

Measure per-event verification p50, p90, p95, p99, and maximum.

The proposed engineering target is p99 at most 50 ms on PI.

This is not a hard timing theorem.

Report root preparation separately.

If a sounder production implementation is slower than the preliminary idealized prototype, evaluate whether its remaining improvement is still sufficient.

Do not relax correctness requirements to match the prototype's numerical results.

---

# PART XIII — PRODUCTION READINESS AND PI INFRASTRUCTURE

## 72. Reuse health-grace-v2

The final B8 native campaign required a corrected health supervisor.

The old supervisor paused both replicas after a single missed depth-service probe.

The DA3 handler can temporarily delay health responses while performing successful inference.

The corrected policy requires:

- At least three consecutive failed health observations.
- At least six seconds of sustained unresponsiveness.
- Immediate response to verified process death.
- Explicit handling of genuine inference transport failures.
- Replica-specific admission and recovery.
- Preservation of completed checkpoints.

Reuse the verified health-grace-v2 adapter.

Inspect all native routes to ensure they load the corrected runtime.

This includes:

- Standard main worker.
- Supplementary or controlled contention worker.
- Any new B9 worker entry.
- Detached execution.
- Resume execution.

Do not assume that importing one corrected module ensures every child process inherits it.

Record actual imported module paths and hashes.

## 73. Preflight validation

Before native execution, verify:

- Current GPU availability.
- Existing active processes.
- GPU identity and placement.
- Available disk space.
- Required models and dataset assets.
- Actual service endpoints.
- Service health.
- Process ownership.
- Source revision.
- Native compatibility patch.
- Scientific profile.
- Frozen inventories.
- B9 implementation hash.
- Scoring version.
- Operational adapter version.
- No competing active campaign.

Use existing safe lifecycle managers.

Do not terminate processes that are not owned by this campaign.

Restart only authorized affected services when necessary.

## 74. Checkpointing

Use resumable per-configuration checkpoints.

Every scientific terminal result must be uniquely identified.

On recovery:

- Validate previously completed rows.
- Preserve valid outcomes.
- Reuse them only under compatible frozen bindings.
- Resume unfinished configurations.
- Do not rerun unfavorable scientific results.
- Retain infrastructure-attempt receipts separately.

Require strict merge validation.

A successful execution count is not sufficient without identity and provenance checks.

---

# PART XIV — NATIVE QUALIFICATION

## 75. Freeze the qualification population

Select eight investigations from the original 64-investigation development population.

Use one per dataset.

Use the lexicographically smallest valid frozen `plan_id` per dataset, as proposed by the independent reviewer, unless a genuine pre-existing identity or applicability defect prevents it.

If such a defect exists, document it before native B9 results and apply a deterministic replacement rule.

Do not select based on favorable historical B8 performance or preliminary B9 predictions.

Retain both original operating points.

Record the complete selection rule and inventory hash before the first B9 native run.

This remains a development qualification population.

## 76. Qualification methods

The required six methods are:

1. B3.
2. B6R.
3. B7.
4. Frozen B8.
5. B9.
6. B9-EarlyCommit.

The core qualification contains:

`8 investigations × 6 methods × 2 operating points = 96 configurations`

If VTO-Elastic is scientifically distinct for the frozen comparison, include it as a seventh method.

That adds 16 qualification configurations.

## 77. Matched execution

Within every plan-point block:

- Use the same investigation.
- Use the same original budget.
- Use the same original deadline.
- Use the same declared-world protocol.
- Use the same tool definitions.
- Use the same model settings.
- Use the same scientific timeout semantics.
- Use comparable service conditions.
- Use the same replica.
- Randomize method order using a fixed recorded seed.

Do not cluster all B9 measurements after the baselines.

Do not deliberately warm caches differently for B9.

Use the same artifact and inference caching policy across methods.

Record runtime order and service state for later analysis.

## 78. Freeze engineering qualification gates

Use the following core qualification criteria.

### Integrity

Require zero:

- Hard-budget violations.
- Logical resource violations.
- Causal violations.
- Illegal guard dispatches.
- Backdated actions.
- Stale candidate commits.
- Offline re-verification failures.
- Unclassified exception outcomes.

### Latency improvement

Define a qualification failure-aware latency loss:

- Use evidence-ready time when evidence completes.
- Otherwise use the original deadline plus 10 seconds.

The 10-second quantity is an analytical failure penalty, not an actual observed latency.

Report actual timings and scheduling success separately.

Require at least 50% median paired relative reduction in this failure-aware latency measure against contemporaneous frozen B8.

Use all 16 matched plan-points.

Also require at least 12 of the 16 matched plan-points to have completed evidence under both B8 and B9 with B9 completing evidence sooner.

If fewer than 12 matched points have comparable completed evidence, this gate is not established.

Do not replace difficult qualification investigations.

### Expenditure

Across the 16 B9 plan-points, total committed expenditure must not exceed contemporaneous B8 total expenditure by more than two credits.

Require timing-only execution to introduce no unexplained extra acquisition.

Any additional exceptional recovery acquisition must be separately recorded.

### Scheduling success

B9 must achieve at least:

`B8 joint-success count - 1`

This is an engineering regression tolerance, not a formal statistical noninferiority claim.

### Computation

Require:

- All online computation included in actual latency.
- Per-event verification p99 at most 50 ms as an engineering target.
- At most one `COMPUTE_DELAY_INVALIDATED` B9 configuration.
- Explicit handling of every timing overrun.

Freeze these criteria before native execution.

If an objective metric definition needs correction, make the correction before seeing any B9 native result and document it.

## 79. Qualification failure behavior

If qualification fails:

First identify whether the failure is caused by:

- A correctness defect.
- An implementation defect.
- Infrastructure interruption.
- Unexpected computation overhead.
- Incorrect artifact integration.
- Physical timing behavior.
- Actual scientific underperformance.

For a genuine implementation or operational defect, one documented correction and one repeat of the same qualification population are allowed.

Retain all prior results and attempts.

Do not change:

- Population.
- Scientific deadlines.
- Costs.
- Budgets.
- Duration profile.
- Baselines.
- Qualification thresholds.
- Failure penalty.

Do not repeat a scientifically unfavorable but correctly executed qualification merely to obtain a passing outcome.

If the final qualification cannot establish a meaningful improvement, stop B9 development.

Retain B8 and the modeled elastic study as the final paper evidence.

---

# PART XV — FINAL NATIVE MAIN EVALUATION

## 80. Full contemporaneous development comparison

After passing CPU and native qualification gates, freeze the final B9 method.

Run the complete original 64-investigation population.

Retain all eight datasets and both operating points.

Methods:

- B3.
- B6R.
- B7.
- Frozen B8.
- B9.
- B9-EarlyCommit.

The required main campaign is:

`64 investigations × 6 methods × 2 operating points = 768 configurations`

This is deliberately stronger than the reviewer's reduced 640-configuration proposal because contemporaneous frozen B8 is necessary to directly establish the practical benefit of elastic execution on the full population.

If VTO-Elastic remains distinct, add 128 configurations.

Preserve the previous 768-cell B8 campaign as a separate historical study.

Do not replace its results.

## 81. Experimental ordering

Use deterministic blocked randomization.

Each investigation-point forms a matched block.

Assign the entire block to the same physical replica.

Randomize method order within blocks.

Use a fixed recorded seed.

Balance dataset and mechanism families across replicas.

Keep the original scientific configuration and comparable resource deployment.

Where possible, avoid clustering all difficult investigations or a single method in one temporal region.

Record:

- Replica assignment.
- Block order.
- Method order.
- Worker identity.
- Actual execution time.
- Service health.
- Recovery events.

## 82. Main scientific objectives

The main study should answer:

1. Does B9 substantially reduce actual physical latency relative to B8?
2. Does B9 retain the expenditure benefit over speculative dynamic baselines?
3. Is B9 practically close to the latency of simple non-speculative dispatch?
4. Does the delayed-commitment mechanism remain effective under elastic execution?
5. Does B9 retain acceptable joint scheduling success?
6. Are remaining failures attributable to scheduling, duration overruns, unavailable evidence, or operational conditions?
7. Do the results generalize across the diverse supported benchmark and plan structures?

Do not interpret improvement on one endpoint as universal method superiority.

---

# PART XVI — MODELED AND PHYSICAL MECHANISM STUDIES

## 83. Mandatory modeled stress study

Reproduce and extend the documented stress curve under the final production B9 implementation.

Report:

- Deadline success at every stress level.
- World-complete feasibility.
- Robust investigation-level feasibility.
- Expected expenditure using declared world probabilities.
- Unweighted world-run expenditure as a diagnostic.
- Mean and median completion.
- Necessary speculation.
- Avoided expenditure.
- Envelope exceedances.
- Recovery behavior.
- Computation-inclusive results.

The world-weighted expected objective must not be confused with an unweighted average over world rows.

Cluster statistical summaries by investigation.

Use both operating points.

Preserve the earlier finding that ordinary physical timing conditions may not exercise the robust guarantee.

The stress study should reveal when the guarantee becomes valuable.

## 84. Controlled native duration injection

If the implementation can be qualified safely, perform a small controlled physical stress experiment.

Use the eight qualification investigations and both operating points.

Compare:

- B3.
- B7.
- B9.

This produces:

`8 × 2 × 3 = 48 configurations`

Use the full declared conservative-duration condition.

The injected timing semantics must be shared across methods.

It is not enough to withhold a returned artifact.

The corresponding logical modeled resource occupancy must also remain consistent with the injected duration.

Otherwise, the experiment would not implement the same scheduling model.

Track:

- Natural tool completion.
- Injected observable completion.
- Logical resource-release time.
- Actual physical resource release.
- Effective modeled occupancy.
- Any natural overrun beyond the injected duration.

The injection may emulate conservative execution durations but must not alter action outcomes or tool costs.

Label this study:

**Controlled native latency injection**

Do not present it as naturally observed physical latency.

If consistent observation and resource-occupancy injection cannot be implemented, do not run this study.

Use the exact modeled stress experiment instead.

## 85. Focused component ablation

Use CPU ablations on the complete development population to identify which improvements matter.

Candidate ablations:

- Protected original B8.
- Immediate artifact release only, with protected future dates and required legality checks.
- Immediate release plus verified mandatory-action advancement.
- Immediate release plus verified suffix compression.
- Full final B9.
- Full B9 with optional conditional recertification disabled, if recertification is implemented.
- B9-EarlyCommit.
- VTO-Elastic.

Every ablation must preserve hard-budget, causal, and resource safety.

Do not execute an unsafe ablation natively merely to demonstrate why it is unsafe.

Use verifier rejection and small modeled counterexamples for deliberately invalid candidate rules.

Report:

- Modeled latency.
- Expenditure.
- Joint success.
- Accepted edits.
- Avoided holds.
- Candidate verification time.
- Failed candidate reasons.
- Overrun and recovery outcomes.

If the primary mechanism remains unclear after CPU ablations and time permits, run a small native release-only comparison on the same qualification population.

Freeze its inventory before observing native ablation outcomes.

Do not prioritize this over independent confirmation.

## 86. Reuse existing B8 supplementary evidence

The previous B8 campaign already included:

- G02 physical repetitions.
- G03 serialized resource contention.
- G04 physical mechanism ablations.

Inspect their final actual completion status.

At the earlier evidence cutoff, only 96/480 supplementary configurations were available.

Do not assume the remainder completed.

Retain and analyze any newly completed audited results.

Do not rerun all supplementary B8 experiments automatically.

For B9, prioritize targeted supplementary experiments that answer genuinely new questions.

If additional native B9 repetitions are necessary, predeclare a fixed matched cohort and repetition count.

Use repeated-measures analysis.

Do not count repetitions as independent investigations.

---

# PART XVII — INDEPENDENT CONFIRMATION AND AGENTIC APPLICABILITY

## 87. Independent confirmation is high priority

The main 64-investigation population is extensively exposed development evidence.

Even a successful B9 main experiment remains a development evaluation.

A stronger paper needs an independent population.

Continue the historical exposure reconciliation in parallel with CPU B9 development where possible.

Use the existing four-source reviewed exposure framework:

- Historical main.
- Historical supplementary.
- Development and calibration.
- Other accessed populations.

Include:

- Earlier B7 experiments.
- B8 development.
- Calibration and qualification.
- Pilot populations.
- Previous natural-agent experiments.
- Prior agent-generated plan candidates.
- Rejected candidates where relevant.
- Externally referenced source runs.
- B9 development and qualification.

Distinguish actual scientific access from mechanical enumeration.

Do not bypass unresolved relevant exposure references.

Do not declare independence solely because a sample does not appear in one output directory.

## 88. Historical TIGRIS metadata

No new TIGRIS GPU experiments.

If necessary, use the existing historical transfer workflow with authorized interactive authentication.

Retrieve the actual metadata and referenced artifacts needed to resolve the exposure ledger.

Do not automate or bypass Duo authentication.

Do not transfer model weights or complete image datasets unnecessarily.

Preserve original metadata provenance.

If historical exposure cannot be reconciled in time, report independent confirmation as unavailable.

## 89. Independent population construction

Use the already declared population-selection mechanism, dataset quotas, and seed where their provenance remains valid.

The intended independent population contains:

- 64 investigations.
- Eight per dataset.
- Appropriate representation across the four mechanism families.
- Two original operating points.

Freeze:

- Candidate pool.
- Exclusion ledger.
- Selection seed.
- Selected identities.
- Source revisions.
- Plans.
- Method inventory.
- Statistical protocol.

Do not inspect or tune against the independent outcomes before the final algorithm is frozen.

## 90. Independent native methods

The recommended independent comparison is:

- B3.
- B7.
- B9.
- B9-EarlyCommit.

Workload:

`64 × 4 × 2 = 512 configurations`

If VTO-Elastic remains scientifically distinct, include it when necessary to support the intended claims.

The independent study should reproduce:

- The acquisition-expenditure comparison.
- The practical latency comparison.
- The delayed-commitment mechanism.

Do not change the method based on the main development outcomes before running the independent study.

If the independent comparison fails to reproduce the development findings, report that result.

## 91. Agent-generated applicability

The original historical G05 parent population contained:

- 144 frozen candidates.
- 34 eligible conditional plans.

Recover this exact archive if feasible.

Do not regenerate it under the old name.

If its source and eligibility records are recovered, consider a bounded B9 applicability route using the original conditional-plan contract.

Do not claim general autonomous-agent applicability from fixed declared investigations alone.

The earlier G06/G07 routes supported historical B0–B7 methods but lacked qualified B8 integration.

Do not build an entirely new natural-agent framework in this final cycle.

If the existing architecture permits a small, correct, qualified B9 integration, document it as an optional extension.

Otherwise, retain the earlier historical applicability evidence with explicit method-version limitations.

The final paper may legitimately evaluate scheduling of declared conditional visual investigations.

It must describe that setting accurately.

---

# PART XVIII — STATISTICAL PROTOCOL

## 92. General statistical requirements

Freeze the statistical analysis before the final native evaluation.

Use the investigation as the primary paired statistical unit.

Both operating points are repeated observations within one investigation.

Physical repetitions are repeated measurements, not independent new samples.

World-level modeled records are not independent benchmark investigations.

Report:

- Wins.
- Losses.
- Ties.
- Sample sizes.
- Effect sizes.
- Confidence intervals.
- Missing or unscorable outcomes.
- Exact endpoint definitions.

Do not equate absence of statistical significance with equivalence.

Do not change endpoints after observing outcomes.

## 93. H1 — Acquisition expenditure against B7

Primary expenditure hypothesis:

B9 consumes less irreversible acquisition expenditure than B7.

For each investigation, aggregate the two operating-point committed expenditures.

Define the paired difference:

`X_j = total_credits_B9_j - total_credits_B7_j`

Use a paired exact two-sided sign test.

A favorable result requires a negative direction.

Report:

- Cheaper investigations.
- More expensive investigations.
- Ties.
- Exact p-value.
- Investigation-level effect size.
- Paired confidence interval.
- Mean and median expenditure differences.

Use unconditional expenditure across scientific terminal configurations.

Also report joint scheduling success and completed evidence obligations.

A lower expenditure result caused by prematurely failing and doing less work must not be described as an unequivocal efficiency benefit.

Common-success expenditure is a secondary diagnostic.

## 94. H2 — Practical latency noninferiority against B3

B3 is the strong inexpensive and fast reference.

Use a prespecified failure-aware latency loss.

For the full statistical study, define:

- Evidence-ready latency when joint scheduling success is achieved.
- Original deadline plus 10 seconds otherwise.

The penalty is an analytical convention, not a measured latency.

For each investigation, average the two paired operating-point loss differences:

`Y_j = mean(failure_aware_loss_B9 - failure_aware_loss_B3)`

Use a prespecified practical median-difference noninferiority margin of 0.5 seconds.

Test the median-type claim using a one-sided exact sign-based analysis relative to that margin.

Treat values exactly at the margin conservatively.

Use an appropriate one-sided confidence bound derived consistently with the chosen procedure.

Use a one-sided significance level of 0.025 for this noninferiority endpoint.

Report the exact estimand and test implementation.

Do not substitute a signed-rank location interpretation for a general median claim without verifying the necessary assumptions.

Report ordinary evidence-ready and answer-ready timing separately.

Include a descriptive sensitivity analysis to the analytical failure penalty.

Do not describe penalized latency as measured wall-clock latency.

## 95. H3 — Delayed-commitment mechanism

Compare B9 against B9-EarlyCommit.

Preserve the earlier E2 hierarchy:

First compare the investigation-level count of joint successes across both operating points.

If tied, compare unnecessary acquisition expenditure on matched common-success configurations.

If tied again, retain a tie.

Use the exact paired sign test.

Report:

- Investigation-level wins, losses, and ties.
- Exact p-value.
- Total committed-credit difference.
- Unnecessary-credit difference.
- Actual commitment timing contrasts.
- No-contrast controls.
- Cases where the original intervention was not realized.
- Success differences.

Do not count a timing intervention that never actually occurs as proof of the mechanism.

The full frozen population remains the primary comparison.

Contrast-specific analyses are mechanism diagnostics unless explicitly prespecified otherwise.

## 96. Multiplicity and interpretation

Use a prespecified fixed-sequence testing procedure:

1. H1.
2. H2.
3. H3.

Use the appropriate predeclared significance levels and direction requirements.

Formal positive claims follow the sequence.

If an earlier hypothesis does not pass, report later results descriptively, without claiming they passed the confirmatory gatekeeping procedure.

Report all raw results regardless of the sequence outcome.

Apply the same locked procedure to the independent study, if completed.

Do not combine the development and independent populations into one sample merely to obtain significance.

# CONTINUATION — BICAS-VL FINAL AUTONOMOUS RESEARCH DEVELOPMENT AND ICAPS 2027 RELEASE AUTHORIZATION

# PART XVIII — STATISTICAL PROTOCOL (CONTINUED)

## 97. Major secondary comparison: B9 versus B8

The direct contemporaneous comparison between B9 and frozen B8 is essential.

The principal practical motivation for B9 is that B8 constructs a verified information-aware acquisition policy but executes it with excessive conservative waiting.

The final evaluation must establish whether B9 solves that problem under actual physical execution.

Compare B9 and B8 using:

- Identical investigations.
- Identical operating points.
- Identical budgets.
- Identical deadlines.
- Identical duration profiles.
- Identical backbone and tool services.
- Identical acquisition costs.
- Identical conditional obligations.
- Comparable physical execution conditions.

For every matched investigation-point, compute:

- Evidence-ready latency difference.
- Answer-ready latency difference.
- Failure-aware latency difference.
- Total committed expenditure difference.
- Unnecessary expenditure difference.
- Joint scheduling success difference.
- Evidence-completion difference.
- Native answer correctness difference where scorable.
- Witness invalidation difference.
- Computation overhead difference.

Aggregate paired effects at the investigation level.

Report:

1. Absolute latency reduction in seconds.
2. Relative latency reduction.
3. Mean and median paired differences.
4. Investigation-level confidence intervals.
5. Faster, slower, and tied configurations.
6. Faster, slower, and tied investigations.
7. Common-success latency.
8. Failure-aware latency over the complete population.
9. Acquisition expenditure preserved or changed.
10. Cases in which B9 performs worse than B8.

Use the failure-aware endpoint as the principal secondary comparison.

The ordinary common-success latency comparison is useful but must not be the only evidence, because selecting successful executions can hide failure-related regressions.

Do not require B9 to outperform B8 on every individual physical execution.

Physical tool durations, service conditions, and execution interference can vary.

Instead, establish whether the overall paired improvement is substantial, reproducible, scientifically meaningful, and consistent with the proposed mechanism.

## 98. Resolve the failure-aware latency definition before qualification

Section 78 originally describes the engineering qualification endpoint using evidence completion.

Sections 94 and 97 use joint scheduling success.

These definitions must be made consistent before the first native B9 measurement.

Use the following primary failure-aware latency loss for both qualification and final evaluation:

- If evidence completes, the original evidence deadline is satisfied, and the hard budget is respected, use the actual evidence-ready latency.
- Otherwise, assign the original evidence deadline plus 10 seconds.

This ensures that a late or unsuccessful execution cannot appear artificially preferable merely because it produced partial evidence quickly.

The penalty is an analytical convention.

It is not an actual observed wall-clock duration.

For the qualification comparison, compute the paired relative reduction as:

`(B8_loss - B9_loss) / B8_loss`

Use all 16 matched plan-points.

Require the previously specified median reduction of at least 50%.

The separate requirement of at least 12/16 faster configurations with completed evidence under both methods remains applicable.

Report ordinary evidence-ready latency and answer-ready latency separately.

For the final statistical analysis, include descriptive sensitivity to alternative failure penalties, such as:

- Deadline plus 0 seconds.
- Deadline plus 5 seconds.
- Deadline plus 10 seconds.
- Deadline plus 20 seconds.

The primary penalty remains 10 seconds.

Do not select whichever penalty produces the most favorable conclusion.

Document this clarification in the protocol freeze before native qualification.

## 99. Statistical significance levels and testing implementation

Complete the fixed-sequence testing protocol defined in Section 96.

Use:

- H1: two-sided exact paired sign test, significance level 0.05, with the observed effect required to favor B9.
- H2: one-sided exact sign-based noninferiority test, significance level 0.025.
- H3: two-sided exact paired sign test, significance level 0.05, with the observed effect required to favor B9.

For H1 and H3:

- Report the total number of investigations.
- Report wins, losses, and ties.
- State the number of non-tied investigations entering the exact test.
- Do not silently treat tied investigations as independent evidence favoring either method.

For H2:

- Use the investigation-level paired failure-aware latency difference.
- Compare the difference against the prespecified 0.5-second practical margin.
- Treat differences equal to the margin conservatively as not supporting noninferiority.
- Use the exact binomial calculation appropriate to the stated sign-based estimand.
- Report the corresponding one-sided confidence bound.
- Clearly distinguish a median-type noninferiority statement from a mean noninferiority statement.

Implement statistical unit tests with small cases for which the correct exact probabilities can be calculated independently.

Include tests for:

- All wins.
- All losses.
- All ties.
- A single non-tied observation.
- Many ties.
- Differences exactly at the noninferiority margin.
- Missing matched configurations.
- Incorrectly duplicated operating points.

Do not interpret an incomplete matched population as a completed statistical test.

The fixed-sequence procedure governs formal positive claims.

Every endpoint must still be reported, regardless of whether an earlier endpoint passes.

For the exposed development population, describe these as prespecified analyses of the frozen B9 development evaluation, not as independent confirmatory evidence.

Apply the locked protocol separately to the independent population if that population is successfully established.

## 100. Joint scheduling success and practical safeguards

Acquisition expenditure cannot be interpreted independently of successful task execution.

For each method, report:

- Evidence-complete configurations.
- Evidence-deadline-compliant configurations.
- Budget-compliant configurations.
- Joint scheduling successes.
- Native correct answers.
- Joint correct-answer-and-scheduling successes.
- Partial outcomes.
- Scientific tool failures.
- Infrastructure interruptions.

For every B9 comparison, report paired joint-success differences.

Use investigation-level clustering because each investigation contains two operating points.

If proposing a formal joint-success noninferiority statement, freeze a justified margin and statistical procedure before native evaluation.

Do not infer noninferiority merely because the difference is statistically nonsignificant.

The qualification allowance of one fewer success across 16 matched points is an engineering gate, not a formal population-level noninferiority result.

A positive expenditure result accompanied by materially worse scheduling success must be described as a trade-off, not unconditional efficiency improvement.

## 101. Effect sizes and uncertainty intervals

In addition to hypothesis tests, report practical effect sizes.

For paired expenditure:

- Absolute credits saved.
- Percentage reduction relative to the comparison method.
- Mean investigation-level paired difference.
- Median investigation-level paired difference.
- Distribution of paired differences.

For paired latency:

- Absolute seconds saved.
- Relative reduction.
- Common-success improvement.
- Failure-aware improvement.
- Tail latency.
- p50, p90, p95, and maximum.

For scheduling success:

- Absolute percentage-point difference.
- Matched discordant outcomes.
- Investigation-clustered uncertainty interval.

Use a reproducible paired bootstrap where appropriate.

Resample complete investigations, retaining their operating points and corresponding method records together.

Use at least 10,000 bootstrap replicates for the final inexpensive statistical analysis, with a frozen random seed.

If using dataset-stratified resampling, document the resulting estimand and retain the dataset structure.

Do not treat 128 method configurations as 128 independent investigations.

Do not treat repeated physical runs or multiple possible worlds as independent benchmark questions.

When the number of genuinely informative investigations is small, acknowledge the resulting uncertainty.

## 102. Dataset-level and mechanism-level analysis

The final method should operate generically.

However, an aggregate improvement can conceal important heterogeneity.

Produce separate descriptive summaries for:

- All eight datasets.
- Each operating point.
- Mechanism families.
- Resource-capacity conditions.
- Tool families.
- Dependency depth.
- Number of worlds.
- Number of conditional acquisitions.
- Amount of available early-completion slack.
- Verified timing-contrast cases.
- No-contrast controls.
- Envelope-retaining configurations.
- Envelope-violating configurations.
- Evidence-complete and evidence-incomplete configurations.

The final population remains fixed.

These subgroup analyses are for understanding mechanisms and generality.

Do not use them to remove difficult populations or redefine the primary endpoint.

Avoid strong subgroup superiority claims when the subgroup contains too few independent investigations.

Report both favorable and unfavorable results.

If B9 performs well in one scheduling structure but poorly in another, investigate and explain the structural reason.

Do not conceal the limitation behind a favorable overall mean.

## 103. Reproduce the historical B8 statistical results

Before producing new B9 conclusions, independently regenerate the original B8 results from the frozen native raw records.

Reproduce:

- All six method summaries.
- All 768 scientific configuration identities.
- E1, E2, and E3.
- Original exact sign-test probabilities.
- Original Holm-adjusted probabilities.
- Original expenditure comparisons.
- Witness-status distributions.
- Original timing-contrast and no-contrast analyses.
- Dataset-level scheduling outcomes.

The original scoring defect must be handled through separate versioned corrected outputs.

Do not overwrite the original published or archived statistics.

The final B8-to-B9 report should explicitly distinguish:

1. Historical B8 results.
2. Corrected historical scoring results.
3. Contemporaneous B8 results from the B9 campaign.
4. New B9 development results.
5. New independent confirmation results, if available.

Differences between historical and contemporaneous B8 must be investigated, not automatically attributed to B9.

Potential explanations include service variation, caching, execution order, environmental drift, or genuine differences in physical action duration.

Preserve those distinctions.

---

# PART XIX — CONNECTING THE MATHEMATICS TO THE EXPERIMENTAL PERFORMANCE

## 104. Establish a coherent scientific contribution

The final paper should not appear to be a collection of disconnected mathematical deductions, optimization routines, and systems experiments.

The intended scientific connection is:

1. Information separation determines when the agent can distinguish possible worlds.
2. Temporal and resource constraints determine when acquisitions must be committed.
3. When information cannot arrive before a necessary commitment, an acquisition may be forced.
4. A verified root witness establishes the acquisition and deadline protection available under the declared model.
5. Information-protected elastic execution removes unnecessary conservatism without abandoning those acquisition constraints.
6. Modeled stress and physical experiments test the resulting expenditure–latency–feasibility trade-off.

Every final experiment should answer a specific question in this chain.

Do not add experiments simply to increase the experiment count.

Do not claim that generic verification is itself our novel mathematical contribution.

The specific theoretical characterizations and acquisition-forcing deductions must carry their own scientific significance.

## 105. Develop the final verified-continuation theorem

Prepare a precise mathematical statement for the new B9 execution mechanism.

Suggested theorem name:

**Verified Information-Protected Continuation Preservation**

The theorem should explicitly define:

- Initial conditional scheduling instance.
- Verified root witness.
- Possible-world support.
- Observable execution history.
- Immutable commitment prefix.
- Irreversible acquisition ledger.
- Resource occupation.
- Completed observations.
- Remaining conditional obligations.
- Declared unfinished-action duration bounds.
- Valid residual continuation.
- Accepted timing transformation.
- Information-protection relation.
- Exceptional execution state.

The theorem must explain what is preserved when a verified continuation is replaced with another independently verified continuation.

At minimum, establish the appropriate model-relative implications concerning:

- Required obligations.
- Hard acquisition budget.
- Renewable capacity.
- Conditional legality.
- Nonanticipative execution.
- Original deadline.
- Per-world acquisition expenditure.

Do not assume the result holds merely because each candidate is called verified.

Demonstrate that the verifier's residual representation corresponds to the actual history.

The key mathematical issue is whether the local continuation can be composed with the immutable prefix without introducing an invalid global execution.

Prove that composition under explicit assumptions.

## 106. Required proof structure

Organize the proof around the following obligations.

### P1 — Prefix preservation

A continuation replacement cannot modify earlier commitments, their charges, observed outcomes, or already occupied resources.

### P2 — Support consistency

The remaining world support contains the worlds consistent with the observations available at the decision epoch.

No world may be removed using hidden future information.

### P3 — Residual obligation preservation

Every required obligation in every compatible world is either already legally satisfied or remains represented in the verified continuation.

### P4 — Resource composition

Historical and running resource occupation is compatible with future scheduled occupation.

Do not verify only the unstarted suffix while ignoring currently running work.

### P5 — Budget composition

Previously committed expenditure plus future expenditure remains within the original hard budget.

Include retries and failed paid attempts wherever applicable.

### P6 — Conditional legality

The policy may dispatch only actions that remain legal under the observed history and declared speculation semantics.

An unresolved guard must not be confused with a known-false guard.

### P7 — Nonanticipative replacement

The continuation-selection rule depends only on observable history.

Two executions with identical observable histories must not obtain different decisions because of hidden outcomes.

### P8 — Information protection

Accepted elastic transformations preserve the specified relationship between pending speculative commitments and relevant unresolved information.

### P9 — Timing preservation

The verified continuation respects the original deadline under the stated duration and dispatch assumptions.

### P10 — Inductive execution

Repeated continuation replacements preserve the stated invariants until successful termination or an explicitly detected assumption violation.

When an assumption is violated, the theorem no longer guarantees the original physical outcome.

The runtime must enter its declared exception path.

## 107. Distinguish feasibility from optimization

A verified continuation is not necessarily an optimal continuation.

The final B9 algorithm performs bounded candidate construction and verification.

It may preserve a model-relative expenditure or completion bound without finding the globally best possible residual policy.

Therefore:

- Do not claim global residual optimality.
- Do not claim unrestricted dynamic controllability.
- Do not claim completeness of the candidate transformation set.
- Do not claim that rejected candidates establish global infeasibility.
- Do not claim that a bounded timeout proves impossibility.

If the algorithm retains an incumbent because no improvement was verified, say exactly that.

If the original structural theorem provides a necessary acquisition or valid lower bound, distinguish that theorem from the runtime's heuristic candidate selection.

## 108. Formalize information protection carefully

The proposed probe-to-purchase lead is:

`lead(p, g) = start(g) - start(p)`

This is useful in the supported direct-guard model.

But preserving this start-time lead alone does not establish every desirable physical or information-theoretic property.

Consider:

- Actual observation adoption may occur after physical tool completion.
- Artifact processing may delay legal availability.
- Another action may interfere with the informative probe.
- A relevant observation may depend on multiple predecessor actions.
- Duration may change with resource interference.
- The protected executor may terminate before purchasing future optional work.

Therefore, explicitly define which information relationship is protected.

For supported cases, consider:

- Probe start.
- Probe conservative completion.
- Actual observation availability.
- Acquisition commitment.
- Relevant information-separation boundary.

Prove the applicable lead-preservation result under its exact assumptions.

For unsupported information structures, conservatively refuse to advance unresolved speculative commitments.

Do not generalize a direct-guard result to arbitrary conditional policy models without a proof.

## 109. Root-relative acquisition protection

The primary safe theoretical comparison is against the certified root or current valid incumbent.

For each compatible world, verify that a timing-only edit does not introduce acquisitions outside the permitted paid set.

Where applicable, establish:

`elastic_paid_set(w) ⊆ root_paid_set(w)`

This statement must include the already incurred immutable commitments.

It must also distinguish logical acquisition identities from physical attempt identities.

A retry may introduce an additional paid attempt even if it corresponds to the same logical action.

Do not claim root-relative set containment across recovery behavior unless that behavior is covered by the proof.

The stronger statement that B9 always spends no more than actual protected B8 execution requires additional assumptions.

The counterexample involving early termination and optional unguarded work demonstrates why this stronger conclusion does not follow automatically.

Retain that counterexample in the formal proof notes and executable tests.

## 110. Human mathematical review packet

Prepare a dedicated proof-review package.

It must contain:

- The exact theorem statement.
- Definitions.
- Assumption register.
- Proof.
- Lemmas.
- Relationship to existing BICAS-VL theorems.
- Counterexamples to stronger unsupported statements.
- Verifier-to-model correspondence.
- Executable verification tests.
- Remaining limitations.
- Claims that have not been proved.

Include the earlier Phase 3 and Phase 4 theorem register where relevant.

Do not mark human proof review as completed unless a qualified human researcher has actually performed it.

Automated verification, exact references, SMT results, and independent coding-agent checks are valuable but do not replace human review of the general theorem.

---

# PART XX — ADDITIONAL SCIENTIFIC EXPERIMENTS AND GENERALITY

## 111. Build a final research-question-to-experiment matrix

Before full execution, create a machine-readable matrix mapping every planned study to its scientific purpose.

At minimum include:

| Research question | Required evidence |
|---|---|
| Does the original mathematical characterization hold? | Existing proofs and exact-reference checks |
| Can resource contention force irreversible acquisitions? | W01 and capacity-conditioned reference experiments |
| Does delayed commitment avoid unnecessary expenditure? | Historical E2 and new B9-EarlyCommit comparison |
| Can verified execution exploit early completion? | CPU elastic validation and B9/B8 native comparison |
| Does verified protection matter near binding deadlines? | Full modeled duration-stress study |
| Does the protection mechanism transfer to real tool execution? | Controlled native stress, if qualified |
| Is the method safe under timing deviations? | Overrun, stale-witness, and fallback tests |
| Does it operate across diverse supported workloads? | Eight-dataset and generic structural evaluation |
| Is the benefit attributable to BICAS-VL-specific structural reasoning? | VTO-Elastic equivalence or matched comparison |
| Does the observed effect generalize beyond exposed development data? | Independent confirmation, if qualified |

For each study, record:

- Required or optional.
- Existing reusable evidence.
- New execution required.
- Population.
- Method inventory.
- Scientific endpoint.
- Correctness audit.
- Expected output files.
- Stop or skip condition.

This matrix should prevent both missing essential experiments and unnecessary repetition.

## 112. Add a direct theory-to-execution mechanism study

This is an important addition to strengthen the research narrative.

The modeled stress experiment demonstrates the value of the verified policy, but aggregate deadline success alone does not explain exactly how our mathematical deductions relate to physical commitment decisions.

Construct a focused mechanism study using existing exact scheduling instances, frozen visual investigations, and the W01-style contention examples.

Identify, before evaluating outcomes:

1. Cases where early information is sufficient to avoid a speculative acquisition.
2. Cases where resource contention delays the information.
3. Cases where a deadline makes the acquisition necessary before information arrives.
4. Cases where additional capacity restores the opportunity to wait.
5. Cases where elastic execution creates additional practical slack without weakening commitment protection.
6. Cases where no legal elastic transformation is beneficial.

For each case, produce an event-level explanation containing:

- Relevant world pair.
- Information-separation event.
- Applicable mathematical necessary-start or acquisition-forcing deduction.
- Resource conflict.
- Verified root commitment time.
- Actual or modeled observation time.
- Accepted B9 timing transformation.
- Final irreversible expenditure.
- Deadline outcome.

Do not artificially select only cases in which B9 succeeds.

Select mechanism categories from the model structure and retained theorem instances, not from final observed outcomes.

The purpose is to show a concrete causal connection between the theory and the scheduling behavior.

## 113. Capacity and deadline sensitivity

Reuse the existing capacity-conditioned experiment infrastructure.

Do not change the frozen principal native operating points.

Separate modeled sensitivity experiments may vary declared model parameters according to a frozen design.

Evaluate the supported scheduling behavior across:

- Renewable capacity one.
- Renewable capacity greater than one.
- Shared-resource contention.
- Distinct resource pools.
- Tight but feasible deadlines.
- Relaxed deadlines.
- Infeasible deadlines.
- Tight budgets.
- Relaxed budgets.

Where appropriate, use existing C06 sensitivity populations and exact-reference instances.

Report:

- Information-separation changes.
- Forced-acquisition changes.
- Expected expenditure.
- Necessary speculation.
- Verified feasibility.
- Actual modeled deadline success.
- Elastic timing benefit.
- Lower-bound and feasible-incumbent relationships.

The theoretical expectation is not that B9 always purchases fewer actions.

When deadlines tighten or contention prevents timely observation, additional purchases may be necessary.

Demonstrating this transition is scientifically more valuable than showing uniformly favorable aggregate numbers.

Distinguish changes in the modeled root policy caused by different declared parameters from B9's runtime adaptation of a fixed root witness.

## 114. Small exact-reference study for generic instances

Use the existing exact-reference machinery to validate B9 on small instances whose scheduling structure is not tied to a specific visual benchmark.

Include both:

- Existing retained exact instances.
- Newly generated development instances using the same supported mathematical contract.

Where feasible, enumerate small duration choices, outcomes, and event orders.

Test:

- Feasible root witnesses.
- Infeasible instances.
- Optional purchases.
- Forced purchases.
- Multiple information sources.
- Competing resource demands.
- Alternative legal continuations.
- Early termination.
- No-benefit negative controls.
- Simultaneous observations and commitments.
- Mixed in-envelope durations.

The exact solver should operate independently of the B9 candidate generator.

Do not use the same scheduling implementation to generate a result and certify its own correctness.

For each disagreement, preserve the complete minimal counterexample.

Investigate whether the cause lies in:

- The theorem.
- The model representation.
- The exact reference.
- The residual adapter.
- The online policy.
- The comparison semantics.

If a mathematical error is discovered, correct the claim and implementation transparently.

Do not weaken the exact-reference checker merely to accept the proposed method.

## 115. Broader structural applicability audit

The claim of generality must be grounded in the supported model class, not merely the number of datasets.

Build a coverage report showing which of the following structures are exercised:

- One and multiple informative probes.
- One and multiple conditional acquisitions.
- Different world counts.
- Shared observation prefixes.
- Disjoint and shared resources.
- Independent actions.
- Dependent actions.
- Long and short action chains.
- Resource-constrained information separation.
- Optional insurance acquisitions.
- Multiple possible termination times.
- Early observation.
- Late observation.
- No observation before a required commitment.
- Running speculative work after a guard resolves false.
- Legal cancellation of uncommitted reservations.
- Failed evidence acquisitions.
- Retry behavior.

For every unsupported structure, state the limitation.

Do not claim applicability to arbitrary scheduling or unrestricted agents unless supported by the model and implementation.

A well-defined supported class with rigorous correctness is preferable to an excessively broad but unverified claim.

## 116. Preserve and complete relevant existing CPU studies

The previous B8 campaign contained additional CPU analyses, including:

- C03: modeled companion configurations.
- C05: structural candidate ordering and post-search comparisons.
- C06: budget/deadline sensitivity.
- C09: replay fidelity.
- C12: synthetic scalability.
- C13: statistical analysis.
- C14: commitment mechanism analysis.
- C15: dataset and family analysis.
- C16: reproducibility auditing.

Determine their actual completion status from current files.

Do not infer completion from the existence of a launcher.

Reuse completed audited results whose scientific meaning remains unchanged.

Prioritize completing the analyses that materially strengthen the final paper.

In particular:

### C05 — Structural contribution

Complete or analyze the existing matched structural comparisons where feasible.

Measure candidate counts, time-to-first-verified solution, search effort, certified bounds, and any actual pruning.

If structural guidance produces no benefit, retain that negative result.

Do not initiate a new large structural optimizer solely to obtain favorable C05 outcomes.

### C06 — Sensitivity

Use the existing parameter sensitivity structure to explain when the information-aware mechanism becomes relevant.

### C09 — Replay fidelity

Distinguish retrospective measured-duration replay from prospective prediction.

Do not describe retrospective fidelity as demonstrated prospective physical accuracy.

### C12 — Scalability

Report the supported scalability limits of the existing algorithm.

Do not claim improved asymptotic complexity from a small empirical runtime improvement.

### C13–C16 — Analysis and reproducibility

Complete these using the final frozen evidence.

Where an old study is incomplete and unnecessary for the final claims, mark it deferred with an explanation.

## 117. Optional focused B9 resource-contention comparison

The earlier G03 B8 experiment used a qualified serialized resource-contention condition.

This is not equivalent to a dedicated physical GPU topology.

Inspect its final actual results.

If the completed evidence and CPU studies are insufficient to establish that B9 preserves its mechanism under contention, consider a small additional native study.

Use a predeclared stratified subset containing diverse conditional structures.

Suggested methods:

- B3.
- B7.
- B8.
- B9.

Compare matched normal and serialized resource conditions.

Retain the original costs, budgets, deadlines, and declared workload semantics where the comparison is valid.

Clearly distinguish changes in logical modeled capacity from changes in physical hardware placement.

Do not introduce unauthorized GPU deployments.

If a new capacity condition requires a scientifically different timing model, freeze and explain that model before execution.

Do not present different topology measurements as directly interchangeable.

This study is optional and lower priority than the complete main comparison and genuine independent confirmation.

## 118. Optional native repetitions

Native tool latency varies.

If the final qualification indicates substantial run-to-run variance, targeted repetitions may be useful.

Use a fixed subset selected independently of B9's favorable or unfavorable outcomes.

Keep:

- Investigation identities.
- Operating points.
- Method inventory.
- Repetition counts.
- Randomization procedure.
- Statistical analysis.

The same investigation must remain the clustering unit.

Do not use repeated runs as a mechanism for replacing unfavorable scientific outcomes.

Every completed repetition must be retained.

Do not continue adding repetitions until significance appears.

This study is optional.

The previous B8 G02 evidence should be reused where appropriate.

## 119. Final agentic applicability assessment

The paper is motivated by vision-language agents.

Therefore, provide an explicit assessment of how the scheduler integrates with the actual vision-language tool ecosystem.

Establish:

- Which conditional plans are declared before execution.
- Which observations are produced by actual tools.
- Which scheduling decisions are autonomous.
- How tool artifacts are adopted.
- How the final model answer uses the acquired evidence.
- Which parts remain fixed by the experimental harness.
- Which parts have been validated on naturally generated plans.
- Which parts have only been validated on declared investigations.

If the original G05 frozen generated-plan archive is recovered, use its actual eligibility information.

Report the denominator of all generated candidates, not merely the eligible subset.

Do not claim that B9 solves unrestricted natural-agent planning if only fixed declared investigations were evaluated.

Do not change the agent's underlying visual objective merely to obtain a higher plan-declaration rate.

If broader agentic integration cannot be completed within this final cycle, make the paper's empirical scope explicit.

That limitation is scientifically preferable to introducing a new unrelated agent-development project.

---

# PART XXI — IMPLEMENTATION QUALITY AND INDEPENDENT AUDIT

## 120. Maintain a clean implementation architecture

The final B9 implementation must be integrated into the existing repository.

Do not leave the final method as an isolated proof-of-concept script.

The prototype is valuable as an independent reference.

The production method should use the existing:

- Plan schema.
- Policy registry.
- Native execution harness.
- Tool interfaces.
- Resource ledger.
- Budget ledger.
- Result schema.
- Experiment runner.
- Audit framework.
- Checkpointing system.

Prefer a small, clearly isolated B9 policy and execution module where practical.

Do not introduce extensive unrelated refactoring.

Make the implementation understandable to an independent reviewer.

Document:

- Public policy entry points.
- Root witness construction.
- Residual history construction.
- Candidate-generation rules.
- Independent verification.
- Runtime adoption.
- Exceptional recovery.
- Trace emission.
- Offline audit.

## 121. Separate the scheduler from the simulator's hidden information

The simulator necessarily has access to:

- The realized world.
- Future simulated durations.
- Simulated action outcomes.

The scheduler must not.

Enforce this separation architecturally.

Where practical, make the scheduler accept only an explicit observable-state object.

The simulator should reveal future information through legitimate events.

The native runtime should use the same decision semantics.

Add tests that deliberately change hidden future information while keeping the observable history identical.

Verify that the scheduler makes the same decisions.

Inspect all candidate-selection code for direct or indirect access to:

- Realized-world index.
- Future duration vector.
- Future tool outcomes.
- Benchmark ground-truth answers.
- Final success labels.
- Historical favorable action choices.

Any such information must remain inaccessible to the online decision logic unless it has become legitimately observable under the model.

This requirement is mandatory.

## 122. Verify actual commitments, not only planned commitments

A candidate may be verified correctly but executed incorrectly.

The offline audit must check actual execution.

For each committed action, reconstruct:

- Whether it was legal at the actual commitment epoch.
- Whether the necessary resources were available.
- Whether the hard budget permitted the charge.
- Whether required artifacts were available.
- Whether the guard was unresolved, satisfied, or contradicted.
- Whether the current witness permitted that commitment.
- Whether the dispatch occurred within its supported timing contract.
- Whether the continuation certificate was still current.
- Whether the action was actually charged.
- Whether the action later succeeded, failed, or became unnecessary.

Where a certificate was invalidated before commitment, verify that the action was correctly classified as exceptional recovery rather than certified execution.

Do not certify physical execution merely because the planned witness passed verification.

## 123. Accounting consistency

Independently reconcile:

1. Action commitment events.
2. Attempt identities.
3. Acquisition charges.
4. Reserved expenditure.
5. Released reservations.
6. Total committed expenditure.
7. Unnecessary expenditure.
8. Required evidence.
9. Tool result adoption.
10. Final outcome.

The following must hold:

- Every charged acquisition has an attributable commitment.
- Every paid retry is charged according to the original cost model.
- Every charge appears exactly once.
- Released reservations do not refund committed expenditure.
- Already committed actions remain in the ledger.
- Unnecessary expenditure is evaluated against the realized required-obligation definition.
- Actual charges never exceed the hard budget.

The scheduler must not use retrospective unnecessary-expenditure labels to make online decisions.

Those labels are evaluation outputs only.

## 124. Resource consistency

Independently reconstruct the logical resource timeline.

For every interval and resource:

- Verify occupied capacity.
- Verify action admissions.
- Verify release events.
- Verify worker assignment.
- Verify overlapping actions.
- Verify per-worker constraints where applicable.

Check that the recorded actual occupancy does not exceed the declared logical resource capacity.

For controlled latency injection, separately reconstruct:

- Actual physical occupancy.
- Injected logical occupancy.

Do not conflate them.

If actual service-side contention is not fully observable, state that limitation.

Do not claim complete physical resource verification beyond what the instrumented system can establish.

## 125. Trace and certificate schema

Each native B9 result should contain or reference a complete trace with:

- Configuration identity.
- Plan identity.
- Dataset identity.
- Operating point.
- Method identity.
- Realization seed or protocol.
- Scientific source hash.
- Runtime adapter hash.
- Duration-profile hash.
- Scorer hash.
- Hardware fingerprint.
- Initial witness identity.
- Initial witness verification result.
- Immutable history versions.
- Candidate continuation identities.
- Candidate verification results.
- Accepted and rejected timing edits.
- Information-protection checks.
- Per-world paid-set checks.
- Per-world modeled completion checks.
- Verification timing.
- Stale-candidate events.
- Actual commitment events.
- Artifact-ready events.
- Observation adoption events.
- Resource occupancy and release.
- Duration overruns.
- Recovery decisions.
- Actual expenditure.
- Evidence completion.
- Deadline outcome.
- Final model answer.
- Scoring result or unscorable reason.

Use stable schema versions.

Avoid recording unnecessary large image or depth payloads in every trace when checksum-addressed references are sufficient.

Preserve enough information to reproduce scientific decisions and verify result integrity.

## 126. Independent auditor design

The auditor should not merely read a field such as `verified: true`.

It must reconstruct and check the actual scientific conditions.

Implement independent audit paths for:

- Population completeness.
- Method matching.
- Scientific provenance.
- Immutable history.
- Conditional legality.
- Nonanticipativity.
- Resource capacity.
- Hard budget.
- Candidate verification.
- Timing contract.
- Exception classification.
- Statistical inputs.
- Scoring validity.

Where possible, write the auditor using code paths distinct from the candidate generator.

Shared mathematical primitives are acceptable where justified.

Avoid circular self-certification.

Create deliberately corrupted test records and ensure the auditor rejects them.

Examples:

- Altered paid cost.
- Missing commitment event.
- Duplicate result identity.
- Changed deadline.
- Changed budget.
- Modified witness.
- Missing compatible world.
- Backdated action.
- Invalid resource overlap.
- Illegal guard dispatch.
- Stale certificate.
- Incorrect score.
- Missing method from a matched block.

A passing audit should mean scientific integrity, not necessarily favorable performance.

Do not treat a failed performance gate as a corrupted scientific record.

These are separate concepts.

---

# PART XXII — AUTONOMOUS DEVELOPMENT AND FAILURE-DRIVEN IMPROVEMENT

## 127. Operate as an intelligent research collaborator

This section is especially important.

The researcher is explicitly authorizing you to reason beyond the literal implementation recipe.

You are not expected to blindly implement every suggested transformation if the actual repository, mathematical model, or experimental evidence indicates that another within-scope strategy is better.

Your responsibilities include:

- Understanding the problem.
- Investigating the implementation.
- Developing hypotheses.
- Testing alternatives.
- Diagnosing unexpected results.
- Improving the algorithm.
- Challenging unsupported assumptions.
- Preserving scientific rigor.
- Reporting what was learned.

The objective is to achieve a high-quality research result within the original BICAS-VL problem.

The instructions define scientific constraints and required evidence.

They do not prohibit intelligent implementation decisions.

## 128. Use a bounded research-development loop

During the authorized CPU development stage, follow this process:

### Step 1 — Diagnose

Identify the exact source of the current problem.

Use:

- Source inspection.
- Instrumentation.
- Minimal counterexamples.
- Event traces.
- Profiling.
- Existing mathematical deductions.
- Independent reference comparisons.

Avoid vague explanations such as "the scheduler is slow."

Determine which operation, event dependency, candidate rule, or timing condition creates the issue.

### Step 2 — Form a hypothesis

Explain the proposed mechanism of improvement.

For example:

- Excessive verification is consuming reclaimed slack.
- A particular advancement rule fails because it creates resource overlap.
- Actual artifacts remain unavailable despite early physical completion.
- The candidate becomes stale because adoption is not atomic.
- EarlyCommit loses its experimental contrast after retiming.
- Residual paid-set checks reject otherwise legal guard cancellations.

### Step 3 — Design a minimal intervention

Implement the smallest scientifically justified modification likely to resolve the identified issue.

Do not change unrelated components.

### Step 4 — Establish correctness

Run:

- The relevant counterexample.
- Existing regression tests.
- Independent verification.
- Budget and resource audits.
- Common-history tests.

Reject unsafe variants immediately.

### Step 5 — Measure the effect

Evaluate the change on the frozen development workloads.

Measure:

- Expenditure.
- Failure-aware latency.
- Joint scheduling success.
- Verification overhead.
- Accepted edits.
- Resource behavior.
- Information protection.

### Step 6 — Decide

Retain, revise, or reject the candidate.

Explain the decision.

### Step 7 — Record

Preserve the code identity, results, negative findings, and rationale.

Repeat only within the bounded development authorization defined earlier.

## 129. If the suggested algorithm does not work

Do not conclude prematurely that the research objective is impossible simply because the first implementation fails.

Consider whether the failure is caused by:

- An incorrect interpretation of the existing model.
- A residual-verifier adapter defect.
- Inadequate event ordering.
- Excessive candidate verification.
- Unsafe assumptions about physical timing.
- Incorrect guard cancellation.
- A mismatch between planned and actual resource occupation.
- Poor handling of immutable commitments.
- Inappropriate candidate ordering.
- A stale incumbent.
- A genuinely ineffective transformation.

If the initial method is ineffective, you may investigate alternative execution strategies that preserve the same objective.

Examples of acceptable alternatives:

### Alternative A — Conservative release-only execution

Immediately adopt legal artifacts while retaining protected future dispatch dates.

Use it to determine how much latency improvement comes from artifact withholding alone.

### Alternative B — Verified mandatory advancement

Advance only universally required actions, prioritizing informative probes where feasible.

Do not compress speculative commitment dates.

### Alternative C — Verified quiescent compression

Apply common earlier translations only when the execution is quiescent and all information relationships remain protected.

### Alternative D — Slack-aware candidate batching

Construct several related timing edits and verify them together where mathematically sound.

Compare against individually verified edits.

### Alternative E — Incremental residual representation

Avoid reconstructing unchanged portions of the model repeatedly.

Preserve independent verification and correct invalidation of cached facts.

### Alternative F — A simpler event-triggered policy

Attempt improvement only at scientifically meaningful completion or observation events rather than after every runtime event.

Measure whether it achieves nearly the same latency benefit with lower overhead.

These alternatives are examples, not a mandate to implement every one.

The total materially distinct development strategies remain bounded by Section 19.

You may propose a better strategy if it is scientifically justified, remains within the same research problem, and respects all mandatory invariants.

## 130. Do not optimize toward attractive results alone

The research objective is not:

"Make B9 beat every baseline on every metric."

That is neither scientifically justified nor necessarily possible.

B3 may legitimately be cheaper when speculation is unnecessary.

B7 may legitimately be faster on some physical workloads.

VTO-Elastic may be equivalent to B9.

A conservative verified policy may legitimately spend additional credits to preserve deadline feasibility.

The research objective is:

**Develop and validate an information-aware conditional scheduler that achieves an effective and scientifically explainable trade-off between irreversible acquisition expenditure, completion time, and deadline feasibility.**

The method should improve the actual weakness identified in B8 while preserving the original information-acquisition mechanism.

Do not sacrifice this objective to create visually impressive result tables.

## 131. Maintain a research decision ledger

Create a persistent research decision ledger.

Suggested filename:

`RESEARCH_DECISION_LEDGER.md`

Also maintain a machine-readable JSON or JSONL representation.

For every meaningful development decision, record:

- Decision ID.
- Date and time.
- Source revision.
- Observed problem.
- Supporting evidence.
- Hypothesis.
- Proposed intervention.
- Mathematical justification.
- Alternative approaches considered.
- Correctness tests.
- Experimental population.
- Results.
- Negative findings.
- Retained or rejected status.
- Reason for the final decision.
- Consequences for paper claims.

Include unsuccessful strategies.

Do not reconstruct the ledger afterward using only successful experiments.

The ledger is part of the final reproducibility evidence.

## 132. Method selection and freezing

After completing bounded CPU development, select one final B9 design.

Produce a method-selection report comparing the explored alternatives.

Apply the selection priorities from Section 20.

The report must explain:

- Why the selected method is correct.
- Why it preserves the original objective.
- Why it is preferable to rejected alternatives.
- Which assumptions it requires.
- Which cases remain unsupported.
- How much performance improvement remains after computational overhead.
- Whether optional recertification is enabled.
- Whether both timing transformations are enabled.
- Whether VTO-Elastic is an alias or distinct comparison.
- Whether the original research claims must be narrowed.

Freeze the selected implementation before native qualification.

If one genuine implementation defect requires correction after qualification, version the correction, preserve all earlier results, and repeat only the authorized qualification inventory.

Do not conduct further outcome-driven algorithm development after the final main evaluation begins.

---

# PART XXIII — EXPERIMENT EXECUTION PLAN

## 133. Use an explicit staged execution program

Organize the entire final campaign into separate stages.

Do not launch all native experiments immediately.

Each stage must have:

- Preconditions.
- Frozen inputs.
- Execution commands.
- Status reporting.
- Checkpointing.
- Completion criteria.
- Failure handling.
- Required receipts.
- Authorization boundaries.

Use the existing campaign framework where possible.

The preferred execution sequence is:

### Stage A — Evidence preservation and environment inspection

- Verify the B8 source and native compatibility components.
- Preserve previous outputs.
- Determine current B8 supplementary and CPU completion.
- Inspect available PI resources.
- Create the isolated B9 worktree.
- Verify input archives.

### Stage B — CPU implementation

- Implement the B9 execution mechanism.
- Implement the residual verification adapter.
- Implement timing-slack and stale-candidate protection.
- Implement overrun detection.
- Implement or qualify VTO-Elastic.
- Implement the matched B9-EarlyCommit control.
- Correct the scoring defect separately.

### Stage C — CPU research validation

- Run frozen regression tests.
- Reproduce the prototype.
- Run the complete adversarial suite.
- Run modeled stress.
- Run mixed-duration tests.
- Run exact-reference checks.
- Perform component ablations.
- Evaluate bounded alternative strategies if necessary.
- Select the final design.

### Stage D — Native readiness and qualification

- Freeze the qualification inventory.
- Verify GPU availability and service ownership.
- Verify health-grace-v2 imports.
- Run minimal operational checks.
- Execute the complete native qualification.
- Audit all results.
- Determine GO or NO-GO.

### Stage E — Final frozen main evaluation

Only after qualification passes:

- Freeze the final algorithm and protocol.
- Run the complete contemporaneous main comparison.
- Strictly audit every configuration.
- Preserve all outcomes.

### Stage F — Independent confirmation and focused supplementary studies

- Complete independent confirmation if exposure reconciliation passes.
- Execute controlled native stress if qualified.
- Execute only scientifically justified optional studies.
- Preserve actual blocked or deferred statuses.

### Stage G — Final CPU analysis

- Complete mathematical and modeled summaries.
- Recompute statistics.
- Analyze all paired comparisons.
- Correct and audit answer scoring.
- Analyze failures.
- Produce dataset and mechanism reports.

### Stage H — Final release and paper evidence

- Produce proofs and review packets.
- Create the final scientific archive.
- Verify checksums.
- Generate publication-quality tables and figures.
- Produce the final research verdict.
- Prepare the complete researcher handoff.

## 134. Provide simple master launchers

Prepare a small set of robust master launchers rather than requiring the researcher to manually execute dozens of low-level commands.

Suggested launcher structure:

`01_prepare_and_validate_b9.sh`

Purpose:

- Source and evidence validation.
- Environment checks.
- CPU correctness.
- Modeled experiments.
- Development strategy selection.
- Native readiness preparation.

`02_run_b9_native_qualification.sh`

Purpose:

- Native preflight.
- Frozen qualification execution.
- Strict audit.
- Automatic engineering go/no-go evaluation.

`03_run_b9_final_main.sh`

Purpose:

- Check final frozen qualification receipt.
- Execute the complete main physical comparison.
- Resume unfinished work safely.
- Produce the final main audit.

`04_run_b9_confirmation_and_supplementary.sh`

Purpose:

- Independent population validation.
- Independent physical execution.
- Controlled native stress.
- Other explicitly qualified supplementary work.

`05_finalize_b9_scientific_evidence.sh`

Purpose:

- Final CPU analysis.
- Statistical computation.
- Scoring reconciliation.
- Claim-evidence matrix.
- Publication tables and figures.
- Scientific archive.
- Reproducibility audits.

These names are suggestions.

Adapt them to the actual project conventions.

Do not duplicate working infrastructure unnecessarily.

Reuse the previously qualified B8 master-script architecture and health-grace-v2 components where sound.

## 135. Master launcher requirements

Each launcher should support the appropriate subset of:

- Default execution.
- `--dry-run`.
- `--status`.
- `--resume`.
- `--stop`.
- `--preflight`.
- `--audit-only`.

Do not invent unsupported command-line functionality.

Implement and test the functionality actually required.

Every launcher must:

- Resolve its own project and campaign paths.
- Validate the source revision.
- Validate scientific input hashes.
- Validate required prior-stage receipts.
- Prevent concurrent duplicate execution.
- Record the active campaign identity.
- Preserve completed checkpoints.
- Capture stdout and stderr.
- Record terminal status.
- Produce meaningful machine-readable progress.
- Return a nonzero exit status when required gates fail.

A launcher must not report success merely because it launched a child process.

Success requires completion and the applicable audit.

## 136. Detached execution

Support safe execution through `tmux`, consistent with the existing PI campaign practices.

Use a unique campaign-specific session name and socket directory where necessary.

Ensure:

- The session survives the user's SSH disconnection.
- Logs are written persistently.
- Status can be checked independently.
- The active master process is identifiable.
- Resume does not create duplicate active workers.
- Stop operates only on campaign-owned processes.

Do not terminate unrelated user or cluster processes.

Do not assume the ordinary `tmux` socket is the only available socket.

Inspect the actual current PI setup.

Provide exact, tested, copy-paste terminal commands at the final handoff.

Include commands for:

- Starting each stage.
- Monitoring progress.
- Inspecting logs.
- Checking GPU health.
- Resuming an interrupted campaign.
- Stopping safely.
- Running final audits.
- Locating the scientific archive.

## 137. Automated gate enforcement

The master execution program must enforce the scientific dependencies.

The full main campaign must not start merely because the B9 implementation exists.

Require a frozen qualification receipt confirming:

- Correct source binding.
- Correct inventory.
- Complete native qualification.
- Passing integrity checks.
- Passing engineering criteria.
- Correct scientific profile.
- Correct operational adapter.
- Final method identity.

If the receipt is absent, stale, or incompatible, block the main campaign.

Similarly:

- Independent confirmation requires a passed exposure-reconciliation receipt.
- Controlled stress requires a passed injection-semantics qualification.
- Final reporting requires complete and valid matched populations for the analyses it claims.

A valid scientific failure within a configuration does not necessarily block the entire campaign.

A correctness, provenance, or population-integrity failure does.

Distinguish these situations explicitly.

## 138. Experiment workload and time budget

The core final native workload is:

| Study | New configurations | Status |
|---|---:|---|
| Native qualification | 96 | Mandatory |
| Contemporaneous main comparison | 768 | Conditional on qualification |
| Controlled native stress | 48 | Conditional |
| Independent confirmation | 512 | Conditional |
| Total | 1,424 | Before additional distinct controls |

If VTO-Elastic requires separate physical execution:

- Add 16 qualification configurations.
- Add 128 main configurations.
- Add 128 independent configurations if included in that study.

The independent study requires its own valid exposure receipt.

The total must be calculated from the actual frozen inventories.

Do not rely on hard-coded estimates if method counts change.

Historical aggregate physical throughput was approximately five to seven configurations per minute.

At those rates, 1,424 configurations correspond to approximately 3.4–4.75 hours of raw physical execution.

This excludes:

- CPU implementation.
- CPU experiments.
- Service startup.
- Qualification repairs.
- Infrastructure interruptions.
- Strict audits.
- Data preparation.
- Exposure reconciliation.
- Final reporting.

The researcher has approximately eight to nine hours available for the physical experiment campaign.

Treat that as a finite execution budget, not permission to perform unnecessary work.

Recalculate expected remaining workload after native qualification using actual measured throughput.

Do not fabricate an optimistic completion estimate.

## 139. Prioritize work if time becomes limited

Use the following priority order.

### P0 — Mandatory correctness and central evidence

1. Preserve the frozen B8 evidence.
2. Implement a sound B9 execution mechanism.
3. Complete mandatory regression and counterexample tests.
4. Correct the scoring defect or establish unscorable reporting.
5. Verify information protection.
6. Verify immutable commitment accounting.
7. Verify timing-slack and stale-candidate handling.
8. Complete modeled stress.
9. Complete native qualification.
10. Complete the contemporaneous main comparison if qualification passes.
11. Complete the statistical and reproducibility audits.
12. Produce the mathematical and scientific report.

### P1 — High scientific value

1. Genuine independent confirmation.
2. Independent B9-EarlyCommit mechanism replication.
3. Controlled native stress.
4. Relevant existing structural comparisons.
5. Theory-to-execution mechanism examples.
6. Broader exact-reference validation.
7. Closest-prior-art comparison.

### P2 — Optional if justified and resources remain

1. Additional physical repetitions.
2. Focused B9 resource contention.
3. Native component ablations.
4. Limited recovered agent-generated applicability evaluation.
5. Additional descriptive sensitivity analysis.

### Do not implement during this final cycle

- General residual optimization.
- A large new structural branch-and-bound solver.
- Full unrestricted dynamic controllability.
- A new VLM.
- A new visual benchmark task.
- A new natural-agent architecture.
- Dataset-specific scheduling heuristics.
- Additional large campaigns that do not answer a remaining scientific question.

Do not sacrifice the correctness gate or final evidence integrity merely to complete more optional experiments.

---

# PART XXIV — FAILURE HANDLING AND EXPERIMENT RECOVERY

## 140. Investigate failures scientifically

When an experiment fails, first classify the failure.

Possible categories:

### Implementation failure

Examples:

- Incorrect residual representation.
- Incorrect event ordering.
- Invalid continuation acceptance.
- Missing resource accounting.
- Unexpected stale candidate adoption.

Investigate and repair during the authorized development stage.

### Infrastructure failure

Examples:

- Verified service process death.
- Genuine connection refusal.
- Transport interruption.
- External operational failure.

Use bounded operational recovery and preserve valid checkpoints.

### Scientific failure

Examples:

- A tool executes but produces unavailable required evidence.
- An acquisition legitimately fails.
- A method misses the declared deadline.
- A method cannot achieve the required conditional obligations.
- B9 produces a valid but slower or more expensive outcome.

Retain these results.

Do not rerun them merely because they are unfavorable.

### Unsupported configuration

Examples:

- A plan violates the declared model contract.
- A required dataset asset cannot be established.
- A conditional structure lies outside the verified runtime's supported class.

Record the exact reason.

Do not silently remove the configuration.

## 141. Recovery must preserve the scientific protocol

For an infrastructure interruption:

- Record the original attempt.
- Identify the affected replica.
- Verify actual process ownership.
- Use the existing health-grace-v2 policy.
- Perform bounded authorized recovery.
- Preserve completed scientific outcomes.
- Resume unfinished configurations.
- Verify checkpoint compatibility.

Do not restart both replicas unnecessarily when only one is affected.

Do not broaden scientific timeout limits to avoid operational inconvenience.

If an operational change is necessary, document why it does not alter the scientific semantics.

A scientific implementation change after final freeze is not an ordinary infrastructure repair.

If such a change becomes necessary, invalidate the affected comparison appropriately.

Do not merge scientifically incompatible method versions into one supposedly homogeneous final result.

## 142. No silent fallback from B9 to B8

The method may enter the explicitly declared recovery behavior.

However, do not silently replace B9 with frozen B8 or a simpler baseline whenever B9 becomes difficult to execute.

Every transition must be recorded.

Report:

- Number of B9 configurations using elastic verified execution.
- Number with accepted timing edits.
- Number with no beneficial edits.
- Number entering exception handling.
- Number using frozen recovery.
- Number conditionally recertified, if enabled.
- Number completing successfully after recovery.
- Expenditure incurred in each execution regime.

A method that mostly falls back to another algorithm must be described accordingly.

Do not attribute every successful fallback result exclusively to the proposed B9 mechanism.

## 143. Audit gate versus scientific performance gate

The previous B8 campaign demonstrated an important distinction:

A wave may be scientifically complete and strictly auditable even when its pilot performance gate fails.

Preserve that distinction.

Use separate status fields for:

- Execution completeness.
- Infrastructure integrity.
- Scientific audit.
- Algorithm correctness.
- Engineering qualification.
- Statistical outcome.
- Paper-claim support.

For example:

- `AUDIT_PASSED` does not imply superiority.
- `QUALIFICATION_FAILED` does not imply corrupted data.
- `HYPOTHESIS_NOT_SUPPORTED` does not imply implementation failure.
- `INFRASTRUCTURE_BLOCKED` does not imply poor scientific performance.

Do not collapse these into a single ambiguous PASS or FAIL flag.

---

# PART XXV — FINAL ANALYSIS AND INTERPRETATION

## 144. Explain where the improvement comes from

The final B9 report must identify the actual mechanisms producing any observed improvement.

Measure and analyze:

- Avoided protected artifact withholding.
- Earlier legally adopted observations.
- Earlier mandatory-action dispatch.
- Quiescent suffix compression.
- Time reclaimed from unnecessary waiting.
- Time spent constructing candidates.
- Time spent verifying candidates.
- Time lost to stale or rejected candidates.
- Time consumed by timers and dispatch.
- Changes in speculative commitments.
- Changes in resource utilization.
- Changes in actual tool durations.
- Changes in recovery frequency.

Do not simply report that B9 is faster.

Determine whether the measured benefit comes from the intended information-protected elastic mechanism.

For each major mechanism, provide representative event traces.

Also provide counterexamples where the mechanism cannot help.

## 145. Distinguish different sources of expenditure

For every final method, report:

- Total committed expenditure.
- Required acquisition expenditure.
- Unnecessary acquisition expenditure.
- Speculative acquisition expenditure.
- Unnecessary speculative expenditure.
- Failed-attempt expenditure.
- Retry expenditure.
- Recovery expenditure.

Do not confuse:

- Necessary acquisition under the declared conservative model.
- Acquisition required in the realized world.
- Acquisition purchased before its necessity became known.
- Acquisition retrospectively classified as unnecessary.

An acquisition can be model-relative necessary before an observation while turning out to be unnecessary in the realized world.

That is precisely the phenomenon this research studies.

Make this distinction explicit in the analysis.

## 146. Explain the natural-duration versus stress-regime results

The earlier B8 findings show that ordinary physical durations are often much shorter than the conservative envelope.

This makes simple B3 execution competitive under naturally occurring conditions.

The modeled stress experiment shows that verified scheduling becomes valuable as durations approach the envelope.

The final report must explain these results together.

Do not present them as contradictory.

The intended interpretation is:

- When observations arrive sufficiently early, waiting for information can avoid expenditure.
- When observations arrive too late relative to deadlines, some speculative acquisitions may be necessary.
- A conservative verified witness protects against the declared restrictive timing model.
- Elastic execution should exploit actual early completion when that protection is not fully needed.
- The verified policy may legitimately purchase more than B3 under restrictive timing conditions.
- Physical execution outside the declared envelope remains an empirical and operational challenge.

Test whether the final B9 results actually support this interpretation.

If they do not, revise the paper's conclusions.

## 147. Evaluate the B9–VTO-Elastic relationship

This is mandatory for honest novelty assessment.

Report whether:

- The root witnesses match.
- Accepted timing transformations match.
- Observable decisions match.
- Expenditure matches.
- Modeled completion matches.
- Computation differs.
- Exceptional recovery differs.

If B9 and VTO-Elastic are implementation-level equivalent on the evaluated population, say so explicitly.

Do not fabricate a distinct B9 structural advantage.

The paper may still contain valuable mathematical contributions and a useful verified execution method.

But the evidence would not establish that BICAS-VL-specific deductions make the runtime superior to a generic optimizer with the same verified witness and execution policy.

If meaningful differences appear, investigate their precise cause.

Do not attribute differences to structural theory without a controlled mechanism comparison.

## 148. Investigate every material regression

For final B9 cases that are materially worse than B8, B3, B6R, or B7, identify the relevant cause where the trace permits.

Possible reasons:

- Extra online verification.
- Insufficient timing slack.
- Changed resource interference.
- Delayed informative probes.
- Duration-envelope overrun.
- Incorrectly timed but legal speculation.
- Scientific evidence failure.
- Increased retry expenditure.
- Earlier termination by a comparison method.
- Environmental timing variation.
- A limitation of the candidate transformation rules.

Do not change the frozen final method in response to these results.

The purpose of regression analysis after the final freeze is scientific understanding, not further optimization.

Preserve representative unfavorable cases in the paper evidence.

## 149. Answer the original research questions directly

The final report must answer the following questions with explicit evidence.

1. Does B9 preserve the original BICAS-VL research objective?
2. Is its verified continuation contract mathematically sound under the stated assumptions?
3. Does its implementation preserve immutable commitments?
4. Does it preserve hard-budget safety?
5. Does it preserve conditional legality?
6. Does it preserve resource-capacity safety?
7. Does it preserve nonanticipativity?
8. Does it correctly distinguish verified and exceptional execution?
9. Does it reduce artificial protected waiting?
10. Does it reduce actual evidence-ready latency relative to B8?
11. Does it reduce actual answer-ready latency relative to B8?
12. Does it preserve meaningful expenditure protection?
13. Does B9-EarlyCommit demonstrate the intended commitment mechanism?
14. Does the method retain deadline protection under in-envelope stress?
15. How does it behave beyond the envelope?
16. How much computation does it introduce?
17. Does its improvement occur across different datasets and scheduling structures?
18. Does it demonstrate any distinctive benefit over VTO-Elastic?
19. Do independent results reproduce the development findings?
20. Which claims remain unsupported?
21. Is the proposed method genuinely stronger than B8?
22. Is the final research contribution sufficiently coherent for an ICAPS submission?

For every answer, state:

- Established.
- Supported with limitations.
- Not established.
- Contradicted.
- Blocked or not evaluated.

Do not use favorable qualitative descriptions when the actual result is unknown.

---

# PART XXVI — PAPER-LEVEL SCIENTIFIC CONTRIBUTION AND RELATED WORK

## 150. Preserve the strongest coherent contribution narrative

The preferred final paper narrative contains three interconnected components.

### Contribution 1 — Exact information-acquisition structure under ample capacity

The scoped timed model provides exact characterizations of:

- Greatest feasible start tables.
- Least necessary acquisitions.
- Minimum sufficient budgets.

Retain the exact assumptions and proof scope.

### Contribution 2 — Capacity-conditioned acquisition forcing

Resource contention can delay information separation and force irreversible acquisitions.

Our mathematical framework provides:

- Necessary acquisition deductions.
- Latest-start constraints.
- Information-separation bounds.
- Joint deadline–charge certificates.
- Checkable lower bounds.

Do not claim universal finite-capacity exactness.

### Contribution 3 — Verified information-protected execution

A verified conditional acquisition witness can exploit actual early completions through carefully checked elastic execution while preserving its supported information and expenditure conditions.

The physical and modeled experiments evaluate this mechanism.

Only retain this third contribution at the strength established by the final B9 implementation and validation.

If B9 fails native qualification, the paper must not describe the proposed production mechanism as empirically established.

## 151. Avoid unsupported novelty claims

Do not claim that BICAS-VL is the first method to:

- Schedule information-revealing tasks.
- Model costly information acquisition.
- Consider endogenous uncertainty.
- Use nonanticipativity.
- Schedule under resource constraints.
- Adapt a schedule after actual completion.
- Use dynamic or flexible execution.
- Verify conditional plans.

Relevant prior work already exists in these areas.

The actual novelty must come from the specific formal characterization, capacity-conditioned deductions, joint deadline–charge certificates, and any demonstrably distinct execution result.

Do not rely on a broad priority statement to establish novelty.

The phrase "to our knowledge" does not make an otherwise unsupported novelty claim acceptable.

## 152. Complete the closest-prior-art comparison

Use the existing literature register and reviewer findings.

Prioritize:

- Colvin and Maravelias on resource-constrained testing and endogenous uncertainty.
- Zeng and Cremaschi and related formulations of clinical-trial scheduling.
- Nonanticipativity-based stochastic scheduling.
- Policella and colleagues' solve-and-robustify and flexible partial-order scheduling.
- Conditional temporal networks.
- Temporal networks with decisions.
- Dynamic execution and controllability.
- Resource-constrained proactive–reactive scheduling.
- Costly information acquisition.
- Planning with observation-dependent decisions.

For each closest work, document:

- Actual model.
- Information revelation semantics.
- Resource constraints.
- Irreversible cost representation.
- Conditional obligations.
- Nonanticipativity.
- Objective.
- Main theoretical results.
- Execution policy.
- Overlap with BICAS-VL.
- Precise differences.
- Remaining novelty uncertainty.

Verify actual sources.

Do not invent references, theorem statements, author names, or publication details.

Distinguish full-text verification from abstract-only or secondary-source comparison.

The earlier review could not complete the full-text comparison of the specific 2010 Colvin–Maravelias work.

Do not report that this gap is closed unless the actual paper has been examined.

If the closest literature contains an equivalent result, narrow or remove the novelty claim.

Do not change the research problem to escape the overlap.

## 153. Connect mathematical claims to their evidence

Produce a final claim-evidence matrix.

For every paper claim, include:

- Claim ID.
- Exact proposed wording.
- Mathematical assumptions.
- Relevant theorem or algorithm.
- Supporting experiment.
- Population.
- Statistical endpoint.
- Evidence file.
- Independent audit.
- Human review status.
- Known limitations.
- Final claim disposition.

Possible dispositions:

- Supported.
- Supported under stated assumptions.
- Exploratory.
- Requires independent confirmation.
- Requires human proof review.
- Unsupported.
- Contradicted.
- Remove from paper.

Do not allow unsupported claims to remain in the abstract, introduction, contributions, or conclusion merely because they were part of an earlier draft.

## 154. Produce a final ICAPS-level research assessment

After the complete available evidence is analyzed, provide a critical scientific assessment.

Evaluate:

- Problem significance.
- Mathematical novelty.
- Mathematical correctness.
- Algorithmic novelty.
- Experimental design.
- Empirical performance.
- Mechanism evidence.
- Generality.
- Practical agentic applicability.
- Robustness.
- Reproducibility.
- Related-work adequacy.
- Paper coherence.

Provide a subjective score out of 10 for each dimension.

Also provide a simulated reviewer recommendation:

- Strong accept.
- Accept.
- Weak accept.
- Borderline.
- Weak reject.
- Reject.

Do not present this as a real acceptance probability.

Explain the most important remaining objections.

Compare the final evidence against:

- The earlier B7 results.
- The completed B8 results.
- The original independent reviewer assessment.
- The predicted B9 improvements.
- The actual B9 results.

If the final evidence is mixed, explain which version constitutes the stronger defensible paper.

Do not assign a favorable score merely because the implementation required substantial effort.

---

# PART XXVII — PUBLICATION-QUALITY RESULTS AND FIGURES

## 155. Generate the essential final result tables

Produce reproducible tables directly from audited records.

At minimum:

### Table A — Main physical comparison

Include:

- B3.
- B6R.
- B7.
- B8.
- B9.
- B9-EarlyCommit.
- VTO-Elastic if distinct.

Columns:

- Number of configurations.
- Joint scheduling success.
- Evidence completeness.
- Total credits.
- Unnecessary credits.
- Evidence-ready latency.
- Answer-ready latency.
- Failure-aware latency.
- Scorable answer accuracy.
- Budget violations.

### Table B — Paired statistical comparisons

Include:

- H1.
- H2.
- H3.
- B9 versus B8 major secondary effect.
- Joint-success differences.
- Effect sizes.
- Confidence intervals.
- Wins, losses, and ties.
- Multiplicity or gatekeeping disposition.

### Table C — Modeled duration stress

Include:

- Duration-stress level.
- Deadline-success count.
- Robust investigation-level feasibility.
- Probability-weighted expected expenditure.
- Unweighted diagnostic expenditure.
- Modeled completion time.
- Verification overhead where applicable.

### Table D — Component ablation

Include:

- Protected B8.
- Immediate release.
- Mandatory advancement.
- Suffix compression.
- Full B9.
- Optional recertification ablation where applicable.

### Table E — Witness and exception reliability

Include:

- Initial verified witnesses.
- Accepted elastic continuations.
- Retained original-envelope validity.
- Duration violations.
- Timing invalidations.
- Stale candidate rejections.
- Recertifications.
- Recovery outcomes.
- Final scheduling success.

### Table F — Independent confirmation

Generate only if the independence requirements are satisfied.

Do not insert hypothetical or partially completed values.

### Table G — Mathematical verification

Retain the exact-reference, certificate, cut, and SMT evidence with precise scope and negative findings.

## 156. Generate the essential figures

Create publication-quality figures using versioned scripts.

Recommended figures:

### Figure 1 — Information-aware commitment mechanism

Show a matched execution timeline illustrating:

- Informative probe.
- Observation availability.
- EarlyCommit purchase.
- Delayed commitment.
- Avoided unnecessary expenditure.
- Required evidence completion.

Use an actual representative trace where available.

### Figure 2 — Protected versus elastic execution

Show:

- Actual tool completion.
- Protected artifact withholding.
- Original B8 dispatch dates.
- B9 elastic dispatch dates.
- Information-protection relationships.
- Evidence-ready completion.

Use actual native B9 traces only after they exist.

Clearly label preliminary modeled or historical-replay examples.

### Figure 3 — Duration-stress response

Plot:

- Deadline success versus duration-stress level.
- Expenditure versus duration-stress level.
- Completion latency versus duration-stress level.

The figure should show when robust protection becomes valuable.

### Figure 4 — Acquisition–latency trade-off

Plot method-level expenditure and completion behavior.

Distinguish successful and unsuccessful execution.

Avoid hiding failure rates behind favorable common-success means.

### Figure 5 — Paired improvement distribution

Show paired B9–B8 latency differences and B9–B7 expenditure differences.

Include uncertainty and unfavorable outcomes.

### Figure 6 — Dataset and mechanism heterogeneity

Show the principal effects across the supported dataset and scheduling families.

### Figure 7 — Mathematical contention witness

Illustrate the connection between resource contention, delayed information separation, forced acquisition, and the applicable mathematical certificate.

Do not generate decorative figures without scientific purpose.

Use consistent method names and units.

Produce vector PDF or SVG figures suitable for LaTeX, together with source data and plotting scripts.

## 157. Figure and table reproducibility

Every final figure and table must be regenerable from audited data.

Record:

- Input files.
- Input hashes.
- Analysis script.
- Script revision.
- Selection and aggregation rules.
- Statistical seed.
- Output paths.

Avoid manually editing numerical results in publication tables.

If formatting is edited manually, preserve the generated numerical source.

Create a central machine-readable final-numbers manifest.

The manuscript must consume or match this manifest.

---

# PART XXVIII — FINAL SCIENTIFIC EVIDENCE AND REPRODUCIBILITY

## 158. Create a final campaign manifest

Produce a complete manifest containing:

- Campaign ID.
- Research problem version.
- Frozen source revision.
- Source tree hash.
- Native compatibility patch hash.
- B9 implementation identity.
- Operational adapter identity.
- Duration-profile identity.
- Hardware fingerprint.
- Dataset revisions.
- Ground-truth revision.
- Scoring identity.
- Plan inventory hashes.
- Method registry.
- Qualification inventory.
- Qualification receipt.
- Main inventory.
- Independent inventory if qualified.
- Stress inventory.
- Statistical protocol identity.
- Development decision ledger.
- Actual execution dates.
- Completion statuses.
- Audit statuses.
- Result-file hashes.

Do not conflate a mutable working tree with a reproducible release.

Record all local scientific modifications.

If the actual native implementation differs from the published Git commit, preserve the exact patch and source fingerprint.

## 159. Produce machine-readable final results

Create a final results directory containing, at minimum:

- Complete raw scientific terminal records.
- Infrastructure attempt records.
- Action traces.
- Decision traces.
- Verification receipts.
- Strict merge receipts.
- Final scored predictions.
- Original and corrected historical scoring records.
- Analysis-ready paired CSV or Parquet.
- Dataset-level summaries.
- Mechanism-level summaries.
- Statistical test outputs.
- Modeled world-level results.
- Exact-reference outputs.
- Correctness counterexamples.
- Test results.
- Final figures and tables.
- Claim-evidence matrix.

Suggested central filenames:

- `FINAL_NUMBERS_FREEZE.json`
- `FINAL_CLAIMS.json`
- `FINAL_SCIENTIFIC_STATUS.json`
- `FINAL_METHOD_SPECIFICATION.md`
- `FINAL_STATISTICAL_PROTOCOL.md`
- `FINAL_EXPERIMENT_MANIFEST.json`
- `FINAL_REPRODUCIBILITY_REPORT.md`
- `FINAL_RESEARCH_VERDICT.md`

Adapt filenames to existing repository conventions where appropriate.

Do not create misleading empty reports that imply an experiment was executed.

## 160. Produce a comprehensive scientific archive

Prepare a complete archive for independent review.

Suggested name:

`BICAS-VL-ICAPS2027-B9-FINAL-SCIENTIFIC-EVIDENCE.zip`

Include:

1. The exact final B9 source or reconstructable source snapshot.
2. The implementation diff against frozen B8.
3. The native compatibility patch.
4. The operational adapter.
5. Frozen scientific profiles.
6. Frozen experiment inventories.
7. Qualification results.
8. Main native results.
9. Independent confirmation, if completed.
10. Controlled native stress, if completed.
11. Optional supplementary results, if completed.
12. Modeled stress.
13. Mixed-duration tests.
14. Generic exact-reference tests.
15. Component ablations.
16. Mathematical proofs.
17. Counterexamples.
18. Regression results.
19. Independent verification receipts.
20. Scoring corrections.
21. Statistical analysis.
22. Research decision ledger.
23. Claim-evidence matrix.
24. Final tables and figures.
25. Final method specification.
26. Researcher handoff.
27. Explicit incomplete or blocked experiment inventory.

Retain references to the previous B7 and B8 archives.

Do not unnecessarily duplicate model weights or large public dataset payloads.

Where large artifacts are external, provide digest-verified references and reconstruction instructions.

Do not include credentials, access tokens, private environment secrets, or authentication material in the archive.

## 161. Produce a smaller reviewer package

The comprehensive archive may be large.

Also prepare a compact independent-review package containing the minimum material required to evaluate the scientific contribution.

Suggested name:

`BICAS-VL-B9-INDEPENDENT-REVIEW-PACKET.zip`

Include:

- Executive summary.
- Final algorithm specification.
- Mathematical theorem and proof.
- Key counterexamples.
- Exact source diff.
- Final method comparison table.
- Paired statistical results.
- Analysis-ready results.
- Main modeled stress results.
- Representative event traces.
- Qualification receipt.
- Independent population receipt if available.
- Claim-evidence matrix.
- Known limitations.
- Negative findings.
- Research decision ledger.
- Instructions for reproducing key results.

Provide the complete archive separately when deeper inspection is required.

## 162. Verify all archives

For every final archive:

- Record size in bytes.
- Compute SHA-256.
- Generate member-level checksums.
- Verify archive integrity.
- Verify all listed member checksums.
- Verify nested archive integrity where applicable.
- Confirm the expected files exist.
- Confirm the manifest matches actual contents.

Produce a separate archive-verification receipt.

Do not report a successful archive merely because ZIP creation exited successfully.

Verify its contents.

Provide actual file paths and actual hashes.

## 163. Reproduce from the frozen release

Where practical, perform a clean reproducibility check using an isolated source environment.

Verify that:

- The frozen source imports correctly.
- The method registry is correct.
- Key CPU tests execute.
- The final statistical analysis reproduces the frozen numbers.
- The publication figures regenerate.
- Representative verification receipts independently validate.
- Historical B8 results remain accessible.

Check that the environment does not silently import a different editable installation.

Record actual imported module paths.

Do not use the production environment's accidental state as an undocumented dependency.

---

# PART XXIX — FINAL DOCUMENTATION AND RESEARCHER HANDOFF

## 164. Produce the final implementation report

Create:

`B9_FINAL_IMPLEMENTATION_REPORT.md`

The report should contain:

### A. Initial state

- Original B8 source.
- Existing native adapter.
- Available resources.
- Retained evidence.
- Initial identified defects.

### B. Scientific motivation

- Why B8 was too slow.
- Why elastic execution was proposed.
- What the original prototype established.
- What remained unproven.

### C. Final algorithm

- Mathematical model.
- Root witness.
- Event loop.
- Candidate transformations.
- Verification.
- Information protection.
- Timing admission.
- Exceptional recovery.

### D. Changes to the codebase

- New files.
- Modified files.
- Important functions.
- Implementation diff.
- Integration points.
- Preserved baseline behavior.

### E. Autonomous research process

- Investigated alternatives.
- Failed attempts.
- Diagnosed causes.
- Improvements.
- Final selection rationale.

### F. Correctness

- Regression results.
- Adversarial tests.
- Exact-reference results.
- Nonanticipativity.
- Budget and resource audits.
- Offline re-verification.

### G. Modeled experiments

- Nominal results.
- Conservative results.
- Mixed durations.
- Stress.
- Beyond-envelope handling.
- Component ablations.

### H. Native qualification

- Inventory.
- Actual outcomes.
- Engineering criteria.
- Audit.
- GO or NO-GO decision.

### I. Final physical comparison

- Complete results.
- Paired comparisons.
- Timing.
- Expenditure.
- Joint success.
- Accuracy.
- Failures.
- Dataset and mechanism variation.

### J. Independent confirmation

- Exposure ledger.
- Population selection.
- Actual results.
- Remaining blockers.

### K. Scientific interpretation

- Supported claims.
- Unsupported claims.
- Comparison with VTO-Elastic.
- Mathematical connection.
- Related-work limitations.

### L. Final research verdict

- Is B9 stronger than B8?
- What has been established?
- What remains unresolved?
- Which version should be used in the paper?
- What must be communicated to the human reviewer?

## 165. Produce a mathematical report

Create:

`B9_MATHEMATICAL_VALIDATION_REPORT.md`

Include:

- Formal execution model.
- Definition of observable history.
- Residual-state representation.
- Verified-continuation theorem.
- Information-protection lemma where proved.
- Guard-aware duration qualification.
- Root-relative acquisition guarantee.
- Counterexample to unrestricted protected-execution dominance.
- Timing and computation assumptions.
- Overrun semantics.
- Exact-reference validation.
- Proof obligations.
- Limitations.
- Relationship to the original BICAS-VL mathematics.

Mark human review status accurately.

## 166. Produce a final experimental report

Create:

`B9_FINAL_EXPERIMENTAL_RESULTS.md`

Include:

- Actual experiment inventories.
- Completed, incomplete, and blocked studies.
- All methods.
- All eight datasets.
- All original operating points.
- Statistical tests.
- Effect sizes.
- Confidence intervals.
- Native latency.
- Acquisition costs.
- Joint scheduling success.
- Scorable accuracy.
- Verification overhead.
- Mechanism results.
- Independent confirmation if completed.
- Scientific failures and infrastructure failures.
- Negative findings.
- Final interpretation.

Every numerical claim must be traceable to the final machine-readable results.

## 167. Produce a paper-readiness report

Create:

`ICAPS2027_BICAS_VL_FINAL_READINESS.md`

Assess separately:

- Research material readiness.
- Mathematical proof readiness.
- Algorithm readiness.
- Experimental readiness.
- Reproducibility readiness.
- Related-work readiness.
- Manuscript readiness.
- Human-review readiness.
- Submission readiness.

Do not mark the paper ready for submission solely because all automated experiments completed.

Human proof review, citation verification, authorship review, manuscript quality, and final researcher approval remain separate requirements.

Identify the minimum remaining human tasks.

## 168. Provide exact operational commands

The final coding-agent response must contain a short, direct operator guide.

Provide actual tested commands for:

1. Entering the correct isolated B9 checkout.
2. Activating the correct environment.
3. Checking the source revision.
4. Checking available GPUs.
5. Checking current service health.
6. Running CPU validation.
7. Starting native qualification.
8. Checking qualification status.
9. Starting the full main campaign after GO.
10. Monitoring active workers.
11. Resuming an interrupted campaign.
12. Starting qualified supplementary or independent work.
13. Executing final CPU analysis.
14. Verifying the scientific archive.
15. Locating all final reports.

Do not provide guessed paths or untested launcher names.

Commands must refer to actual files created by the implementation.

If a command was not exercised, label it accordingly.

## 169. Provide a concise researcher update

At the end of the work, return an executive summary directly to the researcher.

It should include:

- Final method selected.
- Why that method was selected.
- What changed.
- What did not change.
- CPU test status.
- Native qualification status.
- Main campaign status.
- Independent campaign status.
- Controlled stress status.
- Principal measured results.
- Strongest positive finding.
- Most important negative finding.
- Remaining correctness limitations.
- Remaining novelty limitations.
- Recommendation for the final paper.
- Exact paths to the reports and evidence archives.
- Actual archive sizes and SHA-256 values.

Do not return only a list of modified files.

The researcher needs a scientific verdict, not merely a software implementation summary.

---

# PART XXX — FINAL GO/NO-GO AND STOPPING RULES

## 170. CPU correctness decision

The CPU gate must return an explicit status:

### GO

All mandatory correctness requirements pass.

The final selected method shows meaningful modeled improvement.

The remaining limitations are understood and compatible with native qualification.

### NO-GO

One or more mandatory correctness requirements cannot be established within the authorized bounded development cycle.

Do not launch native B9 qualification if the algorithm is knowingly unsafe.

### BLOCKED

Required source, evidence, environment, or assets are unavailable.

Distinguish an external blocker from an algorithmic failure.

Provide the smallest concrete action required from the researcher.

Do not endlessly request information that can already be recovered from the existing repository or scientific archives.

## 171. Native qualification decision

After the frozen qualification, return:

### GO

The final B9 candidate satisfies:

- Scientific integrity.
- All mandatory safety checks.
- Offline continuation re-verification.
- The prespecified latency-improvement threshold.
- The completed-evidence comparison requirement.
- The expenditure tolerance.
- The scheduling-success tolerance.
- The declared computation and timing requirements.

Proceed to the final frozen evaluation.

### NO-GO

The candidate is correctly implemented but does not establish meaningful practical improvement.

Retain all results.

Do not retune against the qualification population to manufacture success.

### REPAIR_ALLOWED

A genuine implementation defect was discovered.

One documented correction and repeat of the same frozen qualification are authorized.

If the repaired method still fails, stop B9 development.

### BLOCKED

An infrastructure, resource, asset, or provenance issue prevents valid qualification.

Use bounded authorized recovery where appropriate.

Do not interpret operational blockage as a scientific failure.

## 172. Final research decision

After all available qualified experiments, choose the strongest defensible outcome.

### Outcome A — B9 is substantially stronger

B9 establishes:

- Correct verified elastic execution.
- Meaningful native latency improvement over B8.
- Preserved acquisition-expenditure protection.
- Acceptable scheduling success.
- Clear mechanism evidence.
- Strong modeled stress behavior.

Recommend B9 as the final practical method.

State the strength of independent confirmation separately.

### Outcome B — B9 improves latency but has mixed scientific trade-offs

B9 is faster, but:

- Expenditure increases materially; or
- Scheduling success worsens; or
- Verified execution becomes less reliable; or
- Some supported structures regress substantially.

Recommend only the claims supported by the actual trade-off.

Do not describe B9 as universally superior.

### Outcome C — B9 and VTO-Elastic are equivalent

B9 may still provide a useful practical improvement over protected B8.

However, the empirical results do not establish a distinctive structural runtime advantage.

Recommend a theory-led paper emphasizing:

- Exact acquisition characterization.
- Capacity-conditioned forcing.
- Checkable deadline–charge certificates.
- Verified execution.
- Matched expenditure mechanism.

Do not manufacture a structural speedup claim.

### Outcome D — B9 remains primarily modeled evidence

The CPU mechanism works, but native qualification or final native execution does not establish the predicted benefit.

Retain the strongest valid B8 evidence.

Present B9 only as a scoped modeled or preliminary execution refinement if scientifically useful.

Do not describe it as a validated final native scheduler.

### Outcome E — B9 fails correctness

Reject the B9 implementation for this paper.

Preserve the counterexamples and negative evidence.

Return to the strongest valid frozen B8 method and mathematical contribution.

## 173. Do not initiate another research direction

This is the final substantive algorithm-development cycle.

If the selected method fails after the authorized development alternatives and qualification correction:

- Stop trying to redesign the research.
- Preserve all valid evidence.
- Complete the mathematical review packet.
- Complete the strongest defensible statistical interpretation.
- Narrow unsupported claims.
- Prepare the final paper around the established contribution.

Do not introduce B10, B11, or another unrelated method as an automatic response.

Do not continue experimenting indefinitely.

The researcher has invested substantial effort in the existing mathematical framework.

The final task is to establish its actual scientific value and present the strongest honest result.

## 174. Final release acceptance checklist

Before declaring the final B9 research release complete, verify:

### Research preservation

- Original research objective unchanged.
- Original mathematical task preserved.
- Original conditional acquisition semantics preserved.
- Original backbone and tools preserved.
- Existing B7 and B8 evidence intact.

### Mathematical correctness

- Scoped theorem stated correctly.
- Assumptions documented.
- Counterexamples retained.
- Residual composition justified.
- Independent verifier qualified.
- Human proof-review status recorded.

### Implementation correctness

- Immutable execution prefix.
- Correct acquisition accounting.
- Guard-aware dispatch.
- Resource safety.
- No hidden future information.
- Actual artifact adoption.
- Verified candidate replacement.
- Information protection.
- Timing admission.
- Stale-candidate rejection.
- Explicit overrun handling.
- Budget-safe recovery.

### Experimental integrity

- Frozen development selection.
- Corrected scoring.
- Strong baselines.
- Fair matched comparisons.
- Complete qualification.
- Final algorithm freeze.
- Complete main evaluation where authorized.
- Explicit treatment of blocked independent work.
- No selective reruns.
- All negative outcomes retained.

### Scientific analysis

- Acquisition expenditure.
- Joint scheduling success.
- Failure-aware latency.
- Physical latency.
- Modeled stress.
- Mechanism replication.
- Computation overhead.
- Dataset diversity.
- Structural applicability.
- VTO-Elastic relationship.
- Correct statistical interpretation.

### Reproducibility

- Source snapshot.
- Implementation diff.
- Scientific manifests.
- Raw records.
- Traces.
- Verification receipts.
- Statistical scripts.
- Figures and tables.
- Claim-evidence matrix.
- Archive integrity.
- Final researcher documentation.

Any incomplete item must be explicitly identified.

A scientifically transparent partial completion is preferable to a misleading declaration of full success.

---

# PART XXXI — FINAL DELIVERABLES

## 175. Required deliverable package

Return the following final deliverables.

### Deliverable 1 — Final method implementation

The actual integrated B9 implementation, isolated from frozen B8.

Include the exact source revision and diff.

### Deliverable 2 — Formal algorithm specification

Clear pseudocode, state definitions, decision rules, invariants, and exceptional behavior.

### Deliverable 3 — Mathematical validation

Scoped theorem, proof, counterexamples, independent checks, and limitations.

### Deliverable 4 — Autonomous development report

All materially different strategies attempted, supporting hypotheses, negative results, and selection rationale.

### Deliverable 5 — CPU correctness evidence

Regression tests, adversarial suite, exact references, nonanticipativity, budget safety, resource safety, and continuation re-verification.

### Deliverable 6 — Modeled scientific evidence

Nominal durations, conservative durations, stress, mixed durations, beyond-envelope behavior, and component ablations.

### Deliverable 7 — Native qualification

Complete frozen inventory, results, audits, engineering thresholds, and GO/NO-GO receipt.

### Deliverable 8 — Main physical evaluation

Complete contemporaneous comparison on the 64-investigation development population, if authorized.

### Deliverable 9 — Independent confirmation

Complete exposure evidence and results, or the precise reason this study remains blocked.

### Deliverable 10 — Additional mechanism evidence

Controlled native stress and other justified focused studies where qualified.

### Deliverable 11 — Corrected scoring evidence

Uniform label validation, corrected scoring, original retained records, and unscorable coverage.

### Deliverable 12 — Statistical analysis

Prespecified tests, effect sizes, paired confidence intervals, failure-aware comparisons, and complete negative findings.

### Deliverable 13 — Final paper contribution matrix

Supported mathematical, algorithmic, experimental, and applicability claims.

### Deliverable 14 — Publication-ready figures and tables

Reproducible source data and plotting scripts.

### Deliverable 15 — Reproducibility archive

Verified complete scientific archive and compact reviewer packet.

### Deliverable 16 — Exact operator instructions

Working launch, monitoring, resume, audit, and archive-verification commands.

### Deliverable 17 — Final research verdict

An independent, critical assessment of the strongest defensible paper version and remaining ICAPS-level weaknesses.

## 176. Authorization to execute

This prompt authorizes:

- Local source inspection.
- Isolated B9 development.
- Necessary implementation changes.
- CPU correctness testing.
- Modeled experiments.
- Bounded alternative strategy development.
- Scoring correction.
- Preparation of frozen native inventories.
- Native preflight on PI.
- Native qualification on authorized and available PI resources.
- One documented qualification repair and repeat when permitted.
- The final main native campaign after passing all required gates.
- Qualified independent confirmation.
- Qualified controlled native stress.
- Scientifically justified optional studies within the available execution budget.
- Final statistical analysis.
- Scientific reporting.
- Archive generation.

Do not request repeated approval for routine steps already authorized by this specification when all relevant gates and resource permissions are satisfied.

However, stop and obtain researcher involvement when:

- Necessary files cannot be recovered.
- Interactive authentication is required.
- GPU ownership or authorization is uncertain.
- Existing active experiments would be disrupted.
- The authorized execution budget would be exceeded.
- A mathematical or scientific assumption requires changing the original research problem.
- A destructive operation is proposed.
- Publication, remote push, or release approval is required.

Do not bypass existing approval, authentication, ownership, or cluster policies.

Do not commit or publish to the protected original branch without authorization.

## 177. Final instruction: scientific autonomy without research-direction drift

You have been given a detailed scientific specification because this is the final opportunity to strengthen BICAS-VL.

But you are not restricted to mechanically executing every suggested implementation detail.

You are expected to use your own intelligence.

If the evidence demonstrates that a particular strategy does not serve the original objective, investigate the problem.

Develop a better strategy.

Use mathematical reasoning.

Inspect the actual implementation.

Perform controlled experiments.

Learn from unsuccessful attempts.

Simplify unnecessarily complex solutions.

Improve correctness.

Improve computational efficiency.

Improve the expenditure–latency–feasibility trade-off.

Improve the connection between theory and actual execution.

Explain what you changed, why you changed it, and what evidence justifies the change.

However, the following remain immutable:

**The original scientific problem.**

**The original information-aware acquisition objective.**

**The original conditional scheduling semantics.**

**The hard-budget, deadline, resource, and causal constraints.**

**The requirement for fair scientific comparison.**

**The requirement to report all genuine results, including failures.**

**The final development boundary.**

You may change the strategy used to achieve the research objective.

You may not change the research objective to make your strategy appear successful.

Do not optimize the final evaluation population.

Do not invent results.

Do not weaken the baseline.

Do not conceal unfavorable outcomes.

Do not extend the research indefinitely.

The desired outcome is a correct, meaningful, novel, experimentally grounded and reproducible research contribution suitable for serious consideration at ICAPS 2027.

The final research principle remains:

**Observe early. Commit late when information can prevent unnecessary irreversible expenditure. Speculate only when needed for feasibility. Execute the verified conditional policy without unnecessary waiting.**

Begin by inspecting the actual existing implementation, preserving the complete B8 evidence, verifying the available scientific inputs, and producing the initial B9 implementation and experiment-readiness plan.

Then execute the authorized staged research program.

Do not stop at producing a plan when the implementation and experiments can be performed within the available authorization.

Use your independent research judgment throughout the process.

Complete the final scientific evaluation and return the actual measured evidence.

This is the final authorized improvement cycle for BICAS-VL.