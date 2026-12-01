# PARSEC-VL conditional scheduling research report

## Executive summary

The strongest result is a **completion improvement under irreversible budgets**
in a declared conditional graph. An offline exact reference was validated
against a separate exhaustive enumerator. It solved 40 development and 80
frozen cases across ten families. On the 24 frozen cases where the actual
fixed-lead E5 selector maps to the reference, all three E5 profiles made
operationally optimal choices. The mean blocking root decision for further
E5 was 27.63 ms. The measured recoverable operational gap in that matched
selector slice was zero.

The selected experimental policy checks the joint global and actor budget in
every still-compatible scenario, crediting each already-dispatched, usable
operation once. It completed all 80 frozen cases. The broader projection of
legacy headroom protection completed robustly on 66, with 7% mean pathwise
budget-starvation probability. The policies tied on objective in the 66
mutually robust cases. The selected policy also tied statistically with the
best fixed strategy in this design, whose objective was 1.19 ms lower on
average. The result supports an empirical account of when cheap headroom
screens fail. An algorithmic novelty claim or a production E5 speed claim is
premature.

## A. Starting state

The task inherited the production E0–E5 runtime, three E5 performance
profiles, the prior downstream benchmark integration, and a paused source
audit. The active branch `icaps_27` and the requested `proj654` shared
`17fcdb1ea70a2d2eac12cc3f6b6a9f32b17e6f02` when the original baseline was
frozen. The current working tree also contains the preserved downstream
changes. The original archive and an isolated import of its baseline
controller were verified. [Source audit](icaps2027/SOURCE_AUDIT.md)

## B. Existing methodology

E5 rotates candidate leads, selects a lead using approximate scores, compares
no speculation against singleton speculative choices, and runs a reactive
executor. When necessary work fails, alternatives can be promoted, adopted,
or reranked within the replan cap. A charge occurs at dispatch, even if a
running result subsequently becomes obsolete. The calibrated profiles also
screen shared capacity-one roots. The latest profile's dependency-ready
guard is a separate check for safe early release inside supported plans.

## C. Related work

Classic conditional graphs and exact stochastic project scheduling provide
direct precedence. INTENT is a close budget-planning prior method, and
Speculative Actions and PASTE already trade off speculative spend and reuse.
The literature audit covers classical admission, information relaxation,
metareasoning, multi-agent scheduling, and visual speculation. It also marks
which primary methods lack a full comparison. [Literature matrix](icaps2027/LITERATURE.md)

## D. Formal problem

An instance has a finite acyclic dependency graph, operations assigned to
actors and renewable pools, a global worker limit, fixed nonnegative
dispatch charges, and a finite joint distribution of positive integer
durations and outcomes. Guards are conjunctions on earlier unconditional
observation operations. A legal dispatch needs available successful
prerequisite artifacts. A guarded operation can start before its guard
resolves only if declared eligible. It may supply a validated artifact to
other permitted operations while speculative. It counts toward completion
only when required in the realized continuation. Unused started work may
drain separately. Pending reservations and cancellation actions are outside
this reference.

A robust policy completes each positive-weight scenario. The primary
objective is expected answer-ready seconds plus 0.25 per charge. The model
also records time to a dead end, completion probability, charged cost,
unused charges and drain time. An infeasible policy receives no matched
objective. A successful observation probe may reveal an operational failure
without itself requiring success. Intrinsic missing artifacts and infeasible
initial budgets are explicit solver conditions.

## E. Exact reference

At time zero and each simultaneous completion batch, enumerate every legal
dispatch batch. Waiting for the next completion is available when work is in
flight. Each state stores the clock, per-operation starts, observed outcomes,
and indices of compatible scenarios. The transition groups scenarios by
elapsed time and the complete set of completed results. Survival to an
observed event updates the posterior. The policy uses the group, with
probabilities obtained from original relative weights, and never receives
the sampled future.

The recurrence minimizes expected terminal objective with rational arithmetic
and rejects any branch of nonzero probability that cannot complete. The
measure of progression is completed operations, so there are no zero-time
cycles. A time or state cap returns `LIMIT` without an optimum. The reference
is exact for completion-event policies. There is no assertion of equivalence
to continuous-time control. The clairvoyant lower bound solves each world with
clairvoyant information under the same physical activation and capacity rules.
An exported reachable policy map accompanies each exact result.

## F. Validation

The independent implementation uses scenario schedules, bit masks for
dispatch, direct capacity accounting, and per-tick completion scanning.
All 21 enumerator comparison instances agreed. Focused tests cover analytical
DAGs, actor caps, conditional reuse, survival information, simultaneous
completion, unavailable prerequisites, residual work, time/state caps and
the robust budget characterization over reachable histories.

In the six-operation example, after the probe's charge three units remain.
Early A1 leaves insufficient resources for B if B is required. Early B1 fits
both continuations because it counts toward B itself. Waiting yields a
4,375 ms objective. Early B1 yields 4,000 ms and the clairvoyant bound is
3,375 ms. Early A1 reaches completion in half of the scenario mass.

## G. E5 matched operational gap

The production component was measured on 24 single-actor, single-fallback
instances with fixed lead and reactive promotion. The two legal choices are
no speculation and starting the one fallback if resources allow. The adapter
runs the actual `PlanExecutor._choose_speculation`, with existing profile
parameters and an in-process evaluator. It uses exact evaluation of the
selected execution rule on the same scenario support. None of the 24 known
models had an operational gap for original, optimized, or further E5.

Multi-alternative reorderings, arbitrary plans, and cross-actor obligations
cannot be equated with this adapter. A separate broader projection uses
E5's lead-plus-whole-candidate reservation idea, with a common synthetic
priority rule. Its completion failure is an empirical result about that
projection. There is no claim that production E5 failed all these cases.

## H. Gap decomposition

The fixed-lead E5 candidate-class term and measured selection regret were
both 0 ms on the frozen known-model subset. Measured root blocking averaged
27.63 ms for further, 27.74 ms for optimized and 58.86 ms for original E5.
Because the adapter times a pre-dispatch decision with no in-flight work, this
is root delay, not an extrapolation from total planner busy time. The cheap E5
heuristic gave up 8.33 ms of operational objective on average but used about
0.06 ms at the root. A forced 64-rollout arm matched the exact decisions in
this suite with a mean 2.24 ms root decision. These rollout conclusions apply
to the measured graphs and seed, with no new tuning of actual profiles.

Reversing the outcome prior increased mean known-model objective by
162.29 ms. Exhaustive ranking under the wrong prior explained all of that
mean change in this sample. Shortening the lead duration in the planning
model increased objective by 39.79 ms. These are fixed external-distribution
replays. There is no estimate of the marginal regret for another independent
random rollout seed.

## I. Budget audit

The production ledger enforces global and actor hard caps at physical
dispatch. The production selection screen asks whether a speculative branch
and the current lead fit the effective allowance. It has no complete
declaration of another actor's mandatory future work. In the abstract model,
hard-cap and immediately-ready-work screens had the same robust completion
count as the projection, 66/80, with slightly different mean starvation
probabilities. Summed reservation passed all 80 but suppressed savings when
only one alternative would become mandatory.

## J. Development alternatives

The 40 development instances were produced by seed 1701, four per family.
Three feasible candidates were compared using the same objective and
completion requirement. Contingent admission with fixed ordering scored
132,615 ms in aggregate. Adding posterior-weighted selective ranking scored
128,265 ms. Keeping the initial probability prior for ranking scored
128,415 ms. All completed 40/40. The frozen decision accepted the posterior
selective prototype by the predefined eligibility and objective rule and
retained both alternatives for ablation. There was no further tuning after
the held-out results.

## K. Selected experimental contribution

The opt-in research policy combines an observation-based feasibility screen
with an inexpensive latency-minus-waste ranking. The central finding is the
observable effect of differing reservation semantics. The fixed-order and
static-prior ablations delimit how much value comes from ranking and
conditioning. The policy is an offline experimental arm, and the production
controller and all historical E5 profile definitions are preserved.

## L. Algorithm and proof scope

At each event, dispatch ready mandatory work before considering speculation.
For a proposed batch, let `P` contain paid operation identities including
the proposal. Let `M(w)` be the mandatory operations in a compatible world.
Require the cost of `P ∪ M(w)` to fit every budget coordinate, global and
per actor, for every compatible world. The per-operation ranking averages
a proxy for hidden time when needed and a charge penalty when unused.
Try the highest positive gain first, subject to resource and budget fits.

**Proposition.** Given feasible physical admission, fixed charges, finite
mandatory DAGs closed under successful data prerequisites, and observable
unconditional guards, the set-union test is necessary and sufficient for the
existence of a robust budget-feasible continuation. The sufficiency statement
assumes required tool attempts have the outcomes needed by their consumers
and required goals, there are no deadlines, and draining jobs eventually
release resources.

Necessity follows because every world must pay for both its mandatory work
and all paid operations, with overlapping identities counted once.
Sufficiency follows by waiting for pending work, running unpaid unconditional
observations in a feasible order, discarding resolved incompatible scenarios,
and dispatching remaining mandatory operations in topological order. A
prefix that is useful in a world is used exactly once. An induction on
subsequent observed events preserves the cap because mandatory work is
included in every applicable remaining union and observation only removes
possible worlds. This proves budget feasibility, not correctness of learned
models, discovery of useful speculative choices, or success with arbitrary
new plans.

## M. Frozen evaluation

The frozen manifest used seed 11127, eight problems per family, and a
different seed from development. All 80 attempted and completed experiments
obtained an exact reference. The exact search used 4–4,524 expanded states
per instance with median 43. The largest measured search was 0.220 s.
Policy values are exact expectations within each model. Wall-clock costs
were measured and carry scheduling noise.

| Policy | Robust / cases | Mean completion probability | Mean robust objective (ms) | Mean optimality gap |
|---|---:|---:|---:|---:|
| Sequential | 80/80 | 100% | 3813.06 | 16.19% |
| FIFO | 80/80 | 100% | 3557.25 | 8.03% |
| Critical-path list | 80/80 | 100% | 3532.25 | 7.10% |
| Fixed width 1 | 62/80 | 88.75% | 3217.82 | 8.30% |
| Legacy screen projection | 66/80 | 93.00% | 3152.35 | 1.46% |
| Summed reservation | 80/80 | 100% | 3414.56 | 3.49% |
| Further E5, matched slice | 24/24 | 100% | 1987.08 | 0% |
| Selected contingent screening | 80/80 | 100% | 3322.88 | 1.20% |
| Best fixed | 80/80 | 100% | 3321.69 | 1.11% |
| Exact nonanticipative | 80/80 | 100% | 3289.75 | 0% |
| Clairvoyant | 80/80 | 100% | 3015.19 | — |

Means above differing robust subsets cannot be subtracted directly. On the
66 jointly robust projected-screen comparisons, the means tied exactly
and the selected median gap closure was zero. Against critical-path list
scheduling, the selected policy gained 209.38 ms on average, with a paired
instance bootstrap interval of [128.38, 299.81] ms. Against fixed width
on their 62 jointly robust cases it gained 107.34 ms with bootstrap interval
[44.19, 188.23] ms. Against best fixed, the gain was −1.19 ms with interval
[−12.81, 9.31] ms. These are descriptive intervals over the constructed
instance set. The largest paired gain over critical-path list was 1,290 ms.
Completion and large delays from intrinsic failure must be treated
separately when extending the domain.

## N. Ablations

The 14 restored robust cases include four exclusive, six prefix reuse,
three shared-budget and one contention case. The legacy projection
completed on 20/30 tight cases, 26/30 with one extra call and 20/20 with
two extra calls. The selected policy completed all of each. Compared with
summed reservation, it saved 91.69 ms on average over the 80 matched cases.
Fixed ordering with the same contingent screen was slower by 61.19 ms.
Static-prior ranking tied posterior scoring on held-out aggregate objective.
Disabling newly considered speculative branches after the root cost
1.25 ms on average. Negative serial, fork–join and unfavorable controls
retained the exact operational objective. The independent family
exposed remaining critical-path/list-order gaps.

## O. Robustness and limitations

Reversing the contingent policy's priority prior preserved robust
completion, but cost 151.31 ms more on average. Hard budget checks use
compatible support independently of that altered score. The outcome and
duration shifts for the production selector are reported in H. The larger
stress release contains 18 instances with 12, 16 or 24 operations and
nonunit charges. All budget-safe policies completed their scenarios.
Within 3,000 states or one second, all 18 exact searches returned `LIMIT`.
No optimality gaps are reported for them.

The reference uses fixed capacity, declared costs, and stationary scenario
durations given the scenario. It lacks load-dependent service time, timed
races outside completion epochs, further discoveries, cancellable physical
calls, unrestricted replanning, and visual answer accuracy. The isolated
blocking analysis has no new cold/warm pool experiment. A modeled
10/50/250 ms added-delay sweep and separate historical scaling are available.
Compared with actual E5 on the matched slice, the selected method lost
11.67 ms on mean operational objective and saved 15.94 ms using the measured
root-delay accounting. That counterfactual is specific to the CPU adapter.
Full overlapped planning and execution requires separate timing evidence.

## P. Practical and historical evidence

Eighteen CPU-only sign fixtures completed with the expected answer, four
physical calls per run, and a recorded overlapping pair per run. They use
scripted model and local tool transports. An actual controller replay with
two exogenous fallback outcomes charged two and three calls, both within
the declared budget. The fixture exercises the existing controller;
it does not execute the new abstract policy in the visual runtime.

The historical 430-trial controlled crossover remains accessible. Fitting the
125 one-worker fallback observations at the five injected delays yielded
OFF intercept 0.35779 s and slope 7.04789, E4 intercept 0.35324 s and slope
3.98671, and further E5 intercept 0.41712 s and slope 4.00242. The estimated
further-versus-OFF crossover is 19.5 ms. The E4–further intercept difference
of 63.88 ms includes controller and execution effects. It is not a direct
measurement of deliberation alone.

All 12 historical FSC147 tasks completed in each arm. OFF, optimized and
further E5 had mean answer times of 6.856, 6.718 and 6.882 s and exact
answers of 5, 6 and 6. The historical latency contrast between further and
optimized crossed zero. None generated declared plans. No additional real
inference or tool-service trials were run for this research study.

## Q. Contribution and supported claims

The study identifies a boundary between E5 decision quality on a directly
matched case class and projected legacy budget admission on broader
contingent workloads. It contributes a validated exact comparison package,
a scoped feasibility characterization, and frozen evidence of a completion
effect. It exposes a negative result for decision-quality improvement on the
matched E5 subset and against the best fixed benchmark.

## R. Verification

The targeted check passed 61 tests covering the exact reference, the existing
scheduler, budgets and speculation. The source identity, effective
configuration, frozen manifest and every held-out checkpoint were verified.
A resumed release verified the same 80 cached raw artifacts. Figures and
tables were regenerated from their checksums. The full offline suite passed 895 tests and 451 subtests, with three existing pandas warnings. The reproduction package includes the recorded result.

## S. Reproduction

See the CPU-only command sequence and artifact map in
[Reproduction instructions](icaps2027/REPRODUCIBILITY.md). The source
contains independent validation, exact DP, fixtures and result builders. The
development decision and held-out manifest identify the evaluated method.
The recorded results and unexecuted service-validation scope can be inspected
without any new model request.

## T. Publication readiness and novelty

**No-go for a long methodology paper on current evidence.** The 5% recoverable
gap on 25% of development cases was not reached in the production-matched
slice. The selected policy cannot close an operational gap that is absent.
Relative to the projected legacy screen, the positive result is completion,
not objective gap closure on jointly robust pairs. Relative to best fixed,
the measured objective difference remains small and its interval includes zero.
Related work on conditional resource scheduling and expensive tool-use
planning limits novelty. A workshop or carefully scoped empirical short paper
is plausible after a broader production match and human literature and
manuscript review.

| Dimension | Rating | Reason |
|---|---:|---|
| Planning relevance | 8/10 | Nonanticipativity and irreversible admission are explicit. |
| Problem formulation | 7/10 | Clear finite scope, though timing and replanning are restricted. |
| Algorithmic originality | 3/10 | The feasibility calculation is a specialization of established ideas. |
| Theoretical support | 6/10 | Precise invariant with independent scope validation. |
| Baseline strength | 6/10 | Exact, best-fixed, list scheduling and actual selector. External integrated policies are absent. |
| Experimental rigor | 7/10 | Frozen split, dual references, raw checkpoints, controls and ablations. |
| Practical effectiveness | 4/10 | Completion effect is modeled. New policy has no measured real-tool speed. |
| Reproducibility | 8/10 | CPU-only stages with identity locking, raw data, and regeneration. |
| Overall readiness | 5/10 | Empirical study has a defensible result with limited external validity. |

These are qualitative research judgments. They do not estimate acceptance.

## U. Remaining work

A stronger paper needs a matched production model for multiple fallbacks and
shared declarations, a faithful close external competing implementation, and
an evaluation of resource contention and overlap in the actual runtime.
Real-tool work needs separate authorization and a finite plan with declared
costs and provenance. Pending reservations, changing duration distributions,
arbitrary replanning, and visual quality require additional theoretical and
experimental work. The validated reference is intentionally kept isolated from
production execution.
