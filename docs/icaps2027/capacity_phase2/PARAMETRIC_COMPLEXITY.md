# Complexity of the exact scalar relaxation

Notation:
* `m` worlds, `N` operations, `R` renewable resources;
* `n ≤ N` window jobs per world;
* `L = O(n)` arrangement lines per world and resource.

| Quantity | Bound | Reason |
|---|---|---|
| incidence thresholds | `O(m² N)` | one per `(w, o, v)` |
| regions | `O(m² N)` | thresholds plus the floor |
| envelope breaks per region | `O(m² N)` | a job's latest start is a min over at most `m` lines (plus `N` backward-precedence terms at W3) |
| fixed query `R(D)` | `O(m R n² log n)` | complete separator per world and resource (Lemma C) |
| vertex curves per piece | `O(L²) = O(n²)` | pairwise line intersections |
| breakpoints per curve | `O(n)` | ties of each `ω` |
| candidate zero crossings per piece | `O(m R n³)` | curves × breakpoints |
| S2 total | polynomial | binary search `O(log(m²N))` fixed queries; one region of piece following, at most `O(m² N · m R n³)` steps, each a fixed query |
| S4 total | polynomial, larger | all regions × all curves × `positive_set` |

**Proposition (polynomial exact scalar root).** For a fixed level `W`, `t_W` and
the robust, affine-charge and lexicographic scalar optima are computable in time
polynomial in `m`, `N`, `R` and the bit length of the exact rational data. This
follows from Theorem P4 and the counts above. Arithmetic is on rationals whose
size stays polynomial, because all candidates are solutions of 2×2 or 1×1 linear
systems in the input.

**What stays hard.** The expected-objective relaxation optimizes over a
*multidimensional* deadline vector. The earlier phases established binding
expected-objective hardness for the information model. Phase 2 does not claim
polynomial solvability of X5 or X6. Both use exponential worst-case cover
branch-and-bound and threshold cells, guarded by limits. When a limit is hit, the
reported value is still a valid lower bound, and the status says so.

**Observed cost (r3, `tables/T18_scaling`).** On 30 scaling models of up to 64
worlds and 82 operations, the exact W3 root takes at most 0.133 s single-threaded.
The X0–X6 hierarchy on models with up to 16 worlds takes at most about 0.6 s, with
subset enumeration capped at 4 worlds. See `NUMBERS_FREEZE.json → scaling`.
