# Final symbolic verification (Sections 79–85; corrections C-18, C-19)

The symbolic evidence is **bounded**. Each query asks an SMT solver (z3, exact rationals) whether an original policy can violate a derived bound on one fixed graph structure, inside a box of parameter values.
- An UNSAT answer is evidence for that structure and box. It is not a proof of the theorem.
- The proofs are in FINAL_THEORY.md (status HUMAN_REVIEW_PENDING).

Raw records under R4 = `outputs/parsec_vl/icaps2027-capacity/additional-phase4-20261205-r1`:
- `symbolic/results.json` (270 rows; rerun of the Phase 3 V11–V20 protocol on the Phase 4 source);
- `symbolic4/results.json` (targeted Phase 4 checks);
- `v16_rerun/results.json` (repaired V16 on all 24 retained records).

## 1. Population and domains (C-19: corrected description)

| Item | Value |
|---|---|
| Retained symbolic records | 24 graph structures (population J) |
| Distinct labelled structure keys among them | 18 |
| Additional arithmetic configurations | 2 scenario-group packing configurations (`group-packing-3`, `group-packing-4`, V19 only) |
| Total structures in the rows | 26 |
| Durations | symbolic, box [1/2, 6] (strictly positive, consistent with A7) |
| Deadlines | symbolic, box [0, 40] |
| Releases | fixed at the record's values (not symbolic) |
| Probabilities / charges | fixed at the record's values |

Phase 3 described the domains more broadly than the encoding actually implements. The table above is the corrected description, read from the encoder (`capacity_phase3_symbolic`, `capacity_phase4_symbolic.a7_note`).

## 2. Counts (recomputed from raw rows, `scripts/capacity4_analysis.py: symbolic`)

| Class | Answer | Count |
|---|---|---|
| Theorem properties V11–V20 | UNSAT (no counterexample) | **201** |
| Theorem properties V11–V20 | VACUOUS (premise never satisfiable on the structure) | 17 |
| Controls (must be SAT) | SAT | **48** |
| Controls | UNSAT | **1** |
| Controls | VACUOUS | 3 |
| Total rows | | 270 |

These are the Phase 3 r2 counts. Phase 3 reported them as "201 UNSAT / 48 SAT controls / 1 UNSAT control / 20 vacuous" (17 + 3 = 20); they are reproduced exactly.

**The UNSAT control.** One `CONTROL_EQUALITY_PRE_OBSERVATION` row is UNSAT, on structure `W23b-ambiguous-two-world`.
- The control expects SAT: a launch exactly at the distinction date is not forced.
- On W23b the solver finds no policy that realises the probed equality configuration, so the control is **non-informative on that structure**.
- This was not investigated beyond that observation. It does not affect any theorem query, because a theorem UNSAT never depends on a control.
- It is reported, not hidden.

By property (theorem queries):

| Property | Meaning | UNSAT | VACUOUS |
|---|---|---|---|
| V11 | derived disjunctive orders hold (T3.1) | 16 | 8 |
| V12 | conditioned earliest starts necessary (T3.2) | 24 | 0 |
| V13 | first distinction not earlier than d1 (T3.2) | 24 | 0 |
| V14 | forced acquisitions executed (T3.4) | 21 | 3 |
| V15 | forced identity latest start (T3.4/T3.5) | 21 | 3 |
| V16 | two propagation rounds sound (T3.5/T3.6) — **Phase 3 encoding, superseded (C-18)** | 24 | 0 |
| V17 | forced charge conflict (T3.7) | 24 | 0 |
| V18 | no policy below X11 (T3.8/T3.9; concrete durations) | 24 | 0 |
| V19 | group packing never exceeds the objective (T3.9; arithmetic) | 2 | 0 |
| V20 | forcing monotone in D (T3.7) | 21 | 3 |

Controls: `CONTROL_POLICY_EXISTS` 24 SAT; `CONTROL_EQUALITY_PRE_OBSERVATION` 20 SAT / 1 UNSAT / 3 VACUOUS; `CONTROL_V13_OMITTED_CHANNEL` 2 SAT; `CONTROL_V19_OVERWEIGHT` 2 SAT.

## 3. V16 active-source defect (C-18)

**Defect.** The Phase 3 second-round encoding (`P3.rules(rounds=2)`) bounded a forced identity's latest start by the **minimum over all candidate forcing sources**. That included sources whose premise is inactive in the policy under consideration. The justified rule (T3.5) transfers a bound only from an *active* source.

**Repair.** The repaired encoding `P4.rules(active=True)` takes, for each source v, `c_v ∧ q_v < E1 + p`, combined by OR over the sources.

**Investigation** (`symbolic4/results.json: v16_investigation`). Three targeted structures:
- S1: three worlds; the optional identity o shares a unit pool with the late observation b.
- S2: S1 plus a fourth world, giving more candidate sources.
- S3: a single pool.

| Structure | Divergence (frozen derives an order the justified rule does not) | Phase 3 original class | Frozen encoding | Repaired encoding |
|---|---|---|---|---|
| V16-S1 (three worlds, active/inactive) | SAT | **SAT** (unsound bound) | **SAT** | UNSAT |
| V16-S2 (four worlds) | SAT | **SAT** | **SAT** | UNSAT |
| V16-S3 (single pool: o incompatible with both observations) | SAT | UNSAT | UNSAT | UNSAT |

**Consequences.**
- The Phase 3 V16 encoding was **unsound** on S1 and S2: an original policy violates its round-2 bound. On the 24 retained records it nevertheless returned UNSAT, because none of them contains the active/inactive pattern with the smaller inactive bound.
- Phase 3's "V16 UNSAT on 24 records" is therefore *bounded evidence for a defective encoding*. It is **superseded**.
- **Repaired rerun** (`v16_rerun/results.json`): UNSAT on all 24 retained records, under the active-source encoding.
- **Engine and checker were not affected.** `capacity_conditioned` and `capacity_conditioned_check` apply FORCE per source: each FORCE step names its single source and verifies that source's own premises. They never took a minimum over sources. The defect lived only in the symbolic *model* of the rule.
- Valid V11–V20 evidence excluding V16: 177 UNSAT + 17 VACUOUS theorem rows. With the repaired V16 the total is 201 UNSAT again.

## 4. Equality control (Section 83)

`symbolic4/results.json: equality_control`, structure `EQ-control`:
- **V14 (strict premise):** UNSAT. A forced acquisition is executed in every policy.
- **`CONTROL_EQUALITY_PRE_OBSERVATION` (premise weakened to ≤):** SAT. The weakened rule is unsound.

This confirms that the strict inequality in T3.4 is necessary: at equality, observation precedes dispatch, and the purchase is not forced.

## 5. Targeted defect checks (Section 84; independent exact-real physical SMT model)

| Check | Answer | Expected | Meaning |
|---|---|---|---|
| deadline-requires-mandatory | SAT | SAT | an original policy meeting D runs optional K in B past D_B, so DEADLINE on K is unjustified (C-13) |
| optional-continues-after-evidence-ready | SAT | SAT | optional work may continue after the evidence-ready completion |
| earliest-does-not-imply-presence | SAT | SAT | with no deadlines, some policy never buys K in B (C-14) |
| frozen-cut-bound-13/2-exceeds-optimum | SAT | SAT | some original policy has expected objective < 13/2 (C-14) |
| optimum-11/2-not-undercut | UNSAT | UNSAT | no original policy has expected objective < 11/2 |
| required-optional-feasible | SAT | SAT | buying optional X meets deadline 2 (C-15) |
| zero-slack-feasible | SAT | SAT | finishing exactly at the deadline is feasible |
| below-zero-slack-infeasible | UNSAT | UNSAT | any smaller deadline is infeasible |

## 6. Prohibited readings

- These results are not proofs of T3.1–T3.9, and not evidence for structures outside the 24 records and boxes above.
- A VACUOUS row is not a confirmation.
- The Phase 3 V16 rows are not valid evidence (superseded by the repaired rerun).
