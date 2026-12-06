# Assumption and scope ledger (Additional Phase 2)

| # | Assumption | Used by | Consequence if dropped | Enforced how |
|---|---|---|---|---|
| A1 | Explicit finite world support with positive masses | all | expected objective undefined; X-levels need finite `m` | model validation |
| A2 | Positive rational durations, which may depend on the world | Lemma 0, P3/P4, Reference D | zero durations break the strict separation; floats break exactness | `Fraction` everywhere; floats rejected by the contract |
| A3 | Constant renewable capacities, non-negative demands | Lemmas 0, R, C; nesting | time-varying capacity is outside the separator's scope | validation; `G_unsupported_contracts` |
| A4 | Non-negative costs, irreversible per-world budgets | Fact F least paid sets, X6 cells | negative costs break the monotone charge | validation |
| A5 | TIMED dispatch, or LOCAL_COMPLETION_EVENT where stated | Lemma D, Reference D, Fact S | INFORMATION_EVENT is unsupported by Reference D and Reference A (Audit G) | explicit rejection |
| A6 | Nonanticipativity on physical observations, with separation derived from completions | Facts N/S, W3(a), symbolic encoding | free separation symbols could encode unrealizable information | the symbolic encoding derives σ from durations and outcomes |
| A7 | Strict incidence inequality `D − ℓ < δ` | Fact F, P3 | `≤` misplaces threshold roots | code and tests (boundary cases in Population C) |
| A8 | Regular objectives (non-decreasing in completions) | P1, X-T, Lemma D | non-regular objectives invalidate the left-shift dominance | the contract enumerates the five modes |
| A9 | Expected and mean objectives carry no offset or slope | X2/X3 lifts | the 53-vs-3 defect | `capacity_objective.validate` |
| A10 | Positive slopes on scalar rays | Theorem P | zero slope makes a world constant (use `+∞` offsets instead) | validation |
| A11 | No public releases and no world-dependent releases in Reference D | Reference D | unsupported, rejected | Audit G |
| A12 | Guards and adoption as in the Phase 1 eligibility rule | W3(c), Reference D | other guard semantics unverified | shared eligibility code reviewed; independent SMT model |
| A13 | Flexible observation starts: the backbone may be delayed | Reference D/A | none; this generalizes Phase 1 | Population D shares observation pools |
| A14 | Bounded verification boxes for symbolic checks | V1–V10 | evidence holds only for those structures | reported as BOUNDED |

## Scope boundaries (explicitly not covered)

* Multi-mode work, preemption, time-varying capacity and stochastic durations
  beyond the explicit support.
* Optimizing the original problem. Every Phase 2 lower bound bounds the
  *relaxation*. The original optimum is known only where a verified policy
  attains the bound, or a reference proves it.
* Polynomial solvability of the expected relaxation (X5/X6).
* W4 (capacity-aware window tightening).
* Production runtime, natural visual-agent adoption, latency.
