# Objective contract repair (Gate A)

## Defect (Additional Phase 1)

`capacity_certificate.relaxation` accepted `offset`/`slope` fields on
**expected** queries. It forwarded them into the intermediate robust frontier
used by the expected lift, and then read the returned *shifted affine scalar*
as if it were a physical maximum completion.

Preserved counterexample:
`counterexamples/expected_offset_53_vs_3_pre_repair.json` (copied into each run
directory). It concerns `shared-information-0` with the expected objective:

| Query | Pre-repair "lower bound" |
|---|---|
| no offset | 3 |
| offset −100 | **53** (intermediate robust value 104) |

A verified feasible policy has expected objective **3**. The value 53 was
therefore not a valid lower bound. The status label still said
`LOWER_BOUND_VERIFIED`.

## Repair

There is now one contract module, `capacity_objective.py` (version
`capacity-objective-v2`).

* `validate(query, model)` is the only way a query enters any route. It enforces:
  * the allowed fields are only `objective`, `offset` and `slope`, and `None`
    means absent;
  * `expected` and `mean` **reject** any offset or slope;
  * scalar modes (`robust`, `affine_charge`, `lex`) default to offset 0 and
    slope 1, and require exact rationals, positive slopes and length `m`;
  * the model's penalty and masses are validated.
* `evaluate(objective, model, completion, spend)` is the only evaluator. It is
  used by bounds, certificates and replay, by `causal_capacity.verify_policy`
  through `capacity_bounds.objective`, and by the Phase 2 references.
* `common_robust(model)` returns the canonical offset-0, slope-1 objective. It is
  the only scalar objective that expected lifts may use: `relaxation`,
  `capacity_expected.hierarchy` X2/X3 and the realization guidance.
* Certificates bind `objective_identity()`. Interval certificates have version
  `capacity-interval-v2`, and scalar certificates carry an `objective` field. A
  certificate issued for one objective is rejected for another. This is
  regression check `route_consistency` and Audit H
  `interval_objective_identity` / `scalar_other_objective`.

## Verification

* **Corruption tests** (`tests/parsec_vl/test_capacity_phase2.py`, regression
  stage, Audit A): seven corruptions are rejected in the regression stage and
  five fresh ones in the audit:
  * expected with offsets;
  * mean with slopes;
  * wrong length;
  * zero or negative slope;
  * float offset;
  * unknown field;
  * unknown mode.
* **Route consistency for all five modes** (regression stage, `check =
  route_consistency`): replay value = evaluator value, lower ≤ replay, the
  certificate is issued and verified, and cross-objective verification is
  rejected.
* **Symbolic V10:** the scalar value of a point on the ray equals the replay
  evaluation of its completion vector. UNSAT for the negation with three slope
  vectors.
* **Post-repair behaviour:** an expected query with offsets is rejected
  (`ObjectiveContractError`). The plain expected relaxation returns a value at
  most 3 on `shared-information-0` (test
  `test_expected_relaxation_never_uses_offsets_as_completion`).

## Scope of the repair

All public verification routes were audited:
* `lower_bounds`;
* `optimize_floors`;
* `resource_frontier`;
* `relaxation`;
* `issue` and `verify_interval_certificate`;
* `verify_policy`;
* the CLI `bounds`, `certify` and `check-certificate` actions;
* the Phase 2 hierarchy, parametric solver and certificates.

No Phase 1 stored result is rewritten. The defect is recorded as a correction,
and the counterexample is kept.
