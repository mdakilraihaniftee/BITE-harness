# Abstract drafts (Section 115)

Three variants for the human authors to choose from. Each number comes from `R4/FINAL_CLAIMS.json` and is bound to `FINAL_NUMBERS_FREEZE.json`: E1, E2 and E3 for the counts, T3.8 for the SMT queries. Claims, numbers and scope are the same in every variant; only emphasis and tone differ.

Abstract deadline: Dec 7 2026; full paper: Dec 14 2026 (23:59 UTC−12). The AAAI-27 style abstract limit applies; the variants are ~170–210 words.

**None of these has been approved by the human authors.**

---

## Variant A — conservative (recommended)

> In scheduling under progressive information, a planner pays irreversibly for operations whose results reveal the current scenario. Later decisions may differ only after two scenarios have been distinguished. We study deadline-constrained problems of this kind with shared acquisition budgets and renewable resources.
>
> For ample capacity, we give an exact acquisition structure:
> - an observe-early, commit-late normal form;
> - a closed-form greatest deadline table;
> - the least set of identities every feasible policy must pay for;
> - simultaneously attainable minimum budgets.
>
> Under finite capacity these characterizations become necessary conditions. We show that resource contention can *delay* the date at which scenarios become distinguishable, and that this delay can *force* additional irreversible purchases. We derive certified, parametric acquisition implications and conflicts, and a master problem whose optimum is a valid lower bound on the expected objective.
>
> On 318 generated models with exact original optima, a capacity-relaxation bound leaves 106 gaps. Capacity-conditioned cuts close or materially reduce 68 of these; a combination with generic scenario grouping, 88. All results come with independently checked certificates and exact-reference validation. The finite-capacity results are lower bounds, not exact optimization.

## Variant B — mechanism first

> When a scarce resource delays an observation, it also delays the moment at which a planner learns which scenario it is in. Any purchase that must be committed before that moment must then be made in every scenario that is still indistinguishable.
>
> We formalize this feedback between capacity and information for deadline-constrained scheduling with irreversible, budgeted acquisitions:
> - an exact capacity-free structure: normal form, greatest deadline table, least acquisitions and minimum budgets;
> - its transfer to finite renewable capacity as necessary conditions;
> - two new necessary deductions: a capacity-conditioned separation bound, and resource-induced acquisition forcing (strict inequality is necessary);
> - certified parametric cuts for an expected-objective master problem.
>
> A three-operation example shows contention delaying separation from 1 to 3 and forcing one extra purchase. Its optimum as a function of the charge weight has a breakpoint at 1/2.
>
> On 318 models with exact optima, the deductions close or materially reduce 68 of 106 relaxation gaps (88 with generic scenario grouping). Generic grouping is stronger on 30 of 165 models. On PSPLIB-derived instances there is no improvement over the strongest earlier bounds.

## Variant C — structure first (theory-oriented venues)

> We give an exact characterization of irreversible acquisition in deadline-constrained scheduling under progressive information with ample capacity:
> - observe-early, commit-late policies dominate;
> - feasible start times have a greatest element in closed form;
> - every feasible policy pays at least a computable least set;
> - minimum shared budgets are attained simultaneously.
>
> With finite renewable capacity these statements remain necessary. Capacity additionally conditions information: resource orders bound the earliest date at which two scenarios can be told apart, and identities that must start before that date are forced in all of them.
>
> We prove soundness of a certificate format for these deductions relative to its documented rules. We characterize which certificates may become cuts (presence implications and joint deadline–charge conflicts only), and prove validity of the resulting expected-objective master bound. Proofs await human review.
>
> Experiments on 318 generated models with exact optima confirm validity: 1157 certificates verified, 479 cuts confirmed, and 0 bounds above an optimum. The cuts close or materially reduce 68 of 106 relaxation gaps.

---

## Wording constraints (all variants)

- Never write any of the following:
  - "exact" for finite capacity;
  - "solves" or "optimal" for the master;
  - "novel" without the literature caveat;
  - "318 distinct graphs";
  - "88 attacks rejected";
  - anything implying human-reviewed proofs or acceptance.
- "Materially" means at least a 50 % gap reduction, and it must be defined in the paper.
- If the abstract cites 88, it must also say that generic scenario grouping contributes.
- Variant C's "proofs await human review" must be removed, or replaced by the authors' own statement, **only** after an actual human review.
