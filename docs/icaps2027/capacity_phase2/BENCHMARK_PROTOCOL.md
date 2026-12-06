# Benchmark protocol (Additional Phase 2)

`preregistration.json` is in the run directory, with sha256
`5854b604a03207b223d71fc0c0600e4c48b05eb38704045f7a31755f3bbc6e4d`. It freezes
the source identity (sha256 of each of the 30 research modules), the protocol
and every population's IDs and digests **before** any held-out stage runs.
Changing a method requires a new run directory.

## Protocol

| Parameter | Value |
|---|---|
| main seed / development seed | 20270577 / 20270513 |
| workers / solver threads | 6 / 1 |
| primary window level | W3 |
| Reference D limits | 20 s, 400k states (flexible); 20 s, 200k states, `m ≤ 3`, `N ≤ 7` (development and fresh) |
| expected hierarchy limit | 20 s; subsets for `m ≤ 6`; 256 cells |
| Phase 1 CP limit | 0.5 s |
| symbolic timeout | 60 s per query |
| isolation | CPU only; no GPU, network, paid service or live tool execution |

## Populations

| Letter | Name | Count | Role | Composition | Digest (prefix) |
|---|---|---:|---|---|---|
| A | Regression and analytical | 35 rows | correctness | five-job witness; 53-vs-3; route consistency (5 modes); 7 contract corruptions; analytical shared witness | — |
| B | Interval | 80 | development | the five-job witness plus 79 job sets of 3–9 jobs in six kinds: random, tight, rational, staircase, nested and missed-interval | 3d4ff80c6875 |
| C | Parametric | 120 | development | 2/3 structured interaction, 1/3 sampled; 90 heterogeneous, negative or rational rays | b1f6f0aaa672 |
| D | Flexible shared-capacity | 140 | held-out | 70 sampled + 70 structured tiny models, all sharing the observation pool | a01a8b4970f8 |
| E | Development workload | 48 | development | 24 sampled (12 families) + 24 structured (8 interaction kinds) | 6ebe55cd4898 |
| F | Fresh frozen | 192 | **held-out confirmatory** | 144 sampled (12 families × 12) + 48 structured (8 kinds × 6) | d121ef8ed9a6 |
| G | Historical | 348 | retrospective | 240 held-out + 60 larger + 48 fresh archived originals | reconciled-record fingerprints |
| H | PSPLIB J30 | 48 + 48 | external overlay | Phase 1 dedicated overlay and new shared-resource overlay | Phase 1 archive sha |
| I | Parameter-symbolic | 24 | verification | 20 distinct structures, 2–4 worlds, 4–6 operations | 2178c9dd068f |
| J | Scaling | 30 | scaling | up to 64 worlds, 82 operations | e68e8250ccc9 |

The 8 structured interaction kinds are:
* delayed observation;
* forced acquisition;
* multi-world conflict;
* multi-interval;
* transfer vs coarse;
* dependent observation;
* timing informative;
* budget binding.

These are *deliberately constructed* witness families. Every headline count is
split by origin, sampled or structured (`tables/T19_witness_split`).

## Primary metrics (frozen)

* **Robust:** `phase2_robust_lower = max(Phase 1 combined, Phase 1 relaxation,
  W3 exact root)` against the Phase 1 best.
* **Expected:** X6 against `max(X0, X1, Phase 1 relaxation)`.
* **Policy:** best guided against best baseline, with 5 candidates each and
  independent replay.
* **Validity:** no lower bound above any verified upper bound or exact
  optimum, and every certificate verifies.

## Baselines

* E0–E3 separators.
* W0 and W1 windows.
* Phase 1 normalized, relaxation and combined bounds.
* The Phase 1 five-order dispatch portfolio.
* The Phase 1 CP-SAT comparator, on dedicated models.
* Reconciled historical evidence: the strongest previous lower and upper
  bounds, including exact references and closeout bounds.

## Exclusions

No family or instance was excluded after the freeze. The 9 fresh models that
are proven relaxation-infeasible (7 budget, 2 physical) are reported as such.
They are excluded only from finite-bound statistics, and the denominator
appears in every table.
