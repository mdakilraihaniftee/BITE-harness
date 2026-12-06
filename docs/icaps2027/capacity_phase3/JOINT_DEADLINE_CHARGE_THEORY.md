# T3.7 Parametric deadline–acquisition implications and deadline–charge conflicts

Status: THEOREM (written proof). Implementation: `capacity_conditioned.implications`, `make_certificate`.
Checker: `capacity_conditioned_check.verify`. Master cuts: `capacity_joint_master.from_certificate`.

## 1. Parametric engine runs

Choose a direction `d ∈ {0,1}^W` and run the engine on `D(t) = D + t·d`.

- Every value is affine in `t`.
- Comparisons are decided at `t = 0` (side "point") or at `t = 0+` (side "right", used for open master endpoints).
- Every comparison that a rule *relies on* is recorded as an affine side condition `ℓ(t) < r(t)` or `≤`:
  ORDER hypotheses, FORCE boundaries, SEP_BASE minimum selection, SEP_CLOSURE, EMPTY_WINDOW and FLOOR.
- For a proof cone `K`, the interval `I(K) = [0, hi)` or `[0, hi]` is the largest interval starting at the reference
  point on which all side conditions of `K` hold (`cond_interval`). It is computed exactly.
- Cones containing a point-only rule (ENERGETIC, SHAVE) have `I = [0,0]`.

**Lemma 1.** If cone `K` derives conclusion `φ` at `D(0)`, then `φ` is valid for `D(t)` for every `t ∈ I(K)`.

*Proof.* Apply the T3.5 induction at the fixed deadline vector `D(t)`. Every premise comparison in `K` holds at `t`,
and every rule's conclusion is an affine function of the same deadlines. Value selections that are not side
conditions (choosing the larger of two earliest values inside SEP_BASE) only weaken the stored value, which
stays valid. ∎

## 2. The core

`core(K)` is the set of worlds whose deadline coordinate is read by some DEADLINE or FLOOR step of `K`.

**Lemma 2.** The conclusion of `K` does not depend on non-core deadlines. It is valid for every policy meeting
`D_w(t)` on the core, whatever its completion elsewhere.

*Proof.* Steps outside DEADLINE/FLOOR do not read deadlines. Replacing non-core deadlines by `+∞` reproduces the
same cone. `implications()` re-runs the engine on `D_c = (D_w if w ∈ core else +∞)` and keeps the result only
when the new cone's core is contained in the old one. ∎

## 3. Theorem T3.7

Let `K` be a cone derived on `D_c(t) = D_c + t·1_core`, with interval `I = [0, hi)` or `[0, hi]`.

- **(Conflict)** If `K` derives INFEASIBLE, then every original policy `π` has some `w ∈ core` with
  `T_w(π) ≥ D_w + hi`, or `T_w(π) > D_w + hi` when `I` is closed.
- **(Implication)** If `K` derives `PRESENT(v,o)`, then every original policy with `T_w(π) < D_w + hi` for all
  `w ∈ core` (`≤` when `I` is closed) executes `o` in `v`.

*Proof.*

- *Implication.* Let `π` satisfy the premise and set `t = max_{w ∈ core} (T_w(π) − D_w)^+`. Then `t ∈ I`, and `π`
  meets `D_c(t)` on the core (Lemma 2). Lemma 1 gives `o ∈ P_v(π)`.
- *Conflict.* If some `π` had `T_w(π) < D_w + hi` for all core worlds (resp. `≤` when closed), the same `t` would
  lie in `I` and `π` would meet `D_c(t)`, contradicting INFEASIBLE. ∎

**Three-operation witness.** At `D = (3,4)` the cone reads only `D_A` and has `I = [0,1)`. Hence

`T_A < 4  ⇒  K ∈ P_B`, equivalently `T_A ≥ 4 ∨ K ∈ P_B`.

At `D = (4,4)` no implication is derived. The witness check `no_implication` passes, and so does the regression
`test_joint_deadline_charge_conflict_scope`. At `D = (7/2, 4)` the interval is `[0, 1/2)`, giving the same
boundary 4.

## 4. Aggregate deadline–charge conflicts

- **Budget conflicts.** With a budget, forced presence can make `c(P_w) ≰ β`. The INFEASIBLE conclusion is then a
  *deadline–charge* conflict: no policy can be that fast *and* within budget (W05, W06).
- **Charge in the objective.** When charge enters the objective (`λ > 0`), the implications become *charge cuts*
  in the master (T3.8): `z_{v,o} = 1` whenever the premise holds.
- **Aggregate expenditure.** The master minimizes `Σ p_w T_w + λ Σ_w p_w c(z_w)` exactly over the candidate set. This
  is the aggregate expenditure consequence of all implications simultaneously. No separate "aggregate conflict"
  object is needed.

## 5. Conflict-core minimality

- The core is **sufficient, not minimal**: it is the set of deadlines read by one particular derivation.
- **Core reduction.** `implications()` re-runs on `D_c`, which removes deadlines that the second derivation does
  not need. The result is accepted only when the new core is a subset of the old one.
- **Verification.** The reduction is independently verified: the checker recomputes the set of deadline
  coordinates the certificate actually reads and requires equality with the declared core. Corruption
  `INVALID_CONFLICT_CORE_REDUCTION` (dropping a coordinate that is used) is rejected.
- Minimality over all derivations is **not** claimed.

## 6. Accounting: no double counting

- **Charge.** Master indicators `z_{w,o}` are per (world, identity). Several implications forcing the same identity
  set the same indicator, so its charge is counted once
  (`test_multiple_conflict_charge_accounting`: duplicating a cut leaves the master value unchanged).
- **Delays.** Conflicts are disjunctions on single coordinates `T_w`. They are combined by intersection of
  feasible regions, never by adding delays. Corruptions `DOUBLE_COUNTED_DELAY` and `DOUBLE_COUNTED_EXPENDITURE`
  are rejected by the exhaustive master-claim checker.
