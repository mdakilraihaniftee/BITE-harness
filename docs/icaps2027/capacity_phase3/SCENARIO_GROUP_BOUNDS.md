# T3.9 Restricted-support scenario-group bounds (X10) and pairwise coupling (B4)

Status: THEOREM. This is a **specialization of known scenario-grouping bounds**:

- Sandıkçı, Kong & Schaefer 2013, *A hierarchy of bounds for stochastic mixed-integer programs*, Math. Prog.
  138:253–272, doi:10.1007/s10107-012-0526-y;
- Ryan, Ahmed, Dey, Rajan, Musselman & Watson 2020, *Optimization-driven scenario grouping*, INFORMS J. Comput.
  32(3):805–821, doi:10.1287/ijoc.2019.0924.

It is used as a strong generic comparator, **not** claimed as a Phase 3 contribution.

Implementation: `capacity_joint_master.group_values`, `packing_lp`, `group_bound`, `reference_pair_cuts`.

## 1. Restricted-support subproblems

For `C ⊆ W`, the subproblem `restrict(C)` keeps the worlds in `C`, with masses renormalized to sum to 1 inside `C`
(`p_w / p(C)`). Write `OPT_C` for its exact optimum. The independent joint reference supplies it; otherwise the
group is skipped.

**Lemma (restriction).** For every original policy `π`: `Σ_{w∈C} p_w (T_w + λc_w)(π) ≥ p(C) · OPT_C`.

*Proof.*

- The restriction of `π` to the worlds of `C` is a feasible policy of `restrict(C)`.
- Its histories in `C` are the histories of `π`, and nonanticipativity is inherited, since fewer worlds means
  fewer pairs that must agree.
- Resources and budgets are per world, so they are unaffected.
- Its renormalized objective is `Σ_{w∈C} (p_w/p(C)) obj_w(π) ≥ OPT_C`. ∎

## 2. Packing aggregation

Let `L_C = p(C)·OPT_C` and let `b_w = L_{{w}}`, the single-world bound.

**Theorem T3.9.** For weights `α_C ≥ 0` with `Σ_{C∋w} α_C ≤ 1` for every `w`:

`F(π) ≥ Σ_w b_w + Σ_C α_C (L_C − Σ_{w∈C} b_w)`.

*Proof.* Write `F(π) = Σ_w p_w obj_w`, and note `p_w obj_w ≥ b_w`. Then

`F − Σ b_w = Σ_w (p_w obj_w − b_w) ≥ Σ_w Σ_{C∋w} α_C (p_w obj_w − b_w) = Σ_C α_C (Σ_{w∈C} p_w obj_w − Σ_{w∈C} b_w) ≥ Σ_C α_C (L_C − Σ_{w∈C} b_w)`.

The first inequality uses `Σ_{C∋w} α_C ≤ 1` and `p_w obj_w − b_w ≥ 0`. ∎

- **Variants.** `X10` takes the better of plain packing (`b = 0`) and baseline-subtracted packing. Each is solved
  exactly by enumerating basic feasible solutions with rational arithmetic.
- **Symbolic check.** The algebraic identity (V19) is verified symbolically for `m = 3, 4` (the sizes where X10 is used; for `m = 2` the proper groups are singletons) by vertex enumeration
  of the weight polytope with one QF_LRA query per vertex (UNSAT).
- **Overweight control.** The control drops the per-world cap and must be SAT. It is SAT for both sizes, with witness weight 2 on one group.
- **No double counting.** Overlapping groups are never double counted: with three pairwise groups of value 10 the
  packing value is 15, not 30 (`test_overlapping_group_double_count_prevention`).

**Scope.**

- Only proper groups (`|C| ≤ m−1`) are used, and at most `group_max_worlds = 4` worlds. `X10` is reported only
  for `m ≥ 3`; for `m = 2` a proper group is a single world.
- The bound needs the exact optimum of each subproblem, so it is a reference-dependent bound, not a scalable
  relaxation. Every reported `X10` improvement relies on exact restricted-support optimization.

## 3. Pairwise deadline-only coupling (B4)

At a master point `T`, `reference_pair_cuts` asks, for each single world and each pair `C`, for the exact minimum
uniform slack `s` such that `restrict(C)` can meet `T_C + s`. If `s > 0`, every policy has some `w ∈ C` with
`T_w ≥ T_w + s`, giving a valid non-strict conflict (Lemma, restriction). B4 is the cut loop with these
deadline-only cuts.

- **Charge is invisible.** B4 sees **no charge**: it cannot detect the completion–charge incompatibility. W24 shows
  `B4 < OPT = LD = 27/4`.
- **`m = 2`.** For `m = 2` the "pair" is the whole problem, so B4 solves the original problem exactly in disguise.
  Rows set `B4_full_problem = true`, and such improvements are not credited to a scalable relaxation.

## 4. Relationship to the Phase 3 mechanism

- **Different mechanisms.** The structural mechanism (LD/LE) and grouping (X10) improve different models (T23).
  - LE uses verified per-identity deductions with explicit causes.
  - X10 uses exact sub-optimization and explains nothing.
- **Combined bound.** `X11 = max(X6, X9, X10)` reports the combination.
- **Attribution.** `first_improving_arm` is the first arm, in ablation order `LA, LB, LC, X7, LD, LE, X10`, whose
  value strictly exceeds X6.
  - `LA` is the joint master with *normalized* information forcing only. Its gains come from the deadline–charge
    coupling of T3.8, not from conditioned separation.
  - `LB` adds ordinary resource orders.
  - Only `LC`, `X7`, `LD` and `LE` gains involve capacity-conditioned separation.
  - Attribution is therefore conservative toward the structural mechanism.
