# PARSEC-VL publication research report

## A. Executive outcome

The study isolates the effect of unavoidable future charges in bounded
stochastic rollout. On 240 preregistered workloads, adding the scenario's
mandatory-charge union to a critical-path-plus-paid-cost bound removes
27.4% of world continuations. All 720 repeated completed root choices
and scores agree. A generic bound that independently adds all unavoidable
future charges is algebraically equivalent. The specialized implementation
does not establish a planning-time advantage over that strongest control.
The empirical result identifies when obligation information matters and
where equivalent generic methods already capture it.

The protected method is robust on 240/240 new workloads. It improves
mean modeled objective by 71.45 ms over the protected base. In the
serialized-deliberation sensitivity, the mean saving is 64.03 ms and the
median is a 1.96 ms loss, with 67 wins and 173 losses. Production fixtures
complete with the actual scheduler and ledger. The strongest cheap
historical heuristic is 14.87 ms faster on evidence readiness on average.
Real services remain authorization-dependent. This is a research report
and evidence package for human authors.

## B. Starting state and previous review

The working branch was icaps_27 at 17fcdb1. The source snapshot matched
the preceding delivery SHA-256 b89ed67ed55460ca795d5f76f42936432b7b409a629a132b0455d0f0c6e74c9d.
The archived source, evidence and review checksums passed. The prior
49 targeted tests, 96 frozen checkpoint checks, exact ordering and
776-state audit transcript were verified. Historical roots, the two
36-case mixed workloads, and all 41 prior independent analytical cases
were rerun. Older smoke, pilot, continuation reports and adverse production
results remain separately labeled archival evidence. Environment identity,
host notes, and the prior test transcript are retained.

## C. Requirement closure

The acceptance ledger was created before changing the planner. It maps the
new specification and the prior review findings to executed commands and
artifact checksums. The offline deliverables, negative results and
externally blocked activity are classified separately. All 164 mandatory
offline entries passed the completion check. One service experiment
requires authorization and one optional capability group was deferred. See the
[requirements ledger](icaps2027/final/REQUIREMENTS_ACCEPTANCE.md).

## D. Formal problem

At a decision epoch, paid IDs, supported scenarios, renewable availability,
revealed outcomes and adopted dependencies determine legally eligible
dispatches. Additive nonnegative costs debit global and actor coordinates.
Completion in a world requires the fixed mandatory ID set in that world.
Evidence-ready cost is expected elapsed ms plus the declared nonnegative
ms-per-charge weight. Real tools are charged once per physical start.
Action identity is specific to an authorized result and its arguments.

## E. Prior work

GERT formalizes probabilistic and logical task networks. Supervisory
control formalizes restricting dispatch to legal controllable behavior.
Multimode stochastic project scheduling uses nonrenewable budgets and
branch-and-cut. The closest measured rollout adaptation takes the
post-decision reuse component from Yu, Wang and Chen's §§4–5 and
Eq. 11. INTENT supplies future-cost projection precedent and motivates
the matched expected-cost policy. Both are adaptations on the present
contract, with the original learning and activity-choice mechanisms
outside scope. Full paper coverage and the inaccessible published
Speculative Actions PDF are recorded in the
[method cards](icaps2027/final/PUBLICATION_METHOD_CARDS.md).

## F. Theory

For each compatible world w and budget coordinate j, an unpaid proposed
batch A is affordable exactly when its cost outside the mandatory set
M(w) fits residual capacity after the union of paid IDs P and mandatory
IDs. This follows from disjoint additivity. The production ledger includes
pending charges and externally incurred spend. Rechecking under the ledger
lock preserves this invariant. Completion additionally requires dependency
closure, valid and resolvable observations, successful required work,
scheduler progress and eventual resources.

The bound on absolute completion time takes the maximum of the world
critical path and, in the stronger resource arm, the mandatory renewable
and worker workload floors. It ignores blocking from other work, so is
optimistic. For positive charge penalty, the future-cost contribution
increases the paid-only bound by exactly the weighted cost of mandatory
IDs outside the paid and proposed union. It is zero for a zero penalty or
when all required identities are already covered. It strengthens no
probability support assumptions. A partial score adds evaluated exact
continuations to bounds on the remaining worlds. A candidate is removed
only when its bound and deterministic tie priority cannot beat a fully
evaluated incumbent. A finite exact rollout proof and reservation scope
are in the [theory notes](icaps2027/final/AFFORDABILITY_AND_ROLLOUT.md).

## G. Matched reference validation

The 41 archived and 20 new analytical cases were checked with independent
enumeration. On the new held-out set, adopted exact solved 133/240,
private exact 130/240, root-only exact 171/240, and the clairvoyant
relaxation 127/240. An additional fixed 48-case extended-cap attempt
solved 25 under the adopted criterion. Standard and extended results
remain separate. A limited solve supplies no certified objective.
On paired available cases, private execution improves on adopted by
44.77 ms across 129 workloads and adopted improves on root-only by
149.68 ms across 133 workloads. The earlier 108-case timing-aware
private capability gap of 52.87 ms was validated from the prior delivery.
This does not change production's adopted dependency contract.

## H. Development

Stage A strengthened the conventional comparator with resource-aware
incremental construction and both paid-only and generic future-cost bounds.
Stage B isolated cost-union effects from partial termination and cached
post-decision simulation. Stage C identified tight versus loose width
regimes. Stage D compared unlimited-to-cap rollout, short fallback,
completed incumbent retention and certification. Stage E replayed both
historical mixed cohorts before assessing wider new workloads. These
choices, evidence, and failed exploratory alternatives appear in the
[development log](icaps2027/final/DEVELOPMENT_LOG.md).

## I. Selected method

Build a protected base with critical-path mandatory order and posterior
speculative rank. Construct legal batches incrementally. Evaluate the
base first, then use the shared public-state continuation kernel and the
resource-plus-unavoidable-cost lower bound. Cache public successors,
share modeled support information and keep only fully evaluated incumbents.
On deadline, retain a completed improving incumbent when available.
Revalidate at current observable state and against the live ledger.
Certification can skip a decision with one action or no possible
improvement in a fully examined small candidate set. The optional heuristic
gate compares the predicted bound on improvement with computation effort.
It made zero heuristic skips on the main frozen population and three on
the latest historical stress population. The experiments therefore give
no positive claim for heuristic gating.

## J. Experimental design

The prospective protocol fixed 240 matched primary cases, 60 development
cases, 60 larger cases, 48 candidate profiles, 24 timing cases, 48 robustness
cases, 48 sensitivity cases, and 18 primary runtime configurations. The
original 18 configurations represent 12 distinct declared DAG signatures.
A separately specified supplement adds six DAGs to reach 18 structurally
distinct plans. The original runtime results were preserved. No primary
metrics were reweighted based on that supplement. The primary and generation
studies cross budgets, widths, resource capacity, overlap, support size
and costs in justified blocks. The JSON stores constant settings, seeds,
manifest hashes, source, statistical contrasts, meaningful effect criteria
and stop rule. [Prospective protocol](icaps2027/final/PREREGISTRATION.md)

## K. Admission findings

Legacy-style hard-cap and ready-only admission finish all declared worlds
in 208/240 primary cases. Expected projected expenditure raises that to
215/240. Summed and scenario-wise admission complete 240/240. Among the
optional proposals actually considered on each trajectory, hard cap
admits 65 unsafe proposals, projected cost 35, and the robust shield zero.
Summed obligations reject 85 proposals that are affordable world by world.
Proposal opportunity counts differ because earlier decisions change the
trajectory. Compare robust coverage over the entire cohort and use the
same action ordering for this isolation.

## L. Operational scheduling

The selected modeled objective is 4,708.11 ms versus 4,779.56 ms for the
protected base. It cuts modeled evidence time by 46.39 ms and mean charges
by 0.100 units. Ordinary serial-to-parallel scheduling accounts for
2,377.83 ms in a matched no-speculation comparison. Speculation under
the protected base adds 393.45 ms of mean objective improvement over
parallel no-speculation execution. The fixed-class study is exhaustive on 144 cases, where selected
rollout saves 155.97 ms and never loses, and uses a six-list portfolio for
96 cases, where it saves 118.47 ms and loses four. It is incorrect to call
the second class an optimal fixed policy. Operational differences of 0.30 ms
against the strongest generic bounded arm arise from deadlines in that
run. Completed paired root choices agree.

## M. Main computational result

The mandatory union reduces the mean number of evaluated worlds per root
by 9.05 [7.57, 10.70] with a 4-world median, 176 wins and 64 ties. The
paired work reduction is 27.4%, with Holm-adjusted p = 0.00033. With both
resource and unavoidable-cost floors, the generic and specialized variants
perform equal continuation work. Specialized root wall time is 0.53 ms
higher on mean, with a savings interval of [−1.62, 0.12] ms and adjusted
p = 0.866 for an improvement. The predeclared 10% timing improvement
criterion against this generic method is unsupported.

Candidate-only and partial-only critical/union arms use 26,640 and
19,839 world continuations across 720 trials, and the combined version
uses 17,304. Post-decision transition reuse reduces transition generation
from 162,306 to 113,892 without changing the 31,596 world continuation
evaluations. Forty-eight width profiles compare four independently
traversed candidate sets. For the 31-ready tight cases, incremental
obligation-aware construction can retain only one feasible batch.
In loose cases, it cannot eliminate the large feasible output itself.
Resource-only pruning and generic full constraints are included separately
from conventional enumeration.

## N. Deliberation

Completion of a bound-guided decision and predicted improvement are distinct
from an improvement after time spent deciding. The selected policy is
71.45 ms better than the base on the modeled objective, and 64.03 ms better
[44.07, 88.41] when measured decisions are serialized by realized paths.
The median is negative. The runtime can overlap planning with already
running work and measures host return directly. The short-deadline arm
fell back 24 times on the primary set. Its anytime counterpart fell back
nine times and retained an improving completed incumbent 14 times.
The selected cap had no main-set deadlines and used certification often.
The aggregate results leave the short anytime arm statistically competitive.

The 144-run hardware-fractional Monte Carlo study covers 16, 64, 256 and
1,024 draws, two seeds, process counts 0/1/2/4/8, warm and cold execution,
different support and graph sizes, and deadlines from 10 ms to a generous
2 seconds. Status, exact continuation regret and return/drain are recorded.
Cold setup can consume the entire short budget. Some warm strata have
shorter medians than the sequential cohort, but those medians mix different
graphs and limit outcomes. No general parallel crossover is inferred.

## O. Larger workloads

All 36 earlier mixed cases, all 36 last-stand mixed cases, and 60 new 12–30
operation workloads were reevaluated separately. In the new cohort, all
60 selected policies are robust. The 8 ms cutoff yields 217 base fallbacks
and 66 retained improvements. Operational objective is 12,960.93 ms
versus 13,123.27 for the protected base and 13,021.21 for generic bounded
rollout. Allowing for serialized measured planning leaves an average
benefit of 115.70 ms over the protected base. The ungated anytime arm
is close at 13,016.24 ms including computation versus 13,009.73 ms for
the selected arm. Comparative results under short caps are workload- and
machine-dependent. No exact optimum is claimed for this cohort.

## P. Objective sensitivity

All 48 sensitivity cases were solved afresh for penalties of 0, 50, 125,
250, 500 and 1,000 ms per unit. The predeclared first 24 are reoptimized
with exact references at every weight, preserving timeouts. Fixed lists
and portfolios are reoptimized at each weight and identified separately.
Mean selected charges decrease from 6.101 to 5.540, while evidence time
rises from 3,094.12 to 3,232.40 ms between the two endpoints.
The latency–cost plot separates the coordinates.

## Q. Model robustness

Forecast perturbations keep static evaluation worlds and affordability
support fixed. The study measures mild and moderate weight changes,
flat and reversed prior, independent marginals, half/double and
0.65/1.65 duration multipliers, and combined error. The combined error
increases the objective by 100.15 ms on mean, reversed probability by
60.61 ms and half-duration by 50.43 ms. Forecaster probabilities retain
positive weight on all worlds. A zero-mass supported model is outside
the accepted model schema. Support controls are separate. An omitted
mandatory action is inherently invisible to the runtime if all declared
events remain consistent. Duplicate IDs with mismatched inputs are
rejected before any tool dispatch. An omitted outcome or backend failure
aborts the supported declaration and preserves started charges.

## R. Information structure

The 24 exact timing cases cover duration signals, completion order,
noncompletion at event epochs, uninformative durations, duplicated
explicit outcome evidence, and late observations. An independently
enumerated time-aware reference is paired with an implementable policy
that conditions priors only on explicit outcomes. It can still use
completion status to check resource availability and prerequisites.
The mean-duration control changes the workload and is reported separately.
There is no general exact outcome-only optimum with timing-informative
execution in this delivery.

## S. Production validation

The planner executes in the existing scheduler, validation, charged
admission and actor-local artifact paths. Of 54 primary runs per arm,
selected, fixed conventional rollout, structured rollout, protected,
lookahead and wait all finish 54. Legacy completes 48. Selected evidence
readiness averages 261.88 ms versus 247.01 for historical lookahead,
246.27 for protected, and 266.06 for conventional rollout. The 4.18 ms
paired saving against conventional rollout has an interval
[−3.55, 10.44]. Selected uses the same 3.67 calls as lookahead and
is slower by 14.87 ms [3.28, 27.04] in the positive-slowdown convention.
This result limits claims of practical acceleration. The matched model
agrees on 215/216 charges, 216/216 completions, and 213/216 initial
dispatches. Absolute timing MAE is 43.86 ms. Against protected,
paired-difference absolute error is 25.58 ms, and rank agreement is
5.6% with a 2 ms tie band. Measured planning, scheduler events,
tool intervals and drain are retained.

## T. Real-tool status

Actual external execution is pending service authorization. All six plans,
the selected policy configuration, legitimate image paths and client
settings passed offline preflight under the 72-dispatch cap. The
over-cap test rejects 71 before contacting a router. Transport retries
are disabled for an approved run. The verifier and analyzer accept the
same execution artifact schema and distinguish validated from executed
work. The authorized command is in the reproduction guide.

## U. Negative results

The specialization does not beat the mathematically equivalent generic
bound on the primary timing contrast. Weak paid-only bounds explain most
of the difference from conventional rollout. The heuristic gate rarely
fires. The strongest cheap production comparator wins on mean evidence
time. Many small primary cases become slower when deliberation is
included, even though a minority of gains improves the mean. Exact
search times out on 107 adopted instances. Loose profiles retain a
combinatorial action space. Timing value is conditional on information
structure. The formal guarantee does not cover missing obligations or
evidence correctness.

## V. Novelty assessment

The demonstrated result is empirical, with an engineering specialization
and a scoped theory statement. Against the competent generic
future-cost implementation the charge bound is algebraically identical,
so a differentiated algorithmic contribution is unsupported. The
distinguishing evidence is the measured contribution of mandatory
world-specific work, the matched runtime failure to transfer small
modeled differences, and quantified capacity and deadline regimes.

## W. Verification

The final full suite passed 922 tests and 451 subtests, with three pre-existing
pandas warnings. The finite reference and bound tests, conditional
admission races, calibration controls, scenario and claim hashes, and
independent raw-data recomputation passed. The complete run includes
the later distinct-graph coverage check and two additional deterministic
production event tests. The isolated transcript records
source import, mathematical and rollout tests, advisor execution and
table/figure regeneration from the archive. Computation remains
CPU-only and no frontend behavior changed.

## X. Reproduction

Use the [publication reproduction guide](icaps2027/final/PUBLICATION_REPRODUCIBILITY.md).
The full launcher runs or verifies all frozen tiers, restores historical
comparisons, regenerates publication figures, checks support controls and
recomputes main quantities. The source archive and evidence archive are
complementary. The blind review export excludes workspace paths and
identifying environment files.

## Y. Paper evidence

The statistical output uses distinct workloads as the paired unit,
aggregates runtime repetitions within plan, and preserves exact limits.
Two primary directional comparisons use Holm correction. Other intervals
are descriptive, including subgroup results. The report, claims, raw
checkpoints, 12 principal figures and reoptimized latency–cost figure
are distributed with human- and machine-readable tables. The main
scientific claim should be stated as a conditional empirical result.

## Z. Scientific assessment

| Dimension | Rating | Basis |
|---|---:|---|
| Planning relevance | 8 | Closed-loop dispatch, reversible reservation and irreversible actions |
| Formal problem quality | 8 | Declared costs, public histories, and exact scope |
| Theoretical originality | 4 | Scoped identity accounting on known safe-state and bounding principles |
| Algorithmic originality | 4 | Equivalent generic strong bound |
| Exact-reference validity | 8 | Independent validation and bounded coverage |
| Benchmark expressiveness | 8 | Controlled factor design, outcome and timing subpopulations |
| External baseline strength | 7 | Strong matched adaptations with remaining original-model differences |
| Experimental rigor | 9 | Prospective design, matched comparisons, retained negative outcomes |
| Production integration | 8 | Actual scheduler, ledger, evidence and isolation |
| Practical performance | 5 | Protected completion improves, strongest cheap arm is faster |
| Reproducibility | 9 | Frozen manifests, raw evidence, archives, isolated demonstration |
| Overall short-paper readiness | 7 | Plausible focused empirical planning contribution |
| Overall long-paper readiness | 4 | Distinctive algorithm and actual-tool latency advantage remain open |

### Contribution questions

1. **Problem.** Schedule conditional tools under irreversible shared and
   per-actor charges while accounting for resource contention and asymmetric
   future obligations.
2. **Importance.** Charging an unnecessary speculative call can make
   a required continuation impossible despite respecting a physical cap.
3. **Prior work.** Flexible stochastic scheduling, rollout, safe-state
   control, reuse, and expectation-based future-cost projection predate this study.
4. **Gap.** Previous experiments confounded budget protection and
   computational leverage with earlier reference and capability mismatches.
5. **Method.** Exact or sampled rollout over snapshot-feasible batches,
   with world-specific bounds and completed incumbent retention.
6. **Established components.** Rollout, partial evaluation, constraint
   propagation, caching, anytime incumbents and critical paths.
7. **Specialization.** Use mandatory operation identities to compute
   additive residual charges and amortize fixed world-dependent terms.
8. **Theory.** Scoped exact affordability, monotone partial-batch pruning,
   valid time/cost bounds, and tie-preserving exact early termination.
9. **Evidence.** The preregistered root ablation and independent audit
   isolate the added charge term. Production validates actual admission
   and preservation of adopted visual artifacts.
10. **Strong comparison.** Continuation work falls against paid-only
    bounding. The equivalent generic unavoidable-cost bound remains competitive.
11. **Deliberation.** Modeled mean gains survive. The median small workload
    and strongest cheap physical fixture policy favor less planning.
12. **Runtime.** The existing scheduler, budgets and actor evidence run
    the selected policy in local controlled fixtures.
13. **Failure regimes.** Tight timing deadlines, many feasible loose
    batches, miscalibrated forecasts, cheap tool work, and omitted support.
14. **Unsupported claims.** General algorithmic priority, ubiquitous
    runtime acceleration, and protection outside the declared contract.
15. **Paper direction.** Focused empirical characterization for a short
    planning paper or workshop. A strong general methodology claim needs
    further differentiation.

[Official ICAPS call](https://icaps27.icaps-conference.org/calls/cfp/)
