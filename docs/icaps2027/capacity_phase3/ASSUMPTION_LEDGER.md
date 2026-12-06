# Assumption ledger (Additional Phase 3)

Generated from `theorem-register.json` by `scripts/capacity3_manifests.py`.

| id | assumption | used by | enforcement |
|---|---|---|---|
| A1 | Explicit finite world support with positive rational masses; rational durations, releases, demands, capacities, charges and deadlines | all | model validation; Fraction arithmetic |
| A2 | Only backbone identities are informative; discretionary identities are noninformative | T3.2, T3.3, T3.4, T3.5 | engine and checker reject with UNSUPPORTED_INFORMATIVE_DISCRETIONARY |
| A3 | Backbone durations and outcomes do not depend on start times | T3.2, T3.4 | UNSUPPORTED_START_DEPENDENT_OBSERVATION |
| A4 | Backbone releases are world-invariant and there are no public releases | T3.2, T3.3 | UNSUPPORTED_WORLD_DEPENDENT_RELEASE / UNSUPPORTED_PUBLIC_RELEASE |
| A5 | Dispatch is TIMED or LOCAL_COMPLETION_EVENT under the post-observation convention (evidence completing at t is usable at t); INFORMATION_EVENT dispatch unsupported | T3.2, T3.4, references | explicit rejection |
| A6 | Constant renewable capacities; non-negative demands and charges; irreversible per-world budgets; regular objectives (expected E[T + lambda c], robust max T) | T3.1, T3.7, T3.8, T3.9 | validation; objective contract (capacity_objective.validate) |
| A7 | Identities with positive demand on a pool have positive duration | T3.1 | NOT ENFORCED by engine or checker in r2; holds in every Phase 3 population (0 violations, audit); guard is Phase 4 task P0-1 |
| A8 | Symbolic checks hold only on the enumerated bounded structures and parameter boxes | V-checks | reported as BOUNDED_VERIFICATION |
| A9 | Exact original references are exact only within reference_states=400000 and reference_seconds=30 and the supported contract | X10, B4, OPT comparisons | LIMIT rows excluded from exact counts |

## Explicitly outside scope

- INFORMATION_EVENT dispatch; public or world-dependent backbone releases; informative discretionary identities; start-dependent observations (all rejected as UNSUPPORTED).
- Multi-mode work, preemption, time-varying capacity, continuous distributions.
- Exact general expected optimization: every Phase 3 bound is a relaxation; exactness is stated only where an exact original reference or an attained verified policy matches.
