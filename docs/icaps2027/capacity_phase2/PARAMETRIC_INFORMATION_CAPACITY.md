# Exact parametric scalar relaxation: theorem, algorithm and scope

Implementation: `capacity_parametric.py`.
* S2 is `solve`.
* S4 is the independent full-scan `reference`.
* S1 is the bisection `bracket`.
* The ablation is `previous_candidates`.

Certificates: `capacity_scalar_certificate.py`.

## The relaxation

Fix positive rational slopes `b` and rational offsets `a`. Offsets may be
negative or `+∞`; `+∞` drops a world. For a scalar `t`, set the deadline
vector to `D(t) = a + b t`.

Fix a window level `W ∈ {W0, …, W3}`. The relaxation `R_W(t)` holds iff all of the following hold:

1. **floors:** `D_w(t) ≥ f_w` for every world, where `f_w` is the maximum of the
   normalized evidence floor and the deterministic per-world capacity floor;
2. **budget:** the least paid set `P_w^{D(t)}` is affordable in every world;
3. **windows:** every listed window is non-empty, and every demand is at most its capacity;
4. **energy:** the complete energetic excess (Lemma C) is `≤ 0` for every world and resource.

The *scalar relaxation root* is `t_W = min{t : R_W(t)}`. For objective `J`, the
*scalar relaxation optimum* is

* robust: `J* = t_W`;
* affine charge: `J* = min_k [max(t_W, θ_k) + λ c_k]`, taken over
  affordable regions `k` that start at or after `t_W`'s region. `θ_k` is the
  region start and `c_k` the region's least expected charge;
* lexicographic: `J* = (t_W, c(t_W))`.

## Theorem P (lower bound, monotonicity, attainment, finite candidates)

Let `θ_{w,o,v} = (ℓ_v(o) + δ(w, v) − a_v)/b_v` be the incidence thresholds.
Incidence `(w, o, v)` is active iff `t < θ_{w,o,v}`. Then:

**P1 (validity).** For every original policy `π` with completion `T` and paid
sets `P_w`, take `t_π = max_w (T_w − a_w)/b_w`. Then `t_π ≥ t_W` and
`J(π) ≥ J*`.

*Proof.*
1. `T ≤ D(t_π)` componentwise, so `π` meets `D(t_π)`.
2. Every component of `R_W(D(t_π))` holds for `π`:
   * the floors hold;
   * `P_w ⊇ P_w^{D(t_π)}` by Fact F, so the budget holds;
   * the windows contain `π`'s starts (`ORIGINAL_WINDOW_STRENGTHENING.md`);
   * energetic necessity follows from Lemma 0.
   Hence `t_π ≥ t_W`.
3. For affine charge,
   `J(π) = t_π + λ Σ p_w c(P_w) ≥ t_π + λ c(region(t_π)) ≥ J*`.
4. For lexicographic objectives, `(t_π, c(π)) ≥_lex (t_W, c(t_W))`, because
   `c` is non-increasing in `t`. ∎

**P2 (monotonicity).** `R_W(t)` implies `R_W(t')` for every `t' ≥ t`.

*Proof.*
1. The active incidence set shrinks as `t` grows. So the paid set and the job
   set shrink, and every remaining latest start
   `q(t) = min_{active}(a_v + b_v t − ℓ)` does not decrease.
2. `ω` is non-increasing in `q`, and demands are non-negative.
3. The floor, budget and window conditions are each upward closed. ∎

This was also checked symbolically as V6: for 24 structures, the pointwise
excess at `D' ≥ D` never exceeds the excess at `D`. All queries were UNSAT.

**P3 (right-continuity and attainment).** The set `{t : R_W(t)}` is a closed
half-line `[t_W, ∞)`, unless it is empty.

*Proof.*
1. Split the real line at the thresholds into regions `[θ_k, θ_{k+1})`. Inside
   a region the active set is constant. Each `q` is a continuous concave
   piecewise-affine function. So `E(t)`, the maximum excess, and the window
   slacks are continuous on the closed-left region.
2. If `t_W` is interior to a region, a decreasing sequence of feasible points
   converges to it. By continuity it is feasible.
3. If `t_W = θ_k`, feasible points just to the right lie in the same region,
   which contains its left end. So again `t_W` is feasible.
4. Across a threshold, `E` can only jump *down*: jobs are removed and minima
   are taken over fewer lines. So no feasible point is lost to the left
   of a jump. ∎

The strict inequality in the incidence condition matters. At `t = θ` the
incidence is inactive, so the region containing `θ` is the one to its right.
An implementation using `≤` would put threshold points in the wrong region,
and roots that coincide with thresholds would then be wrong. Population C
contains boundary cases of this kind ("exact boundary feasibility").

**P4 (finite candidates).** `t_W` belongs to the finite set
`C = {t_0} ∪ Θ ∪ Ω ∪ Z`, where:
* `t_0` is the floor scalar;
* `Θ` is the set of incidence thresholds;
* `Ω` is the set of window roots `q_j(t) = e_j` inside a region;
* `Z` is the set of zero crossings `g(t) = 0` of the vertex-excess curves on
  each envelope-break-free subregion.

*Proof.*
1. Inside a break-free subregion, every arrangement line of every job moves
   affinely with `t` with a fixed normal. Every vertex is the intersection of
   two such lines, so its coordinates `(A(t), B(t))` are affine in `t`.
2. Along a vertex curve, the excess `g(t) = f_t(A(t), B(t))` is piecewise affine
   and continuous. Its breakpoints are the ties among the affine terms of each
   `ω`.
3. By Lemma R, `E(t)` is the maximum over the finitely many vertex curves of `g`.
4. By P3, `t_W` is either a region start, a point where some window first
   becomes non-empty, or a point where `E` reaches 0. In the last case `t_W`
   is a zero of the curve that attains the maximum. ∎

Envelope breakpoints, where the active line of a `min` changes, are
subdivision points. They are not needed as root candidates. The ablation in
`tables/T08_parametric_exactness` shows that two smaller candidate sets
proposed earlier are **incomplete**:
* paid-set removal dates only: missed the root in 9/120 cases;
* all incidence thresholds only: missed it in 4/120 cases.

## Algorithm S2 (piece following)

1. Compute `t_0` and the thresholds. Build the regions and the per-region least
   charge.
2. **Monotone search (P2).** Binary-search the region starts with fixed queries
   to find the last infeasible region start. The regions before it are excluded
   by one infeasibility certificate at its start, together with P2. This is
   recorded as `MONOTONE_EXCLUSION`.
3. **Piece following.** Inside the remaining region, process each break-free
   subregion:
   * move to the window root;
   * evaluate the complete separator;
   * on overload, identify the symbolic vertex curve through the numeric
     witness interval;
   * advance to the curve's next zero crossing or breakpoint.
   `t` strictly increases at every step. An assertion guards this, and it never
   fired.
4. Return the first point where the separator reports no violation.
5. Weighted objectives: enumerate the regions from the root region onward.
   This is exact by P1.

Each step advances to a distinct element of a finite set, so the algorithm
terminates. Its output is a candidate by P4 and is minimal by construction.
Every point to its left is covered by a recorded exclusion or a positive piece.
`capacity_scalar_certificate.verify` re-checks exactly these claims without the solver.

## Reference S4

S4 uses the independent incidence path, which builds the uncompressed
normalized model and its own tails and separations. It enumerates *all*
regions and subregions without monotone search. Within each subregion it
computes, for every vertex curve, the exact union of `t` where the excess is
positive (`positive_set`). It returns the first point not covered.

S4 shares only the elementary overlap formula with S2. It does not share the
monotone search, witness tracking or the candidate list.

## Results (r3)

All results are in `tables/T08_parametric_exactness` and `NUMBERS_FREEZE.json → parametric`:
* S2 equals S4 on all 240 comparisons: 120 models at W2 and W3.
* Of those models, 90 have heterogeneous, negative or rational rays.
* The root lies strictly above the floor in 27 models. Those are the
  informative cases.
* All 120 global certificates verify, and all 604 mutations are rejected.
* The S1 bracket always contains the exact root.
* On the 24 symbolic structures, 6 random rational instances per structure gave
  S2 = S4 in 144/144 cases.

## Scope and what is not claimed

* The theorem concerns a **scalar ray** (common or heterogeneous positive
  slopes). It does not cover multidimensional deadline optimization. For
  expected objectives the Phase 2 hierarchy (X5/X6) handles that by cut
  generation, and its exactness is reported per instance.
* The relaxation optimum is a *lower bound* on the original optimum. It is
  never presented as the original optimum. The two coincide only when a
  verified policy attains the bound.
* Prior art: Carlier, Pinson, Sahli and Jouglet (RAIRO 2025) compute the exact
  constructive energetic bound under a *uniform* deadline shift with a fixed
  task set. The Phase 2 contribution is narrower. It covers the
  information-induced case, where the job set and the windows change at
  information thresholds, with heterogeneous slopes, budgets and an exact
  weighted objective. See `LITERATURE_MATRIX.md`.
