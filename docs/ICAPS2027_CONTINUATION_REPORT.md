# ICAPS 2027 research continuation

## A. Starting state

The starting point was branch `icaps_27` at `17fcdb1`, with the downstream
benchmark and earlier research changes still in the working tree. The
checksummed starting snapshot is byte-identical to the preceding research
source package. Its SHA-256 is
`072569dfbc130b808f94c7f97ac5e41f943236b69d914ea508be16881b87f97f`.
The previous verifier passed 61 targeted tests and verified 80 archived
instances. The previous smoke reproduced the 4,000 ms exact objective, the
4,375 ms FIFO objective and 0.5 completion probability for the legacy
projection. A separate run from the frozen source reproduced the prior
40-case pilot and 80-case held-out set with identical operational metrics.
The working tree was preserved throughout.

The main experiments used Python 3.11 on a shared x86-64 host reporting 64
logical CPUs and Intel Xeon Gold 6544Y processors. Exact solving and fixtures
were CPU-only. The NVIDIA driver was inaccessible to this session. The
environment snapshot and test transcript accompany the evidence. The
[earlier report](ICAPS2027_RESEARCH_REPORT.md) remains a separate result.

## B. Limitations carried forward

The earlier matched 24-case single-fallback subset put actual E5 at its
restricted exact reference. The lead-only projection was robust on 66 of
80 instances. The earlier scenario-wise screen was robust on 80 of 80.
The projection used abstract obligations beyond the current E5 model-facing
protocol. It therefore established a possible failure mode in a particular
admission rule. The earlier selector did not offer an adaptive advantage
against its best fixed reference and did not execute the new policy through
the live capability lifecycle.

## C. Source and semantics

| Research concept | Existing production behavior | Extended host contract |
|---|---|---|
| Required work | Execute the active branch of an OR-style plan. Alternatives compete to satisfy a common goal. | Each supported world defines its own set of independently required operations. |
| Activation | A primary goal can fail and trigger promotion or replanning. | A conjunction of outcomes from named unconditional probes activates a declared operation. |
| Paid reuse | An adopted alternative reuses completed backend payloads and publishes evidence to the active memory. | The same stable operation ID can be required in multiple worlds. Its charged payload is adopted at most once. |
| Inputs and dependencies | `validate_plan` requires authorized tools, valid arguments and actor-local image IDs. | Reuses the validator and capability preparation. Dependencies and bindings belong to a single actor. |
| Actor budgets | `BudgetManager` and `BudgetAdapter` account for global and per-actor charges. | The same manager checks future declared charges and admission in one lock acquisition. |
| Observation scope | Results enter one actor's memory. Orchestrator communication has separate rules. | Actors share binary guards by host declaration. Tool results and artifacts stay actor-local. |
| Supported worlds | The original runtime estimates duration and success per tool for decisions. | The host supplies finite joint weights and supported probe outcomes. |
| Replanning | E5 can reevaluate alternative branches and promote a candidate. | One closed declaration per shared ledger. Graph updates and runtime discovery of obligations remain out of scope. |

None of the 14 historical starvation instances maps faithfully onto the
original OR-style protocol. Eleven can be relabeled as binary guard graphs
under the extended contract. The remaining three contain cross-actor data
dependencies. The 14 lack historical image, tool, and evidence semantics for a
physical replay. The record contains all 14 names and individual dispositions.
See `historical-supplement.json` in the evidence bundle.

## D. Formal problem

A declaration consists of a topologically ordered set of operations. Each
operation has an owner, a renewable pool, a nonnegative irreversible cost,
prerequisites, and an optional conjunction of earlier unconditional probe
results. A finite joint world specifies integer durations and outcomes, with
positive integer mass. A world requires every operation with a true guard,
including each required prerequisite. The scheduler can dispatch an eligible
speculative operation while its guard remains unresolved. Charged work uses
one operation identity regardless of how many worlds need it.

A history includes dispatches, elapsed time, and simultaneous completion
batches. Its support consists of worlds that could produce that history.
A policy is nonanticipative when it uses only this history. All worlds must
complete the declared obligations to qualify for the objective
`J = E[T_answer] + λ E[charged units]`. The main abstract evaluation uses
250 ms per charge unit. The fixture evaluation uses 15 ms per call when
ranking decisions and measures actual time in seconds. It also records
physical drain, elapsed time to required evidence, waste, and charges.

## E. Exact reference

The existing finite-support dynamic program was reused. The new generators,
restricted policy classes and independent replay exercise two distinct probes,
correlated outcomes and durations, simultaneous completions, incomplete
support, heterogeneous costs, resource contention and actor limits. For each
legal dispatch batch, the recurrence advances to the next completion,
partitions compatible worlds by time and observation, and searches the
probability-weighted continuation. It also permits waiting for a running
operation. The independent search enumerates starts and uses a separate
integer-tick transition implementation. It agreed with the exact objective on
24 analytical instances and the separate three-probe diagnostic.

The DP is exact within the completion-event action class, with no arbitrary
timed wake-ups. Root-only optimizes root work and forbids later unresolved
speculative starts. The fixed-list oracle enumerates every ordered subset of
eligible speculative operations in each small instance and can skip inactive
or unaffordable operations. It is a strong instance-specific reference with
foreknowledge of the distribution. Clairvoyance relaxes the information
constraint and is used as a lower bound. The solver preserves explicit
limit status under a 100,000-state limit and 12-second wall limit per solve.

## F. Benchmark populations

| Set | Cases | Coverage |
|---|---:|---|
| Smoke | 4 | Three analytical workloads and one tight-budget fixture workload |
| Independent analytical | 24 | Small integer times, two probes, independent and correlated observations, duration correlations |
| Pilot | 60 | Ten cases across each of six generator families |
| Frozen held-out | 108 | Eighteen each of independent, correlated, actor-tight, shared-prefix, survival, and negative controls |
| Budget frontier | 48 | Twelve structures over four global slack values |
| Mixed stress | 36 | Up to 20 operations with shared foreground and background pools |
| Production fixtures | 18 | Twelve Category B and six Category A workloads, each repeated three times per policy |
| Diagnostics and planning | Supplementary | Three-probe witness, actor-count sensitivity and a 108-run production selector microbenchmark |

Small abstract workloads have four to six operations and three or four worlds.
The six families are intentionally balanced rather than sampled from a
deployed agent distribution. Category C is abstract. Category B uses the
extended production contract in both arms. Category A uses an equivalent
single fallback supported by current E5. The test inputs in A and B are
generated sign images with deterministic local service transports.

## G. Adaptive value

The hand-checkable progressive case observes the early probe at 1,000 ms
while the late probe remains unresolved until 2,600 ms. At launch, both
fallbacks appear equally promising and compete for one pool. Waiting until the
early result gives the controller the appropriate crop prefix. Its modeled
objective is 3,830 ms, equal to the adaptive exact optimum. Root-only costs
4,330 ms and the best fixed priority list costs 4,195 ms. The exact trace and
the online trace are in the smoke record. The supplemental diagnostic
exercises a second observation while a third remains unresolved.

The exact adaptive policy improved on root-only in 71 of 108 held-out cases,
with a mean saving of 280.0 ms and at least 5% in 52 cases. It improved on
the stronger fixed list in 31 cases, with a mean saving of 42.5 ms and at
least 5% in six cases. The 95% paired bootstrap interval for that mean
difference is [25.7, 61.9] ms. Exact adaptive still costs 293.0 ms more on
average than the clairvoyant lower bound. Seventeen of the eighteen negative
controls tie the selected policy and the exact reference. In
`v2-heldout-negative-14`, declaration ordering starts operations 0, 1 and 2
instead of 0, 1 and 3. The resulting objective is 4,375 ms instead of 3,925 ms,
with four calls in both schedules. Archived experiment records are unchanged.

## H. Budget-feasibility frontier

On the held-out split, the legacy-inspired and ready-only arms are both
robust on 73 of 108. Using the selected ranking with the screen removed is
robust on 84 of 108. The protected policy and the conservative union screen
are both robust on 108. The scenario-weighted mean case completion
probabilities are 0.890, 0.894, 0.949 and 1.000, respectively. All five
operate in the hard-cap ledger model. The failures are cases where remaining
necessary work cannot be paid after an optional dispatch.

With zero global slack, the legacy-inspired and ready-only rules finish
every world on 2 of 12 frontier structures. The protected rules finish
12 of 12. With one to three units of global slack, the legacy-inspired
rule stays at 11 of 12 because at least one actor ceiling still binds.
A separate witness shows that global allowance alone admits a contested
operation even when that actor needs the same allowance for a different
continuation. In the shared-prefix witness, paying the prefix once is
feasible world by world. Reserving for the union of the two mutually
exclusive suffixes rejects the same dispatch. This shows a possible cost
of over-reservation even when both approaches preserve completion.

## I. Development and selection

The pilot first separated the effects of stronger admission and stronger
ranking. Root-only restrictions left 252.1 ms on average recoverable by the
exact solver. Static-prior scores discarded useful information after the first
probe. Posterior-greedy scores reacted to observations after they arrived
and missed the option to keep a contended slot free until then. One-event
deferral improved on posterior-greedy by 26.2 ms in nine of 60 cases and tied
in the other 51. The best fixed list still led by 18.7 ms on average.
No new multi-step optimizer was selected. One-event deferral was retained to
test the identified mechanism under the same support-wise ledger.

The pilot and final settings, source and manifest digests were saved before
held-out execution. The preliminary pilot and smoke produced before the
reporting additions remain under their development output names.

## J. Method

```text
Validate authorized tools, actor-local bindings and every supported world.
Open a single declaration on the shared ledger.
At launch and after observable completions:
    Publish completed mandatory work. Adopt eligible private payloads once.
    Narrow the support and invalidate queued operations ruled out by observations.
    Offer data-ready mandatory work before speculation.
    Score each eligible prefix by expected hidden time minus wasted-call penalty.
    In a pool with one free slot and competing prefixes:
        Estimate the next informative completion already running or offered.
        Partition support by the public outcomes that completion could reveal.
        Defer if the expected best remaining score exceeds the immediate score.
    Offer the remaining ranked prefixes through the existing scheduler.
    At admission, atomically check remaining global and actor obligations.
    At backend start, recheck current eligibility and make the charge irreversible.
On completion or failure, cancel unstarted work and wait for physical drain.
```

The score clips saved lead to the expected duration of the prefix and to
the remaining time before its last unresolved guard. A conditional estimate
uses the weights of compatible worlds. The lookahead integrates the positive
maximum of this score in each partition. It only considers the next
informative probe among running and selected operations. The implementation
uses small loops over candidates and worlds with no online exact solve or
Monte Carlo. Runtime conditions use validated tool-result observations.
The abstract benchmark also allows support updates from completion timing.

## K. Why the admission rule preserves declared affordability

Let \(S\) be the current support and \(M_s\) the required identity set for world
\(s\). Let \(P\) be paid or pending declared identities after the proposed
reservation, and let \(C\) be the current charged-or-reserved vector including
that proposal and other tool work. Each admitted state satisfies
\(C + c(M_s \setminus P) \leq B\) for every \(s \in S\), coordinatewise over
the global and actor budgets. `BudgetManager` checks the equivalent maximum
outstanding requirement in each coordinate before mutating either balance.

Narrowing support only removes constraints. Making a pending charge
irreversible changes neither side. Cancelling a pending call reduces the
charged-or-reserved balance. It restores the outstanding obligation by at
most that amount in any world. Duplicates cannot provide a second credit.
External tool calls on the same ledger consume the same balances and provide
no declared-operation credit. The ledger rejects them when the inequality
would fail. If supported required calls succeed, dependencies close, and
resources eventually become available, the remaining required work can
execute serially if necessary. This proves affordability, not a bound on
latency, prediction quality, or correctness of the evidence. Unexpected tool
failures and outcomes outside support terminate the declaration. Dynamically
discovered duties remain outside its guarantee.

## L. Production implementation

`execute_contingent_plan` is the opt-in host entry point. It uses
`HarnessRuntime`, the existing scheduler and resource pools, the shared
budget adapter and manager, and actual capability prepare/backend/finish
methods. Existing model-facing E5 plans retain their previous semantics.
Speculative backend output completes in a private copy of the relevant
actor's memory. A valid selection replays the capability's finish phase
into that actor's current memory and never reinvokes the backend. Dependent
arguments are bound after the actor's prerequisite has been adopted. The
runtime records declared actions and worlds, budget decisions, scheduler
timestamps, observed guards, adoption events, actor evidence and physical
invocations. It returns to the host after drain even if required evidence was
ready earlier.

The race tests cover simultaneous actor admission, external tool reservations,
stale eligibility between reservation and start, reservation refunds, and
the non-refundable cost of a dispatched failure. The production fixtures
test a real crop binding and actor isolation. The contract uses unit charges
and one active declaration per ledger. Heterogeneous charges, more general
timing information and dynamic plan updates are abstract-only capabilities.

## M. External baseline and novelty boundary

Conditional activities, nonanticipative scheduling, costs incurred at start,
safe-state admission, and speculative output reuse have established
precedents. The external-derived execution control is a critical-path
early-start list with the same prerequisites and resources. The stronger
fixed-list reference enumerates all optional subsets and priority orders
within its finite class. This adapts the priority component of Stork's work.
A complete Li–Womer rollout, conditional scheduling solver, or trained
INTENT implementation was outside this comparison. The pre-existing
scenario-selective ranking is stronger than the prototype on aggregate
objective. The [literature matrix](icaps2027/CONTINUATION_LITERATURE.md)
identifies the exact scope and closest open baseline.

## N. Frozen held-out evaluation

Goals and charges in this table apply to each row's robust subset.
Use paired results to compare policies evaluated on different robust subsets.
The timing column reports median root computation for online policies and
offline solve time where explicitly marked. Fixed-list selection time is
omitted because the selected list's evaluation alone excludes enumeration.

| Policy | Robust cases | Mean completion | Mean objective, ms | Mean exact gap | Mean charge | Median compute, ms |
|---|---:|---:|---:|---:|---:|---:|
| Serial | 108/108 | 1.000 | 6,131.8 | 55.01% | 3.30 | 0.019 |
| Critical-path early-start without speculation | 108/108 | 1.000 | 4,509.8 | 15.49% | 3.30 | 0.023 |
| Legacy-inspired hard cap | 73/108 | 0.890 | 4,033.4 | 3.74% | 4.05 | 0.026 |
| Ready-only protection | 73/108 | 0.894 | 4,033.4 | 3.74% | 4.05 | 0.028 |
| Summed obligations | 108/108 | 1.000 | 4,044.2 | 3.19% | 3.92 | 0.033 |
| Protected fixed priority | 108/108 | 1.000 | 4,024.5 | 2.69% | 3.99 | 0.036 |
| Existing scenario-selective | 108/108 | 1.000 | 3,974.3 | 1.21% | 3.89 | 0.042 |
| Static-prior ranking | 108/108 | 1.000 | 4,062.3 | 3.62% | 3.78 | 0.072 |
| Posterior-greedy | 108/108 | 1.000 | 4,031.0 | 2.64% | 3.81 | 0.064 |
| One-observation deferral | 108/108 | 1.000 | 4,001.9 | 1.83% | 3.74 | 0.073 |
| Best fixed list | 108/108 | 1.000 | 3,973.7 | 1.20% | 3.87 | — |
| Exact root-only | 108/108 | 1.000 | 4,211.2 | 7.48% | 3.70 | 6.98 offline |
| Exact adaptive | 108/108 | 1.000 | 3,931.2 | 0% | 3.74 | 22.69 offline |

The exact solver expanded a median 509.5 states and at most 4,594. The mean
paired saving against early-start was 507.9 ms [427.2, 592.9]. Against joint
fixed priority it was 22.7 ms [−24.8, 70.5]. The strongest fixed list beat
deferral by 28.2 ms on average. The corresponding interval for deferral
savings was [−64.6, 5.1] ms. The existing scenario-selective policy led by
27.6 ms [−64.6, 6.4] on the same 108 cases. Deferral closed 62.3% of the
fixed-list gap on the 31 positive-opportunity cases, a conditional diagnostic.
Its largest weakness was reusable-prefix workloads, where it trailed by
316.2 ms on average and lost 15 out of 18. These workloads reward earlier,
dependent speculation. Less evidence is available before their prefix can
be adopted. Statistical intervals are paired, exploratory 95% percentile
intervals over instances from 4,000 draws with seed 77177.

## O. Ablations and deliberation

With identical protected admission, posterior deferral saves 29.1 ms
[14.5, 46.8] over posterior-greedy and 60.4 ms [38.9, 85.5] over static-prior
ranking. Against posterior-greedy it wins on 17 cases, ties on 91 and has no
losses in this held-out set. Its modeled answer time averaged 3,067.0 ms
against 3,077.8 ms for posterior-greedy. The additional objective saving
comes from reduced charges. Its median root time was 0.073 ms and total
fixture decision computation around 0.22 ms per run. This overhead is small
beside the abstract individual improvements. On the complete fixture
population the marginal gain over posterior-greedy is small.

The actual Further E5 selector microbenchmark crossed three workloads,
three seeds and 64, 256 and 1,024 rollout caps. Median blocking times were
0.084 ms for forced heuristic, 9.53 ms for forced sequential rollout,
9.27 ms for adaptive-cold and 9.73 ms for adaptive-warm. The warm setup cost
is recorded separately. The cold gate chose local evaluation throughout
this small stratum. The warm gate chose two processes in nine runs. These
runs compare planning machinery on the E5-compatible graph class. They
do not transfer a parallel-rollout result to longer extended graphs.

## P. Robustness and larger mixed workloads

All four advertised-model perturbations preserve robust budget completion.
Reversing weights increased the objective by 52.3 ms on average, flattening
the weights by 20.6 ms, halving duration estimates by 79.1 ms and doubling
them by 2.9 ms. No perturbation introduces a new world. Unsupported outcomes
and backend failures are failure paths outside these perturbations.

On 36 larger mixed workloads the proposed policy was robust on all 36,
legacy-inspired on 30, and early-start and protected priority on 36 each.
The proposed method trailed early-start by 53.3 ms and posterior-greedy by
18.2 ms on average. Contending mandatory background work can make pursuing
lead an expensive choice even when budget is protected. The supplemental
actor-count sensitivity reassigns background workloads among up to four
actors with matched allotments. It is a modeled sensitivity study.

## Q. Practical execution

| Category | Policy | Completed | Mean elapsed to evidence or physical span | Mean physical calls |
|---|---|---:|---:|---:|
| A, shared single fallback | Actual default E5 | 18/18 | 212.0 ms physical span | 2.50 |
| A, shared single fallback | Host-declared lookahead | 18/18 | 190.3 ms physical span | 3.00 |
| B, extended declaration | Legacy-inspired | 33/36 | 187.2 ms to evidence on completing runs | 3.50 |
| B, extended declaration | Wait for guards | 36/36 | 249.0 ms to evidence | 2.67 |
| B, extended declaration | Static ranking | 36/36 | 189.6 ms to evidence | 3.50 |
| B, extended declaration | Posterior-greedy | 36/36 | 193.4 ms to evidence | 3.50 |
| B, extended declaration | One-observation deferral | 36/36 | 190.6 ms to evidence | 3.17 |

The supplementary actual **Further E5** comparison kept the primary fixed
and heuristic branch additions off so both policies had the same declared
operations. Both returned the expected text on all 18 paired runs. The
average physical-span advantage was 11.9 ms with 0.11 fewer calls for the new
method. Case means change sign. With synthetic primitives and only six
distinct workload configurations, this does not establish a robust speedup.

On B, the legacy-inspired arm failed all three runs of one tight plan. On
the 33 mutually complete runs its answer-ready mean was within 1.1 ms of
the selected method. The proposed method saves 58.5 ms to evidence against
waiting and spends 0.50 additional calls. It saves 2.8 ms and 0.33 calls
against posterior-greedy. Static ranking was 1.0 ms faster on mean, using
0.33 more calls. Mean time until the host could return was 216.0 ms for the
proposed method, because it drains started work. Actor-local crop tests
confirm one physical invocation of the adopted prefix and one correct
bound OCR result. The model replay agrees with completion and charges on
60 of 60 matched runs. Its mean absolute time error is 50.2 ms and the
median signed fixture-minus-model error is −44.7 ms. Fixture image
processing, estimate error and scheduler timing are relevant at this scale.

There were zero real service calls or VLM-generated decisions in this
continuation. A six-plan actual-result manifest passed offline preflight,
bounds execution at 72 tool dispatches and is ready for an authorized tool router.
Unobserved execution on real backends and behavior during open-ended agent
operation remain distinct empirical questions.

## R. Scientific contribution and novelty answers

1. The problem is whether tool work can run before activation under shared,
   nonrenewable global and actor budgets while preserving declared future work.
2. Conditional schedules, stochastic policy search, activity start charges,
   safe-state admission, and speculative reuse all have precedents.
3. The failure isolated here is the permanent loss of a feasible branch after
   work for a different branch was charged, despite never exceeding a hard cap.
4. The implementation combines atomic support-wise admission with a local
   policy that can leave a contended pool idle until a nearby probe resolves.
5. Current evidence does not establish the rule as a distinct algorithmic
   invention. Its empirical and engineering value is the controllable,
   instrumented reuse point inside an existing visual tool runtime.
6. The closest measured competitors are the protected scenario-selective
   policy and instance-optimized fixed priority. Conditional scheduling,
   stochastic rollout and INTENT are the nearest complementary literatures.
7. Declared affordability is preserved under the stated assumptions.
   Event-model optimality follows from full enumeration within that class.
8. The matched ablations isolate call-budget safety and the narrow value of
   one-event deferral. The 108-case set establishes when each helps.
9. The actual runtime dispatches, charges, isolates and adopts fixture
   outputs under the new contract.
10. The measured planning effort is small. Evidence for practical superiority
    over strong baselines remains weak after model mismatch and drain.
11. Fixed or already-decided graphs gain little. Shared-prefix and mixed
    workloads can favor simpler rankings.
12. Broad runtime acceleration, real-VLM quality, calibrated out-of-support
    prediction, and general algorithmic novelty remain unsupported.

## S. Verification

The repository suite passed **901 tests and 451 subtests**, with three
existing pandas downcasting warnings. The continuation includes six new
production and ledger tests. Targeted lint and whitespace checks passed.
The exact verifier checked every frozen record, artifact digest, bound and
manifest. Supplement scripts record input lineage and checksums. Initial
development exposed a missing context argument during preparation and a
fixture assertion that omitted the grounding image. Both were corrected
before the held-out run. The full offline suite ran with local loopback
enabled for test HTTP fixtures. A second full launcher run reproduced identical
abstract operational results across analytical, pilot, held-out, frontier and
stress cases, apart from computation timings.

## T. Reproduction

The [reproduction guide](icaps2027/CONTINUATION_REPRODUCIBILITY.md) provides
the commands for the analyst, historical audit, environment setup, actual
Further E5 fixture, planning microbenchmark, independent diagnostics,
verification, advisor demonstration, figure regeneration and optional
real-tool preflight. The frozen evidence includes all raw rows, reconstructed
tables, environment versions, and the quantitative claim manifest.

## U. Publication readiness

The engineering integration and exact comparison support an empirical
scheduling study. A long ICAPS methodology paper would need a stronger
matched external method, transferable workloads, and a refinement that
wins on quality or cost against protected alternatives. The current results
support a workshop paper or a carefully scoped short empirical submission
more directly than a long methodology claim. A later cycle would allow
real-tool validation and a better reusable-prefix treatment. The official
call specifies December 7, 2026 for abstracts and December 14, 2026 for
papers, both at 11:59 p.m. UTC−12. These are engineering notes for human
authors. [ICAPS call](https://icaps27.icaps-conference.org/calls/cfp/) · [Reviewing guidance](https://icaps27.icaps-conference.org/organisation/reviewing/)

| Dimension | Rating / 10 | Basis |
|---|---:|---|
| Planning relevance | 8 | Distinct information and admission choices interact with scheduling. |
| Problem formulation | 8 | Explicit information, costs, resource capacities, and contract limits. |
| Algorithmic originality | 4 | Incremental ranking and safe-state reasoning with close prior art. |
| Theoretical support | 7 | An affordability invariant and exactness within a bounded action class. |
| Exact-reference validity | 9 | Independent small-instance reference and 108 exact results. |
| Benchmark expressiveness | 7 | Useful targeted diversity with compact, synthetic scenarios. |
| Baseline strength | 7 | Strong fixed/list references and E5, with a full external comparison still open. |
| Production integration | 8 | Shared scheduler, actor ledger, artifacts and capability lifecycle. |
| Practical performance | 5 | Correctness and a useful budget counterexample, with small fixture timing effects. |
| Experimental rigor | 8 | Frozen held-out split, ablations, robustness and negative controls. |
| Reproducibility | 9 | Checkpoints, source and evidence archives, scripts and figures. |
| Overall ICAPS readiness | 6 | Plausible empirical framing, insufficient long-paper evidence. |

## V. Remaining work

The real-tool execution requires an authorized router and verified service
capacity. A stronger long-paper claim also requires a matched closed-loop
external baseline and held-out evidence that improves shared-prefix and mixed
workloads. The present scope leaves host declarations with arbitrary
cross-actor data dependencies, stronger asynchronous timing models, and
live VLM decisions open. These gaps are separate from the completed CPU
evaluation and production fixture results.
