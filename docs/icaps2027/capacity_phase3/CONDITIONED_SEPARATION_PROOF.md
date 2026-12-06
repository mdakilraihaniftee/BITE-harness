# T3.2–T3.3 Conditioned information separation

Status: THEOREM (written proof; independently challenged by symbolic V11–V15, by 29 witnesses and by the
corruption suite). Human review: pending.

Implementation: `capacity_conditioned.Engine.separation` (SEP_BASE, SEP_PERMANENT) and `Engine.closure`
(SEP_CLOSURE). Checker: `capacity_conditioned_check.verify`. Model and semantics: THEORY.md §1–2.

## 1. Distinguishing observations

For worlds `w ≠ v`, define

`H_wv = { h ∈ B : (p_w(h), out_w(h)) ≠ (p_v(h), out_v(h)) }`.

Under the supported contract (A1–A6), only backbone identities are informative, their durations and outcomes do
not depend on start times, and backbone releases are world-invariant. The observation history of a world up to
time `t` therefore consists of:

- the launches it performed;
- the completions of backbone identities observed by `t`, with their outcomes;
- the fact that a running backbone identity has *not yet* completed (survival information).

## 2. Theorem T3.2 (conditioned separation lower bound)

Fix `D`. For every `h ∈ H_wv`, let `EARLIEST(w,h) ≥ E_wh` and `EARLIEST(v,h) ≥ E_vh` be facts valid for `D`, each
possibly strict. Then for every original policy `π` meeting `D`:

`δ^π(w,v) ≥ min_{h ∈ H_wv} [ max(E_wh, E_vh) + min(p_w(h), p_v(h)) ]`.

The inequality is strict when every chosen earliest fact is strict. If `H_wv = ∅`, then `δ^π(w,v) = +∞`
(**permanent indistinguishability**, rule SEP_PERMANENT).

### Proof

Let `π` meet `D` and suppose `δ = δ^π(w,v) < ∞`.

1. **Which observation distinguishes.** At time `δ` the histories of `w` and `v` first differ. Launches before `δ`
   are common: nonanticipativity gives identical launches on identical histories. So the first difference is an
   *observation* difference: some identity whose duration or outcome differs between the worlds produces
   different evidence at `δ`. Only backbone identities are informative (A2), so this identity is some
   `h* ∈ H_wv`.
2. **Common causal launch.** `h*` was launched at a time `s < δ`, or at `s = δ` only if `p = 0`; in that case
   `δ = s + 0` and the bound below still holds. Since `s ≤ δ` and every launch at a time `< δ` is common, `h*` has
   the *same* start `s` in both worlds.
   - The case `s = δ` with positive duration cannot produce a difference at `δ`.
3. **Common launch respects both worlds.** `s` is a start of `h*` in world `w` and also in world `v`. `h* ∈ B ⊆ M_w ∩ M_v` is
   executed in both. The earliest facts are valid for `D` and `π` meets `D`, so `s ≥ E_wh*` and `s ≥ E_vh*`,
   hence `s ≥ max(E_wh*, E_vh*)`. Strict facts give strict inequalities.
4. **When the evidence first differs.** Two sub-cases:
   - *Durations differ* (timing or survival information). Say `p_w(h*) < p_v(h*)`. World `w` observes the
     completion at `s + p_w(h*)`, while `v` observes non-completion at that instant. No difference exists earlier:
     both worlds see "running". So the difference produced by `h*` appears at `s + min(p_w, p_v)`.
   - *Equal durations, different outcomes.* The difference appears at completion, `s + p(h*)`, which again equals
     `s + min(p_w, p_v)`.
5. **Conclusion.** `δ = s + min(p_w(h*), p_v(h*)) ≥ max(E_wh*, E_vh*) + min(p_w(h*), p_v(h*))`, which is at least
   the minimum over `h ∈ H_wv`.
6. **Permanent indistinguishability.** If `H_wv = ∅`, no observation ever differs, so `δ = ∞`. ∎

### Remarks

- **Multiple channels.** All `h ∈ H_wv` are included, so an alternative undelayed channel caps the bound.
  - W07: both channels are delayed and the separation rises from 2 to 3.
  - W08: the alternative channel H2 distinguishes at 2 and the bound stays 2.
- **Survival information.** This is the duration-difference sub-case in step 4. In W11 world B learns at time 1
  that its observation has not completed.
- **What the bound uses beyond the normalized separation.** The bound uses only that `E` holds for policies meeting
  `D`. When `E` comes from precedence and releases only, this is the normalized separation `SEP0`. When `E` has
  been raised by resource orders (T3.1) or shaving, it is the **capacity-conditioned separation**.
  - In the three-operation witness at `D = (3,4)`, ORDER(J before H) gives `E(H) ≥ 2` in world A.
  - The separation therefore moves from `SEP0 = 1` to `SEP = 3`.
- **Equality convention.** A launch exactly at `δ` may use the observation (post-observation convention). The
  forcing rule therefore needs a *strict* inequality (T3.4).
  - Corruption `EQUALITY_TREATED_AS_PRE_OBSERVATION` is rejected.
  - Witness W12 checks that the boundary is placed correctly (`D_A = 3`: not forced; `D_A = 5/2`: forced).

## 3. Why the common launch is needed (and what fails without it)

- **Per-world earliest bounds alone do not suffice.** Without the common-launch argument one could only use
  `E_wh` in the world where the observation completes first.
- **Using the maximum is sound.** The maximum `max(E_wh, E_vh)` is legitimate precisely because the
  distinguishing observation is launched before the distinction, hence identically in both worlds.
- **The common-launch premise is checked.** Corruption `FALSE_COMMON_LAUNCH_ASSUMPTION` claims a common launch
  for a non-distinguishing identity; the checker rejects it.

## 4. Theorem T3.3 (progressive closure)

For distinct `w, u, v`: `δ^π(w,v) ≥ min(δ^π(w,u), δ^π(u,v))`.

### Proof

Suppose `w` and `v` have different histories at time `t < min(δ(w,u), δ(u,v))`. The history of `u` at `t` equals
that of `w`, because `t < δ(w,u)`. It also equals that of `v`, because `t < δ(u,v)`. Then the histories of `w` and
`v` agree at `t`, a contradiction. ∎

Strictness: the closure inherits strictness from the smaller term (or from both terms when they are equal). The
checker re-derives this with the interval test.

Max–min closure: iterating T3.3 to a fixed point gives the max–min (bottleneck) closure of the lower bounds. The
engine applies it at level E (`SEP_CLOSURE`).

Observed effect in r2 (rule lists `LE_rules` of every evaluated row):

- SEP_CLOSURE appears in 5 level-E certificates: `dev3-024`, `int-multi_distinguishing-04`,
  `int-progressive_stages-04`, `broad-terminal-018` and `broad-terminal-066`.
- In all 5, `LE = max(LD, X7)`. Levels D and X7 do not apply SEP_CLOSURE, so an alternative proof without the closure
  reaches the same value.
- SEP_CLOSURE therefore never raised a bound beyond level D in r2. It is mathematically valid but did not change any
  value on these families.
- The increments `LE > LD` (5 tiny, 8 interaction, 3 broad) come from the iteration and the energetic SHAVE, not from
  the closure.

## 5. Scope and counterexamples

- **Unsupported contracts.** Models with public releases or world-dependent backbone releases are rejected: a
  release could itself distinguish worlds. So are informative discretionary identities and start-dependent
  observation durations. All are outside A1–A6.
- **Lower bound only.** T3.2 is not an exact characterization of `δ^π`. The engine reports a lower bound, and the
  true minimum over policies meeting `D` may be larger.
  - Group resource conflicts can raise it further. Example: the energetic SHAVE at level E (W18 needs two
    rounds).
- **Ambiguous order is outside the deduction.** When the resource order is ambiguous (W23b), both orders can delay
  the observation for *different* reasons. T3.2 with T3.1 then derives nothing, and the gap is closed only by
  scenario grouping (W23) or not at all.
