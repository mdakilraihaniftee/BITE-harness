# Scheduling with a mandatory observation backbone

The input is a finite explicit support of strictly positive rational probabilities. Each world specifies a predecessor-closed set of mandatory physical operations, positive rational durations, outcomes and availability dates. Identities and the precedence DAG are common. A start purchases one physical execution irreversibly. Costs are nonnegative rational vectors. Each path must meet the same componentwise cap. At a timestamp the controller processes the whole observation batch before dispatch.

The policy knows the clock, past actions, completed backbone observations and survival of running backbone operations. Announced releases contribute when publicly observable. Residual jobs have invariant durations and outcomes. Their completions add no distinctions between worlds with the same history and actions. Guarded operations can launch before their guard is resolved only if speculative. Private consumption requires the physical artifact. Adopted consumption also requires proof of its producer's guard. A permitted negative observation fulfills its observation obligation.

| Result | Status | Details |
|---|---|---|
| N1–N4 | Proof established under stated assumptions | [Normalization](NORMAL_FORM_PROOF.md) |
| D1–D3 | Proof established for the residual representation | [Timing, releases and realization](TIMING_AND_EVENT_SEMANTICS.md) |
| R1–R6 | Proof established for explicit rational inputs | [Objectives and complexity](OBJECTIVE_COMPLEXITY.md) |
| C1 | Strong NP-completeness for the explicit chance model | [Objectives and complexity](OBJECTIVE_COMPLEXITY.md) |
| I1–I3 | Objective-dependent critical budget characterization | [Timing and releases](TIMING_AND_EVENT_SEMANTICS.md) |
| H1 | Lower bound and individual exactness with original replay | [Historical translation](HISTORICAL_TRANSLATION_SOUNDNESS.md) |

Evidence-ready completion is the end of the last world-required physical execution, with zero for an empty requirement set. Observable termination needs enough information to establish that all still-possible obligations are fulfilled. A host scheduler can impose a stricter return condition. Each theorem and the paper argument await independent human review.
