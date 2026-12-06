# PARSEC-VL — Additional Research Phase 3 of 4

## Capacity-Conditioned Information Separation, Irreversible Acquisition Coupling, Joint Deadline–Charge Optimization, and Final Structural Strengthening

**Project:** PARSEC-VL

**Research title:** Observe Early, Commit Late: Exact Speculative Scheduling under Irreversible Budgets and Progressive Information

**Repository:** `/home/ai5377/BITE-harness`

**Expected branch:** `icaps_27`

**Target conference:** ICAPS 2027

**Target submission:** Main-track LONG PAPER

**Current assignment:** Additional Research Phase 3 of 4

**Scientific priority:** Mathematical correctness, theoretical depth, differentiated originality, stronger finite-capacity guarantees, expected-objective optimization, and convincing independent scientific validation.

**Important:** This is intended to be the final substantial methodological development phase. Additional Phase 4 should primarily consolidate the strongest valid results, resolve remaining proof and originality issues, and prepare the research for publication.

---

# PART I — YOUR ROLE AND CENTRAL RESEARCH ASSIGNMENT

## 1. Your role

Act as a senior automated planning researcher, theoretical computer scientist, mathematical optimization researcher, scheduling theorist, and research software engineer.

Your expertise should include:

- Contingent scheduling.
- Nonanticipative stochastic optimization.
- Decision-dependent information.
- Progressive physical observations.
- Renewable resource scheduling.
- Irreversible acquisition costs.
- Conditional temporal networks.
- Cumulative scheduling.
- Disjunctive resource reasoning.
- Exact rational optimization.
- Scenario decomposition.
- Computational complexity.
- Mathematical certification.
- Independent physical-policy verification.
- Experimental methodology.
- Scientific reproducibility.

This is not an ordinary software feature-development assignment.

The purpose is to establish a scientifically meaningful extension of the existing research that directly addresses the strongest remaining mathematical limitation.

Do not measure success primarily through code volume, test counts, benchmark counts, or the number of implemented modules.

Measure success through:

1. New valid mathematical knowledge.
2. Differentiation from established scheduling methods.
3. Strength of independently verified optimization bounds.
4. Applicability to original physical scheduling problems.
5. Correctly characterized negative results.
6. Improvement in the scientific coherence of the intended ICAPS long paper.

## 2. Principal scientific objective

The existing research primarily establishes the following direction:

**Progressive information induces irreversible acquisitions, which create necessary physical resource requirements.**

Additional Phase 3 should investigate the reverse interaction:

**Renewable resource contention delays physical information, which can force additional irreversible acquisitions and increase expenditure or resource demand.**

The complete research relationship is:

\[
\text{Resource contention}
\longrightarrow
\text{Delayed information}
\longrightarrow
\text{Forced irreversible acquisitions}
\longrightarrow
\text{Additional expenditure and resource contention}.
\]

The objective is to establish mathematically valid and independently certifiable consequences of this relationship.

The central research question is:

> Can deadline-conditioned original resource constraints strengthen necessary information-separation dates, and can these stronger dates induce additional physical acquisitions that tighten joint completion–charge optimization beyond the current exact deadline relaxation?

This is a candidate scientific contribution.

Do not assume that it is automatically valid or globally novel.

Develop the proofs, implement the methods, search for counterexamples, compare against strong standard baselines, and establish where the mechanism is genuinely useful.

## 3. Why this direction was selected

The Additional Phase 2 coding-agent handoff proposed pairwise shared-prefix feasibility as the principal next research direction.

The independent planner subsequently investigated the remaining expected-objective gaps and found that this proposal, by itself, does not address the dominant diagnosed limitation.

Many of the current optimal deadline vectors are already feasible in the original physical model.

Their remaining objective gaps arise because the acquisitions predicted by the relaxed information calendar cannot necessarily be achieved at those completion times under original renewable contention.

Consequently:

- A stronger deadline-feasibility oracle alone may not close the gap.
- Exact optimization of the existing deadline relaxation may not close the gap.
- More complete classical energetic reasoning may not close the gap.
- Generic scenario grouping may improve bounds but is established prior art.
- A joint characterization of completion times, actual information availability, and irreversible purchases is needed.

This phase should concentrate on that joint characterization.

## 4. Overall four-phase strategy

### Additional Phase 1 — Completed

Established:

- Original physical start-window transfer.
- Information-induced compulsory resource constraints.
- Capacity-aware lower bounds.
- Causal physical realization.
- Certified original optimization intervals.
- Restricted finite-capacity completion guarantees.
- Optional-information strong NP-completeness.
- Task-relevant obligation conflicts.
- Initial external PSPLIB benchmarking.

### Additional Phase 2 — Completed

Established:

- Complete classical energetic separation.
- Exact parametric information-capacity relaxation.
- Heterogeneous affine and weighted scalar optimization.
- Expected-objective world-subset conflicts.
- Flexible original physical references.
- Improved historical evidence reconciliation.
- Stronger mathematical and numerical validation.

Its most important negative findings were:

- Zero improvements over the strongest reconciled historical lower bounds.
- Minimal improvements on external PSPLIB overlays.
- Persistent expected-objective relaxation gaps.
- No consistently superior new causal scheduling priority.

### Additional Phase 3 — Current assignment

Investigate:

1. Mandatory correctness repairs.
2. Deadline-conditioned information-separation bounds.
3. Resource-induced additional acquisition forcing.
4. Joint deadline–charge conflict certificates.
5. Stronger expected-objective optimization.
6. Selected pairwise and scenario-group physical relaxations.
7. Independently verified structural exactness or gap results.
8. Targeted fresh, historical, and external validation.
9. Definitive stopping criteria for further methodological development.

### Additional Phase 4 — Provisional final closeout

Concentrate on:

- Final proof review.
- Closest-prior-art differentiation.
- Independent certificate audit.
- Resolution of remaining evidence inconsistencies.
- Scientific contribution selection.
- Reproducibility.
- Publication-quality manuscript support.

Do not intentionally postpone important Phase 3 tasks merely because Phase 4 remains available.

---

# PART II — EXISTING MATHEMATICAL FOUNDATION

## 5. Preserve the supported physical scheduling model

The existing research uses:

- A common physical precedence DAG.
- Stable physical operation identities.
- Explicit finite supported worlds.
- Positive rational world probabilities.
- Fixed predecessor-closed mandatory operation sets.
- Positive physical processing durations.
- World-invariant, noninformative discretionary operations.
- A supported mandatory observation backbone.
- Start-independent observation durations and outcomes.
- Progressive observable information.
- Physical release constraints.
- Guard eligibility.
- Artifact availability and adoption.
- At-most-once physical acquisition.
- Nonnegative additive irreversible charges.
- Shared global and per-actor budget coordinates.
- Original renewable resource capacities.
- Original dispatch-event semantics.

Preserve this model and its established variants.

Do not replace it with an unrelated scheduling formulation.

The principal exact normal-form theorem remains scoped to the supported ample-capacity model.

The new capacity extensions provide necessary original physical constraints unless a stronger result is separately proved.

## 6. Existing normal-form theorem

For every supported feasible nonanticipative policy \(\pi\), there exists a normalized policy satisfying:

\[
T_w^{NF}\leq T_w^\pi
\]

and:

\[
P_w^{NF}\subseteq P_w^\pi
\]

for every supported world.

Here:

- \(T_w\) denotes evidence-ready completion.
- \(P_w\) denotes the irreversibly acquired physical identities.

Preserve the distinctions among:

1. Evidence-ready completion.
2. Observable termination.
3. Physical resource drain.
4. Host-return time.

Some historical objectives involve observable return and expenditure.

Do not silently substitute a weaker physical completion objective without establishing a valid relaxation relationship.

## 7. Existing greatest deadline table

Let:

- \(M_w\) denote required residual physical identities.
- \(\ell_w(o)\) denote the mandatory physical tail of identity \(o\).
- \(\delta^0(w,v)\) denote normalized earliest observable separation.
- \(D_w\) denote the prescribed deadline.

The existing greatest table is:

\[
q_{v,o}^{0}(D)=
\min_{\substack{
w:o\in M_w\\
D_w-\ell_w(o)<\delta^0(w,v)
}}
[D_w-\ell_w(o)].
\]

An empty minimum equals infinity.

Finite entries imply required acquisition under the existing normal-form contract.

The strict inequality is important.

Observation and completion events precede dispatch at equal physical times.

Do not replace the strict separation convention with a non-strict condition.

## 8. Existing least-acquisition characterization

For the normalized deadline-induced paid sets:

\[
P_v^D=\{o:q_{v,o}^0(D)<+\infty\},
\]

the minimum sufficient shared budget coordinate is:

\[
B_j^{\min}(D)=\max_v c_j(P_v^D).
\]

Under the supported ample-capacity exact model, this establishes simultaneous minimum sufficient budgets.

Under original finite renewable capacity, it is generally only a necessary budget condition.

This distinction must remain explicit.

## 9. Existing original start-transfer theorem

Additional Phase 1 established that for every feasible original capacity-constrained policy meeting \(D\), a finite residual greatest-table entry implies:

\[
o\in P_v^\pi
\]

and:

\[
s_{v,o}^\pi\leq q_{v,o}^{0}(D).
\]

This holds through the supported start-preserving virtual emulation of the earlier normal form.

It remains valid even when original observation execution is delayed by shared renewable-resource contention, within its stated mathematical assumptions.

The original physical observations are not assumed to start at their normalized earliest dates.

Their original necessary windows are derived separately.

Phase 3 should extend this theorem's consequences rather than reprove unrelated scheduling results.

## 10. Existing energetic reasoning

For a necessary original start window:

\[
e_i\leq s_i\leq q_i,
\]

the minimum unavoidable occupation of interval \([a,b)\) is:

\[
\omega_i(a,b)
=
\max\left(
0,
\min(
p_i,b-a,e_i+p_i-a,b-q_i
)
\right).
\]

Therefore, every original feasible schedule satisfies:

\[
\sum_i a_{ir}\omega_i(a,b)
\leq
\kappa_r(b-a).
\]

The complete interval separator was established in Additional Phase 2.

Its mathematical interval families belong to classical energetic reasoning.

Do not reopen the ordinary deterministic energetic separator as a principal originality task.

Passing all energetic inequalities does not establish general original resource feasibility.

## 11. Existing exact parametric relaxation — Theorem P

Along a positive affine deadline ray:

\[
D_w(t)=a_w+b_wt,\qquad b_w>0,
\]

Additional Phase 2 established exact optimization of the declared information-capacity relaxation.

Its scalar optimum is characterized using:

\[
\{t_0\}\cup\Theta\cup\Omega\cup Z.
\]

These represent:

- Physical floors.
- Information-forcing transitions.
- Window-feasibility roots.
- Energetic zero crossings.

The algorithm supports common and heterogeneous positive slopes and appropriate weighted and lexicographic objectives.

It is polynomial and horizon-independent over its declared explicit rational input model.

Preserve the theorem.

However, its public certificate verifier has a newly discovered defect that must be repaired during this phase.

The theorem itself and the correctness of every possible certificate are separate claims.

## 12. Existing expected-objective hierarchy

The existing methods are:

```text
X0: Original normalized expected bound.

X1: Capacity-floor strengthened expected bound.

X2: Common robust-to-expected lift.

X3: World-subset deadline-conflict bounds.

X4: Multiple-conflict combination.

X5: Direct multidimensional deadline relaxation.

X6: Acquisition-charge threshold reasoning.
```

The expected physical objective is generally:

\[
J(\pi)=
\sum_wp_wT_w^\pi+
\lambda\sum_wp_wc(P_w^\pi),
\qquad \lambda\geq0.
\]

The principal remaining weakness is that the deadline-feasibility relaxation and its estimated least paid sets do not fully represent the original relationship between actual physical observation timing and irreversible purchases.

---

# PART III — RETAINED ADDITIONAL PHASE 2 EVIDENCE

## 13. Final implementation baseline

Final run:

```text
outputs/parsec_vl/icaps2027-capacity/
    additional-phase2-20261205-r3/
```

Principal report:

```text
docs/ICAPS2027_CAPACITY_PHASE2_RESEARCH_REPORT.md
```

Mathematical documentation:

```text
docs/icaps2027/capacity_phase2/
```

Frozen preregistration hash begins:

```text
5854b604
```

Locate and verify the complete hashes from the actual artifacts.

The final run completed all ten experimental stages.

The coding agent reported that all eight audits A–H passed.

No human mathematical review has been completed.

## 14. Retained mathematical and experimental results

| Study | Retained result |
|---|---:|
| Fixed-query complete separator | 380 comparisons |
| Exact parametric comparisons | 240/240 |
| Global scalar certificates issued | 351 |
| Certificate mutations rejected | 604 |
| Additional semantic corruptions rejected | 10 |
| Flexible shared-resource models | 140 |
| Robust and expected reference optima | 280 |
| Dedicated comparator cross-checks | 56 |
| Parameter-symbolic distinct structures | 20 |
| Fresh held-out models | 192 |
| Fresh distinct structures | 171 |
| Expected finite fresh models | 183 |
| Expected improvements beyond Phase 1 | 41/183 |
| Sampled-family expected improvements | 32 |
| Information-derived acquisition root gains | 39/192 |
| Historical lower-bound improvements | 0/348 |
| Larger-cohort improvements | 0/60 |
| Previous external overlay improvements | 1/48 |
| New shared-resource overlay improvements | 1/48 |

Do not present all of these as equally strong scientific evidence.

Several are implementation or validation results rather than differentiated theoretical contributions.

## 15. Independent reproduction

The independent planner subsequently reproduced:

- All 280 flexible robust and expected objective values.
- All 240 principal parametric solver/reference comparisons.
- All 240 regenerated principal parametric certificates.
- SAT feasibility at the retained robust optima for all 140 flexible models.
- UNSAT for a robust objective strictly below each retained optimum.
- UNSAT for an expected objective strictly below each retained optimum.
- Unchanged robust and expected optima on all 35 retained strict local-event models after broadening optional-action enumeration.

These are important supporting results.

However, the independent planner also constructed new counterexamples outside the retained populations that refute several general verification or exactness claims.

The retained numerical results and the general correctness claims must remain separate.

## 16. Previous verification results

Coding-agent-reported:

```text
49 targeted tests
642 PARSEC-VL tests
1,406 repository tests
451 subtests
8/8 independent audit groups
Clean benchmark extraction passed
Frozen preregistration reproduced
Regenerated records matched
```

Independent planner:

```text
47 targeted tests passed
2 comparator-dependent skips
Four uploaded ZIP archives passed integrity checks
Scientific package checksums passed
```

The independent planner did not rerun the entire repository suite or original bulk PSPLIB CP-SAT campaign.

Do not overstate the independence of retained comparator evidence.

---

# PART IV — REQUIRED INDEPENDENT DIAGNOSTICS ARCHIVE

## 17. Obtain and inspect the planner's diagnostic archive

The user should supply:

```text
PARSEC_VL_Additional_Phase2_Independent_Diagnostics.zip
```

This archive is a required input to the current assignment wherever available.

It contains:

```text
README.md
SHA256SUMS

counterexamples.py
counterexamples.json

coupling_diagnostic.py
coupling_results.json

recheck.py
flexible_recheck.json
parametric_recheck.json

strict_smt.py
strict_smt_results.json

pair_recheck.json
independent_summary.json
```

Verify its internal checksums.

Read the README before executing scripts.

The diagnostic scripts were produced outside the original repository using extracted frozen source, Python 3.13, a system Z3 library, and no OR-Tools.

Some output paths may refer to the planner's original temporary directories.

Adapt those paths for portable execution.

Do not alter the mathematical examples or original expected outcomes without documenting why.

The diagnostics are post-hoc investigations, not prospectively frozen confirmatory results.

## 18. If the diagnostic archive is unavailable

Do not silently skip the identified defects.

Reconstruct the counterexamples using the detailed specifications in this prompt.

Record:

- Missing archive.
- Which counterexamples were reconstructed.
- Which could not be reconstructed exactly.
- Any differences from the supplied descriptions.
- Independent reproduction outcomes.

Do not claim exact cross-archive reconciliation without the actual archive.

---

# PART V — P0: MANDATORY CORRECTNESS REPAIRS

## 19. Scientific priority

Before freezing any new positive scientific results, repair or accurately restrict every known false verification and unsupported exactness claim.

The previous eight audits passed, but the independent planner discovered additional counterexamples.

The goal is not simply to increase the number of mutation tests.

The goal is to eliminate the actual mathematical failure mechanisms.

---

## 20. Repair the false scalar optimality certificate

The independent planner reproduced the following:

```text
Instance: param-063

True relaxation optimum: 88/21

Forged alleged optimum: 13/3

Verifier result:
GLOBAL_SCALAR_ROOT_VERIFIED
```

The forged value exceeds the true optimum by:

\[
\frac{13}{3}-\frac{88}{21}=\frac17.
\]

This is a genuine false-optimality certificate acceptance.

The retained solver result remains correct.

## 21. Root cause of the scalar verifier defect

The certificate contains an `INFEASIBLE_WINDOW` coverage entry.

The verifier checks infeasibility at the left endpoint and midpoint, and checks that there is no information threshold within the interval.

The forged exclusion is:

```python
{
    "kind": "INFEASIBLE_WINDOW",
    "from": Fraction(4),
    "until": Fraction(13, 3)
}
```

The tested points are:

\[
4,\qquad\frac{25}{6}.
\]

Both are below the actual root \(88/21\).

However, the interval extends above that root.

Infeasibility at two sampled points cannot prove infeasibility across the entire interval.

Energetic feasibility can change inside a forcing regime.

This is precisely why Theorem P requires energetic zero crossings.

## 22. Required scalar certificate repair

Replace every sampled global interval-exclusion rule with a mathematically sufficient proof.

Acceptable approaches include:

### Approach A — Exact interval reconstruction

Independently reconstruct all relevant forcing and latest-window regimes, then prove exclusion on each exact piece.

### Approach B — Certified affine inequality

Supply an explicit valid affine overload or empty-window inequality that remains strict throughout the excluded region, with correct open and closed endpoints.

### Approach C — Independent exact root verification

For a claimed scalar optimum, independently compute the necessary relaxation root using the exact reference.

This may be slower but is mathematically acceptable.

Do not claim fast independent certificate verification if the checker actually resolves the full optimization problem.

A combination of these approaches is acceptable.

The checker must prove that every earlier scalar is excluded.

It must also verify that the selected scalar satisfies the declared relaxation.

Handle strict boundary transitions exactly.

## 23. Required scalar regression

The exact forged `param-063` certificate must be rejected.

Also construct new corruptions involving:

- A valid excluded left endpoint and an invalid interval extension.
- An energetic zero crossing near a region boundary.
- A threshold at the excluded interval's right endpoint.
- Missing envelope transitions.
- Overlapping coverage intervals.
- Uncovered scalar intervals.
- Incorrect infeasibility reasons.
- A feasible midpoint with infeasible endpoints.
- A correct root paired with a false exclusion proof.
- A false root paired with rehashed metadata.

Do not rely only on the previously rejected 604 mutations.

Include semantic attacks specifically designed around the newly discovered failure.

---

## 24. Repair scalar certificate identity and query scope

The current issued certificate does not explicitly bind the original model fingerprint as strongly as its documentation suggests.

The independent planner also submitted a valid scalar certificate with:

```python
{"objective": "expected"}
```

The verifier returned:

```text
GLOBAL_SCALAR_ROOT_VERIFIED
```

This does not establish an expected optimum, but it indicates inadequate query typing.

Repair the certificate contract.

Bind:

- Original model fingerprint.
- Normalized model fingerprint where relevant.
- Expected external query fingerprint.
- Objective mode.
- Affine coefficients.
- Supported world set.
- Probabilities where relevant.
- Irreversible budget caps.
- Renewable capacities.
- Physical execution semantics.
- Relaxation level.
- Scalar-ray identity.
- Certificate schema version.

Reject incompatible external queries.

If expected optimization internally invokes a subset scalar ray, define a separately typed internal proof object.

Do not confuse an internal scalar subproblem with the external expected objective.

---

## 25. Repair Reference D's strict local-event exactness claim

The independent planner found a direct counterexample.

Two worlds A and B:

| Identity | Duration | Irreversible charge |
|---|---|---:|
| Mandatory observation H | 1 in A; 2 in B | 1 |
| Private A | 10 | 1 |
| Private B | 10 | 1 |
| Optional noninformative X | 1 | 0 |

Shared budget: two.

Renewable capacity: three.

Execution contract: strict local-completion-event dispatch.

The optional operation X is not mandatory in either world.

The current action enumerator omits it.

Reference D reports:

```text
OPTIMAL = 12
```

But a legal policy starts H and X at time zero.

X completes at time one in both worlds.

At that actual local completion event, the observation's completion or survival distinguishes the worlds.

The appropriate private operation starts at time one.

Both worlds finish at time eleven.

The independent physical replay and SMT reference accept this policy.

Therefore:

```text
Claimed optimum: 12
Verified better policy: 11
```

The current general strict local-event exactness claim is false.

## 26. Required reference repair

For strict local-event execution:

- Enumerate every physically legal optional operation that may create a useful dispatch opportunity.
- Include zero-charge operations.
- Include positively charged operations where the cost can be justified by improved timing.
- Preserve at-most-once physical execution.
- Preserve guards, capacity, and pathwise budgets.
- Preserve nonanticipativity.
- Preserve actual event semantics.

Do not restrict action candidates to the union of currently mandatory identities unless a correct dominance theorem proves the omission safe.

If the broader action enumeration becomes impractical, restrict the exact-reference claim to an explicitly supported subclass.

An honest narrower reference is preferable to a false general exactness theorem.

## 27. Revalidate event-driven dominance

Inspect Lemma D and the assumptions behind Reference D.

The previous proof sketch concerns event-driven scheduling.

Investigate whether its arguments are valid for:

- Timed dispatch.
- Strict local-completion dispatch.
- Information-event dispatch.
- Optional dispatch-enabling work.
- Public releases.
- Hidden or world-dependent releases.
- Guard and adoption events.
- Timing and survival information.

Do not assume that the timed-dispatch argument automatically applies to strict local events.

Provide a complete proof for the retained exact scope.

If any time-domain restriction remains necessary, describe it precisely.

## 28. Retained reference population revalidation

Re-evaluate all 140 flexible models.

The planner's broader-action diagnostic already found unchanged values for:

```text
35 strict local-event models
35 robust objectives
35 expected objectives
```

Retain that evidence.

However, add the newly discovered optional-event counterexample and a diverse new population where nonmandatory work can influence dispatch opportunities.

The existing population did not exercise this failure mechanism sufficiently.

---

## 29. Repair Reference D's weighted-affine and lexicographic objective claims

The independent planner constructed a three-world counterexample.

One subtree fixes the global maximum completion at ten.

Other subtrees can finish earlier at higher irreversible cost, or finish later while remaining below ten and spending less.

The current reference minimizes the weighted or lexicographic objective separately inside child subtrees.

That is not generally valid.

Observed results:

| Objective | Claimed optimum | Verified better policy |
|---|---:|---:|
| Lexicographic | \((10,4/3)\) | \((10,2/3)\) |
| Maximum plus expected expenditure | \(34/3\) | \(32/3\) |
| Pure robust completion | 10 | 10 |

The better policies pass original replay.

The complete counterexample is provided in the independent diagnostics archive.

## 30. Correct objective-specific dynamic programming

Distinguish:

- Additive expected objectives.
- Pure maximum completion.
- Affine bottleneck objectives.
- Maximum plus expected expenditure.
- Lexicographic maximum then expenditure.

Expected objectives may decompose additively when the state preserves all relevant commitments.

Pure robust completion can use appropriate maximum aggregation.

However:

\[
\max_w T_w+
\lambda\sum_wp_wc(P_w)
\]

cannot generally be minimized by independently optimizing the same scalar expression in each subtree.

The recommended repair is:

1. Retain exact robust and additive expected optimization.
2. Reject unsupported weighted-affine and lexicographic reference requests.
3. Implement exact fixed-deadline minimum-charge optimization where needed.

If a stronger reference is scientifically necessary, investigate a nondominated completion–charge frontier.

Do not spend the entire phase developing a general multiobjective reference.

The current principal research direction requires a correct independent joint deadline–charge oracle more than a broadly advertised reference API.

---

## 31. Repair X5 exact-closure status

The existing X5 procedure uses a numerical nudge:

\[
\varepsilon=10^{-9}.
\]

It tests whether a previously infeasible master deadline vector becomes feasible after increasing every coordinate by \(\varepsilon\).

It then reports:

```text
EXACT_CLOSURE
```

This is not sufficient to establish exact equality.

For normalized probabilities, it can provide a bracket:

\[
L\leq OPT_F\leq L+\varepsilon.
\]

The lower bound may remain valid.

But a positive-width bracket is not an exact optimum.

## 32. Required X5 status redesign

Use explicit statuses such as:

```text
EXACT_ATTAINED

EXACT_INFIMUM_PROVED

CERTIFIED_RATIONAL_BRACKET

STALLED_WITH_VALID_LOWER_BOUND

UNKNOWN

UNSUPPORTED
```

Only use an exact-infimum status when independently proved.

Record:

- Exact rational lower endpoint.
- Exact rational upper endpoint.
- Bracket width.
- Whether the upper endpoint is attained.
- Whether the lower endpoint is attained.
- Master optimization status.
- Validity of every conflict.
- Reason for termination.

The retained fresh results currently contain:

```text
149 EXACT_ATTAINED
12 EXACT_CLOSURE
22 STALLED
```

The 12 numerical-nudge cases should be treated as narrow brackets unless stronger proof is produced.

Do not preserve their exactness labels merely to retain the earlier headline count of 161.

## 33. Investigate closedness of the existing deadline relaxation

Theorem P establishes attainment along positive deadline rays within its declared scope.

Together with upward closure, it suggests that the finite multidimensional deadline relaxation may be closed.

Investigate the following argument.

Suppose \(D\) lies in the closure of \(F\).

For every \(\varepsilon>0\), upward closure implies:

\[
D+\varepsilon\mathbf1\in F.
\]

If Theorem P applies to the same relaxation on the ray:

\[
D(t)=D+t\mathbf1,
\]

feasibility for every positive \(t\) implies feasibility at zero.

Therefore:

\[
D\in F.
\]

Verify the assumptions carefully.

If this proof is valid, an infeasible finite deadline vector cannot itself be a point in the closure of the same \(F\).

Reconcile the implementation and terminology accordingly.

Do not confuse closure of a disjunctive master relaxation with closure of the original necessary deadline-feasibility set.

## 34. Audit X6 exactness

The X6 procedure uses acquisition-charge cells and may call X5 internally.

Its `EXACT_CELLS` designation requires review.

Distinguish:

- Exact enumeration of charge thresholds.
- Exact computation of a particular lower-bound expression.
- Exact optimization over a deliberately relaxed charge cell.
- Exact optimization over the complete joint deadline-charge relaxation.
- A valid lower bound involving incomplete or bracketed inner optimizations.

Do not automatically propagate an exact label when an inner X5 problem is stalled or bracketed.

## 35. Investigate the X5 infinity inference

Code inspection identified a potential issue.

One coordinate-lifting branch substitutes an infinite deadline after testing only a selected finite horizon.

A finite query being infeasible does not automatically establish infeasibility when that coordinate is unbounded.

Either:

- Prove that the finite horizon suffices to reproduce all relevant forcing and resource effects; or
- Explicitly evaluate the infinite-coordinate relaxation.

Until this is justified, do not promote the affected inference to a certified general result.

This is a potential soundness concern, not a previously reproduced invalid lower bound.

Search for a concrete counterexample.

---

## 36. Repair the historical evidence verifier

The independent planner reproduced another false acceptance.

Instance:

```text
pub-heldout-010
```

Genuine record:

```text
Known optimum: 4065

Stored lower bound: 4065

Stored feasible upper bound: 47856/11
```

The planner modified the lower endpoint to equal the upper endpoint and marked the interval exact.

The known optimal value remained 4065.

The checker accepted:

```text
HISTORICAL_RECORD_VERIFIED
```

This is mathematically inconsistent.

A valid original lower bound cannot exceed a valid known original optimum.

## 37. Required historical verification contract

Independently enforce consistency among:

- Original model fingerprint.
- Original query fingerprint.
- Known optimal value.
- Known optimum provenance.
- Lower endpoint.
- Lower-bound certificate.
- Original replayed policy.
- Upper endpoint.
- Matching interval status.
- Matching policy certificate.
- Previously known versus newly resolved disposition.

For a valid known optimum \(O\):

\[
L\leq O\leq U.
\]

If an interval is marked exact:

\[
L=U.
\]

If a known optimum is also valid:

\[
L=U=O.
\]

If a policy is classified as optimum-attaining, its actual replayed objective must equal the independently justified optimum.

Do not derive certificate validity solely from stored status flags.

Add rehashed semantic mutations.

---

# PART VI — CORRECT HISTORICAL AND SCIENTIFIC ACCOUNTING

## 38. Historical interval improvement

The retained records show:

```text
Additional Phase 1 matching stored intervals: 188

Additional Phase 2 matching stored intervals: 291

Increase: 103
```

This is a substantial evidence-quality improvement.

But most of it comes from recovery and exact re-derivation, not from stronger new relaxation bounds.

## 39. Correct incremental new-optimum count

The Additional Phase 2 report flags four newly established optima relative to an older historical provenance baseline.

Three were already resolved during Additional Phase 1:

```text
pub-larger-001
pub-larger-009
pub-larger-039
```

Only one is genuinely additional relative to the completed Additional Phase 1 delivery:

```text
closeout-fresh-027
```

Its value is:

\[
OPT=\frac{14969}{4}.
\]

The preceding lower endpoint was:

\[
\frac{14689}{4}.
\]

The improvement of 70 results from exact re-derivation, not from the new parametric or expected-conflict relaxation.

Maintain separate incremental and older-baseline counts.

## 40. Correct certificate count

The reported 149 new certificates of known optima include 47 records whose stored intervals were already exact in Additional Phase 1.

The independent comparison found:

```text
149 new-certificate flags relative to older provenance

47 already matching in Additional Phase 1

102 newly matching known-optimum intervals

1 additional newly resolved optimum

103 total increase in matching intervals
```

Reconstruct these counts using exact identities and objective fingerprints.

Do not conflate a changed certificate provenance label with a newly closed physical interval.

## 41. Known-value count reconciliation

The independent planner found that the report's 295 previously known classifications exclude four rows marked newly established relative to the older baseline.

Including those rows gives:

```text
299 total known-value classifications

291 matching stored physical intervals

8 archive-provenance-only values

49 records without established exact values

57 positive-width physical intervals
```

Verify the actual records.

If stronger evidence changes any count, report the corrected disposition.

Do not assume archive-only values are independently re-established.

## 42. Historical improvement attribution

Retain the distinctions:

- Six stored lower endpoints increased through exact-reference reconciliation.
- Zero lower endpoints improved through the new Phase 2 relaxation against reconciled evidence.
- Seven upper endpoints improved through additional guided candidates.
- None of those seven became exact.
- The larger cohort remained at 35 matching exact intervals out of 60.

The scientific contribution of Phase 3 must be measured against the strongest valid reconciled evidence.

Do not use a weaker historical baseline merely to obtain more favorable improvement counts.

---

# PART VII — PRINCIPAL GAP DIAGNOSIS

## 43. Correct the reported expected-gap population

The 140 flexible original-reference models contain:

```text
101 matching expected lower bounds

39 positive expected gaps
```

However, the independent planner found:

```text
10 positive residuals at or below 1e-9

29 substantive gaps greater than 1e-9
```

The small residuals are not necessarily mathematically zero.

They must retain exact rational values and appropriate bracket statuses.

Nevertheless, they should not be counted as substantial evidence of a missing structural scheduling mechanism.

## 44. Numerical-residual identities

Preserve the following ten identities:

```text
flex-001
flex-013
flex-015
flex-036
flex-048
flex-049
flex-051
flex-060
flex-072
flex-120
```

Use these for exactness and bracket-accounting investigation.

Do not use closing these tiny gaps as the main scientific success criterion.

## 45. Substantive expected-gap identities

The independent diagnostics identify:

```text
flex-003
flex-004
flex-005
flex-016
flex-019
flex-023
flex-027
flex-028
flex-034
flex-040
flex-043
flex-052
flex-064
flex-070
flex-076
flex-079
flex-083
flex-084
flex-088
flex-100
flex-106
flex-112
flex-113
flex-119
flex-124
flex-127
flex-131
flex-136
flex-139
```

Among these 29:

- 24 have recorded `EXACT_ATTAINED` X5 status.
- 18 use timed dispatch.
- 11 use strict local-event dispatch.
- 18 have two worlds.
- Five have three worlds.
- Six have four worlds.

Reproduce the identities after the mandatory correctness repairs.

If any status or value changes, retain both original and corrected dispositions.

## 46. Independent physical diagnosis of the remaining gaps

For the 24 substantive gaps recorded as exact-attained X5, the planner attempted independent physical feasibility checks at the relaxed optimal deadline vectors.

Twenty cases reproduced the original X5 value and attained status using available analytical floors.

Four did not match exactly and were excluded from the matched diagnosis.

Among the twenty matched cases:

| Physical diagnosis | Count |
|---|---:|
| Original deadline vector is feasible | 15 |
| Timed-feasible but strict local-event-infeasible | 4 |
| Independent physical window packing fails | 1 |

All 15 original-deadline-feasible gap cases have positive acquisition-charge weights.

This is the central motivation for the new phase.

The missing constraints do not concern deadline feasibility alone.

They concern whether the relaxed deadline vector can coexist with the relaxed acquisition charges.

## 47. Required complete gap classification

For every retained expected-gap identity, investigate:

1. Numerical residual.
2. Incomplete expected optimization.
3. Invalid or incomplete exactness status.
4. Per-world nonpreemptive resource packing.
5. Joint renewable-resource conflict.
6. Nonanticipative shared-prefix inconsistency.
7. Strict local-event dispatch restriction.
8. Delayed physical information.
9. Additional unavoidable speculative expenditure.
10. Completion–charge incompatibility.
11. Observable termination versus evidence-ready completion.
12. Another independently justified explanation.
13. Unresolved cause.

A case may have several causes.

Do not force every gap into the same explanatory category.

## 48. Objective decomposition

For each substantive gap, compare where supported:

- Expected completion only.
- Expected acquisition expenditure only, under appropriate deadlines.
- Expected completion plus expenditure.
- Robust completion.
- Fixed-deadline least original acquisition expenditure.
- Least-charge relaxed acquisition expenditure.

This is essential for identifying whether the new mechanism addresses the actual objective loss.

Do not assume that exact optimization of X5 proves every remaining objective gap is a cross-world deadline-feasibility gap.

---

# PART VIII — MANDATORY NEW THREE-OPERATION WITNESS

## 49. Central analytical witness

Implement and independently reproduce the following model.

Two worlds:

\[
p_A=\frac13,\qquad p_B=\frac23.
\]

One renewable resource pool of capacity two.

| Operation | Duration A | Duration B | Demand | Charge |
|---|---:|---:|---:|---:|
| Observation H | 1 | 2 | 1 | 1 |
| Common operation J | 2 | 2 | 2 | 1 |
| Private operation K | 1 | 1 | 1 | 1 |

Operation K depends on J.

Mandatory sets:

\[
M_A=\{H,J,K\},
\]

\[
M_B=\{H,J\}.
\]

H is mandatory and distinguishes the worlds through completion timing.

Discretionary operations are noninformative.

The shared irreversible budget permits all three identities.

Objective:

\[
J(\pi)=\mathbb E[T^\pi]+\mathbb E[c(P^\pi)].
\]

Use timed dispatch for the principal witness.

Verify the precise physical semantics in the supplied diagnostics.

## 50. Retained relaxed solution

For target deadlines:

\[
D=(3,4),
\]

the normalized earliest distinguishing observation occurs at time one.

The current least-acquisition rule allows:

```text
World A paid identities: H, J, K

World B paid identities: H, J
```

The existing relaxation accepts:

```text
RELAXATION_FEASIBLE
```

Its estimated objective is:

\[
\frac13(3)+\frac23(4)
+
\frac13(3)+\frac23(2)
=6.
\]

The existing X hierarchy gives:

| Method | Bound |
|---|---:|
| X0 | \(14/3\) |
| X1 | \(16/3\) |
| X2 | \(17/3\) |
| X3 | 6 |
| X4 | 6 |
| X5 | 6 |
| X6 | 6 |

The X5 deadline vector is attained within the relaxation.

The deadline vector is also feasible in the original physical problem.

However, its relaxed charge estimate is not attainable at those deadlines.

## 51. Original physical obstruction

To complete World A by time three:

- J must start at zero.
- J occupies both resource units until time two.
- H cannot execute while J is running.
- H must start at time two.
- The earliest actual distinction occurs at time three.
- K must start by time two.

At time two, the worlds remain indistinguishable.

Therefore, any original policy meeting \(D=(3,4)\) must purchase K in World B as well.

This is an additional irreversible acquisition forced by original resource contention.

The normalized information calendar does not capture it.

## 52. Verified original policies

### Policy 1 — Complete J first

```text
Completion vector: (3,4)

World A paid: H,J,K
World B paid: H,J,K

Expected charge: 3

Objective: 20/3
```

### Policy 2 — Observe first

```text
Completion vector: (4,4)

World A paid: H,J,K
World B paid: H,J

Expected charge: 7/3

Objective: 19/3
```

Both policies pass original physical replay.

The independent original optimum is:

\[
OPT=\frac{19}{3}.
\]

Current relaxation gap:

\[
OPT-L_{X6}=\frac13.
\]

## 53. Stronger analytical theorem to investigate

Do not stop at reproducing the single deadline vector \(D=(3,4)\).

Investigate the following stronger implication:

\[
T_A<4
\quad\Longrightarrow\quad
K\in P_B.
\]

The reasoning should consider both possible resource orders.

If H precedes J in World A, H requires at least one unit of time, J requires two, and K requires one after J. Thus World A cannot finish before four.

If J precedes H, a policy avoiding K in World B must wait until actual distinguishing information arrives before starting K in World A. That also prevents World A from completing before four.

Prove the implication rigorously under the stated model.

The resulting joint objective cut is:

\[
T_A\geq4
\quad\lor\quad
K\in P_B.
\]

This should yield an exact lower bound of \(19/3\) when combined with the valid individual completion floors and unavoidable mandatory charges.

Investigate whether a compact certificate can prove this without solving the complete original policy problem.

If successful, this witness should become the principal demonstration of the Phase 3 methodology.

---

# PART IX — NEW THEORY: DEADLINE-CONDITIONED INFORMATION SEPARATION

## 54. Mathematical objective

Let:

\[
\delta^0(w,v)
\]

be normalized earliest observable separation.

Let:

\[
\delta^\pi(w,v)
\]

be actual first observable separation under a feasible original policy.

The existing supported normalization establishes a necessary earliest-information relationship.

Investigate stronger deadline-conditioned lower bounds:

\[
\delta^\pi(w,v)
\geq
\underline\delta_{wv}(D)
\geq
\delta^0(w,v).
\]

The goal is to derive \(\underline\delta_{wv}(D)\) from original physical constraints that every policy meeting \(D\) must satisfy.

This is the principal new theorem candidate.

## 55. Define actual separation carefully

Actual separation may arise through:

- Differing observation outcomes.
- Differing completion times.
- Survival information.
- Observable release events.
- Other supported physical observations.

It must not arise merely because a hidden-world-dependent scheduler chose different actions.

The first differing action requires an earlier or simultaneous legitimate observable distinction.

Noninformative discretionary execution must not be treated as exogenous information.

Optional noninformative work may create dispatch opportunities, but that is a separate phenomenon from generating world-distinguishing observations.

Maintain this distinction.

## 56. Distinguishing observation candidates

For worlds \(w,v\), define a set \(H_{wv}\) containing every supported mandatory physical observation that could provide their first legitimate distinction.

For each candidate observation \(h\), determine:

- Whether its outcome differs.
- Whether its processing duration differs.
- Whether its release can be observed differently.
- Whether an earlier observation may already distinguish the worlds.
- Whether the observation must have a common causal launch before separation.

A separation lower bound must account for every possible first distinguishing event.

Omitting an earlier legitimate information channel can produce an invalid lower bound.

Start with the supported model having:

- No exogenous distinguishing release events.
- Mandatory distinguishing observations.
- Start-independent durations and outcomes.
- Noninformative discretionary work.
- Timed or otherwise precisely specified dispatch.

Extend only after proving the base result.

## 57. Necessary original observation start bounds

For a mandatory observation \(h\), define:

\[
e^D_{w,h}
\]

as a certified necessary earliest original start among all policies meeting \(D\).

It is not the earliest start observed in one heuristic schedule.

It is not the normalized start unless normalization establishes the required original lower-bound direction.

Potential sources include:

- Physical releases.
- Necessary predecessor completion.
- Valid transferred latest starts of other operations.
- Resource-disjunctive order deductions.
- Complete resource-window feasibility queries.
- Independently justified cumulative propagation.

Every deduction must be necessary for all original feasible policies satisfying the stated conditioning assumptions.

## 58. Candidate separation formula

When the first distinction comes from a mandatory observation with a common causal launch, investigate:

\[
\underline\delta_{wv}(D)
=
\min_{h\in H_{wv}}
\left[
\max(e^D_{w,h},e^D_{v,h})
+
\min(p_{w,h},p_{v,h})
\right].
\]

The candidate is appropriate only when the set of possible first distinguishing events is complete and the duration expression correctly characterizes earliest distinction.

For differing durations, survival may distinguish at the earlier completion.

For equal durations but differing outcomes, the shared completion date may distinguish.

For observable releases or other information channels, include the corresponding valid lower bounds.

Prove a precise theorem.

Do not use the formula indiscriminately.

## 59. Common-launch proof

Suppose the first distinction between \(w,v\) is caused by observation \(h\).

Establish why its launch must be common if it occurred before the first distinguishing event.

Then prove that its common launch cannot precede either applicable world-specific necessary earliest start.

Consequently:

\[
s_h^\pi\geq
\max(e_{w,h}^D,e_{v,h}^D).
\]

Combine this with the earliest distinguishing event duration.

If the actual first distinction could occur at a release before the launch, explicitly account for that alternative.

If \(H_{wv}\) is empty, determine whether the worlds are permanently indistinguishable or whether the model is outside the supported information contract.

## 60. Permanent indistinguishability

Handle:

\[
\delta^\pi(w,v)=+\infty.
\]

This may imply permanent common acquisitions for differing obligations.

Do not introduce arbitrary finite surrogate dates.

If permanent indistinguishability is proved, use exact infinity semantics.

If it is merely unresolved, return an appropriate unknown or unsupported status.

---

# PART X — RESOURCE ORDERING AND OBSERVATION DELAY

## 61. Basic disjunctive resource-order rule

Suppose a necessary operation \(i\) and mandatory observation \(h\) cannot overlap because, for some resource pool \(r\),

\[
a_{ir}+a_{hr}>\kappa_r.
\]

Then a feasible nonpreemptive physical schedule must satisfy:

\[
i\prec h
\quad\lor\quad
h\prec i.
\]

Suppose:

\[
e_h+p_h>q_i.
\]

Then the ordering \(h\prec i\) cannot satisfy the necessary latest start of \(i\).

Therefore:

\[
i\prec h.
\]

Consequently:

\[
s_h\geq e_i+p_i.
\]

Prove the exact rule and its scope.

This is established disjunctive resource reasoning.

Do not claim the ordering rule itself is novel.

The potential contribution lies in propagating its necessary physical information delays into additional cross-world acquisition obligations.

## 62. Complementary ordering rules

Investigate valid deductions such as:

\[
e_i+p_i>q_h
\]

which can force the reverse ordering.

If both orderings are impossible, certify deadline infeasibility.

If neither ordering is excluded, do not select one as necessary merely because a heuristic schedule uses it.

For every deduction, record:

- Required operation presence.
- World.
- Resource pool.
- Demands and capacity.
- Current start windows.
- Excluded ordering.
- Exact inequality proving exclusion.
- Derived precedence or earliest-start bound.

## 63. Multiple-resource extension

Two operations may be mutually incompatible because of any one simultaneously required resource.

Use the original demand vectors.

Do not aggregate resources into one scalar capacity without proof.

Investigate whether several resource-order deductions can jointly produce stronger observation earliest bounds.

Keep each deduction independently verifiable.

## 64. Stronger group-based observation delay

The pairwise rule may be weak when observation delay is forced by a collection of operations rather than one operation.

Investigate a limited stronger mechanism using:

- Compulsory resource profiles.
- Complete energetic reasoning.
- Established cumulative start-window propagation.
- Edge-finding.
- Necessary nonpreemptive packing.
- Fixed-query physical infeasibility tests.

For example, to prove:

\[
s_{w,h}\geq a,
\]

test whether adding a strict constraint:

\[
s_{w,h}<a
\]

contradicts necessary original physical constraints.

An independently proved infeasibility result can justify the earliest-start bound.

A time-limited search failing to find such a schedule cannot justify it.

## 65. Scope of stronger resource oracles

Distinguish:

- Ordinary mandatory-work deterministic oracle.
- Information-forced necessary-window oracle.
- Pairwise shared-prefix oracle.
- Complete original reference.

The stronger the oracle, the more expensive it may become.

Do not solve the entire original problem for every query and describe the result as a scalable new relaxation.

A complete original reference is useful for validation, but differentiated algorithmic value must come from a smaller necessary problem or compact proof structure.

---

# PART XI — NEW THEORY: RESOURCE-INDUCED ACQUISITION FORCING

## 66. Candidate forcing theorem

Suppose a valid conditioned separation bound has been established:

\[
\delta^\pi(w,v)\geq
\underline\delta_{wv}(D)
\]

for all original feasible policies meeting \(D\).

Consider an identity \(o\in M_v\).

Its required physical launch satisfies:

\[
s^\pi_{v,o}\leq D_v-\ell_v(o).
\]

If:

\[
D_v-\ell_v(o)
<
\underline\delta_{wv}(D),
\]

then every original feasible policy meeting \(D\) must acquire \(o\) in world \(w\), with a common launch before distinction.

Therefore:

\[
o\in P_w^\pi
\]

and:

\[
s^\pi_{w,o}
\leq
D_v-\ell_v(o).
\]

Prove this theorem precisely.

Preserve equality semantics.

At equality with the earliest possible distinguishing event, a world-specific dispatch may be legal.

The strict inequality must not be weakened.

## 67. Strengthened necessary acquisition sets

Define the new necessary acquisition set:

\[
P_w^{+}(D)
\]

as the existing mandatory and information-forced physical identities plus any additional identities proved necessary through capacity-conditioned separation.

Establish:

\[
P_w^{D}\subseteq P_w^{+}(D)
\subseteq P_w^\pi
\]

for every feasible original policy meeting \(D\).

Only claim equality with a true least original paid set if separately proved.

The new set is generally a necessary subset of original purchases.

It need not characterize all original necessary purchases.

## 68. Strengthened budget conditions

For every irreversible coordinate:

\[
B_j\geq
\max_w c_j(P_w^{+}(D))
\]

is a necessary condition for original deadline feasibility.

If the strengthened necessary acquisitions exceed the original budget, issue a valid deadline infeasibility certificate.

This can expose information-capacity-budget conflicts absent from the current W3 relaxation.

## 69. Strengthened expected acquisition lower bound

For a feasible original policy satisfying \(D\):

\[
\mathbb E[c(P^\pi)]
\geq
\sum_wp_wc(P_w^{+}(D)).
\]

This should improve the deadline-dependent expected charge estimate.

However, it is a conditional statement.

Do not use the right-hand side derived for one arbitrary deadline vector as an unconditional bound for policies with different completion times.

The expected optimization must account for its conditioning deadlines.

## 70. Additional physical start windows

Every newly forced identity may create another valid necessary latest start.

Add its original physical predecessors where required.

Propagate:

- Mandatory presence.
- Physical predecessor presence.
- Artifact acquisition and adoption identities.
- Necessary earliest starts.
- Necessary latest starts.
- Irreversible charges.
- Renewable-resource demands.

Do not duplicate acquisition charges for one physical identity appearing through several obligations.

Do not treat adoption of one artifact as a new physical purchase unless the original contract explicitly charges it.

---

# PART XII — INFORMATION–CAPACITY FEEDBACK PROPAGATION

## 71. Principal algorithmic framework

Investigate a sound propagation hierarchy.

### S0 — Normalized information

Use the existing:

\[
\delta^0(w,v).
\]

### S1 — Resource-conditioned observation starts

Use necessary disjunctive resource-order deductions.

### S2 — Stronger separation bounds

Convert necessary original observation start bounds into valid lower bounds on actual distinction.

### S3 — Additional acquisition forcing

Use strengthened separation bounds to infer new necessary physical identities and launch windows.

### S4 — Updated resource and budget constraints

Apply ordinary and complete information-aware resource reasoning to the strengthened necessary sets.

### S5 — Repeated justified propagation

Repeat the process where new deductions are available.

These names are provisional.

Use a coherent implementation and report actual method boundaries.

## 72. Inductive soundness proof

Every propagation round should preserve the following invariant:

> All retained necessary presence, timing, ordering, information, budget, and resource constraints hold for every original feasible policy satisfying the conditioning deadline vector.

Prove the invariant by induction.

For each rule:

1. Identify its premises.
2. Establish that the premises hold for every relevant original policy.
3. Prove the conclusion.
4. Add the conclusion without assuming the desired final result.

This prevents circular reasoning.

## 73. Avoid circular acquisition–information deductions

A potentially invalid procedure would be:

1. Assume that an extra acquisition is necessary.
2. Use it to delay an observation.
3. Use the delayed observation to justify the original assumed acquisition.

Do not allow this circularity.

Every new forced acquisition must be justified using previously established necessary premises.

For certificates, use an explicit dependency DAG or ordered proof trace.

Every premise must be independently reconstructable.

If a mutually dependent group of conclusions can be derived jointly, prove the joint argument rather than accepting cyclic self-support.

## 74. Separation bounds need not form the original information tree

Deadline-conditioned pairwise lower bounds are not automatically exact pairwise separation times of one common information calendar.

Do not simply replace the existing tree split dates with them and rerun the exact normal-form optimizer.

Initially use safe pairwise forcing implications.

Investigate whether additional sound closure is possible.

Actual first-separation times satisfy the progressive-history relation:

\[
\delta^\pi(w,v)
\geq
\min(
\delta^\pi(w,u),
\delta^\pi(u,v)
).
\]

If valid lower bounds are known for the two right-hand pairs, this may justify a stronger lower bound for the left-hand pair.

Investigate a max–min closure over necessary separation bounds.

Prove its validity.

Even if such a closure produces a tree-representable lower-bound relation, do not claim it equals an actual physical information calendar.

## 75. Convergence and complexity

The set of necessary physical acquisitions is finite.

However, continuously tightened rational start-window values may undergo many changes.

Do not claim finite convergence of the entire propagation process merely because the paid sets are finite.

Investigate:

- Monotone deductions.
- Finite operation-presence changes.
- Finite ordering changes.
- Bounds on distinct separation updates.
- Cycle detection.
- Infeasibility from contradictory precedence.
- Rational bit growth.
- Certificate size.
- Computational complexity.

A bounded number of sound propagation rounds is acceptable.

Report such a method as bounded propagation, not as a complete fixed-point solver.

If a meaningful finite convergence theorem exists for a restricted subclass, investigate it.

## 76. Deadline monotonicity

When deadlines become looser, the original feasible policy set becomes larger.

Therefore, the strongest true necessary observation-delay bound cannot become stronger merely because the deadline target is relaxed.

However, a heuristic or incomplete deduction algorithm may behave irregularly across queries.

If the new relaxation will be used in a monotone scalar search or conflict optimizer, prove the monotonicity required by that algorithm.

Do not assume it automatically follows from each individual inference being sound.

A bounded algorithm may remain a sound fixed-query oracle without being a complete monotone parametric optimizer.

Keep those claims separate.

---

# PART XIII — JOINT DEADLINE–CHARGE CONFLICT THEORY

## 77. Main limitation of current expected conflicts

The current expected-objective conflicts primarily have the form:

\[
\bigvee_{w\in C} T_w>D_w.
\]

They prove that some deadline must be violated.

But the new three-operation witness has an original-feasible deadline vector.

Its difficulty is additional compulsory acquisition cost.

Therefore, investigate richer conflict statements.

## 78. Deadline-conditioned acquisition implications

A suitable fundamental constraint is:

\[
\left(\bigwedge_{w\in C} T_w\leq D_w\right)
\Longrightarrow
z_{v,o}=1,
\]

where:

\[
z_{v,o}=
\begin{cases}
1,&o\text{ is acquired in world }v,\\
0,&\text{otherwise}.
\end{cases}
\]

Equivalently:

\[
\left(\bigvee_{w\in C} T_w>D_w\right)
\lor
z_{v,o}=1.
\]

This preserves the connection between deadlines and irreversible physical purchases.

Investigate deriving such constraints from:

- Resource ordering.
- Conditioned observation delay.
- Conditioned separation.
- Necessary original starts.
- Shared-prefix nonanticipativity.

## 79. Joint deadline-and-charge conflict

Let \(K_w\) be an expenditure target.

A candidate generalized conflict is:

\[
\left(\bigvee_{w\in C}T_w>D_w\right)
\lor
\left(\bigvee_{v\in V}c(P_v)>K_v\right).
\]

This establishes that all selected deadline and expenditure targets cannot hold simultaneously.

The deadline-world set \(C\) and expenditure-world set \(V\) need not be identical.

A deadline in one world can force expenditure in another.

This cross-world asymmetry is central to the research.

## 80. Vector-budget and identity-specific conflicts

Investigate whether identity-level implications are stronger or more useful than aggregate charge inequalities.

An extra identity may contribute differently to:

- Global budget.
- Per-actor budget.
- Tool-specific cost.
- Multiple irreversible resource coordinates.

For each world and coordinate:

\[
c_j(P_w)\geq
\sum_o c_j(o)z_{w,o}.
\]

Under the declared additive charge contract, use the exact identity accounting.

Do not double count the same identity across different conflict certificates.

## 81. Strict threshold and boundary correctness

The current information semantics are sensitive to exact equality.

A fixed query proving:

\[
T_A\leq3\Longrightarrow z_{B,K}=1
\]

does not automatically prove:

\[
T_A<4\Longrightarrow z_{B,K}=1.
\]

The latter requires a stronger analytical or parametric argument.

Investigate both.

Do not replace a strict condition by a stronger non-strict statement without proof.

If using closure of a strict disjunction to obtain a lower bound, disclose the relaxation.

For exact optimization claims, prove the appropriate boundary semantics.

## 82. Conflict-core reduction

Investigate whether the full deadline vector used in a deduction can be reduced to a smaller world subset.

For a conflict:

\[
\bigwedge_{w\in C}T_w\leq D_w
\Longrightarrow z_{v,o}=1,
\]

a reduced core must remain valid after removing other deadline conditions.

Use independently justified proof dependencies.

Do not remove a deadline merely because its world does not appear in the final resource interval.

An original necessary window may depend on several world deadlines.

A sufficient conflict core is acceptable.

Do not call it minimal unless minimality is established.

## 83. Joint infeasibility certificates

A joint certificate should bind:

- Original model.
- External query.
- Conditioning deadline vector or subset.
- Target acquisition or expenditure condition.
- Original resource assumptions.
- Necessary identity-presence premises.
- Valid original start windows.
- Resource-order deductions.
- Observation-delay deductions.
- Separation bound.
- Nonanticipative forcing implication.
- Final conflict statement.

The independent checker must reconstruct the complete logical chain.

A serialized claim that a particular world must pay an identity is not a certificate without supporting premises.

---

# PART XIV — STRONGER EXPECTED-OBJECTIVE OPTIMIZATION

## 84. Proposed new hierarchy

Extend the existing X0–X6 hierarchy with a coherent set of new levels.

Suggested conceptual levels:

```text
X7:
Capacity-conditioned necessary acquisitions.

X8:
Joint deadline–acquisition or deadline–charge conflicts.

X9:
Combined conflict optimization with exact identity accounting.

X10:
Selected scenario-group joint objective bounds.

X11:
Combined strongest independently justified relaxation.
```

These names are provisional.

Avoid artificial levels that do not produce mathematically distinct bounds.

Every level must have a precise definition, proof, and comparison against its predecessors.

## 85. Expected optimization master

Investigate a master relaxation with:

- World completion variables \(T_w\).
- Necessary paid-identity indicators \(z_{w,o}\).
- Original mandatory presence.
- Original normalized acquisition requirements.
- Conditioned acquisition implications.
- World-subset deadline conflicts.
- Joint deadline-charge conflicts.
- Shared pathwise irreversible caps.
- Valid resource-derived lower bounds.

Objective:

\[
\min
\left[
\sum_wp_wT_w+
\lambda\sum_wp_w\sum_o c(o)z_{w,o}
\right].
\]

This is a candidate stronger necessary relaxation.

It need not represent all original physical scheduling constraints.

Its value is a valid original lower bound only if every feasible original policy maps to a feasible master solution with the same or a weaker objective.

Prove that mapping.

## 86. Exact rational master semantics

Use exact rational constraints or a justified exact encoding wherever possible.

If using mixed-integer or SMT optimization:

- Distinguish incumbent from lower bound.
- Preserve strict inequalities.
- Preserve rational thresholds.
- Handle unbounded completion variables.
- Handle finite charge choices.
- Bind the objective identity.
- Report solver limits.
- Independently verify any claimed exact optimum.

Do not interpret an arbitrary feasible master point as an original lower bound.

A valid relaxation lower bound must come from certified master optimization or another rigorous argument.

## 87. Cut-generation method

Investigate the following research procedure:

1. Solve the existing expected master relaxation.
2. Inspect its candidate completion and paid-identity choices.
3. Run the capacity-conditioned information oracle.
4. Derive any violated necessary acquisition or resource constraint.
5. Independently verify the new cut.
6. Add the cut to the master.
7. Repeat under a declared computation limit.

If no new cut is found, distinguish:

- Relaxation optimum established.
- Oracle found no contradiction.
- Original physical feasibility established.
- Search stalled.
- Computational limit.

Absence of a discovered cut does not establish original feasibility.

## 88. Avoid double-counted expenditure

Several conflict certificates may force the same physical identity.

The master should represent it once using its acquisition indicator.

Do not sum independent acquisition penalties if the same purchase can satisfy several conflicts.

Similarly, overlapping deadline conflicts may be resolved by one common delay.

Use joint optimization or prove an additive decomposition before summing penalties.

## 89. Joint completion–charge trade-offs

For each significant witness, report the relevant frontier:

\[
\left(
\mathbb E[T],
\mathbb E[c(P)]
\right).
\]

Where tractable, obtain the independently exact original nondominated frontier.

Compare:

- Capacity-free normal-form frontier.
- Existing X6 relaxation.
- New conditioned-acquisition relaxation.
- New joint-conflict relaxation.
- Original physical reference frontier.

This should demonstrate the actual missing structural relationship.

An improvement in a single weighted objective can conceal different trade-offs.

## 90. Expenditure-weight sensitivity

For selected models, evaluate multiple nonnegative rational values of \(\lambda\).

Include:

```text
0
Small positive weight
Moderate weight
Large weight
Exact transition weights where derived
```

For the three-operation witness, investigate the weight at which early speculative execution and later cheap execution exchange optimality.

Do not assume that only \(\lambda=1\) is informative.

A mathematically characterized trade-off transition can strengthen the theoretical contribution.

## 91. Complexity boundaries

The earlier binding expected-objective hardness remains relevant.

Do not claim general polynomial optimization merely because the new fixed-query deductions are polynomial.

Separately analyze:

- Cost of one deduction.
- Cost of one conditioned-separation query.
- Cost of one propagation round.
- Number of generated conflicts.
- Master optimization complexity.
- Fixed-world or restricted-family complexity.
- Overall algorithmic complexity.
- Certificate verification complexity.

A polynomial-time fixed-query oracle can be part of an NP-hard optimization problem.

Maintain this distinction.

---

# PART XV — PAIRWISE AND SCENARIO-GROUP RELAXATIONS

## 92. Role of pairwise shared-prefix reasoning

The Additional Phase 2 handoff proposed pairwise shared-prefix coupling.

Retain this as a supporting approach.

Its purpose is to determine whether joint physical consistency between selected worlds produces useful additional necessary constraints.

It must not displace the principal conditioned-information acquisition theorem.

Generic restoration of nonanticipativity within scenario groups is established stochastic optimization methodology.

The new contribution must be more specific than coupling pairs of worlds.

## 93. Pairwise shared-prefix physical model

For worlds \(w,v\), retain where relevant:

- Common launches before legitimate actual distinction.
- Joint original physical readiness.
- Mandatory observation start decisions.
- World-dependent observation durations.
- Actual survival and outcome distinctions.
- Resource use in both worlds.
- Paid physical identities.
- Original global and actor budgets.
- Running operations that cross the information boundary.
- Remaining operation durations.
- Physical predecessors.
- Necessary suffix windows.
- Artifact and guard constraints.

Do not assume normalized separation is an actual observable event.

If the pairwise relaxation intentionally permits worlds to act independently after the normalized lower-bound date, explicitly identify this as a weaker necessary relaxation.

Do not call it exact pairwise original physical feasibility.

## 94. Restricting the supported world set

When constructing a scenario-group subproblem, prove that restriction to the selected worlds preserves a valid relaxation relationship.

The restricted problem may:

- Remove obligations from excluded worlds.
- Remove nonanticipativity constraints involving excluded worlds.
- Remove some budget protection requirements.
- Provide stronger information by eliminating possibilities.

These are generally relaxations if formulated carefully.

But preserving original mandatory observation semantics and operation legality requires explicit justification.

Do not silently create a different physical model.

## 95. Probability accounting

For a scenario subset \(C\), define a weighted subproblem lower bound:

\[
L_C\leq
\sum_{w\in C}p_wJ_w(\pi)
\]

for every feasible original policy.

Use the original unnormalized masses within this expression.

If the subproblem normalizes probabilities, rescale its objective appropriately.

Do not confuse conditional expected cost with the subset's contribution to the full expected cost.

## 96. Combining disjoint groups

If groups form a disjoint partition, valid group lower bounds can be summed.

For groups \(C_1,\ldots,C_k\):

\[
J(\pi)\geq
\sum_{i=1}^k L_{C_i}.
\]

Include any remaining ungrouped worlds through valid individual bounds.

Prove the precise aggregation.

## 97. Combining overlapping groups

For nonnegative per-world objective contributions, investigate fractional group packing:

\[
\alpha_C\geq0,
\]

\[
\sum_{C\ni w}\alpha_C\leq1.
\]

Then a valid lower bound may be:

\[
J(\pi)\geq
\sum_C\alpha_C L_C.
\]

For stronger accounting, first subtract justified worldwise baseline contributions.

Let:

\[
J_w(\pi)\geq f_w.
\]

Use group excess bounds:

\[
L_C-\sum_{w\in C}p_wf_w.
\]

Then combine nonnegative excess contributions without double counting.

This may handle baseline effects more cleanly.

Prove every aggregation condition, especially where objective terms may be negative.

## 98. Existing exploratory group result

The independent planner tested 24 timed models containing more than two worlds.

Results:

```text
Strict improvements over X6: 4

Improvements involving substantive gaps: 2

Substantive gaps closed: 2

Known-optimum violations: 0 observed
```

This is exploratory post-hoc evidence.

It does not establish differentiated originality or prospective generalization.

Reproduce it before extending it.

## 99. Avoid trivial exactness

Of the 29 substantive gap models, 18 contain only two worlds.

A complete two-world original reference solves the complete original problem on those cases.

Do not classify this as evidence that a scalable pairwise relaxation closes the gap.

Report separately:

- Entire-original-problem reference.
- Proper scenario subset.
- Partial shared-prefix relaxation.
- Pairwise necessary constraints.
- Larger-world scalability.

For demonstrating meaningful decomposition, prioritize models containing at least three or four worlds.

---

# PART XVI — INDEPENDENT ORIGINAL REFERENCES

## 100. Primary reference requirement

The new theory concerns joint original deadline and acquisition cost.

Therefore, strengthen the independent reference accordingly.

It must be able to answer, within its supported scope:

> Is there an original causal policy that satisfies both these world deadlines and these acquisition or expenditure restrictions?

This is more directly relevant than computing a pure robust optimum.

## 101. Required reference query modes

Support as many of the following as can be faithfully represented:

1. Original deadline feasibility.
2. Deadline feasibility with one identity forbidden in one world.
3. Deadline feasibility with specified required paid identities.
4. Deadline feasibility with world-specific expenditure caps.
5. Minimum expected original charge under a fixed deadline vector.
6. Expected completion plus expenditure optimization.
7. Pure expected completion optimization.
8. Pure robust completion optimization.
9. Strict objective-below feasibility.
10. Actual separation earlier than a tested date.
11. Observation launch earlier than a tested bound.

Explicitly reject unsupported semantics.

## 102. Independent physical SMT model

Extend the existing exact-real SMT comparator where necessary.

Represent independently:

- Original physical start variables.
- Optional execution indicators.
- World-dependent mandatory observation durations.
- Observable outcomes.
- Completion and survival events.
- First legitimate world distinction.
- Original nonanticipativity.
- Cumulative resource constraints.
- Precedence.
- Physical releases.
- Guards.
- Artifact adoption.
- Irreversible charges.
- Pathwise caps.
- Completion deadlines.

Do not define feasibility using the proposed conditioned-separation or additional-acquisition theorem.

That would make the reference circular.

## 103. Avoid circular information leakage

Ensure that earlier observation starts cannot differ merely because the realized worlds differ.

The first divergence of actions must be justified by an earlier or simultaneous legitimate observation difference.

A future different completion caused by an already illegal action must not retroactively justify that action.

Preserve simultaneous event batching and observation-before-dispatch equality.

This is mandatory for every new reference and symbolic check.

## 104. Strict objective-below validation

For a retained candidate optimum \(V\), independently test:

\[
J<V.
\]

If this query is UNSAT and a verified feasible policy attains \(V\), exact optimality is established within the encoded original contract.

Prefer this to checking an arbitrary epsilon below the alleged optimum.

An epsilon test can leave an unresolved interval.

Preserve exact rational arithmetic.

## 105. Fixed-deadline minimum acquisition reference

This is particularly important.

Given \(D\), compute or bound:

\[
C_{\mathrm{orig}}^{\min}(D)
=
\min_{\pi:T^\pi\leq D}
\mathbb E[c(P^\pi)].
\]

Compare against:

\[
C_{\mathrm{NF}}^{\min}(D)
\]

and:

\[
C_{\mathrm{conditioned}}^{LB}(D).
\]

Investigate whether the new conditioned-separation theorem captures a meaningful fraction of the gap:

\[
C_{\mathrm{orig}}^{\min}(D)
-
C_{\mathrm{NF}}^{\min}(D).
\]

This measurement is more directly aligned with the new scientific objective than total robust completion improvement.

## 106. Original-policy replay

Every SAT assignment, feasible incumbent, or exact reference policy must pass independent original replay.

Verify:

- All supported worlds.
- Common action choices before distinction.
- Original physical timing.
- Original event semantics.
- Resource capacities.
- All irreversible coordinates.
- Mandatory obligations.
- Artifact identities.
- Actual observed histories.
- Physical completion.
- Observable termination where required.
- Correct objective value.

A satisfying assignment that fails replay indicates a reference or semantic mismatch.

Investigate it.

---

# PART XVII — ADDITIONAL MATHEMATICAL OPPORTUNITIES

## 107. Recognizable exactness subclass

After the principal conditioned-separation theorem is progressing, investigate whether it becomes exact in a meaningful restricted family.

Potential scope:

- Two or a fixed small number of worlds.
- One mandatory distinguishing observation.
- One or a few blocking mandatory operations.
- One renewable resource pool.
- Nonpreemptive operations.
- Stable physical acquisition identities.
- Restricted precedence.
- Fixed charge vectors.
- Timing-based information.
- No optional informative sensing.

The aim is to derive a recognizable structural class in which the joint deadline-charge frontier can be characterized without solving general contingent scheduling.

Do not present the trivial condition:

> The relaxation is exact whenever a matching original policy is found.

That observation is already established.

## 108. Parametric conditioned-separation structure

Investigate whether the new resource-order implications change at a finite set of deadline thresholds.

For example:

\[
e_h+p_h>q_i(D)
\]

may become true or false at exact affine boundary dates.

This could create new deadline-conditioned acquisition regions.

If a finite exact scalar or low-dimensional characterization follows naturally, investigate it.

Possible candidates:

- Resource-order transition dates.
- Conditioned observation start thresholds.
- Conditioned separation thresholds.
- Additional acquisition-removal dates.
- Joint deadline-charge frontier transitions.

Do not automatically assume Theorem P's existing candidate characterization remains complete after adding new deductions.

Any exactness extension requires a new proof.

## 109. Distinguish algorithmic weakness from intrinsic relaxation weakness

Construct examples where:

- Current X6 fails.
- Conditioned resource-order forcing succeeds.
- Stronger cumulative observation-delay reasoning is necessary.
- Pairwise coupling succeeds but individual-world deductions fail.
- All proposed necessary conditions still fail.
- Strict local-event semantics create a separate gap.
- Intrinsic nonpreemptive packing creates a separate gap.

A useful scientific result may characterize which obstruction remains after the new methodology.

## 110. Preserve optional-information complexity results

Reverify the existing optional-information strong NP-completeness result and supporting obligation-union characterization.

Do not reopen general adaptive optional sensing.

The current research phase concerns mandatory physical information delayed by renewable contention.

Optional sensing remains a supporting complexity boundary, not the principal development task.

---

# PART XVIII — PARAMETER-SYMBOLIC FALSIFICATION

## 111. Symbolic research objective

The new inference chain must be challenged independently.

Do not rely only on finite numerical benchmark agreement.

Use exact-real symbolic verification for small fixed structures where tractable.

## 112. Required symbolic properties

Search for counterexamples to the following.

### V11 — Resource-order deduction

A physically feasible schedule violates the resource order proved necessary from its start windows.

### V12 — Observation earliest-start necessity

A feasible original policy launches an observation before the derived necessary earliest start.

### V13 — Conditioned separation

A feasible original policy distinguishes two worlds before the certified separation lower bound.

### V14 — Additional acquisition necessity

A feasible original policy meets the conditioning deadlines without purchasing a newly forced identity.

### V15 — Additional latest-start necessity

A newly forced acquisition is executed later than its certified original latest start.

### V16 — Iterative propagation soundness

A feasible original policy contradicts a conclusion obtained after several justified deduction rounds.

### V17 — Joint deadline-charge conflict

An original feasible policy violates all alternatives of an alleged necessary disjunction.

### V18 — Expected lower-bound soundness

A feasible original policy has objective strictly below the new relaxation's certified lower bound.

### V19 — Scenario-group aggregation

A feasible original policy contradicts a combined group lower bound.

### V20 — Monotonicity or exact frontier claim

A valid parameter assignment contradicts a claimed monotonicity or finite candidate characterization.

## 113. Symbolic parameters

Where tractable, vary symbolically:

- Positive processing durations.
- Observation duration asymmetry.
- Earliest starts.
- Deadlines.
- Resource windows.
- Separation-related dates.
- Operation presence.
- Nonnegative acquisition charges.
- Expenditure weights.
- World probabilities.
- Small enumerated resource demands.

Do not impose the target theorem as a premise.

Use independent physical feasibility constraints.

If nonlinear expressions require a different solver logic, report that fact.

## 114. Symbolic reporting

For every query, report:

```text
Structure identity
Distinct structural configuration
Symbolic parameter domains
Fixed assumptions
Number of variables
Independent physical encoding
Target theorem
SAT / UNSAT / UNKNOWN / TIMEOUT
Counterexample where available
Physical replay outcome
Scientific interpretation
```

Bounded symbolic checks do not replace general mathematical proofs.

A solver returning UNKNOWN does not establish correctness.

---

# PART XIX — REQUIRED BENCHMARK PROGRAM

## 115. Evaluation strategy

This phase should be more scientifically focused than the preceding two.

The user still requires diverse benchmarks and enough independent evidence.

However, avoid another enormous benchmark campaign that mainly repeats already-established results.

Prioritize:

- Structural difficulty.
- Meaningful information delays.
- Additional acquisition necessity.
- Joint completion–charge trade-offs.
- Independent exact comparisons.
- Strong standard baselines.
- Applicability outside deliberately constructed witnesses.

Keep development and confirmatory populations separate.

## 116. Population A — Analytical witnesses

Create approximately 20–30 genuinely distinct analytical models.

Include:

1. The mandatory three-operation deadline-charge witness.
2. Resource delay without additional acquisition.
3. Additional acquisition already forced by normalized information.
4. Resource-induced extra acquisition.
5. Resource-induced global-budget infeasibility.
6. Per-actor budget infeasibility.
7. Multiple distinguishing observations.
8. Alternative first distinguishing events.
9. Timing-only information.
10. Outcome-only information.
11. Survival distinction.
12. Simultaneous observation and dispatch.
13. Permanent indistinguishability.
14. Shared-resource blocking.
15. Dedicated observation negative control.
16. Non-unit resource demands.
17. Multiple simultaneous resource requirements.
18. Shared predecessor chains.
19. Acquisition cost trade-offs.
20. Zero acquisition-weight control.
21. Zero-charge dispatch-enabling operation.
22. Strict local-event counterexample.
23. Pairwise coupling improvement.
24. Pairwise relaxation insufficiency.
25. Nonpreemptive packing obstruction.
26. Circular inference negative control.

Every analytical example should have independently derived expected conclusions.

Do not rely only on random testing of the principal theorem.

## 117. Population B — Existing flexible reference regression

Re-evaluate all 140 retained flexible models.

Preserve:

- Original model identities.
- Original fingerprints.
- Retained robust optima.
- Retained expected optima.
- Current X0–X6 bounds.
- Exactness statuses.
- Original execution semantics.

Apply the corrected reference and verification contracts.

Report any changed results immediately.

## 118. Population C — Focused gap diagnosis

Use all:

```text
29 substantive expected gaps

10 small numerical residual gaps

6 retained robust relaxation gaps
```

For each case, establish as much as possible:

- Exact original deadline feasibility.
- Exact or bracketed least original charge at the relaxed deadlines.
- Current normalized least charge.
- Additional forced purchases.
- Necessary observation delay.
- Joint deadline-charge conflict.
- Local-event restriction.
- Resource-packing obstruction.
- New lower-bound value.
- Remaining gap.
- Computational cost.

This is a retrospective diagnostic population.

Do not use it as an untouched confirmatory population.

## 119. Population D — Fresh tiny independent references

Generate approximately 80–120 fresh small physical models.

Suggested sizes:

```text
Worlds: 2–4

Physical operations: 3–8

Resources: 1–3

Budget dimensions: 1–3
```

Prioritize original shared-resource observations and nontrivial acquisition choices.

Use independent exact references.

A substantial portion should have positive acquisition weights.

Include models with optional noninformative work relevant to dispatch.

If exact optimization exceeds limits, retain certified brackets.

Do not count unresolved cases as exact matches.

## 120. Population E — Development workload

Create approximately 40–60 development models.

Use them for:

- Selecting safe deduction rules.
- Improving observation-delay propagation.
- Conflict-core extraction.
- Cut-generation strategy.
- Scenario-group selection.
- Reference configuration.
- Computation limits.
- Certificate architecture.

Allow trial and error.

Preserve unsuccessful attempts.

Freeze the final method before running new confirmatory populations.

## 121. Population F — Fresh frozen interaction models

Create approximately 120–180 fresh models emphasizing information-capacity-charge interaction.

Use diverse families involving:

- Mandatory observations blocked by common work.
- Multiple possible distinguishing observations.
- Competing observation chains.
- Shared and dedicated observation pools.
- Mandatory operations with high resource demand.
- Private operations with tight latest starts.
- Overlapping private obligation sets.
- Information-forced extra purchases.
- Different acquisition-cost magnitudes.
- Binding global and actor budgets.
- Multiple progressive observation stages.
- Timing-dependent information.
- Nonanticipative common resource commitments.
- Resource-induced changes to information sufficiency.

Vary world count, operation count, resource count, probabilities, deadlines, and expenditure weights.

Use a balanced or fractional-factorial design rather than a huge repetitive Cartesian product.

## 122. Population G — Broader independently sampled models

Create approximately 60–100 fresh models from broader structural distributions.

Do not deliberately ensure that every model favors the new mechanism.

Include:

- Independent jobs.
- Chains.
- Fork-join graphs.
- Shared prefixes.
- Dense obligations.
- Sparse obligations.
- Multiple information-tree shapes.
- Early and late observations.
- Ordinary capacity bottlenecks.

This population is important for judging generalization outside the designed interaction families.

Report its results separately.

## 123. Required negative controls

Include a meaningful number of models where:

- Observation resources are dedicated and noninterfering.
- Capacity is ample.
- Observation delays do not force additional work.
- Every necessary acquisition is already identified by normalized information.
- The current X6 bound is already exact.
- Acquisition weight is zero.
- Resource ordering is ambiguous.
- An alternative observation distinguishes worlds earlier than the delayed observation.
- A proposed separation deduction would be invalid if one information channel were omitted.

These controls are necessary for validating mechanism-specific claims.

## 124. Population H — Historical original evaluation

Preserve all 348 original dispositions.

Prioritize the 57 positive-width stored physical intervals for new method evaluation.

Verify the eight archive-provenance-only records separately.

For the 25 unresolved larger-cohort intervals, investigate:

- Whether the new acquisition mechanism can apply.
- Whether the earlier bounds are already stronger.
- Whether the relevant expected objective is supported.
- Whether physical information delay exists.
- Whether the remaining gap is attributable to another cause.

Do not claim historical applicability improvements from easier translated models.

## 125. Population I — External derived scheduling workloads

Preserve all 96 existing PSPLIB-derived contingent overlays:

```text
48 previous dedicated observation overlays

48 newer shared-resource overlays
```

The previous phase improved only one lower bound in each population.

Retain this negative evidence.

Evaluate whether the new conditioned-acquisition mechanism strengthens them.

Do not begin another large external benchmark acquisition campaign.

A small additional prospectively frozen external overlay study is acceptable only if the existing evidence identifies a clear scientific deficiency that the new study addresses.

If introduced, retain all modifications and distinguish official deterministic data from constructed contingent overlays.

## 126. Population J — Symbolic structures

Target approximately 20–40 genuinely distinct fixed structures.

Include:

- Multiple possible distinguishing observations.
- Symbolic observation durations.
- Symbolic resource-order boundaries.
- Symbolic acquisition deadlines.
- Permanent indistinguishability.
- Joint deadline-charge conflicts.
- Several propagation rounds.
- Strict and non-strict equality controls.

Report distinct structure counts separately from solver invocation counts.

## 127. Population K — Scaling

Construct approximately 12–24 representative scaling layouts.

Investigate:

```text
Worlds: 4, 8, 16, 32, 64 where tractable

Physical identities: 8, 16, 32, 64, 128

Resource pools: 1, 2, 4

Budget coordinates: 1, 2, 4

Information topology:
Balanced, deep, wide, permanently indistinguishable blocks
```

Measure:

- Initial normalization.
- Necessary-window preparation.
- Resource-order propagation.
- Conditioned-separation computation.
- New acquisition deductions.
- Joint cut generation.
- Master optimization.
- Scenario-group overhead.
- Independent certificate verification.
- Original replay.
- Total verified computation time.

Do not claim original exact optimization at scales where only lower-bound propagation is performed.

---

# PART XX — REQUIRED BASELINES AND ABLATIONS

## 128. Principal comparison hierarchy

At minimum compare:

| Arm | Method |
|---|---|
| B0 | Existing normalized bound |
| B1 | Strong ordinary deterministic capacity reasoning |
| B2 | Additional Phase 1 information-capacity bound |
| B3 | Additional Phase 2 exact scalar and X6 expected bound |
| B4 | Pairwise deadline-only coupling |
| B5 | Ordinary stronger original resource-window propagation |
| B6 | Capacity-conditioned observation earliest-start bounds |
| B7 | Conditioned-separation additional acquisition forcing |
| B8 | Joint deadline-charge conflict relaxation |
| B9 | Selected scenario-group objective bounds |
| B10 | Combined proposed strongest relaxation |
| B11 | Independent original exact reference |

Not every arm applies to every objective.

Explicitly report unsupported and noncomparable arms.

The important question is whether the new structural mechanism provides strength beyond both ordinary resource propagation and generic scenario grouping.

## 129. Information-delay ablation

Compare:

```text
A:
Original normalized earliest separation.

B:
Original resource-window propagation,
without changing information bounds.

C:
Resource-conditioned information separation,
without additional acquisition propagation.

D:
Conditioned separation plus additional acquisition forcing.

E:
D plus iterative resource–information feedback.
```

This isolates the contribution of the new information mechanism.

If B explains nearly all gains, do not attribute them to additional acquisition forcing.

## 130. Joint-objective ablation

Compare:

- Deadline-only relaxation.
- Deadline-only plus pairwise coupling.
- Existing least-charge acquisition estimate.
- Conditioned least necessary charge.
- Identity-specific deadline-acquisition conflicts.
- Aggregate deadline-charge conflicts.
- Combined conflict optimization.
- Exact original deadline-conditioned expenditure.

For every strict improvement, identify which newly derived constraint produced it.

## 131. Pairwise and scenario-group ablation

Compare:

- No restored coupling.
- Pairwise shared-prefix consistency.
- Pairwise full restricted-support objective bound.
- Fixed scenario grouping.
- Optimization-driven group selection.
- Conditioned acquisition propagation without grouping.
- Combined grouping and conditioned acquisition propagation.

Match computational budgets.

A method that solves the entire original two-world instance is not a fair scalable relaxation comparison.

## 132. Oracle-strength ablation

Investigate:

- Cheap disjunctive ordering only.
- Compulsory-profile propagation.
- Complete energetic reasoning.
- Stronger bounded cumulative query.
- Pairwise shared-prefix reference.
- Full original reference.

Determine the computational price of stronger separation bounds.

A useful cheap structural deduction may be preferable to an expensive exact oracle if it captures most of the same improvement.

---

# PART XXI — EXPERIMENTAL METRICS

## 133. Principal mathematical metrics

Report:

- Number of valid resource-order deductions.
- Number of observations with stronger necessary earliest starts.
- Number of world pairs with stronger separation lower bounds.
- Magnitude of separation improvement.
- Number of additional necessary acquisitions.
- Number of strengthened latest-start bounds.
- Additional forced acquisition charge.
- Number of newly detected deadline infeasibilities.
- Number of newly detected budget infeasibilities.
- Number of joint deadline-charge conflicts.
- Conflict-core sizes.
- Number of propagation rounds.
- Certificate size.
- Independent verification status.

These metrics should reveal whether the central mechanism is actually active.

## 134. Principal optimization metrics

Report:

- Strict lower-bound improvements over X6.
- Strict improvements over ordinary stronger resource reasoning.
- Strict improvements over deadline-only pairwise coupling.
- Strict improvements over scenario-group bounds.
- Original expected-gap closure.
- Original robust-gap closure.
- Fixed-deadline acquisition-gap reduction.
- Relative and absolute objective improvement.
- Historical lower-bound improvement.
- Historical upper-bound improvement, if attempted.
- Newly closed physical intervals.
- New certificates of known original optima.
- Genuinely newly resolved original optima.

Separate improvements attributable to the new structural theory from generic reference or policy-search improvements.

## 135. Gap-reduction measurement

For an independently established original optimum \(O\) and old lower bound \(L_{\mathrm{old}}\):

\[
g_{\mathrm{old}}=O-L_{\mathrm{old}}.
\]

For the new bound:

\[
g_{\mathrm{new}}=O-L_{\mathrm{new}}.
\]

For a strictly positive old gap:

\[
r=
\frac{g_{\mathrm{old}}-g_{\mathrm{new}}}
{g_{\mathrm{old}}}.
\]

Report:

- Exactly closed gaps.
- Materially reduced gaps.
- Small numerical residuals.
- Unchanged gaps.
- Invalid or unsupported comparisons.

Use exact rational equality for mathematical closure.

Do not use a numerical tolerance to claim exact original optimality.

## 136. Prospective material-improvement criterion

Before confirmatory execution, define a meaningful material gap-reduction criterion.

A suggested criterion is:

```text
At least 50% reduction of an existing substantive gap.
```

You may choose a different threshold if mathematically and experimentally justified.

Freeze it before evaluating the new confirmatory population.

Do not change it after seeing unfavorable results.

## 137. Distribution reporting

For each population, report:

- Attempted.
- Supported.
- Completed.
- Exact reference.
- Certified bracket.
- Timeout.
- Unknown.
- Unsupported.
- Strict improvements.
- Ties.
- Losses where applicable.
- Mean.
- Median.
- Interquartile range.
- Upper quantiles.
- Maximum.
- Per-family results.
- Paired uncertainty estimates where meaningful.

Separate deliberately constructed witnesses from sampled families.

Avoid combining incompatible objective units into one misleading aggregate effect size.

---

# PART XXII — SCIENTIFIC HYPOTHESES

## 138. Principal hypotheses

Treat the following as hypotheses rather than guaranteed outcomes.

### H1 — Conditioned information

Original renewable-resource constraints can imply stronger necessary earliest information-separation dates than normalized information alone.

### H2 — Additional acquisitions

These stronger dates can force additional irreversible physical acquisitions.

### H3 — Joint charge strength

The additional acquisitions produce valid deadline-conditioned charge lower bounds not captured by the current X6 methodology.

### H4 — Mechanism-specific differentiation

The new joint constraints strengthen deadline-only pairwise coupling and ordinary cumulative resource reasoning.

### H5 — Expected optimization

The new relaxation closes or materially reduces a meaningful portion of the diagnosed substantive expected-objective gaps.

### H6 — Generalization

The improvements are not confined to deliberately constructed analytical witnesses.

### H7 — Historical or external applicability

At least some original archived or existing external derived workloads benefit from the new mechanism, if their structure admits it.

### H8 — Computational value

The proposed structural method provides useful strength at a reasonable cost relative to strong generic references.

### H9 — Structural characterization

A recognizable restricted family admits an exact or otherwise mathematically informative joint deadline-charge characterization.

H9 is a stretch objective.

Do not force a trivial exactness subclass to satisfy it.

---

# PART XXIII — PRIOR-ART DIFFERENTIATION

## 139. Main novelty question

The potential differentiated contribution is not:

- Disjunctive resource ordering.
- Ordinary edge-finding.
- Complete energetic reasoning.
- Scenario grouping.
- Restoring selected nonanticipativity constraints.
- Generic disjunctive cuts.
- Standard mixed-integer optimization.

All of these have established research histories.

The intended differentiated claim is more specific:

> Necessary physical resource constraints condition the earliest achievable information distinction, which strengthens irreversible acquisition requirements across worlds and yields certifiable joint deadline-charge bounds.

Investigate whether prior work already establishes an equivalent result.

## 140. Required literature directions

Prioritize primary work on:

### Contingent scheduling

- Conditional resource and task scheduling.
- Adaptive project scheduling.
- Stochastic resource-constrained project scheduling.
- Nonanticipative physical scheduling.

### Decision-dependent information

- Endogenous information.
- Decision-dependent observation timing.
- Costly information acquisition.
- Conditional nonanticipativity.
- Multistage stochastic optimization with endogenous uncertainty.

### Temporal reasoning

- Conditional simple temporal networks.
- Conditional temporal networks with decisions.
- Timing-informative observation.
- Dynamic consistency and controllability.
- Instantaneous reaction.

### Resource propagation

- Disjunctive scheduling.
- Edge-finding.
- Compulsory-part reasoning.
- Energetic reasoning.
- Parametric cumulative scheduling bounds.

### Scenario decomposition

- Optimization-driven scenario grouping.
- Partial restoration of nonanticipativity.
- Scenario-group lower bounds.
- Conditional scenario decomposition.

### Joint timing and cost

- Time-cost trade-offs.
- Resource-dependent information acquisition.
- Scheduling with costly tests.
- Joint acquisition and execution planning.

## 141. Required theorem-level questions

Investigate whether the closest literature already proves:

1. Original resource-induced lower bounds on first information distinction.
2. Deadline-conditioned observation earliest starts.
3. Additional irreversible action presence induced by delayed observation.
4. Information-based necessary original launch windows.
5. Bidirectional propagation between resource constraints and information.
6. Deadline-conditioned purchase implications.
7. Joint completion–charge conflicts across worlds.
8. Exact scalar or low-dimensional frontiers incorporating those conflicts.
9. Independent certificates for such deductions.
10. Similar complexity boundaries under mandatory versus optional information.

Do not rely only on keyword similarity or abstracts.

Read relevant full theorem statements and mathematical formulations where accessible.

## 142. Literature verdict categories

Classify each principal result as:

```text
ESTABLISHED_PRIOR_ART

DIRECT_EQUIVALENCE

KNOWN_SPECIALIZATION

USEFUL_METHODOLOGICAL_INTEGRATION

PLAUSIBLY_DIFFERENTIATED

SUBSTANTIALLY_DIFFERENTIATED

LITERATURE_UNRESOLVED
```

Do not promote a claim to substantial differentiation merely because no identical terminology appears in a limited search.

If an equivalent theorem exists, identify it.

The research can remain useful even when originality must be narrowed.

## 143. Publication-critical comparison

Produce a precise comparison between:

- The existing observe-early, commit-late normal form.
- The original start-transfer theorem.
- Theorem P.
- The new conditioned-separation theorem.
- The new joint acquisition and expenditure consequences.
- The closest known stochastic or temporal scheduling formulation.

The final paper should explain what is inherited, what is specialized, and what is genuinely added.

---

# PART XXIV — INDEPENDENT CERTIFICATES AND AUDIT

## 144. New certificate types

Introduce explicit claim scopes such as:

```text
ORIGINAL_RESOURCE_ORDER_VERIFIED

ORIGINAL_OBSERVATION_EARLIEST_BOUND_VERIFIED

CONDITIONED_SEPARATION_LOWER_BOUND_VERIFIED

CONDITIONED_ACQUISITION_NECESSITY_VERIFIED

CONDITIONED_LATEST_START_VERIFIED

JOINT_DEADLINE_CHARGE_CONFLICT_VERIFIED

EXPECTED_RELAXATION_LOWER_BOUND_VERIFIED

EXPECTED_RELAXATION_OPTIMUM_VERIFIED

CERTIFIED_RATIONAL_BRACKET

ORIGINAL_POLICY_FEASIBILITY_VERIFIED

ORIGINAL_OPTIMALITY_VERIFIED
```

Each disposition should state exactly what has been established.

Do not allow one weaker certificate scope to be mistaken for a stronger one.

## 145. Proof dependency architecture

A conditioned-acquisition proof may depend on:

1. Original model validity.
2. Mandatory presence.
3. Transferred residual latest start.
4. Necessary earliest start.
5. Resource disjunction.
6. Excluded resource ordering.
7. Observation delay.
8. Separation lower bound.
9. Nonanticipative acquisition forcing.

Represent these dependencies explicitly.

The independent checker should verify them in a valid acyclic order.

Reject missing premises and circular proof support.

## 146. Required adversarial corruption classes

Test:

- Wrong original model.
- Wrong external query.
- Changed physical capacity.
- Changed resource demand.
- Changed duration.
- Changed mandatory set.
- Missing possible distinguishing observation.
- Incorrect original observation launch bound.
- Incorrect separation date.
- False common-launch assumption.
- Incorrect survival semantics.
- Wrong strict inequality.
- Equality treated as pre-observation.
- Invalid resource-order deduction.
- Missing required physical identity.
- Incorrect new forced acquisition.
- Incorrect original latest start.
- Duplicated acquisition charge.
- Missing actor-budget coordinate.
- Circular proof dependency.
- Wrong conditioning world subset.
- Incorrect conflict threshold.
- Invalid conflict-core reduction.
- Double-counted delay.
- Double-counted expenditure.
- Wrong scenario-group probability mass.
- Unsupported negative objective aggregation.
- False exact master optimum.
- Incorrect bracket width.
- Wrong historical known optimum.
- False exact physical interval.
- Invalid original replay.
- Previously discovered false scalar root.

Rehash corrupted artifacts where appropriate.

The checker must detect semantic inconsistency, not merely invalid checksums.

## 147. Independent verification architecture

The prior phase passed all eight audits but still accepted invalid claims under newly constructed cases.

Therefore, strengthen audit methodology.

For each principal theorem or certificate, use:

- Independent mathematical reconstruction.
- Negative controls designed around the proof boundary.
- Direct original feasibility queries.
- Strict-below objective checks.
- Independent original physical replay.
- Meaningful semantic mutations.
- Separate evidence provenance checks.

Do not simply invoke the same optimizer twice and call it independent verification.

## 148. Correctness gate

Require:

```text
Zero confirmed false original lower bounds.

Zero accepted false original optimality certificates.

Zero accepted false scalar global root certificates.

Zero falsely accepted historical exact intervals.

Zero confirmed invalid resource-order deductions.

Zero confirmed invalid conditioned separation bounds.

Zero confirmed invalid acquisition-necessity certificates.

Zero confirmed invalid joint deadline-charge conflicts.

Zero unsupported reference exactness claims.
```

If any discrepancy remains unresolved, quarantine the affected method or certificate scope.

The core scientific result must not depend on it.

---

# PART XXV — TRIAL-AND-ERROR RESEARCH REQUIREMENTS

## 149. Research process

For each major candidate theorem:

1. Specify the mathematical contract.
2. Formulate the exact claim.
3. Develop the proof.
4. Construct targeted adversarial examples.
5. Implement the smallest meaningful independent reference.
6. Test the claim on the development population.
7. Diagnose failures.
8. Attempt justified repairs.
9. Revalidate.
10. Freeze the final supported theorem.
11. Run confirmatory experiments.
12. Record its final scientific status.

Do not stop after the first successful implementation.

The user expects actual research investigation.

## 150. Failure categories

Classify failures as:

```text
MATHEMATICAL_COUNTEREXAMPLE

MISSING_ASSUMPTION

REFERENCE_DEFECT

IMPLEMENTATION_DEFECT

CERTIFICATE_DEFECT

OBJECTIVE_SCOPE_MISMATCH

UNSUPPORTED_PHYSICAL_SEMANTICS

INSUFFICIENT_RELAXATION_STRENGTH

COMPUTATIONAL_LIMIT

PRIOR_ART_EQUIVALENCE

NEGATIVE_EMPIRICAL_RESULT
```

A valid negative result may be important for determining the final paper's scope.

## 151. Development attempt ledger

For every significant investigation, retain:

```text
Attempt identity
Scientific question
Initial hypothesis
Assumptions
Proof or algorithm
Independent reference
Development population
Observed result
Counterexample
Diagnosis
Correction
Revalidation
Final status
Scientific implication
```

Do not remove unsuccessful attempts from the final evidence package.

## 152. Meaningful repair strategies

If the general conditioned-separation theorem fails:

- Restrict to a single complete set of legitimate observation channels.
- Restrict to start-independent observation outcomes and durations.
- Restrict to timed dispatch.
- Separate release-based information.
- Restrict to a justified shared-resource subclass.
- Preserve sound pairwise deductions without requiring a complete information-tree representation.

If joint expected optimization becomes expensive:

- Retain independently certified fixed-query acquisition bounds.
- Retain valid joint conflict cuts.
- Use bounded cut generation.
- Use scenario-group lower bounds where sound.
- Report certified intervals rather than false exactness.

Do not force a broad theorem through unjustified assumptions.

---

# PART XXVI — PRIORITY AND EXECUTION ORDER

## 153. P0 — Mandatory publication-critical tasks

Complete these first:

1. Starting-state audit and archive verification.
2. Reproduce the independent diagnostics.
3. Repair the false global scalar certificate.
4. Strengthen certificate identity and query binding.
5. Repair or restrict Reference D's strict local-event scope.
6. Repair or restrict weighted-affine and lexicographic reference scope.
7. Repair X5 exactness statuses.
8. Investigate X5 infinity inference.
9. Audit X6 exactness labels.
10. Repair historical evidence verification.
11. Correct historical incremental counts.
12. Reproduce the three-operation deadline-charge witness.
13. Prove the basic conditioned-separation theorem.
14. Implement certified resource-order deductions.
15. Prove resource-induced acquisition forcing.
16. Implement joint deadline-acquisition conflicts.
17. Strengthen expected-objective lower bounds.
18. Develop the necessary independent fixed-deadline charge reference.
19. Reclassify the 29 substantive gaps.
20. Evaluate fresh confirmatory populations.
21. Conduct the final independent correctness audit.
22. Deliver the complete research report.

Do not intentionally defer these principal tasks.

## 154. P1 — High-value scientific extensions

Attempt as much as scientifically justified:

23. Stronger group-based observation-delay reasoning.
24. Multiple distinguishing observation support.
25. Iterative information-resource feedback propagation.
26. Safe max–min closure of separation lower bounds.
27. Joint expected master cut generation.
28. Pairwise shared-prefix physical relaxation.
29. Selected scenario-group bounds.
30. Multiple-conflict charge accounting.
31. Symbolic parameter falsification.
32. Stronger fixed-deadline original expenditure optimization.
33. Historical open-interval evaluation.
34. Existing PSPLIB overlay evaluation.
35. Theorem-level prior-art differentiation.
36. Matched scalability and certificate overhead.

## 155. P2 — Conditional stretch opportunities

Only if the principal tasks are progressing:

37. Finite convergence theorem.
38. Exact parametric conditioned-separation frontier.
39. Recognizable finite-capacity joint deadline-charge exactness class.
40. Compact certificate complexity theorem.
41. Stronger necessary-and-sufficient result for a restricted information-resource structure.

Do not allow speculative stretch work to prevent completion of the core theory.

## 156. Internal milestones

### Milestone A — Correctness and diagnosis

Repair the known defects and establish the corrected benchmark and reference baseline.

### Milestone B — New structural theory

Establish necessary observation delays, conditioned separation, and additional acquisitions.

### Milestone C — Joint optimization

Implement deadline-charge conflicts and stronger expected-objective relaxation.

### Milestone D — Independent validation

Exact original references, symbolic checks, negative controls, and certificate challenges.

### Milestone E — Confirmatory evaluation

Fresh sampled and structured models, historical open intervals, existing external overlays, and matched performance.

### Milestone F — Final scientific decision

Determine whether the new mechanism merits principal publication emphasis and whether further major development should stop.

---

# PART XXVII — SCIENTIFIC ACCEPTANCE GATES

## 157. Gate A — Existing correctness repairs

Pass only if:

- The false scalar root \(13/3\) is rejected.
- The correct root \(88/21\) is independently verified.
- Scalar certificates bind the intended model and query.
- Incompatible objective queries are rejected.
- Reference D no longer falsely certifies the local-event value 12.
- Unsupported weighted and lexicographic claims are removed or repaired.
- X5 exactness statuses are accurate.
- Historical forged exactness is rejected.
- Incremental evidence counts are correct.

Do not pass this gate with unresolved known false acceptances.

## 158. Gate B — Conditioned-separation theory

Evaluate:

- Precise assumptions.
- Completeness of relevant observation channels.
- Correct common-launch reasoning.
- Correct original earliest observation bounds.
- Correct handling of timing and survival.
- Correct equality semantics.
- Permanent indistinguishability.
- Independent physical validation.
- Known limitations.

Pass only for the mathematically supported scope.

## 159. Gate C — Additional acquisition forcing

Evaluate:

- Necessity of each newly forced identity.
- Validity of its latest physical start.
- Correct predecessor and adoption implications.
- Correct charge accounting.
- Correct worldwise budget consequences.
- Non-circular proof dependencies.
- Strict gains beyond normalized acquisition forcing.

A valid theorem with small empirical impact should be classified accordingly.

## 160. Gate D — Joint deadline-charge optimization

Evaluate:

- Validity of identity-specific implications.
- Validity of aggregate joint conflicts.
- Correct world-subset conditioning.
- No double-counted expenditure.
- Correct strict inequalities.
- Sound master lower bounds.
- Correct exactness or bracket statuses.
- Improvement over X6.
- Improvement over deadline-only coupling.

Do not claim exact general expected optimization without a complete proof.

## 161. Gate E — Independent original reference

Evaluate:

- Original flexible observation launches.
- Actual shared-resource execution.
- Original nonanticipativity.
- Optional dispatch-enabling operations.
- Fixed-deadline expenditure queries.
- Independent strict-below checks.
- Original physical replay.
- Exactness scope.
- Supported and unsupported objective modes.

## 162. Gate F — Scientific generalization

Evaluate:

- Fresh distinct structural diversity.
- Results outside deliberately constructed witnesses.
- Additional forced acquisitions in sampled models.
- Substantive expected-gap reduction.
- Negative controls.
- Historical relevance.
- External overlay relevance.
- Computational cost against strong baselines.

Do not require favorable outcomes to describe the experiments as completed.

Distinguish scientific evaluation completion from hypothesis success.

## 163. Gate G — Originality

Evaluate:

- Direct prior-art equivalence.
- Established mathematical techniques.
- Useful methodological specialization.
- Differentiated information-resource integration.
- Strong structural theorem candidates.
- Remaining literature uncertainty.
- Human proof-review status.

Do not claim definitive originality merely because the implementation passes all tests.

## 164. Gate H — Reproducibility

Evaluate:

- Targeted mathematical regression.
- Independent reference comparisons.
- Full retained regression.
- Semantic corruption tests.
- Numerical audit.
- Previous evidence preservation.
- Clean source extraction.
- Clean benchmark extraction.
- Tables and figures regenerated from raw results.
- Complete runnable reproduction instructions.

---

# PART XXVIII — HARD SCIENTIFIC SUCCESS AND STOPPING CRITERIA

## 165. Minimum scientifically useful outcome

The minimum useful Phase 3 outcome is:

- Every known correctness defect repaired or correctly scope-restricted.
- Complete gap diagnosis.
- The three-operation witness independently reproduced.
- A sound conditioned-separation theorem within a meaningful subclass.
- A sound additional acquisition-forcing theorem.
- Valid joint deadline-charge conflicts.
- Independent original reference validation.
- Transparent experimental results.

Even if the stronger optimization remains weak, these can improve mathematical rigor and identify a precise research boundary.

## 166. Target scientific outcome

The target is:

- Additional forced acquisitions beyond the current normalized information rule.
- Strict improvement over complete ordinary resource reasoning.
- Strict improvement over pairwise deadline-only coupling.
- Stronger expected-objective lower bounds.
- Meaningful gains on sampled fresh models.
- A compact independently verified deduction chain.
- Improved fixed-deadline acquisition estimates.
- Substantial reduction of diagnosed expected-objective gaps.

## 167. Retrospective gap target

Use the corrected population of 29 substantive expected gaps.

The target is to close or materially reduce at least one-third of them.

This means at least ten cases under a prospectively defined success criterion.

Report separately:

- Exact closures.
- Material reductions.
- Small numerical residual corrections.
- Improvements explained by generic exact references.
- Improvements explained by the new structural mechanism.

Do not count the ten previously identified tiny residuals as substantial structural successes.

Do not count solving the full original two-world problem as evidence of scalable pairwise relaxation strength.

## 168. Strong scientific outcome

A particularly strong result would establish:

- A differentiated joint information-capacity-acquisition theorem.
- A finite and independently verifiable propagation structure.
- Meaningful original deadline-conditioned expenditure characterization.
- A new class of joint deadline-charge conflicts.
- Consistent gains beyond generic scenario grouping.
- Evidence on diverse sampled physical models.
- Useful improvements on some historical or external derived workloads.
- A recognizable restricted exactness or parametric frontier theorem.

These are prospective targets.

Do not claim them unless actually achieved.

## 169. Hard stopping rule

This should be the final broad methodological investigation.

If the phase establishes only:

- Ordinary established resource propagation.
- Generic pairwise scenario grouping.
- Additional improvements explained entirely by exact reference search.
- No meaningful additional forced acquisitions.
- Positive results confined to hand-designed witnesses.
- Negligible improvement beyond strong conventional baselines.

Then recommend stopping further major theoretical development.

Additional Phase 4 should focus on scientific closeout and manuscript preparation.

If a valid differentiated theorem is established but historical improvements remain weak, retain the theorem and report the applicability boundary.

Do not reject valid mathematics merely because an older benchmark population is saturated.

Conversely, favorable numerical improvements alone do not establish originality.

---

# PART XXIX — REPOSITORY AND RESOURCE GOVERNANCE

## 170. Starting-state inspection

Inspect:

```text
docs/icaps2027/capacity_phase1/
docs/icaps2027/capacity_phase2/

docs/ICAPS2027_CAPACITY_PHASE2_RESEARCH_REPORT.md

outputs/parsec_vl/icaps2027-capacity/
    additional-phase1-20261205-r4/
    additional-phase2-20261205-r3/
```

Resolve the actual module and artifact locations.

The previous report references 30 frozen research modules.

Verify their identities where available.

## 171. Preserve the repository

Before modifying source, record:

- Branch.
- Commit.
- Staged changes.
- Unstaged changes.
- Current status.
- Previous source hashes.
- Existing run identities.
- Existing preregistration.
- Previous archive checksums.
- Dependency versions.
- Available storage and compute resources.

The Additional Phase 2 report states that no `MERGE_HEAD` remained at its starting state.

Verify the current repository state instead of assuming an earlier merge is still active.

Do not commit, push, reset, abort unrelated work, or delete prior scientific evidence.

## 172. CPU-first constraints

This is a CPU-first research phase.

No new GPU experiments, paid router calls, model execution, reverse-image-search campaigns, or live tool execution are authorized automatically.

Preserve the existing GPU restrictions.

Do not interfere with other users' workloads.

Use bounded worker pools.

Prefer retained datasets and existing comparator environments.

Do not unnecessarily redownload PSPLIB or other retained benchmark data.

## 173. Computational limits

Record and monitor:

- CPU cores.
- Worker count.
- Solver thread count.
- Memory.
- Disk capacity.
- Certificate size.
- Intermediate result size.
- Reference timeout.
- Master timeout.
- Symbolic timeout.

Preserve resumable checkpoints.

Do not eliminate inconvenient unresolved cases through unlimited search.

Use valid lower bounds and explicit dispositions when limits are reached.

## 174. Prospective protocol

Before evaluating the fresh confirmatory populations, freeze:

- Final method configuration.
- Theorem assumptions.
- Development population.
- Confirmatory population.
- Generator seeds.
- Structural signatures.
- Objective configurations.
- Resource limits.
- Main hypotheses.
- Material gap criterion.
- Evaluation metrics.
- Acceptance and stopping criteria.

The historical and previous flexible populations are retrospective.

Do not describe them as untouched held-out evidence.

---

# PART XXX — IMPLEMENTATION ORGANIZATION

## 175. Integrate into existing research architecture

Possible conceptual modules:

```text
conditioned_information

resource_order_propagation

conditioned_separation

acquisition_feedback

joint_deadline_charge

expected_coupling_relaxation

scenario_group_bounds

conditioned_certificates

fixed_deadline_charge_reference

capacity_phase3_audit
```

These are suggested names.

Use existing project conventions.

Reuse:

- Physical schemas.
- Existing resource ledgers.
- Budget accounting.
- Observation processing.
- Greatest-table preparation.
- Existing information trees.
- Exact rational utilities.
- Existing original replay.
- Expected-objective code.
- Certificate infrastructure.
- Benchmark infrastructure.

Do not create a separate unrelated research framework.

## 176. Suggested CLI

Extend the current capacity research command group.

For example:

```bash
.venv/bin/python scripts/parsec.py research capacity phase3 --help
```

Potential actions:

```text
repair-audit

reproduce-counterexamples

gap-diagnosis

resource-order

conditioned-separation

acquisition-feedback

joint-conflicts

expected-coupling

fixed-deadline-charge

pairwise

scenario-groups

symbolic

development

freeze

fresh

historical

external

scaling

certificate-verify

audit

report

demo
```

Use actual implemented commands in the final reproduction guide.

Do not document nonexistent interfaces.

## 177. Versioned launcher

Provide a versioned launcher such as:

```bash
bash scripts/run_icaps_capacity_phase3.sh smoke --out "$OUT"

bash scripts/run_icaps_capacity_phase3.sh development --out "$OUT"

bash scripts/run_icaps_capacity_phase3.sh full --out "$OUT"

bash scripts/run_icaps_capacity_phase3.sh verify --out "$OUT"
```

The default output must be a safe new reproduction directory.

It must not overwrite a frozen principal run or pilot.

## 178. Identity and resume protection

Every result should bind:

- Source fingerprint.
- Original model fingerprint.
- External query.
- Internal conditioning query.
- Relaxation level.
- Method configuration.
- Benchmark manifest.
- Comparator configuration.
- Seed.
- Resource limits.
- Result status.
- Mathematical proof scope.
- Certificate identity.

Resume only compatible runs.

Preserve superseded pilots and corrections.

---

# PART XXXI — REQUIRED FIGURES AND TABLES

## 179. Publication-oriented figures

Generate figures from actual raw evidence for:

1. The original three-operation deadline-charge witness.
2. Normalized versus original observation timing.
3. Resource-induced additional acquisition.
4. Joint completion–charge frontier.
5. Capacity-conditioned information propagation.
6. Expected-gap diagnosis.
7. Numerical residual versus substantive gap distribution.
8. New acquisition-forcing frequency.
9. Information-separation strengthening.
10. X6 versus the new expected hierarchy.
11. Deadline-only versus joint deadline-charge conflicts.
12. Ordinary resource reasoning versus the new information mechanism.
13. Scenario-group comparison.
14. Substantive gap reduction.
15. Historical interval comparison.
16. External overlay results.
17. Verified computational overhead.
18. Important negative boundary examples.

Produce publication-quality vector outputs and corresponding previews where useful.

Do not manually invent plotted values.

## 180. Required tables

Provide machine-readable and readable tables for:

- Correctness repairs.
- Theorem register.
- Assumption ledger.
- Certificate scope.
- Historical evidence reconciliation.
- Gap classifications.
- Conditioned observation delays.
- Additional necessary acquisitions.
- Joint deadline-charge conflict effectiveness.
- Fixed-deadline expenditure reference.
- Expected bound hierarchy.
- Pairwise and group comparisons.
- Fresh sampled-family results.
- Designed witness-family results.
- Historical strongest-baseline comparison.
- External overlay results.
- Exact and bounded reference coverage.
- Symbolic outcomes.
- Runtime and proof overhead.
- Negative results.
- Closest-prior-art comparison.
- Requirements acceptance.

Provide suitable CSV or JSON alongside Markdown and relevant LaTeX tables.

---

# PART XXXII — RESEARCH DELIVERABLES

## 181. Suggested documentation structure

Create an additive research directory, for example:

```text
docs/icaps2027/capacity_phase3/

    THEORY.md
    ASSUMPTION_LEDGER.md
    THEOREM_REGISTER.md

    PHASE2_CORRECTNESS_REPAIRS.md
    REFERENCE_EXACTNESS_CONTRACT.md
    HISTORICAL_RECONCILIATION.md
    EXPECTED_EXACTNESS_STATUS.md

    GAP_DIAGNOSIS.md
    RESOURCE_ORDER_PROOF.md
    CONDITIONED_SEPARATION_PROOF.md
    ACQUISITION_FORCING_PROOF.md
    INFORMATION_CAPACITY_FEEDBACK.md

    JOINT_DEADLINE_CHARGE_THEORY.md
    EXPECTED_COUPLING_RELAXATION.md
    SCENARIO_GROUP_BOUNDS.md

    FIXED_DEADLINE_CHARGE_REFERENCE.md
    PARAMETER_SYMBOLIC_VERIFICATION.md
    CERTIFICATE_SOUNDNESS.md

    COMPLEXITY.md
    LITERATURE_MATRIX.md
    DEVELOPMENT_LOG.md
    BENCHMARK_PROTOCOL.md
    RESEARCH_ANSWERS.md
    REQUIREMENTS_ACCEPTANCE.md
    REPRODUCIBILITY.md

    PHASE4_HANDOFF.md
    FINAL_STOP_DECISION.md
```

Use fewer files if a simpler organization is appropriate.

Do not omit their scientific contents.

Principal report:

```text
docs/ICAPS2027_CAPACITY_PHASE3_RESEARCH_REPORT.md
```

## 182. Versioned output directory

Create a new run such as:

```text
outputs/parsec_vl/icaps2027-capacity/
    additional-phase3-<run-id>/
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
PHASE4_HANDOFF.md
FINAL_STOP_DECISION.md

delivery/
```

Preserve all previous principal runs.

## 183. Scientific claim manifest

For each important claim, record:

```text
Claim identity
Exact statement
Mathematical status
Supported information contract
Supported physical resource contract
Supported objective
Assumptions
Proof reference
Independent reference
Applicable population
Distinct structural count
Result count
Improvement magnitude
Computational cost
Counterexamples
Remaining limitations
Raw evidence location
Verification status
Prior-art status
Publication disposition
```

Do not report a planned result as an established claim.

## 184. Delivery archives

Provide:

- Source archive.
- Complete research evidence archive.
- Standalone benchmark suite.
- Anonymous review evidence archive.
- Mathematical proof dossier.
- Independent audit package.
- SHA-256 checksums.
- Environment manifest.
- Reproduction instructions.
- Advisor demonstration.

Verify all archives through clean extraction.

Remove credentials, local account identifiers, and unnecessary identifying metadata from the anonymous package.

---

# PART XXXIII — REGRESSION AND REPRODUCTION

## 185. Required permanent regression tests

Include:

- Previous 53-versus-3 objective defect.
- False 13/3 scalar certificate.
- Correct 88/21 scalar optimum.
- Cross-objective scalar query rejection.
- Model fingerprint binding.
- Historical false exactness acceptance.
- Strict local-event optional-action counterexample.
- Weighted-affine reference counterexample.
- Lexicographic reference counterexample.
- X5 exactness-status correction.
- X5 finite-to-infinite inference controls.
- X6 scope controls.
- Three-operation deadline-charge witness.
- Resource-order deduction.
- Invalid resource-order deduction.
- Multiple possible distinguishing observations.
- Observation-delay lower bound.
- Conditioned separation.
- Additional acquisition forcing.
- Equality boundary.
- Permanent indistinguishability.
- Circular deduction rejection.
- Additional budget infeasibility.
- Joint deadline-charge conflict.
- Multiple-conflict charge accounting.
- Scenario-group probability normalization.
- Overlapping-group double-count prevention.
- Exact fixed-deadline acquisition reference.
- Original physical replay.
- Unsupported semantic features.

## 186. Preserve previous mathematics

Reverify relevant inherited results:

- Existing observe-early, commit-late theorem.
- Greatest deadline tables.
- Minimum sufficient shared budgets.
- Compact information-tree scalar results.
- Original start transfer.
- Complete energetic separation.
- Theorem P.
- Weighted scalar relaxation.
- Optional-information complexity.
- Existing historical original certificates.
- Previous independent certificate-defect regressions.

Do not silently change frozen scientific results.

If a previous defect is discovered, create an explicit correction record.

## 187. Clean reproduction

From clean extraction:

- Verify checksums.
- Verify import identities.
- Execute the prior counterexamples.
- Verify their repairs.
- Reproduce the three-operation witness.
- Reproduce the conditioned-separation proof demonstration.
- Reproduce an additional acquisition certificate.
- Reproduce a joint deadline-charge conflict.
- Reproduce expected-objective optimization.
- Reproduce representative independent physical references.
- Verify historical evidence.
- Regenerate figures and tables.
- Verify negative controls.
- Execute the advisor demonstration.

Report any missing dependency or incomplete reproduction.

Do not equate successful extraction with successful scientific reproduction.

---

# PART XXXIV — REQUIRED DIRECT RESEARCH ANSWERS

## 188. Correctness questions

Answer:

1. Was the false scalar certificate reproduced?
2. What was its precise failure mechanism?
3. How was global interval exclusion repaired?
4. Does the checker bind the original model and expected query?
5. Are incompatible scalar queries rejected?
6. Was the strict local-event counterexample reproduced?
7. Does the corrected reference include relevant nonmandatory actions?
8. Is event-driven dominance fully proved for the retained scope?
9. Were weighted-affine and lexicographic counterexamples reproduced?
10. Which reference objectives remain exact?
11. How were X5 numerical brackets relabeled?
12. Is the multidimensional deadline relaxation closed?
13. Was the infinity-inference concern resolved?
14. Is X6 exactness terminology accurate?
15. Was the forged historical record rejected?
16. What are the corrected historical exact-value and matching-policy counts?

## 189. Gap-diagnosis questions

17. How many positive expected gaps remain after correction?
18. How many are numerical residuals?
19. How many are substantive?
20. How many original deadline vectors are already feasible?
21. How many fail only under strict local-event execution?
22. How many involve ordinary resource packing?
23. How many involve cross-world deadline feasibility?
24. How many involve additional compulsory acquisition?
25. How many involve a joint time-charge trade-off?
26. Which cases remain unresolved?
27. Does the corrected diagnosis support the original pairwise-only proposal?

## 190. Conditioned-separation questions

28. What is the strongest new conditioned-separation theorem?
29. Which observation channels are covered?
30. How is common causal launch established?
31. How are alternative distinguishing observations handled?
32. How are completion timing and survival handled?
33. Can resource ordering strengthen observation earliest starts?
34. What is the simplest valid observation-delay certificate?
35. Can group resource conflicts strengthen the bound further?
36. Is the strengthened pairwise relation safe?
37. Does it admit max–min closure?
38. Can it be represented compactly?
39. Does it preserve a valid lower-bound interpretation?
40. What counterexamples define its scope?

## 191. Additional acquisition questions

41. Is resource-induced acquisition forcing proved?
42. What is its exact strict inequality?
43. What happens at equality?
44. How are physical predecessors handled?
45. How are artifact adoption identities handled?
46. Can newly forced purchases violate a previously sufficient relaxed budget?
47. Can the theorem strengthen expected acquisition expenditure?
48. Can several rounds of propagation reveal additional information delays?
49. How is circular reasoning excluded?
50. Is finite convergence established?
51. What is the complexity of one round?
52. What is the strongest supported propagation guarantee?

## 192. Joint optimization questions

53. What joint deadline-acquisition implications are valid?
54. Can they be strengthened to aggregate deadline-charge conflicts?
55. Are the conditioning world subsets minimal or merely sufficient?
56. Can conflict-core reduction be independently verified?
57. How is double-counting of irreversible expenditure prevented?
58. How are overlapping deadline conflicts combined without double-counting delays?
59. Does the new expected-objective master preserve every feasible original policy?
60. Is the strengthened master mathematically a necessary relaxation?
61. Which master optimization results are exact?
62. Which results provide only certified lower bounds or brackets?
63. Can the new method optimize completion and expenditure jointly?
64. Does the method correctly represent the incompatibility between independently optimal completion and acquisition cost?
65. Does conditioned acquisition forcing improve X6?
66. Does joint deadline-charge reasoning improve conditioned acquisition forcing alone?
67. Can the new method recover the exact objective of \(19/3\) for the three-operation witness?
68. Can the complete completion–charge frontier of that witness be characterized analytically?
69. At which expenditure weights do the optimal physical policies change?
70. Can those transition weights be derived exactly?
71. Is any new parametric deadline-charge characterization established?
72. What are the mathematical and computational limitations of the new expected-objective optimization?

## 193. Pairwise and scenario-group questions

73. Is pairwise shared-prefix feasibility stronger than the existing deadline relaxation?
74. Does it capture actual or merely normalized information-separation dates?
75. Does the pairwise oracle retain irreversible acquisition choices?
76. Can it detect completion–charge incompatibility?
77. How are running operations crossing the information boundary represented?
78. Are restricted-support subproblems valid relaxations of the original problem?
79. How is original probability mass preserved?
80. Can disjoint scenario-group bounds be combined safely?
81. Can overlapping group bounds be combined safely?
82. Does baseline-subtracted fractional group aggregation improve the bound?
83. How does scenario-group selection affect computational overhead?
84. Does the new structural acquisition method outperform generic scenario grouping?
85. Does their combination provide additional strength?
86. How many reported improvements actually require solving the entire original problem?
87. Are the results meaningful for models with more than two worlds?
88. Which aspects of the scenario-group methodology are established prior art?
89. Which, if any, aspects are scientifically differentiated by the physical acquisition model?

## 194. Independent reference questions

90. Does the corrected original reference support flexible mandatory observation launches?
91. Does it preserve shared renewable-resource contention?
92. Does it model actual information availability?
93. Does it handle multiple possible distinguishing observations?
94. Does it correctly represent survival information?
95. Does it account for optional noninformative operations that create dispatch opportunities?
96. Which physical execution contracts are supported exactly?
97. Which objective modes are supported exactly?
98. Can fixed-deadline minimum original acquisition expenditure be computed independently?
99. Can the reference enforce acquisition presence and absence constraints?
100. Can it independently verify an alleged necessary observation delay?
101. Can it verify a claimed lower bound on actual information separation?
102. Can it independently reject the negation of a joint deadline-charge conflict?
103. How many strict objective-below queries were proved UNSAT?
104. How many SAT assignments passed original physical replay?
105. How many reference results remain bracketed or time-limited?
106. Were any discrepancies found between operational and symbolic references?
107. Were any circular nonanticipativity encodings identified?
108. What is the precise remaining limitation of the strongest independent original reference?

## 195. Experimental questions

109. How many genuinely distinct fresh physical structures were evaluated?
110. How many fresh models have shared observation-resource contention?
111. How many have positive acquisition-expenditure weights?
112. How often does ordinary resource reasoning strengthen observation earliest starts?
113. How often does conditioned separation exceed normalized earliest separation?
114. How large are the observed separation improvements?
115. How many additional necessary physical identities are inferred?
116. How often do those acquisitions increase the expected expenditure lower bound?
117. How often do they produce a new global-budget infeasibility certificate?
118. How often do they produce a new actor-budget infeasibility certificate?
119. How often do multiple propagation rounds produce additional deductions?
120. Does the proposed method improve the strongest Additional Phase 2 expected bound?
121. How often does it strictly improve ordinary resource-window propagation?
122. How often does it strictly improve deadline-only pairwise coupling?
123. How often does it strictly improve generic scenario-group bounds?
124. What is the improvement distribution?
125. Do the gains survive exclusion of deliberately constructed witnesses?
126. Which independently sampled families exhibit the strongest improvement?
127. Which families exhibit no improvement?
128. Which negative controls correctly produce no new acquisitions?
129. How often is the conditioned acquisition oracle incomplete despite being sound?
130. What is the cost of each additional inference level?
131. Is the computational overhead justified by the resulting bound strength?
132. Is the proposed mechanism useful beyond tiny models?

## 196. Substantive expected-gap questions

133. How many of the original 29 substantive expected gaps remain after correctness repairs?
134. How many are closed exactly by the new structural mechanism?
135. How many are materially reduced?
136. How many are improved only by generic scenario grouping?
137. How many are improved only by complete original reference optimization?
138. How many originate primarily from additional unavoidable acquisition expenditure?
139. How many originate primarily from strict local-event execution restrictions?
140. How many originate primarily from nonpreemptive packing?
141. How many require stronger shared-prefix consistency?
142. How many involve mixed causes?
143. How many remain unexplained?
144. Is the target of ten substantive closures or material reductions reached?
145. Is that target reached without counting tiny numerical residuals?
146. Is that target reached without treating complete original optimization as a scalable relaxation?
147. Does the new method improve the previously feasible X5 deadline vectors' acquisition estimates?
148. What fraction of the fixed-deadline acquisition gap is captured?
149. Does the new approach provide useful improvements when acquisition weight is zero?
150. Does the mechanism become stronger as acquisition expenditure becomes more important?
151. What is the strongest remaining theoretical obstruction after this phase?

## 197. Historical and external applicability questions

152. Were all 348 historical original records preserved and independently reconciled?
153. How many historical exact optimal values are independently established?
154. How many stored original policy intervals have matching endpoints?
155. How many positive-width original intervals remain?
156. How many archive-provenance-only values remain?
157. How many historical lower bounds improve against the strongest Phase 2 evidence?
158. How many improve specifically because of conditioned acquisition forcing?
159. How many improve because of ordinary resource propagation?
160. How many improve because of generic scenario grouping?
161. How many improve because of stronger reference search?
162. How many original feasible upper bounds improve?
163. How many new matching original-policy certificates are established?
164. How many concern already-known optimal values?
165. How many genuinely previously unresolved optima are established?
166. What is the disposition of the 25 previously unresolved larger-cohort intervals?
167. Does the new method improve any larger historical instance?
168. Do the original 48 dedicated-resource PSPLIB overlays improve?
169. Do the newer 48 shared-resource overlays improve?
170. Does the central mechanism become active on externally sourced graph structures?
171. What explains any continued lack of historical or external improvement?
172. Does the evidence justify a stronger practical applicability claim?
173. What practical claims remain unsupported?

## 198. Complexity and scalability questions

174. What is the complexity of one resource-order deduction?
175. What is the complexity of one complete propagation round?
176. How many necessary identity-presence changes can occur?
177. Is finite convergence of the full propagation process proved?
178. If not, what bounded-computation guarantee is established?
179. Can exact rational timing values grow significantly?
180. What is the strongest justified certificate-size bound?
181. What is the independent certificate-verification complexity?
182. Can the strengthened pairwise separation relation be stored compactly?
183. Does max–min closure provide computational or mathematical benefits?
184. Is a new finite scalar candidate characterization established?
185. Does the existing Theorem P remain valid without modification?
186. Which new extensions require a different parametric proof?
187. Does the expected master preserve earlier NP-hardness boundaries?
188. Which restricted cases are polynomial?
189. Which restricted cases admit exact optimization?
190. Which algorithms are exponential or output-sensitive?
191. What is the largest independently verified experimental scale?
192. Does the proposed method improve end-to-end verified computation?
193. What are its principal computational bottlenecks?

## 199. Symbolic verification and certificate questions

194. Were genuinely symbolic processing durations and deadlines used?
195. How many distinct symbolic structures were examined?
196. How many theorem-property queries were executed?
197. How many returned UNSAT?
198. How many returned SAT?
199. How many returned UNKNOWN or TIMEOUT?
200. Were all SAT witnesses independently replayed?
201. Were alternative distinguishing observations included in the symbolic models?
202. Were strict information-separation equalities tested?
203. Was circular deduction independently challenged?
204. Were resource-order implications independently validated?
205. Were conditioned separation bounds independently validated?
206. Were new acquisition necessities independently validated?
207. Were joint deadline-charge implications independently validated?
208. How many semantic certificate corruptions were rejected?
209. Did any intentionally invalid mathematical claim receive a successful certificate?
210. Does the checker independently verify every deduction dependency?
211. Does it reject circular proof dependencies?
212. Does it bind the exact external objective and conditioning query?
213. Are lower-bound, relaxation-optimality, and original-optimality claims clearly separated?
214. What verification limitations remain?

## 200. Mathematical contribution and originality questions

215. What is the strongest new theorem actually proved?
216. What is its exact mathematical statement?
217. Which assumptions are essential?
218. Which assumptions could be weakened?
219. What is the strongest known counterexample outside its scope?
220. How does the theorem extend the original observe-early, commit-late normal form?
221. How does it extend original physical start-window transfer?
222. How does it differ from Theorem P?
223. Does it establish a genuine feedback relationship between resource constraints and information?
224. Is the feedback result more than a direct application of established disjunctive scheduling?
225. Does it yield a new characterization of irreversible acquisition necessity?
226. Does it establish a new joint deadline-charge structural result?
227. Is a recognizable finite-capacity exactness subclass established?
228. Is a meaningful parametric frontier theorem established?
229. What is merely established mathematical machinery applied to the existing model?
230. What is a useful methodological integration?
231. What is plausibly differentiated structural theory?
232. Did any proposed novelty claim collapse into direct prior-art equivalence?
233. How closely does the new method relate to decision-dependent information models?
234. How closely does it relate to conditional temporal networks?
235. How closely does it relate to contingent resource scheduling?
236. How closely does it relate to optimization-driven scenario grouping?
237. What specific theorem-level difference remains defensible?
238. Has the literature review identified an equivalent information-capacity-acquisition propagation mechanism?
239. Which originality questions remain unresolved?
240. Which results require independent human mathematical review?

## 201. Final scientific direction questions

241. Did Additional Phase 3 establish a substantial new scientific contribution?
242. Is the contribution stronger than the previous parametric relaxation?
243. Is its strongest result mathematical, algorithmic, or empirical?
244. Does the research now have a coherent principal long-paper contribution?
245. Which four or fewer contributions should define the main paper?
246. Which existing results should be moved to supplementary material?
247. Which unsuccessful methods should be excluded from the main paper?
248. Which negative findings should remain visible in the main paper?
249. Has the finite-capacity applicability objection been materially addressed?
250. Has the optional-information limitation been accurately justified?
251. Has the completion–charge coupling weakness been materially addressed?
252. Has the originality concern been reduced?
253. Has the practical applicability concern been reduced?
254. Has certificate reliability materially improved?
255. Is further broad mathematical development scientifically justified?
256. Has the hard stopping criterion been reached?
257. What should Additional Phase 4 prioritize?
258. What should Additional Phase 4 explicitly avoid?
259. What remains necessary before an ICAPS long-paper submission?
260. What is the strongest remaining publication risk?

Answer these questions directly using actual evidence.

Do not provide generic descriptions of intended work.

Where an answer is unknown, explicitly state what remains unknown and why.

---

# PART XXXV — REQUIRED FINAL COMPREHENSIVE RESEARCH REPORT

## 202. Principal research report

Return a detailed research report that can be independently understood by a researcher who has not followed the previous implementation history.

The report must distinguish:

- Previously established results.
- Newly repaired implementation defects.
- Newly established mathematical theorems.
- Newly implemented optimization methods.
- Independently verified computational findings.
- Failed hypotheses.
- Unsupported extensions.
- Unresolved originality questions.
- Human-review requirements.

Use the following report structure.

### A. Executive scientific verdict

State:

- What was completed.
- What was mathematically established.
- What was implemented.
- What was independently validated.
- What was falsified.
- What remains unresolved.
- Whether the final broad methodological investigation should stop.

### B. Starting state and retained evidence

Document:

- Repository state.
- Previous scientific run identities.
- Frozen source hashes.
- Diagnostic archive availability.
- Dependency versions.
- Existing mathematical baseline.
- Computational resources.

### C. Mandatory correctness repairs

Provide the complete reproduction and repair evidence for:

- False scalar certificate acceptance.
- Scalar model and objective binding.
- Strict local-event reference failure.
- Weighted-affine reference failure.
- Lexicographic reference failure.
- X5 exactness terminology.
- X5 finite-to-infinite inference.
- X6 exactness scope.
- Historical evidence-verifier failure.
- Historical incremental-count discrepancies.

For each defect, describe:

1. Original incorrect behavior.
2. Mathematical reason for failure.
3. Implemented correction.
4. New independent regression.
5. Remaining limitations.
6. Effect on previously reported scientific claims.

### D. Corrected gap diagnosis

Explain the true causes of the remaining expected and robust relaxation gaps.

Separate:

- Numerical residuals.
- Incomplete optimization.
- Ordinary resource packing.
- Strict local-event dispatch.
- Cross-world feasibility.
- Delayed information.
- Additional acquisition expenditure.
- Joint completion–charge incompatibility.

### E. Three-operation analytical witness

Provide:

- Complete original model.
- Previous relaxed solution.
- Original physical obstruction.
- Original optimum.
- New structural proof.
- New deadline-acquisition implication.
- Joint objective consequence.
- Independent physical replay.
- Exact acquisition-weight transition analysis, if established.

### F. Conditioned-separation theory

Present:

- Exact theorem statements.
- Mathematical assumptions.
- Complete proofs.
- Common causal launch argument.
- Alternative observation channels.
- Timing and survival information.
- Permanent indistinguishability.
- Scope limitations.
- Counterexamples.

### G. Resource-induced acquisition forcing

Present:

- Necessary resource ordering.
- Observation-delay deductions.
- Conditioned information bounds.
- Additional necessary physical acquisitions.
- Strengthened latest starts.
- Shared budget consequences.
- Expected expenditure consequences.
- Proof of non-circular inference.

### H. Iterative information-capacity propagation

Describe:

- Deduction rules.
- Inductive invariant.
- Proof dependency structure.
- Termination conditions.
- Complexity.
- Max–min closure, if established.
- Number of required propagation rounds.
- Additional strength beyond one-pass deduction.

### I. Joint deadline-charge theory

Present:

- Identity-specific acquisition implications.
- Aggregate expenditure conflicts.
- Conditioning world subsets.
- Conflict-core reductions.
- Strict boundary semantics.
- Multiple-conflict accounting.
- Validity proofs.

### J. Stronger expected-objective optimization

Describe:

- The extended expected relaxation hierarchy.
- Master variables.
- Necessary constraints.
- Objective preservation proof.
- Cut-generation procedure.
- Exactness and bracket statuses.
- Computational complexity.
- Joint completion–charge frontier evidence.

### K. Pairwise and scenario-group reasoning

Explain:

- Restricted-support relaxation validity.
- Pairwise physical coupling.
- Original probability accounting.
- Disjoint and overlapping aggregation.
- Strongest standard comparators.
- Independent and combined contributions.
- Established prior-art relationship.

### L. Independent original physical references

Report:

- Supported physical semantics.
- Corrected objective scope.
- Nonanticipativity.
- Flexible observation scheduling.
- Fixed-deadline minimum expenditure queries.
- Exact optimization.
- Strict-below checks.
- Physical replay.
- Limits and unsupported cases.

### M. Additional mathematical investigations

Present:

- Recognizable exactness subclasses.
- Parametric conditioned-separation results.
- Finite convergence results, if any.
- Stronger propagation theorems.
- Counterexamples to proposed extensions.
- Remaining structural gaps.

### N. Parameter-symbolic verification

Report:

- Actual symbolic parameter domains.
- Distinct structural configurations.
- Solver encodings.
- Independent query counts.
- SAT and UNSAT results.
- Limits.
- Counterexamples.
- Mathematical interpretation.

### O. Benchmark design

Document:

- Preregistration.
- Development versus confirmatory separation.
- Structural diversity.
- Designed witness families.
- Independently sampled families.
- Historical populations.
- External derived populations.
- Exact-reference populations.
- Computational limits.

### P. Main experimental results

Provide:

- Conditioned separation gains.
- Additional forced acquisitions.
- Joint deadline-charge conflicts.
- Fixed-deadline expenditure improvements.
- Expected-objective improvements.
- Matched strong-baseline comparisons.
- Results outside designed witnesses.
- Negative controls.

### Q. Substantive gap reduction

Report all 29 substantive expected-gap cases.

Explain:

- Exact closures.
- Material reductions.
- Improvements due to the proposed mechanism.
- Improvements due to generic methods.
- Remaining unexplained gaps.
- Whether the ten-case target was reached.

Report numerical residual corrections separately.

### R. Historical applicability

Provide the strongest retained evidence comparison for all 348 records.

Separate:

- Exact value knowledge.
- Current replayed feasible policies.
- Matching original intervals.
- New certificates.
- Newly established original optima.
- Historical lower-bound improvements.
- Historical upper-bound improvements.
- Mechanism-specific attribution.

### S. External applicability

Report results for all 96 retained PSPLIB-derived contingent overlays.

Preserve the distinction between original deterministic benchmark data and constructed contingent semantics.

### T. Computational evaluation

Report:

- Preparation costs.
- Propagation costs.
- Joint-conflict generation costs.
- Master optimization costs.
- Scenario-group costs.
- Independent reference costs.
- Verification costs.
- Total verified elapsed time.
- Memory and proof size.
- Scaling limitations.

### U. Negative scientific findings

Include every significant failed hypothesis and unsupported theorem.

Explain what was learned.

Do not reduce this section to a generic limitations paragraph.

### V. Literature and originality

Provide theorem-level comparison with the closest established formulations.

Classify each proposed contribution according to the originality categories defined earlier.

### W. Independent verification

Report:

- Mathematical regressions.
- Exact-reference agreement.
- Certificate-corruption outcomes.
- Original-policy replay.
- Historical consistency.
- Full retained tests.
- Branch-wide verification.
- Clean reproduction.

### X. Overall scientific contribution assessment

Explain which results are:

- Substantially differentiated.
- Useful methodological integrations.
- Established mathematical specializations.
- Strong experimental findings.
- Negative scientific findings.
- Incomplete investigations.

### Y. Final research stopping decision

Determine whether additional broad theoretical development is justified.

This section must provide an explicit recommendation based on the actual outcomes.

### Z. Additional Phase 4 handoff

Provide the final scientific closeout plan.

Do not automatically propose another substantial algorithmic expansion.

---

# PART XXXVI — REQUIRED STRUCTURED COMPLETION SUMMARY

## 203. Machine-readable and human-readable summary

Provide a structured summary containing at least:

```text
OVERALL ADDITIONAL PHASE 3 STATUS:

STARTING STATE VERIFIED:
INDEPENDENT DIAGNOSTIC ARCHIVE AVAILABLE:
PREVIOUS COUNTEREXAMPLES REPRODUCED:

FALSE SCALAR CERTIFICATE REPAIR:
SCALAR MODEL AND QUERY BINDING:
STRICT LOCAL-EVENT REFERENCE REPAIR:
WEIGHTED-AFFINE REFERENCE SCOPE:
LEXICOGRAPHIC REFERENCE SCOPE:
X5 EXACTNESS STATUS REPAIR:
X5 INFINITY INFERENCE:
X6 EXACTNESS SCOPE:
HISTORICAL EVIDENCE VERIFIER REPAIR:

THREE-OPERATION WITNESS:
ORIGINAL OPTIMUM:
PREVIOUS X6 BOUND:
NEW STRUCTURAL LOWER BOUND:
ANALYTICAL DEADLINE-ACQUISITION IMPLICATION:
ACQUISITION-WEIGHT TRANSITION:

RESOURCE-ORDER THEOREM:
CONDITIONED-SEPARATION THEOREM:
MULTIPLE OBSERVATION SUPPORT:
SURVIVAL INFORMATION SUPPORT:
ADDITIONAL ACQUISITION THEOREM:
STRENGTHENED ORIGINAL LATEST STARTS:
RESOURCE-INFORMATION FEEDBACK:
MAX-MIN SEPARATION CLOSURE:
FINITE CONVERGENCE THEOREM:

JOINT DEADLINE-ACQUISITION CONFLICTS:
JOINT DEADLINE-CHARGE CONFLICTS:
CONFLICT-CORE REDUCTION:
EXPECTED MASTER RELAXATION:
EXPECTED MASTER EXACTNESS:
EXPECTED OBJECTIVE IMPROVEMENT:

PAIRWISE DEADLINE COUPLING:
PAIRWISE JOINT OBJECTIVE COUPLING:
SCENARIO-GROUP AGGREGATION:
MECHANISM-SPECIFIC ADVANTAGE:

FIXED-DEADLINE MINIMUM CHARGE REFERENCE:
FLEXIBLE ORIGINAL REFERENCE:
STRICT OBJECTIVE-BELOW VERIFICATION:
PARAMETER-SYMBOLIC VERIFICATION:

FRESH DISTINCT STRUCTURAL MODELS:
FRESH INDEPENDENT EXACT REFERENCES:
EXACT REFERENCE LIMITS:
SYMBOLIC DISTINCT STRUCTURES:
SYMBOLIC QUERY OUTCOMES:

RESOURCE-ORDER DEDUCTIONS:
STRENGTHENED OBSERVATION STARTS:
STRENGTHENED WORLD-PAIR SEPARATIONS:
ADDITIONAL FORCED IDENTITIES:
ADDITIONAL FORCED ACQUISITION CHARGE:
NEW DEADLINE INFEASIBILITY CERTIFICATES:
NEW BUDGET INFEASIBILITY CERTIFICATES:
JOINT DEADLINE-CHARGE CERTIFICATES:

STRICT IMPROVEMENTS OVER X6:
STRICT IMPROVEMENTS OVER ORDINARY RESOURCE REASONING:
STRICT IMPROVEMENTS OVER DEADLINE-ONLY COUPLING:
STRICT IMPROVEMENTS OVER GENERIC SCENARIO GROUPING:
STRICT IMPROVEMENTS OUTSIDE DESIGNED WITNESSES:

ORIGINAL 29 SUBSTANTIVE EXPECTED GAPS:
SUBSTANTIVE GAPS CLOSED EXACTLY:
SUBSTANTIVE GAPS MATERIALLY REDUCED:
NUMERICAL RESIDUALS CORRECTED:
IMPROVEMENTS FROM GENERIC REFERENCES:
IMPROVEMENTS FROM NEW STRUCTURAL THEORY:
REMAINING SUBSTANTIVE GAPS:
TEN-CASE TARGET DISPOSITION:

HISTORICAL INSTANCES VERIFIED:
TOTAL KNOWN ORIGINAL OPTIMAL VALUES:
MATCHING STORED ORIGINAL INTERVALS:
POSITIVE-WIDTH STORED ORIGINAL INTERVALS:
ARCHIVE-PROVENANCE-ONLY VALUES:
NEW HISTORICAL LOWER BOUNDS:
NEW HISTORICAL UPPER BOUNDS:
NEW CERTIFICATES OF KNOWN OPTIMA:
GENUINELY NEWLY RESOLVED OPTIMA:
LARGER HISTORICAL COHORT IMPROVEMENTS:

OLD PSPLIB OVERLAY IMPROVEMENTS:
NEW PSPLIB OVERLAY IMPROVEMENTS:
EXTERNAL MECHANISM-SPECIFIC ADVANTAGE:

RECOGNIZABLE FINITE-CAPACITY EXACTNESS CLASS:
NEW PARAMETRIC CHARACTERIZATION:
STRONGEST COMPLEXITY RESULT:
STRONGEST MATHEMATICAL RESULT:
STRONGEST EMPIRICAL RESULT:
STRONGEST NEGATIVE RESULT:

CONFIRMED INVALID ORIGINAL LOWER BOUNDS:
FALSE SCALAR CERTIFICATES ACCEPTED:
FALSE HISTORICAL CERTIFICATES ACCEPTED:
FALSE CONDITIONED SEPARATION CERTIFICATES:
FALSE ACQUISITION NECESSITY CERTIFICATES:
FALSE JOINT CONFLICT CERTIFICATES:
UNSUPPORTED REFERENCE EXACTNESS CLAIMS:

TARGETED TESTS:
PARSEC-VL TEST SUITE:
FULL REPOSITORY TEST SUITE:
SUBTESTS:
BRANCH-WIDE VERIFICATION:
INDEPENDENT AUDIT:
CERTIFICATE CORRUPTION TESTS:
CLEAN SOURCE REPRODUCTION:
CLEAN BENCHMARK REPRODUCTION:

PRIOR-ART DIFFERENTIATION:
HUMAN MATHEMATICAL REVIEW:
FINAL SCIENTIFIC CLASSIFICATION:

HARD STOP CRITERION:
FURTHER MAJOR THEORY JUSTIFIED:
RECOMMENDED ADDITIONAL PHASE 4 OBJECTIVE:

LARGEST REMAINING PUBLICATION RISK:
```

Every field must reflect the actual final results.

Do not report a proposed experiment as completed.

If a metric cannot be established, use a precise unresolved or unsupported disposition.

---

# PART XXXVII — RESEARCH MATURITY AND PUBLICATION ASSESSMENT

## 204. Previous assessment baseline

The independent planner's assessment after Additional Phase 2 was:

| Research dimension | Previous rating |
|---|---:|
| Mathematical correctness | 8.5/10 |
| Mathematical rigor | 8.8/10 |
| Mathematical depth | 8.6/10 |
| Overall mathematical contribution | 8.6/10 |
| Theoretical contribution | 8.7/10 |
| Computational complexity contribution | 8.7/10 |
| Differentiated originality | 7.7/10 |
| Algorithmic quality | 8.7/10 |
| Algorithmic novelty | 7.5/10 |
| Information-value theory | 8.1/10 |
| Benchmark diversity | 9.1/10 |
| Independent validation | 9.4/10 |
| Computational evaluation | 8.5/10 |
| Practical applicability | 6.7/10 |
| Certificate robustness | 7.7/10 |
| Reproducibility | 9.5/10 |
| Scientific coherence | 8.8/10 |
| Short-paper research readiness | 9.3/10 |
| Long-paper research readiness | 8.4/10 |

These ratings are subjective assessments, not conference acceptance probabilities.

They are provided as historical context, not targets that your final report is required to reach.

## 205. Your independent research maturity assessment

Provide your own evidence-based evaluation of the completed Phase 3.

Assess:

- Mathematical correctness.
- Mathematical rigor.
- Mathematical depth.
- Overall mathematical contribution.
- Theoretical contribution.
- Computational complexity contribution.
- Differentiated originality.
- Algorithmic quality.
- Algorithmic novelty.
- Information-capacity theory.
- Joint completion-charge theory.
- Benchmark diversity.
- Independent validation.
- Computational evaluation.
- Practical applicability.
- Certificate robustness.
- Reproducibility.
- Scientific coherence.
- Short-paper research readiness.
- ICAPS long-paper research readiness.

For each dimension, explain:

1. What changed during this phase.
2. Which evidence supports the assessment.
3. Which limitations remain.
4. Whether the rating should increase, remain unchanged, or decrease.

Do not inflate ratings merely because more code, tests, or experiments were completed.

The strongest contribution may improve substantially while practical applicability remains unchanged.

A discovered mathematical defect may justify reducing correctness or certificate ratings even when other results improve.

## 206. Conditional improvement targets

The independent planner previously identified the following possible ranges, conditional on genuine scientific success.

| Dimension | Conditional successful Phase 3 range |
|---|---:|
| Mathematical correctness | 9.0–9.3 |
| Mathematical depth | 8.9–9.2 |
| Theoretical contribution | 9.0–9.3 |
| Differentiated originality | 8.1–8.6 |
| Algorithmic novelty | 7.9–8.4 |
| Practical applicability | 7.0–7.7 |
| Certificate robustness | 9.0–9.3 |
| Independent validation | 9.5 |
| Short-paper research readiness | 9.4–9.5 |
| Long-paper research readiness | 8.7–9.1 |

Do not treat these ranges as expected outcomes.

If the new structural theory is weak, remains unresolved, or is directly equivalent to prior art, the appropriate assessment may be lower.

Do not claim that any rating guarantees publication acceptance.

## 207. Publication-oriented scientific classification

Classify individual Phase 3 results using the following categories.

### Classification A — Substantially differentiated structural theory

A meaningful new mathematical theorem has been established, independently challenged, and clearly differentiated from the closest prior work.

### Classification B — Differentiated methodological integration

Existing mathematical techniques have been combined with the progressive-information and irreversible-acquisition structure in a scientifically useful way.

The result is potentially differentiated but may require stronger originality evidence.

### Classification C — Valid algorithmic or empirical improvement

Bounds, verification, computational methods, or original applicability improve, but the new theoretical contribution is modest.

### Classification D — Negative scientific result

The principal candidate fails, is insufficiently strong, or provides negligible value beyond conventional methods.

Its counterexamples and limitations are scientifically documented.

### Classification E — Incomplete or unresolved

The important mathematical or computational claims remain insufficiently established.

Assign classifications separately to:

- Conditioned-separation theory.
- Resource-induced acquisition forcing.
- Iterative feedback.
- Joint deadline-charge conflicts.
- Expected-objective optimization.
- Pairwise and scenario-group methods.
- Independent reference development.
- Recognizable exactness subclasses.
- Overall Phase 3.

Do not classify the entire phase as A simply because all requested implementation stages were executed.

---

# PART XXXVIII — FINAL CONTRIBUTION SELECTION

## 208. Recommended paper narrative to investigate

The current candidate narrative contains four connected contributions.

### Contribution C1 — Structural tractability

Observe-early, commit-late normalization, greatest deadline tables, least irreversible acquisitions, and minimum sufficient shared vector budgets.

### Contribution C2 — Exact optimization and complexity

Compact information-tree algorithms, exact objective-dependent optimization, and computational boundaries for binding budgets and optional information.

### Contribution C3 — Finite-capacity transfer

Original physical start-window necessity, information-induced resource constraints, and exact parametric energetic relaxation.

### Contribution C4 — Information-capacity-charge feedback

The proposed conditioned-separation theorem, resource-induced additional irreversible acquisitions, and joint deadline-charge conflicts.

Contribution C4 is currently a research hypothesis.

Do not assume it deserves principal paper status until Phase 3 establishes its actual strength.

## 209. Decide which contributions deserve the main paper

For each candidate contribution, evaluate:

- Mathematical depth.
- Originality.
- Relevance to automated planning and scheduling.
- Strength of the proof.
- Required assumptions.
- Independent validation.
- Empirical significance.
- Relationship to the paper's central question.
- Dependence on supporting implementation details.
- Space required for a convincing presentation.

Recommend the strongest three or four connected contributions.

Do not attempt to include every completed result as a principal contribution.

The research should form one coherent scientific argument.

## 210. Supporting results and supplementary material

Identify which results should remain supporting evidence, including where appropriate:

- Ordinary deterministic capacity floors.
- Classical energetic separation implementation.
- Generic scenario grouping.
- Exact reference implementation details.
- Historical archive reconciliation.
- Additional scheduling priorities.
- Probability sensitivity.
- Extensive regression tables.
- Large certificate-corruption inventories.
- Complete benchmark configuration details.
- Minor unsuccessful optimization variants.

Do not omit important negative results merely because they are inconvenient.

The main paper should retain the negative findings necessary to characterize the proposed methodology honestly.

## 211. Evaluate whether the paper is excessively broad

The current research includes:

- Normal-form theory.
- Progressive information.
- Irreversible acquisition optimization.
- Information trees.
- Complexity classification.
- Finite renewable capacity.
- Energetic reasoning.
- Parametric optimization.
- Expected deadline conflicts.
- Joint deadline-charge reasoning.
- Scenario grouping.
- Optional informative sensing.
- Historical and external experiments.
- Independent certificates.

A long paper cannot necessarily present all these results with equal depth.

Determine which mathematical thread is the most coherent.

The final paper should not read like a sequence of unrelated research phases.

It should explain one central problem and a logically connected set of results.

---

# PART XXXIX — FINAL STOPPING DECISION

## 212. Scientific stopping rule

At the conclusion of Additional Phase 3, explicitly decide whether further major methodological development is justified.

This decision must not depend solely on whether all prospective targets were reached.

Consider:

- Whether the strongest new mathematical theorem is valid.
- Whether it is differentiated from prior art.
- Whether it addresses the diagnosed substantive gaps.
- Whether its empirical impact justifies its computational cost.
- Whether remaining issues are proof and presentation problems rather than missing algorithms.
- Whether additional development would strengthen the principal paper or dilute it.
- Whether diminishing returns are already evident.

## 213. Conditions for stopping broad theory development

Recommend stopping if the new phase establishes primarily:

- Established ordinary resource propagation.
- Generic scenario decomposition.
- Improvements explained by complete original exact search.
- Negligible new acquisition necessity.
- Gains restricted to deliberately constructed witnesses.
- No meaningful improvement over the strongest existing bounds.
- Limited originality beyond the earlier normal form and start-transfer theorem.

Under these conditions, Additional Phase 4 must become a scientific closeout phase.

Do not propose another large methodology merely because one remaining phase is available.

## 214. Conditions for a narrowly justified final extension

A small additional mathematical investigation during Phase 4 may be justified only if Phase 3 identifies a concrete, high-value unresolved result with:

- A precise theorem statement.
- Strong existing proof progress.
- A clear mathematical obstacle.
- Direct relevance to a principal paper contribution.
- Strong preliminary independent evidence.
- Limited implementation requirements.
- Clear stopping conditions.

Examples might include:

- Completing a nearly established finite convergence proof.
- Repairing a precise certificate gap.
- Strengthening a recognizable exactness subclass.
- Resolving a specific theorem-level prior-art equivalence.
- Completing a narrow analytical joint frontier characterization.

Do not recommend another broad research campaign.

## 215. Required final stopping classification

Choose one of:

```text
STOP_BROAD_DEVELOPMENT_AND_CONSOLIDATE

STOP_NEW_METHODS_REPAIR_AND_VERIFY_ONLY

ALLOW_ONE_NARROW_PROOF_EXTENSION

ALLOW_ONE_TARGETED_CONFIRMATORY_STUDY

MAJOR_UNRESOLVED_CORRECTNESS_REPAIR_REQUIRED
```

Justify the selected classification using actual evidence.

The decision should help the planner and independent reviewer determine the scope of the fourth and final phase.

---

# PART XL — REQUIRED ADDITIONAL PHASE 4 HANDOFF

## 216. Phase 4 objective

Prepare a detailed handoff for the final research phase.

Its default purpose should be:

**Independent mathematical review, scientific consolidation, final certificate verification, closest-prior-art differentiation, and publication preparation.**

Do not assume Phase 4 must introduce another new algorithm.

## 217. Required handoff contents

Answer:

1. What is the strongest established mathematical result across the entire project?
2. What is the strongest result established specifically during Phase 3?
3. Does Phase 3 provide a genuinely differentiated theorem?
4. Which theorem should define the main long-paper contribution?
5. Which theorem requires independent human review most urgently?
6. Which assumptions are most likely to attract reviewer criticism?
7. Which claims should be narrowed before submission?
8. Which computational results require independent reproduction?
9. Which certificate checks remain incomplete?
10. Which prior-art equivalences remain unresolved?
11. Which benchmark evidence should appear in the paper?
12. Which benchmark evidence should remain supplementary?
13. Which negative results must be included?
14. Which historical counts require final reconciliation?
15. Which practical claims remain unsupported?
16. Which mathematical notation and definitions require unification?
17. Which documents contain the strongest final proofs?
18. Which source modules implement the principal methods?
19. Is any additional mathematical development necessary?
20. If so, what exact restricted theorem remains?
21. Is another external benchmark campaign justified?
22. Is another live-agent experiment justified?
23. What should explicitly be excluded from the final phase?
24. What are the final publication-blocking issues?
25. What is the recommended order for closing them?

## 218. Required handoff format

For each remaining task, provide:

```text
Task identity

Scientific priority:
P0 / P1 / P2

Exact remaining issue

Affected theorem or claim

Current supporting evidence

Known counterexample or limitation

Required action

Required independent verification

Expected publication benefit

Computational requirements

Completion criterion

Stop criterion

Relevant source files

Relevant research artifacts
```

Do not provide a vague list of possible future improvements.

Every recommended task must have a specific scientific purpose.

---

# PART XLI — CONSOLIDATED RESEARCH TRAJECTORY

## 219. Final comparison across completed phases

Produce a consolidated comparison covering the complete theoretical development.

| Dimension | Original theoretical Phase 3 | Additional Phase 1 | Additional Phase 2 | Additional Phase 3 |
|---|---|---|---|---|
| Principal mathematical contribution | | | | |
| Supported exact scheduling model | | | | |
| Mandatory information normalization | | | | |
| Minimum sufficient budgets | | | | |
| Finite-capacity theory | | | | |
| Original start-window transfer | | | | |
| Complete energetic separation | | | | |
| Exact parametric relaxation | | | | |
| Expected-objective conflict reasoning | | | | |
| Conditioned information separation | | | | |
| Resource-induced acquisition forcing | | | | |
| Joint deadline-charge optimization | | | | |
| Scenario-group reasoning | | | | |
| Optional-information complexity | | | | |
| Independent reference scope | | | | |
| Matching historical intervals | | | | |
| Previously unresolved original optima | | | | |
| External applicability | | | | |
| Independent validation | | | | |
| Certificate reliability | | | | |
| Computational scale | | | | |
| Strongest negative result | | | | |
| Remaining originality risk | | | | |
| Principal publication limitation | | | | |

Populate the table using actual verified results.

Do not invent historical values.

Clearly identify differences in metric definitions and comparison baselines.

## 220. Cumulative contribution register

Construct a cumulative register for every principal mathematical result.

For each theorem, record:

```text
Theorem identity

Originating research phase

Current final statement

Assumptions

Proof status

Independent validation status

Human review status

Closest prior art

Known counterexamples

Supported implementation

Benchmark evidence

Current publication disposition
```

Classify each result as:

```text
PRINCIPAL_PAPER_THEOREM

SUPPORTING_LEMMA

SUPPORTING_COMPLEXITY_RESULT

SUPPLEMENTARY_THEOREM

ALGORITHMIC_SUPPORT

NEGATIVE_BOUNDARY_RESULT

UNSUPPORTED_OR_OPEN

SUPERSEDED_OR_REPAIRED
```

This register will become an important input to the final paper.

## 221. Cumulative empirical evidence register

Construct a separate register for:

- Analytical witnesses.
- Tiny exact reference populations.
- Historical original instances.
- Fresh held-out populations.
- External original scheduling data.
- External derived contingent overlays.
- Symbolic verification structures.
- Trace-grounded workflows.
- Real physical execution evidence.
- Numerical and certificate corruption studies.

Avoid double-counting identical models appearing in several research phases.

Report:

- Distinct underlying model identities.
- Repeated objective configurations.
- Repeated verification queries.
- Repeated timing trials.
- Regenerated records.
- Truly new experimental populations.

The project has accumulated a large volume of evidence.

The final publication should describe its genuine diversity rather than simply sum every experiment count across phases.

---

# PART XLII — REQUIRED USER-RUNNABLE REPRODUCTION COMMANDS

## 222. Exact implementation commands

Provide the actual runnable commands for:

1. Inspecting the starting repository state.
2. Verifying previous scientific run identities.
3. Extracting and checking the independent diagnostic archive.
4. Reproducing the false scalar certificate.
5. Verifying its repair.
6. Reproducing the strict local-event counterexample.
7. Reproducing the weighted-affine reference counterexample.
8. Reproducing the lexicographic reference counterexample.
9. Running objective-scope verification.
10. Running historical evidence reconciliation.
11. Running X5 exactness-status regression.
12. Checking the infinity-inference repair.
13. Reproducing the three-operation witness.
14. Running resource-order deductions.
15. Computing conditioned observation earliest starts.
16. Computing conditioned separation bounds.
17. Verifying a conditioned separation certificate.
18. Computing additional necessary acquisitions.
19. Running iterative information-capacity propagation.
20. Generating joint deadline-acquisition conflicts.
21. Generating joint deadline-charge conflicts.
22. Verifying joint conflict certificates.
23. Running the new expected-objective relaxation.
24. Running fixed-deadline minimum original expenditure reference.
25. Running independent strict-below physical queries.
26. Running pairwise shared-prefix comparisons.
27. Running scenario-group objective bounds.
28. Running parameter-symbolic checks.
29. Running the retained 140-model reference regression.
30. Running the 29-case substantive expected-gap diagnosis.
31. Running numerical residual correction.
32. Running fresh tiny physical references.
33. Running the fresh frozen interaction population.
34. Running the broader sampled population.
35. Running historical original-instance evaluation.
36. Running the unresolved larger historical subset.
37. Running existing PSPLIB overlay comparisons.
38. Running computational scaling.
39. Regenerating publication tables.
40. Regenerating vector figures.
41. Running independent numerical audits.
42. Running certificate corruptions.
43. Running targeted mathematical regression.
44. Running the full PARSEC-VL test suite.
45. Running the full repository suite.
46. Running branch-wide verification.
47. Creating the delivery archives.
48. Verifying delivery archive checksums.
49. Reproducing from clean extraction.
50. Running the advisor demonstration.

If a requested command cannot be provided because the corresponding implementation is incomplete, state that explicitly.

Do not invent nonexistent CLI functionality.

## 223. Reproduction environment

Document:

- Python version.
- Required packages.
- Required external solver versions.
- Optional dependencies.
- Exact environment variables.
- Worker limits.
- Solver thread limits.
- Input archive locations.
- Output directories.
- Expected result dispositions.
- Known environment-dependent differences.

Use a safe default reproduction directory.

Do not overwrite frozen principal runs.

---

# PART XLIII — ADVISOR DEMONSTRATION

## 224. Required demonstration sequence

Provide a concise but scientifically meaningful demonstration for the advisor.

The demonstration should show the following.

### Demonstration 1 — Original exact theory

Show a small progressive-information scheduling model and reproduce:

- Greatest deadline table.
- Least paid identities.
- Minimum sufficient budget.
- Exact normalized objective.

### Demonstration 2 — Information creates resource contention

Use the earlier shared-pool witness:

```text
Previous lower bound: 2

Information-capacity lower bound: 4

Original optimum: 4
```

Explain how nonanticipativity creates compulsory resource demand.

### Demonstration 3 — Exact parametric relaxation

Use `param-063` or another verified nontrivial instance.

Show:

```text
True relaxation root: 88/21
```

Demonstrate why acquisition thresholds alone are incomplete.

Show that the repaired checker rejects the forged root \(13/3\).

### Demonstration 4 — Resource contention delays information

Use the new three-operation witness.

Show the normalized earliest separation and actual physical separation under the tight target deadlines.

Demonstrate why resource contention forces an additional acquisition.

### Demonstration 5 — Joint completion-charge conflict

Derive:

\[
T_A\geq4
\quad\lor\quad
K\in P_B.
\]

Show its effect on expected expenditure and objective lower bounds.

If the general implication or its implementation fails, demonstrate only the actually verified narrower result.

### Demonstration 6 — Original optimum versus relaxation

Compare:

```text
Previous X6 bound: 6

Original optimum: 19/3

New Phase 3 bound: Actual verified result
```

Do not assume the new method closes the gap.

Report the actual final value.

### Demonstration 7 — Strongest independently verified empirical gain

Show one representative sampled model where the new mechanism provides a meaningful improvement over strong ordinary baselines.

Identify the actual responsible deduction.

### Demonstration 8 — Important negative boundary

Show a case where:

- Observation delay does not force new acquisitions; or
- Pairwise coupling is insufficient; or
- Nonpreemptive packing remains unresolved; or
- Strict local-event semantics create an additional gap.

Explain what the methodology does not establish.

### Demonstration 9 — Final certified physical interval

Show:

\[
L_{\mathrm{verified}}
\leq OPT_{\mathrm{original}}
\leq U_{\mathrm{replayed}}.
\]

Explain the independent evidence supporting both endpoints.

### Demonstration 10 — Final scientific conclusion

Summarize:

- Strongest mathematical result.
- Strongest differentiated result.
- Strongest empirical result.
- Principal limitation.
- Recommended final publication scope.

The demonstration must reflect actual validated findings.

Do not stage a favorable result that the implementation cannot independently reproduce.

---

# PART XLIV — FINAL REVIEW PACKAGE

## 225. Independent reviewer package

Prepare the delivery so that an independent reviewer can challenge the results without relying solely on your report.

Include:

- Exact theorem statements.
- Complete mathematical proofs.
- Assumption ledger.
- Literature comparison.
- Research source.
- Independent reference source.
- Frozen benchmark inputs.
- Preregistration.
- Raw benchmark records.
- Exact rational objective values.
- Model and query fingerprints.
- Original feasible policy witnesses.
- Original lower-bound evidence.
- Conditioned observation certificates.
- Separation certificates.
- Additional acquisition certificates.
- Joint deadline-charge certificates.
- Master relaxation proofs.
- Scenario-group evidence.
- Historical reconciliation.
- Prior counterexamples and their repairs.
- Newly discovered counterexamples.
- Failed conjectures.
- Unsupported controls.
- Semantic corruption tests.
- Exact-reference limits.
- Verification logs.
- Reproduction scripts.
- Final figures and tables.
- Checksums.
- Final stopping decision.
- Phase 4 handoff.

The package should permit independent investigation of unfavorable findings as well as successful results.

## 226. Independent diagnostics preservation

Retain the supplied Additional Phase 2 independent diagnostic archive, if available and permitted by the delivery structure.

Also provide a new Phase 3 diagnostic package containing:

```text
Previously discovered defect reproductions

Verified repair regressions

New structural witnesses

Failed theorem counterexamples

Independent physical reference results

Substantive-gap classifications

Mechanism-specific ablations

Historical reconciliation

Semantic certificate corruptions

Proof dependency examples

Final independent audit
```

Include the exact commands required to reproduce each principal finding.

## 227. Archive verification

Verify:

- Archive integrity.
- Inner checksums.
- Outer delivery checksums.
- Source identities.
- Frozen benchmark identities.
- Reproduction imports.
- Mathematical smoke tests.
- Representative scientific experiments.
- Independent certificate checks.
- Figure and table regeneration.
- Absence of unnecessary identifying information in anonymous packages.

Record any discrepancy.

Do not claim that an archive is scientifically reproducible merely because it can be extracted.

---

# PART XLV — WHAT SUCCESS MEANS

## 228. Minimum useful outcome

The minimum scientifically useful outcome is:

- All known serious certificate and reference defects repaired or accurately scope-restricted.
- Corrected expected-relaxation exactness statuses.
- Corrected historical provenance and interval accounting.
- Independently reproduced three-operation witness.
- Valid conditioned-separation theorem in a meaningful restricted class.
- Valid additional acquisition-forcing implication.
- Valid joint deadline-charge certificates.
- Strong independent original reference validation.
- Complete substantive-gap diagnosis.
- Transparent reporting of negative results.
- A defensible final research stopping decision.

Even if the new optimization method produces modest empirical gains, this outcome can improve scientific reliability substantially.

## 229. Target outcome

The target is:

- Resource-induced separation bounds strictly stronger than normalized separation.
- Additional necessary physical identities beyond existing acquisition characterization.
- Stronger expected acquisition lower bounds.
- Joint completion-charge implications unavailable to deadline-only reasoning.
- Strict gains over complete ordinary resource propagation.
- Strict gains beyond generic pairwise deadline coupling.
- Meaningful improvements on independently sampled fresh models.
- Closure or material reduction of at least ten substantive expected gaps.
- Independent and compact proof certificates.
- A coherent contribution suitable for the intended long paper.

These are prospective targets, not required favorable findings.

## 230. Strong scientific outcome

A particularly strong outcome would establish:

- A nontrivial structural theorem linking necessary physical resource ordering to deadline-conditioned information separation.
- A rigorous irreversible acquisition consequence across worlds.
- A valid bidirectional propagation framework.
- A useful characterization of joint completion and expenditure.
- Exact or certified optimization of the resulting relaxation.
- Consistent improvement over both standard resource reasoning and generic scenario grouping.
- Strong independent original reference agreement.
- Meaningful improvements outside hand-designed witness families.
- Clearly differentiated theorem-level novelty.
- A recognizable exactness or parametric frontier subclass.

## 231. Stretch outcome

The strongest stretch opportunity is an analytically characterized family in which the new joint deadline-charge relaxation exactly captures the original optimal physical trade-off.

Such a result should explain:

- Why the original information-normalized paid sets are insufficient.
- Which resource ordering induces the missing information delay.
- Which additional acquisitions become necessary.
- How completion and acquisition expenditure trade off.
- Why the resulting structural constraints are sufficient within the restricted class.

Do not manufacture a trivial subclass merely to obtain an exactness theorem.

The assumptions should identify a recognizable and nontrivial physical scheduling structure.

---

# PART XLVI — SCIENTIFIC INTEGRITY AND LIMITATIONS

## 232. Required distinctions

Throughout the final report, maintain the following distinctions.

| Scientific statement | Required meaning |
|---|---|
| Conditioned separation lower bound | A date before which no original policy satisfying the conditioning requirements can distinguish the specified worlds |
| Necessary acquisition | A physical identity that every original policy satisfying the specified conditions must irreversibly purchase |
| Joint deadline-charge conflict | A proved incompatibility between specified completion targets and acquisition or expenditure targets |
| Fixed-query propagation | Sound necessary deductions for one declared conditioning query |
| Complete propagation | A separately established completeness property, not merely termination of a bounded algorithm |
| Exact master optimum | The certified optimum of the specified necessary master relaxation |
| Original lower bound | A value proved not to exceed the original physical optimum |
| Original feasible upper bound | A causal physical policy independently verified under original semantics |
| Original exact optimum | Matching valid original bounds or an authoritative independently verified exact reference |
| Known optimum | An exact value with justified provenance |
| Matching physical certificate | A retained original feasible policy attaining the independently justified optimum |
| Newly resolved optimum | An original optimum not already established by stronger retained evidence |
| Material gap reduction | Improvement according to the prospectively frozen substantive-gap criterion |
| Differentiated originality | A demonstrated mathematical difference from the closest established formulations |

These distinctions are mandatory.

## 233. Mathematical honesty

Do not:

- Present a conjecture as a theorem.
- Present a sampled certificate check as a global proof.
- Present a valid necessary condition as a sufficient characterization.
- Present a bounded fixed-query oracle as a complete parametric optimizer.
- Present an exact relaxation value as an original exact optimum.
- Present a numerical residual as mathematical equality.
- Present an unverified heuristic schedule as an original feasible policy.
- Present historical exact-value knowledge as a currently replayed optimal physical schedule.
- Present a newly recovered certificate as a newly discovered optimum.
- Present generic scenario grouping as a fundamentally new method.
- Present classical resource ordering as novel scheduling mathematics.
- Conceal direct prior-art equivalence.
- Conceal unfavorable benchmark results.
- Claim human mathematical approval that has not occurred.

## 234. Empirical honesty

Do not:

- Tune confirmatory generators after inspecting unfavorable outcomes.
- Count repeated configurations as distinct structures.
- Count zero-weight controls as positive evidence of expenditure-specific improvement without appropriate interpretation.
- Count tiny numerical residual corrections as substantive structural successes.
- Count complete original two-world optimization as scalable pairwise relaxation strength.
- Attribute ordinary capacity-bound improvements to conditioned acquisition forcing.
- Attribute generic reference-search improvements to the new mathematical mechanism.
- Discard previously ineffective external overlays.
- Report only the best successful family.
- Claim production acceleration from offline rescheduling.
- Claim natural downstream VLM adoption without corresponding real execution evidence.

## 235. Computational and repository restrictions

Do not:

- Start unauthorized GPU workloads.
- Restart unrelated services.
- Interfere with other users' GPU assignments.
- Reuse expired external-service budgets.
- Launch unauthorized paid tool calls.
- Download large datasets without appropriate authorization.
- Delete unrelated files to free storage.
- Overwrite prior research runs.
- Remove previous counterexamples.
- Commit or push repository changes.
- Reset or discard unrelated repository work.

Preserve all prior scientific artifacts.

---

# PART XLVII — FINAL RESEARCH CONCLUSIONS REQUIRED

## 236. Strongest mathematical conclusion

At the end of this phase, identify the deepest new mathematical result actually established.

Provide:

- Exact theorem statement.
- Complete assumptions.
- Proof location.
- Concise proof explanation.
- Relationship to the existing normal form.
- Relationship to original start transfer.
- Closest established mathematical result.
- Material difference from prior art.
- Independent validation.
- Counterexample outside the supported scope.

Do not select a theorem merely because it required the most implementation effort.

## 237. Strongest differentiated scientific conclusion

Identify what the Phase 3 methodology establishes that the following do not establish independently:

- Classical resource propagation.
- Complete energetic reasoning.
- Existing normalized information.
- Ordinary conditional nonanticipativity.
- Deadline-only pairwise coupling.
- Generic scenario-group optimization.

The answer should identify the actual additional mathematical consequence, if one exists.

Possible candidates include:

- Resource-conditioned information-separation necessity.
- Additional irreversible acquisition presence.
- Cross-world completion–expenditure implication.
- Bidirectional information-capacity propagation.
- Exact restricted joint deadline-charge characterization.

If the strongest result is a useful integration rather than a new fundamental theorem, state that honestly.

## 238. Strongest empirical conclusion

Identify the strongest observed improvement attributable specifically to the proposed mechanism.

Report:

- Exact population.
- Instance identities.
- Distinct structure count.
- Applicable objective.
- Strongest matched baseline.
- Improvement magnitude.
- Distribution of improvements.
- Independent verification.
- Computational overhead.
- Negative controls.
- Limitations.

Do not report a generic maximum improvement without explaining its origin.

## 239. Strongest original applicability conclusion

Determine whether the new method establishes:

- Stronger original lower bounds.
- Better expected acquisition estimates.
- Narrower original intervals.
- Additional original optimum certificates.
- Genuinely new original optima.
- Meaningful improvement on external derived workloads.

For each result, explain whether the improvement arises from the new structural theory or an established supporting mechanism.

## 240. Strongest negative conclusion

Identify the most scientifically important failure.

Possible explanations include:

- Insufficient conditioned observation-delay strength.
- Too few additional forced acquisitions.
- Weak joint conflict generation.
- Intrinsic nonpreemptive resource packing.
- Strict local-event restrictions.
- Shared-prefix inconsistency.
- Incomplete expected master optimization.
- Computational overhead.
- Prior-art equivalence.
- Historical bound saturation.
- Limited external applicability.

Explain what this finding means for future research.

A rigorous negative conclusion is preferable to continuing an unsuccessful development direction.

---

# PART XLVIII — FINAL ASSIGNMENT

## 241. Final scientific responsibility

This is Additional Research Phase 3 of 4.

The project has already accumulated extensive mathematical and experimental work.

The previous phases established:

- Exact progressive-information scheduling.
- Observe-early, commit-late normal form.
- Greatest deadline tables.
- Least irreversible acquisitions.
- Minimum sufficient shared budgets.
- Compact information-tree algorithms.
- Original start-window transfer.
- Information-induced renewable-resource constraints.
- Exact parametric energetic relaxation.
- World-subset expected-objective conflicts.
- Flexible original physical references.
- Optional-information computational boundaries.

The independent audit identified that the strongest remaining substantive weakness is not simply deadline feasibility.

It is the missing relationship between original renewable-resource contention, actual information availability, and irreversible acquisition expenditure.

The current methodology can correctly identify an attainable deadline vector while incorrectly assuming that the normalized least-acquisition charge is attainable at that same vector.

Your responsibility is to address this precise structural limitation.

## 242. Principal mathematical direction

Investigate rigorously:

\[
\boxed{
\text{Necessary resource ordering}
\rightarrow
\text{Observation delay}
\rightarrow
\text{Conditioned information separation}
\rightarrow
\text{Additional irreversible acquisitions}
\rightarrow
\text{Joint deadline-charge constraints}
}
\]

This should become the organizing principle of the current research phase.

Use existing methods where appropriate.

Do not restart the project around an unrelated optimization architecture.

## 243. Maximize meaningful scientific discovery

The user wants this phase to disclose as much important scientific information as possible before final closeout.

Therefore:

- Attempt the principal structural proofs.
- Investigate alternative observation channels.
- Challenge the strict equality boundaries.
- Establish the strongest supported acquisition implications.
- Investigate iterative propagation.
- Develop joint completion-charge conflicts.
- Evaluate stronger expected-objective consequences.
- Compare against complete ordinary resource reasoning.
- Compare against deadline-only coupling.
- Compare against generic scenario grouping.
- Develop independent fixed-deadline expenditure references.
- Reclassify the substantive expected gaps.
- Evaluate fresh diverse physical structures.
- Preserve historical and external negative results.
- Investigate meaningful restricted exactness conditions.
- Complete the known correctness repairs.

Do not intentionally leave an important principal task unfinished merely because one more phase remains.

However, do not sacrifice mathematical correctness or independent validation to satisfy a large checklist.

If resources become limited, prioritize:

1. Correctness repairs.
2. Soundness of the new structural theorem.
3. Independent verification.
4. Meaningful scientific differentiation.
5. Joint expected-objective consequences.
6. Targeted diverse experiments.
7. Reproducibility.
8. Secondary implementation and visualization work.

## 244. Final stopping responsibility

This should be the final substantial methodological investigation unless the results identify one narrowly defined, unusually promising theorem requiring limited additional work.

Do not automatically recommend additional theory development.

Evaluate the actual scientific return.

If the new method provides meaningful structural novelty, preserve and consolidate it.

If the new method is principally a standard specialization with modest improvements, narrow the claim.

If the proposed mechanism fails to address the substantive gaps, preserve that negative evidence and stop the unsuccessful direction.

The fourth phase should normally focus on completing the scientific paper rather than expanding the codebase again.

## 245. Final objective

The final objective is not simply to improve another scheduling lower bound.

It is to establish a deeper mathematical understanding of the bidirectional interaction between:

- Progressive physical information.
- Irreversible acquisition decisions.
- Renewable resource contention.
- Original causal execution.
- Joint completion and expenditure optimization.

The research should explain both directions:

1. How incomplete information forces additional physical work.
2. How physical resource contention delays information and can force additional irreversible expenditure.

If these relationships can be characterized rigorously, independently certified, and meaningfully exploited by optimization algorithms, they may provide the strongest unifying scientific contribution of the entire project.

Deliver the strongest defensible result that can be established during Additional Phase 3.

Provide complete proofs, working implementations, independent references, diverse benchmark evidence, explicit counterexamples, reproducible artifacts, and a precise final assessment of what remains unresolved.

Do not guarantee novelty or ICAPS acceptance.

Do not claim results that the actual evidence does not support.

**The goal is to finish the last substantial methodological phase with a mathematically coherent, independently verified, and scientifically differentiated foundation for the intended ICAPS 2027 main-track long paper.**

Begin Additional Research Phase 3 implementation and research execution now.