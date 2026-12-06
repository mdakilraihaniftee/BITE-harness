# Reproduction and repair of the Phase 3 diagnostic counterexamples (Sections 4–30)

**Sources**
- The independent diagnostic archives `additional-phase3-20261205-r2/diagnostics_phase2/` and `diagnostics_phase3/` (read-only; not modified).
- Frozen-code reproduction: `R4/counterexamples/phase3_frozen_counterexamples.json`. This was produced from the Phase 3 source *before* any Phase 4 edit, using the supplied `counterexamples.py` constructions.
- Repaired outcomes: `R4/counterexamples/results.json` (stage `counterexamples`, Phase 4 source).
- Live re-execution: audit group B (`R4/audits/audit.json`) and the standalone core (`scripts/capacity4_core.py`).

R4 = `outputs/parsec_vl/icaps2027-capacity/additional-phase4-20261205-r1`.

## Summary

| # | Construction (diagnostics_phase3) | Frozen Phase 3 code | Phase 4 code | Correction |
|---|---|---|---|---|
| 1 | DEADLINE rule fired on a PRESENT fact without mandatory membership. Result: a forged infeasibility certificate at the feasible query D = (3, 2). | `JOINT_DEADLINE_CHARGE_CONFLICT_VERIFIED`, although an original policy meets D (replay: completions (3, 2), objective 7/2, `ORIGINAL_OBJECTIVE_VERIFIED`) | `REJECTED: DEADLINE_REQUIRES_MANDATORY_MEMBERSHIP` | C-13 |
| 2 | `from_certificate` treated every non-INFEASIBLE target as an acquisition. Result: a genuine conditional EARLIEST certificate became an unconditional purchase cut. | master value 13/2 > original optimum 11/2 | `REJECTED: CONVERSION_UNSUPPORTED_TARGET:EARLIEST`; master with valid cuts 11/2 = original 11/2 | C-14 |
| 3 | `require=` of an optional identity was omitted from the default action universe. | `INFEASIBLE_PROVEN` | `OPTIMAL`, value 1, action universe `ALL_LEGAL` | C-15 |
| 4 | A7: a zero-duration operation. | rejected by the inherited validator (`INVALID_WORLD_FIELDS`); the documentation wrongly said "unenforced" | rejected (`INVALID_WORLD_FIELDS`). Independent `require_positive_durations` added at the engine, checker, reference and master, plus an ORDER-local assertion | C-16 |
| 5 | INFORMATION_EVENT was accepted by the engine and checker, despite scope documentation saying unsupported. | certificate verified; scope undocumented | Outcome B. The engine and checker deductions remain valid as *necessary* deductions, because every INFORMATION_EVENT policy is a TIMED policy. The exact reference and the flexible reference return `UNSUPPORTED`. | C-17 |

The first two items are soundness defects of the *verification and API layer*. Neither corrupted a frozen numerical row:
- The pipeline only ever converted PRESENT and INFEASIBLE certificates.
- The producer emits DEADLINE steps only for mandatory identities.

Evidence that the frozen rows were not corrupted:
- Every confirmatory arm value in the Phase 4 rerun equals the Phase 3 r2 value, recomputed field by field (audit group E).
- The 636 strict-below SMT queries are all UNSAT again (stage `smt_strict`).

## 1. DEADLINE without mandatory membership (C-13)

- **Repair** (`capacity_conditioned_check.py`). The DEADLINE branch now begins with `if o not in g.worlds[w].required: raise ValueError("DEADLINE_REQUIRES_MANDATORY_MEMBERSHIP")`.
  - A PRESENT fact (an identity that is *paid*) does not imply that the identity must *complete* by the deadline. Only mandatory identities carry a completion requirement.
- **Controls.** `capacity_phase4_checks.deadline_controls`: 10 rows, all as expected.
  - Accepted as genuine: the DEADLINE certificate for a mandatory identity (row 1) and the one for a necessary predecessor (row 4).
  - Rejected forgeries:
    - an optional identity with no relevance to the deadline (row 2);
    - acquisition combined with a false deadline (row 8);
    - a rehashed false infeasibility proof (row 9);
    - the deadline of another world (row 7).
  - At the boundary, false infeasibility claims at zero slack and at "finishes exactly at the deadline" are rejected (rows 5–6).
  - The forced speculative identity is consistent after the deadline (row 3).
  - A feasible original policy contradicts the forgery, and the forgery is rejected (row 10).
- **Symbolic.** The checks `deadline-requires-mandatory` (SAT: an original policy meets D with the optional identity unfinished) and `zero-slack-feasible` (SAT) / `below-zero-slack-infeasible` (UNSAT) are in `R4/symbolic4/results.json`.

## 2. Certificate-to-cut conversion (C-14)

- **Repair** (`capacity_joint_master.from_certificate`).
  - Only `PRESENT → IMPLICATION` (scope `CONDITIONED_ACQUISITION_NECESSITY_VERIFIED`) and `INFEASIBLE → CONFLICT` (scope `JOINT_DEADLINE_CHARGE_CONFLICT_VERIFIED`) are converted.
  - The certificate's scope, interface, query, core (no duplicates, in range, finite) and target are each validated before a cut is produced.
- **Regression.** `master_regression`, 3 rows:
  - the normal master equals OPT = 11/2;
  - the frozen cut would give 13/2;
  - the converter rejects EARLIEST.
- **Conversion matrix.** 45 rows, all as expected: kind × scope × interface × query × core × target perturbations.
- **Why 13/2 was invalid.** SMT (symbolic check `frozen-cut-bound-13/2-exceeds-optimum`): an original policy with expected objective below 13/2 exists. No original policy is below 11/2 (`optimum-11/2-not-undercut` UNSAT).

## 3. Required optional identities (C-15)

- **Repair** (`capacity_joint_reference.search`).
  - `require` means *acquisition* (the identity is paid, i.e. launched), not completion.
  - When a required pair lies outside the mandatory set M_w, the action universe widens to `ALL_LEGAL`.
  - `done()` additionally demands that query-required identities have launched.
  - A pair that is both required and forbidden returns `INFEASIBLE_PROVEN` with reason `REQUIRED_AND_FORBIDDEN_SAME_PAIR`.
- **Controls.** `reference_controls`: 16 rows, all as expected (`27-required-optional`: OPTIMAL 1, ALL_LEGAL, completion 2).

## 4. A7 (C-16)

The frozen code already rejected zero durations, through the inherited `BackboneModel.errors()`. The defect was in the ledger, which said otherwise. Phase 4:
- corrects the ledger;
- adds independent guards, so that entry points which skip `validate()` still enforce A7 (`semantic_controls`, 7 rows).

## 5. INFORMATION_EVENT dispatch (C-17, Outcome B)

**Argument** (also in `capacity_semantics.py`).
- Under the original replay, an INFORMATION_EVENT policy may dispatch after time 0 only at completions, information events or common releases.
- A TIMED policy may dispatch at any time, under the same observation-before-dispatch convention.
- Hence every INFORMATION_EVENT policy is a TIMED policy of the same model.
- Every conditioned deduction holds for all TIMED policies meeting the query. It therefore holds for all INFORMATION_EVENT policies; it may be weaker, but it is valid.

**Status.**
- The exact references and the original-policy constructions are not proved for INFORMATION_EVENT. They return `UNSUPPORTED`.
- `capacity_semantics.CAPABILITIES` records the disposition for each interface.

## Retained Phase 3 numbers (unaffected)

The Phase 3 diagnostics reproduced the following. Each is re-established in Phase 4 from raw rows:
- 318/318 expected and robust values;
- 636 strict-below SMT queries UNSAT;
- 29 witnesses / 88 checks;
- 88 corruption rows = 70 rejected attacks + 18 accepted controls.

See FINAL_BENCHMARK_RECONCILIATION.md for the deduplication counts:
- 313 numerically distinct records (one sixfold duplicate);
- 183 labelled structural signatures (a labelled key, not canonical isomorphism).
