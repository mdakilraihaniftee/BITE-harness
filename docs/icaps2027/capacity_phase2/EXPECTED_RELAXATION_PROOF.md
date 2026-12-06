# Validity of the expected-objective hierarchy X0–X6

Objective: `J(π) = Σ_w p_w T_w + λ Σ_w p_w c(P_w)`, with `λ ≥ 0`. For the mean
objective, `λ = 0`.

* `f_w` is a certified per-world floor: `T_w ≥ f_w` for every original policy.
  It is the maximum of the normalized evidence floor, the deterministic capacity
  floor and the Phase 1 per-world perfect-information CP bound.
* `R(D)` is the fixed-query relaxation at level W3.
* `F = {D : R(D)}` is the set of relaxation-feasible deadline vectors.

**Lemma X-T (completion vectors are relaxation-feasible).** Every original
policy with completion vector `T` satisfies `T ∈ F`.

*Proof.* The policy meets `D = T`. Apply P1 with an arbitrary ray through `T`,
or argue directly component by component as in P1. ∎

**Lemma X-M (upward closure).** `D ∈ F` and `D' ≥ D` componentwise imply `D' ∈ F`.

*Proof.* This is the componentwise version of P2. Raising one coordinate `D_v`
can only deactivate incidences sourced at `v` and raise latest starts. The
budget, floor and window conditions are upward closed. The pointwise excess is
non-increasing in `D` (symbolic check V6: UNSAT on all structures). ∎

**Corollary X-C (strict cuts).** If `U ∉ F`, every original policy satisfies
`OR_w T_w > U_w`.

*Proof.* If `T ≤ U`, then by X-M and X-T `U ∈ F`, a contradiction. ∎

`+∞` coordinates are allowed. A world with `U_w = +∞` cannot satisfy the
disjunction, so it is dropped from it.

## Levels

* **X0** is the Phase 1 normalized expected bound and **X1** is the Phase 1
  combined bound with capacity floors. Both are retained from Phase 1, and
  their validity was established there.
* **X2 (robust lift).**
  * Let `t*` be the exact scalar root along `D = t·1` with floors `f`.
    It is computed by Algorithm S2, which is exact by Theorem P.
  * `max_w T_w ≥ t*`, because `t_π = max_w T_w ≥ t*` by P1.
  * So some world `u` has `T_u ≥ t*`, and
    `Σ p T ≥ Σ_w p_w f_w + p_u (t* − f_u)⁺ ≥ Σ p f + min_w p_w (t* − f_w)⁺`.
* **X3 (subset lift).**
  * For a subset `C`, let `t*_C` be the exact root along `D = (t on C, +∞ off C)`.
  * `τ = max_{w∈C} T_w` satisfies `T ≤ D^C(τ)`, so `D^C(τ) ∈ F` and `τ ≥ t*_C`.
  * Hence `Σ p T ≥ Σ p f + min_{w∈C} p_w (t*_C − f_w)⁺`.
  * X3 takes the best single subset. The arithmetic step was verified
    symbolically as V8 for `|C| ≤ 3` with fixed rational masses: UNSAT.
  * Removing deadlines outside `C` is the conflict-core reduction. It is valid
    by the same argument and was checked symbolically as V9: UNSAT on every
    structure and subset.
* **X4 (multiple conflicts).**
  * Each subset conflict is the closure `OR_{w∈C} T_w ≥ t*_C` of a strict cut.
  * X4 is the exact minimum of `Σ p T` over `T ≥ f` subject to all collected
    conflicts at once. `cover` computes it by depth-first branch-and-bound:
    choose the world that pays for each conflict.
  * It is valid because the true `T` satisfies every conflict, so its value is
    at least the minimum.
  * It does not double count. One world's delay satisfies every conflict
    containing that world, because a single `T_w ≥ max` assignment is used.
* **X5 (direct deadline relaxation).** X5 is `inf { Σ p D : D ∈ closure(F) }`,
  computed by cut generation:
  1. Solve the cover master over the current cuts. Its value is a valid lower
     bound at every iteration.
  2. If the master point `T̂` is in `F`, it is optimal (status `EXACT_ATTAINED`).
  3. Otherwise, if `T̂ + ε·1 ∈ F` with `ε = 10⁻⁹`, the closure value equals the
     master value up to `ε Σp` (status `EXACT_CLOSURE`). The value is an
     infimum and is not presented as attained.
  4. Otherwise, lift `T̂` coordinate by coordinate to an infeasible vector `U`
     (dyadic bisection with 40 rounds) and add the cut. By X-C every infeasible
     `U` gives a valid cut, so an inexact lift only weakens it.
  5. Stop with status `STALLED`, `ITERATION_LIMIT` or `TIME_LIMIT` otherwise.
     The value reported is then the last master value, which is valid but not
     proven exact.
* **X6 (expected plus charge).**
  * World `w`'s least charge is a step function of `D`. Identity `o` is forced
    in `w` iff some source `v` has `D_v < ℓ_v(o) + δ(w, v)`.
  * So charge is constant on the product cells
    `Π_v [θ_v^{(k)}, θ_v^{(k+1)})` of per-source thresholds.
  * Then `J ≥ min over cells K of [λ c(K) + X5 restricted to D ≥ lower(K)]`,
    where `lower(K)` is the cell's lower corner. Relaxing the cell to its lower
    corner can only lower the time term, which keeps the bound valid.
  * Cells are processed in order of a cheap valid bound,
    `max(X5, Σ p max(f, lower)) + λ c`, and pruned against the incumbent.
  * When the cell count exceeds 256, the fallback is
    `X5 + λ · charge(D = +∞)`. That is the least possible charge, so it is
    valid but weaker.

Every reported level is the running maximum of the levels before it. So
`X0 ≤ X1 ≤ X2 ≤ … ≤ X6` holds by construction. Each `X*_own` value is stored too.

## Stork's warning

Stork (2001, Lemma 6.4.3) shows that conflict-based expected bounds can fail for
*adaptive* policies when they assume a scenario-independent order. The bounds
here do not assume any order. They only use the disjunction "some world in `C`
completes at least `t*_C`". That disjunction follows from relaxation
infeasibility, which holds for every original policy, adaptive or not, by
Lemma X-T.

## Empirical validity

Results are in `tables/T11_expected_hierarchy` and the Audit E evidence:
* No level exceeded:
  * the exact expected optimum (Reference D) on all 140 flexible models;
  * any verified policy upper bound on the 240 development and fresh models;
  * the reconciled known optimum or upper bound on 348 historical instances.
* Exactness on the fresh population: X5 was exact (attained or closure) in
  161/183 models with a finite relaxation, and stalled with a valid bound in 22.
