# Interval completeness of the fixed-query energetic separator

Status: **proved** (self-contained proof below), and **validated** against the
independent arrangement reference on Population B (80 job sets) and in Audit C
(300 job sets drawn with a fresh seed): no disagreement.

The relevant-interval family used is the one from Baptiste, Le Pape and Nuijten
(1999/2001) as restated by Derrien and Petit (2014). That family is established prior art. What
this document adds is a self-contained proof that covers exact rational data and
real interval endpoints, plus a second, structurally different exact algorithm
that serves as the reference.

## Setting

Job `i` has an earliest start `e_i`, a latest start `q_i ≥ e_i`, a duration
`p_i > 0` and a demand `d_i ≥ 0` on one renewable resource of capacity `c`.
For an interval `[a, b)` with `a < b`, the minimum occupation is

```
ω_i(a, b) = max(0, min(p_i, b − a, e_i + p_i − a, b − q_i)).
```

The energetic excess is `f(a, b) = Σ_i d_i ω_i(a, b) − c (b − a)`. Take `f = 0`
when `a = b`.

**Lemma 0 (validity of ω).** For every start `s ∈ [e_i, q_i]`, the occupation
`|[s, s+p_i) ∩ [a, b)| ≥ ω_i(a, b)`, and equality holds at `s = e_i` or at `s = q_i`.

*Proof.* The occupation `o(s) = max(0, min(b, s+p) − max(a, s))` is concave
on the region where it is positive and is zero outside it. So its minimum over
`[e, q]` is attained at an endpoint: `o(e) = max(0, min(b, e+p) − max(a, e))`
and `o(q) = max(0, min(b, q+p) − max(a, q))`. Expanding both gives
`min(o(e), o(q)) = max(0, min(p, b−a, e+p−a, b−q))`. This was also checked
symbolically as property V4: QF_LRA reports UNSAT for the negation over all real
parameters. ∎

So any schedule that respects the windows satisfies `f(a, b) ≤ 0` for all intervals.
*Complete separation* means computing `max_{a ≤ b} f(a, b)` exactly.

## Reference algorithm (arrangement)

Each `ω_i` is a min/max of affine functions of `(a, b)`. Its pieces are separated
by at most nine lines:

* `a = e`, `a = e+p`, `a = q`;
* `b = q`, `b = q+p`, `b = e+p`;
* `b − a = p`;
* `a + b = e + p + q`;
* the diagonal `b = a`.

`f` is therefore affine on every cell of the arrangement of all these lines.

**Lemma R.** `f` attains its supremum over `{a ≤ b}` at a vertex of the arrangement, or the supremum is `0`.

*Proof.*
1. For `b − a ≥ max_i (q_i + p_i) − min_i e_i`, every `ω_i ≤ p_i`, while
   `−c(b − a)` decreases without bound. The same holds for `a` or `b` tending to
   `±∞` with `b − a` bounded, because then every `ω_i = 0`. So `f` is bounded
   above, and its supremum is attained on a compact region.
2. `f` is affine on each closed cell. So its maximum over a cell is attained at
   one of the cell's vertices, or along an unbounded edge, where by step 1 it is
   not larger than at the vertex.
3. Every cell vertex is an intersection of two arrangement lines, possibly the
   diagonal. ∎

`capacity_energy.reference_maximum` evaluates `f` exactly at all pairwise
intersections with `a ≤ b`. That is `O(L²)` points with `L ≤ 8n + 1`
lines, each evaluated in `O(n)`, so `O(n³)` in total.

## Production algorithm and the completeness lemma

`O1 = {e_i, e_i + p_i, q_i}` and `O2 = {q_i, e_i + p_i, q_i + p_i}`.

**Lemma C.** If `max f > 0`, a maximizer exists with `a ∈ O1` or `b ∈ O2`.

*Proof.*
1. Take a maximizing vertex `(a*, b*)` (Lemma R) and suppose `a* ∉ O1` and `b* ∉ O2`.
2. The two lines meeting at the vertex are then not vertical lines in `a` or
   horizontal lines in `b`. They come from the remaining families: the
   diagonal, `b − a = p_k`, or `a + b = e_k + p_k + q_k`.
3. *Diagonal:* `f(a, a) = 0`, which contradicts `max f > 0`.
4. *Line `b − a = p_k`:* on this line ω_k switches between the term `b − a` and
   the term `p_k`. The term `b − a` is active only when
   `b − a ≤ min(p_k, e_k + p_k − a, b − q_k)`. Both last bounds are needed, so
   `a ≥ q_k` and `b ≤ e_k + p_k`. Hence `b − a ≤ e_k + p_k − q_k ≤ p_k`, with
   equality only if `q_k = e_k`. A genuine kink on `b − a = p_k` therefore
   requires `e_k = q_k` and `a = e_k`, so `a ∈ O1`.
5. *Two antidiagonals `a + b = const`:* these are parallel and do not meet.
6. *An antidiagonal meeting `b − a = p_k`:* the previous case already places
   `a ∈ O1`.
7. *The remaining combination is one antidiagonal through the vertex:* then the
   vertex lies on the antidiagonal of `k`. Moving along that line,
   `(a, b) ↦ (a + s, b − s)`, keeps ω_k on the piece with value
   `e_k + p_k − a = b − q_k`, which has zero derivative along the direction.
   The other jobs are affine in `s` away from their kinks, and `−c(b − a)` has
   derivative `2c ≥ 0`. So `f` is affine in `s` on a segment. Push the vertex in
   the non-decreasing direction until it meets a vertical or horizontal line of
   some job (giving `a ∈ O1` or `b ∈ O2`) or the diagonal. The diagonal
   contradicts positivity unless `f` is constant at value `0`.
8. In every case a maximizer with `a ∈ O1` or `b ∈ O2` exists. ∎

For fixed `a`, `b ↦ f(a, b)` is piecewise linear, with slope changes only at the
starts and ends of the minimum-occupation segments. `_sweep_right` computes its
exact maximum with one sort. `_sweep_left` does the same for fixed `b`.

`separate` runs both sweeps over all anchors: `O(n)` anchors × `O(n log n)`,
so `O(n² log n)`. After the sweep, the maximizing value is recomputed directly
from `excess`. An assertion guards this, and it never fired.

## The five-job witness

The five-job witness has capacity `4` and these jobs (`key, e, q, p, d`):

```
A 1 2 5 3
B 1 4 3 1
C 7 11 2 3
D 6 6 6 2
E 7 9 6 2
```

* Phase 1 endpoint dates are `{0, 1, 2, 4, 6, 7, 9, 11, 12, 13, 15}`. Every
  interval among them has excess `≤ 0` (method E3).
* The true maximum is `1`, attained at `[8, 12)`, where D, E and C give
  `2·4 + 2·3 + 3·1 = 17` against `4·4 = 16`.
* The left end `8 = e_C + p_C + q_C − 12` lies on C's antidiagonal for
  `b = 12`. That is the `O(t)` family Phase 1 omitted.
* The audit's interval `[15/2, 12)` has excess exactly `0`, not a positive
  value. The contributions are D `2·9/2`, E `2·3` and C `3·1`, totalling
  `18 = 4·9/2`; `regression/results.json` records this as
  `audit_witness_value = 0`. So it lies on the antidiagonal family but is not a
  strict-overload witness. The strict witness is `[8, 12)`.

Both the complete separator and the reference report `1` at `[8, 12)`. The
fixed-query certificate built from it is accepted by the independent checker
`check_overload`, and is rejected after the corruptions in Audit H.
