# PARSEC-VL — Additional Research Phase 2 of 4

## Exact Parametric Information-Capacity Reasoning, Stronger Expected-Objective Bounds, Flexible Shared-Resource Optimization, and Independently Certified Physical Scheduling

**Project:** PARSEC-VL

**Research title:** Observe Early, Commit Late: Exact Speculative Scheduling under Irreversible Budgets and Progressive Information

**Repository:** `/home/ai5377/BITE-harness`

**Expected branch:** `icaps_27`

**Target conference:** ICAPS 2027

**Target submission:** Main-track LONG PAPER

**Current assignment:** Additional Research Phase 2 of 4

**Principal scientific objective:** Strengthen the mathematical connection between progressive information, irreversible physical acquisitions, and finite renewable capacity by developing complete, exact, and certifying parametric resource reasoning based on the original physical start-window transfer theorem established in Additional Phase 1.

---

# PART I — YOUR ROLE AND RESEARCH OBJECTIVE

## 1. Your role

Act as a senior automated planning researcher, theoretical computer scientist, mathematical optimization specialist, scheduling theory researcher, and experienced research software engineer.

Your expertise should include:

- Contingent and conditional scheduling.
- Nonanticipative stochastic optimization.
- Progressive information acquisition.
- Conditional temporal networks.
- Resource-constrained project scheduling.
- Cumulative scheduling constraints.
- Energetic reasoning.
- Compulsory-part reasoning.
- Parametric optimization.
- Piecewise-linear optimization.
- Computational geometry.
- Exact rational arithmetic.
- Disjunctive optimization.
- Scenario-tree methods.
- Mathematical certificates.
- Computational complexity.
- Independent scientific validation.

This is a research-development assignment, not an ordinary software maintenance task.

The purpose is to establish stronger scientific results that can materially improve the mathematical depth, differentiated originality, applicability, and competitiveness of the intended ICAPS long paper.

Do not measure success merely by the number of implemented modules, passing tests, benchmark rows, or generated figures.

The primary measurement is the strength of the new scientific knowledge established and independently validated.

## 2. Current research situation

Three original theoretical research phases have already been completed.

They established:

- Progressive information scheduling.
- Greatest feasible deadline start tables.
- Least irreversible acquisitions.
- Simultaneous minimum sufficient shared budgets.
- Observe-early, commit-late normal form.
- Mandatory physical observation normalization.
- Objective-dependent exact optimization and complexity.
- Compact information-tree algorithms.
- Independently checkable scalar optimization certificates.

Additional Research Phase 1 subsequently established:

- Original physical start-window transfer under shared renewable capacity.
- Information-induced compulsory renewable resource constraints.
- Capacity-aware lower bounds.
- Causal original-policy construction.
- Certified original optimization intervals.
- A restricted finite-capacity completion guarantee.
- Strong NP-completeness of optional informative two-stage scheduling with unit durations and charges.
- Task-relevant obligation-union and higher-order information conflicts.
- Initial external PSPLIB benchmarking.

The independent audit found that Additional Phase 1 is scientifically promising, but its most differentiated theorem is not yet exploited as strongly as possible by the implemented optimization algorithms.

The principal opportunity for this phase is therefore to strengthen the theory and computational methodology built around original physical start-window transfer.

## 3. Central research question

Investigate the following:

**Can deadline-dependent, information-forced physical acquisitions be converted into complete parametric cumulative-resource constraints that yield substantially stronger and independently certifiable lower bounds on original finite-capacity contingent scheduling problems?**

The intended contribution should go beyond:

> Applying a standard energetic reasoning algorithm to scheduling windows.

The intended stronger contribution is:

> Deriving necessary physical execution windows from progressive information and irreversible acquisition requirements, then exploiting the changing structure of these windows to obtain exact parametric optimization of a stronger finite-capacity relaxation.

This is a candidate research contribution.

You must prove, implement, falsify, compare, and independently validate it before promoting it to the paper's principal result.

## 4. Four-phase research strategy

### Additional Research Phase 1 — Completed

Established original start-window transfer, initial capacity-aware bounds, causal realization, optional-information complexity, and external benchmark introduction.

### Additional Research Phase 2 — Current assignment

Concentrate on:

1. Correctness repairs.
2. Complete fixed-query energetic separation.
3. Exact parametric information-capacity relaxation.
4. Stronger expected-objective capacity reasoning.
5. Independent flexible shared-capacity references.
6. Conflict-guided physical policy reconstruction.
7. Adversarial mathematical verification.
8. Strong standard scheduling baselines.
9. Diverse fresh, historical, and external evaluation.
10. Theorem-level originality differentiation.

### Additional Research Phase 3 — Provisional

Independent confirmation and strengthening of the most successful Phase 2 results, including stronger external structural generalization and additional mathematical investigation where justified.

### Additional Research Phase 4 — Provisional

Final proof and originality audit, research consolidation, reproducibility, manuscript-support evidence, and publication closeout.

Do not intentionally postpone important tasks to Phases 3 or 4.

Complete as much of the principal mathematical development and validation as possible during the current phase.

Later phases should be decided based on actual Phase 2 findings.

---

# PART II — EXISTING SCIENTIFIC BASELINE

## 5. Supported original model

Preserve the existing physical scheduling framework:

- Common physical precedence DAG.
- Stable physical operation identities.
- Explicit finite supported worlds.
- Positive rational world probabilities.
- Fixed predecessor-closed mandatory sets.
- Positive physical processing durations.
- Supported mandatory observation backbone.
- Start-independent observation durations and outcomes.
- World-invariant, noninformative discretionary execution.
- Irreversible nonnegative additive charges.
- Shared global and per-actor budget coordinates.
- Progressive refining information.
- Physical releases.
- Guard and artifact-adoption semantics.
- At-most-once physical acquisition.
- Original renewable resource capacities.
- Original dispatch-event semantics.

The principal exact normal-form theorem still assumes ample renewable capacity, or a separately established supported special contract.

The additional capacity-aware bounds extend its applicability through necessary relaxations.

They do not currently establish unrestricted finite-capacity exactness.

## 6. Existing observe-early, commit-late normal form

Under the supported contract, for every feasible nonanticipative timed policy \(\pi\), there exists a normal-form policy satisfying:

\[
T_w^{NF}\leq T_w^\pi
\]

and

\[
P_w^{NF}\subseteq P_w^\pi
\]

for every world \(w\).

Here:

- \(T_w\) is evidence-ready completion.
- \(P_w\) is the set of irreversibly acquired physical identities.

Preserve the distinctions between:

- Evidence-ready completion.
- Observable termination.
- Physical drain.
- Host-return time.

Historical objectives may use observable return plus expenditure rather than evidence-ready completion alone.

Every original-to-relaxation comparison must preserve the correct lower-bound direction for the actual objective.

## 7. Existing greatest deadline table

Let:

- \(M_w\) denote the mandatory residual identities in world \(w\).
- \(\ell_w(o)\) denote the mandatory tail from the start of operation \(o\).
- \(\delta(w,v)\) denote first observable separation.
- \(D_w\) denote the prescribed world deadline.

The greatest-table characterization is:

\[
q_{v,o}(D)=
\min_{\substack{
w:o\in M_w\\
D_w-\ell_w(o)<\delta(w,v)
}}
[D_w-\ell_w(o)].
\]

An empty minimum equals infinity.

A finite entry indicates a necessary acquisition under the declared model and deadline vector.

The strict separation inequality implements observation-before-dispatch at equality.

Preserve this convention in every new parametric and symbolic calculation.

## 8. Existing minimum sufficient budgets

For least paid sets \(P_v^D\), the minimum sufficient shared budget coordinate is:

\[
B_j^{\min}(D)
=
\max_v c_j(P_v^D).
\]

Under the ample-capacity exact contract, this characterizes simultaneous shared-budget sufficiency.

Under finite capacity, the same characterization can remain necessary without being sufficient.

Do not conflate these two statements.

## 9. Additional Phase 1 original start-transfer theorem

The strongest new result from Additional Phase 1 is the start-preserving emulation.

For a feasible original capacity-constrained policy \(\pi\) meeting deadlines \(D\), a finite residual greatest-table entry implies:

\[
o\in P_w^\pi
\]

and

\[
s_{w,o}^{\pi}\leq q_{w,o}(D).
\]

Combining this with a justified original earliest physical start gives:

\[
e_{w,o}
\leq s_{w,o}^\pi
\leq q_{w,o}(D).
\]

The theorem does not require original mandatory observations to execute at their normalized earliest dates.

The capacity-relaxed emulation instead preserves original residual physical launches while virtually reconstructing the delayed original information history.

Only justified guard-ineligible optional identities may be omitted.

The mandatory backbone uses independently valid original start windows derived from mandatory physical tails.

This distinction is essential.

Do not use normalized earliest backbone start times as exact original start times when renewable contention can delay observation execution.

## 10. Existing compulsory-overlap result

For a nonpreemptive operation of duration \(p_i\) whose original start satisfies:

\[
e_i\leq s_i\leq q_i,
\]

the minimum unavoidable occupation of interval \([a,b)\) is:

\[
\omega_i(a,b)=
\max\left(
0,
\min(
p_i,
b-a,
e_i+p_i-a,
b-q_i
)
\right).
\]

For a renewable pool \(r\) with capacity \(\kappa_r\), every original feasible policy meeting the target deadlines must satisfy:

\[
\sum_i a_{ir}\omega_i(a,b)
\leq
\kappa_r(b-a)
\]

for every relevant interval.

A strict violation proves original deadline infeasibility.

Passing these inequalities does not establish general resource feasibility.

The formula is established cumulative scheduling mathematics.

The potentially differentiated contribution is the derivation of its forced physical identities and original latest windows from progressive information.

---

# PART III — ADDITIONAL PHASE 1 RESULTS TO PRESERVE

## 11. Strongest analytical witness

The completed phase contains a shared-resource information-capacity witness with:

- Two equally probable worlds.
- Mandatory observation \(H\), duration two.
- Private branch operation \(A\), duration two.
- Private branch operation \(B\), duration two.
- All operations using one unit of the same renewable pool.
- Pool capacity two.
- The observation distinguishes the worlds upon completion.
- Budget permitting all three acquisitions.

Reported and independently reproduced robust results:

```text
Capacity-free normal-form lower bound: 2

Perfect-information cumulative lower bound: 2

Combined ordinary lower bound: 2

Information-capacity lower bound: 4

Verified feasible upper bound: 4

Original robust optimum: 4
```

For common deadlines below four, both private branches are forced before information becomes available.

Together with the mandatory observation, they create an unavoidable capacity conflict.

The original policy that executes the observation first and then the appropriate branch attains four.

Preserve this witness as a principal regression.

## 12. Fresh held-out results

Additional Phase 1 reported:

| Measurement | Outcome |
|---|---:|
| Frozen held-out rows | 192 |
| Distinct full configurations | 186 |
| Structural signatures | 128 |
| Development cases | 48 |
| Tiny exact-reference runs | 120 |
| Distinct tiny configurations | 101 |
| Strict improvement over strongest simple bound | 42 |
| Strict information-capacity improvement over combined bound | 34 |
| Exact joint physical held-out comparisons | 111 |

Of the 34 strict information-capacity improvements:

- Sixteen arise from the deliberately constructed compulsory-interaction family.
- Eighteen arise from the other 176 rows.

Thus, excluding the deliberately constructed family, the strict improvement rate is approximately 10.2%.

The independent audit also found:

- Median strict improvement across the 34 improved rows: \(9/14\).
- Median strict improvement outside the constructed family: \(1/5\).
- Maximum improvement outside the constructed family: \(5/7\).

These values mix modeled objective units and should not be presented as universal effect sizes.

The new mechanism is mathematically useful, but its general empirical impact remains modest.

## 13. Historical applicability results

Additional Phase 1 attempted all 348 archived original instances:

```text
240 primary instances
60 larger instances
48 structural-generalization instances
```

It produced:

- 348 retained lower endpoints.
- 347 newly generated feasible original upper bounds.
- One additional replayed earlier feasible upper bound.
- Complete finite interval coverage.
- 201 stronger lower bounds compared with the earlier normalized Phase 2 relaxation.

Against the strongest retained historical evidence:

- Three previously unresolved original optima were resolved.
- Eight additional certificates of previously known optima were established.
- Five larger historical intervals narrowed.

The newly resolved larger instances were:

```text
pub-larger-001
pub-larger-009
pub-larger-039
```

The other strictly narrowed larger intervals were:

```text
pub-larger-018
pub-larger-052
```

The larger cohort's exact interval coverage increased from 32 to 35 of 60 against the strongest prior evidence.

Do not report this as an increase from zero to 35.

The earlier zero referred to the original Phase 3 normal-form certificate method, not all retained exact references and earlier policies.

## 14. Historical information-capacity weakness

The most important limitation of the historical study is:

- The information-induced resource component strictly improves the already-combined bound on only four historical primary instances.
- Only two of these improvements survive as strict improvements against the strongest retained earlier evidence.
- It produces no strict improvement beyond the combined bound on the 60 larger historical instances.

The three newly resolved larger optima are genuine achievements.

However, their resolution is explained by stronger ordinary capacity floors or an improved feasible upper policy, not a strict gain from the new information-induced resource bound.

Phase 2 should explicitly investigate this limitation.

## 15. External PSPLIB results

Additional Phase 1 reports:

- 48 original official J30 deterministic instances.
- 46 independent exact deterministic comparisons.
- Two time-limited feasible incumbents.
- 48 constructed contingent overlays.
- 48 verified contingent intervals.
- 17 matching interval endpoints.
- Median absolute overlay gap of five.
- Maximum absolute overlay gap of 49.
- Zero strict information-capacity improvements beyond the combined ordinary bound on the existing overlays.

The external original instances preserve deterministic resource-constrained scheduling structure.

The contingent worlds, observations, alternative obligations, and irreversible costs are constructed overlays.

The original overlays use dedicated observation resources and substantial common mandatory work.

Retain them as a negative or neutral external baseline.

Do not replace them merely because a new overlay produces more favorable results.

## 16. Optional-information result

The explicit two-stage optional-information decision problem was proved strongly NP-complete, including unit durations and unit charges.

All 80 independent Test Cover comparisons agree.

The task-relevant terminal-union theorem and higher-order conflict witness were also completed.

These are retained supporting results.

Do not spend the main part of Phase 2 reopening unrestricted optional adaptive sensing.

## 17. Existing verification

Coding-agent-reported verification:

```text
99 pinned targeted tests
1,373 retained tests
451 retained subtests
28/28 branch-wide stages
3,501 scientific audit checks
27 adversarial controls rejected
4 additional focused corruptions rejected
12 regenerated data tables
14 regenerated vector figures
```

Independent audit:

- All three supplied archives passed ZIP integrity checks.
- Both scientific package checksum manifests passed.
- The 3,501 recorded scientific checks were independently rerun.
- All 27 principal adversarial controls were rejected.
- Fourteen permanent targeted tests passed, with two comparator-dependent skips.
- All 36 exact-real numerical SMT study records were reproduced.
- All 80 optional-information records were reproduced.

The independent environment lacked OR-Tools.

Do not claim that the independent planner reran all CP-SAT reference optimizations.

---

# PART IV — MANDATORY CORRECTNESS REPAIRS

## 18. Repair the expected-objective lower-bound defect

This is a P0 requirement.

The independent audit discovered a genuine lower-bound correctness failure.

Using the supplied shared-pool witness:

```python
relaxation(
    problem,
    {"objective": "expected"}
)
```

returns a valid expected lower bound of three.

However:

```python
relaxation(
    problem,
    {
        "objective": "expected",
        "offset": (-100, -100)
    }
)
```

returned:

```text
LOWER_BOUND_VERIFIED
Claimed lower bound: 53
Verified feasible expected objective: 3
```

This is mathematically invalid.

The expected objective ignores affine offsets in its actual evaluation, while the capacity lift passes those offsets into an intermediate robust scalar optimization and interprets the shifted value as an ordinary completion-time lower bound.

The shifted affine scalar is not generally a physical maximum completion time.

## 19. Define a strict objective contract

Introduce or strengthen a single authoritative objective validation layer.

It should explicitly distinguish:

- Expected completion.
- Mean completion aliases.
- Expected completion plus expenditure.
- Common robust maximum completion.
- Affine robust maximum.
- Affine maximum plus expected expenditure.
- Lexicographic objectives.
- Supported original historical objective variants.

For every objective, validate:

- Allowed fields.
- Required fields.
- Offset semantics.
- Slope semantics.
- Probability semantics.
- Expenditure weights.
- Sign restrictions.
- Rational encoding.
- Objective evaluation.
- Bound construction.
- Certificate query identity.

For expected and mean objectives, either reject irrelevant affine coefficients or explicitly canonicalize them before every dependent calculation.

Do not silently accept ambiguous combinations.

Record the chosen API behavior.

Ensure that optimization, independent verification, and physical replay evaluate exactly the same objective contract.

## 20. Required objective corruption tests

Test at least:

- Expected objective with negative affine offsets.
- Expected objective with positive offsets.
- Expected objective with nonunit slopes.
- Mean objective aliases with incompatible fields.
- Missing coefficients.
- Malformed coefficient lengths.
- Zero slopes.
- Negative slopes.
- Unsupported negative expenditure weights.
- Incorrect probability lengths.
- Probabilities not satisfying the declared contract.
- Affine query relabeled as expected.
- Expected certificate attached to a different objective.
- Rehashed objective corruption.
- Valid self-described certificate presented for a different expected query.

Reproduce and retain the previous 53-versus-3 counterexample.

It must no longer yield a valid verified lower-bound disposition.

## 21. Audit all public verification routes

Do not repair only the main command-line path.

Inspect:

- Standalone lower-bound API.
- Interval certificate issuer.
- Lower-bound checker.
- Original-policy verifier.
- Expected-objective wrapper.
- Historical result verifier.
- Scalar frontier verifier.
- Query normalization code.
- Serialized objective metadata.

Every route must enforce the same objective semantics.

A protection that only notices \(L>U\) when a feasible upper bound exists is insufficient.

The lower-bound claim itself must be correct independently of whether an upper policy has been constructed.

---

## 22. Repair historical certification accounting

The independent audit identified a separate reporting and schema problem.

The stored historical classifications contain:

```text
Previously certified Phase 2 optimum: 106
Previously certified closeout optimum: 166
New certificate of known optimum: 8
Newly resolved optimum: 3
Certified nonzero gap: 65
```

These total 348.

However, direct inspection of the stored interval endpoints found:

```text
188 matching stored lower and upper endpoints

95 known-optimum classifications with unequal
stored policy interval endpoints

65 other positive-width stored intervals

160 total positive-width stored policy intervals
```

Thus, 283 records may have an independently known optimal value under the reported provenance, but only 188 currently store a physical policy interval with matching endpoints.

These are different scientific achievements.

## 23. Mandatory historical example

Preserve the following case:

```text
Instance: pub-heldout-002

Classification:
PREVIOUSLY_CERTIFIED_CLOSEOUT_OPTIMUM

Known exact optimum:
95182/25

Stored lower bound:
95182/25

Stored feasible upper bound:
19386/5
```

Its stored policy interval has width:

\[
19386/5-95182/25
=
1748/25
=
69.92.
\]

A previous exact optimum may remain valid.

But the currently stored replayed policy does not attain that optimum.

Do not represent this record as a matching physical optimality interval.

## 24. Redesign the historical evidence schema

Separate at least the following fields:

```text
original_model_fingerprint
original_query_fingerprint

known_optimal_value
known_optimum_provenance
known_optimum_verification_status

verified_lower_bound
lower_bound_provenance
lower_bound_certificate_status

verified_policy_upper_bound
policy_fingerprint
physical_replay_status

stored_interval_width
stored_interval_exact

current_policy_attains_known_optimum

previously_known_optimum
newly_established_optimum
new_certificate_of_known_optimum

matching_original_policy_certificate
```

The exact naming may follow repository conventions.

The important requirement is that optimal value knowledge, lower-bound evidence, feasible-policy evidence, and matching endpoint certificates remain distinct.

## 25. Reconcile the 95 mismatching cases

Attempt to recover and authoritatively replay the original optimum-attaining policies where they exist in earlier archives.

For each of the 95 records, determine:

1. Whether the exact optimum is independently supported.
2. Whether an original optimum-attaining policy is available.
3. Whether its model and objective fingerprints match.
4. Whether the policy passes current original replay.
5. Whether the stronger previous policy can replace the current weaker upper.
6. Whether the exact value is known but no replayable attaining policy is retained.
7. Whether the prior provenance is incomplete or unsupported.

Do not fabricate an attaining policy.

If an earlier exact optimum is valid but its policy is unavailable, retain the known-optimum status and separately report the positive stored policy interval.

Report all resulting counts from actual endpoint arithmetic.

Do not assume the final counts must remain 188, 95, and 65 after valid reconciliation.

## 26. Strengthen the historical audit

The audit must independently establish:

- Correct lower-bound proof or provenance.
- Correct original upper replay.
- Exact interval endpoint equality.
- Known-optimum provenance.
- Previously known versus newly resolved status.
- Matching physical optimality.
- Correct objective identity.
- Correct original model identity.

Merely checking:

\[
L\leq U
\]

does not establish lower-bound validity.

Merely reading a stored status label does not establish exact optimality.

Add adversarial status and provenance mutations, including records rehashed after semantic corruption.

---

# PART V — STARTING-STATE AUDIT AND RESEARCH GOVERNANCE

## 27. Inspect actual repository artifacts

Begin with the final Additional Phase 1 run:

```text
outputs/parsec_vl/icaps2027-capacity/
    additional-phase1-20261205-r4/
```

Important reports:

```text
outputs/parsec_vl/icaps2027-capacity/
    additional-phase1-20261205-r4/REPORT.md

outputs/parsec_vl/icaps2027-capacity/
    additional-phase1-20261205-r4/VERIFICATION.md

docs/icaps2027/capacity_phase1/
```

Inspect the actual available filenames.

Expected supporting material includes:

- Mathematical theory.
- Assumption ledger.
- Start-transfer proof.
- Capacity lower-bound proof.
- Energetic reasoning.
- Causal realization.
- Optional-information theorem.
- Symbolic verification.
- Benchmark protocol.
- Literature comparison.
- Independent audit.
- Historical reconciliation.
- Phase 2 handoff.
- Reproducibility instructions.

These are starting references, not permission to assume every file is present.

## 28. Locate reusable implementations

Identify the existing:

- Physical model validator.
- Normal-form solver.
- Information-tree solver.
- Greatest-table implementation.
- Capacity relaxation.
- Per-world cumulative CP-SAT reference.
- Joint dedicated-backbone CP-SAT reference.
- Flexible real SMT reference.
- Existing historical event-policy search.
- Causal scheduling portfolio.
- Original physical replay.
- Certificate verification logic.
- Exact rational serialization.
- Benchmark and experiment infrastructure.

Reuse existing components wherever mathematically appropriate.

Do not create another disconnected framework.

## 29. Freeze the starting state

Record:

- Branch.
- Commit.
- Staged and unstaged changes.
- Source identity.
- Existing run and manifest identities.
- Previous archive hashes.
- Dependency versions.
- Available CPU and memory.
- Available disk space.
- Existing comparator capabilities.
- Missing evidence and unavailable dependencies.

Preserve the staged merge and unrelated research work.

Do not commit, push, reset, abort the merge, or delete unrelated files.

Create a new versioned research run.

## 30. Prospective experimental protocol

Before inspecting new held-out outcomes, freeze:

- Candidate theorems.
- Principal hypotheses.
- Development population.
- Confirmatory populations.
- Structural benchmark families.
- Comparator configurations.
- Resource and time limits.
- Primary metrics.
- Exclusion rules.
- Negative-result handling.
- Required independent references.
- Acceptance criteria.

Historical workloads and existing Phase 1 held-out workloads are now previously inspected evidence.

They may be used for regression, transfer, and retrospective comparison.

They are not untouched Phase 2 confirmatory data.

---

# PART VI — PRINCIPAL RESEARCH QUESTIONS

## 31. Research questions

### RQ1 — Complete energetic separation

Can every violated classical energetic inequality be found exactly for the finite set of information-induced original physical start windows?

### RQ2 — Information-specific strength

Does complete energetic reasoning on information-forced acquisitions produce stronger necessary resource constraints than complete ordinary energetic reasoning on mandatory work?

### RQ3 — Full start-transfer value

Does using the greatest transferred original latest starts improve upon the coarse mandatory-tail and common-deadline windows used in Additional Phase 1?

### RQ4 — Parametric scalar optimization

Can the complete information-capacity relaxation be optimized exactly along common or heterogeneous affine deadline families without an arbitrary time grid?

### RQ5 — Expected-objective strengthening

Can independently verified contingent deadline conflicts provide stronger expected completion and expected-expenditure lower bounds than the current robust-to-expected lift?

### RQ6 — Shared-resource independent reference

Can a flexible original physical reference validate the new start-transfer and capacity bounds without fixing mandatory observations to normalized dates?

### RQ7 — Original physical reconstruction

Can the discovered information-capacity conflicts guide better causal policy realization?

### RQ8 — Applicability

Do the new bounds improve original historical and external derived contingent instances against the strongest matched baselines?

### RQ9 — Scientific differentiation

What is mathematically new in the integration of progressive information, original acquisition windows, and complete parametric resource reasoning?

## 32. Principal hypotheses

Treat these as hypotheses, not established outcomes.

- H1: Complete energetic separation detects valid conflicts missed by selected endpoint checks.
- H2: Information-forced acquisition windows strictly strengthen complete ordinary mandatory-work energetic reasoning on some nontrivial families.
- H3: Full transferred latest-start windows strictly strengthen coarse acquisition windows on some nontrivial families.
- H4: Exact parametric optimization produces stronger scalar lower bounds than the Phase 1 common-part frontier.
- H5: Direct deadline-conflict reasoning strengthens expected-objective lower bounds.
- H6: Independent flexible shared-resource references confirm the validity of the new relaxation.
- H7: Some improvements survive comparison with the strongest retained historical and external evidence.
- H8: The method can be implemented with a meaningful, explicitly characterized computational cost.

Do not redefine these hypotheses after observing unfavorable confirmatory outcomes.

---

# PART VII — COMPLETE FIXED-QUERY ENERGETIC SEPARATION

## 33. Main mathematical objective

For a fixed feasible relaxed deadline vector \(D\), derive the forced original physical operations and their valid necessary start windows.

For each world and renewable resource, determine whether there exists an interval \([a,b)\) such that:

\[
\mathcal E_{w,r}(a,b;D)
=
\sum_{i\in P_w^D}
a_{ir}\omega_i(a,b;D)
-
\kappa_r(b-a)
>0.
\]

The maximum positive value is an energetic overload witness.

The result is a necessary original feasibility condition.

Completeness here means complete separation of the specified energetic inequalities.

It does not mean complete detection of every possible cumulative scheduling infeasibility.

Maintain this distinction throughout the theory, implementation, and report.

## 34. Mandatory five-job counterexample

The independent audit found a case missed by the current endpoint-only interval search.

Use a single resource of capacity four.

| Job | Earliest start | Latest start | Duration | Demand |
|---|---:|---:|---:|---:|
| A | 1 | 2 | 5 | 3 |
| B | 1 | 4 | 3 | 1 |
| C | 7 | 11 | 2 | 3 |
| D | 6 | 6 | 6 | 2 |
| E | 7 | 9 | 6 | 2 |

The existing endpoint set consists of dates derived from:

\[
e_i,\quad e_i+p_i,\quad q_i,\quad q_i+p_i
\]

and applicable horizon endpoints.

The independent audit found no strictly positive energetic violation among all interval pairs formed solely from those dates.

But the interval:

\[
[a,b)=
[17/2,23/2)
\]

has compulsory resource-time contributions:

```text
A: 0
B: 0
C: 3/2
D: 6
E: 5

Total required energy: 25/2

Available energy: 12

Strict overload: 1/2
```

Reproduce the exact witness independently.

Retain it as a permanent regression for complete separation.

If the implemented endpoint-only method differs from the audited version, explain precisely why.

## 35. Literature requirement

Complete separation of deterministic cumulative energetic inequalities is established research.

Investigate relevant primary work by:

- Derrien and Petit.
- Ouellet and Quimper.
- Other researchers on energetic reasoning interval characterization.
- Cumulative resource propagation and resource-constrained project scheduling lower bounds.

Do not claim originality for discovering that classical endpoint-only checks can be incomplete.

Do not present an established complete energetic separator as a new general-purpose scheduling algorithm.

The scientific novelty candidate lies in the information-dependent construction and exact parametric optimization of the windows.

## 36. Implement an independent exact reference separator

Develop a straightforward exact reference based on the piecewise-linear structure of the overlap function.

For fixed job parameters:

\[
\omega_i(a,b)
=
\max(
0,
\min(p_i,b-a,e_i+p_i-a,b-q_i)
).
\]

The affine expressions change order only along equality boundaries.

For example, candidate boundaries arise from equalities among:

\[
0,\quad p_i,\quad b-a,\quad e_i+p_i-a,\quad b-q_i.
\]

These lines partition the interval-parameter plane into cells.

Within each cell, every overlap function is affine.

Consequently, the total energy excess is affine.

Investigate and formally establish a complete finite reference by evaluating:

- Relevant arrangement vertices.
- Horizon boundary intersections.
- The interval diagonal \(a=b\).
- Other necessary boundary or degeneracy cases.

Use exact rational arithmetic.

Prove a valid finite interval domain.

For finite windows, investigate restricting attention to a bounded horizon containing all possible execution intervals.

Do not assume a particular bound without showing that trimming an interval outside the execution support cannot hide a positive violation.

## 37. Arrangement-based proof requirements

Address:

- Parallel equality lines.
- Identical equality lines.
- Degenerate vertices.
- Zero-length intervals.
- Rational intersections.
- Negative affine objective offsets that still produce nonnegative physical deadlines.
- Empty forced operation sets.
- Invalid or empty start windows.
- Infinite nonexecution entries.
- Zero-demand operations.
- Resource capacities equal to zero where supported.
- Operations whose demands exceed capacity.
- Multiple resources.
- Fixed backbone windows.
- Permanently forced residual identities.

A positive overload must have a physically meaningful finite interval witness.

Do not rely on floating-point sign comparisons near zero.

A rational equality is not a strict violation.

## 38. Implement a stronger established separator

Where practical, implement or adapt a verified published complete energetic reasoning algorithm.

Compare it against the arrangement-based exact reference.

The production research implementation may use an efficient established method.

The independent reference should remain simpler and structurally different.

If full algorithm implementation is not feasible, retain the exact reference and an explicitly bounded practical route.

Do not claim completeness for an optimized route merely because it agrees on a few examples.

## 39. Compare fixed-query separator levels

Implement and compare:

```text
E0: Mandatory workload energy only.

E1: Mandatory compulsory-part reasoning.

E2: Current selected-interval energetic method.

E3: Current endpoint-pair energetic method.

E4: Complete energetic reasoning on ordinary mandatory windows.

E5: Complete energetic reasoning on forced acquisition windows
    with coarse latest starts.

E6: Complete energetic reasoning on full transferred
    original latest-start windows.
```

For every query, record:

- Whether a violation exists.
- Maximum overload where supported.
- Witness interval.
- Forced identity set.
- Necessary earliest and latest starts.
- Relevant resource.
- Exact total energy.
- Available capacity.
- Computation time.
- Independent verification result.

This hierarchy is necessary to identify which gains come from established energetic reasoning and which come from our information structure.

## 40. Certificate for complete fixed-query separation

A positive energetic certificate should bind:

- Original model identity.
- Expected query identity.
- Supported start-transfer scope.
- Deadline vector.
- World.
- Renewable resource.
- Necessary forced identities.
- Original earliest and latest windows.
- Durations and demands.
- Interval endpoints.
- Per-job overlap contributions.
- Total energy.
- Available capacity.
- Strict overload.

The independent verifier must reconstruct the necessary original windows.

It must not trust a serialized latest-start table.

For a claim that no energetic violation exists, independently verify the completeness of the applied separation method or provide the complete finite reference evidence.

A no-violation certificate is a statement about the energetic relaxation only.

It is not an original feasibility certificate.

---

# PART VIII — FULL ORIGINAL START-WINDOW EXPLOITATION

## 41. Existing implementation weakness

Additional Phase 1 established a stronger theorem than some of its scalar algorithms currently exploit.

The theorem gives:

\[
s_{w,o}^{\pi}\leq q_{w,o}(D).
\]

However, the scalar common-part machinery frequently uses weaker windows such as:

\[
D_w-\tau_{w,o}
\]

for mandatory work, and:

\[
D_{\max}-p_o
\]

for forced extra work.

These may be valid but discard information-specific timing constraints.

Phase 2 must investigate the full value of the transferred original latest-start bounds.

## 42. Construct the window hierarchy

For every supported deadline query, distinguish:

### W0 — Ordinary mandatory windows

Only required world-specific mandatory work, with standard earliest starts and completion-tail latest starts.

### W1 — Forced acquisitions with coarse windows

Include information-forced paid identities, but use conservative common completion bounds.

### W2 — Full transferred residual windows

Use:

\[
q_{w,o}(D)
\]

for every forced residual physical identity.

### W3 — Strengthened valid original earliest windows

Combine W2 with stronger independently justified physical earliest-start propagation.

### W4 — Capacity-aware window tightening

Only if independently proved, propagate additional necessary resource constraints to strengthen original start windows.

Do not use heuristic realized-policy start dates as necessary earliest bounds.

Do not use normalized backbone starts as necessary original latest starts.

## 43. Validate nested bound strength

Where the window hierarchy is mathematically nested, prove:

- Adding necessary operations cannot weaken energetic overload detection.
- Tightening a valid start window cannot reduce the minimum compulsory overlap.
- Removing a necessary identity without proof can invalidate the bound.
- Loosening the deadline should not strengthen a correctly constructed necessary energetic test under the monotonicity contract.

For fixed valid processing durations, demands, and earliest starts:

\[
q'_i\leq q_i
\]

implies:

\[
\omega_i(a,b;[e_i,q'_i])
\geq
\omega_i(a,b;[e_i,q_i]).
\]

This is elementary but important for the dominance proof.

Explain how changing acquisition sets affects the comparison.

## 44. Prove or test original earliest-start strengthening

Investigate stronger safe earliest bounds from:

- Original physical releases.
- Mandatory predecessor chains.
- Required artifact availability.
- Mandatory observation predecessors.
- Original guard authorization.
- Independently justified cumulative propagation.

For every new earliest bound, establish necessity in the original physical model.

In particular, an earliest date observed in a feasible heuristic schedule is not generally a necessary earliest bound.

If a new propagation method depends on assumptions absent from historical models, restrict its scope.

---

# PART IX — PRINCIPAL NEW THEOREM: EXACT PARAMETRIC SCALAR RELAXATION

## 45. Central objective

This is the highest-priority mathematical task.

For an affine deadline family:

\[
D_w(t)=a_w+b_wt,\qquad b_w>0,
\]

define a finite-capacity necessary relaxation combining:

1. Existing physical deadline floors.
2. Shared irreversible budget feasibility.
3. Ordinary deterministic capacity floors.
4. Information-forced original physical identities.
5. Necessary original start windows.
6. Complete energetic reasoning for all relevant worlds and renewable resources.

The objective is to compute the strongest scalar lower bound represented by this relaxation.

Do not confuse this with solving the original finite-capacity problem exactly.

## 46. Formal relaxation definition

Define \(\mathcal R(t)\) to hold when:

- The normalized physical deadline conditions hold.
- The required least acquisition sets satisfy the shared irreversible caps.
- Every necessary original start window is nonempty.
- Every necessary original resource-demand condition holds.
- All complete energetic inequalities hold.

Define:

\[
t_E=
\inf\{t:\mathcal R(t)\}.
\]

For every feasible original policy \(\pi\) with affine bottleneck value \(\phi(T^\pi)\), prove:

\[
\mathcal R(\phi(T^\pi)).
\]

Then:

\[
t_E\leq OPT_{\mathrm{original}}.
\]

If attainment is established, replace the infimum by a minimum.

If attainment is not established, report the correct infimum semantics.

Do not silently assume that every piecewise-defined relaxation has an attained optimum.

## 47. Acquisition and forcing regimes

For the deadline family:

\[
x_{w,o}(t)
=
a_w+b_wt-\ell_w(o).
\]

A world-specific forcing incidence is active when:

\[
x_{w,o}(t)<\delta(w,v).
\]

For finite separation, it disappears at:

\[
t=
\frac{\ell_w(o)+\delta(w,v)-a_w}{b_w}.
\]

Permanent indistinguishability produces incidences that may remain active indefinitely.

The existing acquisition-removal threshold may identify when an entire physical identity disappears.

However, individual forcing incidences can disappear before the entire identity disappears.

Therefore, the complete parametric window description must account for more than paid-set changes alone.

Investigate the distinction between:

- Forcing-incidence changes.
- Paid-identity changes.
- Changes in which affine function attains the greatest-table minimum.
- Physical start-window changes.
- Energetic active-expression changes.

Do not assume the previous acquisition-removal dates alone describe all relevant latest-start behavior.

## 48. Piecewise-affine greatest-table representation

Within a regime with fixed active forcing incidences:

\[
q_{v,o}(t)
=
\min_{w\in A_{v,o}}
(a_w+b_wt-\ell_w(o)).
\]

This is a lower envelope of affine functions.

For common slopes, the active minimum may simplify substantially.

For heterogeneous slopes, relevant envelope crossings must be considered.

Investigate:

- Exact construction of forcing regimes.
- Exact lower-envelope transitions.
- Compression using the existing information tree.
- Permanent acquisitions.
- Infinite latest starts for unforced identities.
- Rational boundary dates.
- Strict split-date semantics.
- Complexity in explicit world count, operation count, and active incidence count.

Use the strongest valid existing sparse and tree representations.

Do not automatically materialize unnecessary dense world-pair structures if a compact route suffices.

## 49. Candidate parametric reference based on arrangement geometry

For a scalar region where every necessary latest start is affine in \(t\), the energetic overlap expression is piecewise affine in:

\[
(a,b,t).
\]

Investigate a complete exact reference as follows.

At a fixed \(t\), the equality boundaries of the overlap expressions define lines in the \((a,b)\) plane.

Within a fixed latest-window regime, their coefficients in \(a\) and \(b\) are constant and their right-hand sides may be affine functions of \(t\).

Consequently, intersections of nonparallel boundary lines can be affine functions of \(t\).

This may permit exact enumeration of candidate interval vertices along the scalar parameter.

For each candidate vertex:

1. Determine the scalar domain in which it lies in the valid interval region.
2. Substitute its affine endpoint expressions into every overlap term.
3. Determine the exact scalar dates where active affine expressions change.
4. Derive the corresponding piecewise-affine energy excess.
5. Identify the scalar dates where the excess becomes zero.

Establish a formal proof before relying on this construction.

Account for horizon boundaries and degeneracies.

An arrangement-based algorithm may be computationally expensive but still useful as an independent exact reference.

Do not claim that it is the most efficient possible algorithm.

## 50. Alternative exact reference formulation

If arrangement enumeration is not the best route, investigate a finite polyhedral or disjunctive formulation.

Possible approaches include:

- Exact piecewise-affine constraint enumeration.
- Linear programming on explicitly identified cells.
- SMT over linear real arithmetic.
- Parametric linear programming.
- Finite interval candidate verification derived from established energetic theory.

Any reference must preserve:

- Exact strict inequality semantics.
- Rational arithmetic.
- The changing forced set.
- The changing greatest windows.
- All relevant resource inequalities.
- Correct original lower-bound direction.

Do not use arbitrary finite time discretization as the principal exact method.

## 51. Monotonicity of the scalar relaxation

Under positive slopes \(b_w\), investigate and prove whether:

\[
t_1\leq t_2
\Longrightarrow
\mathcal R(t_1)\Rightarrow\mathcal R(t_2).
\]

The intended reasoning is:

- Physical deadline conditions become weaker.
- Necessary paid sets can shrink.
- Finite greatest starts can move later.
- Original latest windows become weaker.
- Fixed valid earliest bounds remain unchanged.
- Minimum compulsory overlap cannot increase.
- Shared expenditure caps become no harder to satisfy.

If earliest-window propagation changes with \(t\), prove the required monotonicity separately.

If a new propagation rule violates the monotonicity argument, do not use monotone search without correction.

## 52. Right-continuity and scalar attainment

Investigate the exact behavior at every forcing or acquisition threshold.

The convention is:

\[
x_{w,o}(t)<\delta(w,v)
\]

rather than a non-strict comparison.

At equality, information is already available for dispatch.

Thus, a forced acquisition may disappear exactly at its threshold.

A greatest start may also jump to a later value when a forcing incidence disappears.

Prove the appropriate continuity or one-sided continuity properties.

Do not approximate strict region boundaries with arbitrary epsilons.

For each scalar candidate, distinguish:

- Region interior.
- Included left endpoint.
- Excluded right endpoint.
- Exact breakpoint evaluation.
- Permanent final region.
- Infeasible budget region.
- Empty physical window region.

Determine whether the earliest relaxation-feasible scalar is attained.

If only an infimum is established for a particular generalized contract, preserve that disposition.

## 53. Finite upper search horizon

Develop a justified scalar search horizon where appropriate.

Possible approaches:

- Use a known verified original feasible policy as an upper scalar bracket.
- Use a separately proved finite relaxation-feasible target.
- Derive a conservative finite horizon under finite durations, finite releases, and appropriate terminal obligations.

If no finite upper bracket is available, distinguish:

- Proven infeasibility.
- Unresolved search horizon.
- Unsupported model.
- Finite lower bound only.

Do not declare infeasibility simply because a chosen finite search horizon contains no feasible scalar.

## 54. Exact scalar candidate theorem

The desired theorem should establish a finite exact description of the relevant scalar candidates arising from:

1. Initial physical floors.
2. Capacity-aware physical floors.
3. Information forcing transitions.
4. Paid-set removal thresholds.
5. Latest-window envelope transitions.
6. Interval candidate validity changes.
7. Energetic active-expression transitions.
8. Exact energetic zero crossings.
9. Relevant feasible-boundary dates.

Prove that the candidate set is sufficient for optimizing the declared scalar relaxation.

If a smaller candidate characterization can be proved, prefer it.

If the general heterogeneous affine case becomes too complex, first establish a rigorous common-slope theorem and then investigate the general case.

A narrower valid theorem is preferable to a broad unproven statement.

## 55. Computational complexity requirements

For every exact algorithm, provide a complexity analysis in terms of:

- \(m\): explicit supported worlds.
- \(n\): physical operations.
- \(I\): mandatory or forcing incidences.
- \(R\): renewable resource pools.
- \(d\): irreversible budget dimensions.
- Information-tree size.
- Number of forcing regimes.
- Number of active envelope segments.
- Number of candidate intervals.
- Number of scalar critical dates.
- Rational input bit length.
- Output and certificate size.

Distinguish:

- Polynomial arithmetic complexity.
- Polynomial bit complexity.
- Output-sensitive complexity.
- XP dependence.
- Exponential enumeration.
- Heuristic practical computation.

Do not claim strong polynomiality merely because no integer time grid is used.

An exact arrangement reference may have a high polynomial degree or worse.

Report its actual bound and practical limitations.

## 56. Compare exact scalar methods

At minimum compare:

```text
S0:
Additional Phase 1 common-part scalar bound.

S1:
Complete fixed-query energetic separator
with safe rational bracket search.

S2:
Exact common-slope parametric relaxation.

S3:
Exact heterogeneous affine parametric relaxation,
if established.

S4:
Independent exact parametric reference.

S5:
Independent original finite-capacity optimum,
where tractable.
```

For bracket search, report certified lower and upper relaxation brackets.

Do not label a numerical tolerance interval as an exact rational optimum.

An exact scalar relaxation result requires proof that no earlier scalar satisfies the necessary conditions.

---

# PART X — WEIGHTED SCALAR OBJECTIVES AND BUDGET FRONTIERS

## 57. Preserve objective-dependent exactness

The existing solver supports objectives of the form:

\[
J(t)=
t+\lambda\mathbb E[C(P^t)],
\qquad
\lambda\geq0.
\]

Adding energetic constraints changes which scalar targets are relaxation-feasible.

The previous acquisition-removal candidate set may no longer be sufficient.

Investigate exact optimization over the strengthened relaxation.

Within a region where the paid sets remain constant:

\[
\mathbb E[C(P^t)]
\]

is constant.

Therefore, if the region has a nonempty feasible scalar subset, the earliest feasible scalar is a candidate for minimizing the weighted objective.

Prove the precise statement.

Account for:

- Half-open regions.
- Energetic feasibility crossings.
- Discontinuous paid-set changes.
- Lexicographic tie-breaking.
- Negative affine bottleneck values.
- Zero expenditure weight.
- Permanent acquisitions.
- Exact shared-budget infeasibility.

## 58. Weighted lower-bound soundness

For every original feasible policy \(\pi\), its actual bottleneck value \(t_\pi\) and paid set satisfy the necessary relaxation.

The least normalized paid set at \(t_\pi\) must be a subset of its original paid set under the established start-transfer and normalization contract.

Therefore, a candidate relaxed objective may provide a valid lower bound.

Write this argument explicitly.

Do not treat the relaxed greatest-table schedule as an original capacity-feasible policy.

Do not label the relaxed objective value as a verified original feasible incumbent unless an original physical replay establishes it.

## 59. Budget-frontier extension

Investigate whether the complete scalar relaxation yields a strengthened frontier containing:

- Scalar target.
- Minimum sufficient relaxed irreversible budget.
- Ordinary capacity-floor status.
- Information-forced acquisition status.
- Complete energetic status.
- Certified earliest relaxation-feasible scalar for a given cap.

A scalar target passing the ample-capacity budget frontier can still fail finite-capacity energetic constraints.

If the new frontier is a necessary budget-capacity relaxation rather than an exact original feasibility frontier, name it accordingly.

Do not claim that it solves the full arbitrary multidimensional deadline-budget-capacity Pareto frontier.

---

# PART XI — INDEPENDENT CERTIFICATES FOR PARAMETRIC OPTIMIZATION

## 60. Distinguish fixed-target and global scalar certificates

A single positive overload at scalar target \(t\) proves that target infeasible.

It does not automatically establish that a larger scalar \(t^\star\) is the first relaxation-feasible value.

For global scalar optimality within the relaxation, provide evidence covering all earlier relevant scalar regions.

Possible certificate components include:

- Physical floor exclusion.
- Budget exclusion.
- Empty-window exclusion.
- Exact interval overload witnesses.
- Parametric piecewise-affine overload formulas.
- Region boundaries.
- Coverage of all excluded scalar intervals.
- Verification of the selected relaxation-feasible target.
- Exact handling of tied boundary dates.

## 61. Parametric certificate scope

Use explicit dispositions such as:

```text
FIXED_QUERY_ENERGETIC_INFEASIBILITY_VERIFIED

FIXED_QUERY_NO_ENERGETIC_VIOLATION_VERIFIED

SCALAR_RELAXATION_LOWER_BOUND_VERIFIED

SCALAR_RELAXATION_OPTIMUM_VERIFIED

ORIGINAL_POLICY_FEASIBILITY_VERIFIED

ORIGINAL_OPTIMALITY_VERIFIED
```

These are different claims.

The verifier must not upgrade a relaxation-optimal value to original optimality merely because the relaxation is exact within its own representation.

Original optimality still requires an original feasible policy matching a valid original lower bound.

## 62. Certificate mutation tests

Add adversarial tests for:

- Missing forcing incidence.
- Missing forced identity.
- Incorrect active lower-envelope line.
- Incorrect latest window.
- Incorrect earliest window.
- Incorrect interval candidate.
- Incorrect energetic zero crossing.
- Missing scalar region.
- Incorrect open or closed endpoint.
- Omitted permanent acquisition.
- Incorrect shared budget.
- Incorrect expenditure transition.
- Unsupported observation contract.
- Corrupted rational comparison.
- Infeasible scalar labeled relaxation-feasible.
- Unchecked earlier scalar region.
- Wrong objective.
- Wrong original model.
- Wrong original replay.
- Rehashed semantic mutations.

The checker must reject false claims for the correct reason.

A checksum failure alone is not enough to test mathematical trust boundaries.

---

# PART XII — STRONGER EXPECTED-OBJECTIVE CAPACITY REASONING

## 63. Current expected-objective weakness

The existing implementation strengthens expected completion using a certified maximum completion lower bound \(W\) and individual physical floors \(f_w\):

\[
\mathbb E[T]
\geq
\sum_wp_wf_w
+
\min_w
p_w\max(0,W-f_w).
\]

This can be valid for ordinary maximum completion.

However, it lets the additional delay occur in whichever world has the cheapest expected contribution.

It may discard information about which worlds jointly create an unavoidable physical conflict.

Most archived original objectives involve expected completion or observable return plus irreversible expenditure.

Therefore, strengthening expected-objective reasoning is particularly important for historical applicability.

## 64. Investigate contingent deadline conflict cuts

If a complete energetic separator proves that a deadline vector \(D\) is infeasible, every original feasible completion vector must satisfy:

\[
\exists w:\ T_w>D_w.
\]

This gives a disjunctive necessary constraint.

Investigate how multiple independently verified deadline-conflict certificates can strengthen expected-objective lower bounds.

Examples:

- A specific pair of worlds cannot both meet their targets.
- A subset of worlds cannot all meet its individual target vector.
- A conflict forces at least one protected world to be delayed.
- Multiple independent resource conflicts force several distinct delays.
- Some conflicts are removable only by additional acquisition expenditure or a different deadline allocation.

Do not attribute every overload to one realized world merely because that is where the resource inequality is evaluated.

Its forced acquisition windows may originate from obligations in multiple worlds.

## 65. Conflict provenance

For every information-induced resource witness, identify:

- Mandatory physical identities producing the resource load.
- Speculative identities forced by other worlds.
- The forcing deadline incidences.
- The separation times supporting those incidences.
- The actual resource pool and interval.
- The subset of world deadline requirements needed for the contradiction.

Investigate whether a smaller deadline-conflict core can be derived.

A safe subset conflict requires proof that the selected subset of deadline requirements alone forces the violated resource inequality.

Do not remove world requirements solely because they do not appear in a convenient serialized witness.

For example, if a necessary start bound depends on the minimum of several active forcing incidences, determine which incidence or combination is required to justify that bound.

## 66. Stronger subset-specific expected bound

Suppose a certified conflict establishes:

\[
\max_{w\in C} T_w\geq W_C
\]

for a particular world subset \(C\).

Then a possible valid strengthening is:

\[
\mathbb E[T]
\geq
\sum_wp_wf_w
+
\min_{w\in C}
p_w\max(0,W_C-f_w).
\]

Investigate:

- Precise strict versus non-strict form.
- Necessary assumptions.
- Interaction with individual floors.
- Combination of multiple conflicts.
- Avoidance of double counting.
- Whether overlapping conflict sets require disjunctive optimization.

Do not sum individual conflict penalties unless their simultaneous payment is mathematically justified.

The same world may satisfy several conflicts through one delay.

## 67. Direct multidimensional deadline relaxation

For small explicit world counts, investigate directly optimizing:

\[
\sum_w p_wD_w
\]

over deadline vectors satisfying:

- Existing physical floors.
- Least acquisition budget feasibility.
- Original capacity floors.
- Complete energetic conditions.
- Additional certified deadline-conflict constraints.

This may be substantially stronger than reducing the problem to a common robust scalar.

Possible mathematical routes:

- Enumerating deadline and forcing cells.
- Exact disjunctive optimization.
- Piecewise-affine polyhedral cells.
- SMT-based exact feasibility.
- Branch-and-bound over deadline regions.
- Certified lower bounds from infeasible target vectors.

The earlier binding expected-objective hardness result remains relevant.

Do not claim unrestricted polynomial solvability.

## 68. Exactness and strict inequalities

If the deadline space is divided into open and closed cells, account for the possibility that a cell optimum is an infimum rather than an attained point.

A relaxation using:

\[
T_w\geq D_w
\]

instead of a justified strict condition may still be valid but weaker.

Document any closure operation explicitly.

For exact optimization over an open polyhedral region:

- Establish that the region is nonempty.
- Distinguish closure-optimum value from attained feasible value.
- Check boundary membership.
- Preserve exact rational comparisons.
- Do not label an unattained lower value as a feasible policy.

## 69. Expected expenditure integration

For expected completion plus nonnegative expenditure:

\[
J=
\sum_wp_wT_w
+
\lambda\sum_wp_wc(P_w),
\]

investigate whether a direct deadline-conflict relaxation can retain the exact least-acquisition charge associated with the candidate deadline vector.

The acquisition set may change when any individual world deadline changes.

This creates additional discontinuities and coupling.

Prove the lower-bound argument for every supported objective.

If a complete direct expected-plus-charge solver is not tractable, implement a safe hierarchy of relaxations:

```text
X0:
Existing normalized expected lower bound.

X1:
Ordinary capacity floor strengthening.

X2:
Existing robust-to-expected lift.

X3:
Subset-specific expected conflict lift.

X4:
Multiple-conflict disjunctive lower bound.

X5:
Direct small-world energetic deadline relaxation.

X6:
Direct expected-plus-charge relaxation,
where mathematically established.
```

Report scope and computational cost for each.

## 70. Prioritize useful expected-objective results

The target is not necessarily an exact general expected-objective algorithm.

A differentiated, valid, computationally useful expected lower-bound hierarchy can be scientifically valuable.

In particular, prioritize results that:

- Preserve specific world-subset conflict information.
- Improve upon the ordinary robust-to-expected lift.
- Retain acquisition and budget structure.
- Improve some historically relevant expected-objective bounds.
- Admit independent mathematical certificates.

If direct multidimensional optimization is too expensive, retain the strongest sound intermediate method and document the remaining complexity barrier.

---

# PART XIII — INDEPENDENT FLEXIBLE SHARED-CAPACITY REFERENCE

## 71. Why this is essential

The current direct joint CP-SAT comparator principally covers dedicated observation execution and fixed information calendars.

The new start-transfer theorem is particularly interesting because it supports original shared-capacity observation delays.

Therefore, validation must not rely mainly on a comparator that removes the new theorem's most important physical difficulty.

Develop a genuinely independent flexible original physical reference.

## 72. Required reference semantics

Where supported, the reference should represent:

- Original mandatory observation start decisions.
- World-dependent observation durations.
- Observation outcomes.
- Actual completion times.
- Timing and survival information.
- Joint nonanticipative action choices.
- Original physical releases.
- Original precedence.
- Original renewable resource capacities.
- Original irreversible budget charges.
- Conditional mandatory obligations.
- Optional noninformative residual acquisitions.
- Actual observation-dependent guards.
- Artifact adoption where supported.
- Original dispatch-event contract.
- Evidence-ready and observable return objectives.

Start with a clearly restricted but meaningful contract if supporting every feature is impractical.

Explicitly reject unsupported features.

## 73. No circular information encoding

This is a major correctness risk.

If observation dates depend on physical start decisions, then world histories also depend on those decisions.

A reference must not allow a scheduler to create different observation launch dates using hidden world identity and then treat the resulting different completion dates as legitimate earlier information.

That would be circular clairvoyance.

The physical reference must establish that any first divergence in actions occurs only after an actual observable distinction.

For pairwise world constraints, verify that:

- Earlier shared-history launches are consistent.
- A difference in observed completion or survival can be used only when the underlying launch decisions were causally legal.
- Simultaneous events are processed as a batch.
- Outcome and timing differences are correctly observed.
- No difference in an optional action itself is treated as a new exogenous observation.
- Physical observations caused by already divergent illegal decisions do not justify those decisions retroactively.

Provide a formal encoding argument or an explicit operational reference that avoids this circularity.

## 74. Reference implementation options

Use one or more of:

### Reference A — Flexible exact-real SMT

Extend the existing exact-real physical comparator to support flexible mandatory observation scheduling and shared cumulative resources.

### Reference B — Independent physical event-policy search

Search over actual compatible histories, physical state, resource use, and causal actions.

### Reference C — Direct physical CP-SAT

Use only where the original information and scheduling contract can be represented faithfully and the time-grid or rational scaling is justified.

### Reference D — Exhaustive tiny operational reference

For very small instances, independently enumerate causal physical policies or legal start configurations.

The references may have different supported scopes.

Report those scopes separately.

Do not call agreement between two implementations of the proposed relaxation an independent original physical optimum.

## 75. Exact reference optimization

Distinguish:

```text
SAT:
    An original feasible policy exists at the tested deadline.

UNSAT:
    No original feasible policy exists at the tested deadline
    within the exact encoded contract.

OPTIMAL:
    Original optimum established by valid independent evidence.

CERTIFIED_BRACKET:
    Independently established lower and upper values.

FEASIBLE_INCUMBENT:
    A policy is known, but optimality is unresolved.

TIMEOUT:
    No new proof established within the limit.

UNKNOWN:
    Solver returned no established disposition.

UNSUPPORTED:
    Model outside the reference's declared contract.
```

A successful SAT query is not an optimality proof.

Repeated rational bracket search is not necessarily exact optimization.

To claim an original exact optimum, establish the minimizing value or a matching independently justified original lower and upper bound.

If using a lower bound from the proposed method to close an original interval, do not describe that same closure as wholly independent validation of the proposed lower bound.

Retain an independent optimum subset wherever possible.

## 76. Cumulative physical resource encoding

For nonpreemptive operations with original starts \(s_i\), completions \(s_i+p_i\), and demands \(a_{ir}\), independently enforce:

\[
\sum_{i:s_i\leq t<s_i+p_i}a_{ir}
\leq\kappa_r.
\]

Investigate exact finite verification at physical event boundaries.

Handle:

- Simultaneous starts.
- Simultaneous finishes.
- Finish-before-start resource release at equality.
- Non-unit demands.
- Multiple simultaneously required pools.
- Optional operation presence.
- World-dependent backbone processing times.
- Zero-demand operations where supported.

Do not validate cumulative capacity merely by counting active jobs when demands differ.

## 77. Independent physical replay

Every SAT model or reference incumbent must be independently replayed through the original physical semantics.

Record:

- Replay success.
- Actual observable histories.
- Physical launch times.
- Observation dates.
- Actual resource use.
- Paid identities.
- Budget charges.
- Objective value.
- Termination status.

A mathematically satisfying assignment that fails original replay requires diagnosis.

Do not silently exclude such assignments.

---

# PART XIV — STRONGER PARAMETER-SYMBOLIC VERIFICATION

## 78. Current symbolic limitation

Additional Phase 1 performed exact-real physical feasibility checking.

Its solver variables included real-valued execution starts and physical decisions.

However, processing durations, releases, separation dates, and deadline parameters were generally fixed numerical inputs.

This is not the same as proving the absence of counterexamples for arbitrary parameter assignments within a fixed structural family.

Phase 2 should add genuinely parameter-symbolic checks.

## 79. Parameter-symbolic model

For selected small fixed structures, make the following parameters symbolic where tractable:

- Positive processing durations.
- Original physical releases.
- Observation durations.
- Separation dates.
- Deadline values.
- Resource demands or small enumerated demand classes.
- Shared budget values.
- Physical start times.
- Execution presence indicators.

Preserve the actual refining information constraints.

For example, arbitrary symbolic pairwise separation values are not valid unless they represent a realizable progressive information structure.

Use fixed tree topology with symbolic ordered split dates where appropriate.

## 80. Symbolic research properties

Investigate counterexamples to:

### V1 — Original start transfer

A feasible original shared-capacity policy meets \(D\) but starts a forced residual identity later than the normalized greatest table permits.

### V2 — Forced paid-set necessity

An original feasible policy meets \(D\) while omitting a required forced identity.

### V3 — Earliest-window necessity

A proposed strengthened earliest bound excludes a physically feasible original launch.

### V4 — Compulsory overlap formula

A valid physical start within its necessary window has smaller interval occupation than the derived minimum.

### V5 — Energetic necessity

A physically feasible original policy contradicts a claimed compulsory resource overload.

### V6 — Scalar monotonicity

A valid larger deadline target fails the relaxation even though a smaller target satisfies it.

### V7 — Parametric candidate completeness

The exact reference finds a scalar transition omitted by the proposed finite candidate characterization.

### V8 — Expected conflict lift

A feasible original completion vector contradicts a certified expected-objective lower bound.

### V9 — Conflict-core reduction

A reduced world-subset conflict certificate is invalid when the removed deadlines are no longer imposed.

### V10 — Objective contract

The same accepted query receives inconsistent objective evaluation across optimization and verification.

## 81. Symbolic independence requirements

Do not encode the desired theorem as an assumption.

For example, when checking the original start-transfer theorem, the physical reference must not simply impose the transferred latest-start bound.

The independent model must represent original feasibility directly.

Use:

- Exact real arithmetic.
- Explicit Boolean execution indicators.
- Strict inequalities where required.
- Explicit physical information semantics.
- Independent cumulative-resource checks.

If symbolic multiplication makes a query nonlinear, disclose it.

Do not treat nonlinear `UNKNOWN` as a proof.

## 82. Symbolic verification reporting

For each query, record:

```text
Structure identity
Symbolic parameter domains
Fixed assumptions
Number of real variables
Number of Boolean variables
Reference encoding
Target property
Solver configuration
SAT / UNSAT / UNKNOWN / TIMEOUT
Counterexample where available
Independent physical replay
Mathematical interpretation
```

Report the number of genuinely distinct structures separately from solver invocation counts.

Bounded symbolic UNSAT results are useful evidence.

They are not general arbitrary-size theorem proofs.

---

# PART XV — CONFLICT-GUIDED CAUSAL POLICY REALIZATION

## 83. Research motivation

The existing policy portfolio constructs verified upper bounds but does not establish that greatest-table priority is consistently superior.

On comparable fresh cases, latest-table priority improves over protected scheduling in 29 of 181 cases and loses in 16.

It also has lower archived feasibility coverage than the protected baseline.

Therefore, do not invest the main effort in another collection of generic scheduling priorities.

Instead, investigate whether the new mathematical resource-conflict certificates can guide physical policy reconstruction.

## 84. Preserve the causal policy contract

Every online decision must depend only on:

- Actual physical time.
- Actual observations.
- Compatible world support.
- Completed physical operations.
- Running operations.
- Resource availability.
- Actual irreversible purchases.
- Current guard state.
- Physical readiness.
- Verified policy parameters selected before execution.
- Other legitimate observable state.

The policy decision function must not receive the hidden realized world.

A collection of per-world feasible schedules is not necessarily a causal policy.

Every resulting upper bound must pass joint original replay.

## 85. Conflict-guided reconstruction ideas

Investigate a small number of coherent mechanisms.

### Mechanism A — Deadline adjustment

If the current target is proved impossible, advance to the next justified scalar relaxation candidate or stronger feasible bracket.

### Mechanism B — Observation ordering

Use resource conflicts to prioritize mandatory observations whose actual completion may reduce forced speculative work.

Do not assume that ordering an observation earlier always improves the original finite-capacity objective.

### Mechanism C — Physical conflict-aware priorities

Use verified necessary windows and resource bottleneck information to choose among currently safe, eligible physical actions.

### Mechanism D — Tied realization repair

Explore alternative physically feasible realizations of the same acquisition and objective target where the canonical greatest table violates resource capacity.

### Mechanism E — Bounded conflict-guided branching

For small instances, branch over a limited set of causally admissible resource-conflict resolutions.

Retain independent physical replay and fixed computational budgets.

## 86. Distinguish static proof information from online observations

A precomputed conflict certificate may guide a policy.

It does not become an observation of the hidden realized world.

A target relaxation's forcing identities may refer to multiple possible worlds.

The policy may use their common structural implications but cannot choose a branch-specific dispatch before actual distinguishing information is available.

## 87. Upper-bound comparison

Compare against:

- Existing protected scheduler.
- Existing mandatory-first scheduler.
- Existing critical-duration scheduler.
- Existing latest-table scheduler.
- Existing information-priority scheduler.
- Existing Phase 1 policy portfolio.
- Previous capacity repair.
- Strong retained original policies.
- Conflict-guided realization.

Use matched computational budgets.

Report additional search time and candidate evaluations.

Do not compare an expensive portfolio against only one inexpensive baseline and attribute the entire improvement to the new conflict information.

## 88. Policy construction guarantee

Determine whether the proposed realization:

- Always completes under a precisely stated restricted contract.
- Completes under identifiable sufficient conditions.
- Provides only an empirical feasible-policy construction method.
- Can become blocked despite preserving irreversible budgets.

Do not claim general completion solely because no failures appear in the tested population.

Budget safety is not equivalent to eventual physical completion.

---

# PART XVI — ADDITIONAL THEORETICAL OPPORTUNITIES

## 89. Recognizable finite-capacity exactness classes

Investigate this only after the main fixed-query and parametric research is progressing.

A meaningful exactness theorem should provide more than:

> The relaxed solution is exact whenever it happens to pass original replay.

That observation is already available.

Potential structural subclasses include:

- Single renewable pool.
- Unit-slot operations.
- Common processing durations.
- Laminar or nested information-induced acquisition windows.
- Ordered release and latest-start intervals.
- Restricted precedence structures.
- Dedicated observation resources.
- Specific progressive information-tree shapes.
- Restricted compatibility between obligation unions and resource pools.
- Information-forced interval structures admitting an exact scheduling characterization.

For every proposed subclass:

1. State the exact assumptions.
2. Prove whether the energetic relaxation is sufficient.
3. Establish necessary or sufficient original scheduling structure.
4. Construct a counterexample outside the class.
5. Compare with known cumulative scheduling tractability results.
6. Independently verify representative cases.

Do not claim general energetic sufficiency.

## 90. Remaining relaxation gap

Investigate why complete energetic reasoning may fail to capture original infeasibility.

Potential sources include:

- Nonpreemptive packing.
- Resource fragmentation.
- Multiple resources requiring simultaneous availability.
- Precedence interactions.
- Shared observation timing.
- Nonanticipative synchronization.
- Guard and adoption eligibility.
- Strict local-event dispatch.
- Irreversible acquisition coupling.

Construct witnesses demonstrating which obstructions survive:

1. Ordinary energy bounds.
2. Complete mandatory energetic reasoning.
3. Forced-acquisition energetic reasoning.
4. Full transferred-window energetic reasoning.
5. Any additional proposed relaxation.

A rigorous negative characterization can be useful.

## 91. Stronger resource inequalities

If complete energetic separation is implemented and empirically weak, investigate a small number of established stronger resource mechanisms.

Examples:

- Edge-finding.
- Not-first/not-last reasoning.
- Disjunctive resource ordering.
- Valid cumulative start-window propagation.
- Compulsory simultaneous resource conflicts.
- Resource-specific precedence deductions.

The goal is not to invent an unrelated cumulative scheduling engine.

The goal is to determine whether the information-induced original windows can validly support stronger original resource deductions.

Use strong standard counterparts as baselines.

Do not claim novelty for existing deterministic scheduling propagation mechanisms.

## 92. Optional-information supporting theorem preservation

Reverify the existing:

- Unit-duration and unit-charge Test Cover reduction.
- Explicit two-stage strong NP-completeness.
- Terminal obligation-union characterization.
- Three-world higher-order conflict witness.
- Independent 80-case comparison.

Do not start a general adaptive optional-information solver.

If the new deadline conflict cores create a natural relationship with task-relevant information, document it as a potential future research opportunity.

Do not let it displace the principal capacity research.

---

# PART XVII — PRIOR-ART DIFFERENTIATION

## 93. Main originality question

The strongest potential contribution is now:

**Original physical start-window transfer from progressive information, followed by exact or stronger parametric cumulative-resource optimization of deadline-induced irreversible acquisitions.**

The following components are established techniques:

- Classical energetic reasoning.
- Compulsory-part propagation.
- Standard cumulative scheduling.
- Affine function envelopes.
- Piecewise-linear arrangements.
- Parametric linear optimization.
- Standard disjunctive lower bounds.
- Scenario trees.
- Relaxation-based certification.

Their use does not by itself establish originality.

The paper must identify what becomes newly derivable because of the PARSEC-VL information and acquisition structure.

## 94. Required literature comparison

Investigate actual primary formulations in:

### Energetic reasoning

Relevant work on complete interval characterization, efficient energetic checking, and cumulative resource propagation.

### Stochastic and contingent resource-constrained scheduling

Research on scenario-based resource constraints, nonanticipative scheduling, contingent tasks, and uncertainty-dependent resource profiles.

### Contingent temporal planning

Conditional temporal networks, dynamic consistency, conditional decisions, and timing-informative observations.

### Conditional task and resource scheduling

Jussi Rintanen's *Scheduling with Contingent Resources and Tasks*, ICAPS 2013, and relevant later work.

### Parametric scheduling

Work on changing release dates, deadlines, cumulative feasibility, piecewise-linear scheduling bounds, and parametric resource-constrained optimization.

### Information-constrained optimization

Decision-dependent information, costly information acquisition, nonanticipativity, and scenario-dependent physical decisions.

### Expected and robust scheduling bounds

Disjunctive scenario bounds, stochastic project scheduling, robust completion, and chance-constrained resource scheduling.

## 95. Precise originality questions

Determine whether prior work already establishes substantially equivalent results concerning:

1. Original operation-specific start-window transfer after relaxing observation contention.
2. Necessary physical speculative acquisitions derived from contingent deadlines.
3. Cumulative resource windows induced by progressive information.
4. Exact parametric energetic optimization as forced acquisitions disappear.
5. Exact finite scalar candidate characterization for information-dependent original windows.
6. Simultaneous irreversible budget and cumulative resource relaxation.
7. World-subset deadline conflict extraction from information-induced resource overloads.
8. Expected-objective lower bounds retaining those information conflicts.
9. Independently checkable original finite-capacity certificates based on this structure.

Do not infer global novelty from a limited literature search.

If a direct equivalent exists, identify it and narrow the claim.

## 96. Literature method cards

For every closest paper, record:

```text
Publication
Authors
Year
Venue
DOI or verified URL
Full-text access status

Relevant theorem, proposition, or page

Mathematical model
Information semantics
Physical operation-presence semantics
Renewable resource semantics
Irreversible resource semantics
Objective
Exact result
Complexity

Direct overlap
Material differences
Implication for our contribution
Remaining uncertainty
```

Classify each research result as:

```text
ESTABLISHED_PRIOR_ART

DIRECT_PRIOR_ART_EQUIVALENCE

KNOWN_SPECIALIZATION

USEFUL_METHODOLOGICAL_INTEGRATION

PLAUSIBLY_DIFFERENTIATED

SUBSTANTIALLY_DIFFERENTIATED

LITERATURE_UNRESOLVED
```

Do not automatically place the new parametric algorithm in the differentiated category merely because it works.

---

# PART XVIII — BENCHMARK DESIGN

## 97. General evaluation principle

The user requires sufficiently diverse and challenging benchmarks before scientific claims are made.

The benchmark program must separately validate:

- Mathematical soundness.
- Complete interval separation.
- Parametric exactness.
- Information-specific strength.
- Shared-resource reference correctness.
- Expected-objective improvements.
- Original policy quality.
- Historical applicability.
- External structural generalization.
- Computational scalability.

Do not use one large homogeneous population to claim all these results.

Distinct structural configurations, objective variants, parameter interventions, and repeated timings must be separately counted.

## 98. Population A — Existing regression

Reverify:

- All 28 retained analytical witnesses.
- All 120 retained tiny reference records.
- All 192 retained Phase 1 held-out rows where computationally feasible.
- All 80 optional-information records.
- All 36 retained exact-real numerical study structures.
- All 348 historical original bounds and available policies.
- All 48 retained PSPLIB overlays.
- The existing incorrect approximation counterexamples.
- The existing original shared-pool witness.

These are regression and retrospective populations.

They are not new Phase 2 confirmatory benchmarks.

## 99. Population B — Interval-separation adversarial study

Create approximately 60–100 genuinely distinct cumulative window configurations.

Include:

- Cases missed by endpoint-only interval enumeration.
- Exact rational nonendpoint overloads.
- Fixed start windows.
- Wide start windows.
- Tight compulsory parts.
- No compulsory part but positive energetic overload.
- Unit and non-unit demands.
- Resource fragmentation.
- Multiple resource pools.
- Feasible configurations.
- Provably infeasible configurations.
- Energetic-feasible but physically infeasible configurations.
- Degenerate affine arrangement boundaries.
- Rational equality cases.

Use the independent complete arrangement reference.

Where manageable, compare against direct exact cumulative scheduling.

Freeze the held-out portion before evaluating the optimized separator.

## 100. Population C — Parametric scalar exactness study

Create a fresh population of approximately 100–160 distinct small models.

Include:

- Common slopes.
- Heterogeneous positive rational slopes.
- Negative affine offsets.
- Multiple acquisition breakpoints.
- Forcing-incidence changes without paid-set removal.
- Latest-envelope switches.
- Energetic zero crossings not coinciding with acquisition-removal dates.
- Permanent indistinguishability.
- Shared mandatory prefixes.
- Empty obligation sets.
- Multiple renewable resources.
- Multiple budget coordinates.
- Binding budgets.
- Infeasible early scalar regions.
- Exact boundary feasibility.
- Weighted scalar objectives.

The principal purpose is to test the finite candidate characterization.

Each supported exact scalar comparison must use an independent complete reference.

Do not count a comparison of two algorithms using the same unverified candidate list as independent validation.

## 101. Population D — Independent shared-capacity physical references

Create approximately 120–160 distinct tiny original models where computationally tractable.

Prioritize:

- Two to four worlds.
- Flexible mandatory observation starts.
- Shared observation and residual resource pools.
- Different observation durations.
- Timing-only distinctions.
- Survival distinctions.
- Simultaneous observation outcomes.
- Dependent mandatory observations.
- Unit and non-unit demands.
- Multiple interacting resources.
- Tight irreversible caps.
- Overlapping mandatory obligations.
- Private incompatible branches.
- Guard-safe omission cases.
- Strict local-event boundary cases.

At least a substantial portion should genuinely require flexible observation scheduling.

Do not populate this study mainly with dedicated-backbone instances already supported by the old CP-SAT comparator.

Report exact physical optima, exact deadline queries, brackets, limits, and unsupported cases separately.

## 102. Population E — Separate development workload

Create approximately 40–60 development instances.

Use this population to investigate:

- Complete separator implementation.
- Parametric candidate construction.
- Expected conflict-core extraction.
- Window tightening.
- Conflict-guided policy priorities.
- Computational resource limits.
- Exact-reference scope.
- Candidate algorithm selection.

Allow genuine trial and error.

Retain unsuccessful attempts.

Freeze the final method before principal confirmatory evaluation.

## 103. Population F — Fresh frozen interaction workload

Create approximately 180–240 fresh base models if computationally tractable.

Use a prospective balanced or fractional-factorial design.

Cover at least:

1. Independent operation workloads.
2. Long precedence chains.
3. Fork-join graphs.
4. Shared mandatory prefixes.
5. Deep progressive histories.
6. Wide information splits.
7. Permanent terminal blocks.
8. Dense overlapping obligations.
9. Sparse conflicting obligations.
10. Resource bottleneck workloads.
11. Multiple interacting resource pools.
12. Delayed mandatory observation under contention.
13. Information-forced compulsory acquisitions.
14. Resource conflicts involving several possible worlds.
15. Cases with multiple energetic interval violations.
16. Cases where latest-start transfer is strictly stronger than coarse windows.

Vary:

```text
World count:
    2, 4, 8, 16

Physical identities:
    6, 10, 16, 24 and larger selected cases

Renewable capacity:
    1, 2, 4, and loose controls

Resource demands:
    Unit-slot and non-unit

Observation structure:
    Fixed, dedicated, shared, dependent, timing-informative

Information availability:
    Early, intermediate, late

Obligation overlap:
    Low, medium, high

Irreversible budgets:
    Loose, moderately binding, strongly binding

Objective:
    Common robust, affine robust, weighted robust,
    expected and expected-plus-expenditure where supported
```

Do not generate a huge full Cartesian product merely to increase row counts.

The benchmark should contain genuinely difficult information-capacity interactions.

## 104. Separate constructed witnesses from broader cases

The previous phase had 16 strong improvements from an explicitly constructed interaction family.

This is useful but must not dominate the generalization conclusion.

For every new study, report:

- Deliberately designed theorem witnesses.
- Structured stress families.
- Independently sampled broader families.
- External derived structures.
- Overall combined results.
- Results excluding deliberately constructed witness families.

Do not present improvement frequency on designed witnesses as prevalence in general scheduling workloads.

## 105. Population G — Historical original evaluation

Evaluate all 348 archived original instances.

Preserve every prior strongest valid lower and upper endpoint.

Compare the new method against:

- Original Phase 2 normalized bound.
- Additional Phase 1 combined bound.
- Additional Phase 1 information-capacity bound.
- Strongest retained earlier lower bound.
- Strongest retained earlier verified upper bound.
- Previously known exact value.
- Correct original objective and event semantics.

Focus on:

- Strictly improved lower bounds.
- Strictly improved upper bounds.
- Newly narrowed intervals.
- New matching original-policy certificates.
- Newly resolved previously unknown optima.
- Recovery of previously missing optimum-attaining policies.
- Correct provenance accounting.

The scientific question is improvement against the strongest prior evidence.

## 106. Larger historical cohort

The previous strongest interval comparison found 35 exact intervals among the 60 larger instances, leaving 25 nonzero intervals.

Reconcile these identities using the actual evidence schema before evaluating them.

Prioritize the remaining unresolved cases for:

- Complete energetic separation.
- Full transferred-window reasoning.
- Stronger expected-objective conflict bounds.
- Conflict-guided policy repair.
- Bounded independent original references.

The objective is not to guarantee favorable results.

Report whether the new scientific mechanism itself improves these cases, or whether gains come only from generic capacity floors or stronger conventional search.

## 107. Population H — External PSPLIB evaluation

Preserve:

- All 48 prior official deterministic J30 records.
- All 48 previous contingent overlays.
- Their existing zero strict information-capacity improvement result.

If official inputs remain locally available, verify their source bytes and existing reference values.

Do not unnecessarily redownload them.

If further external inputs require authorization, prepare the acquisition command and continue offline work.

## 108. New shared-resource external overlays

Create approximately 48–72 new prospectively frozen PSPLIB-derived contingent overlays where practical.

The purpose is to test genuine information-capacity interactions on externally sourced precedence and renewable-resource structure.

Investigate overlay families such as:

- Mandatory observation sharing an original bottleneck pool.
- Conditional residual obligations competing with original mandatory work.
- Multiple progressive observation stages.
- Alternative branch obligations with meaningful resource demands.
- High and low obligation overlap.
- Tight and loose irreversible budgets.
- Early and late observation completion.
- Unit and non-unit original resource demands.

Preserve original graph structure and capacities wherever possible.

Clearly specify every modification.

These remain constructed contingent overlays, not official PSPLIB contingent benchmarks.

## 109. Preserve external comparison validity

For original deterministic PSPLIB comparisons, preserve:

- Original activity durations.
- Original precedence.
- Original renewable capacities.
- Original resource demands.
- All four resource pools where applicable.
- Dummy source and sink semantics.

Only compare with published original values for the unmodified deterministic problem.

For contingent overlays, use matched new references or certified intervals.

Do not compare overlay objectives directly with original published deterministic optimum values as though they represent the same problem.

## 110. Population I — Parameter-symbolic structures

Target approximately 20–40 genuinely distinct small structural configurations.

Include:

- Two- and three-world progressive trees.
- Rational symbolic split dates.
- Dependent mandatory observation.
- Shared-capacity observation timing.
- Conditional private acquisitions.
- Overlapping obligations.
- Permanent terminal blocks.
- Non-unit resource demands.
- Symbolic equality boundaries.
- Guard and release conditions where supported.

Each structure may produce several symbolic property queries.

Report the structure count and solver invocation count separately.

## 111. Population J — Scaling

Construct approximately 24–36 representative scaling layouts, with repetitions where practical.

Suggested dimensions:

```text
World count:
    4, 8, 16, 32, 64, 128

Physical identities:
    10, 20, 40, 80, 128

Renewable resources:
    1, 2, 4

Budget dimensions:
    1, 2, 4

Information topology:
    Balanced, deep, wide, terminal blocks

Mandatory incidence:
    Sparse and dense

Resource contention:
    Loose, moderate, severe
```

Not every combination needs execution.

Use appropriately bounded exact references.

Separate:

- Fixed-query separator scalability.
- Complete parametric relaxation scalability.
- Expected-conflict scalability.
- Original replay scalability.
- Certificate verification scalability.

Do not claim exact original optimization at scales where only a lower-bound relaxation was evaluated.

---

# PART XIX — REQUIRED BASELINES AND ABLATIONS

## 112. Principal lower-bound hierarchy

Every central comparison should distinguish:

| Method | Scientific purpose |
|---|---|
| M0 | Original capacity-free normal form |
| M1 | Standard mandatory workload and critical-path bounds |
| M2 | Perfect-information cumulative scheduling bound |
| M3 | Strongest simple maximum of valid independent bounds |
| M4 | Additional Phase 1 combined acquisition-capacity relaxation |
| M5 | Additional Phase 1 information-induced resource bound |
| M6 | Complete energetic reasoning on ordinary mandatory windows |
| M7 | Complete energetic reasoning on coarse forced acquisition windows |
| M8 | Complete energetic reasoning on full transferred original windows |
| M9 | Exact parametric information-capacity relaxation |
| M10 | Stronger expected deadline-conflict relaxation |
| M11 | Strongest retained historical bound |
| M12 | Independent original exact optimum where available |

Not every method applies to every objective.

Record unsupported or noncomparable arms explicitly.

M6 is particularly important.

Without it, improvements from established complete energetic reasoning could be incorrectly attributed to the new information-induced structure.

## 113. Fixed-query ablation

For each selected deadline query, compare:

```text
A:
Mandatory identities + ordinary windows.

B:
Mandatory identities + complete energetic separation.

C:
Forced acquisition identities + coarse windows
+ complete energetic separation.

D:
Forced acquisition identities + full transferred windows
+ complete energetic separation.

E:
D with additional independently justified
earliest-window strengthening.
```

Measure what each added component contributes.

A stronger complete separator is different from a stronger information-derived window construction.

## 114. Parametric ablation

Compare:

- Previous scalar frontier.
- Complete separator queried at previous scalar candidates.
- Additional forcing-regime candidates.
- Additional latest-envelope transitions.
- Exact energetic zero crossings.
- Full exact parametric relaxation.

Determine which candidate categories are actually required.

Retain examples in which omission of a particular category produces an incorrect exactness claim.

## 115. Expected-objective ablation

Compare:

- Original normalized expected bound.
- Combined capacity floors.
- Common robust-to-expected lift.
- Subset-specific conflict lift.
- Multiple-conflict bound.
- Direct expected deadline relaxation.

Report:

- Strict improvement frequency.
- Bound magnitudes.
- Computational cost.
- Historical relevance.
- Original-optimum gap.
- Conflict-set sizes.
- Redundancy among conflicts.

## 116. Policy ablation

Compare conflict-guided realization against the same policy without the new conflict information.

Match:

- Initial target.
- Number of policy candidates.
- Search effort.
- Timeout.
- Original objective.
- Independent replay.
- Available observation information.

This is necessary to determine whether the new structural conflict information actually improves policy construction.

---

# PART XX — EXPERIMENTAL MEASUREMENTS

## 117. Principal scientific metrics

Report:

- Number of valid fixed-query energetic certificates.
- Number of violations missed by the old separator.
- Number of false positive violations.
- Number of complete-separator reference agreements.
- Number of scalar candidate disagreements.
- Number of exact parametric relaxation agreements.
- Strict improvement over complete ordinary energetic reasoning.
- Strict improvement over coarse forced-acquisition windows.
- Strict improvement over Additional Phase 1.
- Strict improvement over strongest retained historical bounds.
- Expected-objective lower-bound improvement.
- Original feasible-policy coverage.
- Original exactness certificates.
- Newly resolved original optima.
- Known-optimum violations.
- Original physical replay failures.
- Certificate corruption rejection.
- Independent reference limits.
- Computational overhead.
- Exact rational proof size.

## 118. Bound strength metrics

For positive objective values, where meaningful, report relative improvement.

Always also report absolute improvement.

For a valid original interval:

\[
L\leq OPT\leq U,
\]

report:

\[
g_{\mathrm{abs}}=U-L.
\]

For \(L>0\), optionally:

\[
g_{\mathrm{rel}}=
\frac{U-L}{L}.
\]

For negative or zero objective values, avoid inappropriate multiplicative interpretations.

For mixed objective populations, report per-objective statistics.

Do not combine fundamentally different objective units into a universal percentage.

## 119. Required historical comparison

Produce paired per-instance comparisons against:

1. The weak original normalized baseline.
2. The strongest Additional Phase 1 bound.
3. The strongest retained historical interval.

These comparisons answer different scientific questions.

Do not report only the one with the largest improvement.

For every newly resolved original optimum, identify the exact contribution:

- Stronger ordinary capacity floor.
- Stronger complete energetic reasoning.
- Additional information-forced acquisitions.
- Full transferred latest-start windows.
- Exact parametric optimization.
- Expected deadline-conflict reasoning.
- Improved causal upper policy.
- Stronger generic reference.
- Recovery of earlier missing evidence.

## 120. Distribution reporting

For each population report:

- Attempted.
- Supported.
- Completed.
- Exact.
- Bracketed.
- Infeasible.
- Unsupported.
- Time-limited.
- Unknown.
- Valid finite interval coverage.
- Mean.
- Median.
- Interquartile range.
- Upper quantiles.
- Maximum.
- Wins, ties, and losses.

Report paired comparisons on the same instance IDs.

Distinguish distinct structural models from repeated trials.

Where appropriate, use paired uncertainty intervals and effect sizes.

Do not discard unfavorable families.

## 121. Computational performance

Measure separately:

- Physical model preparation.
- Normalization.
- Information-tree construction.
- Greatest-window construction.
- Ordinary energetic separation.
- Full information-window separation.
- Parametric regime construction.
- Interval candidate construction.
- Exact scalar optimization.
- Expected-conflict optimization.
- Policy generation.
- Original physical replay.
- Independent certificate verification.
- Total verified elapsed time.
- Peak tracked memory or process memory, with measurement definition.

Do not report a narrow internal component improvement as an end-to-end scheduling improvement.

## 122. Strongest scientific test

The new information-capacity contribution should be assessed against:

\[
L_{\mathrm{full\ transfer}}
>
L_{\mathrm{complete\ ordinary\ energy}}
\]

and, separately:

\[
L_{\mathrm{full\ transfer}}
>
L_{\mathrm{coarse\ forced\ windows}}.
\]

The first demonstrates information-specific strength beyond established complete mandatory energetic reasoning.

The second demonstrates the value of the start-transfer theorem beyond merely counting forced acquisitions.

Seek diverse nontrivial examples.

If these inequalities are rarely strict, report the negative result and investigate why.

Do not manufacture favorable benchmark families after seeing the frozen results.

---

# PART XXI — REQUIRED TRIAL-AND-ERROR RESEARCH PROCESS

## 123. Mathematical development procedure

For each principal theorem:

1. Write the candidate theorem precisely.
2. Specify every assumption.
3. Develop a proof.
4. Search for simple analytical counterexamples.
5. Implement the smallest independent exact reference.
6. Compare against physical references.
7. Investigate discrepancies.
8. Correct the theorem or implementation.
9. Repeat on the development set.
10. Freeze the final supported contract.
11. Evaluate the confirmatory population.
12. Record the final scientific status.

Do not stop at the first plausible proof sketch.

## 124. Failure handling

When an attempted theorem or method fails, classify the cause as:

```text
MATHEMATICAL_COUNTEREXAMPLE

MISSING_ASSUMPTION

INCORRECT_REFERENCE

IMPLEMENTATION_DEFECT

NUMERICAL_OR_SERIALIZATION_DEFECT

UNSUPPORTED_PHYSICAL_CONTRACT

COMPUTATIONAL_LIMIT

NEGATIVE_EMPIRICAL_RESULT
```

For a principal mathematical opportunity, attempt meaningful repairs where justified.

Examples:

- Restrict heterogeneous slopes to a common-slope theorem.
- Restrict a general resource argument to one pool.
- Replace full expected optimization with a subset-specific conflict hierarchy.
- Replace an unproven exactness claim with a valid necessary condition.
- Separate finite scalar infimum from attainment.
- Narrow a physical information contract that the reference cannot faithfully encode.

Preserve the initial failed claim and its counterexample.

Do not silently replace it.

## 125. Development log

Record:

```text
Attempt identity
Scientific objective
Initial conjecture
Assumptions
Proof or algorithm
Reference method
Development population
Observed outcome
Counterexample
Root-cause analysis
Repair
Revalidation
Final mathematical status
Scientific implication
```

The report should show what was learned, not merely describe the successful final implementation.

---

# PART XXII — INDEPENDENT AUDIT REQUIREMENTS

## 126. Strengthen the previous audit architecture

The previous audit passed 3,501 checks but did not detect:

- The invalid expected-objective affine-coefficient lower bound.
- The mismatch between known optimum status and stored endpoint equality.
- The incomplete classical endpoint-only interval separator.

Therefore, improve the independent audit rather than simply increase its check count.

The audit should independently verify the actual mathematical property being claimed.

## 127. Required audit components

Include:

### Audit A — Objective consistency

Check every accepted query across the optimizer, bound generator, certificate verifier, and physical objective evaluator.

### Audit B — Historical provenance

Independently verify exact-value evidence, lower endpoints, original upper replay, and exact interval status.

### Audit C — Fixed-query energetic separation

Compare complete separator results against an independently coded exact reference.

### Audit D — Parametric scalar exactness

Verify region coverage, candidate completeness, and exact scalar boundary claims.

### Audit E — Expected conflict bounds

Independently validate the logical disjunctions and resulting numerical lower bounds.

### Audit F — Original physical reference

Verify SAT and feasible comparator policies through independent physical replay.

### Audit G — Unsupported contracts

Ensure that invalid scope extensions cannot receive exact or verified dispositions.

### Audit H — Adversarial semantic corruption

Exercise mathematically meaningful corruptions even when checksums are updated.

## 128. Required correctness gate

The principal correctness gate is:

```text
Zero unexplained original lower-bound violations.

Zero falsely accepted infeasible original policies.

Zero false energetic infeasibility certificates.

Zero false scalar-relaxation optimality certificates.

Zero accepted incompatible objective contracts.

Zero unsupported original optimality claims.

Zero unexplained historical provenance inconsistencies.
```

If any unresolved discrepancy remains, quarantine the affected method.

Do not promote it as an established principal scientific result.

---

# PART XXIII — IMPLEMENTATION ORGANIZATION

## 129. Integrate into existing research modules

Possible conceptual components include:

```text
complete_energy_separator

parametric_information_capacity

original_window_propagation

deadline_conflict_cores

expected_capacity_relaxation

flexible_original_reference

conflict_guided_realization

capacity_certificate_v2

historical_evidence_reconciliation

parameter_symbolic_verification
```

These are conceptual names.

Use existing module conventions.

Avoid duplicating:

- Physical model schemas.
- Information-tree construction.
- Normal-form preparation.
- Resource ledgers.
- Budget accounting.
- Original-policy replay.
- Objective evaluation.
- Rational arithmetic.
- Certificate fingerprint logic.
- Benchmark execution infrastructure.

The research modules should be usable separately from the benchmark runner.

## 130. CLI requirements

Provide actual runnable research commands.

For example:

```bash
.venv/bin/python scripts/parsec.py research capacity --help
```

Extend the existing capacity command group where appropriate.

Potential commands:

```text
repair-audit

historical-reconcile

energy-separator

energy-reference

window-ablation

parametric

parametric-reference

expected-conflicts

expected-relaxation

flexible-original-reference

parameter-symbolic

conflict-realization

development

freeze

heldout

historical

external

scaling

certificate-verify

audit

report
```

The exact names should follow the repository.

Do not merely document unimplemented commands.

## 131. Versioned launcher

Provide a versioned launcher, for example:

```bash
bash scripts/run_icaps_capacity_phase2.sh smoke --out "$OUT"

bash scripts/run_icaps_capacity_phase2.sh development --out "$OUT"

bash scripts/run_icaps_capacity_phase2.sh full --out "$OUT"

bash scripts/run_icaps_capacity_phase2.sh verify --out "$OUT"
```

These are suggested interfaces.

The final report must contain the exact commands actually implemented and executed.

## 132. Resume protection

Every experiment record should bind:

- Source identity.
- Model identity.
- Objective identity.
- Manifest identity.
- Method configuration.
- Comparator configuration.
- Seed.
- Computational limits.
- Result status.
- Mathematical scope.
- Certificate identity where applicable.

Resume only compatible runs.

If the source or frozen protocol changes materially, create a new versioned run.

Do not silently merge outputs produced by different scientific methods.

---

# PART XXIV — PRIORITY AND EXECUTION ORDER

## 133. P0 — Mandatory tasks

Complete these first:

1. Starting-state audit.
2. Expected-objective correctness repair.
3. Historical evidence accounting repair.
4. Reconciliation of the 95 previously mismatching records.
5. Reproduction of the five-job missed-interval witness.
6. Complete fixed-query energetic reference.
7. Independent separator verification.
8. Complete energetic reasoning on ordinary mandatory windows.
9. Complete energetic reasoning on full transferred windows.
10. Window hierarchy and dominance proof.
11. Common-slope parametric theorem investigation.
12. Exact scalar reference implementation.
13. Correct scalar breakpoint and equality semantics.
14. Stronger expected deadline-conflict investigation.
15. Independent flexible shared-capacity physical reference.
16. Historical and fresh confirmatory comparison.
17. Independent mathematical audit.
18. Comprehensive scientific report.

Do not intentionally postpone these core tasks to the next phase.

## 134. P1 — High-value tasks

Attempt as much as reasonably possible:

19. Heterogeneous affine parametric theorem.
20. Weighted scalar and lexicographic relaxation.
21. Full scalar necessary budget-capacity frontier.
22. Expected conflict-core extraction.
23. Multiple-conflict expected optimization.
24. Direct small-world deadline-space relaxation.
25. Conflict-guided original realization.
26. Parameter-symbolic theorem falsification.
27. New shared-resource PSPLIB overlays.
28. Matched scale and certificate performance.
29. Primary-source originality differentiation.
30. Stronger valid original earliest-window propagation.

## 135. P2 — Conditional scientific opportunities

Only after the principal work is progressing:

31. Recognizable finite-capacity exactness subclass.
32. Stronger cumulative resource propagation.
33. Restricted complete original feasibility characterization.
34. Tight characterization of residual relaxation gaps.
35. More efficient parametric algorithm using information-tree compression.
36. Additional mathematically justified expected-objective strengthening.

Do not start a broad new research architecture.

## 136. Internal milestones

### Milestone A — Correctness foundation

Repair the existing defects, freeze source identities, and establish reliable independent audit contracts.

### Milestone B — Complete fixed-query reasoning

Implement complete energetic separation and full transferred-window exploitation.

### Milestone C — Mathematical parametric development

Establish the strongest supported exact scalar relaxation and its independent reference.

### Milestone D — Expected objectives and physical references

Investigate world-specific conflict bounds and flexible original shared-resource optimization.

### Milestone E — Confirmatory evaluation

Freeze the justified methods and evaluate fresh, historical, and external populations.

### Milestone F — Scientific delivery

Complete proofs, counterexamples, independent audits, evidence packaging, figures, tables, and the Phase 3 handoff.

---

# PART XXV — SCIENTIFIC ACCEPTANCE GATES

## 137. Gate A — Existing correctness repairs

Pass only if:

- The 53-versus-3 false lower bound is rejected.
- Objective fields are consistently validated.
- Historical known-value and replayed-policy statuses are separated.
- All 348 historical classifications are independently reconciled.
- Rehashed status and objective corruptions are rejected.

## 138. Gate B — Complete energetic separation

Pass only if:

- The five-job missed-interval witness is detected.
- The finite interval characterization is proved or accurately attributed to verified prior work.
- The implemented complete separator agrees with an independent exact reference.
- Rational equality and degeneracy cases are handled.
- Claims distinguish energetic completeness from original resource feasibility.

## 139. Gate C — Information-induced window strength

Evaluate:

- Validity of forced acquisition windows.
- Validity of original earliest and latest bounds.
- Dominance over coarse windows where theoretically justified.
- Strict improvement over complete ordinary mandatory energetic reasoning.
- Strict improvement outside constructed witness families.
- Computational overhead.
- Remaining counterexamples.

A mathematically valid but empirically weak result must be classified accordingly.

## 140. Gate D — Exact parametric relaxation

Pass within a declared scope only if:

- The scalar regime characterization is complete.
- All relevant forcing changes are accounted for.
- Latest-window transitions are handled.
- Energetic crossing candidates are justified.
- Equality boundaries are correct.
- Independent exact references agree.
- Claimed relaxation optima have valid global proofs.
- Original lower-bound validity is established.

If only common slopes are completed, report that precise scope.

Do not claim heterogeneous affine exactness by extrapolation.

## 141. Gate E — Expected-objective strengthening

Evaluate:

- Validity of deadline conflicts.
- Validity of conflict-core reduction.
- Correct handling of multiple conflicts.
- No double-counted delay.
- Correct expenditure integration.
- Improvement over the existing robust-to-expected lift.
- Actual historical applicability.
- Complexity and unsupported scope.

A useful restricted expected bound may pass without solving the full general expected scheduling problem.

## 142. Gate F — Independent original physical references

Evaluate:

- Flexible observation support.
- Shared-resource execution.
- Nonanticipativity.
- Survival and timing information.
- Original resource capacity.
- Original irreversible budgets.
- Physical replay.
- Exact optimization versus brackets.
- Independent reference coverage.
- Unsupported semantic features.

Do not pass this gate merely by expanding the old dedicated-backbone reference population.

## 143. Gate G — Experimental and historical contribution

Evaluate:

- Diverse fresh frozen structures.
- Distinct model counts.
- Nontrivial information-capacity interaction.
- Strong baseline comparisons.
- Historical interval improvements.
- Previously unresolved optima.
- External overlay results.
- Results excluding deliberately constructed witness families.
- Computation cost.
- Negative findings.

The user expects meaningful evidence before scientific claims are made.

Do not require every hypothesis to have a favorable result.

## 144. Gate H — Scientific originality

Classify:

- Established energetic and parametric machinery.
- Known scheduling specializations.
- Useful methodological integration.
- Plausibly differentiated information-capacity theorem.
- Confirmed prior-art overlap.
- Unresolved originality questions.

Implementation success does not establish definitive originality.

Human proof and originality review may remain pending.

## 145. Gate I — Reproducibility and technical completion

Evaluate:

- Targeted tests.
- Full retained regression.
- Branch-wide checks.
- Independent scientific audit.
- Certificate corruption tests.
- Prior evidence preservation.
- Clean extraction.
- Regeneration of tables and figures.
- Actual reproduction commands.
- Complete source and evidence packages.

---

# PART XXVI — RESEARCH FIGURES AND TABLES

## 146. Required figures

Generate publication-quality vector figures and corresponding previews where useful.

Produce figures based on actual raw results for:

1. The five-job missed energetic interval witness.
2. Shared observation-resource conflict with lower bound 2 and optimum 4.
3. Coarse versus full transferred original start windows.
4. Complete energetic separation improvement.
5. Parametric forcing-incidence and latest-window changes.
6. Energetic overload as a function of scalar deadline.
7. Exact parametric lower-bound frontier.
8. Ordinary versus information-forced energetic reasoning.
9. Expected deadline-conflict regions.
10. World-subset expected lower-bound improvement.
11. Historical lower-bound and upper-bound improvement.
12. Larger historical certified gap distribution.
13. Original policy certificate coverage versus known-value coverage.
14. External old and new overlay comparison.
15. Exact-reference agreement and limitations.
16. Verified computational scaling.
17. Negative or remaining relaxation-gap witnesses.

Do not generate figures from manually invented or manually adjusted values.

## 147. Required tables

Produce:

- Model assumptions and scope.
- Theorem register.
- Existing correctness defects and repairs.
- Historical evidence reconciliation.
- Complete separator comparison.
- Interval completeness validation.
- Information-window ablation.
- Parametric scalar exactness.
- Common versus heterogeneous affine results.
- Weighted-objective relaxation results.
- Expected-conflict hierarchy.
- Flexible shared-capacity reference dispositions.
- Original historical interval improvements.
- New optimality certificates and provenance.
- External deterministic and contingent overlay results.
- Symbolic verification.
- Computational complexity.
- Runtime and certificate overhead.
- Negative scientific results.
- Literature comparison.
- Requirements acceptance.
- Reproduction status.

Provide machine-readable CSV or JSON together with readable Markdown and suitable LaTeX tables.

---

# PART XXVII — RESEARCH DELIVERABLES

## 148. Suggested documentation structure

Create a new additive research directory, for example:

```text
docs/icaps2027/capacity_phase2/
    THEORY.md
    ASSUMPTION_LEDGER.md
    THEOREM_REGISTER.md

    OBJECTIVE_CONTRACT_REPAIR.md
    HISTORICAL_EVIDENCE_RECONCILIATION.md

    COMPLETE_ENERGETIC_SEPARATOR.md
    INTERVAL_COMPLETENESS_PROOF.md
    ORIGINAL_WINDOW_STRENGTHENING.md

    PARAMETRIC_INFORMATION_CAPACITY.md
    PARAMETRIC_CANDIDATE_PROOF.md
    PARAMETRIC_COMPLEXITY.md

    EXPECTED_DEADLINE_CONFLICTS.md
    EXPECTED_RELAXATION_PROOF.md

    FLEXIBLE_ORIGINAL_REFERENCE.md
    CONFLICT_GUIDED_REALIZATION.md

    PARAMETER_SYMBOLIC_VERIFICATION.md
    CERTIFICATE_SOUNDNESS.md
    LITERATURE_MATRIX.md

    DEVELOPMENT_LOG.md
    BENCHMARK_PROTOCOL.md
    RESEARCH_ANSWERS.md
    REQUIREMENTS_ACCEPTANCE.md
    REPRODUCIBILITY.md
    PHASE3_HANDOFF.md
```

Use a simpler organization if appropriate.

Do not omit the scientific contents.

Create a principal report such as:

```text
docs/ICAPS2027_CAPACITY_PHASE2_RESEARCH_REPORT.md
```

## 149. Versioned output directory

Use a new versioned run, for example:

```text
outputs/parsec_vl/icaps2027-capacity/
    additional-phase2-<run-id>/
```

Retain:

```text
starting-state.json
environment.json
preregistration.json
manifest.json
source-identity.json

theorem-register.json
CLAIMS.json
NUMBERS_FREEZE.json
REQUIREMENTS_ACCEPTANCE.json

raw/
checkpoints/
logs/
tables/
figures/
audits/
counterexamples/
certificates/

REPORT.md
VERIFICATION.md
REPRODUCIBILITY.md
PHASE3_HANDOFF.md

delivery/
```

## 150. Scientific claim manifest

Every important claim must bind:

```text
Claim identity
Exact claim statement
Mathematical or empirical status
Applicable assumptions
Supported objective
Supported information contract
Supported resource contract
Proof reference
Independent comparator
Benchmark population
Distinct structure count
Comparison count
Effect size
Computational cost
Counterexamples
Limitations
Raw evidence location
Verification status
Publication disposition
```

Evidence categories must distinguish:

```text
THEOREM

ANALYTICAL_WITNESS

EXACT_RELAXATION_REFERENCE

EXACT_ORIGINAL_REFERENCE

BOUNDED_ORIGINAL_REFERENCE

SYMBOLIC_BOUNDED_VERIFICATION

SYNTHETIC

ARCHIVED_BENCHMARK

EXTERNAL_ORIGINAL_BENCHMARK

EXTERNAL_DERIVED_BENCHMARK

TRACE_GROUNDED

REAL_PHYSICAL_EXECUTION
```

Do not mislabel a necessary relaxation optimum as an original optimum.

## 151. New audit evidence package

Include the independent findings reproduced during this phase:

- Expected-objective 53-versus-3 counterexample.
- Historical 95-record endpoint mismatch.
- Reconciled identities and dispositions.
- Five-job rational nonendpoint energetic violation.
- Full fixed-query separator comparisons.
- Exact parametric candidate checks.
- Flexible original physical reference checks.
- Expected conflict verification.
- Any new theorem counterexamples.
- Semantic corruption tests.
- Exact source identity.

This package should allow the next planner and reviewer to reproduce the most important new findings without relying exclusively on the main report.

## 152. Delivery archives

Provide:

- Source archive.
- Research evidence archive.
- Standalone benchmark suite.
- Anonymous review evidence archive.
- SHA-256 checksums.
- Environment manifest.
- Independent audit.
- Reproduction instructions.
- Advisor demonstration.

Verify all delivered archives through clean extraction.

Remove unnecessary identifying metadata, account information, and credentials from the anonymous package.

---

# PART XXVIII — RESOURCE AND REPOSITORY CONSTRAINTS

## 153. CPU-first research

This phase is CPU-first.

No additional GPU experiments, paid router calls, external model experiments, or live tool-execution campaigns are automatically authorized.

The previous project allocations remain historical context:

```text
GPU 0:
Do not use without explicit current authorization.

GPU 1:
Do not interfere with other users' workloads.

GPU 2:
Qwen allocation only when separately authorized.

GPU 3:
OCR, SAM3, depth allocation only when separately authorized.
```

Do not restart unrelated services.

Do not use stale environment configuration that targets GPUs 0 or 1.

## 154. External access

The previous Serper limit of 1,500 calls was a historical shared authorization, not a new allowance.

No new reverse image search, paid service, public tunnel, or large dataset download is authorized.

Use retained datasets and available academic sources.

If a necessary dependency requires installation, follow the existing environment authorization constraints.

If an official benchmark input is unavailable:

- Record the blocker.
- Prepare a reproducible parser or acquisition command.
- Complete other offline research.
- Do not fabricate external evidence.

## 155. Computational limits

Use bounded CPU worker pools and explicit limits.

Monitor:

- CPU resources.
- Memory.
- Disk space.
- Intermediate result size.
- Checkpoint size.
- Exact reference time.
- Proof and certificate size.

The project previously encountered filesystem capacity issues.

Do not delete unrelated files to free space.

Prioritize meaningful exact references over large numbers of expensive unresolved searches.

Retain time-limit and unsupported outcomes.

## 156. Repository preservation

Do not:

- Commit or push.
- Reset unrelated changes.
- Abort the staged merge.
- Overwrite previous scientific evidence.
- Modify production runtime unnecessarily.
- Delete earlier counterexamples.
- Rewrite frozen historical results without explicit correction records.

Use new versioned research artifacts.

---

# PART XXIX — REGRESSION AND REPRODUCTION

## 157. Required targeted tests

Cover:

- Expected-objective validation.
- Mean objective aliases.
- Affine objective validation.
- Query binding.
- Historical exactness and provenance.
- Actual interval endpoint equality.
- Original policy replay.
- Forced acquisition necessity.
- Original start transfer.
- Backbone window validity.
- Earliest-window propagation.
- Compulsory overlap arithmetic.
- Nonendpoint energetic violations.
- Complete separator correctness.
- Rational arrangement vertices.
- Degenerate interval boundaries.
- Common-slope scalar regimes.
- Heterogeneous affine regimes.
- Forcing-incidence changes.
- Acquisition removal equality.
- Latest-envelope transitions.
- Energetic zero crossings.
- Scalar relaxation monotonicity.
- Exact scalar candidate completeness.
- Weighted objectives.
- Lexicographic objectives.
- Expected deadline conflicts.
- Multiple-conflict double-count prevention.
- Flexible observation nonanticipativity.
- Shared resource cumulative capacity.
- Exact-real reference validity.
- Conflict-guided policy realization.
- Certificate corruption.
- Unsupported semantic boundaries.
- Previous optional-information reductions.

## 158. Preserve previous verification

Re-run relevant inherited mathematical suites.

Where feasible, run:

- Full retained regression.
- Full branch-wide verifier.
- Historical exactness verification.
- Previous certificate regressions.
- Previous archive manifest checks.
- Existing optional-information references.
- Existing exact normal-form and tree comparisons.

Report exact counts, failures, skips, warnings, and environment blockers.

Do not assume the previous reported test totals remain unchanged.

## 159. Independent clean reproduction

From clean source and anonymous archive extraction:

- Verify file checksums.
- Verify parent and spawned-worker import identities.
- Execute mathematical smoke tests.
- Reproduce the three principal audit defects or witnesses.
- Verify their repairs.
- Execute complete energetic reference examples.
- Execute exact parametric reference examples.
- Verify expected conflict bounds.
- Reproduce representative flexible original physical references.
- Verify historical reconciliation.
- Reproduce selected original lower and upper endpoints.
- Regenerate tables and figures.
- Verify certificate corruptions.
- Run advisor demonstration.

Do not claim clean reproduction if only archive checksums are checked.

---

# PART XXX — REQUIRED DIRECT RESEARCH ANSWERS

## 160. Correctness and evidence questions

1. Was the expected-objective 53-versus-3 defect reproduced?
2. What caused it?
3. How was it repaired?
4. Are incompatible objective fields rejected consistently?
5. Does every certificate bind the expected query?
6. How many historical exact values are independently known?
7. How many current stored policy intervals have equal endpoints?
8. How many previous optimum-attaining policies were recovered?
9. Which earlier exact-value claims remain provenance-limited?
10. Does the strengthened audit detect the previously missed defects?

## 161. Complete energetic reasoning questions

11. Was the five-job rational interval witness reproduced?
12. Why did the old endpoint search miss it?
13. Is the new interval separator complete for classical energetic inequalities?
14. What is the completeness proof?
15. What established literature supplies equivalent interval characterization?
16. What is the independent exact reference?
17. What is the finite interval domain?
18. How are rational and degenerate cases handled?
19. What is the computational complexity?
20. How often does complete separation improve the previous method?
21. How often does it fail to detect physically infeasible schedules?
22. What remains outside its scope?

## 162. Original window and parametric questions

23. Are full transferred original windows valid under shared observation capacity?
24. Which original earliest bounds are valid?
25. Do full transferred windows dominate coarse acquisition windows?
26. Does the full window method improve ordinary complete energetic reasoning?
27. Which acquisition regimes are required?
28. Which forcing transitions occur without paid-set removal?
29. Which affine envelope transitions matter?
30. Are additional energetic zero crossings necessary?
31. Is the scalar relaxation monotone?
32. Is its earliest feasible scalar attained?
33. What is the exact common-slope candidate theorem?
34. Is heterogeneous affine optimization also exact?
35. What is the strongest justified complexity bound?
36. Is the algorithm horizon-independent?
37. Is rational bit complexity justified?
38. Does weighted scalar optimization remain exact within the relaxation?
39. How is lexicographic optimization handled?
40. What is the strongest new scalar certificate?
41. Can the checker independently verify every earlier excluded region?
42. What mathematical counterexamples were found?

## 163. Expected-objective questions

43. Is the previous robust-to-expected lift valid under the repaired contract?
44. Can stronger world-specific deadline conflicts be extracted?
45. Are the conflict cores mathematically necessary?
46. Can the conflict sets be reduced safely?
47. Can multiple conflicts be combined without double counting?
48. Does subset-specific reasoning improve the previous expectation lift?
49. Is a direct small-world expected energetic relaxation established?
50. Can expected expenditure be incorporated?
51. What exact or approximate computational classifications apply?
52. How are strict inequalities and unattained infima handled?
53. Does the new expected reasoning improve historical objectives?
54. What remains the strongest unresolved expected-objective limitation?

## 164. Independent physical reference questions

55. Does the new reference permit flexible observation starts?
56. Does it support shared observation resources?
57. How is nonanticipativity established?
58. How is circular information leakage prevented?
59. Does it model survival and timing information?
60. Which guards and adoption cases are supported?
61. Which original dispatch contracts are supported?
62. How many exact original optima were established?
63. How many exact deadline feasibility queries were established?
64. How many reference brackets remain?
65. How many SAT models passed physical replay?
66. How many references reached limits?
67. Are any comparisons merely fixed-backbone relaxation comparisons?
68. Were any original lower-bound violations found?

## 165. Historical and empirical questions

69. How many historical intervals strictly improve against the strongest previous evidence?
70. How many lower endpoints improve?
71. How many upper endpoints improve?
72. How many newly resolved original optima are genuinely new?
73. How many new certificates concern already-known optima?
74. How many matching physical policies were recovered?
75. What improves specifically because of full information-derived windows?
76. What improves because of established complete energetic reasoning alone?
77. What improves because of generic capacity floors?
78. What improves because of conflict-guided policy construction?
79. What is the new larger-cohort interval distribution?
80. How many of the previously unresolved larger cases improve?
81. Does the new mechanism improve the previously ineffective PSPLIB overlays?
82. What happens on the new shared-resource overlays?
83. Do gains survive removal of deliberately constructed witness families?
84. Which benchmark families show no improvement?
85. Which families remain computationally difficult?
86. How much additional computational overhead is required?
87. How strong are the new results against the best standard baselines?

## 166. Scientific contribution questions

88. What is the strongest newly proved theorem?
89. What is the strongest newly implemented exact algorithm?
90. What is the most differentiated scientific result?
91. Which result is only established mathematics applied to our model?
92. Did any originality claim collapse into known prior-art equivalence?
93. Does the parametric result materially strengthen the previous start-transfer theorem?
94. Is the expected-conflict result theoretically substantial?
95. Has finite-capacity applicability materially improved?
96. Is a recognizable finite-capacity exactness class established?
97. What is the strongest remaining relaxation-gap obstruction?
98. Has mathematical depth increased?
99. Has theoretical contribution increased?
100. Has differentiated originality increased?
101. Which results should be principal paper contributions?
102. Which results should remain supplementary?
103. Which attempted results should be excluded?
104. What is the largest remaining scientific weakness?
105. What should Additional Research Phase 3 investigate?
106. What should Additional Research Phase 3 avoid?
107. Would further major mathematical development still be justified after this phase?

---

# PART XXXI — FINAL COMPREHENSIVE RESEARCH REPORT

## 167. Required report structure

Return a complete research report understandable to a researcher who has not followed the implementation process.

### A. Executive scientific verdict

What was proved, implemented, independently validated, falsified, and left unresolved.

### B. Starting-state and protocol

Repository identities, prior evidence, development separation, and frozen benchmark protocol.

### C. Correctness repairs

Expected-objective defect, historical evidence accounting, and independent audit improvements.

### D. Complete energetic separation

Proof, implementation, missed-interval witness, prior art, and exact comparisons.

### E. Original physical window strengthening

Full transferred windows, dominance hierarchy, and valid propagation.

### F. Exact parametric theory

Forcing regimes, latest-window transitions, interval geometry, scalar candidates, completeness, and complexity.

### G. Weighted and affine optimization

Supported objectives, exactness scope, budget frontier, and certificates.

### H. Expected deadline conflicts

Conflict cores, subset-specific bounds, multiple-conflict reasoning, and direct expected relaxation.

### I. Flexible original physical references

Actual supported semantics, nonanticipativity, shared-resource optimization, and reference outcomes.

### J. Causal policy reconstruction

Conflict-guided realization and matched policy comparison.

### K. Additional mathematical findings

Recognizable exactness classes, stronger resource constraints, or counterexamples.

### L. Parameter-symbolic verification

Symbolic domains, distinct structures, exact results, limitations, and discovered counterexamples.

### M. Literature comparison

Theorem-level originality differentiation.

### N. Benchmark methodology

Fresh, archived, external, analytical, and symbolic populations.

### O. Historical applicability

All 348 original instances, exact-value provenance, stored physical intervals, larger cohort, and new optima.

### P. External evaluation

Original PSPLIB results, old overlays, new overlays, and scope.

### Q. Computational evaluation

Separation time, parametric optimization cost, policy construction, independent proof verification, and scaling.

### R. Negative scientific results

Every material failed conjecture, ineffective extension, and unsupported boundary.

### S. Mathematical and technical audit

Certificates, corruptions, independent reference agreement, regression, and reproduction.

### T. Scientific contribution assessment

What is genuinely differentiated, what is established prior art, and what remains uncertain.

### U. Phase 3 handoff

The strongest evidence-driven remaining research objective.

Do not provide a generic list of future possibilities.

The handoff should identify a principal next objective and explain why it has the greatest remaining scientific value.

## 168. Required structured completion summary

Provide a concise machine-readable and human-readable summary resembling:

```text
OVERALL ADDITIONAL PHASE 2 STATUS:

EXISTING EXPECTED-OBJECTIVE DEFECT:
HISTORICAL EVIDENCE ACCOUNTING:
HISTORICAL RECONCILIATION:

FIVE-JOB MISSED INTERVAL WITNESS:
COMPLETE FIXED-QUERY SEPARATOR:
INDEPENDENT SEPARATOR REFERENCE:

FULL ORIGINAL WINDOW TRANSFER:
WINDOW STRENGTHENING:
INFORMATION-SPECIFIC ENERGETIC ADVANTAGE:

COMMON-SLOPE PARAMETRIC THEOREM:
HETEROGENEOUS AFFINE THEOREM:
EXACT PARAMETRIC REFERENCE:
SCALAR RELAXATION CERTIFICATE:
WEIGHTED SCALAR RELAXATION:
LEXICOGRAPHIC RELAXATION:

EXPECTED CONFLICT CORES:
SUBSET-SPECIFIC EXPECTED BOUNDS:
MULTIPLE-CONFLICT EXPECTED BOUNDS:
DIRECT EXPECTED RELAXATION:

FLEXIBLE SHARED-CAPACITY REFERENCE:
CONFLICT-GUIDED REALIZATION:
PARAMETER-SYMBOLIC VERIFICATION:

FRESH DISTINCT STRUCTURAL MODELS:
EXACT SEPARATOR COMPARISONS:
EXACT PARAMETRIC COMPARISONS:
EXACT ORIGINAL PHYSICAL COMPARISONS:
REFERENCE LIMITS:

STRICT IMPROVEMENTS OVER ORDINARY COMPLETE ENERGY:
STRICT IMPROVEMENTS OVER COARSE FORCED WINDOWS:
STRICT IMPROVEMENTS OVER ADDITIONAL PHASE 1:
STRICT IMPROVEMENTS OVER STRONGEST HISTORICAL EVIDENCE:

ARCHIVED INSTANCES VERIFIED:
KNOWN EXACT ORIGINAL VALUES:
MATCHING STORED ORIGINAL POLICY INTERVALS:
POSITIVE-WIDTH STORED POLICY INTERVALS:
RECOVERED OPTIMUM-ATTAINING POLICIES:
NEW CERTIFICATES OF KNOWN OPTIMA:
GENUINELY NEWLY RESOLVED OPTIMA:
LARGER HISTORICAL INTERVAL IMPROVEMENTS:

OLD PSPLIB OVERLAY RESULTS:
NEW SHARED-RESOURCE OVERLAY RESULTS:
EXTERNAL ORIGINAL BENCHMARK STATUS:

KNOWN-OPTIMUM VIOLATIONS:
FALSE LOWER-BOUND CERTIFICATES:
FALSE ORIGINAL POLICY CERTIFICATES:
FALSE ENERGETIC CERTIFICATES:
FALSE SCALAR OPTIMALITY CERTIFICATES:

NEGATIVE SCIENTIFIC RESULTS:
UNSUPPORTED THEOREMS:
ORIGINALITY STATUS:
HUMAN MATHEMATICAL REVIEW STATUS:

TARGETED TESTS:
RETAINED TESTS:
BRANCH VERIFICATION:
INDEPENDENT AUDIT:
CLEAN REPRODUCTION:

STRONGEST NEW SCIENTIFIC CONTRIBUTION:
LARGEST REMAINING SCIENTIFIC WEAKNESS:
RECOMMENDED ADDITIONAL PHASE 3 OBJECTIVE:
```

Every field must reflect actual outcomes.

Do not report a planned or partially implemented result as completed.

## 169. Research maturity assessment

Provide an evidence-based assessment of how the completed work changes:

- Mathematical correctness.
- Mathematical rigor.
- Mathematical depth.
- Overall mathematical contribution.
- Theoretical contribution.
- Computational complexity contribution.
- Differentiated originality.
- Algorithmic novelty.
- Algorithmic quality.
- Practical applicability.
- Independent validation.
- Benchmark diversity.
- Computational evaluation.
- Certificate robustness.
- Reproducibility.
- Scientific coherence.
- ICAPS short-paper research readiness.
- ICAPS long-paper research readiness.

Explain why each dimension improves, remains unchanged, or decreases.

Do not increase every rating automatically.

These ratings are subjective research assessments, not acceptance probabilities.

The results will subsequently be provided to an independent reviewer.

---

# PART XXXII — REQUIRED USER-RUNNABLE COMMANDS

## 170. Provide exact reproduction commands

At the end of the report, provide the actual commands for:

1. Checking the starting state.
2. Running objective-contract regression.
3. Running historical evidence reconciliation.
4. Reproducing the five-job interval witness.
5. Running the complete energetic separator.
6. Running the independent energetic reference.
7. Running the window-strength ablation.
8. Running common-slope parametric optimization.
9. Running heterogeneous affine parametric optimization.
10. Running the independent parametric reference.
11. Verifying scalar relaxation certificates.
12. Running expected deadline-conflict extraction.
13. Running expected lower-bound optimization.
14. Running flexible shared-capacity original references.
15. Running conflict-guided policy realization.
16. Running parameter-symbolic verification.
17. Running the fresh confirmatory population.
18. Running all 348 archived instances.
19. Running the larger historical study.
20. Running previous PSPLIB overlays.
21. Running new shared-resource overlays.
22. Running scaling studies.
23. Regenerating figures.
24. Regenerating tables.
25. Running the independent scientific audit.
26. Running targeted regression.
27. Running the full retained suite.
28. Running branch-wide verification.
29. Reproducing the clean archive.
30. Running the advisor demonstration.

## 171. Advisor demonstration

Provide a concise demonstration sequence showing:

1. The existing observe-early, commit-late theory.
2. The original shared-pool witness with lower bound 2 and optimum 4.
3. The five-job energetic interval missed by endpoint-only search.
4. The complete separator detecting the missing interval.
5. The difference between mandatory-only, coarse acquisition, and full transferred windows.
6. A newly established scalar energetic crossing.
7. A valid exact parametric relaxation certificate.
8. A stronger expected-objective conflict, if established.
9. An independently verified original shared-capacity policy.
10. The strongest fresh or historical improvement.
11. A meaningful negative boundary counterexample.
12. The resulting certified original optimization interval.

If a proposed result fails, the demonstration must show the actual validated result or negative finding.

Do not fabricate a successful demonstration.

---

# PART XXXIII — WHAT SUCCESS MEANS

## 172. Minimum scientifically useful outcome

The minimum useful outcome is:

- Existing objective and historical evidence defects repaired.
- Complete fixed-query energetic reasoning established.
- Five-job missed-interval witness reproduced and detected.
- Full transferred original windows implemented and independently verified.
- Strong standard cumulative baselines included.
- Flexible shared-capacity physical reference substantially improved.
- Diverse fresh and retrospective validation completed.
- Negative results transparently retained.

## 173. Target outcome

The target is:

- A proved exact common-slope parametric information-capacity relaxation.
- Correct finite scalar candidate characterization.
- Strict improvement beyond the previous common-part frontier.
- Measurable information-specific advantage over complete ordinary energetic reasoning.
- Measurable advantage from full transferred windows over coarse acquisition windows.
- Stronger expected-objective deadline-conflict bounds.
- Meaningful improvement on some original historical and external derived instances.
- Independently checkable scalar relaxation certificates.

## 174. Strong scientific outcome

A particularly strong result would establish:

- Exact heterogeneous affine parametric optimization.
- Complete weighted scalar relaxation optimization.
- Compact original start-window and energetic proof certificates.
- World-subset expected-objective lower bounds with demonstrable original-instance value.
- A meaningful computational improvement over a straightforward exact parametric reference.
- More newly resolved original optima specifically attributable to the new structural reasoning.

## 175. Stretch outcome

The strongest stretch opportunity is a mathematically recognizable finite-capacity subclass in which the information-capacity relaxation is provably exact, or a precise structural characterization of why its remaining relaxation gap occurs.

This could establish a deeper theoretical contribution than improved lower bounds alone.

Do not force this result if the assumptions become trivial or the proof remains incomplete.

A valid counterexample explaining the limits of complete energetic reasoning may itself be useful.

---

# PART XXXIV — SCIENTIFIC STOPPING RULES

## 176. If complete parametric optimization is difficult

Proceed in the following order:

1. Complete fixed-query separation.
2. Exact common-slope scalar reference.
3. Restricted common-slope theorem.
4. Efficient implementation of the proved restriction.
5. Heterogeneous affine extension.
6. Weighted and lexicographic extension.
7. Generalized deadline-space extension.

Do not sacrifice the common-slope theorem to pursue a much harder generalized formulation.

## 177. If expected-objective optimization is difficult

Proceed in the following order:

1. Correct the existing lift.
2. Prove subset-specific conflict bounds.
3. Extract independently verified conflict cores.
4. Combine multiple conflicts safely.
5. Implement a small-world exact reference.
6. Extend to acquisition expenditure where justified.

A sound intermediate hierarchy is preferable to an unsupported general exact expected optimizer.

## 178. If historical and external gains are weak

Investigate whether the limitation arises from:

- Absence of information-forced acquisitions.
- Weak transferred windows.
- Coarse original earliest bounds.
- Energetic reasoning's intrinsic limitations.
- Expected-objective aggregation.
- Existing strong historical bounds.
- Resource packing effects.
- Shared observation timing.
- Insufficient policy realization.
- Inappropriate external overlay construction.

Do not repeatedly alter held-out benchmark generators to obtain favorable outcomes.

Report the mechanism's actual applicability boundary.

## 179. If originality is limited

If established cumulative or contingent scheduling research already provides equivalent results:

- Identify the direct equivalence.
- Narrow the novelty claim.
- Retain useful valid implementation improvements.
- Investigate whether the start-transfer and parametric integration still provides a differentiated scheduling theorem.
- Do not disguise established methods through new terminology.

---

# PART XXXV — FINAL INSTRUCTIONS

## 180. What not to do

Do not:

- Replace the existing methodology with an unrelated generic scheduler.
- Spend the entire phase rediscovering classical energetic reasoning.
- Claim novelty for established deterministic interval algorithms.
- Treat necessary energetic inequalities as sufficient original feasibility conditions.
- Treat exact relaxation optimization as exact original scheduling.
- Use an arbitrary time grid while claiming continuous-time exactness.
- Ignore forcing-incidence transitions that do not remove entire acquisitions.
- Ignore heterogeneous affine envelope transitions.
- Use hidden realized-world information.
- Fix original shared-resource observations to normalized dates in an allegedly independent flexible reference.
- Allow circular nonanticipativity.
- Accept incompatible objective coefficients.
- Treat an unproven feasible incumbent as a lower bound.
- Treat known optimum values as currently replayed optimal policies.
- Count repeated models as independent structures.
- Hide weak external results.
- Tune frozen confirmatory populations after observing outcomes.
- Claim general production acceleration.
- Start new GPU or paid experiments without authorization.
- Overwrite previous scientific evidence.
- Claim definitive global originality.
- Claim human mathematical approval.
- Guarantee publication acceptance.

## 181. Final assignment

This is Additional Research Phase 2 of 4.

The previous phase established a promising structural theorem transferring information-forced residual acquisitions into necessary original physical start windows despite shared renewable-resource observation delays.

However:

- The current scalar algorithm does not fully exploit those windows.
- The existing endpoint-only interval separator misses valid energetic violations.
- The expected-objective lift discards world-specific conflict information.
- Independent shared-capacity physical references remain limited.
- Historical applicability gains attributable specifically to the new information-resource mechanism are modest.
- Existing PSPLIB overlays show no strict information-capacity bound improvement.
- Two correctness and evidence-accounting defects require repair.

Your responsibility is to address these issues aggressively but rigorously.

The principal scientific goal is:

**Develop a stronger, exact, certifying theory of parametric information-induced renewable-resource constraints, derive stronger expected-objective consequences where possible, and independently establish how much these results improve original finite-capacity contingent scheduling.**

Complete as much of the important mathematical development, implementation, independent falsification, and diverse benchmark evaluation as reasonably possible during this phase.

Do not intentionally produce only a preliminary prototype and postpone the scientific work.

When a theorem fails, preserve its counterexample and investigate a justified repair.

## 181. Final assignment

This is Additional Research Phase 2 of 4.

The previous phase established a promising structural theorem transferring information-forced residual acquisitions into necessary original physical start windows despite shared renewable-resource observation delays.

However:

- The current scalar algorithm does not fully exploit those windows.
- The existing endpoint-only interval separator misses valid energetic violations.
- The expected-objective lift discards world-specific conflict information.
- Independent shared-capacity physical references remain limited.
- Historical applicability gains attributable specifically to the new information-resource mechanism are modest.
- Existing PSPLIB overlays show no strict information-capacity bound improvement.
- Two correctness and evidence-accounting defects require repair.

Your responsibility is to address these issues aggressively but rigorously.

The principal scientific goal is:

**Develop a stronger, exact, certifying theory of parametric information-induced renewable-resource constraints, derive stronger expected-objective consequences where possible, and independently establish how much these results improve original finite-capacity contingent scheduling.**

Complete as much of the important mathematical development, implementation, independent falsification, and diverse benchmark evaluation as reasonably possible during this phase.

Do not intentionally produce only a preliminary prototype and postpone the scientific work.

When a theorem fails, preserve its counterexample and investigate a justified repair.

When a theorem succeeds, challenge it with stronger mathematical counterexamples, more difficult benchmark structures, and independent exact references.

When an algorithm appears to improve a lower bound, determine whether that improvement comes from:

- Established ordinary energetic reasoning.
- Information-induced necessary acquisitions.
- Stronger transferred original latest-start windows.
- Exact parametric optimization.
- World-specific expected deadline conflicts.
- Generic deterministic capacity bounds.
- Improved feasible policy construction.

Do not attribute improvements to the proposed methodology when a stronger conventional baseline explains them.

The intended outcome is a scientifically differentiated result, not merely a larger software implementation.

## 182. Maximize the scientific value of this phase

The user explicitly wants the second phase to disclose as much meaningful scientific information as possible before the remaining two phases.

Therefore:

- Attempt the complete fixed-query and parametric mathematical investigations.
- Explore both common and heterogeneous affine deadline families.
- Investigate expected-objective strengthening rather than restricting all evaluation to robust makespan.
- Implement independent physical references wherever the model can be faithfully represented.
- Evaluate the historical population against its strongest retained evidence.
- Evaluate new external derived workloads without discarding previous negative results.
- Investigate meaningful finite-capacity exactness conditions.
- Identify why some physical infeasibilities remain undetected by complete energetic reasoning.
- Attempt mathematically justified repairs when an important conjecture fails.
- Preserve every meaningful negative result.

Do not prioritize easy tasks merely because they increase the apparent completion percentage.

The central mathematical and originality questions must receive the greatest research effort.

If computational constraints prevent completing every requested experiment, prioritize:

1. Mathematical correctness.
2. Independent reference validity.
3. Completion of the principal theorem.
4. Meaningful benchmark diversity.
5. Strong baseline comparisons.
6. Historical applicability.
7. Reproducibility.

Report unfinished secondary tasks transparently.

## 183. Required distinctions in every final claim

Throughout the final report, explicitly distinguish:

| Scientific statement | Required meaning |
|---|---|
| Exact energetic separation | Every violation of the declared energetic inequalities can be detected |
| Exact scalar relaxation optimization | The optimum of the necessary relaxation is established |
| Original lower bound | A value independently proved not to exceed the original optimum |
| Original feasible upper bound | A causal physical policy independently replayed under the original contract |
| Original exact optimum | Matching valid original lower and upper evidence, or an authoritative exact reference |
| Known optimum | An exact value established through retained reference provenance |
| Matching physical certificate | A retained and replayed original policy attaining the certified optimum |
| Newly resolved optimum | An optimum not previously established by stronger retained evidence |
| Symbolic verification | A property checked within its explicitly encoded structural and parameter domain |
| General mathematical theorem | A result justified by a complete proof beyond bounded computational examples |
| Differentiated originality | A scientifically meaningful difference from the closest known mathematical formulations |

These distinctions are mandatory.

The previous research phases already encountered problems caused by conflating feasibility, optimality, mathematical proof, exact references, and certificate scope.

Do not repeat those mistakes.

## 184. Required strongest scientific conclusions

At the end of Phase 2, identify and explain the following independently.

### A. Strongest mathematical result

What is the deepest new theorem actually established?

Provide:

- Exact theorem statement.
- Assumptions.
- Proof outline.
- Complete proof location.
- Relationship to the existing normal form.
- Closest established mathematical result.
- Counterexample outside the theorem's scope.

### B. Strongest differentiated result

What does the new methodology establish that ordinary complete energetic reasoning does not establish by itself?

Explain whether the contribution comes from:

- Original physical start-window transfer.
- Necessary information-forced physical identities.
- Deadline-dependent forcing regimes.
- Exact parametric resource optimization.
- World-subset deadline conflicts.
- A stronger finite-capacity structural characterization.
- Some other independently justified result.

### C. Strongest empirical result

Identify the strongest observed improvement against a genuinely strong matched comparator.

Report:

- Applicable population.
- Exact instance identities.
- Number of distinct structures.
- Improvement magnitude.
- Effect distribution.
- Computational overhead.
- Independent verification.
- Negative controls.
- Scope limitations.

### D. Strongest original applicability result

Identify whether the new methodology establishes:

- Stronger original lower bounds.
- Better feasible original policies.
- Narrower certified intervals.
- Additional matching original certificates.
- Genuinely newly resolved original optima.

Explain the mechanism responsible for each improvement.

### E. Strongest negative result

Identify the most important failed conjecture or remaining structural limitation.

Explain whether the failure arises from:

- Incomplete energetic reasoning.
- Intrinsic nonpreemptive packing difficulty.
- Shared observation timing.
- Nonanticipative synchronization.
- Expected-objective coupling.
- Multiple renewable resources.
- Irreversible budget interactions.
- Existing prior-art equivalence.
- Computational scalability.
- Unsupported physical semantics.

The strongest negative result may be as valuable for determining Phase 3 as the strongest successful result.

## 185. Publication-oriented contribution classification

Classify the final Phase 2 research using the following categories.

### Classification A — Substantially differentiated structural theory

A meaningful new mathematical characterization or theorem has been established, with convincing independent proof and evidence, and it addresses an important limitation of the existing methodology.

### Classification B — Differentiated methodological integration

The existing information and acquisition theory has been integrated with stronger established resource reasoning in a scientifically useful way, but the principal result remains a specialized combination or requires further originality assessment.

### Classification C — Valid algorithmic and empirical improvement

The implementation, bounds, verification, or original applicability have improved, but the new theoretical contribution is modest.

### Classification D — Negative scientific result

The principal proposed extensions fail or offer little additional strength. Their counterexamples and limitations are scientifically documented.

### Classification E — Incomplete or unresolved

The important mathematical or computational claims remain insufficiently established.

You may assign different classifications to different results.

Do not classify the entire phase as A simply because all implementation requirements are completed.

Justify the classification from the actual mathematical and experimental evidence.

## 186. Required Phase 3 handoff

The remaining two additional phases must be based on the actual Phase 2 findings.

Prepare a detailed handoff for the planner and independent reviewer.

The handoff must answer:

1. What is the strongest remaining mathematical opportunity?
2. Which new theorem should receive further development?
3. Which currently proved result needs stronger independent confirmation?
4. Which unresolved issue presents the greatest publication risk?
5. Which empirical finding requires stronger external validation?
6. Which negative result should terminate an unsuccessful research direction?
7. Which current assumptions could realistically be weakened?
8. Which potential extensions are too costly or speculative?
9. Which new results deserve principal paper emphasis?
10. Which results should remain supplementary?
11. Which implementation defects remain?
12. Which evidence gaps remain?
13. What is the most valuable single objective for Additional Phase 3?
14. What should cause further major development to stop?

For the proposed Phase 3 objective, provide:

```text
Principal research question

Exact candidate theorem or scientific objective

Relationship to the completed Phase 2 results

Mathematical assumptions

Existing supporting evidence

Known counterexamples

Potential proof strategy

Closest prior-art risk

Required implementation

Required independent reference

Required benchmark populations

Scientific acceptance criteria

Failure handling

Stop criterion

Expected contribution to the ICAPS long paper
```

Do not merely recommend adding more benchmarks, tests, or implementation features.

The handoff must identify a concrete scientific reason for continuing.

If the results indicate that additional mathematical development would have low scientific return, say so explicitly.

## 187. Final comparison across the research trajectory

Provide a consolidated comparison covering:

| Dimension | Original theoretical Phase 3 | Additional Phase 1 | Additional Phase 2 |
|---|---|---|---|
| Principal mathematical result | | | |
| Exact scheduling scope | | | |
| Finite-capacity guarantee | | | |
| Information-induced resource reasoning | | | |
| Complete energetic separation | | | |
| Parametric optimization | | | |
| Expected-objective capacity reasoning | | | |
| Optional-information complexity | | | |
| Independent physical reference scope | | | |
| Original exact-value coverage | | | |
| Matching original policy coverage | | | |
| Previously unresolved optima | | | |
| External benchmark applicability | | | |
| Certificate reliability | | | |
| Computational scalability | | | |
| Strongest negative result | | | |
| Remaining mathematical limitation | | | |
| Differentiated originality | | | |

Populate this table using actual verified results and clearly identified historical provenance.

Do not invent values for earlier phases.

Where a historical metric cannot be reconstructed reliably, mark it unavailable.

## 188. Final evidence package for independent review

Prepare the final review package so that an independent reviewer can evaluate this phase without relying exclusively on your conclusions.

Include:

- Complete mathematical theorem statements.
- Detailed proofs.
- Assumption and scope ledger.
- Source implementation.
- Independent reference implementations.
- Raw benchmark records.
- Frozen benchmark manifests.
- Model and query fingerprints.
- Exact rational objective values.
- Original feasible policy witnesses.
- Original lower-bound evidence.
- Complete energetic certificates.
- Parametric scalar certificates.
- Expected deadline-conflict certificates.
- Historical evidence reconciliation.
- Previously reported and newly discovered counterexamples.
- Failed mathematical conjectures.
- Unsupported model controls.
- Adversarial semantic corruptions.
- Prior-art comparison.
- Numerical audit.
- Reproduction scripts.
- Verification logs.
- Final figures and tables.
- Source and evidence checksums.
- Phase 3 handoff.

The package should permit independent investigation of unfavorable findings as well as successful results.

Do not include only the final successful methods while excluding the earlier failed variants.

## 189. Final research integrity requirement

The project has already accumulated substantial mathematical development and implementation evidence.

The user is pursuing an ICAPS main-track long paper, but publication ambition must not influence mathematical truth or experimental reporting.

Therefore:

- Never claim a conjecture as a theorem.
- Never claim a bounded verification study proves the arbitrary-size result.
- Never claim exact original optimization when only a relaxation is solved.
- Never classify an unverified policy as an original feasible upper bound.
- Never hide reference time limits.
- Never discard an unfavorable benchmark family without justification.
- Never describe established energetic reasoning as independently invented mathematics.
- Never conceal prior-art equivalence.
- Never misrepresent a known optimum as a newly discovered optimum.
- Never report a numerical target as achieved unless the raw records support it.
- Never claim natural visual-agent adoption or production acceleration without corresponding real evidence.
- Never guarantee ICAPS acceptance.

If the strongest new result is narrower than originally intended, deliver the narrower result with its complete proof and limitations.

If the strongest proposed contribution fails, report the failure and its scientific implications.

An accurately characterized negative result is preferable to an unsupported positive claim.

## 190. Final instruction

Execute Additional Research Phase 2 thoroughly.

Preserve the existing PARSEC-VL methodology and all previously established scientific evidence.

Use the previous original start-transfer theorem as the foundation for stronger information-induced resource reasoning.

Investigate complete fixed-query energetic separation, exact parametric scalar optimization, expected-objective deadline conflicts, flexible shared-capacity physical references, and conflict-guided original policy reconstruction.

Perform genuine mathematical trial and error.

Use sufficiently diverse analytical witnesses, independent exact references, fresh frozen benchmarks, archived original instances, and externally sourced scheduling structures.

Correct the independently discovered objective and historical accounting defects before promoting new claims.

Prioritize mathematical depth, differentiated scientific contribution, and independent correctness over superficial implementation completion.

Deliver the strongest defensible research result that can be achieved within this phase, together with complete reproducible evidence and a precise account of what remains unresolved.

**The final objective is not simply to make PARSEC-VL's lower bounds stronger.**

**The objective is to establish a deeper mathematical understanding of how progressive information induces irreversible physical commitments, how those commitments constrain renewable-resource scheduling, and how their interaction can be exploited through exact and independently certifiable optimization methods.**

This understanding should become the scientific foundation for deciding what remains necessary in Additional Research Phases 3 and 4, and ultimately for producing the strongest defensible ICAPS 2027 main-track long paper.

Begin implementation and research execution now.