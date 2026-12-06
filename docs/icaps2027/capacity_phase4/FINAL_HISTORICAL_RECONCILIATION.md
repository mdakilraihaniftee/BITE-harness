# Final historical reconciliation (Sections 86–90)

**Sources**
- The Phase 2 r3 historical-reconciliation records: 348 rows, `additional-phase2-20261205-r3/historical-reconciliation/results.json`.
- The Phase 4 historical stage: 57 open-interval rows, `R4/historical/results.json`.
- The live verifier: `capacity_history.verify_record`.

Categories are computed by `scripts/capacity4_analysis.py: historical_trust` from recorded fields only. Nothing is relabelled by hand.

## 1. Trust categories (348 records; a record can carry several categories)

| Category | Definition (recorded field) | Records |
|---|---|---|
| ORIGINAL_POLICY_REPLAYED | `physical_replay_status = ORIGINAL_POLICY_FEASIBILITY_VERIFIED` (the archived policy replays feasibly on the original model) | 348 |
| MATCHING_ORIGINAL_INTERVAL | `stored_interval_exact` (lower = replayed upper) | 291 |
| EXACT_REFERENCE_REPRODUCED | `known_optimum_verification_status = REVERIFIED_BY_EXACT_ORIGINAL_REFERENCE` | 251 |
| LOWER_BOUND_RECOMPUTED | `lower_bound_provenance = CAPACITY_RELAXATION` (lower re-derived in Phase 2; the other 100 records retain an archived lower) | 248 |
| SELF_CONTAINED_OPTIMALITY_CERTIFICATE | matching interval **and** recomputed lower (replayed upper = recomputed lower) | 202 |
| KNOWN_VALUE_ARCHIVE_PROVENANCE | `ARCHIVE_PROVENANCE_ONLY` (known value from the archive, not re-derived) | 8 |
| UNRESOLVED | no matching interval and no known optimum | 49 |

**Other counts.**
- 295 records carry a known optimal value; 53 do not.
- 57 records have a positive-width interval. These are the population of the Phase 3 and Phase 4 historical stages.
- Known-optimum verification statuses:
  - 251 REVERIFIED_BY_EXACT_ORIGINAL_REFERENCE;
  - 36 MATCHING_REPLAYED_INTERVAL;
  - 8 ARCHIVE_PROVENANCE_ONLY;
  - 53 none.

**Permitted reading.**
- For 8 records the known value is *archive provenance only*. It must not be described as reproduced.
- "Reproduced" is permitted only for the 251 records whose value the exact original reference re-derived.

## 2. Phase 4 historical stage (57 positive-width records)

| Item | Phase 3 r2 | Phase 4 |
|---|---|---|
| Attempted | 57 | 57 |
| Evaluated | 51 | **57** |
| Externally budget-limited (`LIMIT_EXTERNAL_TASK_BUDGET`) | 6 | **0** |
| Errors | 0 | 0 |
| Lower bound above a verified upper bound or known value | 0 | **0** (recomputed by audit group F) |
| Lower bound improved | 1 (closeout-fresh-031) | 1 (closeout-fresh-031) |
| Interval closed | 0 | 0 |

### 2.1 The six previously limited records (C-11 repair)

These records hit the Phase 3 external per-task process budget (PD-1). Phase 4 changes:
- cooperative budgets inside the cut loop and the group bound;
- a 3,000 s task allowance.

With those changes, all six evaluate, each in at most 140 s.

| Record | Archived lower | Phase 4 X11 | Replayed upper | Improves? |
|---|---|---|---|---|
| pub-larger-006 | 983735/84 | 983735/84 | 256310/21 | no |
| pub-larger-017 | 750859/45 | 750859/45 | 250339/15 | no |
| pub-larger-019 | 149989/12 | 149989/12 | 25047/2 | no |
| pub-larger-028 | 489319/34 | 489319/34 | 247144/17 | no |
| pub-larger-041 | 235436/15 | 235436/15 | 15702 | no |
| pub-larger-052 | 381197/34 | 381197/34 | 194386/17 | no |

The capacity-conditioned arms (X7, LE) equal the archived lower on all six. **No new historical gain** results from evaluating them.

### 2.2 closeout-fresh-031

| Field | Value |
|---|---|
| archived lower = X6 = LA = LB | 35449/7 |
| LD = LE = X7 = X11 | **35494/7** |
| replayed upper | 39947/7 |
| interval width before | 4498/7 |
| gap reduction | 45/4498 ≈ 1.0 % (**not material**; the material rule requires ≥ 50 %) |
| engine | 1 verified implication, 0 conflicts, 0 rejected certificates |

The lower bound rises by 45/7 through one capacity-conditioned acquisition implication. The value is identical in Phase 3 r2 and Phase 4.

## 3. Forgery controls (live)

Each of the following is re-executed by audit group B and by `scripts/capacity4_core.py`:

| Control | Outcome |
|---|---|
| genuine pub-heldout-010 record | ACCEPTED |
| forged exact physical interval (lower set to the replayed upper, marked exact) | REJECTED (`LOWER_ENDPOINT_NOT_DERIVED_FROM_RECORDED_SOURCES`) |
| wrong historical known optimum (+1) | REJECTED |

## 4. Conclusion

- The historical evidence supports the following statements:
  - no Phase 4 bound contradicts any verified record;
  - one non-material lower-bound improvement (closeout-fresh-031);
  - no historical interval is closed.
- It does **not** support any claim of material historical gains.
