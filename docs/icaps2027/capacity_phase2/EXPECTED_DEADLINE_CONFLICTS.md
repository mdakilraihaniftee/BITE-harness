# Expected deadline-conflict cuts and conflict cores

Implementation: `capacity_expected.py`. Proofs: `EXPECTED_RELAXATION_PROOF.md`.

## Problem with the Phase 1 lift

Phase 1 lifted a certified maximum-completion bound `W` to the expected
objective as `Σ p f + min_w p_w (W − f_w)⁺`. That charges the forced delay to the
cheapest world in the whole support, even when the conflict only involves a few
worlds.

The 53-vs-3 defect (`OBJECTIVE_CONTRACT_REPAIR.md`) arose in that lift. Expected
query offsets were passed into the intermediate robust frontier. The repaired
lift always uses the canonical common robust ray: offset 0, slope 1.

## Conflict provenance and cores

A conflict is a strict cut `OR_{w∈C} T_w > U_w`. Each conflict records:

* **the subset `C` and its root `t*_C`.** Deadlines outside `C` are set to `+∞`,
  so their incidences, windows and floors disappear. The root is the exact scalar
  root along `(t on C, +∞ off C)`.
* **the provenance of the overload at the root.** The fixed query at
  `D^C(t*_C − ε)` reports the world, resource, interval and job contributions.
  Its certificate (`capacity_windows.query(..., certificate=True)`) lists the
  mandatory and the speculatively forced jobs. The forcing incidences can be
  reconstructed from `independent_rows`.
* **the core.** `X3_core` is the subset with the best lift. A subset is used
  only through its own root, which already proves that the remaining deadlines
  alone force the overload. So removing worlds never relies on a serialized
  witness, as Section 65 of the task requires. Validity was checked
  symbolically as V9.

Enumeration covers all nonempty subsets for `m ≤ 6`. For larger `m` it covers
singletons, pairs and the full support.

## Multiple conflicts and disjunctive optimization

* **Overlapping conflicts** are combined exactly by the cover branch-and-bound
  (X4), never by summing penalties.
* **Direct optimization over `closure(F)`** (X5) adds coordinate-lifted cuts
  generated at master points.
* **Retaining the acquisition structure** (X6) is done with threshold cells.

## Strictness

* Cuts are strict. Masters optimize their closure.
* An X5 value with status `EXACT_CLOSURE` is an infimum that may not be attained.
  It is labelled as such and never presented as a feasible policy value.
* `EXACT_ATTAINED` means the master point itself is relaxation-feasible.

## Results (r3)

From `tables/T11_expected_hierarchy`, `T19_witness_split` and
`NUMBERS_FREEZE.json`. Each level is a running maximum.

| Population | Rows | X2>X1 | X3>X2 | X4>X3 | X5>X4 | X6>X5 | X6 > Phase 1 | Closed or tight: Phase 1 → X6 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| development | 48 | 7 | 5 | 3 | 5 | 0 | 9 (2 sampled, 7 structured) | 29 → 31 |
| fresh (held-out) | 183 finite | 26 | 22 | 19 | 12 | 9 | 41 (32 sampled, 9 structured) | 74 → 87 |
| flexible (exact expected optimum known) | 140 | — | — | — | — | — | 24 | tight 90 → 101 |
| historical | 348 | 5 | — | — | — | — | 20 over X1; **0 over the reconciled lower bound** | — |

X5 status on the fresh models:
* 149 `EXACT_ATTAINED`;
* 12 `EXACT_CLOSURE`;
* 22 `STALLED`, where the value is valid but its exactness is unproven;
* 9 relaxation-infeasible.

On the historical cohort, X6 never exceeds the reconciled lower bound, which
already includes exact original references and closeout bounds. This is a
negative result for the historical applicability of the lower-bound side.
