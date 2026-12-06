# Reference exactness contract (Phase 4; supersedes Phase 3's)

This covers `capacity_joint_reference.search`. It is an exhaustive AND-OR search over causal event policies of the
original physical model:

- shared renewable pools;
- at-most-once launches;
- pathwise vector budgets;
- observation before dispatch;
- nonanticipativity by construction.

Every OPTIMAL value for robust, expected, mean and min_charge is replayed by the independent original verifier,
`causal_capacity.verify_policy`. The reported replay status is `ORIGINAL_POLICY_FEASIBILITY_VERIFIED`.

## Supported-query matrix (Section 29)

| Query | Disposition | Evidence |
|---|---|---|
| Pure robust completion | EXACT within the state/time budget (A9) | 318/318 robust values match the retained optima (frozen recheck) |
| Additive expected objective | EXACT within budget | 318/318 expected |
| Fixed-deadline minimum charge | EXACT within budget | reference_controls 27, 30a–30k |
| Required mandatory identity | SUPPORTED (REQUIRED_UNION; removal and left-shift lemmas) | — |
| Required optional identity | SUPPORTED: switches to ALL_LEGAL; `done` demands launch (C-15) | 27-required-optional: OPTIMAL 1, completion 2, replayed |
| Forbidden identity | SUPPORTED: a common launch in a compatible world is refused | 30f |
| Required and forbidden, same pair | INFEASIBLE_PROVEN without search (`REQUIRED_AND_FORBIDDEN_SAME_PAIR`) | 29 |
| Affine bottleneck | EXACT through max-decomposable robust with offset/slope | — |
| Weighted bottleneck + expected charge | EXACT from the nondominated frontier (`frontier_objectives`) | W28: 32/3 (the false 34/3 is not reintroduced) |
| Lexicographic objective | EXACT from the frontier | W28: (10, 2/3) |
| INFORMATION_EVENT dispatch | UNSUPPORTED (rejected) | 29-information-event-rejected |
| Strict local-event dispatch | EXACT with ALL_LEGAL; optional dispatch-enabling work kept | W22 = 11 (the false 12 is not reintroduced) |
| Public or world-dependent releases | UNSUPPORTED (rejected) | — |

## What `require` means

`require = ((w, i), …)` means **acquisition**. Identity i is launched, and its irreversible charge paid, in some
history compatible with world w.

- It does *not* demand completion by D_w.
- A query-required optional identity does not enter T_w.
- Control 30g/h shows this: X of duration 5 with D = 2 is acquired, and the completion stays 2.

`forbid = ((w, i), …)` means i is never launched in a history compatible with w.

## Why REQUIRED_UNION fails for query-required optional identities

The REQUIRED_UNION action universe rests on a removal lemma: an optional identity can be deleted from any policy
without hurting deadlines or charges. A `require` constraint invalidates that lemma for the identities it names.

Phase 3 kept REQUIRED_UNION and stopped as soon as the mandatory sets were observed. So it returned
INFEASIBLE_PROVEN for H(2, mandatory) + X(1, optional) with require X and D = 2, although launching both at 0 is
legal.

Phase 4 repairs this in two ways:
- if any required pair lies outside its world's M_w, the search uses complete legal-action enumeration;
- `done()` additionally requires every query-required identity of the node's support to have been launched.

Predecessors, guards, adoption, charges, demands and nonanticipativity are kept, because ALL_LEGAL enumerates exactly
the legal launches.

## Targeted controls (Section 30)

All 16 rows pass, and the default and all-action searches agree on status and value.

| Control | Expected | Result |
|---|---|---|
| 27 required optional (single world) | OPTIMAL 1 | OPTIMAL 1, ALL_LEGAL, replayed |
| 30a optional with mandatory predecessor | OPTIMAL 1 | ✓ |
| 30b optional with optional predecessor | OPTIMAL 2 (both acquired) | ✓ |
| 30c required in one world only | OPTIMAL 1/2 (bought after the distinction) | ✓ |
| 30d forces speculative presence elsewhere | OPTIMAL 1/2 (both worlds pay) | ✓ |
| 30e zero-charge required | OPTIMAL 0 | ✓ |
| 30f forbidden predecessor of a required identity | INFEASIBLE_PROVEN | ✓ |
| 30g completion after evidence-ready | OPTIMAL 1, completion 2 | ✓ |
| 30h launch versus completion | launch semantics | ✓ |
| 30i zero-charge dispatch-enabling (W21/W22) | 11 / 11 | ✓ |
| 30j multiple required | OPTIMAL 2 | ✓ |
| 30k pathwise budget excludes the required identity | INFEASIBLE_PROVEN | ✓ |
| 29 required and forbidden | INFEASIBLE_PROVEN | ✓ |
| 31 weighted-affine W28 | 32/3 | ✓ |
| 31 lexicographic W28 | (10, 2/3) | ✓ |
| 29 INFORMATION_EVENT | UNSUPPORTED | ✓ |

## Budgets (C-11)

`seconds`, `max_states` and an optional caller `Budget` are checked cooperatively:
- inside the batch enumeration (once per combination);
- in recursive expansion;
- in frontier combination.

A limit returns `{"status": "LIMIT", "disposition": "TIME_LIMIT" | "WORK_LIMIT"}`, which is never a value.

## Impact on retained evidence

- `validate_cut` uses `forbid` and `slack`, never `require`, so no retained cut verdict depended on C-15.
- The Phase 4 campaign recomputes every reference value with the repaired source. See
  FINAL_BENCHMARK_RECONCILIATION.md.
