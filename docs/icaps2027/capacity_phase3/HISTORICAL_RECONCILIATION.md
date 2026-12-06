# Historical evidence reconciliation (task Sections 36–42, 197)

**Sources:**

- the retained Phase 2 records `additional-phase2-20261205-r3/historical-reconciliation/results.json`, 348 records;
- re-verified by the repaired verifier (C-8) in r2 stage `repair_history`;
- counts reconstructed from record identities by `scripts/capacity3_manifests.py` (`audits/historical_counts.json`).

## Verifier contract (repaired)

For each record the verifier enforces:

- the original model fingerprint and the original query fingerprint;
- `L ≤ U`;
- `L` equals the maximum of its recorded lower-bound sources (capacity relaxation, retained archive lower bound,
  exact original reference);
- if an exact original reference exists: `L ≤ ref ≤ U` and `ref = O` when `O` is known;
- if `O` is known: `L ≤ O ≤ U`;
- exact intervals require `L = U`, and `= O` when `O` is known;
- an optimum-attaining policy must replay to `O`.

Status flags are never trusted on their own.

- 348/348 genuine records verify.
- The forged `pub-heldout-010` record (`L := U = 47856/11 > O = 4065`, marked exact) is rejected with
  `LOWER_ENDPOINT_NOT_DERIVED_FROM_RECORDED_SOURCES`.
- Rehashed variants are rejected by the corruption suite (`FALSE_EXACT_PHYSICAL_INTERVAL`,
  `WRONG_HISTORICAL_KNOWN_OPTIMUM`).

## Reconstructed counts (all match the independent planner)

| quantity | count | identity basis |
|---|---:|---|
| records | 348 | heldout 240, larger 60, fresh 48 |
| matching stored intervals, Phase 1 | 188 | `phase1_stored_interval_exact` |
| matching stored intervals, Phase 2 | 291 | `stored_interval_exact` |
| increase | 103 | 0 lost |
| new-certificate flags (vs older provenance) | 149 | `new_certificate_of_known_optimum` |
| … already matching in Phase 1 | 47 | |
| … newly matching known-optimum intervals | 102 | |
| newly established optima vs older baseline | 4 | `closeout-fresh-027`, `pub-larger-001`, `pub-larger-009`, `pub-larger-039` |
| … genuinely new vs the Additional Phase 1 delivery | **1** | `closeout-fresh-027` (`OPT = 14969/4`, previous lower `14689/4`, improvement 70 by exact re-derivation) |
| previously known values | 295 | `previously_known_optimum` |
| total known-value classifications | 299 | 295 + the 4 newly established rows |
| archive-provenance-only known values | 8 | known but not matching; not independently re-established |
| records without an established exact value | 49 | 348 − 299; the stored `known_optimal_value` field is empty on 53 records, of which 4 are the newly established rows |
| positive-width stored intervals | 57 | |
| lower endpoints raised by the exact original reference | 6 | closeout-fresh-003, -010, -018, -019, -027, -041 |
| larger cohort matching | 35 / 60 | |

## Phase 3 evaluation of the 57 positive-width intervals (stage `historical`)

Every positive-width interval is evaluated with the Phase 3 hierarchy in fast mode: levels A, B, D, E plus X10; no
pair cuts. The result is compared with the strongest *reconciled* lower bound, never with a weaker historical
baseline. Results are in REPORT §R and table T11.
