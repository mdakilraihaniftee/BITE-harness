# Original start-window hierarchy W0–W3

Implementation: `capacity_windows.py`. There is also an independently coded
rebuild, `independent_rows`, which the certificate checkers use.

Status:
* W0, W1, W2, W3(a), W3(b) and W3(c) are **proved valid** below.
* Nesting is **proved**.
* Validity was **checked parameter-symbolically** with properties V1, V2, V3 and V5 on 24 structures. All queries were UNSAT, and the non-vacuity controls were SAT.
* W4 (capacity-aware time-bound tightening) is **not implemented**. It is listed in the Phase 3 handoff.

## Notation

* `δ(w, v)`: normalized separation, i.e. the earliest completion of a mandatory
  observation that distinguishes `w` from `v` when the backbone runs at its
  precedence-earliest dates.
* `δ^π(w, v)`: the separation an original policy `π` actually realizes.
* `ℓ_v(o)`: the mandatory tail of `o` in world `v`, i.e. its duration plus the
  longest chain of required descendants.
* `D`: a deadline vector. `D_v = +∞` means world `v` is unconstrained.

**Fact S (Phase 1, earliest separation).** `δ^π(w, v) ≥ δ(w, v)` for every
original policy. Observations cannot start before their precedence-earliest
dates, so their completions cannot come earlier either.

**Fact N (nonanticipativity).** If an original policy launches identity `j` in
world `v` at time `s < δ^π(w, v)`, it launches `j` in `w` at the same time `s`.
The two worlds share every observation made before `s`.

**Fact F (Phase 1 forced acquisition and start transfer).** Let `o` be a
residual identity with `o ∈ M_v` and `D_v − ℓ_v(o) < δ(w, v)`. Then every
original policy that meets `D` executes `o` in `w`, and
`s_wo ≤ q_wo(D) := min { D_v − ℓ_v(o) : o ∈ M_v, D_v − ℓ_v(o) < δ(w, v) }`.

The least paid set `P_w^D` is `backbone ∪ M_w ∪ {o : q_wo(D) < ∞}`.

## Levels

| Level | Jobs in world w | Earliest e | Latest q |
|---|---|---|---|
| W0 | `M_w` | release/precedence | `D_w − tail_w(j)` |
| W1 | `P_w^D` | release/precedence | mandatory: `D_w − tail_w(j)`; other forced: `max_v D_v − p_j` |
| W2 | `P_w^D` | release/precedence | backbone and mandatory: W0; forced residual: `q_wo(D)` |
| W3 | `P_w^D` | W2 plus guard/adoption (c) | W2 plus backbone forcing (a) and backward precedence (b) |

## Validity

In every case, fix an original policy `π` that meets `D`, and a world `w`.

* **W0.** A mandatory `j` must run, after its release and after its parents
  finish. Its required descendant chain then has to complete by `D_w`.
* **W1.**
  * Presence follows from Fact F.
  * For a forced `o` not required in `w`, the start is shared with some `v`
    before separation. So `s_wo = s_vo ≤ D_v − ℓ_v(o) ≤ max_v D_v − p_o`.
* **W2.** This is Fact F (start transfer).
* **W3(a), backbone forcing.**
  * Every backbone identity `j` lies in `M_v` for every `v`, and
    `s_vj ≤ D_v − tail_v(j) =: x`.
  * If `x < δ(w, v)`, then `s_vj ≤ x < δ(w, v) ≤ δ^π(w, v)` by Fact S. By
    Fact N, `s_wj = s_vj ≤ x`.
  * So `q_wj ≤ min(D_w − tail_w(j), min{x_v : x_v < δ(w, v)})`.
  * The inequality has to be strict: a launch exactly at the separation instant
    may use the new information. For that reason the rule requires `x < δ`.
* **W3(b), backward precedence.** If child `c ∈ P_w^D` starts by `q_wc`, its
  parent `j` must finish first, so `s_wj ≤ q_wc − p_wj`. Applying this from the
  leaves upward keeps it valid, because each step only uses already-valid bounds.
* **W3(c), guards and adoption.**
  * A non-speculative identity can be launched only after its guard source has
    been observed in `w`.
  * Under adoption, the child of a guarded parent waits for the parent's guard
    source.
  * Both are constraints of the original eligibility rule
    (`causal_capacity.choose`, `capacity_flexible.optimum.eligible`).

Each level's windows contain the true start of every listed job. So a strict
energetic overload on any level's windows (Lemma 0 in
`INTERVAL_COMPLETENESS_PROOF.md`) proves that no original policy meets `D`.

## Nesting

`R_W(D)` denotes "level-W windows admit no energetic violation, and the budget
and floors hold".

* **Job sets.** `M_w ⊆ P_w^D`, so W0 has the fewest jobs.
* **Latest starts.** `q^{W3} ≤ q^{W2} ≤ q^{W1}`, because
  `q_wo(D) ≤ D_v − ℓ_v(o) ≤ max D − p_o`. W3 only takes minima.
* **Earliest starts.** `e^{W3} ≥ e^{W2} = e^{W1} = e^{W0}`.
* **Monotonicity of ω.** ω is non-increasing in `q` and non-decreasing in `e`.
  Demands are non-negative, so adding jobs cannot decrease the excess.

Hence `R_W3(D) ⇒ R_W2(D) ⇒ R_W1(D) ⇒ R_W0(D)`. The exact scalar roots satisfy
`t_W0 ≤ t_W1 ≤ t_W2 ≤ t_W3`. That ordering was observed in every population;
no containment failure occurred.

## Empirical strength (final run r3, exact roots; identical to pilot r2)

These counts come from `tables/T07_window_ablation`. W1 > W0 is frequent, and
W2 > W1 occurs in Population C. W3 > W2 is **rare**: in the final run it occurs
only in the fresh population. The W3 rules are valid but seldom bind once the
transferred table is used. This is reported as a negative finding on the
strengthening's practical value, not on its validity.

| Population | Models | W1 > W0 | W2 > W1 | W3 > W2 |
|---|---:|---:|---:|---:|
| C parametric | 120 | 11 | 6 | 0 |
| development | 48 | 9 | 0 | 0 |
| fresh (held-out) | 192 | 39 | 0 | 3 |
| flexible (robust, W3 vs Phase 1 combined) | 140 | — | — | W3 > Phase 1 in 12 |
