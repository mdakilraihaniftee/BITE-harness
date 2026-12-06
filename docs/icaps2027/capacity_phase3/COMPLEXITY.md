# T3.13 Complexity of the Phase 3 methods

Notation:

- `m = |W|`, `n = |O|`, `R` = number of pools;
- `F` = number of stored facts;
- `J_r(w)` = present jobs of world `w` demanding pool `r`.

## 1. One deduction

| deduction | cost |
|---|---|
| one resource-order test (T3.1) | `O(R)` |
| one SEP_BASE value | `O(|B|)` |
| one closure triple | `O(1)` |
| one FORCE test | `O(1)` |
| one ENERGETIC check (complete separator, Phase 2) | `O(|J|³)` worst case (candidate intervals × job overlap) |
| one SHAVE probe | one energetic check per candidate `a`, i.e. `O(n)` checks per backbone identity |

## 2. One propagation round (levels B–E)

- Forward and backward passes: `O(m·n·deg)`.
- Orders: `O(m·n²·R)`.
- Separation: `O(m²·|B|)`.
- Closure: `O(m³)`.
- Forcing: `O(n·m²)`.
- Energetic checks at the end of the run: `O(m·R·n³)`.
- Level E adds shaving: `O(m·|B|·n·R·n³)` per round.
- **Total: polynomial per round.** Rational values stay sums of input data, so their bit size grows at most
  additively (lattice argument, T3.6).

## 3. Number of rounds and facts

- **Presence changes.** At most `m·n` identity-presence changes and `m·n²` orders.
- **Finite convergence** (T3.6, PROPOSITION). The number of value improvements is bounded by the number of points of
  the `1/L` lattice inside the deadline range: **pseudo-polynomial**.
- **Round cap.** The implementation caps level E at 20 rounds (`METHOD.engine_rounds`).

## 4. Certificates

- **Size.** A certificate is the proof cone of one conclusion: at most `F` steps, each of constant size apart from
  energetic steps (their job lists, `O(n)`). So the size is `O(F + n·#energetic steps)`.
- **Verification.** Polynomial per non-energetic step. Energetic steps cost one separator call each.
- **Observed.** Scaling layouts report the maximum certificate length and the verification time (T14).

## 5. Expected master

- **Candidates.** The candidate set per world is `1 + #thresholds(w)`, and branch and bound enumerates their
  product: **exponential in `m`**, output-sensitive in practice.
- **Hardness.** The master contains the Phase 2 expected relaxation as the special case without Phase 3 cuts. The
  original expected problem keeps the earlier NP-hardness boundaries: binding budgets and optional information
  (original theoretical Phase 3).
- **Polynomial cases.** No new polynomial class is claimed.
  - With `m` fixed and all thresholds given, the master is polynomial in the number of thresholds (product of
    `m` candidate lists).
  - The cut loop's number of iterations is bounded only by the method cap (25).

## 6. Group bounds and references

- `X10` needs one exact original optimization per group: `Σ_{k ≤ min(m−1,4)} C(m,k)` reference calls.
- The joint reference is a state-space search, exponential in `n` and `m`. It is limited by `reference_states` and
  `reference_seconds`.
- `X10` and `B4` therefore inherit the reference's exponential cost. They are comparators, not scalable relaxations.

## 7. Theorem P

The Phase 2 Theorem P (finite scalar candidate characterization and root attainment of the exact parametric windows
relaxation) is unchanged. Phase 3 does not modify the normalized windows relaxation `R`.

- **New scalar characterization.** None is claimed for the conditioned engine. Its parametric statements are
  interval certificates (T3.7), not a finite candidate theorem.
- **Conditioned roots.** The PSPLIB stage iterates verified conflicts. That gives a monotone sequence of valid
  lower bounds, not a characterization of the conditioned root.
