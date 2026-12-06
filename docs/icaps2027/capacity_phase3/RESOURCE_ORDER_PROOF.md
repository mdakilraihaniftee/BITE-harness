# T3.1 Resource-order deduction (and earliest/latest strengthening)

Status: THEOREM. The rule is classical disjunctive reasoning: detectable precedence / not-first–not-last. Vilím
2004 and Baptiste–Le Pape–Nuijten 2001 give versions of it. **It is not claimed as new.** It is restated here
because the Phase 3 conditioning semantics (all original policies meeting `D`) must be explicit before the rule
is used to strengthen information timing.

Implementation: `capacity_conditioned.Engine.orders`, `order_earliest`, `backward` (ORDER_LATEST).
Independent re-derivation: `capacity_conditioned_check.verify`.

## Statement

Fix a conditioning query `D` and a world `w`. Assume the following facts are valid for `D`:

- `PRESENT(w,i)` and `PRESENT(w,j)`;
- `LATEST(w,i) ≤ q_i`;
- `EARLIEST(w,j) ≥ e_j`, or `> e_j` when strict.

Assume also that some pool `r` satisfies `a_{ir} + a_{jr} > k_r`. If `q_i < e_j + p_w(j)` (or `q_i ≤ e_j + p_w(j)`
when the earliest fact is strict), then for every original policy meeting `D`, `i` completes no later than `j`
starts in `w`: **`ORDER(w,i,j)`**. Consequently:

- (ORDER_EARLIEST) `EARLIEST(w,j) ≥ EARLIEST(w,i) + p_w(i)`, with strictness inherited;
- (ORDER_LATEST) `LATEST(w,i) ≤ LATEST(w,j) − p_w(i)`;
- (ORDER_CYCLE) if both `ORDER(w,i,j)` and `ORDER(w,j,i)` are derived and `p_w(i) + p_w(j) > 0`, no original
  policy meets `D`.

## Proof

Let `π` meet `D`.

1. Both `i` and `j` are executed in `w`, so on pool `r` they cannot overlap in time because their joint demand
   exceeds `k_r`. Under assumption A7 (positive durations, see Scope below), either `s_i + p_i ≤ s_j` or
   `s_j + p_j ≤ s_i`.
2. Suppose `s_j + p_j ≤ s_i`. Then `s_i ≥ s_j + p_j ≥ e_j + p_j > q_i ≥ s_i` (with `≥` replaced by `>` on the
   middle step when the earliest fact is strict and the hypothesis used `≤`). This is a contradiction.
3. Hence `s_i + p_i ≤ s_j`.
4. The two consequences follow from `s_j ≥ s_i + p_i` together with the earliest bound on `s_i` and the latest
   bound on `s_j`.
5. An order cycle implies `s_i + p_i ≤ s_j` and `s_j + p_j ≤ s_i`, which is impossible when
   `p_i + p_j > 0`. ∎

## Scope

- **Assumption A7: identities with positive demand have positive duration.**
  - A zero-duration identity occupies no time interval `[s, s+p)`, so it may sit strictly inside a running
    incompatible identity. The order statement "i completes before j starts" is then false.
  - The r2 engine does not test A7. A model that violates it could therefore receive an invalid ORDER fact.
  - A7 holds for every model in every Phase 3 population: the count of zero-duration identities with positive
    demand is 0 in witnesses, tiny, development, interaction, broad, symbolic, scaling and the retained 140
    flexible models (checked 2026-12-05).
  - Adding an explicit A7 guard to the engine and the checker is Phase 4 task P0-1 (PHASE4_HANDOFF.md).

- **Unconditional per world.** The deduction is per world and does not use information. Its role in Phase 3 is
  only as an *input* to T3.2: an order can raise the earliest start of a distinguishing observation.
- **Rejected corruption.** The corruption class `INVALID_RESOURCE_ORDER` (an ORDER fact whose hypothesis
  `q_i < e_j + p_j` fails) is rejected by the checker (`corruption/results.json`).
- **Validated cuts.** Every order-derived cut used by the master was also validated semantically against the
  exact fixed-deadline reference (T22).
