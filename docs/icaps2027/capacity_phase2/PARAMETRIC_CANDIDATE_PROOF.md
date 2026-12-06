# Parametric candidate characterization — detailed proof obligations

This file expands P3 and P4 of `PARAMETRIC_INFORMATION_CAPACITY.md` into
checkable obligations. Each obligation names the code path that implements it
and the verifier step that re-checks it.

| # | Obligation | Argument | Implementation | Independent check |
|---|---|---|---|---|
| O1 | Incidence `(w,o,v)` active iff `t < θ` with `θ = (ℓ_v(o)+δ(w,v)−a_v)/b_v` | `D_v(t) − ℓ_v(o) < δ(w,v)` ⇔ `b_v t < ℓ+δ−a_v` and `b_v > 0` | `incidence_data`, `thresholds` | incidence path rebuilt with `independent=True`; `_independent_thresholds` |
| O2 | Regions are `[θ_k, θ_{k+1})`; constant job set and constant charge inside | O1 | `solve` regions, `paid_charge` | verifier checks BUDGET at the start and at every interior independent threshold |
| O3 | Inside a region every `q_j(t)` is a min of affine lines, hence concave and continuous; the envelope breaks subdivide the region into affine pieces | min of affine functions | `region_jobs`, `envelope_breaks`, `subregions` | `_affine_q` midpoint test at three interior points |
| O4 | Window non-emptiness `q_j(t) ≥ e_j` holds on an upward-closed set; its root is affine within a piece | O3; `q` non-decreasing | `window_root` | WINDOW_EMPTY items: `q(x) < e` and `q(y) ≤ e` with `q` affine on `[x, y]` |
| O5 | On a piece, vertex coordinates `(A(t), B(t))` are affine | intersections of lines with fixed normals and affine offsets | `vertex_curves`, `candidates_at` | PIECE items carry `(A, B)`; the verifier recomputes the windows |
| O6 | Excess along a vertex curve is continuous and piecewise affine; its breakpoints are the ties of `ω` terms | composition of min/max with affine functions | `piece`, `positive_set` | `_piece_positive` checks strict positivity at `x`, at every tie in `(x, y)`, and non-negativity at `y` |
| O7 | `E(t) = max over vertex curves` | Lemma R | `evaluate` uses the complete separator (Lemma C) | the verifier uses the arrangement reference `check_no_violation` at the root |
| O8 | `R` is upward closed | P2 | binary search over region starts | MONOTONE_EXCLUSION needs a fixed-query certificate at its right end, checked by `verify_query_certificate` |
| O9 | `t_W` is attained (closed half-line) | P3 | `follow` returns the first feasible point | root feasibility re-checked from independent rows |
| O10 | The weighted optimum lies among `{t_W} ∪ {θ > t_W}` | P1, with charge constant on regions and non-increasing | `solve` objective loop | the verifier enumerates independent thresholds and recomputes charges from independent paid sets |

## Mutations rejected

The mutation suite is `capacity_scalar_certificate.mutations`. It covers:
* root decreased;
* root increased;
* last coverage item removed;
* objective value decreased;
* relaxation level changed (a binding failure);
* offsets changed;
* a PIECE item extended beyond its positive part.

In r3, 604/604 mutations of Population C certificates were rejected. A true claim
that happens to coincide at another level is still rejected, because the
certificate is bound to the requested level.

## Half-integer endpoints

With parameter-dependent windows, interval endpoints of the form `((u−v)/2,
(u+v)/2)` can appear: an antidiagonal crosses a moving line of slope `+1` in
`(a, b)` space. Both the S2 and S4 code paths work in exact rationals and never
round endpoints. Population C includes rational and half-integer data.
