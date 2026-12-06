# Complete fixed-query energetic separator (Gate B)

Implementation: `capacity_energy.py`. It provides:
* `separate`, the production O1/O2 sweep;
* `reference`, the independent arrangement enumeration;
* `certificate`;
* `check_overload`, the independent checker.

Proof: `INTERVAL_COMPLETENESS_PROOF.md`.

## Classical status (stated first)

The minimum-occupation function
`ω_i(a, b) = max(0, min(p_i, b − a, e_i + p_i − a, b − q_i))` is the classical
left-shift/right-shift energy (Erschler and Lopez; Baptiste, Le Pape and
Nuijten).

The fact that a finite set of intervals suffices for the energetic checker is
**established mathematics**:
* BLN prove it with the O1 × O2 ∪ O(t) families;
* Derrien and Petit (CP 2014) reduce the set;
* Ouellet and Quimper (CPAIOR 2018) give an O(n log² n) checker;
* Carlier et al. give O(α(n) n log n).

Phase 2 does **not** claim an original energetic characterization. Its
contribution here is:

1. **A repair of the Phase 1 implementation.** Phase 1 searched only endpoint
   pairs and omitted BLN's antidiagonal family `O(t)`. The five-job witness
   shows the omission matters.
2. **A self-contained completeness proof** for the exact rational
   (non-integer) setting used here. It is Lemma C: a maximizer has `a ∈ O1` or
   `b ∈ O2`, and the other endpoint is found by an exact one-dimensional sweep.
   The proof needs no integrality, so rational and half-integer optima are
   handled.
3. **An independent reference** with no shared search logic. It enumerates all
   vertices of the arrangement of the 9 kink lines per job plus the diagonal,
   in O(n³) time (Lemma R).
4. **An independently checkable overload certificate.** It records the world,
   resource, interval, capacity and per-job contributions, with each job's
   window and provenance. The checker recomputes everything from the problem.

## Separator levels E0–E6

E0–E4 are compared on the 80 job sets of Population B. The ground truth is the
arrangement reference.

| Level | Method | Exact maximum found | Misses |
|---|---|---:|---:|
| E0 | mandatory workload only | 15 | 65 |
| E1 | compulsory part (timetable) | 14 | 66 |
| E2 | Phase 1 selected intervals | 66 | 14 |
| E3 | Phase 1 endpoint pairs | 78 | 2 |
| E4 | complete O1/O2 sweep (Lemma C) | **80** | **0** |

Audit C also draws 300 fresh random rational job sets, independent of the frozen
population. The complete separator and the reference disagree on none of them.

E5 and E6 apply the complete separator to model windows. Here the separator is
fixed, and only the window source changes:
* **E4** uses ordinary mandatory windows (W0);
* **E5** uses coarse forced-acquisition windows (W1);
* **E6** uses full transferred original latest-start windows (W2/W3).

The comparison is between exact scalar roots. Counts are from
`tables/T07_window_ablation`.

| Population | E5 > E4 (W1 > W0) | E6 > E5 (W2 > W1) |
|---|---:|---:|
| C parametric (120) | 11 | 6 |
| development (48) | 9 | 0 |
| fresh held-out (192) | 39 | 0 |

**Separator ablation inside the full model.** We replace the complete separator
with E0, E1, E2 or E3 and recompute the W3 root by bisection bracket. The
counts below are models whose root becomes strictly weaker.

| Population | E0 | E1 | E2 | E3 |
|---|---:|---:|---:|---:|
| development (48) | 3 | 3 | 0 | 0 |
| fresh (192) | 18 | 19 | 4 | 0 |

**Interpretation.**
* On whole models, the Phase 1 endpoint method (E3) loses nothing.
* The antidiagonal family matters on adversarial job sets (2/80) but not, so
  far, on generated scheduling models.
* Ordinary energetic reasoning (E2 → E4) accounts for 4 fresh root
  improvements.
* Information-derived windows (E5 over E4) account for many more.

## Five-job witness

* Capacity 4.
* Jobs A(1, 2, 5, 3), B(1, 4, 3, 1), C(7, 11, 2, 3), D(6, 6, 6, 2), E(7, 9, 6, 2).
* E3 reports no overload. The true maximum overload is **1**, on `[8, 12)`: the
  energy is 17 against a capacity of 16.
* The left end lies on job C's antidiagonal.
* The interval `[15/2, 12)` quoted in the task has excess exactly 0. We record
  this as a correction to the task statement; the strict witness is `[8, 12)`.
* Figure F01 shows the job windows and the overload interval.

## Complexity

* Production: O(n² log n) per world and resource. That is O(n) anchors, each
  with one sorted sweep.
* Reference: O(n³) vertices × O(n) evaluation.
* Faster checkers exist in the literature. We did not implement them, because
  n ≤ 82 here and speed is not the scientific claim.

## Scope

Outside the scope of this separator:
* time-varying capacity;
* non-unit preemption;
* optional jobs whose presence is a decision rather than forced. These are
  omitted, which is sound but weaker;
* multi-mode work;
* edge-finding and not-first/not-last style propagation.

The separator is a **relaxation**. Passing it does not imply schedule
feasibility.
