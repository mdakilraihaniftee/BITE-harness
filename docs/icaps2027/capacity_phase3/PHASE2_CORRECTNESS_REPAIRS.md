# Phase 2 correctness repairs (records C-1 … C-10)

The source code cites these records as `PHASE2_CORRECTIONS.md`; that file redirects here.

- **Reproduction:** each defect is reproduced by the corruption suite or a witness, and each repair has a permanent
  regression in `tests/parsec_vl/test_capacity_phase3.py`.
- **Evidence:** run `outputs/parsec_vl/icaps2027-capacity/additional-phase3-20261205-r2`, stages `repair_*` and
  `corruption`.
- **Retained evidence:** the frozen Phase 2 run `additional-phase2-20261205-r3` is unchanged. The supplied
  independent diagnostic archive was retained (`diagnostics_phase2/`), and its counterexamples were re-run before
  any repair (`counterexamples/phase2_frozen_reproduction.json`).

| record | defect | mathematical reason | repair | regression | effect on earlier claims |
|---|---|---|---|---|---|
| C-1 | Scalar certificate v1 accepted the forged root 13/3 for `param-063` (true 88/21) | an INFEASIBLE_WINDOW coverage item was "checked" at its left end and midpoint only, but relaxation feasibility can change inside a forcing regime (energetic zero crossings) | sampled exclusion removed; every item needs a sufficient argument (FLOOR, piecewise-constant BUDGET, DEMAND on a threshold-free piece, RIGHT_END_MONOTONE through upward closure, or the full-scan reference for the root's left neighbourhood) | `test_false_13_3_scalar_certificate_rejected_and_88_21_root_certified` | the 88/21 root was always correct; only the checker was unsound. r2: 120/120 genuine certificates verify (17 use the full-scan fallback); 604/604 mutations rejected |
| C-2 | Scalar certificates did not bind the model and query fully | the claim depends on masses, budgets, capacities, demands, dispatch, level, ray | v2 binds every field; scalar certificates refuse expected/mean queries | same test (cross-objective query rejected); corruption `NON_SCALAR_QUERY_SCOPE` | none on values |
| C-3 | Reference D under LOCAL_COMPLETION_EVENT enumerated only required identities | an optional noninformative identity creates its own completion epoch, hence a dispatch opportunity; witness W22: claimed 12, verified policy 11 | LOCAL_COMPLETION_EVENT enumerates every legal identity; TIMED keeps the required union (removal lemma plus left-shift lemma) | `test_strict_local_event_optional_action_counterexample` | on the 140 retained models (35 local-event) no value changed (`repair_flexible`: robust 0, expected 0 changed); the retained population did not exercise the mechanism |
| C-4 | Weighted-affine and lexicographic objectives were minimized per subtree | `max_w T_w + λE[c]` does not decompose over children (W28: 34/3 claimed, 32/3 verified; lex (10,4/3) vs (10,2/3)) | these objectives are refused by the per-subtree reference and computed exactly from the nondominated (worst completion, expected charge) frontier | `test_weighted_affine_and_lexicographic_reference_counterexamples` | Phase 2 published no affine/lex optimum as a headline; the 140 rows now report `flexible_affine_status = UNSUPPORTED` |
| C-5 | X5 reported EXACT_CLOSURE after an ε = 10⁻⁹ nudge | a positive-width bracket is not equality | the exact Theorem-P ray root gives an attained upper point and a valid non-strict cut; statuses EXACT_ATTAINED / CERTIFIED_RATIONAL_BRACKET / STALLED_WITH_VALID_LOWER_BOUND / COVER_LIMIT | `test_x5_exactness_status_correction` | 183 fresh models: retained 149 EXACT_ATTAINED, 12 EXACT_CLOSURE, 22 STALLED → repaired 170 EXACT_ATTAINED, 9 CERTIFIED_RATIONAL_BRACKET, 4 COVER_LIMIT |
| C-6 | `coordinate_lift` set a coordinate to +∞ after testing only a finite horizon | finite infeasibility does not imply infeasibility with an unbounded coordinate | the infinite coordinate is tested explicitly; if `R(U, U_w = ∞)` is feasible, the verified finite horizon is used | `test_x5_finite_to_infinite_inference_controls` | r2: the branch fired on 0 of 183 fresh models; no concrete invalid bound was ever produced (the concern was potential) |
| C-7 | X6 labelled EXACT_CELLS even when inner X5 calls stalled | an exact enumeration of cells is not exact optimization when inner problems are bracketed | `CELLS_ENUMERATED` plus `X6_exact`, true only if every inner X5 attained | same X5 test (scope assertion) | r2: X6_exact on 95 of 183 |
| C-8 | Historical verifier accepted a forged exact interval for `pub-heldout-010` (L raised to U = 47856/11 > known 4065) | a valid lower bound cannot exceed a valid known optimum | L must equal the maximum of its recorded sources; `L ≤ O ≤ U`; exact intervals need `L = U (= O)`; consistency with the exact original reference | `test_historical_false_exactness_rejected`; corruption `FALSE_EXACT_PHYSICAL_INTERVAL` | 348/348 genuine records re-verify; forged record rejected (`LOWER_ENDPOINT_NOT_DERIVED_FROM_RECORDED_SOURCES`) |
| C-9 | Scalar checker accepted a correct root with a false exclusion reason | the reason of a coverage item was not itself checked | the stated reason (DEMAND_EXCEEDS_CAPACITY / INFEASIBLE_WINDOW / WINDOW_EMPTY) is re-checked at the item's left end | corruption `CORRECT_ROOT_FALSE_EXCLUSION_PROOF` | none on values |
| C-10 | `charge_cells` (X6) read the inner X5 status of the *previous* cell when the inner call exhausted its budget; with no previous cell the code crashed (found in pilot run r1, model `broad-terminal-078`) | a stale INFEASIBLE_RELAXATION status skipped the cell, so X6 could be overstated | the cell falls back to its valid relaxed bound with status `INNER_BUDGET`; `X6_exact = false`; diagnostics count `c10_inner_budget` and `c10_stale_skip_cells` | audit A check "C-10"; r2 counts | r2 repair_fresh: 2 inner-budget cells, **0** cells that the Phase 2 code would have skipped. No retained Phase 2 X6 is known to be affected. The pilot run r1 was stopped and superseded (DEVELOPMENT_LOG.md) |

## X6 changes on the 183 fresh models (C-5 … C-7, C-10 together)

- **Changed X6 vs Phase 2:** 19 models.
- **Increased:** 16 models. The exact ray root replaces a binary-fraction bisection value.
- **Decreased:** 3 models (`fresh-terminal-05`, `fresh-sparse-06`, `fresh-forced_acquisition-02`).
  - On all three the repaired X5 stops at `COVER_LIMIT`, where Phase 2 continued with bisection lifts.
  - The Phase 2 values stay below the retained upper bounds (97/7, 494/75, 35/6), so there is no evidence that they
    were invalid. The repaired procedure is simply weaker on these three models.
  - Both values are retained.

## Historical incremental counts (task Sections 38–42)

All counts were reconstructed from record identities; see HISTORICAL_RECONCILIATION.md. Every number stated by the
independent planner was reproduced exactly.
