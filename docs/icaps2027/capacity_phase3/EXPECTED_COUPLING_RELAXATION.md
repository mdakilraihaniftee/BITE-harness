# T3.8 The Phase 3 expected-objective master (X7–X9) is a necessary relaxation

Implementation:

- `capacity_joint_master.solve`, `cut_loop`, `engine_cuts`, `from_certificate`, `normalized_implications`,
  `phase2_conflicts`, `x5_conflicts`;
- `capacity_phase3_method.expected_bounds`.

## 1. Master problem

**Variables:**

- `T_w`, rational, one per world;
- `z_{w,o} ∈ {0,1}`, one per world and identity.

**Constraints:**

| constraint | form | source |
|---|---|---|
| floors | `T_w ≥ f_w` | Phase 1/2 independent capacity floors |
| mandatory | `z_{w,o} = 1`, `o ∈ M_w` | definition |
| conflicts | `OR_{w∈C} T_w ≥ θ_w` (`>` when strict) | Phase 2 subset-root conflicts, Phase 2 X5 cut vectors, verified engine conflicts (T3.7) |
| implications | `AND_{w∈C} T_w < θ_w` (`≤` when non-strict) `⇒ z_{v,o} = 1` | normalized forcing, verified engine implications (T3.7) |
| budgets | `c(z_w) ≤ β` for every world | model |

**Objective (expected):** `Σ_w p_w T_w + λ Σ_w p_w Σ_o c₁(o) z_{w,o}`.

**Hierarchy:**

- `M0` is the master with Phase 2 inputs only.
- `X7` adds verified *level-D implications* only (no engine conflicts).
- `X8 = LD` and `X9 = LE` add verified level-D, resp. level-E, conflicts and implications in a cut loop.
- `LA`, `LB`, `LC` are the corresponding ablation levels.
- `X11 = max(X6, X9, X10)`.

## 2. Theorem T3.8 (objective preservation)

For every original feasible policy `π`, the point `T_w = T_w(π)`, `z_{w,o} = [o ∈ P_w(π)]` satisfies every master
constraint, and its master objective equals `F(π)`. Hence every master value, optimal or a cut-loop iterate, is
`≤ OPT`.

*Proof.*

- Floors are valid lower bounds on `T_w(π)` (Phase 1/2).
- Mandatory identities are executed.
- Phase 2 conflicts were proved in Phase 2: subset roots and X5 closure vectors are non-strict valid cuts after
  repairs C-5 and C-6.
- Engine conflicts and implications are valid by T3.7, and each was **independently verified** before entering
  the master. `from_certificate` calls the checker and refuses on failure.
- Normalized implications are T3.4 with the normalized separation `SEP0` at `D = ∞`. Indeed, `o ∈ M_w` must start by
  `T_w − tail_w(o)`, so `T_w < δ0(w,v) + tail_w(o)` forces a common launch.
- Budgets hold for every feasible policy.
- The objective is the same affine function of `(T, z)`. Charges are counted once per (world, identity) because
  `z` is an indicator. ∎

The master value is an **infimum**. With strict conflicts the optimal `T_w` may sit at an open endpoint; the
`attained` flag reports this. A lower bound remains valid whether or not the value is attained.

## 3. Exactness of the master solve

Every constraint compares one `T_w` with a constant, and the objective is increasing in `T_w` for fixed `z`, while
`z` changes only at constraint thresholds. An optimal (infimal) point therefore has every `T_w` in the finite set
`{f_w} ∪ {θ : threshold of w}`, each with an open flag. `solve` enumerates this product by depth-first branch and
bound:

- the bound is `Σ_{assigned} p_w T_w + Σ_{unassigned} p_w f_w + λ·(mandatory charge)`;
- conflicts are checked when their last world is assigned.

The result `MASTER_OPTIMUM` is exact for the master. `MASTER_NODE_LIMIT` returns the root bound, which is still
valid. The method limit is 2·10⁶ nodes.

- **Cut-loop statuses.** `NO_VIOLATED_CUT` means the oracle found no new verified cut at the master point; it is
  **not** a proof that the master equals OPT. `ITERATION_LIMIT` and `TIME_LIMIT` keep the last valid master value.
- **Independent checks.**
  - `verify_master_claim` (capacity_phase3_corruptions) re-optimizes by exhaustive enumeration of the candidate
    product.
  - Audit C recomputes the witness master values exactly. Corruption `FALSE_EXACT_MASTER_OPTIMUM` is rejected.

## 4. Completion–charge incompatibility

The three-operation witness shows why the coupling matters.

- The relaxation can pick `E[T] = 11/3` (finish A at 3, the speculative early policy) and pay only the normalized
  expected charge `7/3`. With `λ = 1` this gives `X6 = 6`.
- No original policy has both. Finishing A before 4 forces K in B (T3.7), which costs `2/3` more expected charge:
  `11/3 + 3 = 20/3`.
- The cheapest policy waits instead: `E[T] = 4`, `E[c] = 7/3`, giving `19/3`.
- The master with the verified implication `T_A < 4 ⇒ z_{B,K}` compares exactly these two alternatives and
  returns `19/3 = OPT`.

The full frontier and the λ-transition are in ANALYTICAL_WITNESSES.md §2.

## 5. Limitations

- **Gaps remain.** The master is only as strong as its cuts. Without a verified deduction, which is the case under
  ambiguous orders (W23) and pure packing (W25), gaps remain.
- **Robust objective.** The robust variant uses the same master with objective `max_w T_w`. Its improvements are
  rare (REPORT §P).
- **Exponential enumeration.** The candidate enumeration is exponential in `|W|`. It is practical for the population
  sizes used (`|W| ≤ 4`) and for the scaling layouts reported in T14.
