# Fixed-deadline minimum original acquisition expenditure

`capacity_joint_reference.search(problem, "min_charge", deadlines=D)` returns the exact minimum of
`Σ_w p_w c(P_w(π))` over original feasible policies with `T_w(π) ≤ D_w`.

- It returns `INFEASIBLE` if no policy meets `D`.
- The minimizing start table is returned and replayed.
- Mode `slack` returns the minimum uniform `s` with `T_w ≤ D_w + s` for all `w`. `forbid=` and `require=` add
  identity-absence and identity-presence constraints.

## Uses

1. **Semantic validation of every engine cut.** Up to 40 per model, in all evaluated populations (`validate_cut`,
   T22).
   - A **conflict** with core `C` and thresholds `θ` is checked by `slack` at `D = θ − 0` on `C` (and `+∞`
     elsewhere). The minimum slack must be `≥ 0`, with equality allowed only for non-strict cuts.
   - An **implication** `premise ⇒ o ∈ P_v` is checked by `search(..., forbid=[(v,o)])` at the premise's deadline
     point, which must be infeasible.
   - Verdicts are CONFIRMED, LIMIT, UNSUPPORTED or INVALID. **No INVALID verdict occurred in r2.**
2. **Objective decomposition in the gap diagnosis** (Population C): the least original charge at the relaxed X5
   deadline vector against the normalized least charge (GAP_DIAGNOSIS.md).
3. **Analytical checks:**
   - W01: `min E[c] = 3` at `(3,4)`, with K forced in B;
   - W01: `min E[c] = 7/3` at `(4,4)`;
   - regression `test_exact_fixed_deadline_acquisition_reference`.

## Limits

The same state and time limits as the joint reference apply. Cut validation is limited to 40 cuts per model.
