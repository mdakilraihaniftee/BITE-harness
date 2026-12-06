# PARSEC-VL Additional Phase 3: Capacity-Conditioned Information Separation, Irreversible Acquisition Coupling and Joint Deadline–Charge Bounds

**Principal run:** `outputs/parsec_vl/icaps2027-capacity/additional-phase3-20261205-r2`, preregistration sha256
`f5cd883c770615e4a7ec1288c8815efba08d96d3ea24cd667c86aa9cd60faa13`.
The pilot run `additional-phase3-20261205-r1` is superseded by correction C-10 and retained unchanged.

**Detail files:** `docs/icaps2027/capacity_phase3/` (proofs, ledgers, protocol, answers, handoff).

**Machine-readable records:** `NUMBERS_FREEZE.json` (every number below), `CLAIMS.json`, `theorem-register.json`,
`REQUIREMENTS_ACCEPTANCE.json`.

**Review status.** No result in this report has had independent human mathematical review. "Proved" means a
complete written proof exists in the cited file. No ICAPS acceptance or human approval is claimed.

---

## A. Executive scientific verdict

**Completed.**

- All 22 P0 tasks (Section 153), all P1 tasks except a dedicated "stronger fixed-deadline optimization" beyond the
  exact reference, and P2 item 37 (finite convergence).
- 17 stages ran in a frozen, preregistered pipeline. The four supporting stages (historical, PSPLIB, symbolic,
  scaling) completed under an external per-task wall budget (PD-1), because of a termination defect found during the
  run (C-11).
- An independent audit, figures and tables, a claim manifest, delivery archives and the regression suite.

**Repaired** (ten defect records C-1…C-10, PHASE2_CORRECTNESS_REPAIRS.md):

- C-1: the false scalar certificate (13/3 accepted for `param-063`; true root 88/21);
- C-2: incomplete certificate binding;
- C-3: Reference D's strict local-event scope;
- C-4: weighted-affine and lexicographic per-subtree optimization;
- C-5: X5 exact-closure labels;
- C-6: the X5 infinity inference;
- C-7: X6 exactness labels;
- C-8: historical false-exactness acceptance;
- C-9: unchecked exclusion reasons;
- C-10: a stale inner status in X6 cells, a **new latent defect found in this phase**.

No previously published Phase 2 value was shown to be invalid.

**Found during the final run and not repaired in Phase 3** (PHASE3_DEFECTS_AND_DEVIATIONS.md):

- C-11: the exact group reference behind X10 checks its time budget only between search nodes, while one node
  enumerates every subset of the eligible operations. It is a termination defect: it cannot produce an invalid bound.
  Repairing it would change the frozen source identity, so it is deferred to Phase 4 (P0-1b). In r2 it left 6 of the 57 historical interval models (pub-larger-006, -017, -019, -028, -041, -052; 3–4 worlds, 28–30 operations) unevaluated under the 1,800 s per-task budget.
- C-12: a reporting type error in the PSPLIB job lost the rows of 2 of 48 tasks after their bounds were computed.
  A supplementary run of the unchanged job with typed inputs shows no gain and no violation on those rows.

**Established mathematically** (written proofs; THEOREM_REGISTER.md):

- T3.2 capacity-conditioned separation;
- T3.4 resource-induced acquisition forcing;
- T3.5/T3.6 sound and finitely convergent iterated propagation;
- T3.7 certified parametric deadline–acquisition implications and deadline–charge conflicts;
- T3.8 validity of the Phase 3 expected master;
- T3.10/T3.11 the analytical three-operation witness and its λ-transition.

T3.1 (resource orders) and T3.9 (scenario groups) are established techniques, restated and **not claimed**.

**Implemented:**

- the conditioned engine (levels A–E) with proof cones;
- an independent certificate checker;
- an exact rational expected master with a cut loop;
- scenario-group packing (X10) and pair coupling (B4) comparators;
- an independent joint original reference with fixed-deadline charge, slack, forbid/require and frontier modes;
- symbolic checks V11–V20.

**Independently validated:**

- 0 violations against exact original optima on every evaluated model (318 confirmatory, 217 other distinct);
- 479/479 confirmatory engine cuts confirmed semantically by the exact reference, 0 INVALID;
- 88/88 certificate corruptions detected;
- the W01 analytics reproduced exactly;
- symbolic: 201 theorem-property queries UNSAT, 0 SAT, 0 unknown over 24 witness structures and the m = 3, 4 group arithmetic; 48 of 52 controls SAT (48 of 49 non-vacuous).

**Main empirical finding** (preregistered confirmatory populations, 318 fresh models, 106 with a positive X6 gap):

| bound | closed | closed or material | share |
|---|---:|---:|---:|
| X11 = max(X6, X9, X10) | 74 | 88 | 83% (44/53) |
| X9 = LE, relaxation-only (no reference calls) | 50 | 68 | 64% |
| X7, forcing implications only | 24 | 29 | 27% |

Retrospectively, 21 of the 29 substantive Phase 2 gaps are closed or material. The new mechanism alone closes
12 of them, but all 12 come from one topology family.

**Falsified or weak:**

- ordinary resource reasoning (LB) never raises the master above X6 (0/318);
- conditioned separation without forcing (LC) never helps;
- max–min closure never changes a value;
- LE is not complete (O3.1 refuted);
- packing gaps remain (flex-034, -070, -106);
- generic groups beat LE on 30 of 165 three- and four-world models;
- historical (1 of 51 evaluated intervals raised by 45/7, about 1% of its width; 6 not evaluated, C-11) and PSPLIB (0 of 96 overlays above the retained Phase 2 lower bound; the verified conflict loop lifts the robust root on 22 of 96) show no material gain.

**Unresolved:**

- human review;
- full-text prior-art checks of dynamic controllability with cumulative resources;
- the A7 guard (an unenforced assumption with 0 violating models);
- the C-11 time-limit and C-12 typing repairs (no bound affected);
- general closedness of the multidimensional deadline relaxation.

**Stop decision: `STOP_NEW_METHODS_REPAIR_AND_VERIFY_ONLY`.** This was the final broad methodological
investigation. Phase 4 should repair (A7, C-11, C-12), verify and consolidate (Section Y).

## B. Starting state and retained evidence

| item | value |
|---|---|
| repository | branch `icaps_27`, HEAD `72e68b8a2bcd065c023f0e2befd8354d40cff2ad`; working tree with prior uncommitted research work, left untouched (`starting-state.json`). No commit, push, reset or deletion was performed |
| retained runs | Phase 2 `additional-phase2-20261205-r3` (preregistration `5854b604…`, delivery `sha256sum -c` OK); Additional Phase 1 `additional-phase1-20261205-r4`; closeout and publication archives. All read-only |
| frozen sources | 20 research modules hashed in `preregistration.json → source_identity`; post-run drift: none (20/20 hashes identical after the run, including under PD-1) |
| diagnostic archive | supplied Phase 2 independent diagnostics available; retained in `diagnostics_phase2/` with SHA256SUMS; every finding reproduced (DIAGNOSTICS.md) |
| dependencies | Python 3.11.2; system libz3 via ctypes; OR-Tools on `/tmp/parsec-budgeted-ortools` (inherited comparators only) |
| baseline mathematics | normal form, greatest deadline table, least acquisitions, start transfer, complete energetic separation (BLN-equivalent), Theorem P, X1–X6 hierarchy |
| resources | 64-core CPU host; 6 workers; 1 solver thread; no GPU (GPU 0 not used; GPU 1 belongs to another user and was not touched), network, paid service or model execution |

## C. Mandatory correctness repairs

The full table, with mathematical reasons, regressions and effects, is in PHASE2_CORRECTNESS_REPAIRS.md.

**Reproduction.** Every defect was reproduced against the frozen Phase 2 code before any change
(`counterexamples/phase2_frozen_reproduction.json`).

**Results:**

| defect | original behaviour | repair | r2 evidence | effect on earlier claims |
|---|---|---|---|---|
| C-1 scalar exclusion | v1 accepted 13/3 for `param-063` | sufficient argument per coverage item; full-scan fallback | 120/120 genuine verify (17 fallback); 604/604 mutations rejected; forged 13/3 rejected | none on values (the 88/21 root was always right) |
| C-2 binding | partial binding | v2 binds every model field and the query; scalar refuses expected/mean | 120 expected queries rejected | none |
| C-3 local-event reference | optional dispatch identities omitted (12 vs 11) | enumerate every legal identity | 0 of 140 retained values changed (35 local-event rows) | none observed |
| C-4 affine/lex | per-subtree minimization (34/3 vs 32/3; (10, 4/3) vs (10, 2/3)) | refused; exact via frontier in the joint reference | 140 rows `UNSUPPORTED` for affine in Reference D | no affine/lex headline existed |
| C-5 X5 labels | EXACT_CLOSURE after an ε-nudge | ray root; four statuses | 170 EXACT_ATTAINED / 9 brackets / 4 COVER_LIMIT (was 149/12/22) | 16 X6 values up |
| C-6 infinity | `+∞` after a finite test | explicit infinite test | fired 0/183 | potential only |
| C-7 X6 labels | EXACT_CELLS despite stalled inners | CELLS_ENUMERATED + `X6_exact` | 95/183 exact | labels only |
| C-8 historical | forged `L = U = 47856/11 > O = 4065` accepted | L from recorded sources; `L ≤ O ≤ U` | 348/348 genuine verify; forged rejected | none |
| C-9 reasons | false exclusion reason accepted | reason re-checked | corruption detected | none |
| C-10 stale X6 cell (new) | inner budget exhaustion reused the previous cell's status; crash when none | INNER_BUDGET fallback | 2 inner-budget cells, 0 stale skips | no retained X6 known affected; r1 superseded |
| C-11 X10 time limit (new, **not repaired**) | `batches` enumerates 2^n subsets inside one search node; the 10 s group budget is not checked there | deferred to Phase 4 P0-1b (frozen identity); PD-1 external 1,800 s per-task budget in r2 | r2 historical stage stalled 31 min at 38/57; 6/57 historical tasks budget-limited (pub-larger-006, -017, -019, -028, -041, -052); 1/18 scaling task limited (scale3-deep-64-32-2-2); 0 in symbolic and PSPLIB | termination only; no value affected; X10 may differ across machines near its budget |
| C-12 PSPLIB reporting (new, **not repaired**) | Fraction compared with a JSON string after the bounds were computed; 2 of 48 tasks ERROR | supplementary recomputation with typed inputs (`audits/psplib_supplement.json`); repair with P0-1b | 4 overlay rows: Phase 3 = root = Phase 2; no violation | none on values |

**Historical counts.** All counts were reconstructed from record identities (`audits/historical_counts.json`) and
match the independent planner.

- Matching intervals: 291 (Phase 1: 188; +103; 0 lost).
- New-certificate flags: 149 = 47 already matching + 102 newly matching.
- Established exact values: 299 (295 + 4).
- Genuinely new versus Additional Phase 1: 1 (closeout-fresh-027).
- Archive-only: 8. No established value: 49. Positive-width intervals: 57.
- Lower endpoints raised by the exact reference: 6.

**Remaining limitations:**

- the X5 brackets and cover limits (13 of 183);
- 3 X6 values are lower than in Phase 2 because the repaired procedure stops at COVER_LIMIT. The Phase 2 values stay
  below the verified upper bounds, so there is no invalidity evidence.

## D. Corrected gap diagnosis

The full analysis is in GAP_DIAGNOSIS.md.

**Expected gaps.** 39 positive Phase 2 expected gaps were investigated.

- **Numerical residuals:** 10, all removed by the C-5 ray root (NO_OLD_GAP).
- **Substantive:** 29. Causes at the relaxed X5 point, from three exact tools (original feasibility, original least
  charge, engine charge at levels A and E):

| cause | count |
|---|---:|
| additional acquisition expenditure (feasible point, original least charge > normalized) | 15 (12 recovered by forcing) |
| cross-world deadline infeasibility | 9, of which strict local-event dispatch 4, nonpreemptive packing 4, bracket end 1 |
| joint completion–charge trade-off at other deadline vectors | 3 |
| incomplete optimization (X5 COVER_LIMIT; undiagnosed) | 2 |

**Delayed information.** It is the mechanism behind the 12 recovered acquisition cases. In each, capacity orders
delay the distinguishing observation, and FORCE adds the purchase.

**Robust gaps.** Six retained robust gaps. Phase 3 closes 1 (flex-131). The others come from packing, which the
robust path's conditioned engine does not address.

## E. Three-operation analytical witness (W01)

The complete model and derivations are in ANALYTICAL_WITNESSES.md §1–2.

**Model.**

- Worlds: A with mass 1/3 and B with mass 2/3; `λ = 1`; one pool of capacity 2.
- H: observation; durations 1 in A and 2 in B; demand 1.
- J: required in both worlds; duration 2; demand 2.
- K: child of J, required in A only; duration 1; demand 1.
- Unit charges.

**Bounds and optimum.**

- Previous relaxed solution: `X6 = 6` (early completion 11/3 plus normalized charge 7/3).
- Physical obstruction: H and J cannot overlap.
- Original optimum: `OPT = min(11/3 + 3λ, 4 + 7λ/3) = 19/3`. The joint reference returns 19/3 with replayed starts.

**Structural proof at `D = (3,4)`** (verified certificate, 11 steps): DEADLINE/BACKWARD → `ORDER(A, J, H)` →
`EARLIEST_A(H) ≥ 2` → `SEP(A,B) ≥ 3` (normalized 1) → FORCE: `PRESENT(B, K)`.

**Implication.** `T_A < 4 ⇒ K ∈ P_B` (open interval `[0,1)` beyond `D_A = 3`). It holds for every original policy,
and the check returns `CONDITIONED_ACQUISITION_NECESSITY_VERIFIED` (`certificates/W01_implication_D34.json`).

**Objective consequence.** X7 = LD = LE = 19/3 = OPT.

**Transition.**

- The optimal policy switches at `λ = 1/2`.
- On all 10 λ values tested, `OPT(λ)` matches the closed form, and LD = LE = OPT.
- At `λ = 0` there is no gap (X6 = OPT = 11/3).

## F. Conditioned-separation theory

Proof in CONDITIONED_SEPARATION_PROOF.md.

**T3.2.** Fix a deadline vector `D` and worlds `w ≠ v`. Let `H_wv` be the backbone observations whose duration or
outcome differs between the worlds. Given earliest facts `E_wh`, `E_vh` valid for `D`, every original policy meeting
`D` satisfies

`δ^π(w,v) ≥ min_{h∈H_wv} [max(E_wh, E_vh) + min(p_w(h), p_v(h))]`.

- The inequality is strict when the chosen facts are strict.
- `δ = +∞` when `H_wv = ∅` (permanent indistinguishability).

**Assumptions A1–A5:** noninformative discretionary identities, start-independent observations, world-invariant
releases, no public releases, and TIMED or LOCAL_COMPLETION_EVENT dispatch under the post-observation convention.

**Proof idea (common causal launch).** Launches before the first distinction are common. So the distinguishing
observation started at the same `s` in both worlds, and `s` respects both worlds' earliest facts. Timing and
survival differences surface at `s + min(p_w, p_v)`.

**Channels.** All channels are included: an undelayed alternative caps the bound (W08), and W07 shows several
delayed channels. Survival is handled in W11.

**Scope and counterexamples.**

- The bound is not exact.
- Ambiguous orders derive nothing (W23b).
- Unsupported contracts are rejected.

## G. Resource-induced acquisition forcing

Proofs in RESOURCE_ORDER_PROOF.md and ACQUISITION_FORCING_PROOF.md.

**Resource orders (T3.1, classical).**

- If `i` and `j` are present in `w`, incompatible on a pool, and `q_i < e_j + p_j`, then `ORDER(w,i,j)`.
- Consequences: ORDER_EARLIEST, ORDER_LATEST and ORDER_CYCLE.
- Requires A7: positive duration for positive-demand identities. A7 is unenforced in the engine and checker, and
  0 models violate it.

**Observation delay.** ORDER_EARLIEST raises `E(h)` for backbone observations. T3.2 then raises `SEP`.

**Forcing (T3.4).** If `PRESENT(v,o)`, `LATEST(v,o) ≤ x` and `SEP(w,v) ≥ d` with `x < d` (`≤` when strict), then
every policy meeting `D`:

- executes `o` in `w`;
- starts it by `x`;
- and, if `o` is illegal in `w`, cannot exist.

At equality, the post-observation convention prevents forcing. This is tested by
`test_equality_boundary_and_permanent_indistinguishability` and a symbolic control.

**Latest starts, budgets and expenditure.**

- Forced identities inherit `LATEST`, which propagates backward.
- BUDGET turns forced charges into infeasibility: 13 confirmatory X5 points are infeasible at level E for this
  reason.
- Expected charge rises on 34 confirmatory models, by 53 identities in total, with extra expected charge from 1/7
  to 4.

**Non-circularity.** Premises always have smaller fact ids, and the checker rejects cycles (corruption class
`CIRCULAR_DEDUCTION`).

## H. Iterative information–capacity propagation

Details in INFORMATION_CAPACITY_FEEDBACK.md and COMPLEXITY.md.

**Rules:**

- PRECEDENCE, RELEASE, DEADLINE, BACKWARD, MANDATORY;
- ORDER, ORDER_EARLIEST, ORDER_LATEST, ORDER_CYCLE;
- SEP_BASE, SEP_PERMANENT, SEP_CLOSURE;
- FORCE, FORCED_ILLEGAL, BUDGET;
- EMPTY_WINDOW, ENERGETIC, SHAVE.

**Invariant (T3.5).** Every stored fact holds for every original policy meeting `D`. The proof is by induction over
fact ids, which form an acyclic proof DAG.

**Termination (T3.6, PROPOSITION).** Values lie on the `1/L` lattice and improve monotonically, so the iteration
terminates. The implementation caps it at 20 rounds.

- Maximum observed: 6 rounds (interaction); 4–5 elsewhere. The cap was never reached at recorded points.

**Complexity.** Polynomial per round; pseudo-polynomial round count.

**Max–min closure (T3.3).** Valid, but it never changed a value. It appears in 5 certificates, each with an
alternative proof.

**Additional strength beyond one pass.**

- `LE > LD` on 16 of 318 confirmatory models.
- W18 needs two rounds.

## I. Joint deadline–charge theory

Details in JOINT_DEADLINE_CHARGE_THEORY.md.

**Parametric runs.** The engine is run at `D + t·d`. Each rule's side condition gives an interval `[0, hi)` or
`[0, hi]`, and point-only rules (ENERGETIC, SHAVE) give `[0,0]`.

**T3.7.**

- **Implication:** if `T_w < D_w + hi` for all `w` in the core, then `o ∈ P_v`.
- **Conflict:** some `w` in the core has `T_w ≥ D_w + hi` (`>` when the interval is closed).
- The core is the set of deadline coordinates read by the cone. It is sufficient, not minimized.

**Strict boundaries.**

- Upper interval ends inherit strictness from the rule that sets them.
- Regression: `test_joint_deadline_charge_conflict_scope`.

**Multiple-conflict accounting.**

- The master's indicator `z_{v,o}` charges each (world, identity) pair once.
- Regression: `test_multiple_conflict_charge_accounting`. One conflict raises the bound; two duplicates leave it
  unchanged.

**Validity.**

- T3.7 holds for every policy because each premise holds on the whole interval.
- Semantic validation: 479 confirmatory cuts, all CONFIRMED.

## J. Stronger expected-objective optimization

Details in EXPECTED_COUPLING_RELAXATION.md and EXPECTED_EXACTNESS_STATUS.md.

**Hierarchy.**

| arm | definition |
|---|---|
| B1 | floors |
| M0 | Phase 2 cuts only |
| LA | + level-A engine cuts |
| LB | + level-B engine cuts |
| LC | + level-C engine cuts |
| X7 | level-D implications only |
| LD = X8 | level D |
| LE = X9 | level E |
| X10 | groups |
| X11 | `max(X6, X9, X10)` |

**Master.**

- Variables: one candidate threshold per world (`T_w`) plus indicators `z_{v,o}`.
- Objective: `Σ p_w (T_w + λ c_w)`.
- Constraints: floors, conflicts (disjunctions on thresholds) and implications (threshold ⇒ `z`).
- Solved by exact rational branch and bound (≤ 2,000,000 nodes). The result is an infimum with an `attained` flag.

**Objective preservation (T3.8).** Every original policy maps to a master point of no greater objective. The cuts
are valid (T3.7), and charges are counted at most once.

**Cut generation.**

- Solve the master, run the engine at the master point (levels per arm), add new conflicts and implications.
- Stop at 25 iterations, 30 s, or when no violated cut remains.

**Statuses.**

- M0 reached MASTER_OPTIMUM on every row.
- LE stopped with NO_VIOLATED_CUT on all confirmatory rows but 1 TIME_LIMIT.
- `attained = false` on 11 confirmatory rows (the value is an infimum).

**Complexity.** Exponential in `m` (product of candidate lists).

**Frontier evidence.** W01 analytics; λ sweep (Section E).

## K. Pairwise and scenario-group reasoning

Details in SCENARIO_GROUP_BOUNDS.md.

**Validity and probability.**

- Restriction lemma: `Σ_{w∈C} p_w(·) ≥ p(C)·OPT_C`.
- Masses are renormalized inside each group.

**Aggregation.**

- Disjoint groups are summed.
- Overlapping groups are combined by a baseline-subtracted fractional packing LP. It is exact (Gauss-Jordan over
  bases) and covers each world at most once.
- Symbolic V19: UNSAT for m = 3, 4 (15 and 51 vertices); the overweight control is SAT for both.

**Pair coupling B4.** B4 uses deadline-only slack cuts from exact two-world subproblems. With `m = 2` it is the full
problem, so it is noncomparable and excluded from X11.

**Comparators on the 165 confirmatory models with `m ≥ 3`:**

| comparison | count |
|---|---:|
| X10 > LE | 30 |
| LE > X10 | 20 |
| X11 > max(X6, X10) | 14 |
| B4 > LE (`m > 2`) | 14 |
| LE > B4 (`m > 2`) | 28 |

**Prior art.** Scenario grouping is established (Sandıkçı et al. 2013; Ryan et al. 2020). X10 is a comparator, not
a contribution.

**Reference calls.** X10 uses proper subsets only. No X11 improvement solves the full original problem.

## L. Independent original physical references

Details in REFERENCE_EXACTNESS_CONTRACT.md and FIXED_DEADLINE_CHARGE_REFERENCE.md.

**Joint reference.**

- A state-space search over (time, world support, running set, paid set).
- Flexible observation launches, actual shared-pool contention, and nonanticipativity through support splitting.
- Survival handling and optional dispatch identities.

**Modes:**

- robust, expected and mean;
- fixed-deadline `min_charge` and `slack`;
- `forbid`/`require` constraints;
- the nondominated frontier for affine and lex objectives.

**Replay and agreement.**

- Every optimum is replayed as a start table: ORIGINAL_POLICY_FEASIBILITY_VERIFIED.
- 140/140 agreement with the repaired Reference D.

**Strict-below checks.** Yes, on all 24 symbolic witnesses (V18): no original policy has expected objective strictly below the witness's X11, checked with the independent exact-real physical SMT model (concrete durations; each query < 0.02 s). These are instance-level checks, not a proof over a parameter box.

**Limits.**

- 400k states and 30 s per call; 0 LIMIT rows in the evaluated populations.
- Unsupported: INFORMATION_EVENT dispatch, public releases (6 broad models rejected), informative discretionary
  identities.

## M. Additional mathematical investigations

- **Exactness subclass:** none established.
- **Parametric conditioned separation:** only interval certificates (T3.7). The finite candidate set is CJ3.1, open.
- **Finite convergence:** T3.6 (PROPOSITION).
- **Counterexamples to extensions:**
  - N3.1 (W02): delay without acquisition;
  - N3.2 (W24): pair deadline-only coupling misses the charge;
  - N3.3 (W22): local-event dispatch;
  - N3.4 (W25): packing;
  - N3.5 (W23/W23b): ambiguous order;
  - O3.1: LE completeness, refuted.
- **Remaining structural gaps:** nonpreemptive packing (CJ3.2, untested); forcing that needs several deadline
  vectors.

## N. Parameter-symbolic verification

Details in PARAMETER_SYMBOLIC_VERIFICATION.md.

**Encoding.** QF_LRA, with symbolic durations, releases and deadlines inside bounded boxes. The properties are:

- V11: resource order;
- V12: conditioned earliest start;
- V13: conditioned separation, with an omitted-channel control;
- V14/V15: forcing and its latest start, with an equality control;
- V16: two-round propagation;
- V17: joint conflict;
- V18: strict-below original expected objective at the verified master value;
- V19: group packing arithmetic (exact vertex enumeration; the earlier nonlinear encoding hung z3);
- V20: monotonicity in deadlines.

**Outcomes.** V11–V18 and V20 over the 24 structures give 199 UNSAT, 17 VACUOUS (rule has no instance) and **0 SAT**; V19 is UNSAT for m = 3 and 4. Controls: policy existence SAT 24/24; omitted-channel SAT 2/2 (W07, W08); equality boundary SAT 20, VACUOUS 3, **UNSAT 1 (W23b**: within the box a launch exactly at the distinction date is also forced, so the control has no power there; it does not bear on T3.4, which claims only the strict case); overweight packing SAT for m = 3, 4. No query reached its 30 s timeout. Per-property table: PARAMETER_SYMBOLIC_VERIFICATION.md §2–4.

**Interpretation.** No counterexample was found inside the boxes, and the controls behave as expected. This is
bounded verification, not proof.

## O. Benchmark design

Details in BENCHMARK_PROTOCOL.md.

**Preregistration.** It froze sources, method constants, populations (ids and sha256), the primary metric and the
material rule before any stage ran.

**Separation of populations.**

- Development: A (witnesses), E (development).
- Retrospective: B, C.
- Confirmatory: D (100), F (144), G (80; 6 unsupported).
- Supporting: H (historical), I (PSPLIB), J (symbolic), K (scaling).

**Diversity.**

- 16 interaction kinds and 12 topology families.
- 2–4 worlds, 3–9 identities, 1–3 pools.
- 257/318 confirmatory models share observation capacity; 263/318 have `λ > 0`.
- All models are distinct by fingerprint.

**Exact references.** Every evaluated model has an exact original optimum.

**Limits.** As in the preregistration.

## P. Main experimental results

Confirmatory populations (318 models; per-population tables T06, T07, T21):

| quantity | value |
|---|---|
| ORDER facts at the X5 point | 230/318 |
| strengthened observation earliest starts | 153/318 |
| strengthened world-pair separations (level C) | 138/318; max gain median 2, max 10 |
| additional forced identities (level E, X5 point) | 53 on 34 models |
| extra forced expected charge | 1/7 … 4 |
| new deadline-infeasibility certificates at X5 points (level E, not level A) | 52 (EMPTY_WINDOW 35, BUDGET 13, ENERGETIC 3, ORDER_CYCLE 1) |
| fixed-deadline acquisition gap captured (Population C, feasible points) | 90% pooled; 12/15 completely |
| X11 > X6 | 91/318 |
| LE > LB (ordinary resource reasoning) | 77/318; **LB > X6: 0** |
| LE > B4 (deadline-only coupling, m > 2) | 28/165; B4 > LE: 14 |
| LE > X10 (generic grouping, m ≥ 3) | 20/165; X10 > LE: 30 |
| gap classes (106 gaps) | 74 CLOSED, 14 MATERIAL, 3 REDUCED, 15 UNCHANGED |
| relaxation-only (X9) classes | 50 / 18 / 9 / 29 |
| improvement (X11 − X6)/OPT on improved rows | median 6.8%, max 15% |
| validation | 0 violations; 1,157 certificates verified, 0 rejected; 479 cuts confirmed, 0 invalid |

**Outside designed witnesses.** The confirmatory populations contain no hand-designed witnesses.

**Families.**

- Gaps exist in 15 of the 16 interaction kinds; every kind with gaps has closures.
- In broad, only `terminal` has gaps (5/5 closed).

**Negative controls.**

- Dedicated-capacity models: 0 gaps.
- W02, W15, W23b, W26 and W27 behave as specified (88/88 witness checks).

## Q. Substantive gap reduction (29 cases)

Full table in GAP_DIAGNOSIS.md and T04.

| class | count | ids and attribution |
|---|---:|---|
| CLOSED by the new mechanism (X7 first and closing) | 12 | flex-004, -016, -028, -040, -052, -064, -076, -088, -100, -112, -124, -136. **All from one Phase 2 topology family (`deep`)** |
| CLOSED by generic groups (X10) | 8 | flex-005, -019, -023, -113, -119, -127, -139, -131 (LB first reduced it, X10 closed it) |
| MATERIAL | 1 | flex-084: the residue of the C-5 repair (1.2·10⁻¹⁸ below OPT), not a Phase 3 mechanism |
| REDUCED | 1 | flex-079 (X10) |
| UNCHANGED | 7 | flex-003, -027 (forcing insufficient), -034, -070, -106 (packing), -083 (trade-off missed by groups), -043 (undiagnosed) |

**Ten-case target.**

- Reached: 21/29 with X11; 20/29 excluding flex-084.
- **12/29 with the new mechanism alone.** No reference-based X10 and no residual is counted, and no full original
  problem is solved.
- The structural breadth behind the 12 is one family.

**Numerical residuals.** The 10 residuals are corrected separately: all NO_OLD_GAP after C-5.

## R. Historical applicability

**Records.** 348/348 verify under the repaired verifier, and the counts are as in Section C.

**Phase 3 evaluation of the 57 positive-width intervals** (fast mode: levels A, B, D, E and X10; compared with the
reconciled lower bound): 

| quantity | value |
|---|---|
| positive-width intervals | 57 (24 held-out, 25 larger, 8 fresh) |
| evaluated | 51 (all Phase 3-supported) |
| not evaluated: external budget (C-11/PD-1) | 6, all larger-cohort (pub-larger-006, -017, -019, -028, -041, -052) |
| X6 vs reconciled lower bound | equal 40, below 11 (the reconciled bound uses stronger historical evidence) |
| X11 > reconciled lower bound | **1** (closeout-fresh-031) |
| X11 > X6 | 1 (the same model; X7 = LD = LE) |
| LB > X6 (ordinary resource reasoning) | 0 |
| X10 value obtained | 0 of 18 evaluated models with 3–4 worlds (every group reference hit its limit); 33 models have 1–2 worlds |
| intervals closed | 0 |
| bound above a known optimum or verified upper bound | 0 |
| certificates rejected | 0 |
| median / max seconds per evaluated model | 1.25 / 147 |

**closeout-fresh-031.** The lower bound rises from 35449/7 to 35494/7 (+45/7). The verified upper bound is 39947/7, so
the interval width falls from 642.6 to 636.1 (1.0%), which is **not material**. The engine forces one additional
acquisition at level D (expected charge 4/7); LB equals X6.

**Upper bounds and certificates.**

- Upper bounds: 0 improved (Phase 3 computes lower bounds only).
- New certificates of known optima: 0 (no interval closed).
- Genuinely new optima: 0.

**Attribution.** The single improvement comes from the conditioned forcing implication (level D; X7 = LD = LE > LB = X6). Ordinary resource reasoning (LB) contributes nothing, and X10 obtained no value on the historical models. The six larger models that would most test X10 are exactly the ones C-11 left unevaluated.

## S. External applicability (PSPLIB-derived overlays)

All 96 retained PSPLIB j30 contingent overlays were evaluated: 48 dedicated and 48 shared, from the local archive.

- The deterministic J30 data are original.
- The two-world information and charges are **constructed** semantics.

**Method.** Verified conflict iteration: up to 30 rounds at levels B and E; every certificate is checked before its
shift is applied.

**Results.** 

| quantity | dedicated (`phase1_overlay`) | shared (`shared_overlay`) |
|---|---|---|
| overlays | 48 | 48 |
| evaluated in the stage | 46 | 46 |
| recomputed in the C-12 supplement (j3013_6, j3029_8) | 2 | 2 |
| level-E loop above the robust root W3 | 11 | 11 |
| level-B loop above the robust root W3 | 11 | 11 |
| level E strictly above level B | 4 (j305_10, j3033_6, j3037_4, j3045_10) | 4 (same) |
| Phase 3 lower vs retained Phase 2 lower: equal / below / above | 33 / 13 / **0** (+2 supplement equal) | 33 / 13 / **0** (+2 supplement equal) |
| bound above the deterministic optimum or retained upper bound | 0 | 0 |
| certificates rejected | 0 | 0 |

Verified level-E conflicts applied: 48, every one checked before its shift. Median 0.37 s per instance, max 4.8 s.

**Reading.** The conflict loop is active on external graphs: it lifts the W3 root on 22 of 96 overlays. On 8 of
them, conditioned information (level E) goes beyond ordinary disjunctive reasoning (level B). But the retained
Phase 2 lower bound, which combines several Phase 1/2 bounds, is never exceeded, so there is **no external gain**.

**C-12.** Two tasks (j3013_6, j3029_8; four overlay rows) raised a reporting `TypeError` in the frozen job *after*
their bounds were computed. The Phase 2 value is a string in JSON. The stage keeps the two ERROR rows. The unchanged job,
re-run with typed Phase 2 inputs, gives Phase 3 lower = W3 root = Phase 2 lower on all four, with no violation
(`audits/psplib_supplement.json`; PHASE3_DEFECTS_AND_DEVIATIONS.md).

## T. Computational evaluation

Median seconds per confirmatory model (90th percentile in brackets):

| component | median s (p90) |
|---|---|
| Phase 2 hierarchy (X5/X6 preparation) | 0.008 (0.034) |
| LA | 0.001 (0.003) |
| LB | 0.002 (0.004) |
| LC | 0.002 (0.004) |
| X7 | 0.002 (0.006) |
| LD | 0.002 (0.011) |
| LE | 0.008 (0.056); max 30.5 |
| X10 | 0.14 (0.81) |
| B4 | 0.02 (0.26) |
| exact reference | 0.006 (0.064) |

**Run totals.** The whole r2 run took about 1 h 25 min of elapsed time (15:46–17:11 local). This includes the 31-minute C-11 stall before r2 was stopped, and the 30-minute PD-1 budget window that the six limited historical tasks used up. The stage results record per-task seconds.

**Scaling (Population K).** 

| model (topology-worlds-identities-pools-coords) | engine E s | certificates verified | cut loop s |
|---|---|---|---|
| balanced-4-8-1-1 | 0.03 | 0/0 | 0.03 |
| balanced-16-32-1-1 | 1.11 | 0/0 | 0.98 |
| deep-16-64-2-4 | 1.81 | 62/62 | 45.8 |
| blocks-32-64-1-2 | 2.61 | 1/1 | 55.5 |
| wide-32-32-4-1 | 0.30 | 30/30 | — |
| balanced-32-128-4-4 | 4.17 | 0/0 | 4.06 |
| wide-64-64-2-1 | 2.92 | 1/1 | 15.2 |
| balanced-64-128-1-1 | 59.7 | 0/0 | 60.4 |
| blocks-64-128-4-2 | 4.40 | 1/1 | 1,176 |
| deep-64-32-2-2 | budget-limited (PD-1, 1,800 s) | — | — |

All 18 rows are in T14 (the budget-limited row shows no measurements). 17 of 18 finished. Every certificate produced (97) verified. The largest models
finished, at 64 worlds and 128 identities, take 60 s for the level-E engine. The cut loop dominates on
`blocks-64-128-4-2` (1,176 s). No exact original reference is run at these sizes, so these rows show certified
overhead, not bound quality.

**Limitations.**

- The master is exponential in `m`.
- X10, B4 and the references are exponential.
- At the tiny sizes of the confirmatory models, the exact reference is as fast as the engine. The engine's
  advantage is certification and its behaviour on larger instances (Population K).

## U. Negative scientific findings

1. **Ordinary resource reasoning (LB) never improves X6** (0/318). Resource orders matter only as inputs to
   separation and forcing. This shows the gains do not come from classical propagation.
2. **Conditioned separation alone (LC) never improves the master.** Separation matters only when it forces
   acquisitions: information timing affects the expected objective through charges.
3. **SEP_CLOSURE never changed a value.**
4. **O3.1 is refuted.** LE is incomplete: W18 needs level E, W23 needs groups, and 15/106 confirmatory gaps are
   unchanged.
5. **Packing gaps remain.** flex-034, -070 and -106 are TIMED nonpreemptive obstructions that no Phase 3 rule
   detects (CJ3.2 is untested).
6. **Groups dominate LE on 30/165** three- and four-world models. The structural method does not uniformly beat
   generic decomposition.
7. **The retrospective closures share one family** (`deep`). They are not 12 independent structures.
8. **Robust path:** 1 of 6 retained robust gaps closed.
9. **`λ = 0`:** 6 gaps, 3 closed or material. The mechanism needs positive acquisition weight.
10. **Historical:** 1 of 51 evaluated intervals raised, by about 1% of its width (not material); 0 closed; 6 larger models not evaluated (C-11). **PSPLIB:** conflict loop active (root lifted on 22/96; level E beyond level B on 8), but 0 of 96 overlays exceed the retained Phase 2 lower bound.
11. **Development errors (DEVELOPMENT_LOG.md):**
    - three wrong witness derivations;
    - an incorrect regression expectation (17/3 rather than 19/3 without the Phase 2 cuts);
    - two incorrect documentation claims, corrected from data (SEP_CLOSURE usage; flex-131 attribution).

## V. Literature and originality

Details in LITERATURE_MATRIX.md (search-verified DOIs; targeted search, not exhaustive).

| result | category (Section 142) |
|---|---|
| T3.1 resource orders | ESTABLISHED (detectable precedence, Vilím 2004) |
| T3.2 conditioned separation | SPECIALIZATION of conditional temporal reasoning; NONE FOUND with cumulative capacity |
| T3.4 acquisition forcing | NONE FOUND |
| T3.7 deadline–charge cuts | NONE FOUND as a class; logic-based Benders architecture ESTABLISHED (Hooker and Ottosson 2003) |
| T3.8 master | supporting; architecture standard |
| T3.9 groups | EQUIVALENT in kind (Sandıkçı et al. 2013; Ryan et al. 2020) |
| decision-dependent information | related phenomenon (Goel and Grossmann 2006); no forcing rules or capacity |

## W. Independent verification

| check | result |
|---|---|
| targeted regression (`test_capacity_phase3.py`) | PASS (23 passed; `logs/tests_targeted.log`) |
| retained Phase 2 regression | PASS (33 passed; `logs/tests_phase2.log`) |
| PARSEC-VL suite | PASS (665 passed; `logs/tests_parsec_vl.log`) |
| full repository / branch-wide | PASS (1,429 passed, 451 subtests passed, 0 failed, 0 skipped; `logs/tests_repository.log`) |
| exact-reference agreement | 0 violations; 140/140 Reference D vs joint reference |
| certificate corruption | 88/88 (48 classes; 18 controls accepted) |
| original-policy replay | every reference optimum replayed |
| historical consistency | 348/348; forged rejected |
| independent audit (`audits/audit.json`) | PASS (8/8 groups, 45/45 checks; first run FAIL on two checks, corrected as recorded in PHASE3_DEFECTS_AND_DEVIATIONS.md) |
| clean reproduction (`delivery/CLEAN_EXTRACTION.json`) | PASSED. Every archive extracts into an empty directory, with inner and outer checksums OK; the anonymous package has 0 identifying members. In the extracted benchmark suite: imports OK; targeted tests 21 passed and 2 skipped (they need the Phase 2 run directory, which is not shipped); the witness (29/29), corruption (88/88) and limited gaps (6/6) stages were recomputed identically on all compared keys; the frozen records re-audit PASS; and the exhibits regenerate (20 figures, 26 tables, as in r2). The preregistration hash matches |

## X. Overall scientific contribution assessment

- **Substantially differentiated (candidate):** T3.4 and T3.7, the forcing mechanism and its parametric cuts.
  Differentiation rests on a targeted search, and the results lack human review.
- **Useful methodological integrations:** the certified engine, the exact master, and exact-reference semantic cut
  validation.
- **Established specializations:** T3.1, the energetic and shaving steps, X10 and B4.
- **Strong experimental findings:** 88/106 (X11) and 68/106 (relaxation-only) confirmatory gaps closed or material,
  with 0 violations and 0 invalid cuts.
- **Negative findings:** Section U.
- **Incomplete:** human review, the A7 guard, exactness subclasses, packing.

### Section 207 classifications

| thread | class | reason |
|---|---|---|
| Conditioned-separation theory | B | valid, certified and useful, but alone it never moves the master; temporal analogues exist |
| Resource-induced acquisition forcing | A (provisional) | a new theorem, independently challenged (references, checker, symbolic), with no equivalent found; "provisional" pending human review and a full-text prior-art check |
| Iterative feedback | C | sound and convergent; small increment (LE > LD on 16/318) |
| Joint deadline–charge conflicts | B | new cut content in an established architecture; strong empirical effect |
| Expected-objective optimization | C | a valid, exact master for its cuts; incomplete loop; exponential |
| Pairwise and scenario-group methods | D (as a contribution) / useful comparator | established prior art; dominates on some models |
| Independent reference development | C | exact within limits; an essential validation instrument |
| Recognizable exactness subclasses | E | none established |
| **Overall Phase 3** | **B** | a narrow differentiated mechanism with strong validation; not a broad new theory |

### Section 205 maturity assessment

These are subjective ratings, not acceptance probabilities. The baseline is the planner's post-Phase 2 rating.

| dimension | Phase 2 | Phase 3 | change and evidence | remaining limitation |
|---|---:|---:|---|---|
| Mathematical correctness | 8.5 | 8.8 | ↑: ten defects repaired with regressions; 0 violations; 0 invalid cuts. Held back by a new latent defect (C-10) and the unenforced A7 | no human review |
| Mathematical rigor | 8.8 | 9.0 | ↑: written proofs with explicit strictness semantics; acyclic proof cones; symbolic checks with controls | bounded symbolic checks |
| Mathematical depth | 8.6 | 8.8 | ↑ (modest): the feedback theorem chain T3.2→T3.4→T3.7 | no exactness class or frontier theorem |
| Overall mathematical contribution | 8.6 | 8.8 | ↑ (modest) | narrow |
| Theoretical contribution | 8.7 | 8.9 | ↑: the information–capacity–charge feedback is new structure | sufficient conditions only |
| Computational complexity contribution | 8.7 | 8.7 | →: per-round polynomial, pseudo-polynomial rounds; nothing new on hardness | — |
| Differentiated originality | 7.7 | 8.0 | ↑ (small): T3.4/T3.7 have no equivalent found; T3.1 and X10 explicitly disclaimed | targeted search only |
| Algorithmic quality | 8.7 | 8.9 | ↑: certified engine; exact master; semantic validation | exponential master |
| Algorithmic novelty | 7.5 | 7.8 | ↑ (small): new cut content; standard loop | Benders-like architecture |
| Information-capacity theory | 8.1 | 8.7 | ↑: physical separation bounds and forcing | supported contract A1–A5 |
| Joint completion–charge theory | — | 8.4 | new: T3.7 and the W01 frontier | no general frontier theorem |
| Benchmark diversity | 9.1 | 9.1 | →: 318 fresh distinct models in 28 kinds; but the retrospective gains come from one family | tiny sizes |
| Independent validation | 9.4 | 9.5 | ↑: exact references on every model; semantic cut validation | — |
| Computational evaluation | 8.5 | 8.5 | →: full timing; scaling 64 worlds × 128 identities with verified certificates (17/18 finished; 1 budget-limited) | small exact sizes |
| Practical applicability | 6.7 | 6.7 | →: no material historical or external gain (1 historical interval narrowed by 1%) | unchanged |
| Certificate robustness | 7.7 | 8.9 | ↑↑: C-1/C-2/C-9 repaired; 604 mutations and 88 corruptions rejected; conditioned certificates bound to model and query | A7; checker shares the separator code |
| Reproducibility | 9.5 | 9.5 | →: frozen preregistration, launcher, clean extraction (PASSED; recomputed witness/corruption/gaps rows identical) | — |
| Scientific coherence | 8.8 | 9.0 | ↑: the gap diagnosis led to one mechanism that addresses its main cause | broad paper scope |
| Short-paper readiness | 9.3 | 9.3 | → | — |
| ICAPS long-paper readiness | 8.4 | 8.7 | ↑: a coherent fourth contribution (C4) with confirmatory evidence | human review; narrowing; synthetic evaluation |

## Y. Final research stopping decision

**`STOP_NEW_METHODS_REPAIR_AND_VERIFY_ONLY`.** The full justification is in FINAL_STOP_DECISION.md.

- **A valid, differentiated mechanism exists.** Every confirmatory improvement starts at the forcing levels (D or
  higher). LB never helps, and X10 uses proper subsets only. So §169's first clause does not apply, and its second
  clause does: keep the theorem and report the applicability boundary.
- **Returns are diminishing.** LE > LD on only 16/318; closure is inert; there is no material historical or external gain.
- **The remaining blockers are review, the A7 guard and narrowing**, not missing algorithms.
- **No further broad theory is justified.**

### Contribution selection (Sections 209–211)

**Main paper:** one central question — what irreversible acquisition does progressive information force under
deadlines, and what does finite capacity add? It has four connected contributions:

1. **C1, structural tractability:** normal form, greatest deadline table, least acquisitions and minimum budgets.
   This is the exact capacity-free core.
2. **C3, finite-capacity transfer, compressed:** start-window necessity and information-induced resource windows.
   Theorem P is cited briefly with its certificate repair.
3. **C4, information–capacity–charge feedback:** T3.2 → T3.4 → T3.7, with W01 as the running example.
4. **Evaluation:**
   - repaired certificates;
   - exact-reference validation;
   - confirmatory results reported with X7, X9 and X11 side by side;
   - the negative findings U1, U2, U5, U6 and U7.

**Supplement:**

- C2 complexity details;
- the full energetic separation and Theorem P proofs;
- the X10/B4 comparators;
- historical reconciliation and PSPLIB;
- symbolic checks and scaling;
- the Phase 2 repair log, the corruption inventory and benchmark configuration;
- the guided-realization heuristic and SEP_CLOSURE.

**Breadth.** The paper is too broad if it presents every phase with equal depth. The coherent thread runs from the
normal form (C1), through capacity transfer (C3), to feedback (C4). Optional informative sensing and
information-tree complexity move to the supplement or a separate paper.

## Z. Additional Phase 4 handoff

Details in PHASE4_HANDOFF.md, which answers all 25 questions of Section 217 and gives tasks in the Section 218
format.

**Tasks, in order:**

1. P0-1 with P0-1b: enforce A7, make the X10 reference time limit cooperative (C-11), parse the PSPLIB priors
   as rationals (C-12), then one re-run without PD-1.
2. P0-3: narrow the claims.
3. P0-2: human review of T3.2, T3.4, T3.5, T3.7 and T3.8.
4. P1-1: full-text prior-art check (dynamic controllability with cumulative resources; decision-dependent
   scheduling).
5. P1-2: clean-room reproduction.
6. P2-1: W01 frontier figure.

No new algorithm.

---

## Section 203 structured completion summary

```text
OVERALL ADDITIONAL PHASE 3 STATUS: COMPLETED (all P0 tasks; stop classification issued)
STARTING STATE VERIFIED: YES (starting-state.json; no commit/push/reset/deletion)
INDEPENDENT DIAGNOSTIC ARCHIVE AVAILABLE: YES (retained; SHA256SUMS OK)
PREVIOUS COUNTEREXAMPLES REPRODUCED: YES (6/6 against frozen Phase 2 code)
FALSE SCALAR CERTIFICATE REPAIR: REPAIRED (13/3 rejected; 88/21 verified; 604/604 mutations rejected)
SCALAR MODEL AND QUERY BINDING: REPAIRED (v2 binds all model fields and the query; 120 expected queries rejected)
STRICT LOCAL-EVENT REFERENCE REPAIR: REPAIRED (all legal identities; 0/140 retained values changed)
WEIGHTED-AFFINE REFERENCE SCOPE: RESTRICTED (refused per-subtree; exact via frontier in joint reference)
LEXICOGRAPHIC REFERENCE SCOPE: RESTRICTED (same)
X5 EXACTNESS STATUS REPAIR: REPAIRED (170 EXACT_ATTAINED / 9 BRACKET / 4 COVER_LIMIT of 183)
X5 INFINITY INFERENCE: REPAIRED (explicit test; fired 0/183)
X6 EXACTNESS SCOPE: REPAIRED (CELLS_ENUMERATED + X6_exact 95/183; C-10 inner-budget fallback)
HISTORICAL EVIDENCE VERIFIER REPAIR: REPAIRED (348/348 verify; forged rejected)
THREE-OPERATION WITNESS: REPRODUCED AND PROVED (T3.10)
ORIGINAL OPTIMUM: 19/3 (replayed)
PREVIOUS X6 BOUND: 6
NEW STRUCTURAL LOWER BOUND: 19/3 (X7 = LD = LE)
ANALYTICAL DEADLINE-ACQUISITION IMPLICATION: T_A < 4 => K in P_B (verified certificate)
ACQUISITION-WEIGHT TRANSITION: lambda = 1/2 (closed form; 10/10 sweep agree)
RESOURCE-ORDER THEOREM: THEOREM (established technique; requires A7, unenforced, 0 violations)
CONDITIONED-SEPARATION THEOREM: THEOREM (T3.2; no human review)
MULTIPLE OBSERVATION SUPPORT: YES (min over all distinguishing observations; W07/W08)
SURVIVAL INFORMATION SUPPORT: YES (duration-difference case; W11)
ADDITIONAL ACQUISITION THEOREM: THEOREM (T3.4; strict boundary; equality not forced)
STRENGTHENED ORIGINAL LATEST STARTS: YES (forced identities inherit LATEST; BACKWARD propagation)
RESOURCE-INFORMATION FEEDBACK: THEOREM (T3.5 soundness); empirical increment LE>LD 16/318
MAX-MIN SEPARATION CLOSURE: THEOREM (T3.3); no value change observed
FINITE CONVERGENCE THEOREM: PROPOSITION (T3.6, rational data); max observed rounds 6
JOINT DEADLINE-ACQUISITION CONFLICTS: THEOREM (T3.7 implications); X7>X6 on 29/318
JOINT DEADLINE-CHARGE CONFLICTS: THEOREM (T3.7 conflicts); LD>X7 on 34/318
CONFLICT-CORE REDUCTION: SUFFICIENT (cone-read coordinates; not minimal); checker-verified
EXPECTED MASTER RELAXATION: THEOREM (T3.8 validity)
EXPECTED MASTER EXACTNESS: EXACT FOR ITS CUT SET ONLY (infimum; attained flag); loop incomplete
EXPECTED OBJECTIVE IMPROVEMENT: X11>X6 91/318; 88/106 gaps closed or material (X9 alone 68/106)
PAIRWISE DEADLINE COUPLING: COMPARATOR (B4; LE>B4 28/165, B4>LE 14/165; m=2 noncomparable)
PAIRWISE JOINT OBJECTIVE COUPLING: VIA X10 GROUPS ONLY (B4 is deadline-only)
SCENARIO-GROUP AGGREGATION: VALID (T3.9; established prior art; comparator)
MECHANISM-SPECIFIC ADVANTAGE: YES over LB (77/318, LB never helps) and B4; MIXED vs X10 (20 vs 30 of 165)
FIXED-DEADLINE MINIMUM CHARGE REFERENCE: IMPLEMENTED (exact within limits); 90% acquisition gap captured
FLEXIBLE ORIGINAL REFERENCE: REPAIRED + INDEPENDENT JOINT REFERENCE (140/140 agree)
STRICT OBJECTIVE-BELOW VERIFICATION: 24/24 UNSAT (V18, X11 of each symbolic witness, concrete durations)
PARAMETER-SYMBOLIC VERIFICATION: BOUNDED_VERIFICATION (201 theorem-property queries UNSAT, 0 SAT, 0 unknown over 24 witness structures and the m = 3, 4 group arithmetic; 48 of 52 controls SAT (48 of 49 non-vacuous))
FRESH DISTINCT STRUCTURAL MODELS: 318 confirmatory (fingerprint-distinct)
FRESH INDEPENDENT EXACT REFERENCES: 318/318
EXACT REFERENCE LIMITS: 0 LIMIT rows (400k states / 30 s)
SYMBOLIC DISTINCT STRUCTURES: 24 witness structures (18 distinct structure keys) plus 2 group-arithmetic structures (m = 3, 4)
SYMBOLIC QUERY OUTCOMES: 270 queries: 202 UNSAT (201 theorem properties + 1 control), 48 SAT (all controls), 20 VACUOUS, 0 UNKNOWN/TIMEOUT
RESOURCE-ORDER DEDUCTIONS: ORDER facts on 230/318 confirmatory X5 points
STRENGTHENED OBSERVATION STARTS: 153/318
STRENGTHENED WORLD-PAIR SEPARATIONS: 138/318 (max gain median 2, max 10)
ADDITIONAL FORCED IDENTITIES: 53 on 34 models (X5 point, level E)
ADDITIONAL FORCED ACQUISITION CHARGE: 1/7 to 4 expected charge on those 34
NEW DEADLINE INFEASIBILITY CERTIFICATES: 52 X5 points infeasible at level E but not level A
NEW BUDGET INFEASIBILITY CERTIFICATES: 13 (BUDGET rule)
JOINT DEADLINE-CHARGE CERTIFICATES: 1,157 confirmatory certificates verified, 0 rejected
STRICT IMPROVEMENTS OVER X6: 91/318
STRICT IMPROVEMENTS OVER ORDINARY RESOURCE REASONING: 77/318 (LE>LB)
STRICT IMPROVEMENTS OVER DEADLINE-ONLY COUPLING: 28/165 (m>2)
STRICT IMPROVEMENTS OVER GENERIC SCENARIO GROUPING: 20/165 (X10>LE on 30)
STRICT IMPROVEMENTS OUTSIDE DESIGNED WITNESSES: 91/318 (all confirmatory)
ORIGINAL 29 SUBSTANTIVE EXPECTED GAPS: 29 remain after repairs
SUBSTANTIVE GAPS CLOSED EXACTLY: 20 (12 new mechanism, one family; 8 groups)
SUBSTANTIVE GAPS MATERIALLY REDUCED: 1 (flex-084; C-5 residue)
NUMERICAL RESIDUALS CORRECTED: 10/10 (C-5)
IMPROVEMENTS FROM GENERIC REFERENCES: 9 (8 closed + 1 reduced by X10)
IMPROVEMENTS FROM NEW STRUCTURAL THEORY: 12
REMAINING SUBSTANTIVE GAPS: 7 unchanged + 1 reduced
TEN-CASE TARGET DISPOSITION: REACHED (21/29; 12/29 by the new mechanism alone, single family)
HISTORICAL INSTANCES VERIFIED: 348/348
TOTAL KNOWN ORIGINAL OPTIMAL VALUES: 299
MATCHING STORED ORIGINAL INTERVALS: 291
POSITIVE-WIDTH STORED ORIGINAL INTERVALS: 57 (after Phase 3: 57 remain positive-width; 1 narrowed by 1%; 6 not evaluated)
ARCHIVE-PROVENANCE-ONLY VALUES: 8
NEW HISTORICAL LOWER BOUNDS: 1 (closeout-fresh-031, +45/7; not material)
NEW HISTORICAL UPPER BOUNDS: 0 (not attempted; lower bounds only)
NEW CERTIFICATES OF KNOWN OPTIMA: 0
GENUINELY NEWLY RESOLVED OPTIMA: 0
LARGER HISTORICAL COHORT IMPROVEMENTS: 0 of 19 evaluated; 6 of 25 not evaluated (C-11)
OLD PSPLIB OVERLAY IMPROVEMENTS: 0 of 48 above Phase 2 (root lifted on 11; E > B on 4)
NEW PSPLIB OVERLAY IMPROVEMENTS: 0 of 48 above Phase 2 (root lifted on 11; E > B on 4)
EXTERNAL MECHANISM-SPECIFIC ADVANTAGE: level E above level B on 8 of 96 overlays (j305_10, j3033_6, j3037_4, j3045_10, both overlays), but no gain over the retained Phase 2 bounds
RECOGNIZABLE FINITE-CAPACITY EXACTNESS CLASS: NOT ESTABLISHED
NEW PARAMETRIC CHARACTERIZATION: NOT ESTABLISHED (interval certificates only; CJ3.1 open)
STRONGEST COMPLEXITY RESULT: polynomial propagation round; pseudo-polynomial convergence (T3.13, T3.6)
STRONGEST MATHEMATICAL RESULT: T3.4 + T3.7 (capacity-conditioned acquisition forcing and its certified deadline-charge cuts)
STRONGEST EMPIRICAL RESULT: 88/106 confirmatory gaps closed or material (68/106 relaxation-only), 0 violations
STRONGEST NEGATIVE RESULT: ordinary resource reasoning never improves X6 (0/318); packing gaps untouched
CONFIRMED INVALID ORIGINAL LOWER BOUNDS: 0
FALSE SCALAR CERTIFICATES ACCEPTED: 0 (after repair)
FALSE HISTORICAL CERTIFICATES ACCEPTED: 0 (after repair)
FALSE CONDITIONED SEPARATION CERTIFICATES: 0 observed (corruptions detected; A7 unenforced)
FALSE ACQUISITION NECESSITY CERTIFICATES: 0 observed
FALSE JOINT CONFLICT CERTIFICATES: 0 observed (479/479 cuts confirmed)
UNSUPPORTED REFERENCE EXACTNESS CLAIMS: 0 (affine/lex refused per-subtree)
DEFECTS FOUND IN FINAL RUN: 2, both without effect on any bound (C-12 PSPLIB reporting, supplemented; C-11, X10 reference time limit; not repaired; supporting stages under PD-1; 6/57 historical tasks budget-limited (pub-larger-006, -017, -019, -028, -041, -052); 1/18 scaling task limited (scale3-deep-64-32-2-2); 0 in symbolic and PSPLIB)
TARGETED TESTS: PASS (23 passed; `logs/tests_targeted.log`)
PARSEC-VL TEST SUITE: PASS (665 passed; `logs/tests_parsec_vl.log`)
FULL REPOSITORY TEST SUITE: PASS (1,429 passed, 451 subtests passed, 0 failed, 0 skipped; `logs/tests_repository.log`)
SUBTESTS: 451 passed
BRANCH-WIDE VERIFICATION: PASS (full repository suite on the working tree of the current branch; no commit made)
INDEPENDENT AUDIT: PASS (8/8 groups, 45/45 checks; first run FAIL on two checks, corrected as recorded in PHASE3_DEFECTS_AND_DEVIATIONS.md)
CERTIFICATE CORRUPTION TESTS: 88/88 detected (48 classes, 18 controls)
CLEAN SOURCE REPRODUCTION: PASSED (same machine, fresh extraction; imports, targeted tests 21 passed / 2 skipped, re-audit PASS)
CLEAN BENCHMARK REPRODUCTION: PASSED for the recomputed subset (witness 29/29, corruption 88/88, gaps 6/6 identical); the full population stages were not re-run from the archive (Phase 4 P1-2)
PRIOR-ART DIFFERENTIATION: PARTIAL (targeted search; T3.1 and X10 disclaimed; T3.4/T3.7 no equivalent found)
HUMAN MATHEMATICAL REVIEW: NOT PERFORMED
FINAL SCIENTIFIC CLASSIFICATION: B (T3.4 provisionally A)
HARD STOP CRITERION: REACHED (second clause: valid theorem retained, applicability boundary reported)
FURTHER MAJOR THEORY JUSTIFIED: NO
RECOMMENDED ADDITIONAL PHASE 4 OBJECTIVE: STOP_NEW_METHODS_REPAIR_AND_VERIFY_ONLY (A7 guard, C-11 time-limit repair, human review, narrowing, prior-art check, clean-room reproduction)
LARGEST REMAINING PUBLICATION RISK: the mechanism may be judged a specialization of conditional-temporal / decision-dependent reasoning inside a Benders loop, evaluated on small synthetic models
```

## Section 219: comparison across completed phases

The first three columns are taken from the earlier reports' own trajectory tables (Phase 2 report §187). Metric
definitions differ between phases where noted.

| dimension | original theoretical Phase 3 | Additional Phase 1 | Additional Phase 2 | Additional Phase 3 |
|---|---|---|---|---|
| principal contribution | causal normalization, least purchases, scalar frontiers | original start transfer under shared capacity | Theorem P + world-subset expected conflicts | capacity-conditioned separation → acquisition forcing → deadline–charge cuts |
| supported exact model | capacity-free normal form | dedicated-backbone list theorem | unchanged; exactness only where attained | unchanged; exact optima only from references |
| mandatory information normalization | exact | used | used | physical separation bound strengthens it (T3.2) |
| minimum sufficient budgets | exact (capacity-free) | — | — | BUDGET infeasibility from forced charges (13 confirmatory points) |
| finite-capacity theory | boundary only | valid lower bounds | + exact relaxation optima | + feedback into information and charges |
| original start-window transfer | — | established | windows W0–W3 | converse feedback (T3.4) |
| complete energetic separation | — | incomplete | complete (BLN-equivalent) | used inside ENERGETIC/SHAVE |
| exact parametric relaxation | capacity-free thresholds | incomplete | Theorem P | unchanged; certificate repaired (C-1) |
| expected-objective conflict reasoning | loose | conservative lift (defect) | X3–X6 | X7–X11; 88/106 confirmatory gaps closed or material |
| conditioned information separation | — | — | — | T3.2 (new) |
| resource-induced acquisition forcing | — | — | — | T3.4 (new) |
| joint deadline–charge optimization | — | — | X6 cells (decoupled) | T3.7 + exact master |
| scenario-group reasoning | — | — | exploratory (diagnostics) | X10 comparator (prior art) |
| optional-information complexity | strongly NP-complete | unchanged | unchanged | unchanged |
| independent reference scope | 170 exact (capacity-free) | CP-SAT tiny/held-out | flexible shared pools 280 + SMT | joint reference: 318 confirmatory + 217 other; fixed-deadline modes |
| matching historical intervals | 85 + 21 | 188 | 291 | 291 (re-verified) |
| previously unresolved optima | — | 3 reported | 4 (reconciliation) | 1 genuinely new versus Additional Phase 1; 0 new in Phase 3 |
| external applicability | none | J30 originals | 1/48 + 1/48 overlays | (0 of 96 overlays above the retained Phase 2 lower bound; the verified conflict loop lifts the robust root on 22 of 96) |
| independent validation | — | CP-SAT | references + SMT + symbolic | + semantic cut validation (479/479) |
| certificate reliability | two weaknesses fixed | defect found later | false scalar certificate (found by planner) | C-1…C-10 repaired; 88/88 corruptions |
| computational scale | 2,048 worlds (capacity-free) | 64 worlds | 64 worlds, 82 operations | 64 worlds × 128 identities with verified certificates (17/18 finished; 1 budget-limited) |
| strongest negative result | finite capacity outside scope | few historical gains | 0/348 historical lower gains; coupling gap | LB never helps; packing gaps; no material historical/external gain |
| originality risk | CSTN/stochastic | plausibly differentiated | separator = BLN | forcing vs conditional-temporal / decision-dependent |
| publication limitation | finite capacity | general exactness | coupling weakness | human review; synthetic evaluation |

## Section 220: cumulative contribution register (principal results)

| theorem | phase | status | human review | closest prior art | counterexamples | disposition |
|---|---|---|---|---|---|---|
| Observe-early/commit-late normal form; greatest deadline table | original Phase 3 | THEOREM | none recorded | CSTN dynamic consistency (temporal) | finite capacity outside scope | PRINCIPAL_PAPER_THEOREM |
| Least acquisitions; minimum sufficient budgets | original Phase 3 | THEOREM | none recorded | — | — | PRINCIPAL_PAPER_THEOREM |
| Optional-information hardness | original Phase 3 / Additional Phase 1 | THEOREM | none recorded | Test Cover | — | SUPPORTING_COMPLEXITY_RESULT |
| Original start-window transfer | Additional Phase 1 | THEOREM | none recorded | CSTN latest starts (temporal) | — | PRINCIPAL_PAPER_THEOREM (compressed) |
| Complete energetic separation | Additional Phase 2 | THEOREM (= BLN) | — | BLN 1999/2001 | — | ALGORITHMIC_SUPPORT |
| Theorem P | Additional Phase 2 | THEOREM | none | Carlier et al. 2025 (uniform shift) | smaller candidate sets refuted | SUPPLEMENTARY_THEOREM |
| X3–X6 expected conflicts | Additional Phase 2 | THEOREM (validity) | none | Stork 2001 (preselective) | W01 coupling gap | SUPPORTING_LEMMA |
| Scalar certificate v1 / Reference D local-event / affine | Additional Phase 2 | REPAIRED (C-1…C-4) | — | — | frozen counterexamples | SUPERSEDED_OR_REPAIRED |
| T3.1 resource orders | Additional Phase 3 | THEOREM (classical) | none | Vilím 2004 | needs A7 | SUPPORTING_LEMMA |
| T3.2 conditioned separation | Additional Phase 3 | THEOREM | none | CSTN (temporal) | W23b | PRINCIPAL_PAPER_THEOREM |
| T3.4 acquisition forcing | Additional Phase 3 | THEOREM | none | none found | W02 (delay without forcing) | PRINCIPAL_PAPER_THEOREM |
| T3.5/T3.6 propagation | Additional Phase 3 | THEOREM / PROPOSITION | none | standard | O3.1 refuted | SUPPORTING_LEMMA |
| T3.7 deadline–charge cuts | Additional Phase 3 | THEOREM | none | Hooker and Ottosson (architecture) | W25 | PRINCIPAL_PAPER_THEOREM |
| T3.8 master validity | Additional Phase 3 | THEOREM | none | — | — | SUPPORTING_LEMMA |
| T3.9 groups | Additional Phase 3 | THEOREM (specialization) | none | Sandıkçı et al. 2013 | — | ALGORITHMIC_SUPPORT |
| T3.10/T3.11 W01 | Additional Phase 3 | THEOREM (analytical) | none | — | — | SUPPORTING_LEMMA (running example) |
| N3.1–N3.5, O3.1 | Additional Phase 3 | COUNTEREXAMPLE / REFUTED | — | — | — | NEGATIVE_BOUNDARY_RESULT |
| CJ3.1, CJ3.2 | Additional Phase 3 | CONJECTURE | — | — | — | UNSUPPORTED_OR_OPEN |

## Section 221: cumulative empirical evidence register (distinct identities)

| evidence class | distinct models | notes on reuse |
|---|---|---|
| analytical witnesses | 29 (Phase 3) + earlier phases' witnesses | W01 is the Phase 2 diagnostic witness, now proved |
| tiny exact-reference populations | 140 flexible (Phase 2; re-evaluated, **not new**) + 100 tiny + 48 development (new) | Population C is a subset of the 140 |
| fresh held-out | 144 interaction + 74 broad (new); 183 Phase 2 fresh (re-evaluated in repair_fresh, not new) | confirmatory = 318 new models |
| historical original instances | 348 records (heldout 240, larger 60, fresh 48); the same identities as Phases 1–2 | regenerated records; Phase 3 evaluated 57 positive-width intervals |
| external original data | PSPLIB j30 (same instances as Phases 1–2) | no new data |
| external derived overlays | 96 (48 dedicated + 48 shared; the same overlays as Phase 2) | re-evaluated |
| symbolic structures | 24 witness structures (18 distinct structure keys) plus 2 group-arithmetic structures (m = 3, 4) | new queries on witness structures |
| trace-grounded workflows / real physical execution | none in Phase 3 | — |
| corruption studies | 88 rows (48 classes + 18 controls); 604 scalar mutations | regenerated |

**Truly new in Phase 3:** 29 witnesses, 100 + 48 + 144 + 80 sampled or structured models, and 18 scaling models.
Everything else is re-evaluation of retained identities.
