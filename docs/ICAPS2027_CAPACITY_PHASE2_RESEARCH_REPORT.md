# ICAPS 2027 Additional Research Phase 2: information-induced capacity reasoning

**Final run:** `outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r3`.
* Preregistration sha256 `5854b604…`.
* All 10 stages completed with no errors.
* Independent Audits A–H all PASS, so the correctness gate passed.

Every number below comes from `NUMBERS_FREEZE.json` or from the stored records
of that run. Detailed proofs are in `docs/icaps2027/capacity_phase2/`.

No result has had human mathematical review. Nothing here claims ICAPS
acceptance.

---

## A. Executive scientific verdict

### Repaired

* **The expected-objective defect.** Phase 1 accepted offset and slope fields on
  expected queries, which let a "lower bound" of 53 stand against a feasible
  value of 3. One objective contract now validates every route, and the
  counterexample is preserved.
* **Historical evidence accounting.** Known optimal values, verified lower
  bounds, replayed upper bounds and matching certificates are now separate
  fields. Across all 348 records:
  * exact stored intervals rose from 188 to 291;
  * 102 attaining policies were recovered;
  * 4 optima are genuinely new.

### Proved, with written proofs and bounded symbolic falsification

1. **Lemma C: completeness of the O1/O2 sweep separator for rational data.** The
   interval characterization itself is classical (BLN), and this is stated
   plainly. The Phase 1 implementation had omitted the antidiagonal family, and
   the five-job witness shows that omission matters.
2. **Theorem W: validity and nesting of the original window hierarchy W0–W3**
   under shared observation capacity.
3. **Theorem P: exact parametric scalar relaxation.**
   * The robust, affine-charge and lexicographic optima along any positive
     heterogeneous deadline ray are attained.
   * They lie in an explicit finite candidate set: the floor, the incidence
     thresholds, the window roots and the *energetic zero crossings*.
   * They are computable in time polynomial in the input size and independent
     of any time horizon.
   * Two smaller candidate sets proposed earlier are **refuted**.
4. **Lemmas X-T, X-M and X-C, and the X0–X6 hierarchy.** These give
   expected-objective bounds from world-subset deadline conflicts and are valid
   for *adaptive* policies (they avoid Stork's 2001 trap).
5. **Lemma D: event-driven dominance (proof sketch)**, which underlies the new
   exact flexible shared-capacity reference.

### Implemented and independently validated

* **The complete separator:** 80/80 against the arrangement reference, plus 300
  fresh random cases.
* **Exact parametric solver S2:** agrees with the independent S4 on 240/240
  comparisons.
* **Global scalar certificates:**
  * 351 verified;
  * 604 mutations rejected;
  * 10 semantic corruptions rejected.
* **Flexible exact reference D:**
  * 280 exact optima on 140 shared-pool models;
  * agrees with SMT Reference A on 140/140;
  * agrees with CP-SAT on 56/56 dedicated models.
* **Parameter-symbolic checks V1–V10:** UNSAT on 20 distinct structures. The
  controls were SAT, and no query returned UNKNOWN.

### Falsified or weak

* The "paid-set removal only" and "incidence thresholds only" candidate sets
  are refuted.
* W3 adds little over W2: 3 roots out of 192.
* Guided realization is *not* a better heuristic. It loses more often than it
  wins on matched budgets.
* **Historical lower bounds:** 0 of 348 improved.
* **PSPLIB overlays:** 1/48 each.

### Unresolved

* There is no polynomial or packaged certificate for exact expected
  optimization: 22 fresh models stalled at X5.
* A cross-world coupling gap remains in the deadline relaxation. Of the 39
  expected gaps on exact models, X5 is exact in 34.

## B. Starting state and protocol

* **Repository state:** HEAD `72e68b8a2bcd…`, branch `icaps_27`, no
  `MERGE_HEAD`, no unmerged paths. The 86 pre-existing status lines are
  captured in `raw/start/` with patches and a source snapshot.
* **Actions not taken:** no commit, push, reset, merge abort, or deletion of
  earlier evidence.
* **Pilots:** r1 and r2 are retained, with their numbers.
* **Separation of development and confirmation:**
  * Development populations B, C and E were frozen first.
  * Held-out populations D, F, G and H were frozen in the preregistration
    *before* their stages ran.
  * Methods are frozen by the sha256 of the 30 research modules. Post-run
    drift: none (`source-identity.json`).
* **Execution:**
  * CPU only, 6 workers, solver threads 1;
  * no GPU, network, paid service or live tool execution;
  * GPUs 0–3 untouched;
  * the PSPLIB archive is the one verified in Phase 1, not downloaded again.

Details: `BENCHMARK_PROTOCOL.md` and `DEVELOPMENT_LOG.md`.

## C. Correctness repairs

### Objective contract

* `capacity_objective.validate` is the single entry point and `evaluate` the
  single evaluator.
* Expected and mean queries reject scalar fields.
* Lifts use the canonical common robust ray.
* Certificates bind the objective identity.
* Regression and audit checks:
  * 7 + 5 corruptions rejected;
  * route consistency in all 5 modes;
  * cross-objective certificate rejection;
  * symbolic V10 UNSAT.

See `OBJECTIVE_CONTRACT_REPAIR.md`.

### Historical reconciliation (`historical-evidence-v2`)

* 295 known values:
  * 251 re-verified by the exact original reference;
  * 36 supported by a matching replayed interval;
  * 8 supported by archive provenance only.
* 291 exact stored intervals and 57 positive-width ones.
* Of the 95 Phase 1 mismatch records:
  * 91 are now exact through recovered attaining policies;
  * 4 remain positive-width (`pub-heldout-010`, `-036`, `-078`, `-156`),
    supported by archive provenance only.
* `pub-heldout-002`:
  * lower = upper = `95182/25`, through `EXACT_REFERENCE_REDERIVATION`;
  * the previous stored upper bound was `19386/5`;
  * classified as a **new certificate of a known optimum**.
* 149 new certificates of known optima and 4 newly established optima.
* Audit B checks all 348 records.

See `HISTORICAL_EVIDENCE_RECONCILIATION.md`.

### Audit improvements

Audits A–H target the classes of defect that earlier phases missed:
* objective routes;
* exactness-flag arithmetic;
* the antidiagonal witness;
* cross-level and cross-objective certificates;
* unsupported contracts.

## D. Complete energetic separation

* **Five-job witness:** capacity 4, overload 1 on `[8, 12)`. Endpoint-only
  search (E3) reports 0.
  * The left end lies on job C's antidiagonal.
  * The task's interval `[15/2, 12)` has excess exactly 0, which is recorded as
    a correction.
* **Lemma C:** a positive maximizer has `a ∈ {e, e+p, q}` or
  `b ∈ {q, e+p, q+p}`, and the other endpoint comes from an exact
  one-dimensional sweep. Cost O(n² log n).
* **Reference:** enumeration of all vertices of a `(9n + 1)`-line arrangement,
  in O(n³).
* **Population B (80 job sets):**

  | Method | Misses |
  |---|---:|
  | E0 workload | 65 |
  | E1 timetable | 66 |
  | E2 Phase 1 selected intervals | 14 |
  | E3 Phase 1 endpoint pairs | 2 |
  | E4 complete | **0** |

* **Prior art:** the interval families are BLN (1999/2001), refined by
  Derrien–Petit (2014). Faster checkers exist (Ouellet–Quimper, Carlier et al.).
  **The separator is not claimed as original.**

See `COMPLETE_ENERGETIC_SEPARATOR.md` and `INTERVAL_COMPLETENESS_PROOF.md`.

## E. Original physical window strengthening

The levels:
* W0: mandatory only;
* W1: forced acquisitions with coarse latest start `max D − p`;
* W2: forced residuals with the transferred `q_wo(D)`;
* W3: W2 plus (a) backbone forcing with strict `x < δ`, (b) backward
  precedence and (c) guard and adoption earliest starts.

Every level is proved valid for every original policy meeting `D`, and the
levels are nested. Symbolic checks V1, V2, V3 and V5 were UNSAT on 24
structures.

Exact root gains:

| Population | W1 > W0 | W2 > W1 | W3 > W2 |
|---|---:|---:|---:|
| C | 11/120 | 6/120 | 0 |
| development | 9/48 | 0 | 0 |
| fresh | 39/192 | 0 | 3 |

**Classification:** valid; strong at the information step (W0 → W1/W2), weak at
W3. W4 (capacity-aware tightening) is not implemented.

See `ORIGINAL_WINDOW_STRENGTHENING.md`.

## F. Exact parametric theory

**Theorem P.** Let `D(t) = a + b t`, with `b > 0` rational and `a` rational or
`+∞`. Let the incidence thresholds be `θ = (ℓ + δ − a_v)/b_v`, with the
incidence active strictly below `θ`. Then:
* **P1:** the root lower-bounds every original policy's scalar;
* **P2:** monotonicity;
* **P3:** the feasible set is `[t_W, ∞)`;
* **P4:** `t_W ∈ {t0} ∪ Θ ∪ Ω ∪ Z`.

**Proof idea.**
1. Inside a threshold region the active set is fixed, and each latest start is
   a concave piecewise-affine function of `t`.
2. On break-free subregions every arrangement vertex moves affinely, so every
   vertex-excess curve is piecewise affine.
3. The root is therefore a region start, a window root, or a zero crossing of
   the maximal curve.
4. Across thresholds the excess only jumps down.

**Algorithm S2:**
1. monotone binary search over region starts;
2. piece following inside the remaining region;
3. strict progress over a finite set.

**Complexity:** polynomial and horizon-independent (`PARAMETRIC_COMPLEXITY.md`).

**Evidence:**
* S2 = S4 on 240 comparisons, 90 of them on heterogeneous, negative or rational
  rays;
* 27 roots lie above the floor;
* the bracket contains the root in 120/120;
* refuted candidate sets: 9 and 4 misses out of 120;
* S2 exceeds Phase 1 S0 in 10 cases and is never below it;
* the demonstration instance `param-063` has root `88/21`, a rational zero
  crossing. Both smaller candidate sets give `40/9`, so they miss it.

## G. Weighted and affine optimization

* **Supported objectives:** robust, affine charge `max(t_W, θ_k) + λ c_k` over
  affordable regions, and lexicographic `(t_W, c(t_W))`. These are exact
  *within the relaxation* (Corollary P-W).
* **Budget frontier:** the region list with least charges.
* **Certificates:** a global coverage list (FLOOR, BUDGET, MONOTONE_EXCLUSION,
  WINDOW_EMPTY, PIECE and infeasibility items) plus a feasibility witness. The
  certificate binds the model, objective and level.
* **Verification:**
  * 120 Population C, 48 development and 183 fresh certificates verified;
  * 80 weighted certificates checked in Audit A;
  * the 9 relaxation-infeasible fresh models (7 budget, 2 physical) are
    reported as such.
* **Scope:** the relaxation optimum is a lower bound on the original optimum. It
  is never presented as the original optimum.

See `CERTIFICATE_SOUNDNESS.md`.

## H. Expected deadline conflicts

* **Lemmas.** X-T: completion vectors are relaxation-feasible. X-M: upward
  closure. X-C: strict cuts `OR_{w∈C} T_w > U_w`.
* **X2:** robust lift.
* **X3:** subset roots `t*_C` along `(t on C, +∞ off C)`. These conflict cores
  are sufficient, not minimal. V8 (LRA and NRA) and V9 (on 44 pairs) were UNSAT.
* **X4:** exact cover over all conflicts, with no double counting.
* **X5:** cut generation on `closure(F)`, with statuses EXACT_ATTAINED,
  EXACT_CLOSURE or STALLED.
* **X6:** least-charge threshold cells.

Fresh held-out results (183 finite):

| Comparison | Count |
|---|---:|
| X2 > X1 | 26 |
| X3 > X2 | 22 |
| X4 > X3 | 19 |
| X5 > X4 | 12 |
| X6 > X5 | 9 |
| X6 > Phase 1 expected bound | **41** (32 sampled, 9 structured) |

* Gap closed: 74 → 87.
* X5 statuses: exact in 161 (149 attained, 12 closure), stalled in 22.
* Flexible exact optima: X6 tight in 101/140, against 90 for X1.
* Historical: 20 above X1, **0** above the reconciled lower bound.

See `EXPECTED_RELAXATION_PROOF.md` and `EXPECTED_DEADLINE_CONFLICTS.md`.

## I. Flexible original physical references

**Reference D:** exhaustive AND-OR event policies.
* Observation launches are decisions.
* One batch is common to the whole compatible support.
* Capacity is checked in *every* world of the support.
* Budgets are charged irreversibly.
* Guards and adoption are honoured.
* Support splits on outcomes and on completion timing (survival and timing
  information).
* Separation is never an input, so no information can leak circularly.

Dispatch: TIMED and LOCAL_COMPLETION_EVENT. INFORMATION_EVENT, public releases
and world-dependent releases are rejected (Audit G).

**Results:**
* 140 shared-pool models (70 sampled, 70 structured, 76 distinct structures),
  all solved optimally for robust and expected objectives;
* every optimal policy was replayed by the independent verifier;
* Reference A was consistent on 140/140: SAT at the optimum, UNSAT at
  `v − 1/1000`;
* 0 limits; the largest search took 0.67 s and 17,364 states;
* the Phase 1 fixed-backbone comparator is unsupported on all 140;
* robust tightness: Phase 1 124 → Phase 2 134;
* development and fresh: 19 + 27 models within `m ≤ 3, N ≤ 7`, all optimal,
  with no violations.

See `FLEXIBLE_ORIGINAL_REFERENCE.md`.

## J. Causal policy reconstruction

* Guidance comes from W3 latest starts, taken at the robust root ray (variant A)
  or at the X5 point (variant C).
* The dispatcher stays causal.
* Matched budgets: 5 baseline candidates against at most 5 guided ones.

| Population | Objective | Guided better | Guided worse |
|---|---|---:|---:|
| fresh | robust | 5 | 14 |
| fresh | expected | 17 | 24 |
| historical | primary | 8 | 24 |

Every historical upper improvement (7) came from guided candidates. One
example is pub-heldout-211, where the gap fell from 901/2 to 59/2.

**Verdict:** a useful second candidate source, not a better heuristic.
Mechanisms B and D are not implemented.

See `CONFLICT_GUIDED_REALIZATION.md`.

## K. Additional mathematical findings

1. **The antidiagonal family is necessary.** This is the five-job witness. It
   also corrects the task's stated interval.
2. **Zero-crossing candidates are necessary.** They are refuted as dispensable
   by 4/120 misses.
3. **The strict incidence inequality is essential to attainment (P3).**
   Boundary cases are in Population C.
4. **Sufficient exactness class.** When the W3 root is attained by a verified
   policy, the original robust optimum equals the root. Together with Phase 1,
   this holds on 134/140 flexible models.
5. **Coupling-gap diagnosis.** Of the 39 expected gaps on exact models, X5 is
   exact in 34 and the robust bound is tight in 34. The loss is cross-world, in
   `F` itself.
6. **Shared observation pools.** On these the Phase 1 dedicated comparator is
   structurally inapplicable (140/140).

## L. Parameter-symbolic verification

* **Solver:** libz3 QF_LRA, with QF_NRA for V8 under symbolic masses.
* **Symbolic quantities:** durations in [1/2, 6], deadlines in [0, 40], starts,
  presence Booleans and witness endpoints.
* **Separation** is derived from the earliest distinguishing completion, never
  given as a free symbol.
* **Population:** 24 structures, 20 of them distinct, with 2–4 worlds and 4–6
  operations.

Results:
* V1, V2, V3, V5 and V6: UNSAT on 24/24;
* V9: UNSAT on 44;
* V4, V8 (6 queries) and V10 (3): UNSAT;
* V7: sampled, 144/144;
* both controls SAT on 24/24;
* 222 solver calls, longest 22.9 s, **0 UNKNOWN**.

This is bounded evidence, not general proof. No counterexample was found.

See `PARAMETER_SYMBOLIC_VERIFICATION.md`.

## M. Literature comparison

| Claim | Prior art | Verdict |
|---|---|---|
| Complete separator | BLN 1999/2001; Derrien–Petit 2014 | **Equivalent** to prior art |
| Theorem P | Carlier et al., RAIRO 2025 (exact energetic bound under a *uniform* shift, fixed task set) | Narrowed to the information-induced case: changing job sets and windows, heterogeneous slopes, budgets |
| Window transfer | CSTN labelled propagation (temporal only) | Extended to cumulative contention that delays observations |
| X3–X6 | Stork 2001 Lemma 6.4.3 is invalid for adaptive policies; conditional nonanticipativity in stochastic programming; CSTN negative cycles | **Nothing equivalent found** (search not exhaustive) |
| Certificates | VeriPB and certified CP (general) | No ER-specific format found |

Several full texts were paywalled and were not circumvented.

See `LITERATURE_MATRIX.md`.

## N. Benchmark methodology

The populations are frozen with digests in the preregistration:

| Letter | Population | Size |
|---|---|---|
| A | regression | 35 rows |
| B | interval | 80 |
| C | parametric | 120 (83 distinct) |
| D | flexible | 140 (76 distinct) |
| E | development | 48 (47 distinct) |
| F | fresh | 192: 144 sampled from 12 families, 48 structured from 8 interaction kinds; 171 distinct |
| G | historical | 348 |
| H | PSPLIB J30 | 48 + 48 overlays |
| I | symbolic | 24 (20 distinct) |
| J | scaling | 30, up to 64 worlds and 82 operations |

Every headline count is split by origin (`tables/T19_witness_split`).

## O. Historical applicability

* The 348 records split into 240 held-out, 60 larger and 48 fresh-archive.
* All are evaluated, with no violations.
* Exact: 291 (216 held-out, 35 larger, 40 fresh-archive).
* **Lower endpoints improved: 0.**
* **Upper endpoints improved: 7**, all from guided realization; none became
  exact.
* Across the 57 open records the relative gap is 0.0023% to 24.1%, median
  2.27%.
* **Larger cohort:** 35/60 exact, unchanged from Phase 1, with no Phase 2
  improvement.
* **New optima:** 4 genuinely new, from exact re-derivation in reconciliation
  rather than from the Phase 2 bounds. 149 new certificates of known optima.

## P. External evaluation

* **Original PSPLIB J30:** carried over from Phase 1.
* **Old dedicated overlay (48):** W3 > Phase 1 on 1, gap reduced on 1, closed
  22 → 22.
* **New shared-resource overlay (48):** the probe shares the first J30 resource,
  so the overlays are non-dedicated. Same pattern: 1 improved, 22 closed.
* Phase 2 reasoning has **little effect** on PSPLIB overlays, and this is
  reported as a negative result.

## Q. Computational evaluation

| Measure (fresh medians unless stated) | Value |
|---|---|
| Phase 1 bounds | 0.022 s |
| W3 exact root | 0.005 s |
| X0–X6 hierarchy | 0.05 s (max 13.7 s) |
| Whole row, including realization and references | 0.22 s (max 25 s) |
| Scaling to 64 worlds: root | ≤ 0.133 s |
| Scaling: hierarchy (subsets capped at 4) | ≤ 0.61 s |
| Reference D, flexible maximum | 0.67 s |
| Symbolic query maximum | 22.9 s |

Certificate verification is included in the row time.

## R. Negative scientific results

1. Historical lower bounds: 0/348.
2. Larger cohort: no improvement.
3. PSPLIB: 1/48 per overlay.
4. W3 over W2: 3/192.
5. Guided realization is not a better heuristic: robust 5 better / 14 worse,
   expected 17 / 24.
6. Smaller parametric candidate sets: refuted.
7. X5 stalled on 22 fresh models.
8. The complete-separator originality claim collapsed into BLN.
9. The parametric originality claim was narrowed by Carlier et al. 2025.
10. 6 robust and 39 expected gaps remain on exact models. 34 of the expected
    gaps are coupling gaps that no X-level can close.
11. Mechanisms B and D are not implemented. W4 is not implemented.

## S. Mathematical and technical audit

* **Audits A–H** all PASS:
  * A: objective;
  * B: historical provenance, 348/348;
  * C: separation, 0 of 300 fresh disagreements;
  * D: parametric, 240 comparisons, 604 mutations, 24 resampled;
  * E: expected bounds, no violation against 140 exact models, 240 model rows
    or 348 historical rows;
  * F: references, 140 + 56;
  * G: unsupported contracts;
  * H: 10/10 corruptions rejected.
* **Tests:**
  * targeted 49 passed (33 Phase 2 + 16 Phase 1);
  * retained `tests/parsec_vl` 642 passed;
  * branch-wide `tests`: 1406 passed plus 451 subtests, offline.
* **Reproduction:** regenerating the tables gives byte-identical CSVs. The
  launcher smoke run passes end to end. Clean extraction is recorded in
  `delivery/CLEAN_EXTRACTION.json`.

## T. Scientific contribution assessment

### §184 strongest conclusions

**A. Strongest mathematical result: Theorem P with P-H and P-W.**
* **Assumptions:** A1–A12 (`ASSUMPTION_LEDGER.md`).
* **Proof:** `PARAMETRIC_INFORMATION_CAPACITY.md` and
  `PARAMETRIC_CANDIDATE_PROOF.md`.
* **Relationship to the normal form:** it turns Phase 1's fixed-query start
  transfer into exact optimization over deadline rays.
* **Closest established result:** Carlier et al. 2025, for a uniform shift.
* **Counterexample outside its scope:** multidimensional (expected)
  optimization is not covered. It needs X5, which is not polynomial and stalls
  on 22 models.

**B. Strongest differentiated result.** What ordinary complete energetic
reasoning cannot establish on its own:
* **Information-forced identities and transferred windows (W1/W2).** These give
  39/192 fresh root gains, where complete ordinary energetic reasoning (E4 on W0)
  gives none.
* **World-subset deadline conflicts (X3–X6).** These give 41/183 expected gains.

**C. Strongest empirical result.**
* **Population:** fresh held-out, 183 finite of 192, with 171 distinct
  structures.
* **Comparison:** X6 against the strongest Phase 1 expected bound (normalized,
  relaxation and combined, including CP floors).
* **Effect:** strict improvement in 41 models, 32 of them independently
  sampled. Gaps closed: 74 → 87.
* **Example:** fresh-independent-02 rises from 36/5 to 46/5, which equals the
  verified upper bound.
* **Overhead:** median 0.05 s.
* **Verification:** no violation against 27 exact references or 183 verified
  upper bounds.
* **Negative controls:** the symbolic controls and Audits G and H.
* **Scope:** generated models only.

**D. Strongest original applicability result.**
* Upper side: 7 better feasible original policies, from guided realization.
* Certificates: 149 new certificates of known optima and 102 recovered policies,
  from reconciliation.
* 4 genuinely new optima, from exact re-derivation.
* **No stronger historical lower bounds.**

**E. Strongest negative result.** The historical and external saturation of the
lower-bound side. Its cause is the relaxation gap that the Phase 2 reasoning
cannot see:
* **expected-objective coupling and nonanticipative synchronization** (34/39
  gaps with X5 exact);
* **intrinsic non-preemptive packing** (6 robust gaps);
* not computational scalability, and not incomplete energetic reasoning (E3
  already equals E4 on whole models).

### §185 classification

| Result | Class |
|---|---|
| Theorem P (with certificates) | **B**: differentiated methodological integration, an exact parametric generalization of established constructive energetic bounds to information-induced job sets and windows |
| X3–X6 world-subset expected conflicts | **B**, leaning to A on originality, but the theory is short and has no human review |
| W-hierarchy | **C**: valid, empirically strong only at W1/W2 |
| Complete separator | **C** (repair of established mathematics) |
| Flexible reference, reconciliation | **C** (validation and evidence quality) |
| Historical, PSPLIB and guided-heuristic hypotheses | **D**: negative |
| Exact expected optimization; coupling gap | **E**: unresolved |

**Overall: B**, with substantial C and D components. It is not A.

### §169 research maturity assessment

These are subjective assessments, not acceptance probabilities.

| Dimension | Change | Reason |
|---|---|---|
| Mathematical correctness | ↑ | 53-vs-3 and antidiagonal defects repaired; audits target the defect classes |
| Mathematical rigor | ↑ | written proofs for W, P and X; symbolic falsification with controls; strict-inequality handling |
| Mathematical depth | ↑ (modest) | zero-crossing candidate analysis and X-conflicts; the separator is not new |
| Overall mathematical contribution | ↑ (modest) | Theorem P and X3–X6 |
| Theoretical contribution | ↑ (modest) | exact parametric relaxation; adaptive-valid expected conflicts |
| Computational complexity contribution | ↑ (small) | horizon-independent polynomial scalar result; expected side unchanged (hard) |
| Differentiated originality | → / ↑ slightly | separator collapsed into BLN; parametrics narrowed; X3–X6 new |
| Algorithmic novelty | ↑ (small) | S2 piece following, coverage certificates, X5 cut generation |
| Algorithmic quality | ↑ | exact rationals throughout; independent references for every claim |
| Practical applicability | → | no historical lower-bound gains; PSPLIB 1/48 |
| Independent validation | ↑↑ | flexible exact reference on shared pools; SMT; CP cross-check; symbolic checks |
| Benchmark diversity | ↑ | 171 distinct fresh structures; shared-pool population; new overlay |
| Computational evaluation | ↑ | full timing; scaling to 64 worlds |
| Certificate robustness | ↑↑ | global coverage certificates; 604 mutations and 10 corruptions rejected |
| Reproducibility | ↑ | launcher, frozen preregistration, byte-identical regeneration, clean extraction |
| Scientific coherence | ↑ | gap diagnosis points to one next question |
| ICAPS short-paper readiness | ↑ | Theorem P plus X-conflicts plus the validation instrument form a coherent short story |
| ICAPS long-paper readiness | → / ↑ slightly | weak external and historical impact remains the main risk |

### §187 trajectory comparison

The first column summarizes `ICAPS2027_FINAL_LONG_PAPER_RESEARCH_REPORT.md`
(original theoretical Phase 3). The second summarizes
`ICAPS2027_CAPACITY_PHASE1_RESEARCH_REPORT.md` plus this phase's corrections to
it.

| Dimension | Original theoretical Phase 3 | Additional Phase 1 | Additional Phase 2 |
|---|---|---|---|
| Principal mathematical result | causal normalization, least purchases, compact scalar frontiers | original start transfer under shared capacity + compulsory overlap | exact parametric scalar relaxation (Theorem P) + world-subset expected conflicts |
| Exact scheduling scope | capacity-free normal form; narrow dedicated argument | dedicated-backbone restricted list theorem | unchanged for the original problem; exactness only where a bound is attained (134/140 flexible robust) |
| Finite-capacity guarantee | boundary (none general) | valid lower bounds under shared capacity | valid lower bounds plus exact relaxation optima with certificates |
| Information-induced resource reasoning | none | forced windows at a fixed query | W0–W3 hierarchy, exact over rays |
| Complete energetic separation | none | endpoint pairs only (incomplete, five-job witness) | complete (BLN-equivalent), referenced and certified |
| Parametric optimization | capacity-free thresholds (polynomial) | half-open paid-set regions (S0), incomplete | exact, heterogeneous, weighted, lexicographic |
| Expected-objective capacity reasoning | loose closure; binding hardness | conservative lift (53-vs-3 defect) | repaired lift + X3–X6 conflicts; X5 exact on 161/183 |
| Optional-information complexity | chance-deadline strongly NP-complete | strong NP-completeness, two-stage unit (Test Cover) | unchanged |
| Independent physical reference scope | 96 base graphs, 170 exact (capacity-free) | CP-SAT, dedicated backbone: 120 tiny + 111 held-out | flexible shared pools: 280 exact (D) + 280 SMT queries (A) |
| Original exact-value coverage | 106 certified original policies | 283 "known optimum" labels (conflated) | 295 known values with separated provenance (251 re-verified) |
| Matching original policy coverage | 85 direct + 21 repaired | 188 matching intervals | 291 matching intervals; 102 recovered policies |
| Previously unresolved optima | unavailable | 3 reported (larger cohort) | 4 newly established (reconciliation) |
| External benchmark applicability | none | J30 originals (46 exact); overlay median gap 5 | overlays 1/48 improved; new shared overlay 1/48 |
| Certificate reliability | two public weaknesses fixed | expected-offset defect (found in Phase 2) | contract-bound global certificates; 0 false certificates observed |
| Computational scalability | 2,048 worlds, 64 jobs (capacity-free) | 64 worlds, 82 identities | 64 worlds, 82 operations; root ≤ 0.133 s |
| Strongest negative result | finite capacity and hidden legality outside scope | information component helps 4 historical rows, none larger | 0/348 historical lower gains; coupling gap |
| Remaining mathematical limitation | finite capacity | general finite-capacity exactness | cross-world coupling in the expected relaxation; packing gaps |
| Differentiated originality | B pending (theorem-level vs CSTN and stochastic) | plausibly differentiated start transfer | separator = BLN; parametrics narrowed; X3–X6 differentiated (not exhaustive) |

## U. Phase 3 handoff

**Principal objective.** Close the **cross-world coupling gap** of the expected
deadline relaxation.

**Candidate theorem.** Pairwise shared-prefix feasibility
`F₂(w, v)` on `[0, δ(w, v))` is valid and upward closed. The X machinery
therefore carries over and strengthens the bound.

**Why.** On exact models, X5 is already exact in 34 of 39 expected gaps, so
better computation cannot help. Only a stronger relaxation can.

**Acceptance.** Zero violations, and at least 1/3 of the 34 gaps closed,
including on sampled models.

**Stop.** If that fails, or historical and external instances do not move, stop
major mathematical development.

Full template: `docs/icaps2027/capacity_phase2/PHASE3_HANDOFF.md`.

---

## §168 structured completion summary

```text
OVERALL ADDITIONAL PHASE 2 STATUS: COMPLETE; correctness gate PASSED (Audits A-H); classification B overall

EXISTING EXPECTED-OBJECTIVE DEFECT: REPRODUCED (53 vs 3) AND REPAIRED; counterexample preserved
HISTORICAL EVIDENCE ACCOUNTING: SEPARATED (known value / lower / policy upper / matching certificate)
HISTORICAL RECONCILIATION: 348/348 reconciled and audited; 95 mismatches -> 91 exact, 4 provenance-limited

FIVE-JOB MISSED INTERVAL WITNESS: REPRODUCED (overload 1 on [8,12); task's [15/2,12) has excess 0)
COMPLETE FIXED-QUERY SEPARATOR: PROVED complete (Lemma C; BLN-equivalent, not original); 80/80
INDEPENDENT SEPARATOR REFERENCE: arrangement enumeration; 80 + 300 fresh, 0 disagreements

FULL ORIGINAL WINDOW TRANSFER: PROVED valid (W0-W3, nested); V1/V2/V3/V5 UNSAT
WINDOW STRENGTHENING: W1>W0 39/192 fresh; W2>W1 6/120 (C); W3>W2 3/192 (weak)
INFORMATION-SPECIFIC ENERGETIC ADVANTAGE: yes (W0->W1/W2), absent in ordinary complete ER

COMMON-SLOPE PARAMETRIC THEOREM: PROVED (Theorem P)
HETEROGENEOUS AFFINE THEOREM: PROVED (P-H); 90/120 heterogeneous/negative/rational rays tested
EXACT PARAMETRIC REFERENCE: S4 full scan; S2 = S4 240/240
SCALAR RELAXATION CERTIFICATE: global coverage certificate; 351 verified; 604 mutations + 10 corruptions rejected
WEIGHTED SCALAR RELAXATION: PROVED exact within relaxation (P-W); 80 weighted certificates
LEXICOGRAPHIC RELAXATION: PROVED (t_W, c(t_W))

EXPECTED CONFLICT CORES: sufficient (not minimal) subset cores; V9 UNSAT on 44
SUBSET-SPECIFIC EXPECTED BOUNDS: X3 > X2 in 22/183 fresh
MULTIPLE-CONFLICT EXPECTED BOUNDS: X4 exact cover; X4 > X3 in 19/183
DIRECT EXPECTED RELAXATION: X5 cut generation; exact 161/183, stalled 22; not shown polynomial

FLEXIBLE SHARED-CAPACITY REFERENCE: Reference D exact on 140/140 (robust + expected); SMT A consistent 140/140
CONFLICT-GUIDED REALIZATION: implemented (A, C, E); not a better heuristic; 7 historical upper improvements
PARAMETER-SYMBOLIC VERIFICATION: V1-V10 UNSAT on 20 distinct structures; controls SAT; 0 UNKNOWN

FRESH DISTINCT STRUCTURAL MODELS: 171 of 192 (144 sampled, 48 structured)
EXACT SEPARATOR COMPARISONS: 380 (80 population + 300 fresh)
EXACT PARAMETRIC COMPARISONS: 240 (+144 sampled V7)
EXACT ORIGINAL PHYSICAL COMPARISONS: 372 optima (280 flexible + 38 development + 54 fresh); 56 CP cross-checks
REFERENCE LIMITS: 0 among attempted; 194 development/fresh models outside reference scope (not attempted)

STRICT IMPROVEMENTS OVER ORDINARY COMPLETE ENERGY: 39/192 fresh roots (W1/W2 over W0)
STRICT IMPROVEMENTS OVER COARSE FORCED WINDOWS: 6/120 (C); 0 development; 0 fresh (W2 over W1)
STRICT IMPROVEMENTS OVER ADDITIONAL PHASE 1: robust 8/192 fresh, 12/140 flexible; expected 41/183 fresh, 24/140 flexible
STRICT IMPROVEMENTS OVER STRONGEST HISTORICAL EVIDENCE: 7 (upper only); lower 0

ARCHIVED INSTANCES VERIFIED: 348
KNOWN EXACT ORIGINAL VALUES: 295 (251 re-verified, 36 matching interval, 8 archive-only)
MATCHING STORED ORIGINAL POLICY INTERVALS: 291
POSITIVE-WIDTH STORED POLICY INTERVALS: 57
RECOVERED OPTIMUM-ATTAINING POLICIES: 102
NEW CERTIFICATES OF KNOWN OPTIMA: 149
GENUINELY NEWLY RESOLVED OPTIMA: 4
LARGER HISTORICAL INTERVAL IMPROVEMENTS: 0 (35/60 exact, unchanged)

OLD PSPLIB OVERLAY RESULTS: 1/48 improved, 22 closed (unchanged)
NEW SHARED-RESOURCE OVERLAY RESULTS: 1/48 improved, 22 closed
EXTERNAL ORIGINAL BENCHMARK STATUS: J30 originals as in Phase 1; no new external original benchmark

KNOWN-OPTIMUM VIOLATIONS: 0
FALSE LOWER-BOUND CERTIFICATES: 0 observed
FALSE ORIGINAL POLICY CERTIFICATES: 0 observed
FALSE ENERGETIC CERTIFICATES: 0 observed
FALSE SCALAR OPTIMALITY CERTIFICATES: 0 observed

NEGATIVE SCIENTIFIC RESULTS: historical lower 0/348; larger 0; PSPLIB 1/48; W3 weak; guided heuristic refuted; smaller candidate sets refuted; X5 stalls 22; coupling gap 34/39
UNSUPPORTED THEOREMS: none claimed; conjectures C-W4, C-X5 listed as conjectures
ORIGINALITY STATUS: separator = BLN (prior art); Theorem P narrowed by Carlier et al. 2025; X3-X6 no equivalent found (not exhaustive)
HUMAN MATHEMATICAL REVIEW STATUS: NOT PERFORMED

TARGETED TESTS: 49 passed
RETAINED TESTS: 642 passed (tests/parsec_vl)
BRANCH VERIFICATION: 1406 passed + 451 subtests (tests/, offline); compile and shell syntax checks pass
INDEPENDENT AUDIT: A-H PASS
CLEAN REPRODUCTION: see delivery/CLEAN_EXTRACTION.json; smoke launcher PASS; table regeneration byte-identical

STRONGEST NEW SCIENTIFIC CONTRIBUTION: exact horizon-independent parametric relaxation with global certificates (Theorem P) + adaptive-valid world-subset expected conflicts (X3-X6)
LARGEST REMAINING SCIENTIFIC WEAKNESS: negligible historical/external lower-bound impact; cross-world coupling gap
RECOMMENDED ADDITIONAL PHASE 3 OBJECTIVE: pairwise shared-prefix coupling cuts for the expected deadline relaxation, with a hard stop criterion
```

## §170 Reproduction commands

All 30 commands, with their expected outputs, are in
`docs/icaps2027/capacity_phase2/REPRODUCIBILITY.md`. Setup:

```bash
export PYTHONPATH=/tmp/parsec-budgeted-ortools:$PWD OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
P=".venv/bin/python scripts/parsec.py research capacity phase2"
OUT=outputs/parsec_vl/icaps2027-capacity/additional-phase2-reproduction
R3=outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r3; EX=$R3/examples
```

| # | Command |
|---|---|
| 1 | `cat $R3/starting-state.json; git rev-parse HEAD; test -e .git/MERGE_HEAD && echo MERGE \|\| echo "no MERGE_HEAD"` |
| 2 | `$P stage regression --out $OUT` |
| 3 | `$P reconcile --out $OUT --workers 6` |
| 4 | `.venv/bin/python -c "from openvlharness.parsec_vl.research.capacity_energy import FIVE_JOB as J, FIVE_JOB_CAPACITY as C, separate, endpoint_pairs; print(separate(J,C), endpoint_pairs(J,C,15)['maximum'])"` |
| 5 | `$P stage interval --out $OUT` |
| 6 | `.venv/bin/python -c "from openvlharness.parsec_vl.research.capacity_energy import FIVE_JOB as J, FIVE_JOB_CAPACITY as C, reference_maximum; print(reference_maximum(J,C))"` |
| 7 | `for L in W0 W1 W2 W3; do $P energy --instance $EX/param-063.json --deadlines=13/3,15,14/3,2,3,7 --level $L \| head -3; done` |
| 8 | `$P certify --instance $EX/flex-001.json --objective robust` |
| 9 | `$P certify --instance $EX/param-063.json --objective robust --offset=-5/3,5,-4/3,-6,-5,5 --slope=3/2,5/2,3/2,2,2,1/2 --certificate /tmp/c.json` |
| 10 | `$P stage parametric --out $OUT` |
| 11 | `$P check-certificate --instance $EX/param-063.json --certificate /tmp/c.json --objective robust --offset=-5/3,5,-4/3,-6,-5,5 --slope=3/2,5/2,3/2,2,2,1/2` |
| 12 | `$P bounds --instance $EX/fresh-independent-02.json --objective expected` |
| 13 | `$P stage development --out $OUT` |
| 14 | `$P stage flexible --out $OUT; $P reference --instance $EX/flex-001.json --objective robust` |
| 15 | `$P realize --instance $EX/fresh-independent-02.json --objective expected` |
| 16 | `$P stage symbolic --out $OUT` |
| 17 | `$P stage fresh --out $OUT` |
| 18 | `$P stage historical --out $OUT` |
| 19 | Command 18's larger-cohort rows; the filter one-liner is in REPRODUCIBILITY.md |
| 20 | `$P stage psplib --out $OUT` (rows with `overlay == phase1_overlay`) |
| 21 | Same stage (rows with `overlay == shared_overlay`) |
| 22 | `$P stage scaling --out $OUT` |
| 23 | `$P figures --out $OUT` |
| 24 | `$P tables --out $OUT` |
| 25 | `$P audit --out $OUT` |
| 26 | `.venv/bin/python -m pytest -q tests/parsec_vl/test_capacity_phase2.py tests/parsec_vl/test_capacity_phase1.py` |
| 27 | `.venv/bin/python -m pytest -q tests/parsec_vl` |
| 28 | `.venv/bin/python -m pytest -q tests` |
| 29 | `.venv/bin/python scripts/package_icaps_capacity_phase2.py --out $R3 --verify` |
| 30 | `$P demo --out $R3` |

`bash scripts/run_icaps_capacity_phase2.sh full` runs everything (freeze,
stages, audit, exhibits) into `$OUT`.

## §171 Advisor demonstration

`$P demo --out $R3` writes `$R3/demo/advisor_demo.md`; a copy is in
`delivery/`. The steps:

1. **The theory:** observe early, commit late.
2. **Shared-pool witness:**
   * capacity-free normal form 2;
   * clairvoyant capacity floor 2;
   * information-capacity bound 4;
   * W3 root 4;
   * Reference D optimum 4.
3. **The five-job jobs:** the endpoint method reports 0.
4. **The complete separator** finds overload 1 on `[8, 12)`. The reference
   agrees, and the certificate is accepted.
5. **param-063 roots by level:** W0 4, W1 4, W2 88/21, W3 88/21.
6. **The crossing:** root 88/21. Its coverage is FLOOR, BUDGET and PIECE.
7. **The certificate:** `GLOBAL_SCALAR_ROOT_VERIFIED`. It is rejected at W0.
8. **Expected conflict:** fresh-independent-02.
   * X1 36/5, X2 22/3, X3 38/5 with core {2}, X4 = X5 = X6 = 46/5.
   * 46/5 equals the verified upper bound.
9. **Verified policy:** the shared witness replays at 4, equal to Reference D.
10. **Historical improvement:** pub-heldout-211's upper bound falls from 9413
    to 8992, and its gap from 901/2 to 59/2. Upper side only.
11. **Negative boundaries:**
    * on param-063, both smaller candidate sets give 40/9 instead of 88/21;
    * historical lower-bound improvements: 0/348.
12. **Certified interval:** the shared witness has interval [4, 4], which is
    exact.
