# Historical evidence reconciliation (Gate A)

Implementation: `capacity_history.py`, schema `historical-evidence-v2`.
Output: `historical-reconciliation/results.json`, which is copied unchanged into
each Phase 2 run directory and re-verified there by Audit B.

## Problem

Phase 1 labels conflated four different things:
* a known optimal value;
* a verified lower bound;
* a replayed policy upper bound;
* a matching original policy certificate.

The Phase 1 counts were:
* 188 records with matching stored endpoints;
* 95 known-optimum classifications with unequal stored endpoints;
* 65 other positive-width intervals.

That is 283 "known optimum" labels but only 188 matching physical intervals.

## Schema (separated fields)

Each record keeps the following fields apart:
* `original_model_fingerprint`, `original_query_fingerprint`;
* `known_optimal_value`, `known_optimum_provenance`, and
  `known_optimum_verification_status`, which is one of
  `REVERIFIED_BY_EXACT_ORIGINAL_REFERENCE`, `MATCHING_REPLAYED_INTERVAL`,
  `ARCHIVE_PROVENANCE_ONLY` or none;
* `verified_lower_bound`, `lower_bound_components`, `lower_bound_provenance`;
* `verified_policy_upper_bound`, `policy_source`, `policy_fingerprint`,
  `physical_replay_status`;
* `phase1_stored_lower/upper/interval_width/interval_exact`, which are retained
  as recorded;
* `stored_interval_width`, `stored_interval_exact`, computed by endpoint arithmetic;
* `current_policy_attains_known_optimum`, `previously_known_optimum`,
  `newly_established_optimum`, `new_certificate_of_known_optimum`;
* `matching_original_policy_certificate`, `recovered_optimum_attaining_policy`,
  `attaining_policy_starts`.

## Procedure

For every one of the 348 records:

1. Recognize the original instance and fingerprint the model and the query.
2. Replay every archived policy with the authoritative original transition:
   * Phase 1 policies and portfolio;
   * the Phase 2 normal-form "previous" policy;
   * the closeout retained policy.
3. Collect known-value provenance:
   * closeout exact-reference flags;
   * exact bound matches;
   * structural-generalization exact intervals;
   * publication-adopted exact values.
4. Re-derive the optimum with the authoritative exact original event reference.
   The time and state limits apply, and the reference retains its policy. Then
   extract the attaining policy as a start table and replay it independently.
   The objective must equal the reference value.
5. Set `upper` to the best replayed objective and `lower` to the verified lower
   bound. The interval is exact iff `upper = lower` by exact arithmetic.

No attaining policy is fabricated. A policy is "recovered" only when the exact
reference produced it *and* the authoritative replay attains the value.

## Results (endpoint arithmetic)

| Category | Records |
|---|---:|
| exact stored interval after reconciliation | 291 |
| positive-width interval after reconciliation | 57 |
| known optimal value (any provenance) | 295 |
| known value re-verified by the exact original reference | 251 |
| known value supported only by a matching replayed interval | 36 |
| known value supported by archive provenance only | 8 |
| matching original policy certificate | 291 |
| attaining policy recovered by exact re-derivation | 102 |
| new certificate of a previously known optimum | 149 |
| newly established optimum (not previously known) | 4 |

### The 95 mismatching records

These are the Phase 1 `PREVIOUSLY_CERTIFIED_CLOSEOUT_OPTIMUM` records with unequal
stored endpoints.

* **91 are now exact matching intervals.** For each, the exact original
  reference re-derived the optimum and an attaining policy, which the
  authoritative replay confirmed to attain the known value. The weaker stored
  upper bound is replaced by the recovered policy. The Phase 1 stored endpoints
  are kept in `phase1_stored_*`.
* **4 remain positive-width:** `pub-heldout-010`, `-036`, `-078` and `-156`.
  * Their known value is supported by archive provenance only. The exact
    reference did not finish within its limits.
  * No replayable attaining policy is retained.
  * Their known-optimum status is kept, and the positive stored policy interval
    is reported separately.
  * In the Phase 2 historical stage, conflict-guided realization found a better
    replayed policy for `pub-heldout-036`: 68733/10 against 70469/10. The gap
    narrowed from 1215/2 to 4339/10, but it is still not exact.

### The mandatory example `pub-heldout-002`

* Known value `95182/25`, with provenance closeout NA exact reference, exact
  bound match and publication adopted exact.
* Status: `REVERIFIED_BY_EXACT_ORIGINAL_REFERENCE`.
* Phase 1 stored upper `19386/5`, interval width `1748/25 = 69.92`.
* Phase 2 recovered an attaining policy (source `EXACT_REFERENCE_REDERIVATION`).
  Its authoritative replay equals `95182/25`, so the record now carries a
  matching original policy certificate with width 0.
* This is classified as a **new certificate of a previously known optimum**, not
  as a newly established optimum.

### The 65 Phase 1 nonzero-gap records

* 12 now have exact intervals. In 11 of them an attaining policy was recovered;
  the remaining one already had a replayed policy at the lower bound.
* 53 remain open.
* 4 of the 12 values were not previously known. These are the 4 newly
  established optima.

## Audit B

Audit B checks every one of the 348 records with `verify_record`:
* the model and query fingerprints;
* lower ≤ upper;
* the exactness flag equals the endpoint arithmetic;
* a matching certificate implies a stored policy whose authoritative replay
  equals the lower bound;
* the attainment labels;
* "new" never coincides with "previously known";
* re-verification claims match the stored exact reference value.

The result: 348/348 pass. The Phase 2 historical stage found no bound violation
against these records.
