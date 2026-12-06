# Final novelty statement (Section 78)

## Recommended statement (≈ 240 words; supported by the completed review)

> We study deadline-constrained scheduling of information-acquiring operations under progressive information. Each
> world reveals itself through a common backbone of observations, and every launched operation incurs an
> irreversible charge.
>
> For the capacity-free case we give an exact acquisition structure. An observe-early, commit-late normal form
> dominates every feasible policy in both completion times and paid sets. As a result, the policies meeting a
> deadline vector have a least paid set in every world. A closed-form greatest start table identifies that set, and
> it yields the minimum sufficient vector budget, attained in all coordinates simultaneously.
>
> For finite renewable capacity these characterizations become necessary conditions. Our main new deduction couples
> capacity and information. Resource reasoning lower-bounds the first date at which two worlds can be told apart, and
> a mandatory operation of one world whose latest start precedes that date must be purchased in the other world as
> well. The inequality is strict, because observation precedes dispatch.
>
> We turn these deductions into independently checkable certificates and into deadline-charge implications inside an
> expected-objective master problem. We prove that the resulting bounds are valid. On exact references they close or
> materially reduce gaps left by the strongest earlier relaxation, while generic scenario grouping remains
> complementary.
>
> Classical disjunctive and energetic reasoning, conditional nonanticipativity, logic-based Benders decomposition and
> scenario grouping are used, not contributed.

## Stronger candidate (requires human confirmation of B5 and B19)

> "To our knowledge, this is the first work to derive lower bounds on information-distinction dates from cumulative
> resource reasoning, and to use them to force cross-world purchases under irreversible charges. It also gives the
> first exact parametric energetic bound with information-dependent presence along heterogeneous deadline rays."

Two conditions apply:
- Use this only after the full texts of Colvin & Maravelias (2008/2010/2011), Carlier–Jouglet–Sahli (Annals OR
  2024) and Menon–Fukasawa (2026) have been read and found not to contain these results.
- Even then, "to our knowledge" must remain.

## Conservative formulation (fully supported now)

> "We combine known ingredients (conditional nonanticipativity, detectable precedences, and logic-based cut
> generation) into an explicit, certified deduction scheme. It derives cross-world purchase obligations from resource
> contention that delays information. We prove the scheme sound and evaluate it against exact references. In the
> capacity-free case, the same structure is an exact characterization of least acquisitions and minimum budgets."

## Statements that must NOT be used

- "First to study resource-dependent information" (definitive novelty is not established).
- "Novel scheduling under endogenous uncertainty" (Goel–Grossmann; Colvin–Maravelias).
- "New propagation framework" or "new decomposition" (standard CP fixpoint; LBBD).
- "New scenario-grouping bound" (Sandıkçı et al.; Ryan et al.).
- "Exact finite-capacity scheduling" or "exact expected optimization".
- "Complete propagation" (LE is not exact).
- "Generalizes CSTN theory" (no claim about DC checking is made).
- "Reviewers will consider this novel", or any acceptance statement.
- "Human-verified proofs".
