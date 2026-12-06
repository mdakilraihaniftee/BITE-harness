# Final benchmark and evidence reconciliation (Sections 96–102)

Every number here is read from `R4/FINAL_NUMBERS_FREEZE.json`, where R4 = `outputs/parsec_vl/icaps2027-capacity/additional-phase4-20261205-r1`. That file is regenerated from raw rows by `scripts/capacity4_analysis.py`. Audit group G checks that the regeneration is identical.

## 1. Confirmatory populations: Phase 4 versus Phase 3 r2

| Quantity | Phase 3 r2 | Phase 4 | Source field |
|---|---|---|---|
| Records attempted (tiny 100, interaction 144, broad 80) | 324 | 324 | `confirmatory_comparison.attempted` |
| Records evaluated with an exact original reference | 318 | 318 | `headline.evaluated` |
| Unsupported (broad, INFORMATION_EVENT / public releases) | 6 | 6 | `broad.unsupported` |
| Arm values identical field by field (expected, robust, X6, X7, LD, LE, X9, X10, X11, B4, LB, robust root, robust X11) | — | 318 / 318 on every field | `confirmatory_comparison.identical_by_field` |
| Records identical except for a status label (the 6 unsupported) | — | 6 | `status_only` |
| Field differences | — | **0** | `differences` |
| Aggregates (all, tiny, int, broad, sampled, structured, dedup, robust) | — | identical to r2 | `aggregate_identical_to_r2` |

The cut aggregate is the only one flagged not identical. Phase 4 adds the counters `invalid`, `limit` and `rejected` (all 0). The cut counts on the shared keys are identical: 479 generated, 479 confirmed.

**Conclusion.** The P0 repairs C-13…C-18 changed no confirmatory value. This was expected, because:
- the producer never emitted DEADLINE outside M_w;
- the pipeline converted only PRESENT/INFEASIBLE;
- `validate_cut` used `forbid`, never `require`;
- the engine and checker used per-source forcing.

## 2. Deduplication (Section 100)

| Quantity | Value |
|---|---|
| Evaluated records | 318 |
| Numerically distinct models (names stripped) | **313** |
| Duplicate group | 1 group of 6: broad-compulsory-011/023/035/047/059/071 |
| Labelled structural signatures | **183** |

The paper must say "318 records, 313 numerically distinct models" and must not count duplicates as new structural examples.

## 3. Headline relaxation-gap results (confirmatory, 318 records)

Old gap means X6 < OPT, where X6 is the strongest Phase 2 relaxation. "Material" means a gap reduction of at least 50% (preregistered).

| Arm | Strictly above X6 | Closed (= OPT) | Closed or material |
|---|---|---|---|
| X7 (structural conditioned forcing, cuts only) | 29 | 24 | 29 |
| X9 = LE (relaxation + certified cuts, level E) | 77 | 50 | 68 |
| X11 = max(X9, X10, ...) | 91 | 74 | 88 |

- Old X6 gaps: **106**.
- X11: 74 closed, 14 material but not closed (88 closed or material, 44/53 of the gaps), 3 reduced, 15 unchanged.
- **Bounds above an exact optimum: 0.**

### Sampled versus structured cohorts

| Cohort | Records | Gaps | X7 closed | X9 closed or material | X11 closed | X11 closed or material |
|---|---|---|---|---|---|---|
| Sampled (random generator) | 124 | 13 | 10 | 13 | 13 | 13 |
| Structured (designed families) | 194 | 93 | 14 | 55 | 61 | 75 |

Most gaps (93 of 106) come from the designed families. The sampled cohort has few gaps (13 of 124), so it supports generalization only weakly. All 13 sampled gaps close under X9.

### Per-family (structured cohort and broad topologies)

The families with gaps are listed below. Gap-free families:
- competing_chains;
- the broad topologies independent, chain, fork_join, shared_prefix, deep, wide, dense, sparse, multi_resource and compulsory.

| Family | n | Gaps | X11 closed | X11 closed or material | X9 closed or material |
|---|---|---|---|---|---|
| tiny (unlabelled) | 100 | 35 | 25 | 31 | 27 |
| blocked_observation | 9 | 6 | 5 | 5 | 3 |
| overlapping_private | 9 | 8 | 3 | 4 | 2 |
| multi_distinguishing | 9 | 5 | 2 | 3 | 1 |
| high_demand_mandatory | 9 | 5 | 3 | 5 | 4 |
| tight_private | 9 | 5 | 4 | 4 | 2 |
| forced_purchase | 9 | 5 | 5 | 5 | 5 |
| cost_magnitude | 9 | 5 | 4 | 5 | 5 |
| binding_budget | 9 | 5 | 2 | 3 | 2 |
| actor_budget | 9 | 5 | 3 | 4 | 2 |
| sufficiency_change | 9 | 4 | 3 | 3 | 3 |
| progressive_stages | 9 | 3 | 2 | 2 | 1 |
| common_commitment | 9 | 3 | 3 | 3 | 3 |
| optional_dispatch | 9 | 3 | 3 | 3 | 2 |
| shared_vs_dedicated | 9 | 2 | 1 | 1 | 1 |
| timing_dependent | 9 | 2 | 1 | 2 | 0 |
| broad terminal | 7 | 5 | 5 | 5 | 5 |

(Source: `aggregate.families`.)

### Baselines (Section 98)

| Comparison | Value |
|---|---|
| X10 (generic scenario grouping) strictly above LE | 30 of 165 grouped models |
| LE strictly above X10 | 20 of 165 |
| LE strictly above B4 (≥ 3 worlds) | 28 of 165 |
| B4 strictly above LE | 14 of 165 |
| Improvements of X11 over X9 that need grouping | 88 − 68 = **20** |

Generic scenario grouping is stronger than the new mechanism on more models than the reverse. The two are complementary, and neither dominates.

## 4. Robust objective

- Old robust gaps: 38.
- Strictly improved: 13.
- Closed: 13.

## 5. Retrospective Phase 2 gaps (flexible population, 140 records)

### 29 substantive gaps (`gap_groups.substantive`)

| Class | Count | First improving arm |
|---|---|---|
| CLOSED | 20 | X7 12, X10 7, LB 1 |
| MATERIAL | 1 | LA (flex-084; see the caveat below) |
| REDUCED | 1 | X10 (flex-079: 25/4 vs 6 → 97/16) |
| UNCHANGED | 7 | — (flex-003, 027, 034, 043, 070, 083, 106) |

Further details:
- Closed or material only when X10 is included: 8 (flex-005, 019, 023, 113, 119, 127, 131, 139).
- Diagnoses (multi-label): ACQUISITION_UNDERESTIMATE_AT_RELAXED_POINT 15, CONDITIONED_FORCING_RECOVERS_PART 12, DEADLINE_INFEASIBLE_AT_RELAXED_POINT 9, LOCAL_EVENT_RESTRICTION 4, POINT_ACHIEVABLE_TRADEOFF_ELSEWHERE 3.
- **Mechanism-specific closures: 12.** X7 is the first arm that closes the gap.
- All 12 lie in the `deep` generator family: flexible IDs ≡ 4 (mod 12), the generator's `FAMILIES[i % 12]`.
- The concentration reported in Phase 3 **remains**.

**Caveat found in Phase 4 (evidence accounting; frozen classification retained).**
- flex-084 (OPT 17/3) has an X6 value below 17/3 by only **1.16 × 10⁻¹⁸**. It is a binary-float residual of the Phase 2 relaxation, stored as a dyadic rational.
- X11 halves this residual, so the preregistered 50% rule labels it MATERIAL.
- It is not a substantive gap.
- The accurate reporting is: **28 substantive gaps plus one numerical-artifact gap**; 20 closed, 1 reduced (flex-079), 7 unchanged.
- The frozen class is not altered. The paper should use the accurate reporting or footnote the artifact (handoff H-12).

### 10 numerical residuals (`gap_groups.residual`)

flex-001, 013, 015, 036, 048, 049, 051, 060, 072 and 120 each had a stored Phase 2 X6 value that was a dyadic rational a few ULPs below OPT. Exact recomputation gives X6 = OPT. They are classified NO_OLD_GAP (diagnosis POINT_ACHIEVABLE_TRADEOFF_ELSEWHERE) and are not counted as gaps or closures.

### 6 robust gaps (`gap_groups.robust`)

1 closed (flex-131, robust gap 1/2 → 0), 1 reduced, 4 unchanged.

## 6. Analytical witnesses and development

- Witnesses: 29/29 exact.
- 12 positive X6 gaps: 11 closed, 1 unchanged.
- 131 certificates verified; 24 cuts confirmed.
- W01: X6 = 6 < OPT = LD = LE = 19/3, the frontier at 10 λ-values agrees with the closed form.
- Development population: 48 records, 19 gaps, 13 closed. Used for development only, never as confirmatory evidence.

## 7. Historical (348 records; 57 open intervals)

See `FINAL_HISTORICAL_RECONCILIATION.md`.

| Quantity | Value |
|---|---|
| Records with policy replayed | 348 / 348 |
| Records with a known optimal value | 295 |
| Matching original intervals | 291 |
| Reproduced by the exact original reference | 251 |
| Known value with archive provenance only | 8 |
| Unresolved (no exact value) | 49 |
| Records without a known value | 53 |
| Positive-width (open) intervals | 57 |
| Open intervals attempted / evaluated | 57 / 57 (0 process limits; the 6 formerly limited records now evaluate) |
| Lower-bound improvements | 1 (closeout-fresh-031: 35449/7 → 35494/7; upper bound 39947/7; ≈ 1.0% of the width; not material) |
| Intervals closed / new optima | 0 / 0 |
| Violations | 0 |

## 8. External: PSPLIB j30 overlays

| Quantity | Value |
|---|---|
| Rows (48 phase1_overlay + 48 shared_overlay) | 96 / 96 accounted |
| Error rows | 0 (Phase 3: 2 C-12 rows, now repaired) |
| Improvement over the strongest retained Phase 2 lower bound | **0 / 96** |
| Root-bound improvements (level E over the uncapacitated root) | 22 |
| Level E beyond level B | 8 |
| Bounds above a retained upper bound or deterministic optimum | 0 |

## 9. Scaling

| Quantity | Value |
|---|---|
| Layouts attempted / completed | 18 / 18 (no process limits) |
| Certificates verified | 727 / 727 (97 also present in r2 + 630 from scale3-deep-64-32-2-2, which r2 lost to the process budget) |
| deep-64-32-2-2 | implications in 1,903 s; master returned MASTER_NODE_LIMIT at 1,021 s with the valid root bound |
| Longest cut loop | scale3-blocks-64-128-4-2: 1,173.6 s (r2: 1,175.9 s); one non-interruptible oracle call took 1,113 s (`RUNTIME_LIMIT_REPAIR.md`) |

## 10. Timing interpretation (Section 101)

- Phase 4 per-record times are about 2–3× Phase 3 because of the added checks (for example, flexible median 0.36 s versus 0.04 s).
- No speed advantage is claimed. The pipeline is a certified lower-bounding method, not an accelerator.
- Timing is never reported as acquisition evidence.
