# Additional Phase 2 theory dossier

This file states every Phase 2 result with its status and points to the
detailed proof. Statuses:
* **PROVED**: a written proof is here or in a linked file;
* **ESTABLISHED**: known in the literature and applied here;
* **BOUNDED**: verified only on finite or bounded instances;
* **CONJECTURE**;
* **REFUTED**.

No result has had human mathematical review. Every proof below was written and
checked by the research agent only.

## 0. Model and inherited facts (Phases 1–3, retained)

**The model:**
* an explicit finite world support `W`, with masses `p_w > 0`;
* operations with positive rational durations that may depend on the world;
* a mandatory backbone of observations, plus residual work;
* renewable cumulative resources with constant capacities and non-negative
  demands;
* irreversible per-world budgets with non-negative costs;
* guards and adoption;
* TIMED dispatch, or LOCAL_COMPLETION_EVENT where stated;
* regular objectives: robust (max), affine charge, lexicographic, expected and
  mean.

**Inherited facts:**
* **S, earliest separation:** `δ^π ≥ δ`. Status: PROVED in Phase 1.
* **N, nonanticipativity:** Status: model axiom.
* **F, forced acquisition and start transfer** through the greatest deadline
  table `q_wo(D)`, defined with a strict `<`. Status: PROVED in Phase 1, under
  shared capacity.

Statements and the notation are in `ORIGINAL_WINDOW_STRENGTHENING.md`.

## 1. Objective contract (Gate A). Status: PROVED (by construction) and TESTED

**Contract C1.** Every route evaluates a validated query with the single
evaluator, and expected or mean queries carry no scalar parameters. The defect
and its repair are in `OBJECTIVE_CONTRACT_REPAIR.md`.

## 2. Complete fixed-query energetic separation (Gate B)

* **Lemma 0, validity of ω.** Status: ESTABLISHED (BLN), with the proof
  repeated.
* **Lemma R, the arrangement reference is exact.** The supremum of the excess
  over `a ≤ b` is attained at a vertex of the arrangement of `9n + 1` lines.
  Status: PROVED.
* **Lemma C, completeness of the O1/O2 sweep.** A positive maximizer exists with
  `a ∈ O1 = {e, e+p, q}` or `b ∈ O2 = {q, e+p, q+p}`. The other endpoint is
  found by an exact one-dimensional sweep, with rational data and no
  integrality. Status: PROVED. The interval families themselves are
  ESTABLISHED: BLN, Derrien–Petit.

Proofs: `INTERVAL_COMPLETENESS_PROOF.md`. Comparison of E0–E6:
`COMPLETE_ENERGETIC_SEPARATOR.md`.

## 3. Original window hierarchy W0–W3 (Gate C). Status: PROVED; BOUNDED symbolic checks V1–V3 and V5

* **W0** uses mandatory windows.
* **W1** uses coarse forced windows, with latest start `max D − p`.
* **W2** uses transferred windows `q_wo(D)`.
* **W3** adds:
  * (a) backbone forcing, with a strict `x < δ`;
  * (b) backward precedence;
  * (c) guard and adoption earliest starts.

**Theorem W (validity and nesting).** Every level's windows contain the start of
every listed job in every original policy that meets `D`. Moreover,
`R_W3 ⇒ R_W2 ⇒ R_W1 ⇒ R_W0`.

W4, capacity-aware time-bound adjustment, is **not implemented**.

Proof: `ORIGINAL_WINDOW_STRENGTHENING.md`.

## 4. Exact parametric scalar relaxation (Gate D)

**Theorem P.** Let `D(t) = a + b t` with positive rational slopes, rational
offsets, and `+∞` allowed. Fix a level `W`. Then:

* **P1 (validity):** `t_π := max_w (T_w − a_w)/b_w ≥ t_W`, and `J(π) ≥ J*` for
  robust, affine-charge and lexicographic objectives. Status: PROVED.
* **P2 (monotonicity):** Status: PROVED. Also BOUNDED by symbolic check V6.
* **P3 (attainment):** `{t : R_W(t)} = [t_W, ∞)` or `∅`. The strict incidence
  inequality is essential. Status: PROVED.
* **P4 (finite candidates):**
  `t_W ∈ {t_0} ∪ Θ ∪ Ω ∪ Z`. These are the floor, the incidence thresholds, the
  window roots, and the zero crossings of the vertex-excess curves on
  break-free subregions. Status: PROVED. Sampled check V7: 144/144.

**Corollary P-H (heterogeneous slopes).** P1–P4 hold unchanged for any positive
slope vector. Status: PROVED; the proofs never use equal slopes.

**Corollary P-W (weighted and lexicographic).** The scalar relaxation optimum is
`min_k max(t_W, θ_k) + λ c_k` over the affordable regions from `t_W` onward, or
`(t_W, c(t_W))` for lexicographic objectives. Status: PROVED.

**Proposition P-C (complexity).** `t_W` and these optima are computable in time
polynomial in `m`, `N`, `R` and the input bit length, independently of any
time horizon. Status: PROVED. Details: `PARAMETRIC_COMPLEXITY.md`.

**Refuted candidate sets (counterexamples in Population C):**
* "paid-set removal dates only" misses the root in 9/120 cases;
* "incidence thresholds only" misses it in 4/120.
Status: REFUTED.

Proofs: `PARAMETRIC_INFORMATION_CAPACITY.md` and `PARAMETRIC_CANDIDATE_PROOF.md`.

**Global scalar certificate soundness.** Status: PROVED. See
`CERTIFICATE_SOUNDNESS.md`.

## 5. Expected-objective hierarchy X0–X6 (Gate E)

* **Lemma X-T:** every completion vector is relaxation-feasible. Status: PROVED.
* **Lemma X-M:** upward closure. Status: PROVED. Also BOUNDED by V6.
* **Corollary X-C:** strict deadline-conflict cuts. Status: PROVED.
* **X2** robust lift: valid under the repaired contract. Status: PROVED.
* **X3** subset lift and core reduction: Status: PROVED. Also BOUNDED by V8
  (both LRA and NRA) and V9.
* **X4** exact multi-conflict cover, without double counting: Status: PROVED.
* **X5** direct deadline relaxation by cut generation:
  * validity of every iterate: Status: PROVED;
  * exactness: per instance only, by status (`EXACT_ATTAINED`,
    `EXACT_CLOSURE` or `STALLED`).
* **X6** threshold-cell charge bound: Status: PROVED.
* Polynomial solvability of X5 or X6: **not claimed**. The earlier phases
  showed binding expected objectives are hard.

These bounds avoid Stork's (2001) adaptive-policy trap, because no ordering of
scenarios is assumed.

Proofs: `EXPECTED_RELAXATION_PROOF.md`. Conflicts: `EXPECTED_DEADLINE_CONFLICTS.md`.

## 6. Flexible original references (Gate F)

**Lemma D, event-driven dominance.** For TIMED dispatch and regular objectives,
some optimal policy launches only at time 0, at releases, and at the completion
epochs of its compatible support. Status: PROVED, as a sketch with an explicit
potential argument.

**Reference D** is an exhaustive AND-OR search over such policies. Status:
exact by Lemma D. It is cross-validated against CP-SAT on 56/56 dedicated models
and against SMT Reference A on 140/140.

Details: `FLEXIBLE_ORIGINAL_REFERENCE.md`.

## 7. Additional mathematical findings

1. **The BLN antidiagonal is necessary.** On the five-job witness the overload
   is on `[8, 12)`. The interval `[15/2, 12)` stated in the task has excess
   exactly 0. Status: computed and verified.
2. **A W3 improvement over W2 is rare.** It occurred in 3/192 fresh models and
   in none of the others. Valid, but of low practical value. Status: empirical.
3. **Information windows matter more than the separator.** W1 > W0 in 39/192
   fresh models. Replacing the complete separator by E2 weakens 4/192 roots,
   and by E3 none. Status: empirical.
4. **Historical lower bounds are saturated.** Across 348 records, no Phase 2
   lower bound exceeds the reconciled lower bound. Status: empirical negative.
5. **Shared observation pools defeat fixed-backbone comparators.** All 140
   models in Population D are unsupported by the Phase 1 comparator. Status:
   structural.

## 8. Conjectures (not claimed)

* **C-W4.** Capacity-aware adjustment of transferred windows (edge-finding on
  W3) strictly dominates W3 on structured families. Status: untested.
* **C-X5.** X5 is exact (`EXACT_*`) whenever every subset root is attained at a
  threshold. Status: CONJECTURE. The 22 stalled fresh models have not been
  analyzed against it.
* **C-Exact.** If the W3 root's greatest table replays feasibly, the original
  robust optimum equals `t_W3`. This is a sufficient condition; it was observed
  in 134/140 flexible models when combined with the Phase 1 bounds. Status: the
  sufficient direction is PROVED (it is an attained lower bound); the
  characterization of when it holds is open.
