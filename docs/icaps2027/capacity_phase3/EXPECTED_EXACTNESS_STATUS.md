# Exactness status of every expected-objective quantity (task Sections 31–35, 86)

This file separates three things:

- **valid lower bounds**: always claimed;
- **exact optima of a relaxation**: claimed only with an attained point;
- **original optima**: claimed only from an exact original reference or an attained, replayed policy.

## Vocabulary

| quantity | statuses | meaning |
|---|---|---|
| X5 (Phase 2 deadline-conflict cut loop, repaired C-5/C-6) | EXACT_ATTAINED | the relaxation infimum is attained at a deadline vector certified by the Theorem-P ray root |
| | CERTIFIED_RATIONAL_BRACKET | rational `[lower, upper]` with `0 < upper − lower`. Only `lower` is a bound; width reported. `X5_upper` and `X5_bracket_width` are on the direct-relaxation scale (without the mandatory base charge); the reported `X5` adds the base charge, so `X5 ≥ X5_upper − width` |
| | STALLED_WITH_VALID_LOWER_BOUND | the iteration stopped; the value is a valid bound only |
| | COVER_LIMIT | the cover enumeration limit was hit; the value is a valid bound only |
| X6 (threshold-cell charge bound, C-7/C-10) | NO_CHARGE_TERM | `λ = 0` or no discretionary charge: `X6 = X5` |
| | CELLS_ENUMERATED | all cells enumerated. `X6_exact` holds only if every inner X5 is EXACT_ATTAINED |
| | CELL_LIMIT_FALLBACK, TIME_LIMIT_PARTIAL | valid bound, not exact |
| | INNER_BUDGET (cell-level) | the inner X5 exhausted its budget; the cell uses its relaxed bound (C-10) |
| Phase 3 master M0, LA…LE, X7 | MASTER_OPTIMUM / NO_VIOLATED_CUT / TIME_LIMIT | branch and bound is exact for the master defined by the current cuts. The value is the master **infimum**; `attained = false` when it is approached only through open (strict) thresholds |
| X10 | GROUP_BOUND / NOT_APPLICABLE_TWO_WORLDS / NOT_RUN_WORLD_LIMIT / groups at LIMIT skipped | a group whose exact optimum hit the reference limit is dropped from the packing; this is still valid |
| B4 | NO_VIOLATED_CUT; `B4_full_problem` | when `m = 2` the "pair" is the whole problem, so B4 equals OPT whenever the pair reference succeeds. Such rows are **noncomparable** and flagged |

## Observed statuses (r2)

| population | X5 | X6 | LE master | LE attained | X11 = OPT |
|---|---|---|---|---|---|
| fresh Phase 2 held-out (183, repair stage) | 170 EXACT_ATTAINED, 9 BRACKET, 4 COVER_LIMIT | 59 NO_CHARGE, 97 CELLS, 23 CELL_LIMIT, 4 TIME_LIMIT; X6_exact 95 | — | — | — |
| C gaps (40) | 37 / 0 / 1 bracket / 2 COVER_LIMIT | 13 NO_CHARGE, 27 CELLS | 40 NO_VIOLATED_CUT | 38 | 31 |
| E development (48) | 48 EXACT_ATTAINED | 9 / 39 | 48 | 46 | 42 |
| D tiny (100) | 99 / 1 COVER_LIMIT | 9 / 91 | 100 | 96 | 90 |
| F interaction (144) | 144 | 33 / 111 | 144 | 137 | 122 |
| G broad (74 evaluated, 6 unsupported: public releases) | 73 / 1 COVER_LIMIT | 13 / 61 | 73 + 1 TIME_LIMIT | 74 | 74 |

## What is and is not claimed

1. **Validity.** Every X-value is a valid lower bound on the original expected optimum under A1–A9
   (T3.8, T3.9). Against the exact original optimum of every evaluated model there were **0 violations**.
2. **Relaxation exactness.** The master is solved exactly *for its cut set*: M0 reached MASTER_OPTIMUM on every row.
   - The cut loop is not complete. NO_VIOLATED_CUT means the engine generated no further cut at the master point.
     It does not mean the hierarchy's fixed point equals any closed-form relaxation optimum.
   - **No claim is made that LE equals a well-defined "complete" relaxation value.** O3.1 (exactness of LE) is
     refuted.
3. **Original exactness** is stated only where `X11 = OPT` with OPT from the exact original reference:
   - confirmatory: 286 of 318 models;
   - of those, `X6 = OPT` already held on 212 (the NO_OLD_GAP rows).
   - These are instance-level coincidences of a lower bound with an independently computed optimum. They are not a
     theorem about the method.
4. **Infimum versus minimum.** When `attained = false`, the bound is the infimum over open threshold intervals.
   - The value is still a valid lower bound: every policy satisfies the strict side of some cut.
   - It is reported as an infimum.
5. **Closedness of the Phase 2 deadline relaxation (Section 33).** The repaired X5 attains its infimum at the exact
   ray root whenever the root's left neighbourhood is certified (Theorem P, unchanged). The 9 brackets and 4 cover
   limits are the cases where this certification was not reached within limits. No case of a genuinely non-attained
   infimum was identified.
