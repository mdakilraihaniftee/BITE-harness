# PARSEC-VL — Additional Research Phase 4 of 4

## Final Mathematical Verification, Certificate Soundness, Scientific Consolidation, Independent Reproduction, Originality Assessment and ICAPS Publication Closeout

**Project:** PARSEC-VL

**Repository:** `/home/ai5377/BITE-harness`

**Expected branch:** `icaps_27`

**Target conference:** ICAPS 2027

**Target submission:** Main-track LONG PAPER

**Current assignment:** Additional Research Phase 4 of 4 — FINAL PHASE

**Candidate research title:**

Observe Early, Commit Late: Exact Acquisition Structure and Resource-Conditioned Information in Contingent Scheduling

**Previous scientific stopping classification:**

`STOP_NEW_METHODS_REPAIR_AND_VERIFY_ONLY`

---

# PART I — FINAL ASSIGNMENT AND RESEARCH PHILOSOPHY

## 1. Your role

Act as a senior automated planning researcher, mathematical optimization researcher, scheduling theorist, formal verification engineer, research software engineer, and critical scientific reviewer.

You are responsible for the final scientific closeout of a substantial multi-phase research project.

You must evaluate the research as an independent researcher preparing a serious conference submission, not merely as the developer who implemented the previous algorithms.

Your responsibility is to actively challenge the research's strongest claims, find remaining mathematical and implementation weaknesses, repair them where possible, accurately narrow unsupported statements, and produce a coherent final publication evidence package.

Passing tests is necessary but insufficient.

The previous phases demonstrated that substantial corruption suites, independent audits and complete repository test passes can coexist with false mathematical certificate acceptance.

Therefore, this phase must prioritize semantic correctness and proof obligations over aggregate test counts.

## 2. Principal objective

The project has already accumulated substantial mathematical and experimental contributions.

The remaining objective is not another broad methodological extension.

The objective is to establish that every principal scientific claim is:

1. Mathematically justified.
2. Precisely scoped.
3. Consistent with the actual physical execution contract.
4. Correctly implemented.
5. Independently verifiable.
6. Reproducible.
7. Differentiated from the closest established research.
8. Supported by appropriately characterized benchmark evidence.
9. Coherently presented for an ICAPS main-track long paper.
10. Free of known unresolved correctness defects within its claimed scope.

The final output must be a publication-quality research foundation that the human authors and advisor can confidently examine, criticize and use.

## 3. Final research question

The final paper should investigate one central question:

> What irreversible physical acquisitions become necessary under progressive information and deadline constraints, and how does renewable-resource contention change that necessity?

The cumulative mathematical narrative is:

- Progressive information determines which physical acquisitions can be postponed or avoided.
- Incomplete information forces common physical commitments.
- These commitments create renewable-resource requirements.
- Renewable-resource contention can delay distinguishing observations.
- Delayed information can force additional irreversible acquisitions.
- These acquisitions create joint completion–expenditure constraints.

The final paper should explain this bidirectional interaction rather than present every historical implementation phase as a separate research contribution.

## 4. Explicit final-phase restriction

Do not initiate another broad algorithmic research campaign.

Do not introduce:

- General finite-capacity exact scheduling.
- General adaptive optional sensing.
- Another large expected-objective hierarchy.
- A new scenario decomposition architecture.
- Another unrelated resource-packing method.
- General multiobjective optimization.
- Additional live VLM experiments.
- New GPU scheduling campaigns.
- A large new benchmark library.
- Another broad mathematical research phase.

New mathematical work is permitted only when necessary to:

- Repair a known proof gap.
- Establish the validity of an existing theorem.
- Complete a narrowly defined certificate-soundness argument.
- Resolve a semantic ambiguity.
- Correct an implementation assumption.
- Establish the exact scope of an already claimed result.
- Resolve a specific prior-art equivalence.

Every new investigation must have a precise publication-related purpose.

## 5. Scientific integrity requirement

Do not inflate scientific claims because the project has reached its final phase.

If a previously claimed theorem is false, correct or withdraw it.

If an implementation is incomplete, narrow its contract.

If prior research already proves an equivalent theorem, acknowledge it.

If a previously reported numerical value changes, record the correction.

If a benchmark does not improve, preserve the result.

If a certificate checker cannot be made sound within the remaining scope, remove the unsupported certificate claim and retain only independently justified numerical evidence.

A narrower correct paper is preferable to a broader paper containing false claims.

---

# PART II — REQUIRED INPUTS AND STARTING STATE

## 6. Previous final research runs

Inspect and preserve:

```text
outputs/parsec_vl/icaps2027-capacity/
    additional-phase1-20261205-r4/
    additional-phase2-20261205-r3/
    additional-phase3-20261205-r2/
```

Also locate the earlier original theoretical Phase 1–3 outputs, including the normal-form and compact-information-tree research.

Principal Phase 3 report:

```text
docs/ICAPS2027_CAPACITY_PHASE3_RESEARCH_REPORT.md
```

Phase 3 mathematical documentation:

```text
docs/icaps2027/capacity_phase3/
```

Phase 3 preregistration SHA-256:

```text
f5cd883c770615e4a7ec1288c8815efba08d96d3ea24cd667c86aa9cd60faa13
```

The previous independent audit verified that all 20 frozen Phase 3 research-module fingerprints matched the supplied anonymous review archive.

Reverify the actual current repository state.

## 7. Required previous documents

Read the complete relevant documentation, especially:

```text
THEOREM_REGISTER.md
ASSUMPTION_LEDGER.md
CONDITIONED_SEPARATION_PROOF.md
ACQUISITION_FORCING_PROOF.md
RESOURCE_ORDER_PROOF.md
INFORMATION_CAPACITY_FEEDBACK.md
JOINT_DEADLINE_CHARGE_THEORY.md
EXPECTED_COUPLING_RELAXATION.md
EXPECTED_EXACTNESS_STATUS.md
REFERENCE_EXACTNESS_CONTRACT.md
FIXED_DEADLINE_CHARGE_REFERENCE.md
PHASE2_CORRECTNESS_REPAIRS.md
PHASE3_DEFECTS_AND_DEVIATIONS.md
PARAMETER_SYMBOLIC_VERIFICATION.md
ANALYTICAL_WITNESSES.md
GAP_DIAGNOSIS.md
HISTORICAL_RECONCILIATION.md
LITERATURE_MATRIX.md
DEVELOPMENT_LOG.md
REPRODUCIBILITY.md
PHASE4_HANDOFF.md
FINAL_STOP_DECISION.md
```

Resolve actual filenames if the repository organization differs.

Do not rely solely on report summaries.

Review the proofs and implementation premises directly.

## 8. Independent diagnostic archives

The user should provide:

```text
PARSEC_VL_Additional_Phase2_Independent_Diagnostics.zip

PARSEC_VL_Additional_Phase3_Independent_Diagnostics.zip
```

Verify their internal checksums.

Preserve the original archives.

Read their README files.

The latest archive contains:

- Executable certificate counterexamples.
- Reference-scope counterexamples.
- Independent numerical reconciliation.
- Confirmatory population diversity analysis.
- Reproduced witness results.
- Independent reference comparisons.
- Strict-below SMT results.
- Reproduction scripts.
- Environment limitations.

Run the supplied scripts against the frozen Phase 3 source before modifying it.

The diagnostics were produced using Python 3.13, system libz3 and no OR-Tools.

Their witness reproduction used analytical floors rather than the original pinned CP-SAT configuration.

Adapt environment paths where required, but do not silently modify the mathematical examples.

## 9. Missing-input policy

If either archive is unavailable, reconstruct the relevant counterexamples from this assignment and the retained documentation.

Record:

- Missing input.
- Reconstructed counterexample.
- Reproduction outcome.
- Differences from the original diagnostic.
- Remaining evidence limitation.

Do not claim exact cross-archive verification without the actual archive.

## 10. Repository preservation

Before changing anything, record:

- Current branch and commit.
- Staged and unstaged changes.
- Existing untracked research files.
- Current merge state.
- Existing source hashes.
- Previous experiment identities.
- Existing archive checksums.
- Dependency versions.
- Available computational resources.

Do not commit, push, reset, abort unrelated work, or delete earlier research evidence.

Create an additive Phase 4 implementation and corrected final run.

Preserve Phase 3 r2 unchanged.

Repairs must not be applied retrospectively to frozen historical artifacts without creating explicit correction records.

---

# PART III — RETAINED SCIENTIFIC EVIDENCE

## 11. Additional Phase 3 principal results

The previous coding-agent report established the following retained findings.

| Measurement | Retained result |
|---|---:|
| Confirmatory attempted models | 324 |
| Supported and evaluated | 318 |
| Unsupported | 6 |
| Positive X6 expected gaps | 106 |
| X7 exact closures | 24 |
| X7 closed or materially reduced | 29 |
| X9 exact closures | 50 |
| X9 closed or materially reduced | 68 |
| X11 exact closures | 74 |
| X11 closed or materially reduced | 88 |
| X11 strict improvements over X6 | 91/318 |
| Additional forced acquisitions | 53 across 34 models |
| Stronger observation earliest starts | 153/318 |
| Stronger pairwise information separation | 138/318 |
| New deadline infeasibilities at X5 points | 52 |
| New budget infeasibilities | 13 |
| Confirmatory semantic cut checks | 479 confirmed |
| Confirmatory certificates | 1,157 verified |
| Theorem-property symbolic queries | 201 UNSAT |
| Historical open intervals evaluated | 51/57 |
| Historical improvements | 1 small improvement |
| Historical newly closed intervals | 0 |
| External gains over strongest Phase 2 evidence | 0/96 |
| Scaling layouts completed | 17/18 |
| Scaling certificates | 97 verified |

These figures describe the frozen Phase 3 results.

Do not assume every figure will remain unchanged after the final repairs.

Reconcile any changes explicitly.

## 12. Independent planner reproduction

The independent planner reproduced:

- 318/318 expected-objective reference values.
- 318/318 robust-objective reference values.
- 318 strict-below expected-objective SMT queries returning UNSAT.
- 318 strict-below robust-objective SMT queries returning UNSAT.
- All 29 analytical witness records.
- All 88 analytical witness checks.
- The frozen numerical audit's passing disposition.
- All 20 frozen research-module hashes.

The 636 strict-below SMT queries provide strong instance-level evidence for the retained original optima.

They do not constitute a proof of general exact-reference correctness.

The independent reference and SMT executions used separately implemented methods supplied in the archive, rerun independently by the planner.

They were not independently authored replacement solvers.

Preserve this distinction.

## 13. Corrected corruption accounting

The Phase 3 report frequently refers to 88 corruption checks.

The independent analysis established:

```text
70 invalid mutations rejected.

18 valid controls accepted.

88 total adversarial/control checks behaved as expected.
```

Do not describe all 88 as corrupted certificates rejected.

Reconstruct the corresponding accounting for every earlier and final verification population.

## 14. Corrected diversity accounting

The complete model fingerprint includes names.

Therefore, fingerprint-distinct does not necessarily mean mathematically distinct.

Independent analysis found:

```text
318 evaluated records.

313 distinct numerical configurations after removing names.

183 distinct under the planner's labeled structural signature.
```

The structural signature is not a canonical graph-isomorphism invariant.

One numerical model appears six times:

```text
broad-compulsory-011
broad-compulsory-023
broad-compulsory-035
broad-compulsory-047
broad-compulsory-059
broad-compulsory-071
```

Retain the original records.

Correct the reporting terminology.

Do not delete duplicates from the frozen population to retroactively change the preregistered experiment.

Provide a secondary deduplicated analysis.

## 15. Sampled versus structured evidence

Independent reconciliation found:

| Population | Evaluated | Open X6 gaps | X9 closed or material | X11 closed or material |
|---|---:|---:|---:|---:|
| Sampled | 124 | 13 | 13 | 13 |
| Structured | 194 | 93 | 55 | 75 |
| Total | 318 | 106 | 68 | 88 |

For the broader sampled population:

```text
74 supported models.

5 open X6 gaps.

All 5 belong to the terminal family.

All 5 closed.
```

This is encouraging generalization evidence, but its open-gap denominator is small.

Do not claim that the method demonstrates broad uniform superiority across arbitrary scheduling structures.

## 16. Strongest mechanism-specific evidence

The new structural methodology X9 operates without exact scenario-group reference calls to generate its structural improvements.

Its result:

\[
68/106
\]

closed or materially reduced gaps is a stronger mechanism-specific headline than the combined X11 result of \(88/106\).

The combined method benefits partly from established scenario grouping.

The paper should report X7, X9 and X11 separately.

Do not attribute all X11 improvements to the new acquisition-forcing theorem.

---

# PART IV — P0: CRITICAL NEW CERTIFICATE DEFECTS

## 17. Highest-priority repair: false DEADLINE certificate

The independent Phase 3 audit discovered a concrete false certificate acceptance.

The mathematical DEADLINE rule is valid for required operations:

\[
o\in M_w
\Longrightarrow
s_{w,o}\leq D_w-p_w(o).
\]

The implementation currently verifies only a `PRESENT` premise.

This is insufficient.

A speculative operation can be physically present in a world while being irrelevant to that world's evidence-ready completion.

Consequently, its execution need not finish by that world's evidence-ready deadline.

## 18. Required reproduction of the W03 counterexample

Use the retained W03 normalized-forcing witness.

There are two worlds A and B, with equal probabilities.

| Operation | Duration | Required in A | Required in B |
|---|---:|---|---|
| Observation H | 2 | Yes | Yes |
| Private K | 3 | Yes | No |

The operations use separate renewable pools.

Target deadlines:

\[
D=(3,2).
\]

Launch H and K at zero in both worlds.

Because the worlds cannot be distinguished before time two, the common K launch is necessary for meeting World A's deadline.

The valid evidence-ready completion vector is:

\[
T=(3,2).
\]

K continues beyond evidence-ready completion in B.

The original physical replay accepts this policy.

The forged certificate introduces:

```text
PRESENT(B,K)

DEADLINE(B,K):
    LATEST(B,K) <= -1

RELEASE(B,K):
    EARLIEST(B,K) >= 0

EMPTY_WINDOW:
    INFEASIBLE
```

The existing checker accepts:

```text
JOINT_DEADLINE_CHARGE_CONFLICT_VERIFIED
```

This is false.

Reproduce this defect against the frozen Phase 3 implementation before repairing it.

## 19. Required DEADLINE repair

Inspect:

```text
capacity_conditioned_check.py
```

and all related producer, verifier and conversion paths.

Require mandatory membership, or a separately proved completion-relevance premise, before deriving a latest start from a world's evidence-ready deadline.

For the existing supported rule, an appropriate check is conceptually:

```python
if o not in g.worlds[w].required:
    raise ValueError(
        "DEADLINE_REQUIRES_MANDATORY_MEMBERSHIP"
    )
```

Adapt this to the actual source architecture.

Do not blindly apply evidence-ready deadlines to all paid operations.

Preserve distinctions among:

- Required evidence.
- Speculative execution.
- Observable termination.
- Resource drain.
- Host return.

If another objective uses physical drain or observable return, establish its separate mathematical deadline rule.

## 20. Required DEADLINE adversarial controls

Add permanent tests covering:

1. A mandatory operation with a valid deadline.
2. A present optional operation with no completion relevance.
3. A forced speculative operation finishing after the world's evidence-ready deadline.
4. A speculative predecessor whose completion is genuinely necessary.
5. A zero-slack mandatory operation.
6. An operation finishing exactly at the deadline.
7. A forged deadline on a different world.
8. A valid acquisition certificate extended with a false deadline.
9. A rehashed false infeasibility certificate.
10. An original feasible physical policy contradicting the forged certificate.

The checker must reject the false certificate for the correct mathematical reason, not merely because its checksum changed.

## 21. Second critical repair: certificate-to-cut scope confusion

Inspect:

```text
capacity_joint_master.from_certificate
```

The current conversion routine verifies a certificate, then treats non-`INFEASIBLE` targets as acquisition implications.

This is unsound.

A timing fact such as:

\[
s_{B,K}\geq0
\]

conditional on K executing does not imply:

\[
K\in P_B.
\]

The certificate verifier and the downstream cut converter have different proof obligations.

A valid certificate submitted to an inappropriate interface must not become an invalid optimization constraint.

## 22. Required reproduction of the invalid master bound

Use the independent diagnostic W03 variant with expenditure weight four.

The original optimum is:

\[
OPT=\frac{11}{2}.
\]

A genuine earliest-start certificate for K in B is valid.

However, the current converter interprets it as:

```text
world: B
identity: K
core: empty
```

The empty core produces an unconditional acquisition requirement.

The resulting master lower bound becomes:

\[
L=\frac{13}{2}.
\]

Therefore:

\[
L>OPT.
\]

This is an independently reproduced invalid lower-bound construction.

It is not merely a cosmetic status-label defect.

Reproduce it, preserve the original failing artifact and repair the complete interface.

## 23. Required converter repair

Permit only certificate target types with a proved conversion.

Under the current intended master architecture, these should be:

```text
PRESENT
INFEASIBLE
```

Reject other targets unless a specific valid mathematical conversion is established.

Examples:

```text
EARLIEST
LATEST
ORDER
SEP
SEP0
```

Check both:

- The target type.
- The verified mathematical claim scope.

Do not rely on a generic `VERIFIED` Boolean.

Validate the world, identity, conditioning core, threshold, strictness and external query.

A valid proof object is not automatically valid for every downstream use.

## 24. Required cross-interface adversarial testing

Construct a complete permitted-versus-rejected conversion matrix.

For each supported certificate family, deliberately submit it to:

- Acquisition cut conversion.
- Deadline-conflict conversion.
- Budget-conflict conversion.
- Expected-master ingestion.
- Original-optimality verification where relevant.

Verify that only mathematically authorized conversions succeed.

Include:

- Valid earliest-start certificate.
- Valid latest-start certificate.
- Valid separation certificate.
- Valid resource-order certificate.
- Valid conditional purchase certificate.
- Valid unconditional purchase certificate.
- Valid infeasibility certificate.
- Incorrectly typed certificate.
- Correct certificate with an altered external query.
- Valid certificate with an intentionally mismatched conditioning core.

The exact \(13/2>11/2\) counterexample must become a permanent regression.

## 25. Reassess certificate soundness theorem T3.12

The previous certificate soundness claim is currently too broad.

The independent audit has refuted it for the existing implementation.

After repairs, formulate a precise soundness theorem for the supported checker and converter.

It should establish:

1. Every accepted primitive fact follows from the original model and conditioning query.
2. Every derived fact follows from valid earlier premises.
3. Every accepted purchase implication is logically justified.
4. Every accepted conflict excludes only genuinely impossible combinations.
5. Every converted optimization constraint preserves all original feasible policies.
6. Every reported lower bound from those constraints is valid under the declared objective.

Do not conflate these separate obligations.

If a complete general certificate-soundness proof remains unavailable, narrow the final claim accordingly.

---

# PART V — P0: EXACT REFERENCE REPAIR

## 26. Third newly discovered defect: required optional operations

The joint reference advertises support for `require` and `forbid` constraints.

For timed dispatch, its default action universe considers the union of mandatory identities.

An identity explicitly required by a query may not belong to that union.

This can cause false `INFEASIBLE_PROVEN` results.

## 27. Required counterexample

Construct the independently identified single-world model:

| Identity | Duration | Charge | Original mandatory status |
|---|---:|---:|---|
| H | 2 | 0 | Mandatory |
| X | 1 | 1 | Optional |

Both operations can run concurrently.

Query:

```text
require = X

deadline = 2

objective = minimum acquisition charge
```

The default reference reports:

```text
INFEASIBLE_PROVEN
```

But the legal original policy launches H and X at zero.

All-action enumeration returns:

```text
OPTIMAL

Minimum charge = 1

Completion = 2
```

Original physical replay accepts it.

Reproduce and preserve this discrepancy.

## 28. Required reference repair

For a query with required optional identities:

- Include every query-required identity in the legal action universe.
- Include all necessary predecessors and supporting physical identities.
- Preserve guards and adoption semantics.
- Preserve irreversible charges and renewable demands.
- Preserve nonanticipativity.
- Preserve the correct execution contract.

Also inspect the reference stopping condition.

A state must not be considered complete merely because the original mandatory operations are finished if query-imposed requirements remain unsatisfied.

Where necessary, use complete legal-action enumeration.

If a query cannot be supported correctly, explicitly reject it rather than returning false infeasibility.

## 29. Reference-query contract

Create a precise supported-query matrix covering:

| Query | Required disposition |
|---|---|
| Pure robust completion | Exact within proved scope |
| Additive expected objective | Exact within proved scope |
| Fixed-deadline minimum charge | Exact within proved scope |
| Required mandatory identity | Supported |
| Required optional identity | Correctly supported or explicitly rejected |
| Forbidden identity | Correctly supported |
| Required and forbidden same identity | Correctly rejected or proved infeasible |
| Affine bottleneck | Only through a proved reference |
| Weighted bottleneck plus expected charge | Correct frontier-based reference or unsupported |
| Lexicographic objective | Correct frontier-based reference or unsupported |
| Information-event dispatch | Proved scope or unsupported |
| Strict local-event dispatch | Preserve optional dispatch-enabling actions |

Do not advertise exactness merely because a query mode exists in the API.

## 30. Additional targeted reference controls

Test:

- Optional identity with mandatory predecessor.
- Optional identity with optional predecessor.
- Query-required acquisition in only one world.
- Required acquisition that forces speculative presence in another world.
- A required operation with no irreversible charge.
- A forbidden operation needed by a required operation.
- Query completion after original evidence-ready completion.
- Required launch versus required completion.
- Zero-charge optional dispatch-enabling work.
- Multiple query-required identities.
- Pathwise actor-budget limits.
- Replayed feasibility of returned optimal policies.

Explicitly define whether `require` means acquisition, physical launch, or physical completion.

The reference and original replay must agree.

## 31. Revalidate inherited reference defects

Retain and rerun the earlier counterexamples:

```text
Strict local-event reference:
    false optimum 12 versus true optimum 11.

Weighted-affine reference:
    false 34/3 versus true 32/3.

Lexicographic reference:
    false (10,4/3) versus true (10,2/3).
```

Ensure that unsupported objectives remain rejected or are handled by the correct independent frontier implementation.

Do not reintroduce per-subtree objective minimization where global bottleneck coupling makes it invalid.

---

# PART VI — P0: REMAINING PHASE 3 OPERATIONAL DEFECTS

## 32. Repair C-11: non-cooperative time limits

The final Phase 3 run stalled because the exact reference behind X10 checks its time limit only between search nodes.

One search node can enumerate all subsets of the eligible operations.

Consequently, a nominal ten-second group-reference call ran for more than thirty minutes.

The final r2 run required an external 1,800-second per-task budget.

This caused six historical models and one scaling model to remain unevaluated.

Repair the defect.

## 33. Cooperative runtime budget requirements

Check time and work budgets inside all potentially expensive operations, including:

- Eligible-operation subset enumeration.
- Action-batch generation.
- Recursive state expansion.
- Frontier combination.
- Candidate-state materialization.
- Expected-master threshold enumeration.
- Master branch-and-bound nodes.
- Scenario-group subset generation.
- Group aggregation basis enumeration.
- Certificate reconstruction.
- Expensive interval queries.
- Inner expected-relaxation calls.

Use a monotonic clock.

Propagate remaining budgets to nested calls.

Do not repeatedly reset a global computation budget when entering a new subproblem.

A timeout must return a well-defined limited disposition.

## 34. Preserve valid partial evidence

When X10 reaches a limit:

- Preserve valid X6, X7, X8 and X9 results already obtained.
- Preserve independently checked group lower bounds completed before the limit.
- Preserve verified certificates.
- Preserve an original feasible incumbent if one exists and has been replayed.
- Do not substitute an unsupported exact group optimum.
- Do not discard the entire benchmark row merely because an optional expensive comparator failed.

Every evaluation should produce a structured result record, even when one component is limited.

Use explicit statuses:

```text
EXACT

VALID_LOWER_BOUND

FEASIBLE_INCUMBENT

CERTIFIED_BRACKET

TIME_LIMIT

WORK_LIMIT

PARTIAL_COMPONENTS

UNSUPPORTED

ERROR
```

Define precisely which statuses can contribute to the final combined bound.

## 35. Runtime budget regression

Create controlled tests with:

- Many simultaneously eligible operations.
- Exponential action-batch enumeration.
- Large frontier combinations.
- Many candidate master thresholds.
- Expensive scenario-group aggregation.
- Very small configured budgets.

Verify that the implementation checks the budget cooperatively.

Measure actual elapsed time and overshoot.

Avoid fragile unit tests that assume an exact host-dependent millisecond runtime.

Use deterministic work-limit tests where possible, supplemented by controlled wall-clock tests.

Do not claim a hard real-time guarantee if external library calls cannot be interrupted.

A process-level safety budget may remain as defense in depth, but it should not replace cooperative internal accounting.

## 36. Repair C-12: PSPLIB rational parsing

Two frozen PSPLIB tasks lost their result rows after computing bounds because the final comparison attempted to compare a `Fraction` against a JSON string.

Affected task identities:

```text
j3013_6
j3029_8
```

They correspond to four overlay records.

The previous supplementary computation established no improvement and no violation on these records.

Repair the parsing boundary.

## 37. Required numeric-type audit

Audit all relevant raw-result ingestion for:

- Rational strings.
- Integers.
- Exact rational values.
- JSON nulls.
- Infinity representations.
- Decimal strings.
- Missing values.
- Limited-result markers.
- Objective vectors.

Use canonical exact rational conversion where scientifically appropriate.

Do not silently convert exact fractions into binary floating-point values for mathematical comparisons.

Check:

- Historical lower bounds.
- Known exact optima.
- PSPLIB retained values.
- Expected-objective thresholds.
- Master values.
- Certificate fields.
- Report and table regeneration.

Add permanent regressions for the two PSPLIB failures.

## 38. Recover affected evaluations

Rerun all 57 historical positive-width instances and all 18 scaling layouts with the corrected cooperative limits.

In particular, attempt the six previously limited historical identities:

```text
pub-larger-006
pub-larger-017
pub-larger-019
pub-larger-028
pub-larger-041
pub-larger-052
```

Previously limited scaling identity:

```text
scale3-deep-64-32-2-2
```

Successful completion means that valid structural results and explicit comparator dispositions are retained.

It does not require solving every exponential reference to exact optimality.

Do not spend unlimited compute attempting to force exact completion.

---

# PART VII — P0: ASSUMPTION AND SEMANTIC CONSISTENCY

## 39. Correct the A7 assessment

The Phase 3 report describes A7 as unenforced:

> Positive duration for positive-demand operations.

The independent planner inspected the actual validator chain:

```text
CapacityProblem.validate()

    → BackboneModel.errors()
```

The inherited validator rejects zero-duration operations.

The diagnostic zero-duration observation returned:

```text
INVALID_WORLD_FIELDS
```

Thus, A7 is effectively enforced through the archived validated-model path.

Do not continue describing it as globally unenforced without qualification.

## 40. A7 defense in depth

Verify that every public engine, checker and reference entry point actually invokes the required model validation.

Inspect direct helper calls that may bypass validation.

Where appropriate:

- Add explicit positive-duration checks.
- Add local assertions to resource-order deductions.
- Reject unsupported zero-duration operations.
- Correct the written assumption ledger.

Do not broaden the theorem to zero-duration physical operations merely to remove an assumption.

The current research does not require such an extension.

## 41. Information-event dispatch consistency

The Phase 3 documentation declares:

```text
INFORMATION_EVENT
```

unsupported.

The joint reference rejects it.

However, the propagation engine and conditioned checker accept some information-event models.

The independent audit reproduced this mismatch.

Determine the precise mathematically justified scope.

Two acceptable outcomes are:

### Outcome A — Consistent rejection

Reject information-event models across the relevant public interfaces where the theorem contract does not support them.

### Outcome B — Proved relaxation support

Establish that the relevant information-event policies are a subset of the supported timed-policy contract, so the necessary deductions remain valid.

Then explicitly distinguish:

- Supported necessary-bound calculation.
- Supported exact original reference.
- Supported original-policy construction.
- Unsupported execution semantics.

Do not assume every interface must support exactly the same scope, but document and enforce the distinctions.

## 42. Cumulative execution semantics ledger

Create a final authoritative semantic ledger covering:

- Timed dispatch.
- Strict local-completion dispatch.
- Information-event dispatch.
- Observation-before-dispatch equality.
- Timing and survival observations.
- Mandatory observations.
- Optional informative observations.
- Noninformative optional operations.
- Physical releases.
- Observable releases.
- Hidden releases.
- Guards.
- Artifact availability.
- Adoption.
- Evidence-ready completion.
- Observable termination.
- Physical drain.
- Host-return objectives.

For each semantic feature, identify which theorem, implementation, checker and reference supports it.

Use machine-readable capability declarations where useful.

Unsupported inputs must not silently enter a stronger claimed theorem.

---

# PART VIII — P0: COMPLETE CERTIFICATE TRUST-BOUNDARY AUDIT

## 43. Why this audit is mandatory

The project has repeatedly experienced the following pattern:

- Large mathematical test populations pass.
- Certificate corruption suites pass.
- Independent audits pass.
- A subsequent semantic counterexample exposes a missing proof premise.

Therefore, do not simply add the three newly discovered counterexamples and stop.

Perform a complete rule-by-rule proof-obligation review.

## 44. Required proof-obligation matrix

For every certificate rule, provide:

```text
Rule identity

Mathematical statement

Required original model assumptions

Required premises

Whether each premise is unconditional or conditional

World and identity binding

Strict inequality semantics

Infinity semantics

Conclusion

Producer implementation

Checker implementation

Downstream permitted uses

Independent positive controls

Independent negative controls

Known limitations

Final verification disposition
```

The checker must reconstruct the actual premises, not trust a producer's claim that they were satisfied.

## 45. Mandatory rule families

Audit at least:

```text
MANDATORY
PRESENT
RELEASE
DEADLINE
BACKWARD
PRECEDENCE

ORDER
ORDER_EARLIEST
ORDER_LATEST
ORDER_CYCLE

SEP_BASE
SEP_PERMANENT
SEP_CLOSURE

FORCE
FORCED_ILLEGAL

BUDGET
EMPTY_WINDOW
ENERGETIC
SHAVE

PARAMETRIC_INTERVAL
CONFLICT_CORE
ACQUISITION_IMPLICATION
DEADLINE_CONFLICT
```

Resolve actual rule identifiers in the implementation.

Include inherited scalar and expected-objective certificate rules.

## 46. Conditional versus unconditional facts

This is a central requirement.

Distinguish:

\[
o\in P_w
\]

from:

\[
o\in P_w\Rightarrow s_{w,o}\geq e
\]

and:

\[
o\in P_w\Rightarrow s_{w,o}\leq q.
\]

A timing bound on an optional operation is generally conditional on its presence.

It cannot establish presence by itself.

Similarly, a world's completion deadline does not automatically bound every physically present identity.

Check these distinctions throughout:

- Rule derivation.
- Proof serialization.
- Certificate verification.
- Proof dependency extraction.
- Cut conversion.
- Master ingestion.
- Objective evaluation.

## 47. Independent verification of proof dependencies

Check that:

- Premises belong to the correct world.
- Premises refer to the correct physical identity.
- Premises are derived from the correct conditioning query.
- Every referenced fact exists.
- Fact dependencies are acyclic.
- All required premises are used.
- No undeclared premise is introduced.
- No conditional fact is treated as unconditional.
- No invalid conclusion can become valid merely through rehashing.

Acyclicity alone does not establish soundness.

An acyclic proof using an invalid rule remains invalid.

## 48. Parametric interval certificate audit

Review T3.7 and its implementation carefully.

For each claimed interval of valid deductions:

- Verify the conditioning ray.
- Verify deadline slopes.
- Verify each rule's validity region.
- Verify strict and non-strict endpoints.
- Verify forcing thresholds.
- Verify envelope transitions where relevant.
- Verify interval intersections.
- Verify all assumptions required throughout the interval.

Do not infer validity over an interval from sampled points.

The earlier Phase 2 false scalar certificate is a permanent reminder of this issue.

If a rule is valid only at one exact deadline point, retain point-only support.

Do not extrapolate it.

## 49. Conflict-core audit

For a conflict core containing only selected world deadlines:

- Identify every deadline coordinate used by the proof.
- Preserve indirect dependencies.
- Preserve dependencies through transferred latest-start facts.
- Preserve dependencies through information separation.
- Preserve dependencies through prior forced acquisitions.
- Verify the final condition independently.

A sufficient core need not be minimal.

Do not claim minimality unless independently proved.

Test removal of necessary deadline conditions.

A conflict must not remain accepted after its supporting condition has been unjustifiably weakened.

## 50. Master optimality verification

Separate:

1. Validity of the master constraints.
2. Exactness of the master optimizer.
3. Validity of the master objective.
4. Validity of the master lower bound.
5. Completeness of the cut-generation loop.
6. Original physical optimality.

The existing expected master is exact only for its retained cut set.

It may return an infimum that is not attained.

A `NO_VIOLATED_CUT` result does not establish original feasibility.

A correct master optimum can remain strictly below the original optimum.

Preserve these distinctions in code, certificate statuses and paper claims.

## 51. Proof-checker independence

Determine which checker components share implementation with the producer.

In particular, inspect shared:

- Energetic separator routines.
- Arithmetic utilities.
- Normalized model preparation.
- Objective computation.
- Physical release preparation.
- Deadline-threshold generation.

Shared exact arithmetic utilities are acceptable.

But if the checker and producer depend on the same unverified mathematical separator, describe the trust boundary accurately.

Do not call the verifier fully independent if it reproduces the same potentially defective routine.

Use targeted independent implementations or exact physical references to challenge critical shared components.

## 52. New adversarial verification strategy

The final corruption suite should be organized around proof obligations rather than random mutations alone.

For each rule:

1. Construct a valid proof.
2. Remove or alter one essential premise.
3. Keep all unrelated metadata valid.
4. Rehash the certificate.
5. Attempt verification.
6. Verify rejection for the intended mathematical reason.

Also deliberately submit genuine certificates to incorrect downstream interfaces.

The previous certificate-to-cut defect demonstrates why this is necessary.

## 53. Required adversarial categories

Include:

- Mandatory membership omission.
- Optional operation deadline.
- Missing physical presence.
- Wrong conditional scope.
- Wrong world.
- Wrong identity.
- Wrong predecessor.
- Incorrect physical duration.
- Incorrect renewable demand.
- Incorrect capacity.
- Missing budget coordinate.
- Incorrect guard.
- Missing distinguishing observation.
- Wrong first-separation date.
- Incorrect survival interpretation.
- Wrong observation/dispatch equality.
- False resource order.
- Circular proof.
- Missing proof premise.
- Wrong strictness.
- Wrong parametric interval.
- Incorrect conflict-core reduction.
- Incorrect certificate conversion.
- Duplicate acquisition charge.
- Wrong probability accounting.
- Incorrect external objective.
- False exact master status.
- False original-optimality status.
- Incorrect historical provenance.
- Incorrectly retained partial result.

Preserve valid controls.

Report rejected attacks and accepted controls separately.

## 54. Final certificate acceptance gate

The publication-critical gate must require:

```text
Zero known accepted false DEADLINE certificates.

Zero known accepted false acquisition implications.

Zero known invalid certificate-to-cut conversions.

Zero known invalid original lower bounds.

Zero known accepted false original-optimality certificates.

Zero known accepted false historical exact intervals.

Zero known unsupported exact-reference claims.

Zero unresolved rule-level semantic counterexamples within the final claimed scope.
```

A finite test campaign cannot establish universal correctness by itself.

These conditions must be combined with a complete written argument for the retained proof rules and interfaces.

If a known defect cannot be repaired, quarantine the affected capability.

Do not mark the entire checker sound while a counterexample remains.

---

# PART IX — P0: FINAL MATHEMATICAL PROOF REVIEW

## 55. Establish one canonical theorem register

The project has accumulated mathematical results across six principal research phases.

Create one final theorem register.

Do not require a reviewer to reconstruct the current theorem statements by reading successive superseded reports.

For each result, provide:

```text
Canonical theorem identity

Previous theorem identities

Exact final statement

Assumptions

Definitions

Complete proof

Dependence on other theorems

Supported objectives

Supported execution semantics

Physical resource scope

Complexity scope

Counterexamples

Independent validation

Implementation correspondence

Prior-art status

Human review status

Publication disposition
```

Clearly identify superseded or repaired theorem versions.

## 56. Priority theorem 1: observe-early, commit-late normal form

Reaudit the original exact normal-form theorem.

For every feasible supported policy \(\pi\), the normalized policy is claimed to satisfy:

\[
T_w^{NF}\leq T_w^\pi
\]

and:

\[
P_w^{NF}\subseteq P_w^\pi.
\]

Review:

- Mandatory causal backbone.
- Earliest observation execution.
- Start-independent observations.
- Virtual emulation.
- Information preservation.
- Timing and survival information.
- Guard-safe omission.
- Artifact adoption.
- Residual release constraints.
- Mandatory predecessor closure.
- Noninformative discretionary identities.
- At-most-once physical execution.
- Irreversible cost accounting.
- Ample renewable capacity.

Identify the exact point at which the normal-form proof would fail under general finite capacity.

Do not allow the capacity-free theorem to be interpreted as a general capacity-constrained normalization theorem.

## 57. Priority theorem 2: greatest deadline table

Reaudit the greatest feasible start table:

\[
q_{v,o}(D)
=
\min_{\substack{
w:o\in M_w\\
D_w-\ell_w(o)<\delta(w,v)
}}
[D_w-\ell_w(o)].
\]

Verify:

- Empty minimum equals infinity.
- Required tails.
- Exact equality semantics.
- Permanent indistinguishability.
- Fixed observation starts.
- Release legality.
- Predecessor feasibility.
- Greatest-table ordering.
- Necessary presence.
- Sufficiency under the supported exact model.

Retain the distinction between greatest starts and earliest realization.

## 58. Priority theorem 3: least acquisitions and minimum budgets

Reaudit:

\[
P_v^D\subseteq P_v^\pi
\]

for every policy meeting \(D\), and:

\[
B_j^{\min}(D)=\max_v c_j(P_v^D).
\]

Verify that:

- Physical identities are not double counted.
- Costs are nonnegative.
- Vector budget coordinates are treated independently.
- Shared purchases are represented consistently.
- The theorem establishes simultaneous least paid sets under the supported contract.
- Finite-capacity extensions preserve only the justified necessary direction unless sufficiency is separately established.

This result is a principal candidate for the main paper.

## 59. Priority theorem 4: original start transfer

Reaudit the result that a finite normalized residual latest-start entry yields a necessary original physical acquisition and latest start, even when original observations are delayed.

Check carefully:

- The virtual emulation relationship.
- The original physical start preservation.
- Distinctions between normalized and actual observation times.
- Physical predecessor identities.
- Guard and adoption assumptions.
- World-specific mandatory obligations.
- Renewable-resource relaxation direction.

A false start-transfer premise could invalidate a large portion of the later finite-capacity theory.

Treat this proof as publication-critical.

## 60. Priority theorem 5: conditioned information separation T3.2

Review:

\[
\delta^\pi(w,v)
\geq
\min_{h\in H_{wv}}
\left[
\max(E_{w,h}^{D},E_{v,h}^{D})
+
\min(p_w(h),p_v(h))
\right].
\]

Verify:

- Completeness of distinguishing observation channels.
- Common causal launch before distinction.
- Positive observation durations.
- Timing and survival information.
- Differing outcomes.
- Alternative distinguishing observations.
- Observable release assumptions.
- Permanent indistinguishability.
- Exact strictness semantics.

The written proof's broader zero-duration discussion should be removed or separately justified.

The supported validator already rejects zero-duration operations.

## 61. Priority theorem 6: resource-induced acquisition forcing T3.4

Review:

\[
o\in M_v,\qquad
s_{v,o}^\pi\leq x,\qquad
x<\underline{\delta}_{wv}(D)
\]

implies:

\[
o\in P_w^\pi
\]

and:

\[
s_{w,o}^\pi\leq x.
\]

Ensure the theorem also correctly handles previously proved necessary nonmandatory presence in the source world.

Establish the exact premise required for such propagated forcing.

At equality, a world-specific launch may become legal.

Do not replace strict inequality with non-strict inequality without a valid strict lower-bound premise.

This theorem is one of the strongest principal contribution candidates.

## 62. Priority theorem 7: iterative soundness T3.5

Review the induction over proof facts.

Establish that each deduction preserves necessity for every original feasible policy satisfying the conditioning deadlines.

Verify that the theorem's actual premise set matches the repaired checker.

Do not include invalid or merely heuristic propagation rules in the formal soundness claim.

## 63. Priority theorem 8: finite convergence T3.6

The independent planner identified a gap in the written convergence argument.

The current lattice proof uses bounds related to maximum finite deadlines and total processing durations.

It does not explicitly account for:

- Arbitrarily late physical releases.
- Operations without finite latest-start windows.
- Models with all deadlines infinite.
- Infinite separation dates.
- Possible inconsistent precedence cycles.

Complete the proof or restrict it.

Possible repair directions include a valid global finite bound derived from releases and acyclic precedence paths, provided every supported deduction respects that bound.

Do not invent a bound without proof.

If the complete convergence proposition cannot be established, retain only:

- Sound bounded-round propagation.
- Finite identity-presence changes.
- Finite order changes where proved.
- Empirically observed propagation rounds.

The main paper does not require a broad convergence theorem.

## 64. Priority theorem 9: parametric implications T3.7

Review the proof that a deduction holds throughout its certified deadline interval.

Check:

- Positive ray directions.
- Strict endpoints.
- Point-only deductions.
- Different world conditioning thresholds.
- Finite and infinite interval endpoints.
- Dependence on resource-order premises.
- Dependence on prior acquisition forcing.
- Validity of core extraction.
- Conversion into master implications.

Do not claim an exact complete parametric frontier for the Phase 3 relaxation.

Only certified intervals and their justified consequences were established.

## 65. Priority theorem 10: expected master T3.8

Prove that every original feasible policy maps to a feasible master solution with an objective no greater than the original objective.

Verify:

- Mandatory purchase indicators.
- Deadline floors.
- Nonnegative charges.
- Valid deadline conflicts.
- Valid acquisition implications.
- Budget constraints.
- Exact rational thresholds.
- No double-counting of purchases.
- No double-counting of delays.
- Correct probability masses.

Do not equate exact master optimization with exact original scheduling.

## 66. Priority theorem 11: Theorem P

Reaudit the inherited exact parametric energetic relaxation.

Preserve the distinction between:

- Established ordinary energetic reasoning.
- Exact energetic separation.
- Exact uniform-shift parametric bounds from prior research.
- Information-dependent operation presence and necessary windows.
- Heterogeneous affine rays.
- Exact necessary-relaxation optimization.
- Exact original physical scheduling.

Reverify the true `param-063` optimum:

\[
\frac{88}{21}.
\]

Ensure the forged:

\[
\frac{13}{3}
\]

certificate is rejected.

Review all interval-exclusion repairs.

Theorem P should be included only at an appropriate level of detail in the final paper.

## 67. Priority theorem 12: complexity results

Reaudit the inherited:

- Loose-budget expected optimization by closure.
- Fixed-world binding-budget XP results.
- Strong-hardness results.
- Chance-deadline complexity.
- Optional-information strong NP-completeness.
- Compact information-tree complexity.
- Parametric rational complexity.
- Phase 3 master exponential dependence.

Verify encoding lengths, rational arithmetic, reduction directions and supported assumptions.

Do not confuse polynomial fixed-query propagation with polynomial overall expected optimization.

Complexity results that are mathematically valid but peripheral to the main narrative may remain supplementary.

## 68. Closedness question

The multidimensional deadline-relaxation closedness question remains unresolved in the report.

Inspect whether the previous upward-closure and positive-ray attainment argument applies to exactly the same relaxation.

If the proof can be completed with minimal work, record it.

Otherwise:

- Mark the result unresolved.
- Retain accurate bracket statuses.
- Remove any statement requiring unproved closedness.

Do not turn this into another broad mathematical investigation.

---

# PART X — HUMAN MATHEMATICAL REVIEW

## 69. Mandatory human-review distinction

No result has received independent human mathematical review.

The coding agent must not falsely claim that automated proof inspection, an SMT check or an AI-generated reviewer response constitutes human approval.

Prepare a human-readable proof-review dossier for the authors and advisor.

Actual human review must be performed by a human reviewer.

If it has not occurred by the end of the coding assignment, record:

```text
HUMAN_REVIEW_PENDING
```

Do not mark it passed.

## 70. Human-review packet

Provide a concise principal proof dossier containing:

1. The mathematical model.
2. The original normal-form theorem.
3. Greatest deadline table.
4. Least acquisitions and minimum budgets.
5. Original physical start transfer.
6. Conditioned separation.
7. Resource-induced acquisition forcing.
8. Joint deadline-charge implication.
9. Expected master validity.
10. The three-operation analytical witness.

For each theorem, include:

- Statement.
- Assumptions.
- Complete proof.
- Why the result is needed.
- Potential weak points.
- Counterexample outside the scope.
- Closest prior work.
- Specific review questions.

The advisor should not need to read hundreds of pages of development history to evaluate the main mathematical contribution.

## 71. Proof-review questions

Ask the human reviewer to examine:

- Is the mathematical model well defined?
- Is nonanticipativity formulated correctly?
- Are all observation channels included?
- Are timing and survival handled correctly?
- Are equality conventions consistent?
- Are mandatory and speculative identities distinguished?
- Are original resource constraints relaxed in the correct direction?
- Is the least-acquisition characterization genuinely sufficient in its exact scope?
- Are the finite-capacity deductions necessary for all original feasible policies?
- Are the joint deadline-charge cuts mathematically valid?
- Are the proof-conversion interfaces sound?
- Are the novelty claims justified relative to known results?

Provide a review-response template with pass, concern, counterexample and required revision fields.

Do not fabricate a completed human response.

---

# PART XI — P0: FINAL ORIGINALITY AND PRIOR-ART DIFFERENTIATION

## 72. Scientific priority

Originality is now one of the largest remaining publication risks.

Do not perform another superficial literature search that merely collects papers with similar keywords.

The objective is to determine whether the principal theorem statements are genuinely differentiated from their closest established mathematical counterparts.

## 73. Priority literature areas

Investigate primary literature on:

### A. Conditional temporal networks

- Conditional simple temporal networks.
- Dynamic consistency and controllability.
- Conditional temporal networks with uncertainty and resources.
- Instantaneous reaction.
- Temporal networks with decisions.
- Observation-dependent temporal constraints.

### B. Decision-dependent information

- Endogenous uncertainty.
- Decision-dependent observation times.
- Conditional nonanticipativity.
- Information-dependent scenario refinement.
- Multistage stochastic optimization.
- Scheduling with endogenous information discovery.

### C. Contingent resource scheduling

- Adaptive project scheduling.
- Stochastic resource-constrained project scheduling.
- Contingent execution.
- Resource-dependent information availability.
- Conditional activity presence.

### D. Constraint propagation

- Optional-activity propagation.
- Presence-variable reasoning.
- Disjunctive scheduling.
- Detectable precedence.
- Edge-finding.
- Cumulative resource propagation.
- Energetic reasoning.

### E. Decomposition

- Logic-based Benders decomposition.
- Scenario grouping.
- Partial restoration of nonanticipativity.
- Conditional scenario decomposition.
- Joint time-cost conflict cuts.

### F. Parametric resource bounds

- Exact parametric energetic bounds.
- Carlier and coauthors' related work.
- Uniform and heterogeneous deadline shifts.
- Deadline-dependent resource-window optimization.

## 74. Full-text review requirement

Where legally accessible, read the actual relevant formulations, definitions, theorem statements and proof arguments.

Do not rely exclusively on:

- Titles.
- Abstracts.
- Citation snippets.
- Search-engine summaries.
- Terminological differences.

For each nearest paper, record:

```text
Full bibliographic citation

Verified publication venue and year

DOI or stable URL

Relevant section/page/theorem

Original mathematical model

Original result

Mapping from our notation to theirs

Equivalent assumptions

Different assumptions

Equivalent conclusions

Different conclusions

Whether their result implies ours

Whether our result implies theirs

Remaining differentiation

Unresolved uncertainty
```

If full text is unavailable, explicitly record that limitation.

Do not claim the theorem is absent from inaccessible literature.

## 75. Required equivalence investigations

Determine whether prior work already establishes equivalent results for:

1. Earliest mandatory observation normalization with irreversible acquisitions.
2. Worldwise subset dominance of paid identities.
3. Greatest deadline-feasible starts under progressive information.
4. Simultaneous minimum sufficient shared vector budgets.
5. Original physical start-window transfer.
6. Resource-conditioned information-separation lower bounds.
7. Necessary cross-world activity presence caused by delayed information.
8. Deadline-conditioned acquisition-charge implications.
9. Bidirectional information-resource propagation.
10. Exact parametric information-dependent resource bounds.

The strongest novelty claim may lie in the combination of several results rather than in every individual lemma.

## 76. Explicit differentiation from established techniques

Do not claim originality for:

- Classical disjunctive ordering.
- Classical energetic reasoning.
- Generic max–min closure.
- Generic information trees.
- Generic conditional nonanticipativity.
- Generic scenario grouping.
- Generic Benders-style cut generation.
- Standard branch and bound.
- Standard rational linear programming.
- Generic proof dependency DAGs.

The proposed differentiated content is the specific acquisition structure and the resource-conditioned cross-world purchase deductions.

Establish the strongest precise claim that remains defensible.

## 77. Literature disposition categories

Classify each principal result:

```text
ESTABLISHED_PRIOR_ART

DIRECT_EQUIVALENCE

KNOWN_SPECIALIZATION

USEFUL_METHODOLOGICAL_INTEGRATION

PLAUSIBLY_DIFFERENTIATED

SUBSTANTIALLY_DIFFERENTIATED

LITERATURE_UNRESOLVED
```

A limited search finding no equivalent theorem is not proof of originality.

If direct equivalence is found, narrow the contribution.

Do not conceal it to preserve a higher publication-readiness rating.

## 78. Final novelty statement

Produce a carefully scoped novelty statement of approximately 150–300 words.

It should be suitable as a basis for the manuscript's contribution paragraph.

Also produce:

- A stronger candidate formulation requiring human confirmation.
- A conservative formulation supported by the completed review.
- A list of novelty statements that must not be used.

Do not guarantee that reviewers will consider a result novel.

---

# PART XII — P0: SYMBOLIC VERIFICATION CORRECTIONS

## 79. Correct symbolic evidence descriptions

The previous Phase 3 report contains bounded symbolic verification.

The actual principal outcomes are:

```text
201 theorem-property UNSAT results.

0 theorem-property SAT counterexamples.

48 SAT controls.

1 UNSAT control.

20 vacuous queries.

0 UNKNOWN or TIMEOUT.
```

The 201 theorem-property results include two group-arithmetic cases for:

```text
m = 3
m = 4
```

Do not claim V19 coverage for \(m=2\) unless newly and independently executed.

## 80. Correct parameter domains

The independent inspection found symbolic processing durations and deadlines within bounded boxes, including:

```text
Processing durations: [1/2, 6]

Deadlines: [0, 40]
```

Other quantities, including releases in the inspected implementation, are fixed within a structure.

Audit the exact symbolic encoding.

Clearly distinguish:

- Symbolic durations.
- Symbolic deadlines.
- Fixed releases.
- Fixed resource demands.
- Fixed capacities.
- Fixed charges.
- Enumerated structural choices.
- Concrete objective checks.

Do not describe fixed parameters as symbolically quantified.

## 81. Correct structural counts

The symbolic population contains:

```text
24 witness records.

18 distinct structure keys.

2 group-arithmetic configurations.
```

Verify these counts.

Do not describe 24 witness records as 24 structurally distinct mathematical graphs unless justified.

## 82. Investigate V16 active forcing sources

The independent planner identified a possible issue in the V16 two-round symbolic implementation.

The minimum latest-start expression appears to include all candidate forcing-source worlds rather than only the currently active forcing incidences.

Investigate this carefully.

For a necessary latest-start deduction obtained from several forcing sources, the minimum must only use sources whose forcing premises hold.

Construct a targeted symbolic model containing:

- At least three worlds.
- Multiple candidate forcing sources.
- At least one active source.
- At least one inactive source.
- An inactive source with a smaller candidate latest start.

Determine whether the encoding can derive an unjustifiably strong bound.

If the concern is valid, repair and rerun affected symbolic checks.

If the concern is not valid, provide the exact logical reason.

Do not treat the suspected issue as an established invalid theorem until reproduced.

## 83. W23b equality control

The previous equality control on W23b is UNSAT.

It lacks discriminatory power for that structure.

Do not count it as a successful positive control.

Preserve it and explain why it is ineffective.

Add a minimal equality-sensitive control where:

- A strict forcing condition holds before the distinguishing date.
- A world-specific launch is legal exactly at the distinguishing date.
- Replacing strict inequality with non-strict inequality would produce a false conclusion.

This is a targeted verification repair, not a new benchmark campaign.

## 84. New symbolic checks for discovered defects

Where tractable, add exact-real checks for:

- DEADLINE requiring mandatory membership.
- Optional operation continuation beyond evidence-ready completion.
- Conditional earliest-start facts not implying presence.
- Invalid certificate-to-cut conversion.
- Query-required optional identities.
- Multiple active and inactive forcing sources.
- Positive-duration assumptions.
- Strict interval endpoints.

Do not use the target theorem as a premise in the independent physical encoding.

Report SAT, UNSAT, UNKNOWN and TIMEOUT separately.

---

# PART XIII — P0: FINAL EVIDENCE ACCOUNTING

## 85. Historical reconciliation

The previous independently reconciled historical evidence contains:

```text
348 historical original instances.

299 known optimal-value classifications.

291 matching stored physical intervals.

8 archive-provenance-only values.

49 records without established exact values.

57 positive-width stored intervals.
```

Reverify all identities and objective fingerprints.

Do not conflate:

- Known optimal value.
- Replayed feasible policy.
- Exact interval.
- Matching optimal policy.
- Archived reference status.
- Independently verified mathematical certificate.

## 86. Historical trust-boundary audit

The existing historical verifier primarily checks consistency among recorded lower-bound sources, known optima and replayed upper endpoints.

That is not necessarily a self-contained proof of every stored lower-bound component.

For each historical record, distinguish:

```text
ORIGINAL_POLICY_REPLAYED

LOWER_BOUND_RECOMPUTED

EXACT_REFERENCE_REPRODUCED

KNOWN_VALUE_ARCHIVE_PROVENANCE

MATCHING_ORIGINAL_INTERVAL

SELF_CONTAINED_OPTIMALITY_CERTIFICATE

UNRESOLVED
```

A stored exact-reference status may be trusted archival evidence, but it is not automatically an independently reproduced exact optimum.

Document the trust boundary.

For the eight archive-only values, preserve the limitation.

Do not undertake expensive full original optimization solely to increase certificate coverage.

## 87. Historical improvement attribution

Phase 3 produced one small lower-bound improvement:

```text
closeout-fresh-031
```

From:

\[
\frac{35449}{7}
\]

to:

\[
\frac{35494}{7}.
\]

Improvement:

\[
\frac{45}{7}.
\]

The verified upper bound remains:

\[
\frac{39947}{7}.
\]

The interval width falls by approximately 1%.

This is a genuine mechanism-specific improvement, but not a material historical optimization gain.

After the final rerun, report the actual corrected result.

Do not hide previously limited evaluations.

## 88. Historical novelty accounting

Preserve the earlier corrections:

```text
Phase 1 matching intervals: 188.

Phase 2 matching intervals: 291.

Increase: 103.

102 newly matching known-optimum intervals.

1 genuinely additional optimum relative to Phase 1.

149 older-baseline certificate flags include
47 records already matching in Phase 1.
```

Do not add these counts to other baselines without checking identities.

Report genuinely newly established values separately from recovered policies and changed evidence labels.

## 89. External PSPLIB accounting

The retained 96 overlays consist of:

```text
48 earlier dedicated-observation overlays.

48 newer shared-resource observation overlays.
```

The original deterministic scheduling data are externally sourced.

The contingent worlds, information and irreversible costs are constructed semantics.

Phase 3 observed:

```text
22/96 improvements over the starting robust root.

8/96 level-E improvements over level B.

0/96 improvements over the strongest retained Phase 2 bound.
```

The last comparison is the principal external applicability result.

Do not substitute a weaker baseline to claim external superiority.

Rerun the corrected reporting implementation and preserve the earlier supplementary results.

## 90. Mechanism attribution

For every strict improvement, distinguish:

- Ordinary deterministic capacity reasoning.
- Phase 2 exactness repair.
- Normalized acquisition forcing.
- Capacity-conditioned acquisition forcing.
- Joint deadline-charge constraints.
- Iterative propagation.
- Generic scenario grouping.
- Stronger exact reference evidence.
- Numerical residual correction.
- Another justified mechanism.

Do not attribute generic method gains to the proposed structural theorem.

## 91. Substantive expected-gap accounting

Preserve the 29 substantive Phase 2 expected gaps.

Phase 3 reported:

| Disposition | Count |
|---|---:|
| Closed by new acquisition mechanism | 12 |
| Closed by generic scenario groups | 8 |
| Material reduction from earlier exactness repair | 1 |
| Reduced by groups | 1 |
| Unchanged | 7 |

All twelve mechanism-specific closures belong to the `deep` topology family.

The previous prospective ten-case target was met.

However, the family concentration must remain explicit.

Reconcile the final corrected values.

Do not claim twelve distinct structural families were solved.

## 92. Numerical residual accounting

Ten previously identified very small Phase 2 expected gaps were corrected by the X5 ray-root repair.

Keep these separate from structural gap closures.

Use exact rational comparison.

Do not use a numerical tolerance to claim exact original optimality.

---

# PART XIV — P1: FINAL CONTROLLED REPRODUCTION CAMPAIGN

## 93. Reproduction strategy

After the mandatory repairs and proof-scope decisions, freeze a corrected Phase 4 source identity.

Perform one controlled final reproduction campaign.

The purpose is verification of the final research version, not discovering another favorable experimental result.

Do not expand the benchmark generator merely because some existing populations exhibit no gain.

## 94. Required final populations

| Population | Required scope |
|---|---:|
| Principal analytical witnesses | All 29 |
| Retained scalar certificate repair cases | All 120 |
| Retained flexible original reference models | All 140 |
| Confirmatory Phase 3 records | All 324 attempted, including unsupported dispositions |
| Supported confirmatory records | All 318 |
| Substantive expected gaps | All 29 |
| Numerical residual gaps | All 10 |
| Retained robust gaps | All 6 |
| Historical reconciled records | All 348 |
| Historical open intervals | All 57 attempted |
| External PSPLIB overlays | All 96 |
| Existing symbolic records | All applicable |
| Scaling layouts | All 18 |
| New targeted correctness controls | All discovered defects |

Do not introduce large new confirmatory populations.

Additional examples should primarily test known correctness and semantic boundaries.

## 95. Reverify confirmatory original optima

For each of the 318 supported confirmatory records:

- Recompute expected and robust reference values where tractable.
- Replay the returned original policy.
- Compare with retained Phase 3 values.
- Reexecute the independent strict-below SMT query.
- Bind the query to the exact model and objective.
- Preserve solver statuses.

The principal target is to reproduce all 636 previous strict-below outcomes.

If any query changes disposition, investigate it.

A SAT result strictly below a previously claimed optimum is a publication-critical discrepancy.

An UNKNOWN or TIMEOUT result is not a proof of incorrectness, but the evidence must be qualified.

## 96. Reverify all retained semantic cuts

The Phase 3 archive contains 479 confirmatory semantic cut-validation records.

Reverify them against the corrected certificate checker.

Where tractable, independently verify the negation of the claimed implication or conflict under the original physical model.

Prefer exact-real physical queries.

Do not rely exclusively on the same reference implementation that generated a bound.

Report:

- Valid cuts.
- Invalid cuts.
- Unsupported cuts.
- Limited queries.
- Original feasible counterexamples.
- Cuts affected by repaired certificate semantics.
- Cuts affected only by metadata changes.

If one invalid retained cut is found, identify every dependent master bound.

Recompute affected results.

## 97. Revalidate all retained certificates

Reverify the 1,157 confirmatory certificates and the 97 retained scaling certificates.

Also reverify all relevant inherited scalar certificates.

Version changes may require regeneration of legacy certificate formats.

Do not classify a certificate as mathematically invalid merely because a newer schema requires additional metadata.

Distinguish:

```text
VALID_LEGACY_CERTIFICATE

REGENERATED_VALID_CERTIFICATE

REJECTED_SCHEMA_VERSION

REJECTED_MISSING_BINDING

REJECTED_INVALID_MATHEMATICAL_PROOF
```

Record actual reasons.

## 98. Strong baseline preservation

The final evaluation should retain:

- X6.
- X7.
- X9.
- X10.
- X11.
- Ordinary resource-propagation baseline.
- Deadline-only pairwise baseline.
- Exact original reference where supported.

Do not discard comparators that outperform the proposed method.

In particular, preserve:

```text
LE > X10 on 20 of 165 models.

X10 > LE on 30 of 165 models.

LE > B4 on 28 of 165 models.

B4 > LE on 14 of 165 models.
```

Report any corrected outcomes from the final source version.

## 99. Final metrics

For each population, report:

- Attempted.
- Supported.
- Completed.
- Partially completed.
- Limited.
- Unsupported.
- Errors.
- Independently exact original reference.
- Valid lower-bound-only result.
- Strict improvements.
- Exact gap closures.
- Material gap reductions.
- Other reductions.
- Ties.
- Invalidity counterexamples.
- Median and distribution of improvements.
- Median and distribution of runtime.

Retain the previous preregistered material-gap rule.

Do not redefine it after seeing the final results.

## 100. Deduplicated secondary analysis

In addition to the original 318-record analysis, provide:

1. Name-stripped numerical deduplication.
2. Labeled structural signatures.
3. Family-level results.
4. Sampled versus structured results.
5. Per-family open-gap denominators.

If implementing a stronger graph-isomorphism canonicalization is easy and reliable, it may be useful.

Do not undertake a new graph canonicalization research project.

The existing structural signature is sufficient if accurately described.

## 101. Timing interpretation

The previous tiny-model timing results show that exact original search is approximately as fast as, or faster than, the full structural relaxation on many small models.

Therefore, do not claim a general speedup.

The final computational claim should focus on:

- Independently certifiable necessary constraints.
- Explicit structural mechanisms.
- Bound quality.
- Computational overhead.
- Scaling limitations.
- Complementarity with exact search.

Measure end-to-end verified computation separately from individual component runtimes.

## 102. Final large-model evaluation

Retain the existing scaling layouts through 64 worlds and 128 identities.

Record:

- Engine runtime.
- Certificate generation.
- Certificate verification.
- Master optimization.
- Cut-generation loop.
- Scenario grouping.
- Total elapsed time.
- Memory where available.
- Work and wall-clock limits.

The previous 1,176-second cut-loop observation requires explicit explanation.

Verify that repaired budget handling does not lose already established valid bounds.

Do not claim exact original scheduling at scales where no authoritative original exact reference exists.

---

# PART XV — FINAL REPRODUCIBILITY ARCHITECTURE

## 103. Two explicit reproduction modes

The previous anonymous package had portability limitations.

The independent planner's initial targeted test run encountered missing inherited Phase 2 data and missing OR-Tools.

Design two final reproduction modes.

### Mode A — Standalone principal research reproduction

This mode should reproduce the essential mathematical claims with minimal dependencies.

It should include:

- Main analytical witness.
- Greatest-table example.
- Least-acquisition example.
- Original start-transfer example.
- Conditioned-separation example.
- Joint deadline-charge implication.
- New defect regressions.
- Relevant certificate checks.
- Frozen-record numerical analysis.
- Exact-real reference checks where supported.

Where possible, do not require OR-Tools or historical bulk inputs.

### Mode B — Full research reproduction

This mode includes:

- Pinned comparator dependencies.
- Required inherited historical inputs.
- Exact benchmark manifests.
- Complete mathematical experiments.
- Full independent validation.
- Historical and external comparison.
- Scaling.
- All figures and tables.

Document every external input and its checksum.

Do not promise full reproduction without the required data.

## 104. Dependency handling

Missing optional dependencies should produce:

- A precise missing-dependency message.
- A supported alternative where mathematically equivalent.
- An explicit skip or unsupported status where appropriate.

They must not produce unrelated setup failures or misleading mathematical test failures.

Distinguish analytical-floor reproductions from pinned CP-SAT reproductions.

Do not describe them as identical configurations when they are not.

## 105. Clean extraction

Execute the final packages in empty directories.

Verify:

- Inner checksums.
- Outer checksums.
- Import paths.
- Actual source identities.
- Frozen input hashes.
- Dependency configuration.
- Standalone reproduction.
- Full reproduction smoke tests.
- Targeted correctness regressions.
- Representative original references.
- Principal numerical results.
- Tables and figures.

Document precisely which commands were run.

Successful extraction alone is not scientific reproduction.

## 106. Final regression suite

Run:

- Phase 4 targeted tests.
- Retained Phase 3 tests.
- Retained Phase 2 tests.
- Relevant earlier mathematical tests.
- Full PARSEC-VL suite.
- Full repository test suite.
- Applicable branch-wide verification stages.

Preserve pre-existing warnings and unrelated failures.

Do not claim branch-wide verification solely from a passing repository unit-test command.

Report actual distinct verification procedures.

## 107. Reproducibility audit

Construct an independent audit with separate groups for:

A. Source and model identity.

B. Mathematical counterexamples.

C. Certificate semantics.

D. Original reference scope.

E. Numerical evidence.

F. Historical and external reconciliation.

G. Reproduction.

H. Publication claims.

The audit should explicitly reject each previously discovered false mathematical claim.

Do not reduce the audit to checking stored passing status fields.

---

# PART XVI — FINAL PUBLICATION CONTRIBUTION SELECTION

## 108. Recommended principal paper narrative

The final paper should contain three closely connected mathematical contributions.

### Contribution C1 — Exact capacity-free acquisition structure

Observe-early, commit-late normalization, greatest deadline tables, least irreversible acquisitions and minimum sufficient shared budgets.

### Contribution C2 — Transfer to physical resource constraints

Necessary original physical acquisition and start-window consequences under finite renewable capacity.

### Contribution C3 — Capacity-conditioned information and acquisition feedback

Necessary original resource ordering, delayed observation, conditioned information separation, additional irreversible acquisitions and joint deadline-charge constraints.

The computational evaluation supports these results.

Do not present every supporting algorithm as an independent principal contribution.

## 109. Principal exactness distinction

The paper must explicitly distinguish two regimes.

### Exact regime

The supported ample-capacity progressive-information model admits exact structural acquisition and objective results.

### Finite-capacity regime

The new theory establishes valid necessary physical constraints, certified lower bounds and selected matching original optima.

General finite-capacity exact optimization has not been established.

Do not let the title, abstract or introduction imply otherwise.

## 110. Main-paper theorem selection

Recommend the smallest coherent theorem set necessary to establish the scientific argument.

Candidate main results:

1. Normal-form theorem.
2. Greatest-table and least-acquisition characterization.
3. Minimum sufficient budget characterization.
4. Original start transfer.
5. Conditioned separation.
6. Resource-induced acquisition forcing.
7. Joint deadline-charge implication.

Some of these can be combined into a smaller number of theorem statements.

Do not include an unnecessarily large theorem inventory.

The main paper must remain readable and mathematically convincing.

## 111. Supporting and supplementary material

Consider moving the following to supplementary material:

- Full compact information-tree algorithm.
- Detailed complexity proofs.
- Complete energetic separator implementation.
- Full Theorem P development.
- Optional-information hardness.
- Scenario-group aggregation.
- Iterative convergence details.
- Historical reconciliation.
- Full PSPLIB results.
- Detailed symbolic verification.
- Complete certificate corruption inventories.
- Extensive development logs.
- Full scaling tables.
- Unsuccessful scheduling heuristics.

Important negative findings should still be visible in the main paper where necessary to characterize the results honestly.

Do not hide practical limitations in supplementary material merely to make the main paper appear stronger.

## 112. Principal paper evidence

The strongest candidate experimental findings are:

- The three-operation analytical witness.
- Mechanism-specific additional acquisitions.
- X9 closing or materially reducing 68 of 106 open confirmatory gaps.
- X11 closing or materially reducing 88 of 106, with generic grouping explicitly separated.
- Twelve of 29 retrospective substantive gaps closed by acquisition forcing, all within one topology family.
- Strong exact-reference and independent strict-below validation.
- The limited historical and external improvements.

Use the final corrected values rather than blindly copying these retained figures.

## 113. Paper limitations that must remain visible

Include:

- Supported mandatory observation model.
- Start-independent outcomes and durations.
- Exactness limited to the declared ample-capacity structure.
- Necessary finite-capacity relaxations.
- No general finite-capacity exactness class.
- Persistent nonpreemptive packing gaps.
- Limited broad-sampled open-gap population.
- Retrospective family concentration.
- No material historical gain.
- No external gain over strongest retained bounds.
- Mixed comparison against scenario grouping.
- No general runtime advantage.
- No established production VLM acceleration.

These limitations define the scientific scope.

They are not optional.

---

# PART XVII — THREE-OPERATION RUNNING EXAMPLE

## 114. Final analytical witness

The principal example should remain W01.

Two worlds:

\[
p_A=\frac13,\qquad p_B=\frac23.
\]

One renewable pool of capacity two.

| Operation | Duration A | Duration B | Demand | Charge |
|---|---:|---:|---:|---:|
| H | 1 | 2 | 1 | 1 |
| J | 2 | 2 | 2 | 1 |
| K | 1 | 1 | 1 | 1 |

H is the mandatory timing-informative observation.

J is common mandatory work.

K depends on J and is required in A only.

## 115. Final analytical derivation

Show why the normalized observation distinguishes at time one.

Then show why meeting the tight deadline in A forces J to execute before H.

This delays physical information until time three.

K must begin before physical distinction, so it is acquired in both worlds.

Establish:

\[
T_A<4\Longrightarrow K\in P_B.
\]

Show that this implication yields the missing joint completion-charge restriction.

## 116. Exact objective frontier

The original optimum is:

\[
OPT(\lambda)=
\min\left\{
\frac{11}{3}+3\lambda,\;
4+\frac73\lambda
\right\}.
\]

The transition is:

\[
\lambda^\star=\frac12.
\]

At expenditure weight one:

\[
OPT(1)=\frac{19}{3}.
\]

The earlier X6 bound is six.

The Phase 3 acquisition-forcing bound reaches \(19/3\).

Reverify the entire derivation and physical replay.

Do not assume the formula remains valid under changed capacities, budgets, probabilities or execution semantics without a separate argument.

## 117. Required publication figure

Produce one high-quality vector figure illustrating:

- Normalized observation timing.
- Resource-constrained observation timing.
- Early speculative K.
- Late cheap K.
- Actual information separation.
- The joint acquisition implication.
- The objective transition at \(\lambda=1/2\).

Use a compact two-column-paper-compatible design.

Every displayed quantity must come from the exact analytical model.

This figure should explain the research more effectively than a large collection of unrelated architecture diagrams.

---

# PART XVIII — FINAL MANUSCRIPT SUPPORT

## 118. Manuscript preparation is authorized as research support

Produce a manuscript-ready scientific foundation.

Do not submit anything to the conference.

Do not contact the advisor or external researchers automatically.

Do not invent human co-author approval.

If an actual manuscript directory already exists, preserve it and integrate only as appropriate.

Create a separate draft or proposed revision rather than overwriting existing author work.

## 119. Verify current official conference requirements

Consult the current official ICAPS 2027 call for papers and submission instructions.

Verify:

- Long-paper main-content limit.
- Reference-page policy.
- Supplementary-material policy.
- Anonymity.
- Abstract deadline.
- Full-paper deadline.
- Reviewing requirements.
- Formatting requirements.
- Any applicable authorship or disclosure requirements.

Record the official URLs and access date.

The previously verified schedule was:

```text
Abstract deadline: December 7, 2026, 23:59 UTC−12.

Full-paper deadline: December 14, 2026, 23:59 UTC−12.
```

Reconfirm rather than relying solely on the earlier report.

Prepare an abstract-ready package early in this phase.

Do not make abstract preparation depend on completion of every secondary rerun.

## 120. Candidate title

Recommended:

**Observe Early, Commit Late: Exact Acquisition Structure and Resource-Conditioned Information in Contingent Scheduling**

Alternative:

**Observe Early, Commit Late: Irreversible Acquisitions under Progressive Information and Renewable Contention**

Choose the strongest accurate title based on the final proof scope.

Avoid wording that implies general finite-capacity scheduling is solved exactly.

## 121. Proposed eight-page allocation

Subject to official formatting requirements and actual typesetting:

| Section | Target pages |
|---|---:|
| Introduction and motivation | 1.00 |
| Related work | 0.75 |
| Mathematical model | 1.00 |
| Normal form and acquisition structure | 1.25 |
| Original capacity transfer | 1.00 |
| Conditioned separation and acquisition conflicts | 1.50 |
| Evaluation | 1.25 |
| Limitations and conclusion | 0.25 |
| Total | 8.00 |

This is a planning allocation, not permission to reduce mathematical justification below what is necessary.

Adjust based on the final manuscript's needs.

Do not shrink fonts, margins or spacing contrary to conference rules.

## 122. Required abstract drafts

Produce:

1. A conservative submission-ready abstract.
2. A slightly more theorem-oriented alternative.
3. A plain-language advisor summary.

Each abstract must accurately distinguish:

- Exact capacity-free theory.
- Finite-capacity necessary bounds.
- New conditioned acquisition mechanism.
- Verified empirical evidence.
- Main limitations where appropriate.

Do not include unverified novelty superlatives.

If some final quantitative results are still pending, use defensible already established statements and flag the relevant fields for author review.

## 123. Required introduction

Draft a manuscript-ready introduction that explains:

- Why progressive information matters.
- Why irreversible acquisition differs from reversible scheduling.
- Why observing early is valuable in the supported exact regime.
- Why physical capacity changes the attainable observation calendar.
- Why deadline-feasibility alone can underestimate expenditure.
- What the paper establishes.
- What it does not establish.

Use W01 as a running motivation.

Do not frame the paper primarily as a collection of VLM engineering features.

The intended contribution is automated planning and scheduling theory.

## 124. Related-work structure

Organize related work by the closest mathematical formulations, not by the research project's chronological history.

For each area, identify the exact relationship to the proposed contribution.

The final related-work section should be defensible against a specialist reviewer who knows:

- Conditional temporal networks.
- Stochastic scheduling.
- Endogenous information.
- Cumulative scheduling.
- Scenario decomposition.
- Optional-activity propagation.

Do not use an excessive bibliography as a substitute for theorem-level comparison.

## 125. Unified mathematical notation

Create a final notation table.

Avoid using the same symbol for:

- World probability and processing duration.
- Physical resource demand and affine deadline offset.
- Paid identities and an optimization policy.
- Normalized information date and actual observation date.
- Original earliest start and a conditioned lower bound.
- Relaxation optimum and original optimum.

Use clear superscripts and subscripts.

Unify notation across the main paper, proof appendix, figures and algorithm descriptions.

## 126. Publication-ready theorem statements

Provide compact theorem statements suitable for the manuscript.

Each must specify sufficient assumptions directly or refer to a clearly defined model contract.

Avoid theorem statements whose assumptions can only be reconstructed from development documentation.

Provide corresponding complete proofs in the mathematical supplement.

## 127. Algorithm descriptions

Produce concise pseudocode for:

- Exact capacity-free acquisition characterization.
- Necessary original start transfer.
- Conditioned information-acquisition propagation.
- Joint conflict generation.
- Expected master optimization.

The pseudocode must reflect the final implemented and verified method.

Do not present an idealized algorithm stronger than the actual implementation.

Explicitly distinguish exact algorithms from bounded propagation and incomplete cut generation.

## 128. Publication-ready results tables

Prepare compact tables for:

1. Principal confirmatory gap reduction.
2. Mechanism-specific ablation.
3. Sampled versus structured generalization.
4. Strong baseline comparison.
5. Retrospective substantive-gap disposition.
6. Historical and external limitations.
7. Verification and reproduction evidence.

Do not attempt to place all previous 26 tables in the main paper.

Select the most informative few.

Retain the complete tables in supplementary evidence.

## 129. Reviewer-facing limitation statement

Draft a precise limitations paragraph explaining:

- The exact model assumptions.
- Finite-capacity necessary rather than sufficient constraints.
- Incomplete propagation.
- Persistent packing gaps.
- Mixed generic-comparator results.
- Limited external and historical gain.
- Lack of established production acceleration.

It should be scientifically candid without unnecessarily weakening valid mathematical contributions.

## 130. Manuscript output

If feasible within the final assignment, provide an initial anonymous eight-page-target LaTeX research manuscript using the appropriate conference format.

Otherwise provide a complete manuscript-ready section draft and proof appendix.

Do not claim a finished submission exists if the manuscript has not been typeset and checked.

Any manuscript is a draft requiring human author review.

---

# PART XIX — FINAL CLAIM MANIFEST

## 131. Machine-readable scientific claims

Create a final authoritative claim manifest.

For every important mathematical or empirical statement, record:

```text
Claim identity

Exact publication wording

Claim category

Theorem or experimental source

Original model scope

Objective scope

Required assumptions

Proof location

Independent verification

Raw evidence

Exact denominator

Known counterexamples

Remaining limitation

Closest prior art

Human review status

Permitted publication use
```

Use categories such as:

```text
PROVED_WITHIN_DECLARED_SCOPE

INDEPENDENTLY_VALIDATED_INSTANCE_RESULT

EXACT_RELAXATION_RESULT

CERTIFIED_ORIGINAL_LOWER_BOUND

REPLAYED_ORIGINAL_FEASIBLE_POLICY

ARCHIVAL_PROVENANCE

EMPIRICAL_OBSERVATION

NEGATIVE_RESULT

UNSUPPORTED

OPEN

HUMAN_REVIEW_PENDING
```

## 132. Principal claim verification

For every number intended for the abstract or main paper, trace it back to exact raw records.

No manually maintained headline value should exist without reproducible evidence.

The final numerical audit should reconstruct:

- Population denominators.
- Gap classifications.
- Exact closures.
- Material reductions.
- Mechanism attribution.
- Structural counts.
- Historical comparisons.
- External comparisons.
- Certificate outcomes.
- Reference outcomes.
- Runtime statuses.

Report any divergence from the previous report.

## 133. Publication claim prohibition register

Explicitly prohibit unsupported claims including:

```text
General finite-capacity exact scheduling.

General expected-objective exact optimization.

Universal solver superiority.

Universal speedup.

Broad production VLM acceleration.

Broad natural-agent adoption.

Definitively novel resource-dependent information.

Universally complete propagation.

318 structurally distinct mathematical graphs.

All 88 corrupted certificates rejected.

All 88/106 improvements attributable solely to the new mechanism.

General human-reviewed mathematical correctness.

Guaranteed ICAPS acceptance.
```

Update this register if the final investigation establishes a narrower or stronger justified statement.

---

# PART XX — FINAL SCIENTIFIC READINESS ASSESSMENT

## 134. Historical rating baseline

The independent planner's final assessment after Additional Phase 3 was:

| Dimension | Rating |
|---|---:|
| Mathematical correctness | 8.6/10 |
| Mathematical rigor | 9.0/10 |
| Mathematical depth | 8.9/10 |
| Overall mathematical contribution | 8.9/10 |
| Theoretical contribution | 9.0/10 |
| Computational complexity contribution | 8.7/10 |
| Differentiated originality | 8.1/10 |
| Algorithmic quality | 8.8/10 |
| Algorithmic novelty | 7.9/10 |
| Information-capacity theory | 8.8/10 |
| Joint completion-charge theory | 8.6/10 |
| Benchmark diversity | 9.0/10 |
| Independent validation | 9.5/10 |
| Computational evaluation | 8.4/10 |
| Practical applicability | 6.7/10 |
| Certificate robustness | 8.0/10 |
| Reproducibility | 9.2/10 |
| Scientific coherence | 9.2/10 |
| Short-paper research readiness | 9.4/10 |
| ICAPS long-paper research readiness | 8.6/10 |

These are subjective assessments, not acceptance probabilities.

They are not targets that you must reach.

## 135. Final independent self-assessment

After completing Phase 4, assess every dimension using actual evidence.

For each rating, explain:

- What changed.
- Which defects were repaired.
- Which mathematical claims were clarified.
- Which empirical evidence survived.
- Which limitations remain.
- Whether the rating should increase, remain unchanged or decrease.

Do not raise theoretical-depth ratings merely because more verification was performed.

Do not raise practical-applicability ratings without actual applicability evidence.

Do not raise originality ratings unless the nearest-prior-art review justifies them.

Distinguish:

- Research-material readiness.
- Actual manuscript readiness.
- Human-review readiness.
- Submission readiness.

## 136. Conditional successful closeout ranges

The planner previously identified the following possible ranges if the final work succeeds.

| Dimension | Conditional range |
|---|---:|
| Mathematical correctness | 9.2–9.4 |
| Mathematical rigor | 9.2–9.5 |
| Mathematical depth | 8.9–9.1 |
| Theoretical contribution | 9.0–9.2 |
| Differentiated originality | 8.2–8.7 |
| Certificate robustness | 9.0–9.4 |
| Reproducibility | 9.5–9.7 |
| Practical applicability | 6.7–7.0 |
| Scientific coherence | 9.4–9.6 |
| Short-paper readiness | Approximately 9.5 |
| Long-paper readiness | 8.9–9.2 |

These are conditional historical estimates.

Do not attempt to satisfy them through optimistic reporting.

The originality score may decrease if direct equivalence is established.

The correctness score may decrease if new unresolved defects are discovered.

## 137. Final scientific classification

Classify the strongest individual results as:

### A — Substantially differentiated structural theory

A valid mathematical characterization with convincing differentiation from closest prior work.

### B — Differentiated methodological integration

A useful and potentially differentiated combination of established techniques and the specific information-acquisition structure.

### C — Valid algorithmic or empirical contribution

A verified implementation, bound, reference or experimental finding.

### D — Negative scientific result

A failed extension or important limitation.

### E — Incomplete or unresolved

An insufficiently established result.

Provide separate classifications for:

- Normal form.
- Greatest-table characterization.
- Least acquisitions.
- Minimum budgets.
- Original start transfer.
- Theorem P.
- Conditioned separation.
- Additional acquisition forcing.
- Joint deadline-charge implications.
- Expected master.
- Certificate framework.
- Computational evaluation.
- Overall final project.

Do not classify an implementation as mathematically novel merely because it is large or thoroughly tested.

---

# PART XXI — REQUIRED DELIVERABLES

## 138. Suggested final documentation directory

Create:

```text
docs/icaps2027/capacity_phase4/

    FINAL_THEORY.md
    FINAL_THEOREM_REGISTER.md
    FINAL_ASSUMPTION_LEDGER.md
    FINAL_SEMANTICS.md
    FINAL_NOTATION.md

    PHASE3_COUNTEREXAMPLE_REPRODUCTION.md
    FINAL_CORRECTNESS_REPAIRS.md
    CERTIFICATE_PROOF_OBLIGATIONS.md
    FINAL_CERTIFICATE_SOUNDNESS.md
    CERTIFICATE_TRUST_BOUNDARY.md
    REFERENCE_EXACTNESS_CONTRACT.md

    RUNTIME_LIMIT_REPAIR.md
    FINAL_SYMBOLIC_VERIFICATION.md
    FINAL_HISTORICAL_RECONCILIATION.md
    FINAL_BENCHMARK_RECONCILIATION.md

    FINAL_LITERATURE_MATRIX.md
    THEOREM_LEVEL_DIFFERENTIATION.md
    FINAL_NOVELTY_STATEMENT.md

    HUMAN_PROOF_REVIEW_PACKET.md
    HUMAN_REVIEW_STATUS.md

    PAPER_CONTRIBUTION_SELECTION.md
    PAPER_OUTLINE.md
    ABSTRACT_DRAFTS.md
    MANUSCRIPT_DRAFT.md
    PUBLICATION_CLAIM_REGISTER.md

    FINAL_RESEARCH_ANSWERS.md
    FINAL_REPRODUCIBILITY.md
    FINAL_REQUIREMENTS_ACCEPTANCE.md
    FINAL_STOP_DECISION.md
```

Use a simpler organization if appropriate.

The scientific contents are mandatory; the exact filenames are suggestions.

Principal report:

```text
docs/ICAPS2027_CAPACITY_PHASE4_FINAL_RESEARCH_REPORT.md
```

## 139. Suggested final run structure

Create a new versioned directory:

```text
outputs/parsec_vl/icaps2027-capacity/
    additional-phase4-<run-id>/
```

Retain:

```text
starting-state.json
environment.json
preregistration.json
source-identity.json
manifest.json

FINAL_CLAIMS.json
FINAL_THEOREMS.json
FINAL_NUMBERS_FREEZE.json
REQUIREMENTS_ACCEPTANCE.json

raw/
certificates/
counterexamples/
checkpoints/
logs/
audits/
tables/
figures/

REPORT.md
VERIFICATION.md
REPRODUCIBILITY.md
FINAL_STOP_DECISION.md

delivery/
```

Preserve corrected pilots and their reasons.

Do not overwrite the frozen principal run.

## 140. Required final archives

Produce:

### Source archive

Runnable final research source, tests and required configuration.

### Complete research evidence archive

All final raw evidence, audits, logs, mathematical documents, counterexamples and negative results.

### Standalone core reproduction archive

Minimal dependencies and inputs sufficient to reproduce the principal mathematical demonstration and critical certificate repairs.

### Benchmark archive

Frozen input populations, expected records, manifests and reproduction commands.

### Anonymous review archive

Anonymized source and evidence suitable for independent review, subject to conference requirements.

### Mathematical proof dossier

Canonical theorem statements, proofs, assumptions and review questions.

### Final audit and diagnostics archive

All previous and new counterexamples, verified repairs and independent validation results.

### Publication-support package

Abstract drafts, proposed manuscript, figures, tables, bibliography, claim register and author checklist.

Provide SHA-256 manifests.

Verify each archive after clean extraction.

## 141. Anonymous package requirements

Remove:

- Credentials.
- API tokens.
- Local account identifiers.
- Machine-specific private paths where unnecessary.
- Unnecessary user-identifying metadata.
- Author-identifying package metadata where anonymity requires it.

Preserve enough technical information for scientific reproduction.

Do not alter mathematical input identities merely to achieve anonymity.

Check filenames, documentation, metadata and generated figures.

---

# PART XXII — REQUIRED FINAL RESEARCH REPORT

## 142. Report structure

Produce one comprehensive but coherent final research report.

It should be understandable without reading the entire previous conversation.

Use the following sections.

### A. Executive scientific verdict

Summarize what the final phase repaired, verified, narrowed and consolidated.

### B. Starting state

Repository, retained runs, archives, environment and computational resources.

### C. New defect reproduction

Describe the independently identified DEADLINE, certificate-conversion and optional-reference counterexamples.

### D. Final correctness repairs

Explain every repair, mathematical reason, regression and resulting scope.

### E. Certificate soundness

Present the rule-level proof-obligation audit and remaining trust assumptions.

### F. Final mathematical theory

Present the canonical theorem sequence and complete assumptions.

### G. Proof review

Describe proof gaps investigated, corrections and human-review status.

### H. Originality

Present the closest prior-art comparisons and exact defensible differentiation.

### I. Reference validation

Describe supported original semantics, exactness scopes, strict-below checks and replay.

### J. Symbolic verification

Report exact parameter domains, structural counts, controls and outcomes.

### K. Confirmatory reproduction

Report final benchmark results and changes from Phase 3.

### L. Mechanism-specific contribution

Isolate the actual contribution of conditioned acquisition forcing.

### M. Retrospective gaps

Report the 29 substantive cases and ten numerical residual cases.

### N. Historical applicability

Report all 348 records and 57 attempted open intervals.

### O. External applicability

Report all 96 PSPLIB overlays against the strongest retained evidence.

### P. Computational behavior

Report cooperative time limits, partial results, scaling and overhead.

### Q. Negative scientific findings

Preserve every significant unsupported, weak or failed result.

### R. Reproducibility

Document standalone and full reproduction modes.

### S. Publication contribution selection

Identify the principal three mathematical contributions.

### T. Manuscript support

Provide abstract, outline, theorem selection and figure/table selection.

### U. Final readiness assessment

Provide evidence-based ratings and remaining blockers.

### V. Final stopping decision

Determine whether the research should stop expanding.

### W. Author handoff

Provide precise tasks requiring human authors or advisor involvement.

## 143. Required final correction ledger

For every defect, provide:

```text
Defect identity

Original phase

Original behavior

Counterexample

Mathematical failure mechanism

Affected implementation

Affected scientific claims

Repair

Regression

Independent verification

Retained benchmark impact

Final disposition

Remaining limitation
```

Include all previously established C-1 through C-12 defects and the new Phase 3 independent audit findings.

Assign new identifiers consistently.

Do not silently renumber historical defects.

## 144. Required final theorem ledger

For every cumulative theorem, provide its final disposition:

```text
PRINCIPAL_PAPER_THEOREM

SUPPORTING_LEMMA

SUPPORTING_COMPLEXITY_RESULT

SUPPLEMENTARY_THEOREM

ALGORITHMIC_SUPPORT

NEGATIVE_BOUNDARY_RESULT

SUPERSEDED_OR_REPAIRED

UNSUPPORTED_OR_OPEN
```

The final theorem ledger should supersede scattered earlier registers as the authoritative publication reference.

---

# PART XXIII — DIRECT FINAL RESEARCH QUESTIONS

## 145. Correctness questions

Answer directly:

1. Was the W03 false DEADLINE certificate reproduced?
2. Does the repaired checker reject it?
3. Is mandatory membership independently verified?
4. Are optional operations allowed to continue beyond evidence-ready completion where supported?
5. Was the false \(13/2\) master bound reproduced?
6. Does the converter now reject timing-only certificates?
7. Can a valid earliest-start certificate still create an unconditional purchase?
8. Was the required-optional reference counterexample reproduced?
9. Does the reference now account for query-required identities?
10. Does its stopping condition preserve query requirements?
11. Are all earlier scalar certificate defects still repaired?
12. Are earlier local-event reference defects still repaired?
13. Are weighted-affine and lexicographic reference claims correct?
14. Are X5 exactness statuses accurate?
15. Is X6 exactness correctly qualified?
16. Is A7 effectively enforced at every relevant public boundary?
17. Is information-event scope consistent?
18. Were any additional correctness defects discovered?
19. Do any known invalid original lower bounds remain accepted?
20. Do any known false original-optimality certificates remain accepted?

## 146. Runtime and operational questions

21. Was C-11 reproduced?
22. Are time limits checked inside subset enumeration?
23. Are remaining budgets propagated to nested calls?
24. Are valid partial results preserved?
25. Are expensive optional comparators prevented from deleting complete structural records?
26. Was C-12 repaired?
27. Are historical and external fractions parsed exactly?
28. Were the six previously limited historical records attempted again?
29. Was the previously limited scaling record attempted again?
30. Which computation limits remain?
31. Are all runtime claims appropriately scoped?

## 147. Certificate questions

32. Is every primitive rule documented?
33. Does every checker rule enforce its mathematical premises?
34. Are conditional facts distinguished from unconditional presence?
35. Are all certificate-to-cut conversions explicitly authorized?
36. Does the checker reject valid certificates submitted to inappropriate interfaces?
37. Are strict parametric interval boundaries verified?
38. Are sufficient conflict cores independently verified?
39. Are certificate dependencies acyclic and semantically valid?
40. Are duplicate expenditure constraints handled correctly?
41. Is the expected-master objective independently verified?
42. Is the master optimum distinguished from original optimality?
43. Which verifier components share implementation with the producer?
44. What is the final certificate trust boundary?
45. What remaining certificate limitations must appear in the paper?

## 148. Mathematical questions

46. Is the original normal-form proof complete?
47. Is the greatest-table theorem complete?
48. Is least-acquisition characterization proved?
49. Are minimum sufficient budgets simultaneously characterized?
50. Is original start transfer proved?
51. Is conditioned separation T3.2 proved under the final assumptions?
52. Is resource-induced forcing T3.4 proved?
53. Are all possible distinguishing observation channels represented?
54. Is equality handled correctly?
55. Is iterative propagation sound?
56. Is finite convergence fully proved or restricted?
57. Are joint deadline-charge implications valid?
58. Is expected-master objective preservation proved?
59. Is Theorem P accurately scoped?
60. Is multidimensional closedness established?
61. Are the complexity results correctly stated?
62. Which earlier theorem statements were narrowed?
63. Which results remain unresolved?
64. What is the deepest established mathematical result?
65. What is the strongest mathematical contribution suitable for the paper?

## 149. Independent validation questions

66. Were all 318 expected reference values reproduced?
67. Were all 318 robust reference values reproduced?
68. How many strict-below queries returned UNSAT?
69. Were any SAT counterexamples found?
70. How many reference optima passed original replay?
71. Were all 479 retained cuts independently reverified?
72. Were all 1,157 confirmatory certificates reverified?
73. Were all 97 scaling certificates reverified?
74. Did any previously retained bound become invalid?
75. Did any corrected reference objective change?
76. Were affected scientific conclusions recomputed?
77. Was the V16 active-source concern resolved?
78. Were symbolic parameter domains accurately reported?
79. How many theorem-property queries and controls were executed?
80. Which symbolic results remain vacuous or ineffective?

## 150. Experimental questions

81. How many confirmatory records are supported?
82. How many distinct numerical configurations exist?
83. How many labeled structural signatures exist?
84. How many previous X6 gaps remain?
85. How many are closed by X7?
86. How many are closed or materially reduced by X9?
87. How many are closed or materially reduced by X11?
88. How many improvements require generic scenario grouping?
89. How many are attributable specifically to the new acquisition mechanism?
90. What are the sampled-cohort results?
91. What are the structured-cohort results?
92. What are the per-family results?
93. Does the broader sampled evidence support generalization?
94. How many retrospective substantive gaps close through the proposed mechanism?
95. Does their concentration in the deep family remain?
96. What are the final robust-gap results?
97. Does the method provide a general speed advantage?
98. Which stronger conventional methods outperform it?
99. What is the strongest negative computational result?
100. Which empirical claim is most appropriate for the main paper?

## 151. Historical and external questions

101. Were all 348 historical records verified?
102. How many known optimal values are supported?
103. How many stored intervals match?
104. How many have only archival optimum provenance?
105. How many remain unresolved?
106. Were all 57 open intervals attempted?
107. How many valid structural results were retained?
108. How many improve the strongest historical lower bound?
109. How many improvements are material?
110. How many newly closed original intervals exist?
111. How many genuinely new optima exist?
112. Were all 96 PSPLIB overlays accounted for?
113. How many improve the strongest retained Phase 2 lower bound?
114. What is the defensible external applicability claim?
115. Is there any basis for a production acceleration claim?

## 152. Originality questions

116. What is the closest prior mathematical formulation to the normal form?
117. Does it already imply the least-acquisition theorem?
118. What is the closest formulation to original start transfer?
119. What is the closest formulation to conditioned separation?
120. Do conditional temporal networks with resources already imply an equivalent result?
121. Does decision-dependent nonanticipativity already imply the acquisition theorem as a known specialization?
122. Are similar deadline-charge implications established in prior work?
123. What is inherited from ordinary resource propagation?
124. What is inherited from logic-based Benders decomposition?
125. What is inherited from scenario grouping?
126. What remains mathematically differentiated?
127. Which previous originality claims should be narrowed?
128. Which claims remain literature-unresolved?
129. Was any direct theorem-level equivalence discovered?
130. What is the strongest defensible final novelty statement?

## 153. Publication questions

131. What are the three principal paper contributions?
132. Which theorem must appear in the main paper?
133. Which theorems belong in supplementary material?
134. Which experimental tables deserve main-paper space?
135. Which negative findings must remain visible?
136. What is the final recommended title?
137. Is a conservative abstract complete?
138. Is the proposed manuscript mathematically coherent?
139. Does the manuscript distinguish exact and relaxed optimization?
140. Does the manuscript accurately report historical and external limitations?
141. Are all headline numbers linked to raw evidence?
142. Is the anonymous evidence package complete?
143. Is standalone reproduction possible?
144. Is full reproduction possible with the documented dependencies?
145. Has actual human mathematical review occurred?
146. What remains necessary for human author approval?
147. What is the final mathematical-correctness rating?
148. What is the final theoretical-contribution rating?
149. What is the final originality rating?
150. What is the final ICAPS short-paper readiness rating?
151. What is the final ICAPS long-paper readiness rating?
152. What is the largest remaining publication risk?
153. Is further broad methodological development scientifically justified?
154. Is the project ready to stop research expansion?
155. What exact remaining actions must the human authors complete?

Answer every question using actual evidence.

Do not provide generic intended-work statements.

Unknown is an acceptable answer when accurately justified.

---

# PART XXIV — FINAL STRUCTURED COMPLETION SUMMARY

## 154. Required structured summary

Provide a machine-readable and human-readable summary containing:

```text
OVERALL FINAL PHASE 4 STATUS:

STARTING STATE VERIFIED:
PHASE 2 DIAGNOSTICS AVAILABLE:
PHASE 3 DIAGNOSTICS AVAILABLE:

FALSE DEADLINE CERTIFICATE REPRODUCED:
FALSE DEADLINE CERTIFICATE REPAIRED:

FALSE 13/2 MASTER BOUND REPRODUCED:
CERTIFICATE-TO-CUT CONVERSION REPAIRED:

REQUIRED-OPTIONAL REFERENCE DEFECT REPRODUCED:
REQUIRED-OPTIONAL REFERENCE REPAIRED:

C-11 COOPERATIVE LIMIT REPAIR:
C-12 RATIONAL PARSING REPAIR:

A7 VALIDATION:
INFORMATION_EVENT SCOPE:
V16 ACTIVE-SOURCE CHECK:
W23B EQUALITY CONTROL:

PREVIOUS C-1 THROUGH C-10 REGRESSIONS:

NEW CORRECTNESS DEFECTS FOUND:
NEW DEFECTS REPAIRED:
UNRESOLVED CORRECTNESS DEFECTS:

RULE-LEVEL PROOF-OBLIGATION AUDIT:
CERTIFICATE TRUST BOUNDARY:
CERTIFICATE SOUNDNESS PROOF:
MASTER LOWER-BOUND SOUNDNESS:

NORMAL FORM FINAL STATUS:
GREATEST TABLE FINAL STATUS:
LEAST ACQUISITION FINAL STATUS:
MINIMUM BUDGET FINAL STATUS:
ORIGINAL START TRANSFER FINAL STATUS:

CONDITIONED SEPARATION FINAL STATUS:
ACQUISITION FORCING FINAL STATUS:
ITERATIVE PROPAGATION FINAL STATUS:
FINITE CONVERGENCE FINAL STATUS:
JOINT DEADLINE-CHARGE FINAL STATUS:
EXPECTED MASTER FINAL STATUS:
THEOREM P FINAL STATUS:

MULTIDIMENSIONAL CLOSEDNESS:
COMPLEXITY RESULTS:

EXPECTED REFERENCE REPRODUCTIONS:
ROBUST REFERENCE REPRODUCTIONS:
STRICT-BELOW SMT UNSAT:
STRICT-BELOW SMT SAT:
STRICT-BELOW SMT UNKNOWN/LIMIT:

RETAINED SEMANTIC CUTS REVERIFIED:
INVALID RETAINED CUTS:
CONFIRMATORY CERTIFICATES REVERIFIED:
SCALING CERTIFICATES REVERIFIED:

INVALID MUTATIONS REJECTED:
VALID CONTROLS ACCEPTED:
UNEXPECTED ACCEPTANCES:
UNEXPECTED REJECTIONS:

CONFIRMATORY ATTEMPTED:
CONFIRMATORY SUPPORTED:
CONFIRMATORY COMPLETED:
NUMERICALLY DISTINCT MODELS:
LABELED STRUCTURAL SIGNATURES:

OPEN X6 GAPS:
X7 EXACT CLOSURES:
X7 CLOSED OR MATERIAL:
X9 EXACT CLOSURES:
X9 CLOSED OR MATERIAL:
X11 EXACT CLOSURES:
X11 CLOSED OR MATERIAL:

SAMPLED COHORT RESULTS:
STRUCTURED COHORT RESULTS:
MECHANISM-SPECIFIC IMPROVEMENTS:
GENERIC GROUP IMPROVEMENTS:

29 SUBSTANTIVE RETROSPECTIVE GAPS:
MECHANISM-SPECIFIC CLOSURES:
OTHER CLOSURES:
MATERIAL REDUCTIONS:
UNCHANGED GAPS:

NUMERICAL RESIDUALS:
ROBUST GAPS:

HISTORICAL RECORDS VERIFIED:
KNOWN OPTIMAL VALUES:
MATCHING ORIGINAL INTERVALS:
ARCHIVE-ONLY OPTIMA:
UNRESOLVED ORIGINAL VALUES:

HISTORICAL OPEN INTERVALS ATTEMPTED:
HISTORICAL STRUCTURAL RESULTS RETAINED:
HISTORICAL LIMITED COMPONENTS:
HISTORICAL LOWER-BOUND IMPROVEMENTS:
MATERIAL HISTORICAL IMPROVEMENTS:
NEW ORIGINAL OPTIMA:

PSPLIB OVERLAYS ACCOUNTED:
PSPLIB ERROR ROWS:
PSPLIB IMPROVEMENTS OVER STRONGEST PRIOR:
EXTERNAL APPLICABILITY:

SCALING LAYOUTS ATTEMPTED:
SCALING LAYOUTS COMPLETED:
SCALING LIMITS:
VALID PARTIAL RESULTS RETAINED:

FULL-TEXT PRIOR-ART REVIEW:
DIRECT EQUIVALENCES FOUND:
FINAL DIFFERENTIATED CONTRIBUTION:
UNRESOLVED ORIGINALITY QUESTIONS:

TARGETED TESTS:
PARSEC-VL TESTS:
FULL REPOSITORY TESTS:
SUBTESTS:
BRANCH-WIDE VERIFICATION:
FINAL INDEPENDENT AUDIT:

STANDALONE CORE REPRODUCTION:
FULL RESEARCH REPRODUCTION:
DELIVERY CHECKSUMS:
ANONYMOUS PACKAGE:

FINAL THEOREM REGISTER:
FINAL CLAIM REGISTER:
FINAL NUMERICAL FREEZE:
FINAL PROOF DOSSIER:

ABSTRACT DRAFT:
PAPER OUTLINE:
MANUSCRIPT DRAFT:
PUBLICATION FIGURES:
PUBLICATION TABLES:

HUMAN MATHEMATICAL REVIEW:
HUMAN AUTHOR APPROVAL:

FINAL MATHEMATICAL CORRECTNESS RATING:
FINAL MATHEMATICAL DEPTH RATING:
FINAL THEORETICAL CONTRIBUTION RATING:
FINAL ORIGINALITY RATING:
FINAL CERTIFICATE ROBUSTNESS RATING:
FINAL PRACTICAL APPLICABILITY RATING:
FINAL SHORT-PAPER READINESS:
FINAL LONG-PAPER READINESS:

FINAL SCIENTIFIC CLASSIFICATION:
FINAL RESEARCH STOP CLASSIFICATION:

REMAINING PUBLICATION BLOCKERS:
REMAINING HUMAN AUTHOR TASKS:
LARGEST REMAINING PUBLICATION RISK:
```

Do not fill unresolved fields with optimistic assumptions.

---

# PART XXV — REQUIRED REPRODUCTION COMMANDS

## 155. Actual user-runnable commands

Provide exact commands for:

1. Starting-state inspection.
2. Previous run identity verification.
3. Diagnostic archive extraction.
4. Diagnostic checksum verification.
5. Frozen DEADLINE counterexample reproduction.
6. Repaired DEADLINE certificate regression.
7. Invalid \(13/2\) master reproduction.
8. Repaired certificate-conversion regression.
9. Required-optional reference reproduction.
10. Repaired reference regression.
11. Cooperative time-budget tests.
12. PSPLIB rational parsing regression.
13. A7 validation checks.
14. Information-event scope checks.
15. V16 symbolic checks.
16. Rule-level certificate audit.
17. W01 analytical reproduction.
18. Retained scalar certificate regression.
19. Flexible reference reproduction.
20. Confirmatory reference reproduction.
21. Strict-below SMT verification.
22. Retained semantic cut verification.
23. Confirmatory certificate verification.
24. Scaling certificate verification.
25. Historical reconciliation.
26. Historical open-interval reproduction.
27. External overlay reproduction.
28. Scaling reproduction.
29. Deduplicated evidence analysis.
30. Final numerical audit.
31. Table regeneration.
32. Figure regeneration.
33. Targeted tests.
34. Full PARSEC-VL tests.
35. Full repository tests.
36. Branch verification.
37. Standalone clean reproduction.
38. Full reproduction smoke test.
39. Final archive creation.
40. Archive verification.
41. Manuscript or publication-draft compilation where applicable.
42. Advisor demonstration.

Do not invent CLI commands.

If a capability is unavailable, record that clearly.

## 156. Suggested versioned launcher

Use a new safe output directory.

For example:

```bash
scripts/run_icaps_capacity_phase4.sh smoke --out "$OUT"

scripts/run_icaps_capacity_phase4.sh repairs --out "$OUT"

scripts/run_icaps_capacity_phase4.sh verify --out "$OUT"

scripts/run_icaps_capacity_phase4.sh full --out "$OUT"

scripts/run_icaps_capacity_phase4.sh package --out "$OUT"
```

These are suggested commands.

Document the actual implemented interface.

The default output must not overwrite Phase 3 r2 or any frozen Phase 4 principal run.

---

# PART XXVI — ADVISOR DEMONSTRATION

## 157. Required final demonstration

Prepare a concise demonstration showing the cumulative research story.

### Demonstration 1 — Exact acquisition structure

Show a progressive-information model.

Reproduce greatest deadline starts, least paid identities and minimum sufficient budgets.

### Demonstration 2 — Information induces physical resource constraints

Use the earlier shared-resource witness where the previous bound of two increases to the verified optimum of four.

### Demonstration 3 — Exact parametric relaxation

Show the true `param-063` value \(88/21\).

Explain why acquisition-removal thresholds alone are insufficient.

Show rejection of the forged \(13/3\) certificate.

### Demonstration 4 — Resource contention delays information

Use W01.

Explain the actual physical ordering and delayed separation.

### Demonstration 5 — Resource-induced additional acquisition

Derive:

\[
T_A<4\Longrightarrow K\in P_B.
\]

Show the missing expenditure consequence.

### Demonstration 6 — Joint completion-charge frontier

Show:

\[
OPT(\lambda)=
\min\left\{
\frac{11}{3}+3\lambda,\;
4+\frac73\lambda
\right\}.
\]

Demonstrate the transition at \(\lambda=1/2\).

### Demonstration 7 — Verified empirical evidence

Present the final X7, X9 and X11 comparison.

Distinguish structural gains from generic scenario grouping.

### Demonstration 8 — Final correctness guarantees

Demonstrate rejection of:

- False DEADLINE certificate.
- False certificate-to-cut conversion.
- Invalid reference exactness claims.

### Demonstration 9 — Scientific limitations

Show one important remaining packing or applicability limitation.

Explain why the work establishes structural necessary bounds rather than general finite-capacity exact optimization.

### Demonstration 10 — Publication conclusion

Summarize the principal mathematical contributions, strongest evidence, closest prior art and remaining human review.

The demonstration must use actual validated results.

Do not construct a favorable demonstration that cannot be reproduced from the final source.

---

# PART XXVII — PRIORITIES AND EXECUTION ORDER

## 158. P0 — Mandatory publication-critical work

Execute in this order where dependencies permit:

1. Inspect starting state.
2. Verify retained archives.
3. Reproduce new independent counterexamples.
4. Repair DEADLINE mandatory membership.
5. Repair certificate-to-cut conversion.
6. Repair required-optional reference.
7. Repair C-11 cooperative limits.
8. Repair C-12 rational parsing.
9. Verify A7 enforcement.
10. Resolve information-event scope.
11. Complete rule-level certificate audit.
12. Reaudit principal mathematical proofs.
13. Complete targeted symbolic repairs.
14. Freeze the corrected source.
15. Reverify principal witnesses and certificate regressions.
16. Reproduce principal confirmatory reference evidence.
17. Reconcile historical and external evidence.
18. Complete closest-prior-art investigation.
19. Produce final claim and theorem registers.
20. Produce final research report and reviewer package.

Begin the abstract-ready publication material and human-review packet as soon as the principal claim scope is stable.

Do not postpone these until every secondary runtime study completes.

## 159. P1 — Final publication support

Complete as much as justified:

- Full controlled reproduction.
- All retained certificate rechecks.
- Deduplicated secondary analysis.
- Final scaling reproduction.
- Complete standalone reproduction.
- Full evidence packaging.
- Manuscript-ready theorem selection.
- Abstract alternatives.
- Initial anonymous manuscript draft.
- Publication figures and tables.
- Advisor demonstration.

## 160. P2 — Narrow optional tasks

Only after principal requirements are satisfied:

- Finish a narrowly scoped convergence proof.
- Complete a specific closedness argument.
- Improve notation consistency.
- Improve proof presentation.
- Add a minimal targeted control for an identified proof gap.
- Improve standalone reproduction portability.

Do not start a new optimization method.

Do not create another research direction merely to increase mathematical novelty.

## 161. Time and resource governance

This is a CPU-first scientific closeout.

Do not start unauthorized:

- GPU experiments.
- Paid model calls.
- External tool campaigns.
- Live production experiments.
- Reverse-image-search campaigns.
- Large dataset downloads.

Preserve all existing GPU restrictions and other users' workloads.

Use bounded worker pools and explicit solver thread limits.

Respect computational budgets.

If a large optional reference call reaches its limit, preserve the valid partial evidence and continue.

---

# PART XXVIII — FINAL ACCEPTANCE GATES

## 162. Gate A — Critical correctness

Pass only if:

- False DEADLINE certificate is rejected.
- False certificate-to-cut conversion is rejected.
- Required-optional reference defect is repaired or accurately unsupported.
- Earlier false scalar certificate remains rejected.
- Earlier historical false-exactness certificate remains rejected.
- Earlier reference exactness defects remain repaired or restricted.
- No known unresolved correctness counterexample remains inside the final claimed scope.

## 163. Gate B — Mathematical theory

Pass only for precisely supported theorem statements.

Require:

- Canonical definitions.
- Explicit assumptions.
- Correct proof direction.
- Correct physical semantics.
- Correct equality.
- Complete principal proof arguments.
- Explicit unsupported cases.

Human review must be reported separately.

Do not mark human review as passed unless it actually occurred.

## 164. Gate C — Certificate soundness

Require:

- Complete proof-obligation matrix.
- Valid primitive rules.
- Valid rule dependencies.
- Valid parametric intervals.
- Valid conflict cores.
- Valid converter scopes.
- Valid master constraints.
- Accurate certificate dispositions.
- Explicit trust boundary.

A passing mutation suite alone is insufficient.

## 165. Gate D — Independent evidence

Require:

- Correct original reference scope.
- Principal reference reproduction.
- Original replay.
- Strict-below validation.
- Retained cut verification.
- Correct historical provenance.
- Correct numerical accounting.
- Explicit limited and unsupported cases.

## 166. Gate E — Reproducibility

Require:

- Frozen source identity.
- Frozen input identity.
- Exact reproduction commands.
- Clean standalone extraction.
- Documented full reproduction.
- Verified checksums.
- Regenerated tables and figures.
- Permanent critical regressions.

## 167. Gate F — Originality

Provide the actual outcome of the closest-prior-art review.

Pass a specific differentiation claim only where the comparison justifies it.

If literature uncertainty remains, classify it accurately.

Do not treat originality as automatically satisfied by lack of a discovered equivalent.

## 168. Gate G — Publication coherence

Require:

- One central research question.
- Three or fewer principal connected mathematical contributions where practical.
- Clear exact-versus-relaxed scope.
- Correct experimental interpretation.
- Appropriate limitations.
- Canonical notation.
- Accurate headline numbers.
- An abstract-ready evidence-supported research narrative.
- Appropriate supplementary material.

## 169. Gate H — Human author readiness

Require an actionable human-review and author handoff.

Explicitly identify:

- Proofs needing human approval.
- Originality statements needing human confirmation.
- Manuscript revisions.
- Conference formatting requirements.
- Submission tasks.

The coding agent cannot certify human approval on its own.

---

# PART XXIX — FINAL STOPPING DECISION

## 170. Stop broad development

The previous scientific decision was:

```text
STOP_NEW_METHODS_REPAIR_AND_VERIFY_ONLY
```

Preserve this strategy unless the final audit establishes a publication-critical reason to narrow or correct an existing result.

Do not recommend another broad research phase merely because practical applicability remains modest.

The main remaining publication risks are:

- Correctness.
- Proof rigor.
- Certificate soundness.
- Originality.
- Manuscript clarity.
- Scientific scope.
- Human review.

They are not best addressed by another large algorithmic extension.

## 171. Final stopping classifications

At the end, choose the most accurate classification:

```text
STOP_RESEARCH_EXPANSION_READY_FOR_HUMAN_REVIEW

STOP_RESEARCH_EXPANSION_MANUSCRIPT_REVISION_REQUIRED

STOP_RESEARCH_EXPANSION_PRIOR_ART_NARROWING_REQUIRED

STOP_RESEARCH_EXPANSION_TARGETED_CORRECTNESS_REPAIR_REQUIRED

PRINCIPAL_CLAIM_WITHDRAWAL_OR_MAJOR_NARROWING_REQUIRED
```

Do not force a favorable classification.

Justify it using actual final evidence.

## 172. Final human author handoff

For every outstanding action, specify:

```text
Action identity

Publication priority

Exact issue

Affected theorem or manuscript section

Current evidence

Required human decision

Required correction

Completion criterion
```

Do not produce another vague research roadmap.

The user needs a final actionable scientific package.

---

# PART XXX — FINAL RESEARCH RESPONSIBILITY

## 173. What success means

This phase succeeds scientifically if the final research becomes more trustworthy, even if no new optimization improvement is discovered.

A successful final outcome includes:

- Corrected certificate interfaces.
- Corrected original reference scope.
- Sound retained mathematical deductions.
- Accurate theorem statements.
- Stronger independent verification.
- Complete evidence accounting.
- Honest originality assessment.
- Reproducible principal results.
- A coherent manuscript foundation.
- Explicit remaining human-review responsibilities.

It is not necessary to improve the historical lower bounds again.

It is not necessary to invent another exact scheduling subclass.

It is not necessary to achieve a higher numerical score in every rating category.

## 174. Final expected scientific contribution

The project should conclude with the strongest defensible characterization of:

\[
\begin{aligned}
\text{Progressive information}
&\longrightarrow
\text{Necessary irreversible acquisitions},\\
\text{Necessary acquisitions}
&\longrightarrow
\text{Physical resource requirements},\\
\text{Resource contention}
&\longrightarrow
\text{Delayed information},\\
\text{Delayed information}
&\longrightarrow
\text{Additional acquisitions and expenditure}.
\end{aligned}
\]

The paper should explain these relationships through a coherent mathematical theory.

The exact capacity-free characterization and the finite-capacity necessary extensions must remain distinguishable.

## 175. Final scientific integrity instruction

Never claim:

- A false theorem as established.
- A sampled check as a general proof.
- A valid timing certificate as an acquisition certificate.
- A necessary condition as sufficient without proof.
- A relaxation optimum as original optimality.
- A numerical bracket as exact equality.
- A limited reference result as an exact optimum.
- An archive status as independently reproduced mathematics.
- A duplicate record as a new structural example.
- An established prior technique as original mathematics.
- Human review that has not occurred.
- Guaranteed ICAPS acceptance.

If a previously claimed contribution is weaker than expected, characterize it honestly.

If an important new defect is found, preserve and repair it.

If a strong theorem survives every challenge, present it clearly and confidently within its justified scope.

## 176. Final assignment

Execute Additional Research Phase 4 thoroughly.

This is the final planned research phase.

Prioritize the newly discovered certificate and reference defects, the complete rule-level soundness audit, principal mathematical proof review, exact evidence reconciliation, nearest-prior-art differentiation, and a controlled final reproduction.

Do not start another broad research methodology.

Prepare a publication-quality final scientific report, canonical mathematical proof dossier, complete reproducible evidence package, conservative abstract, manuscript-ready contribution structure, independent reviewer materials, and actionable human author handoff.

The final objective is not to accumulate more algorithms, tests or benchmark records.

The final objective is to convert the existing substantial body of work into the strongest defensible, mathematically correct, independently verifiable and scientifically coherent ICAPS 2027 main-track long-paper contribution.

Begin final Phase 4 implementation, verification and scientific closeout now.