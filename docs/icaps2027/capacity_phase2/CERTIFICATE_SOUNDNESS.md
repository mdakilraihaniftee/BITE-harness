# Certificate soundness

Three certificate kinds are issued in Phase 2. Each is checked by a verifier
that recomputes from the problem and never calls the producing solver.

## 1. Fixed-query energetic overload (`capacity_energy.certificate` / `check_overload`)

**Contents:**
* world and resource;
* interval `[a, b)`;
* capacity;
* per-job `(key, e, q, p, d)` with its contribution and window provenance
  (mandatory, forced, transferred, guard or backbone).

**Checker:**
1. Recompute every window from the problem through the independent incidence
   path.
2. Recompute each `ω` exactly.
3. Check that the sum exceeds `capacity · (b − a)`.
4. Check that `a < b`.

**Soundness:** Lemma 0, together with the window validity results.

**Rejected corruptions (Audit H):**
* capacity raised;
* a contribution dropped;
* a job window altered;
* the interval inverted.

## 2. Global scalar relaxation certificate (`capacity_scalar_certificate.issue` / `verify`)

**Contents:**
* model and query fingerprints;
* objective identity;
* window level;
* the root `t_W`;
* a **coverage list** that partitions `(−∞, t_W)` into items:
  * `FLOOR`: `t` below the floor scalar;
  * `BUDGET`: least paid set unaffordable on a region;
  * `MONOTONE_EXCLUSION`: an infeasibility proof at a region start, extended
    left by P2;
  * `WINDOW_EMPTY`: some window has `e > q` on a sub-interval;
  * `PIECE`: on a break-free subregion, a named vertex curve has positive
    excess, recorded with its symbolic interval and affine coefficients;
  * `DEMAND_EXCEEDS_CAPACITY` / `INFEASIBLE_WINDOW`;
* the feasibility witness at `t_W`;
* for weighted objectives, the region list with least charges.

**Checker:**
1. Re-derive thresholds independently (`independent_rows` and
   `_independent_thresholds`).
2. Check that the items cover `(−∞, t_W)` without gaps.
3. Re-verify each item:
   * floors by arithmetic;
   * budgets by recomputing the least paid set;
   * monotone exclusions by a fixed query at the region start;
   * window emptiness at its endpoints;
   * `PIECE` positivity, by reconstructing the affine `q`'s from three interior
     points and evaluating the curve's excess on the closed sub-interval
     (`_piece_positive`).
4. Check feasibility at `t_W` with the fixed query.
5. Bind the level and the objective.

**Soundness:** by P1–P3, the coverage list proves `R_W(t)` false for every
`t < t_W`, and the witness proves `R_W(t_W)`. Hence `t_W` is the exact root. The
objective value then follows from the region charges (P1, part 3).

**Results:**
* 120/120 Population C certificates verify;
* 48/48 development and 183/183 fresh certificates verify. The 9 remaining
  fresh models are proven relaxation-infeasible, with status
  `INFEASIBLE_BUDGET` (7) or `INFEASIBLE_PHYSICAL` (2). No scalar certificate
  is issued for them, and no finite bound is claimed;
* 604/604 targeted mutations are rejected. The mutation kinds are
  `root_decreased`, `root_increased`, `coverage_item_removed`,
  `piece_extended`, `level_changed`, `offset_changed` and `value_decreased`;
* Audit H rejects all 10 semantic corruptions: wrong objective, wrong level,
  wrong kind and wrong model.

**Defect found during development:** a certificate issued at W3 could be
re-verified at W0 when the claim happened to hold there too. The checker now
binds the level. This is recorded in `DEVELOPMENT_LOG.md`.

## 3. Original interval certificate (`capacity_certificate.issue` / `verify_interval_certificate`, version `capacity-interval-v2`)

**Contents:**
* objective identity;
* lower-bound components;
* a policy start table;
* replay status.

**Checker:**
* replay the policy with the authoritative original verifier;
* recompute the lower bound from its components;
* check that lower ≤ upper;
* check the objective identity.

**Audit H rejections:** objective identity changed; lower bound raised by 100.

## What certificates do NOT certify

* A scalar certificate certifies the **relaxation** optimum. That optimum is a
  lower bound on the original optimum, not the original optimum itself.
* X5 `EXACT_CLOSURE` values are infima and are not attained.
* X5 `STALLED` values are valid lower bounds whose exactness is unproven. No
  certificate claims that they are exact.
* No expected-objective certificate is issued yet. X2–X6 bounds are justified
  by their recorded subset roots, each of which has a scalar certificate, and by
  the cover computation, which is recomputable. A packaged expected certificate
  is Phase 3 work.

## Observed false certificates

No false certificate of any kind was observed:
* every lower bound stayed at or below the Reference D exact optimum on all 140
  flexible models;
* every lower bound stayed at or below the CP-SAT exact optimum on 56 dedicated
  models;
* every lower bound stayed at or below the verified upper bound or known optimum
  on all 348 historical records;
* every lower bound stayed at or below the verified upper bounds on 240
  development and fresh models.
