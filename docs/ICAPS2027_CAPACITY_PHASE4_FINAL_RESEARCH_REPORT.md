# PARSEC-VL Additional Research Phase 4: final research report

**Scope.** The final closeout for the ICAPS 2027 long paper, under the Phase 4 instructions (Sections 1–176).

**Principal run.** R4 = `outputs/parsec_vl/icaps2027-capacity/additional-phase4-20261205-r1`.

**Frozen predecessor.** r2 = `outputs/parsec_vl/icaps2027-capacity/additional-phase3-20261205-r2`, unchanged; its preregistration hash is re-checked by audit A.

**Detailed documents.** `docs/icaps2027/capacity_phase4/`, cited by name below.

**Machine-readable truth.**
- `R4/FINAL_NUMBERS_FREEZE.json` (numbers);
- `R4/FINAL_THEOREMS.json` (theorems);
- `R4/correction-ledger.json` (defects);
- `R4/FINAL_CLAIMS.json` (claims);
- `R4/FINAL_STOP_DECISION.json` (ratings and the Section 154 summary).

**Status.** No result has had human mathematical review (HUMAN_REVIEW_PENDING). Nothing has been submitted, and no author approval is recorded.

---

## A. Executive scientific verdict

Phase 4 did not add a method. It made the existing work more trustworthy.

**Repaired.**
- Three defects found by the independent Phase 3 audit were reproduced from the frozen sources and repaired:
  - C-13: the checker accepted DEADLINE premises on optional identities;
  - C-14: the converter turned timing-only certificates into purchase cuts, giving a false master bound of 13/2 > OPT = 11/2;
  - C-15: the reference treated `require` on an optional identity as infeasible.
- The Phase 3 runtime and parsing defects were repaired:
  - C-11: cooperative budgets with partial-result preservation;
  - C-12: exact rational parsing.
- A symbolic-encoding defect was repaired (C-18, V16 active source).
- The A7 and INFORMATION_EVENT scopes were made consistent (C-16, C-17).
- One new reporting and serialization defect was found in Phase 4 and reclassified (C-22).

**Verified.**
- All 324 confirmatory records were re-run, and every arm value is identical to r2 on every field.
- 636/636 strict-below SMT queries are UNSAT.
- 479/479 cuts are confirmed; 1,157 + 727 certificates are verified.
- 70/70 corruptions are rejected and 18/18 controls are accepted.
- 57/57 historical open intervals, 96/96 PSPLIB overlays and 18/18 scaling layouts were evaluated with 0 errors and 0 process limits.

**Narrowed.**
- T3.12 became T4.1–T4.3.
- T3.5 is restricted to mandatory DEADLINE.
- T3.6 is restricted.
- T1 is presented as a closed form of known propagation.
- C2 is a lemma.
- INFORMATION_EVENT is necessary-only.

**Consolidated.**
- One authoritative theorem ledger (22 entries) and correction ledger (C-1…C-22).
- A claim register of 26 claims, bound to the freeze.
- A manuscript draft, a reviewer package and a human handoff.

**Bottom line.**
- The mathematical core survives every challenge raised so far, within its stated scope:
  - the exact capacity-free acquisition structure (NF, T1, LA, MB);
  - the resource-conditioned cross-world purchase deduction (T3.2 → T3.4), used soundly in an expected master (T3.8).
- The empirical contribution is real but bounded:
  - generated models only;
  - X11 closes or materially reduces 88 of 106 gaps, of which 20 need generic scenario grouping;
  - 0/96 PSPLIB improvements.
- Stop classification: **STOP_RESEARCH_EXPANSION_MANUSCRIPT_REVISION_REQUIRED** (section V).

## B. Starting state

Recorded in `R4/starting-state.json` and inspected in Phase 4 before any change.

**Repository and runs.**
- Branch `icaps_27` at commit 72e68b8. Earlier uncommitted work was preserved, and no commit was made.
- Retained runs: Phase 1 r4, Phase 2 r3, Phase 3 r1 and r2, each with its preregistration hash recorded.
- The r2 identity matches the frozen Phase 3 identity.
- The Phase 2 and Phase 3 diagnostic directories in r2 pass their inner SHA-256 checks.

**Environment.**
- Python 3.11.2 and OR-Tools 9.14. OR-Tools is used only through the Phase 1 comparator, with `cp_seconds=0`.
- z3 is provided through the system libz3 via ctypes; it is not importable in `.venv`.
- matplotlib 3.11.

**Resources.**
- 64 CPUs and 504 GB RAM. Bounded at 12 workers.
- CPU only: no GPU (GPU 0 unused; GPU 1 belongs to another user), no network campaigns and no paid services.
- PSPLIB is read from the existing `/tmp/parsec-capacity-psplib/j30.sm.tgz`.

## C. New defect reproduction

Reproduced from the frozen Phase 3 code in two independent ways (`PHASE3_COUNTEREXAMPLE_REPRODUCTION.md`):
- by unpacking the r2 anonymous archive and running `diagnostics_phase3/counterexamples.py`;
- by the Phase 4 `counterexamples` stage, recorded in `R4/counterexamples/phase3_frozen_counterexamples.json`.

| Defect | Frozen behaviour | Correct behaviour |
|---|---|---|
| W03 DEADLINE (C-13) | Forged DEADLINE on an optional identity accepted: `JOINT_DEADLINE_CHARGE_CONFLICT_VERIFIED` | Optional identities may run past the evidence date. No deadline fact follows |
| Certificate-to-cut (C-14) | A valid EARLIEST certificate was converted into an acquisition implication. Master = **13/2** | Exact original optimum = **11/2**. A lower bound above OPT is invalid |
| Required optional (C-15) | `require` on an optional identity returned INFEASIBLE_PROVEN | OPTIMAL, value 1 (launching the identity is legal) |
| A7 (C-16) | Zero-duration model | Rejected before any rule fires (already true; documentation corrected) |
| INFORMATION_EVENT (C-17) | Accepted by the engine and checker, though documented as unsupported | Outcome B (section D) |

## D. Final correctness repairs

The full ledger, with all thirteen fields of Section 143 per defect, is in `FINAL_CORRECTNESS_REPAIRS.md` and `R4/correction-ledger.json`. Historical identifiers C-1…C-12 are not renumbered.

| ID | Repair | Mathematical reason | Regression | Effect on retained evidence |
|---|---|---|---|---|
| C-1…C-10 | Phase 3 repairs (scalar v2 binding and sufficiency, frontier objectives, X5/X6 statuses, historical verifier, stale status) | — | Phase 3 audit groups re-run on R4: all PASS. 120/120 scalar certificates and 604/604 mutations | None |
| C-11 | Cooperative `Budget` inside the batch, subset, frontier, basis and master loops; child budgets; partial preservation; process budget as a backstop | A limit must yield a valid bound or an explicit limit row, never a lost record | budget_regression 7/7 | 6 historical records and deep-64 now complete |
| C-12 | `capacity_numeric.exact` at every parsing boundary | Comparison of `Fraction` with a string | numeric_regression 19/19 | PSPLIB 96/96, 0 errors |
| C-13 | DEADLINE requires o ∈ M_w, recomputed from the model | Only mandatory identities must finish by the evidence date | deadline_controls 10/10 | None (the producer emits DEADLINE only on M_w) |
| C-14 | Only PRESENT → implication and INFEASIBLE → conflict, after scope, query, core and target validation | A timing fact does not imply a purchase | conversion_matrix 45/45; master_regression 3/3 | None (the pipeline converted only PRESENT/INFEASIBLE) |
| C-15 | `require` = acquisition; ALL_LEGAL when `require` leaves M_w; `done()` demands launch | REQUIRED_UNION omits query-required optional identities | reference_controls 16/16 | None (`validate_cut` uses `forbid`) |
| C-16 | Positive durations checked at the validator, engine, checker, reference and master | Observation strictly after launch (A7) | semantic_controls A7-* | None |
| C-17 | Capability ledger. INFORMATION_EVENT policies are timed policies, so necessary deductions stay valid; the references reject | Necessary conditions need only timed feasibility | semantic_controls; audit D | None |
| C-18 | V16 encoding uses the active forcing source | Min over all sources over-approximates | v16_rerun 24/24 UNSAT; frozen encoding SAT on S1/S2 | Engine and checker unaffected |
| C-19 | Symbolic counts and domains recounted from raw rows | Documentation | — | — |
| C-20 | T3.12 narrowed to T4.1–T4.3 (obligations O1–O6) | Soundness only for the documented rule set and conversions | — | — |
| C-21 | T3.6 restricted (boolean components; round cap) | Late releases and infinite values break monotone counting | — | — |
| C-22 | Legacy r2 W01 certificate normalized from the display serializer to wire form | The file was written with `jsonable` ("(2+1t)"), not `dump` ([c,k]) | live in audit C | Reclassified VALID_LEGACY_CONTENT_DISPLAY_SERIALIZATION. The frozen row is kept. The stored file is not machine-checkable as stored |

**Evidence-accounting note (H-12).** flex-084, the single MATERIAL case among the 29 substantive retrospective gaps, is a 1.16×10⁻¹⁸ binary-float residual of the old relaxation. Section M explains it.

## E. Certificate soundness

**Rule-level audit.** `CERTIFICATE_PROOF_OBLIGATIONS.md` covers every primitive rule:
- its premises and the strictness of each;
- what the checker recomputes;
- what it trusts;
- the counterexample controls.

**Theorems** (`FINAL_CERTIFICATE_SOUNDNESS.md`):
- T4.1 (checker soundness, obligations O1–O4);
- T4.2 (converter soundness: only two conversions);
- T4.3 (master lower-bound soundness: X7/X8/X9 ≤ OPT, and a master optimum is not an original optimum).

**Trust boundary** (`CERTIFICATE_TRUST_BOUNDARY.md`).
- Trusted:
  - `Fraction` and the interpreter;
  - model validation;
  - fingerprint;
  - `fits`;
  - the floor recomputation.
- The floor recomputation is the only numerical code shared with the producer.
- The checker has its own `Val`, `distinguishing`, `legal` and `overloaded`.
- Original optimality and X10 values are outside the boundary. They rely on the exact reference, replay and strict-below SMT.

**Evidence.**
- 1,157 confirmatory and 727 scaling certificates verified, 0 rejected.
- 70/70 semantic corruptions rejected and 18/18 controls accepted.
- 15/15 witness certificates re-issued under Phase 4 rules verify from JSON.

**Limitations to state in the paper.**
- Soundness is relative to the documented rules.
- FLOOR trusts the shared floor code.
- ENERGETIC and SHAVE steps are point-only.
- Certificates certify necessary conditions, not optimality.

## F. Final mathematical theory

Sources: `FINAL_THEORY.md` (statements and proofs), `FINAL_THEOREM_REGISTER.md` (authoritative ledger, Section 144), `FINAL_ASSUMPTION_LEDGER.md` and `FINAL_NOTATION.md`.

**Exact regime (ample capacity, timed contract).**

| ID | Result | Disposition |
|---|---|---|
| NF | Observe-early, commit-late normal form dominates every feasible policy in completion times **and** paid sets | PRINCIPAL_PAPER_THEOREM |
| T1 | Closed-form greatest deadline table; finite entries are necessary presences; feasible iff D dominates the release floor (equality allowed) | PRINCIPAL_PAPER_THEOREM (closed form of known DC propagation) |
| LA | Least paid set P_v^D ⊆ P_v^π for every policy meeting D | PRINCIPAL_PAPER_THEOREM |
| MB | Minimum sufficient vector budget max_v c_j(P_v^D), attained in every coordinate simultaneously | PRINCIPAL_PAPER_THEOREM |

**Finite-capacity regime (necessary conditions only).**

| ID | Result | Disposition |
|---|---|---|
| C2 | Finite table entries remain necessary for every original policy | SUPPORTING_LEMMA (known specialization) |
| T3.1 | Detectable-precedence order deduction | SUPPORTING_LEMMA (established) |
| T3.2 | Conditioned separation: δ^π(w,v) ≥ min over distinguishing h of max(E_wh, E_vh) + min(p_w(h), p_v(h)) | PRINCIPAL_PAPER_THEOREM |
| T3.4 | If o ∈ M_v must start by x and δ(w,v) ≥ d with x < d (or x ≤ d with a strict separation fact), then o must be bought in w | PRINCIPAL_PAPER_THEOREM |
| T3.5 | Iterative soundness for the repaired checker | SUPERSEDED_OR_REPAIRED |
| T3.6 | Convergence, restricted | SUPERSEDED_OR_REPAIRED |
| T3.7 | Parametric implications on certified intervals | SUPPORTING_LEMMA |
| T3.8 | Expected-master validity | PRINCIPAL_PAPER_THEOREM |
| T3.9 | Scenario grouping X10 ≤ OPT | ALGORITHMIC_SUPPORT (prior art) |
| T3.10–11 | W01 witness: X6 = 6 < OPT = 19/3; OPT(λ) = min(11/3 + 3λ, 4 + 7λ/3) | PRINCIPAL_PAPER_THEOREM (witness) |
| T4.1–T4.3 | Certificate, converter and master soundness | SUPPORTING_LEMMA |
| P | Finite candidate set and root attainment, heterogeneous rays | SUPPLEMENTARY_THEOREM |
| CX | Complexity results | SUPPORTING_COMPLEXITY_RESULT |
| CL | Multidimensional closedness | UNSUPPORTED_OR_OPEN |
| N3.x | W02, W22, W23/W23b, W24, W25 boundary results | NEGATIVE_BOUNDARY_RESULT |
| CJ | Conjectures | UNSUPPORTED_OR_OPEN |

**Complete assumptions** are in `FINAL_ASSUMPTION_LEDGER.md`:
- A7: positive durations;
- observation at completion;
- a predecessor-closed, start-independent backbone;
- noninformative discretionary identities;
- fixed releases;
- the A9 reference budget.

## G. Proof review

Phase 4 reaudited each principal proof step by step against its source document (`FINAL_THEORY.md`).

**Gaps investigated and outcomes.**
- **DEADLINE scope in T3.5.**
  - The DEADLINE premise is valid only for mandatory identities.
  - The theorem now restricts it to M_w (C-13).
  - The producer never violated this.
- **Equality in T3.4.**
  - With a non-strict separation premise, launching exactly at the distinction date is legal.
  - The theorem requires x < d, or a strict SEP fact.
  - The equality control confirms this: weakened premise SAT, strict V14 UNSAT.
- **Distinguishing channels in T3.2.** Both duration and outcome differences, observed at completion, are needed. The omitted-channel control is SAT.
- **Convergence (T3.6).** The general numeric argument ignored late releases and infinite values. It is restricted (C-21).
- **Certificate soundness (T3.12).** It was too broad and is narrowed to T4.1–T4.3 (C-20).
- **C2.** A relaxation's necessary conditions remain necessary. It is presented as a lemma.

**Human review.**
- `HUMAN_PROOF_REVIEW_PACKET.md` gives the review order (main-paper theorems first), 12 targeted questions and a template.
- `HUMAN_REVIEW_STATUS.md` records **no review performed**.
- The automated process cannot certify human approval.

## H. Originality

Sources: `THEOREM_LEVEL_DIFFERENTIATION.md` (literature matrix, 10 equivalence investigations), `FINAL_LITERATURE_MATRIX.md` and `FINAL_NOVELTY_STATEMENT.md`.

**Closest work.**

| Result | Closest work |
|---|---|
| NF | Earliest-start policies (Möhring–Radermacher–Weiss) and CSTN earliest strategies (no paid-set dominance) |
| T1 | Comin–Rizzi latest-start propagation under DC (Lemma 1); always-present nodes |
| T3.2 | Difference sets (Comin–Rizzi), detectable precedence (Vilím) and indistinguishability (Goel–Grossmann), separately |
| T3.4 | Conditional NAC (Goel–Grossmann), once a lower bound on δ exists |
| T3.7 / T3.8 | Logic-based Benders (Hooker; Elçi–Hooker 2022) |
| P | Carlier–Jouglet–Sahli 2024 (uniform shift) |
| X10 | Sandıkçı et al. 2013; Ryan et al. 2020 (established) |

**Result.**
- **No direct theorem-level equivalence was found.**
- No result is rated SUBSTANTIALLY_DIFFERENTIATED. The closest-model papers (Colvin & Maravelias 2008/2010/2011, B5) were read only as abstracts, because the full texts are paywalled.
- MB, T3.2, T3.4 and T3.8 remain LITERATURE_UNRESOLVED against B5. P remains unresolved against the full Carlier–Jouglet–Sahli text.

**Defensible differentiation.**
- The exact acquisition structure: simultaneous least paid sets and minimum vector budgets.
- The resource-conditioned cross-world purchase deduction and its certified use in an expected master.

**Credited, not contributed:**
- disjunctive and energetic reasoning;
- conditional NAC;
- LBBD;
- scenario grouping;
- branch and bound;
- rational LP;
- proof DAGs.

## I. Reference validation

Sources: `REFERENCE_EXACTNESS_CONTRACT.md` and `FINAL_SEMANTICS_CAPABILITIES.md`.

**Supported original semantics** (exact within the state/time budget A9):
- pure robust;
- additive expected;
- fixed-deadline minimum charge;
- required mandatory and required optional identities (C-15);
- forbidden identities;
- affine bottleneck;
- weighted and lexicographic objectives from the nondominated frontier (W28: 32/3 and (10, 2/3));
- strict local-event dispatch with ALL_LEGAL (W22 = 11).

**Unsupported (rejected):** INFORMATION_EVENT dispatch, and public or world-dependent releases.

**Checks.**
- Every OPTIMAL reference result runs an internal independent replay and raises an error on mismatch.
- 318 expected and 318 robust optima are identical to r2.
- 636/636 strict-below SMT queries are UNSAT: no original policy lies strictly below a claimed optimum.

## J. Symbolic verification

Source: `FINAL_SYMBOLIC_VERIFICATION.md`, recounted from raw rows (C-19).

**Domains.** Durations in [1/2, 6], deadlines in [0, 40], releases fixed.

**Structures.** 26 configurations (24 records + 2 group-packing), with 18 distinct structure keys.

**Rows (270 in total).**
- Theorem-property rows: 201 UNSAT and 17 VACUOUS (V11 8, V14 3, V15 3, V20 3).
- Controls: 48 SAT, 1 UNSAT and 3 VACUOUS.
- The single UNSAT control is the equality control on W23b-ambiguous-two-world. It is reported as non-informative.

**V16.**
- The frozen encoding is SAT on S1 and S2, so the defect is reproduced.
- The repaired active-source encoding is UNSAT on 24/24.

**Status.** All symbolic checks are bounded evidence, **not proofs**.

## K. Confirmatory reproduction

Source: `FINAL_BENCHMARK_RECONCILIATION.md` §1–4.

**Populations and identity with r2.**
- 324 records attempted (tiny 100, interaction 144, broad 80); 318 evaluated with an exact original reference.
- 6 records are unsupported (broad: INFORMATION_EVENT or public releases).
- Every arm value is identical to r2 on every field (0 differences). The aggregates are identical.
- There are 313 numerically distinct models (one six-fold duplicate group) and 183 labelled signatures.

| Arm | Strict improvements over X6 | Closed | Closed or material |
|---|---|---|---|
| X7 | 29 | 24 | 29 |
| X9 = LE | 77 | 50 | 68 |
| X11 | 91 | 74 | 88 |

- There are 106 old gaps.
- X11 reduces 3 more without closing or materially reducing them, and leaves 15 unchanged.
- 0 bounds lie above an exact optimum.
- Robust objective: 38 old gaps, 13 closed.

## L. Mechanism-specific contribution

**X7, the conditioned acquisition-forcing cuts alone.**
- Closes 24 of the 106 gaps.
- Improves 29 strictly; all 29 are closed or material.

**X9 adds the certified relaxation cuts:** 68 closed or material.

**X11 adds generic scenario grouping X10:** 88 closed or material. **20** of the 88 need grouping.

**Comparison with grouping.**
- X10 is strictly above LE on 30 of 165 grouped models; LE is strictly above X10 on 20.
- B4 is strictly above LE on 14 of 165; LE is strictly above B4 on 28.

**Cohorts.**
- Sampled: 124 records, 13 gaps. All 13 are closed by X9; X7 closes 10.
- Structured: 194 records, 93 gaps. X11 closes 61, and 75 are closed or material.

**Interpretation.**
- The mechanism contributes real, isolated closures.
- Generic grouping is complementary and often stronger.
- The evidence rests mainly on designed families.

## M. Retrospective gaps

Source: `FINAL_BENCHMARK_RECONCILIATION.md` §5.

**29 substantive gaps** (flexible population).

| Class | Count | Details |
|---|---|---|
| CLOSED | 20 | First arm X7 12, X10 7, LB 1 |
| MATERIAL | 1 | flex-084 |
| REDUCED | 1 | flex-079 (X10) |
| UNCHANGED | 7 | — |

- **The single MATERIAL case is a numerical artifact.** flex-084's X6 lies 1.16×10⁻¹⁸ below OPT = 17/3. It is a binary-float residual stored as a dyadic rational.
- The accurate count is therefore **28 substantive gaps plus 1 numerical artifact**. The frozen class is retained and the paper must say this (claim E5, H-12).
- All 12 X7-first closures lie in the `deep` generator family, so **the concentration persists**.

**10 numerical residuals** (flex-001, 013, 015, 036, 048, 049, 051, 060, 072, 120).
- The stored X6 values were dyadic rationals a few ULPs below OPT.
- Exact recomputation gives X6 = OPT, so they are NO_OLD_GAP and are not counted.

**6 robust gaps:** 1 closed (flex-131: 1/2 → 0), 1 reduced, 4 unchanged.

## N. Historical applicability

Source: `FINAL_HISTORICAL_RECONCILIATION.md`.

**Records.**
- 348 records, each with its original policy replayed.
- 295 have a known optimal value.
- 291 intervals match.
- 251 are reproduced by the exact original reference.
- 8 rest on archive provenance only.
- 49 are unresolved; 53 records have no known value.
- 57 have positive width.

**Open intervals.**
- All 57 were attempted and evaluated, with 0 process limits. The six previously limited records evaluate with no gain.
- One lower bound improves: closeout-fresh-031 rises from 35449/7 to 35494/7 against an upper bound of 39947/7, about 1.0% of the width. This is **not material**.
- 0 intervals are closed, there are 0 new optima and 0 violations.
- Archive provenance is never presented as reproduction.

## O. External applicability

PSPLIB j30: 96 overlays (48 phase1 + 48 shared), all accounted for, with 0 error rows. The C-12 rows were recovered.

- **0/96 improve the strongest retained Phase 2 lower bound.**
- Level E improves the uncapacitated root bound on 22 overlays, and goes beyond level B on 8.
- No bound lies above a retained upper bound or deterministic optimum.

Defensible claim: the certified deductions are valid on standard RCPSP-derived overlays. They do not improve the strongest earlier evidence there. There is no basis for a production acceleration claim.

## P. Computational behavior

Sources: `RUNTIME_LIMIT_REPAIR.md` and `R4/audits/cutloop_profile.json`.

**Cooperative limits (C-11).** Phase 4 parameters:
- `group_total_seconds` 120;
- `cut_hard_seconds` 900;
- a task allowance of 3,000 s for the historical and scaling stages.

**Campaign.**
- 23 stages, 0 errors, 0 process limits.
- Historical: the longest record took 138 s.

**Scaling.**
- 18/18 layouts complete. 727/727 certificates verify.
- deep-64-32-2-2 now completes:
  - 630 certificates;
  - implications in 1,903 s;
  - master node limit at 1,021 s, with the valid root bound kept.

**The 1,174 s cut loop on blocks-64-128.**
- The profile shows the master took 7.7 s in total. One level-E oracle call (`engine_cuts`) took 1,113 s and found no violated cut.
- Oracle calls are not interruptible. The result is valid, but its runtime is unbounded.
- No real-time guarantee is claimed (H-11).

**Overhead.**
- Phase 4 per-record times are about 2–3× Phase 3 because of the added checks.
- No speed advantage is claimed.

## Q. Negative scientific findings

Preserved in the claim register as NEGATIVE_RESULT or OPEN:

1. 0/96 PSPLIB improvements over the strongest retained bounds.
2. One non-material historical improvement; 0 intervals closed; 0 new optima.
3. Generic scenario grouping beats LE on 30/165, and B4 beats LE on 14/165. 20 of the 88 X11 successes need grouping.
4. 7 substantive retrospective gaps are unchanged, and one "material" case is a float artifact.
5. Mechanism-first closures are concentrated in the `deep` family.
6. The sampled cohort has few gaps (13/124), so generalization is weak.
7. LE is not exact; propagation is not complete.
8. There is no speed advantage, and the level-E oracle is not interruptible.
9. Numeric convergence is only restricted, and multidimensional closedness is open.
10. The negative boundary witnesses: W02 (delay without acquisition), W22, W23/W23b, W24 (pair coupling insufficient) and W25.
11. Novelty is not established against B5.
12. 17 vacuous symbolic theorem rows; bounded checks only.
13. The legacy r2 W01 certificate file is not machine-checkable as stored (C-22).

## R. Reproducibility

Source: `FINAL_REPRODUCIBILITY.md`.

- **Mode A (standalone core).**
  - Uses `delivery/standalone-core.zip`, the standard library and optional z3.
  - Reproduces in about 5 s:
    - the 7 regression suites;
    - the 5 repaired Phase 3 counterexamples;
    - the forged param-063 and historical forgeries;
    - the W01 demonstration and frontier;
    - the V16 defect.
  - The output is compared with `core_expected.json`.
  - This was verified from a clean extraction by the packaging verifier. The first trial verification failed: the core archive lacked the historical inputs that the forgery check rebuilds. They were added, and the verification was re-run.
- **Mode B (full).**
  - `scripts/run_icaps_capacity_phase4.sh full --out NEW` runs 23 stages (about 45 min, 12 workers), then the registers, analysis, demonstration and audit.
  - It refuses the r2 directory.
- **Commands.** 42 documented commands (Section 155), each using an existing interface. Command 41 (LaTeX compilation) was not executed, because no TeX engine is installed.
- **Audit.** `scripts/capacity4_audit.py`, groups A–H, re-executes every counterexample live and re-runs the Phase 3 audit groups. **Overall PASS.**
- **Tests.** Targeted Phases 1–4: 82 passed. `tests/parsec_vl`: 675 passed. Full repository: 1,439 passed and 451 subtests passed.
- **Archives.** 8 archives with SHA-256 and clean-extraction verification; the anonymity scan of the anonymous and publication archives finds 0 hits. The results are in `R4/delivery/` and section U.

## S. Publication contribution selection

Source: `PAPER_CONTRIBUTION_SELECTION.md`.

- **C1. Exact capacity-free acquisition structure** (NF, T1, LA, MB).
- **C2. Transfer to physical resources** (the C2 lemma): the characterizations become necessary conditions.
- **C3. Capacity-conditioned information and acquisition feedback.**
  - T3.2 → T3.4: contention delays information, which forces additional purchases.
  - It is used through certified deadline-charge implications in an expected master (T3.7, T3.8, T4.1–T4.3).
  - It is illustrated by W01.

## T. Manuscript support

| Item | Source |
|---|---|
| Abstracts (3 variants: conservative, balanced, stronger-after-B5) | `ABSTRACT_DRAFTS.md` |
| Outline | `PAPER_OUTLINE.md` |
| Draft | `MANUSCRIPT_DRAFT.md` |
| Anonymous LaTeX (generated) | `latex/main.tex`, `latex/body.tex` |
| Bibliography (16 entries; 6 flagged VERIFY) | `latex/refs.bib`, `BIBLIOGRAPHY.md` |

**Title:** "When Contention Delays Information: Exact Acquisition Structure and Certified Purchase Deductions for Deadline-Constrained Scheduling under Progressive Information".

**Main-paper theorems:** NF, T1, LA, MB, T3.2, T3.4, T3.8 and W01. **Supplement:** C2, T3.5–T3.7, T4.1–T4.3, P, CX and N3.x.

**Figure.** W01 in three panels: separation 1 → 3, identities paid, and OPT(λ). Files: `R4/figures/w01_figure.*`.

**Tables.**
- Table 1: headline arms.
- Table 2: cohorts and baselines.
- Table 3: retrospective gaps, with the flex-084 note.

**Claims.** 26 claims in `PUBLICATION_CLAIM_REGISTER.md`, each with the fields of Section 131. Every number is bound to the freeze, and the prohibition register is checked by audit H.

**Not done here:**
- compilation in the AAAI-27 kit;
- page fit;
- citation verification.

## U. Final readiness assessment

Source: `FINAL_STOP_DECISION.md`, with every dimension explained.

| Dimension | Phase 3 | Phase 4 |
|---|---|---|
| Mathematical correctness | 8.6 | 9.0 |
| Mathematical rigor | 9.0 | 9.2 |
| Mathematical depth | 8.9 | 8.9 |
| Theoretical contribution | 9.0 | 8.9 |
| Differentiated originality | 8.1 | 8.1 |
| Certificate robustness | 8.0 | 9.0 |
| Independent validation | 9.5 | 9.6 |
| Practical applicability | 6.7 | 6.7 |
| Reproducibility | 9.2 | 9.5 (delivery verification PASS) |
| Scientific coherence | 9.2 | 9.4 |
| Short-paper readiness | 9.4 | 9.4 |
| Long-paper readiness | 8.6 | 8.8 |

**Readiness, distinguished.**
- Research material: READY.
- Manuscript: REVISION_REQUIRED.
- Human review: ready to start, not performed.
- Submission: NOT_READY (human tasks).

**Blockers:** H-1 to H-6 (section W).

## V. Final stopping decision

**`STOP_RESEARCH_EXPANSION_MANUSCRIPT_REVISION_REQUIRED`.**

- No correctness repair is outstanding: the audit passes, every known counterexample is rejected live, and no bound lies above an exact optimum.
- No principal claim fails, and no direct equivalence has been found.
- Prior-art narrowing is possible but not established, so it is a P0 human action (H-2), not the classification.
- The manuscript needs revision before submission:
  - it is not compiled;
  - its page fit is unknown;
  - 6 citations are unverified;
  - its novelty wording depends on H-2;
  - Table 3 needs the flex-084 note.
- The earlier strategy STOP_NEW_METHODS_REPAIR_AND_VERIFY_ONLY is preserved. Further broad methodological development is **not** justified.

## W. Author handoff

`FINAL_AUTHOR_HANDOFF.md` gives every field of Section 172 for each item. In summary:

| ID | Priority | Action |
|---|---|---|
| H-1 | P0 | Human proof review of the main-paper results |
| H-2 | P0 | Read Colvin & Maravelias in full; choose the novelty statement |
| H-3 | P0 | Verify every citation against primary records |
| H-4 | P0 | Compile in the AAAI-27 kit; fit 8 pages; choose the title and abstract |
| H-5 | P0 | Authorship, co-author approval and reciprocal reviewer |
| H-6 | P0 | Abstract registration (7 Dec 2026, 23:59 UTC−12) and full paper (14 Dec) |
| H-7 | P1 | How prominently to report 88 versus 68 |
| H-8 | P1 | Report the family concentration |
| H-9 | P1 | Supplementary upload decision |
| H-12 | P1 | Report flex-084 as a numerical artifact |
| H-13 | P1 | Name the z3 dependency |
| H-10 | P2 | Numeric convergence and closedness |
| H-11 | P2 | Mention that oracle calls are not interruptible |

The automated process has not submitted anything, contacted anyone or recorded any approval.
