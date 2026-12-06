# Final assumption ledger

| id | assumption | used | enforcement |
|---|---|---|---|
| A1 | finite world support, positive rational masses, rational data | all | validate(); Fraction arithmetic |
| A2 | only backbone identities informative | T3.2-T3.5 | UNSUPPORTED_INFORMATIVE_DISCRETIONARY |
| A3 | start-independent backbone durations and outcomes | T3.2, T3.4 | UNSUPPORTED_START_DEPENDENT_OBSERVATION |
| A4 | world-invariant backbone releases; no public releases | T3.2, T3.3 | engine/checker/reference reject |
| A5 | TIMED dispatch with observation-before-dispatch; LOCAL_COMPLETION_EVENT and INFORMATION_EVENT policies are TIMED policies (necessary deductions only); exact references support TIMED and LOCAL_COMPLETION_EVENT | T3.2, T3.4, references | capacity_semantics.CAPABILITIES (C-17) |
| A6 | constant renewable capacities; nonnegative demands and charges; irreversible budgets; regular objectives | T3.1, T3.7-T3.9 | validate(); capacity_objective.validate |
| A7 | every duration is positive | T3.1, T3.2 | ENFORCED: BackboneModel.errors() (INVALID_WORLD_FIELDS) through validate(); plus independent require_positive_durations at engine, checker, reference and master (C-16) |
| A8 | symbolic checks bounded to enumerated structures and boxes (durations [1/2,6], deadlines [0,40]; releases, demands, capacities, charges fixed) | V-checks | BOUNDED_VERIFICATION |
| A9 | exact references exact only within their state/time budgets and contract | X10, B4, OPT | LIMIT rows excluded |
| A10 | DEADLINE deductions only for identities in M_w (evidence-ready completion) | T3.5, T4.1 | checker (C-13) |

Outside scope: multi-mode work, preemption, time-varying capacity, continuous distributions, informative discretionary identities, start-dependent observations, public or world-dependent backbone releases (rejected).
