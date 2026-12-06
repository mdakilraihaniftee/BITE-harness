# Gap diagnosis: retained Phase 2 expected gaps (Population C; task Sections 43–50)

**Evidence:** run `additional-phase3-20261205-r2`, stage `gaps` (40 rows; all 40 evaluated with an exact original
expected optimum). Table T04 and `gaps/results.json`.

## Groups (fixed before evaluation in `preregistration.json → retrospective`)

| group | ids | meaning |
|---|---:|---|
| substantive | 29 | Phase 2 `X6 < OPT` by more than a bisection residue |
| residual | 10 | Phase 2 binary-fraction X6 within `10⁻¹²` of OPT (bisection residue) |
| robust | 6 | retained robust gaps `OPT_rob − W3/root > 0` (5 overlap the substantive group) |

**Baseline.** Gap classes are computed against the *repaired* X6 (C-5…C-10), not against the retained Phase 2 value.
The repaired X6 is never weaker on these 40 rows, so the baseline is the stricter one.

## Outcome (exact rational classes; material criterion `(g_old − g_new)/g_old ≥ 1/2`)

Substantive group, 29 gaps:

| class | count | ids |
|---|---:|---|
| CLOSED | 20 | X7 (12): flex-004, -016, -028, -040, -052, -064, -076, -088, -100, -112, -124, -136. X10 (8): flex-005, -019, -023, -113, -119, -127, -139, and flex-131 (its first improving arm is LB, which reduces the gap from 5/12 to 1/3; X10 then closes it) |
| MATERIAL | 1 | flex-084 (see the note below) |
| REDUCED | 1 | flex-079 (`6 → 97/16`, OPT `25/4`; group arm) |
| UNCHANGED | 7 | flex-003, -027, -034, -043, -070, -083, -106 |

- **Residual group.** All 10 rows are NO_OLD_GAP after repair. The repaired X5 ray root removes the bisection residue
  (C-5).
- **Robust group.** flex-131 is closed (`1/2 → 0`; robust X11 = 7 = OPT_rob). The other 5 robust gaps are unchanged.
  The robust Phase 3 path adds only the conditioned engine at the robust root, with no charge coupling, so robust
  gaps that come from packing are outside its reach.
- **Relaxation-only count.** Restricted to relaxations that need no original reference call (`max(X6, X9)`), the
  substantive outcome is 12 CLOSED, 1 MATERIAL, 1 REDUCED and 15 UNCHANGED. The 8 closures by X10 depend on exact
  original optimization over world groups of size ≤ 4 (SCENARIO_GROUP_BOUNDS.md).

**Note on flex-084.**

- The retained Phase 2 value was 5, against OPT = 17/3.
- The repaired X5 already returns a certified rational bracket whose lower end lies `1.2·10⁻¹⁸` below 17/3.
- Level A then halves that residue, which formally meets the material criterion.
- Scientifically the Phase 2 gap of 2/3 was closed (to within the bracket) by the **C-5 ray-root repair**, not by a
  Phase 3 mechanism. The report counts it as MATERIAL by the frozen rule and states this caveat.

**Structural diversity caveat (Section 167).**

- All 12 X7 closures (flex-004, -016, …, -136, every 12th id) come from **one** sampled topology family of the
  Phase 2 generator: `deep`, at different sizes and seeds.
- On each of them, the level-E necessary charge at the relaxed point rises from 5 to the original least charge 7.
- They therefore show one structural mechanism repeated, not 12 independent structures.
- Independent structural breadth comes from the confirmatory populations instead. There, closed or material gaps
  occur in 15 of the 16 interaction kinds; in broad, only the `terminal` family has gaps.

## Diagnosis at the relaxed point (Sections 46–48)

For each row, the X5 relaxed deadline vector `D` is examined with three exact tools:

1. the original feasibility of `D` (joint reference);
2. the original least expected charge at `D` (FIXED_DEADLINE_CHARGE_REFERENCE.md);
3. the engine's necessary charge at levels A and E.

Classes, from `capacity_phase3_study.diagnosis`:

| class | rule | substantive rows |
|---|---|---:|
| DEADLINE_INFEASIBLE_AT_RELAXED_POINT | no original policy meets `D` | 9 |
| LOCAL_EVENT_RESTRICTION | additionally TIMED-feasible but not feasible under LOCAL_COMPLETION_EVENT dispatch | 4 |
| ACQUISITION_UNDERESTIMATE_AT_RELAXED_POINT | `D` is feasible but the least original charge exceeds the level-A normalized charge | 15 |
| CONDITIONED_FORCING_RECOVERS_PART | additionally the level-E charge exceeds the level-A charge | 12 |
| POINT_ACHIEVABLE_TRADEOFF_ELSEWHERE | `D` is feasible at the normalized charge; the gap comes from the time/charge trade-off at other deadline vectors | 3 |

## Interpretation (answers to Sections 43–50)

1. **The dominant cause is acquisition underestimation.** In 15 of 29 cases the relaxed deadline point is physically
   attainable but only at a higher charge than the normalized relaxation assumes. The capacity-delayed observation
   forces irreversible purchases (W01 mechanism). The conditioned engine recovers part of this in 12 cases, and every
   one of those 12 is CLOSED by X7.
   - The remaining 3 are flex-003, flex-005 and flex-027. On each, the level-E charge at `D` equals the level-A charge
     (8/3, 13/3 and 11/3), while the original least charge is higher (10/3, 17/3 and 13/3).
   - X10 closes flex-005. flex-003 and flex-027 (both LOCAL_COMPLETION_EVENT) stay UNCHANGED.
2. **The second cause is deadline infeasibility.** In 9 cases no original policy meets `D`.
   - Four of these are due to strict local-event dispatch, a contract restriction rather than capacity: flex-019,
     -079, -127 and -139. All four are closed (3) or reduced (1) by X10, because the exact group optimum respects the
     dispatch contract.
   - The other five are TIMED. On four of them the engine finds no contradiction at `D` at either level A or level E:
     flex-034, -070 and -106 (two worlds) and flex-113 (four worlds). The obstruction is a nonpreemptive packing
     interaction that the energetic separator does not detect (compare W25 / N3.4), and no acquisition-forcing
     argument applies. X10 closes flex-113; the other three stay UNCHANGED.
   - The fifth, flex-084, is the upper end of a certified bracket. There the engine does report infeasibility
     (EMPTY_WINDOW), as expected.
3. **Trade-off elsewhere (3 cases).** Here the relaxation optimum is achievable pointwise, and the residual gap comes
   from scenario coupling of charges across worlds. X10 closes two of the three (flex-023, -119). flex-083 stays
   UNCHANGED: its best group bound (73/18) is below X6.
4. **Two rows have no diagnosis: flex-043 and flex-131.** The repaired X5 stopped at COVER_LIMIT on both, so no
   relaxed point `D` exists to examine (status `NO_X5_POINT`). X10 closes flex-131; flex-043 stays UNCHANGED.
   - Totals: 18 relaxed points are original-feasible, 9 are infeasible and 2 are undiagnosed (29).

## Remaining open gaps after Phase 3 (substantive group)

- **Unchanged packing gaps.** flex-034, flex-070 and flex-106 are nonpreemptive packing; flex-083 is a charge
  trade-off that groups miss; flex-043 has no diagnosis.
- **Unchanged acquisition gaps.** flex-003 and flex-027 (local-event dispatch) show acquisition underestimation
  that forcing does not recover.
- **Partially reduced.** flex-079 (REDUCED) and flex-084 (MATERIAL, bisection residue).

These are the targets named in PHASE4_HANDOFF.md. Phase 4 is recommended to **record** them as limitations, not to
develop a new method (FINAL_STOP_DECISION.md).
