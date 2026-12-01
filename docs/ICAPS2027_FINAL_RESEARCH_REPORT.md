# PARSEC-VL final research report

## A. Executive outcome

The final study isolates scheduling policy quality from private artifact
access and timing-derived information. It implements a shared
exact-expectation and sampled rollout policy under a scenario-wise budget
shield. The selected method uses protected critical-path and posterior
ranking as its base, incremental feasible-batch generation, and a valid
lower bound on unfinished continuation evaluations. The production host
uses the same decision policy with copied budget state and final live
admission. The quantified contribution is the scope in which these
structures preserve affordability and reduce actual decision work.

## B. Starting state

The repository began on branch icaps_27 at 17fcdb1 with user work and earlier
research already present. The starting archive has SHA-256
efce0d1d076156cb6b83e900ec61fc17d8843ec7b3fb1f46b7bf8d4b6108c394.
Previous continuation archives passed checksum validation. The preceding
108 held-out checkpoints were verified and later recomputed under the
matched dependency classes. The earlier implementation and original raw
records remain independently reproducible. Runs used the repository's
Python 3.11 environment, Linux x86-64 and an Intel Xeon Gold 6544Y host
reporting 64 logical CPUs. Tool fixtures ran on CPU. The session could not
query a working NVIDIA driver. Detailed source and environment identities
are retained with the evidence.

## C. Research problem

An agent can start a tool call before it knows whether the result will be
needed. Each physical start consumes irreversible global and owner budget.
Several worlds can require different continuation work. Reuse of a paid
operation can offset future cost if the same result is legitimately required.
The scheduler must account jointly for availability, candidate overlap,
progressive observations and what the actor is authorized to use. The
evaluation asks which decisions remain safe, which improvements exact
dispatch can recover, and what it costs to approximate those decisions.

## D. Literature

Guarded scheduling, initiation costs, safe-state admission, stochastic
rollout, common random numbers and speculative reuse are established.
The closest computational work is Yu, Wang and Chen's flexible project
rollout. Li and Womer give a closely related cost-to-go method and
sequential improvement argument. INTENT provides material precedent for
anticipating future tool expenditure. Speculative Actions and TomasuLLM
provide direct reuse and private-work precedent. The [literature matrix](icaps2027/final/NOVELTY_MATRIX.md)
records sections, access limits, guarantees and the matched adaptation.

## E. Previous limitations

The earlier production executor used only adopted prerequisites. Its
abstract exact reference and strong baselines allowed successful private
prerequisites. The broad model also permitted information from completion
times. Comparing these directly overstated the policy gap. A previous
fixture objective used 15 ms per physical call while the primary modeled
cohort used 250 ms per charge unit. Those are now treated as different
cohorts, with the fixture weight matched in its exact replay. The historical
negative-14 correction isolates resource dispatch order from speculation.

## F. Conformance corrections

The shared planner consumes a finite declared model and an observable
execution state. Production snapshots copy paid and pending operation
identities and effective remaining coordinates under the ledger lock.
A candidate must pass the snapshot shield before ranking. Planning then
runs outside the lock. The scheduler reserves against current usage and
records revision age. If a result arrives during planning, the host can
process it before submitting the stale proposal. The final gate is still
required even if a snapshot is current at the moment it is copied.

Scope differences include actual queueing, reservation and launch ordering,
an idealized completion batch in the model, and jitter in the fixture.
Each is documented in the [semantic conformance matrix](icaps2027/final/SEMANTIC_CONFORMANCE.md).

## G. Formal model

Each operation has an identity, owner, nonnegative charge, pool and
prerequisites. Guards depend on earlier observations. Each supported world
specifies durations, outcomes and a positive weight. Class P permits
consumption of successfully completed private dependencies and Class A
requires their adoption. Event-driven policies choose dispatch batches or
wait while work is running. The objective is expected evidence-ready
milliseconds plus a penalty times expected total charged units. Operational
quality is compared only among robust policies or on a mutually robust
subset. Drain and host return are separate.

## H. Affordability and algorithmic properties

For each compatible world and coordinate, the residual slack is budget
minus the cost of the union of paid and mandatory identities. Starting a
batch consumes only the cost of its new identities outside that world's
mandatory set. The inequalities are necessary and sufficient for declared
affordability with irreversible costs, fixed obligations and valid reuse.
A completion guarantee also assumes resolvable guards, correct dependency
closures, successful required work and eventual resource capacity. A
production invariant includes pending reservations and unrelated usage.
Cancellation can recover additional states, so the invariant does not
characterize optimal cancellation.

Nonnegative debits justify pruning supersets of unaffordable partial
batches. A bound from mandatory critical-path residuals and the unavoidable
charge union can eliminate candidates and partial-world evaluations with
the same canonical tie rule. Under matched assumptions, completing exact
one-step rollout with the base action included cannot worsen expected
operational cost. This is a finite-horizon policy-improvement result.
Sampling, model error and runtime planning delay have separate effects.
[Proofs and scope](icaps2027/final/AFFORDABILITY_AND_ROLLOUT.md)

## I. Exact reference validation

The inherited solver enumerates dispatch batches and the next meaningful
completion. An independent exhaustive enumerator uses bit masks and scans
time independently. The final validation uses the preceding 24 analytical
cases, 16 fresh analytical cases and a timing-informative witness. Private
and adopted comparisons retain the same world set and objective. For
world-invariant durations, event timing and order are determined by past
dispatches, eliminating extra hidden information in that matched class.
The witness separately displays timing-sensitive support. Exact searches
on production models denote optimality inside this idealized event class,
subject to a 35,000-state and 1.8-second per-solve cap.

## J. Historical capability and mandatory ordering

The old 108-case replay reproduces a mean 52.87 ms difference between the
private and adopted exact optima under the same timing-aware assumptions.
All 15 positive differences are in the reusable-prefix family. The old
deferral policy remains 17.78 ms above adopted exact on average. These
components sum to the old 70.66 ms gap. The decomposition applies to
that population and reference class.

Negative-14 has three workers. Selecting operations 0, 1 and 3 at the
root gives an objective of 3,925 ms. Starting 0, 1 and 2 gives 4,375 ms.
Each executes four mandatory calls. Critical-path greedy, declaration-order
rollout and critical-path rollout each reach 3,925 ms. The simpler change
to critical-path priority already recovers the entire difference.

## K. Conventional rollout baseline

At each observed state, generate capacity-legal batches, filter using the
same scenario-wise shield, and include the protected base action and legal
waiting. Score each candidate's immediate dispatch followed by the base
policy on public successors. This is an adaptation of the one-step
principle in Yu, Wang and Chen and Li and Womer. The policy sees the
modeled support and observable state. The simulator uses a world only to
determine the successor. Actual future outcomes are never passed to the
base policy. The sampled arm uses deterministic common random numbers
and existing warm or cold Monte Carlo processes.

## L. Development attempts

The 40-case pilot compared no speculative work, posterior ranking, and
one-observation deferral under shared critical-path mandatory order.
The respective mean objectives were 5,105.74, 4,785.43 and 4,792.60 ms.
Posterior ranking became the base. Incremental generation was required to
match the complete conventional batch set. Objective pruning reduced pilot
world evaluations from 2,407 to 1,454, with unchanged completed objective
values, passing the prespecified 15% work-reduction bar. The study retained
the bound and carried conventional, unbounded, sampled and shorter
planning-deadline variants into evaluation. Preliminary development logs
and source identities are retained separately.

## M. Selected algorithm

Build eligibility and affordability from the declared support and copied
state. Construct the base dispatch with protected critical-path mandatory
order and posterior speculative rank. Enumerate every affordable batch
with incremental per-world and per-owner debits. Use the base continuation
as the feasible incumbent. Evaluate each admissible candidate over all
compatible worlds in canonical order and stop evaluating a candidate when
its valid lower bound cannot improve the incumbent. Recheck eligibility
and aggregate spend under the actual scheduler and ledger. On budgeted
planning timeout, dispatch the protected base or wait when there is
already work in flight. The fixture decision cap is 25 ms, the small
abstract cap 120 ms, and the stress cap 12 ms.

## N. Novelty and evidence level

There are no claims to the invention of rollout, pruning, safe-state
admission or private execution. The implementation exploits the
irreversible, additive, scenario-specific structure of charged speculative
work so a closed-loop scheduler can protect future mandatory work and
avoid evaluating uncompetitive schedules. Its evidence is a matched
computational specialization and a characterization of capability,
affordability and overhead. A generic algorithmic priority claim or broad
system speedup would require additional evidence.

## O. Frozen evaluation

A fresh 96-case split is balanced across low reuse, shared prefixes,
progressive three-observation graphs and ordinary-scheduling controls.
The generator varies world count, initial ready width, capacity, budget
pressure, prior dependence, actor count, and weighted synthetic charges.
Achieved ratios and overlap are recorded per case. Seventeen new
analytical instances, 40 pilot instances, 36 mixed stress cases, 24
robustness cases, 16 candidate profiles and 12 extended runtime plans
form separate populations. The evaluation was frozen after selection
under identity d88a42815cf50c08580b73806e8914d772206c47e952c515f110550cf61bce8e.
The 96 cases were untouched during selection.

| Policy | Robust cases or solved references | Mean objective on available robust rows, ms | Mean charged units | Mean root decision, ms |
|---|---:|---:|---:|---:|
| Serial | 96 | 7,854.78 | 5.980 | 0.024 |
| Protected critical-path, no speculation | 96 | 5,308.60 | 5.980 | 0.062 |
| Legacy-inspired hard cap | 81 | 5,200.86 | 6.878 | 0.036 |
| Ready-only protection | 81 | 5,200.86 | 6.878 | 0.037 |
| Summed obligations | 96 | 5,035.86 | 6.628 | 0.041 |
| Protected fixed priority | 96 | 5,128.18 | 6.810 | 0.043 |
| Historical deferral, adopted class | 96 | 5,057.47 | 6.450 | 1.400 |
| Protected base / scenario-selective | 96 | 4,987.09 | 6.465 | 0.111 for the base |
| Protected best fixed list | 96 | 5,049.08 | 6.410 | Offline comparison |
| Conventional shielded rollout | 96 | 4,898.33 | 6.356 | 18.123 |
| Sampled shared rollout, 32 draws | 96 | 4,905.27 | 6.405 | 15.988 |
| Selected structured rollout | 96 | 4,898.33 | 6.356 | 11.965 |
| Adopted exact | 61 | 4,069.47 | 4.837 | Offline |
| Private exact | 58 | 4,006.06 | 4.885 | Offline |
| Root-only exact | 81 | 4,651.25 | 5.312 | Offline |
| Clairvoyant relaxation | 54 | 3,764.20 | — | Offline |

Exact rows cover different subsets. In particular, incomplete results on
35 adopted and 38 private cases are solver limits and preserve no optimum
value. Twenty-two of 24 ten-operation adopted searches reach a limit.
The best fixed-list experiment enumerates all ordered subsets when there
are at most three speculative options and uses a documented six-list
portfolio otherwise. The per-case tables expose both coverage and subset.
No fixed-reference search time is credited as deployable planning latency.

## P. Candidate work and computation

For the 94 matched cases where both bound configurations finish without a
decision timeout, the bound reduces world continuation evaluations from
5,687 to 3,535, a 37.8% reduction. The restricted incremental generator and
the conventional filter produce equal sets across every audited profile.
A separate exhaustive-filter audit on 776 reachable public decision states
from all 96 cases found the same feasible batches, selected batches and
completed continuation scores. This audit used its own generous planning
cap and is separate from the timing benchmark.

Across the 96 frozen cases, mean measured root time was 11.96 ms for
structured rollout and 18.12 ms for conventional rollout, about 34% lower.
Total decision work averaged 14.71 vs 21.18 ms, a 30.6% reduction. Both
yielded the same operational objective in every case in that run. At the
most constrained 31-operation root, conventional enumeration examined
206,367 worker-sized subsets, while incremental generation visited 61
partial proposals and yielded the same sole safe batch. The corresponding
loose 31-operation root still yields 108,231 batches. The large tight-root
ratio is an isolated generation result. It says little about wider
unconstrained rollout or end-to-end runtime. The baseline deliberately
limits subset size with worker capacity and uses the same precomputed
affordability constraints. The streaming memory diagnostic showed similar
Python allocation peaks for both generators, about 4–11 KiB on the
six audited root configurations, excluding stored candidate lists and
continuation caches.

The 54-run Monte Carlo study crossed three graphs, three sample counts
and two seeds. All serial and two-process choices agreed under matched draws
and completed sampling. Median decision times were 2.25 ms sequential,
360.44 ms cold parallel, and 12.11 ms warm parallel, with median explicit
prewarming of 349.00 ms. No crossover favored multiprocessing in this
small finite-support study. Unique sampled world paths are reused within
an estimate, which compresses work when support is small.

## Q. Operational performance and deliberation

Against the protected base, the selected method reduced modeled objective
by 88.75 ms [52.44, 131.43] across 96 cases, with 35 wins and 61 ties. Mean
modeled time to evidence fell by 61.45 ms. Charges fell by 0.109
units on average. The weighted objective was 0.23% above the adopted exact
reference on the 61 matched solved cases. Against the protected fixed-list
reference the mean saving was 150.74 ms [95.42, 214.09]. Higher performance
here comes from the stronger policy, including ordinary scheduling choices.

Adding the observed root computation in a model accounting comparison
leaves a mean saving of 76.90 ms. Serializing the measured decision cost
along each realized history gives a 75.38 ms mean saving
[38.91, 118.13]. The median in that sensitivity calculation is a loss of
1.66 ms, and 65 of 96 cases lose. The computation-included simulation
is an accounting comparison that keeps dispatch order fixed. It does
not model how planning overlaps ongoing physical work or changes future
events. The actual fixture evidence below measures those effects directly.

## R. Admission, adaptivity and efficiency ablations

Scenario-wise admission and summed obligations finish every world of all
96 cases. The legacy hard cap and ready-only protection are robust on
81 of 96, with mean scenario completion probability 0.950. At zero
global slack they each protect 23 of 31 cases, compared with 31 of 31
under the scenario-wise screen. The high-width tight roots contain
thousands of hard-cap-legal batches that are unaffordable in at least one
compatible world. The profile separately records the same structural
generator with and without the budget shield, so renewable pruning is
distinguishable from budget pruning.

Pure no-speculation critical-path dispatch saves 2,546.18 ms relative to
serial work with the same mean charges. The protected speculative base
then saves 321.52 ms in objective compared with critical-path no speculation.
On the 61 cases with matched exact references, unrestricted adopted
dispatch saves 230.98 ms over optimized root-only dispatch and is strictly
better on 34. The private capability saves 47.45 ms on 58 matched exact cases
and helps 10. Clairvoyance gives a further 185.11 ms on 53 paired exact
cases. It represents unavailable information, and is not an online baseline.

The negative-control stratum has no speculation and accounts for 10 of the
35 modeled policy wins over the protected base. Its 183.21 ms mean
improvement isolates scheduling. Improvements over the same base are
93.83 ms for low reuse, 48.51 ms for shared prefixes and 29.46 ms for
three observations. The 10 ms deadline variant saves planning time but
triggers 31 fallbacks and has a worse mean cost than the selected 120 ms
mode on the frozen small cases. A singleton safe action can skip
evaluation with certification.

## S. Robustness and objective sensitivity

On the 24-case cohort, flat and reversed priors increased mean objectives
by 34.55 and 105.95 ms. Multiplying durations by 0.65 and 1.65 increased
them by 36.64 and 15.43 ms. All of these stay robust under unchanged
declared support. Omitting possible outcomes is a different issue. The
production unsupported-world control aborts on the actual unexpected
observation. Three already-started calls remain charged.

Call penalties of 0, 125, 250, 500 and 1,000 ms per unit were evaluated
within the same cohort. Mean charges declined from 5.69 at zero penalty
to 5.10 at 1,000 ms. At each penalty the policy and comparator optimize
the same objective. Gains at zero penalty speak to scheduling time.
At large penalties, changes in charged work matter more. The sweep
does not compare raw objective magnitudes across mismatched preferences.

## T. Larger workload behavior

Thirty-six graphs with 12–30 operations include background mandatory
work, multiple pools, up to three actors and different budget costs.
The selected 12 ms bound gives 169 fallbacks. With those limits retained,
rollout is robust on 36/36, the protected base on 36/36 and the hard cap
on 34/36. The rollout gains 109.58 ms [54.25, 176.44] over its base
operationally. Its mean improvement over protected fixed priority is
4.19 ms [−98.99, 98.64]. The wide and loose profiles suggest why
completion-preserving pruning alone does not guarantee better planning
latency or an advantage over a cheap priority rule on larger graphs.

## U. Actual production integration

The named opt-in rollout policy calls the shared planning implementation
through HarnessRuntime, the same task scheduler and the existing manager.
It validates each declared tool and input binding. Ledger snapshots include
pending identity credits while preserving external usage. Planning proceeds
without the ledger lock and the last decision is atomically rechecked at
admission. Started work never receives a refund. Artifact payloads remain
private until adoption, are published only to their owner, and can then
authorize dependent calls. Tests check insufficient shared allowance,
unexpected outcomes, stale proposal state, artifact ownership, and single
physical invocation of adopted work. Historical E5 remains its existing
OR-plan path.

## V. Practical validation

| Category and arm | Completion | Mean ready or physical span | Mean charged calls |
|---|---:|---:|---:|
| B, legacy-inspired | 33/36 | 188.04 ms of completed runs | 3.50 |
| B, protected base | 36/36 | 191.50 ms | 3.50 |
| B, historical lookahead with pre-screen | 36/36 | 188.10 ms | 3.17 |
| B, selected rollout | 36/36 | 196.65 ms | 3.17 |

The actual host's mean return was 224.49 ms on rollout and 218.32 ms for
its protected base. The rollout spent 8.70 ms per run planning and used
0.33 fewer calls than the base. Its paired evidence-ready cost was 5.15
ms higher, and its paired 15 ms-weight objective was 0.15 ms higher
[−8.18, 9.17] when expressed as an increase. This does not establish a
runtime latency gain. Legacy failed all three runs of one tight plan.
Among the 33 pairs completed by both policies, the new method used
0.36 fewer calls and took 5.32 ms longer to required evidence.

The matched model gets all 72 charges and completions right and 71 of 72
initial batches. Absolute evidence-time MAE is 53.88 ms, and signed
observed-minus-modeled bias is −22.59 ms. The model predicts a 6.67 ms
mean advantage for rollout, while actual rollout is 5.15 ms slower.
For baseline-minus-rollout differences, this is a −11.82 ms paired
prediction error. With a 1 ms tie band, direction or tie agrees in 19.4%
of repetitions averaged by fixture. Repetition ranges and case means
are in the runtime paired table. Timing inference from this nominal
simulator is unreliable at the scale of the observed differences.

Category A compares actual Further E5 with fixed lead against the
extended host on six supported single-fallback sign workloads, three
repetitions each. Both complete all 18. The host rollout takes 5.15 ms
longer in mean physical activity span and uses 0.167 fewer calls. These
synthetic transports exercise the production lifecycle and provide no
VLM or external service result.

The selected rollout configuration passed a six-plan real-tool preflight
with a 72-dispatch cap and zero external calls. No service authorization
was provided and the NVIDIA driver was inaccessible. The approved-workload
interface is ready for a separately authorized router.

## W. Statistical procedure

Operational comparisons require both policies to complete all modeled
worlds. Failures retain completion probability and reason. Paired
difference intervals use 4,000 percentile bootstrap draws with a fixed
seed over workload identities. Runtime triplicates are first reduced to
per-plan means, so three repetitions do not count as independent plans.
This is uncertainty on the tested generator mix. Cases may be related and
the intervals are descriptive. The file-based claim manifest identifies
section, result file, hash and derivation. Exact solve limits, one deadline
in the selected held-out policy, stress fallbacks and broken development
attempts remain visible.

## X. Software verification

The full regression suite passed 908 tests and 451 subtests, with three
pre-existing pandas warnings. Targeted lint, shell syntax, invariant checks,
the separate candidate and decision equivalence audit, the old evidence
checksums, and a complete launcher execution passed. The evidence bundle
includes the test transcript and verification logs. Source packaging
compares every frozen analysis dependency to the source ZIP and computes
checksums for the delivered archives.

## Y. Reproduction

The [command guide](icaps2027/final/REPRODUCIBILITY.md) gives setup, smoke,
pilot, full, direct tier reproduction, historical conformance, candidate
audits, production fixtures, actual E5 comparison, CPU Monte Carlo,
figure generation, authorized tool execution and packaging. The evidence
bundle carries both the frozen results and the previous inputs needed for
conformance replay.

## Z. Publication assessment

**Outcome B, empirical characterization with a scoped computational
specialization.** Validity passes within the declared matched class.
The opportunity is demonstrated by protected admission, exact adaptive
value and measurable reduction of evaluation work. The structured method
meets the computational improvement test against the matched one-step
baseline, with identical completed decisions in the independent audit.
The new frozen data establish the effect in the controlled workload
classes. Evidence for a distinctive general algorithm and for a deployed
latency improvement remains insufficient.

A focused short empirical paper could explain the budget characterization,
matched computational improvements and runtime timing failure. A long
methodology paper would need broader matched external methods and
realistic workloads, stronger practical performance, and a more complete
showing beyond standard pruning principles. Follow the official author
requirements and use this report as research evidence. [Conference notes](icaps2027/final/CONFERENCE.md)

| Dimension | Assessment |
|---|---|
| Planning relevance and formulation | Strong, scoped to declared finite conditional tool graphs |
| Originality | Partial, compelling specialization of known rollout mechanisms |
| Theory | Explicit and independently testable scope |
| Exact reference coverage | Strong on small cases, partial at eight and ten operations |
| Experimental rigor | Frozen, matched, negative findings retained |
| Production execution | Actual scheduler, ledger and artifacts, locally transported visual fixtures |
| Practical speed evidence | Insufficient for a speedup claim |
| Reproduction | Complete offline artifacts, real-service execution pending authorization |

The final contribution is a matched analysis of when irreversible,
reusable work remains affordable, where additional observations or private
access create scheduling opportunity, and how a shared runtime can reduce
the cost of evaluating those decisions without changing completed rollout
choices in the tested contract.
