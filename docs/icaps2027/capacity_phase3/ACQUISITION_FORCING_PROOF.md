# T3.4 Resource-induced irreversible acquisition forcing

Status: THEOREM (written proof). Independently challenged by:

- symbolic V16–V17;
- the exact fixed-deadline minimum-charge reference (every engine cut validated, T22);
- the corruption classes `INCORRECT_NEW_FORCED_ACQUISITION`, `CHARGE_WITHOUT_FORCED_PREMISE` and
  `DUPLICATED_ACQUISITION_CHARGE`.

Human review: pending.

Implementation: `capacity_conditioned.Engine.forcing` (FORCE, FORCED_ILLEGAL), `checks` (BUDGET),
`backward` (BACKWARD).

## Statement (FORCE)

Fix `D` and worlds `v ≠ w`. Let the following be valid for `D`:

- `PRESENT(v,o)`;
- `LATEST(v,o) ≤ x`;
- `SEP(w,v) ≥ d` (or `> d`).

If `x < d` (or `x ≤ d` when the separation fact is strict), then for every original policy meeting `D`:

- (a) `o ∈ P_w(π)`, i.e. `PRESENT(w,o)`;
- (b) `s_{w,o}(π) ≤ x`, i.e. `LATEST(w,o) ≤ x`;
- (c) if `o` is not legal in `w` (never released in `w`, a failed must-succeed parent, a guard or adoption
  mismatch), no original policy meets `D` (FORCED_ILLEGAL).

## Proof

Let `π` meet `D`.

1. `o` is executed in `v` with start `s = s_{v,o}(π) ≤ x < d ≤ δ^π(w,v)`. In the strict variant,
   `s ≤ x ≤ d < δ^π(w,v)`. Either way, `s < δ^π(w,v)`.
2. A launch at a time strictly before the first distinction is a decision taken on a history common to `w` and `v`.
   Nonanticipativity therefore launches `o` at the same time `s` in `w`. The launch is irreversible: the identity
   is executed and its charge is paid. This gives (a) and (b).
3. At equality `s = δ^π(w,v)`, the decision at `s` may already use the distinguishing observation
   (post-observation convention), so nothing is forced. This is why the inequality is strict.
4. For (c): if `o` is illegal in `w`, a common launch at `s` is impossible in `w`. The policy cannot launch it at
   `s` in `v` either, which contradicts step 1. ∎

## Consequences

- **BACKWARD (physical predecessors).** If `o` is present in `w` with `LATEST(w,o) ≤ x`, each parent `j` is present
  with `LATEST(w,j) ≤ x − p_w(j)`. A parent must complete before its child starts. Newly forced identities thus
  propagate their predecessors.
- **Adoption identities.** Under `adoption = adopted`, guards of parents are earliest-start sources (ADOPTION rule)
  and legality conditions. An adopted artifact whose guard fails in `w` makes a forced launch illegal: case (c).
- **Budget.** If the forced present set violates the world budget, `c(P_w) ≰ β` (vector `fits`), and no policy
  meets `D` (BUDGET).
  - This can happen even when the *normalized* least paid set fits. W05 (global unit budget) and W06 (only the
    second, per-actor, coordinate binding) are the analytical examples.
- **Expected expenditure.** Every policy meeting `D` pays at least `Σ_w p_w c(P_w^E(D))`, where `P^E` are the present
  sets derived at level E.
  - Example: in W01 at `D = (3,4)` the forced K adds `p_B · c(K) = 2/3 · 1 = 2/3` to the normalized expenditure
    `7/3`, giving `3`.
  - The exact fixed-deadline reference computes `min E[c] = 3` at `(3,4)` and `7/3` at `(4,4)`
    (`tests/parsec_vl/test_capacity_phase3.py::test_exact_fixed_deadline_acquisition_reference`).

## Why circular support is excluded

The tempting argument "buying K in B would delay H in B, and that delay justifies buying K" is circular.

- Every engine fact cites only premises with strictly smaller ids, and the checker enforces
  `premise id < fact id`.
- A forced identity therefore enters a world only through facts that do not depend on it.
- Witness W26 is the analytical control: the engine must not claim K in B, and it does not.
- Corruption `CIRCULAR_PROOF_DEPENDENCY` is rejected.

## Scope

Forcing is only as strong as the separation bound (T3.2) and the latest starts. It is sound but incomplete.

- **W23b:** the purchase is forced in every policy, but by different orders, so no single derivation exists.
- **W25:** the gap is a pure packing gap, and no acquisition mechanism is active.
- **W02:** observation delay without any world-specific work forces nothing (negative boundary N3.1).
