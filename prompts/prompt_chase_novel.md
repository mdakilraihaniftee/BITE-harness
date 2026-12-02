# PARSEC-VL — Gated-Tail Closure: Exact Speculative Scheduling, Information Value, and Complexity Characterization

## Final research implementation specification for ICAPS 2027

**Repository:** `/home/ai5377/BITE-harness`

**Expected branch:** `icaps_27`

**Research project:** PARSEC-VL — Parallel Adaptive Reasoning with Speculative Execution and Constrained Tool Budgets

**Primary research candidate:** Exact speculative scheduling through maximum-weight closure under irreversible expenditure.

**Advisor deadline:** Approximately 48 hours from December 2, 2026.

**Implementation strategy:** Two final research attempts, separated by a mandatory scientific validation gate.

**Current assignment:** Execute Attempt 1 completely. Prepare the evidence and decision required for Attempt 2. Do not automatically launch Attempt 2 if the central theorem fails validation.

---

# PART I — YOUR ROLE AND RESEARCH OBJECTIVE

## 1. Your role

Act as a senior researcher and research software engineer specializing in:

- Automated planning and scheduling.
- Combinatorial optimization.
- Network flow and maximum-weight closure.
- Complexity theory.
- Contingent planning.
- Nonanticipative policies.
- Stochastic scheduling.
- Irreversible resource constraints.
- Parametric optimization.
- Speculative execution.
- Exact-reference algorithms.
- Scientific experimental methodology.

You are joining a mature research project with extensive implementation and experimental infrastructure.

You have no previous conversational context.

This specification supplies the relevant research background, but you must inspect the actual repository, implementation contracts, retained experiments, and mathematical notes before modifying anything.

Do not treat the previous reports as unquestionable evidence.

The latest theoretical proposal was developed by an independent reviewer who did not have repository access. It is a candidate theorem, not an established result.

Your responsibility is to determine whether it is mathematically correct, implement the exact algorithm if possible, rigorously attempt to falsify it, identify necessary corrections, establish its actual applicability, and produce independently reproducible evidence.

---

## 2. Ultimate research objective

Previous PARSEC-VL investigations established important empirical findings but repeatedly failed to establish differentiated algorithmic superiority against strong generic methods.

The current objective is different.

We seek a structural characterization that:

1. Identifies a meaningful class of speculative scheduling problems.
2. Explains the form of an optimal nonanticipative speculative policy.
3. Reduces that optimization problem to a polynomial-time combinatorial problem.
4. Computes exact values without enumerating exponentially many dispatch subsets.
5. Relates speculation value and perfect-information value.
6. Establishes a meaningful complexity boundary.
7. Produces useful algorithmic consequences for broader scheduling instances.

The principal candidate is:

**Gated-Tail Closure (GTC)**

This is a provisional mechanism name. Do not claim the name, underlying network-flow method, or complete theory is novel before literature and mathematical verification.

---

## 3. Definition of research success

A successful investigation does not require every proposed theorem to be true.

It requires determining precisely which statements are true, which require stronger assumptions, and which are false.

The preferred outcome is:

```text
VALID STRUCTURAL THEOREM
+
EXACT POLYNOMIAL-TIME ALGORITHM
+
NONTRIVIAL COMPLEXITY BOUNDARY
+
INDEPENDENT CORRECTNESS VALIDATION
+
MEANINGFUL EXPERIMENTAL RELEVANCE
```

A strong fallback is a narrower valid theorem with explicit limitations.

If the proposed theory is false and cannot be corrected within the available research window, preserve the existing certified-headroom contribution and return a scientifically complete negative result.

Do not fabricate theoretical novelty or guarantee acceptance.

---

## 4. Advisor deadline and implementation scope

The user has approximately two remaining implementation attempts.

The advisor expects the completed research package within two days.

Use the following maximum internal allocations:

| Period | Primary objective |
|---|---|
| First 18 hours | Attempt 1: proof, exact algorithm, falsification, complexity investigation |
| Next 18 hours | Attempt 2: conditional algorithm development, generalization, final verification |
| Final 12 hours | Research freeze, advisor package, human-author review |

These are working limits, not promises of completion.

The coding agent must continuously prioritize the scientifically essential tasks.

Do not spend the entire period solving a few difficult instances or implementing optional extensions.

---

# PART II — TRIAL-AND-ERROR RESEARCH PROTOCOL

## 5. Investigate failures constructively

For every failed mathematical statement, solver discrepancy, or implementation error:

1. Preserve the failing instance.
2. Identify the exact theorem or implementation requirement being tested.
3. Minimize the counterexample.
4. Determine whether the failure concerns the mathematics, model contract, solver, transformation, arithmetic, or experiment.
5. Formulate a specific correction.
6. Implement the correction if mathematically justified.
7. Add a regression test.
8. Rerun the failing case.
9. Rerun the relevant validation population.
10. Document the attempt and outcome.

Do not repeatedly run an unchanged command.

Do not discard counterexamples because they reduce favorable results.

Do not silently restrict the generator after observing failures.

If a theorem requires stronger assumptions, state them explicitly and retain the counterexamples showing why they are necessary.

---

## 6. Bounded trial and error

Ordinarily, investigate at least two or three materially different correction attempts when a central proposed claim fails and a plausible repair exists.

Examples:

- Strengthen a theorem's assumptions.
- Correct the definition of a speculative set.
- Introduce dependency implications.
- Distinguish private and adopted artifact semantics.
- Modify the level-node representation.
- Derive a sound alternative lower bound.
- Restrict a complexity statement to a well-defined subclass.

Continue further only when the remaining issue is identifiable, the proposed correction is meaningful, and sufficient time remains.

Do not keep changing an experimental policy until it beats the baseline.

That would invalidate confirmatory evaluation.

---

# PART III — EXISTING PROJECT CONTEXT

## 7. Original PARSEC-VL architecture

PARSEC-VL extends OpenVLHarness, a tool-using multimodal agent framework.

The historical architecture includes:

- Coordinator and worker agents.
- Actor-local memory.
- Explicit dependency-aware execution.
- Shared renewable resource pools.
- Global and per-actor tool budgets.
- Irreversible physical call charges.
- Conditional tool operations.
- Speculative execution and evidence isolation.
- Valid adoption without unnecessary reexecution.
- Stochastic scheduling evaluation.
- Execution tracing.
- Investigation Studio visualization.

Historical execution modes:

| Mode | Description |
|---|---|
| OFF | Original execution |
| E0 | Sequential FIFO |
| E1 | Parallel FIFO |
| E2 | Critical-path scheduling |
| E3 | Evaluated action plans |
| E4 | Fixed-width speculation |
| E5 | Selective speculation and bounded replanning |

A newer host-declared conditional execution contract supports explicit finite worlds, fixed mandatory obligations, guarded operations, reusable identities, and robust affordability.

This host-declared contract is distinct from the natural model-facing action-plan interface.

Preserve both.

---

## 8. Existing implementation and evidence paths

Inspect the actual current paths, including:

```text
openvlharness/parsec_vl/
    contingent.py
    conditional_rollout.py
    contingent_decision.py
    research/
        admission.py
        headroom.py
        headroom_study.py
        recovery.py
        recovery_study.py
        matched_reference.py

openvlharness/multi_agent/
    budget.py
    obligations.py

scripts/
    parsec.py
    icaps_closeout_fresh.py
    icaps_headroom_analysis.py
    run_icaps_closeout.sh
```

Important reports:

```text
docs/ICAPS2027_PUBLICATION_RESEARCH_REPORT.md
docs/ICAPS2027_HEADROOM_RESEARCH_REPORT.md
docs/ICAPS_RECOVERABLE_SCHEDULING_RESEARCH_REPORT.md
docs/ICAPS2027_FINAL_CLOSEOUT_REPORT.md
docs/BENCHMARKS.md

docs/icaps2027/closeout/
docs/icaps2027/headroom_recovery/
```

Important existing output populations:

```text
outputs/parsec_vl/icaps2027-publication/final/

outputs/parsec_vl/icaps2027-headroom/run-20261130/

outputs/parsec_vl/icaps2027-recovery/run-20261130/

outputs/parsec_vl/icaps2027-closeout/run-20261202/
```

Verify actual locations and identities.

Do not create duplicate infrastructure unnecessarily.

---

## 9. Previous research findings

### 9.1 Affordability

For fixed obligations, let:

- \(P\): already-paid operation identities.
- \(A\): proposed unpaid operation identities.
- \(M_\omega\): mandatory operation identities in supported world \(\omega\).
- \(B_j\): budget coordinate.
- \(c_j(X)\): additive nonnegative cost of operation set \(X\).

The exact declared affordability test is:

\[
c_j(P\cup A\cup M_\omega)\leq B_j
\]

for every compatible world and budget coordinate.

Preserve this result and the production atomic budget implementation.

It characterizes affordability under fixed obligations, not arbitrary contingent recovery.

### 9.2 Previous algorithmic negative results

The strongest generic unavoidable-cost bound matched the specialized rollout bound.

Certificate reuse and repair did not establish meaningful superiority over standard incremental contingent search.

A development-selected scheduling portfolio failed to beat the strongest constant policy.

The new complete-route comparator reduced sequential alternative-fulfillment regret from approximately 36.83% to 0.98%.

These results establish that the next algorithm must compete against strong methods from the beginning.

---

## 10. Latest closeout results

The completed publication-critical closeout reported:

| Quantity | Primary 240 | Larger 60 |
|---|---:|---:|
| Exact nonanticipative certificates | 221 | 34 |
| Additional near-optimal certificates | 11 | 19 |
| Exact matched perfect-information values | 229 | 41 |
| Endpoint-proven zero information value | 77 | 34 |
| Historical achievable headroom | 83.38 | 331.66 |
| Bounded rollout improvement | 71.45 | 162.34 |
| Strong offline rollout improvement | 82.39 | 330.71 |

Objective effects are weighted ms-equivalent.

The larger replay-verified feasible portfolio has approximately 324.66 ms-equivalent achievable headroom rather than the historical 331.66.

The updated certified upper headroom is approximately 360.45.

Preserve the distinction between historical and replay-verified policies.

The previous independently verified targeted test result was 169 passing tests.

The latest full regression reports:

```text
1,144 passed
451 subtests passed
```

The branch-wide verifier previously passed 27 of 28 stages because of a transient collection error.

A clean final run remains desirable.

---

## 11. Most important existing admission findings

The corrected matched-proposal study contains:

```text
8,578 total proposals
6,976 affordable
1,602 unaffordable

4,700 speculation-containing proposals
3,098 affordable speculative proposals
1,602 unaffordable speculative proposals
```

Scenario-wise protection correctly classifies all declared affordability proposals.

Summed protection rejects 1,084 affordable speculative offers after mandatory bypass is restored.

The comparison distinguishes common-state, invariant-conditioned, policy-reachable, and trajectory-faithful classification.

Preserve all qualifications.

Do not infer algorithmic novelty from the exact affordability rule agreeing with its own ground truth.

---

## 12. Existing real-agent evidence

The retained benchmark suite covers:

```text
33 benchmark identifiers
198 investigations
182 distinct official examples
0 naturally declared parallel action plans
```

Some cross-worker overlap exists, but the advanced conditional plan scheduler has not been naturally exercised in ordinary investigations.

The real-tool six-plan study passed preflight with:

```text
72 physical-dispatch cap
0 actual service calls
```

No general physical speedup has been established.

This new research must explicitly concern declared conditional tool graphs unless additional direct evidence supports broader deployment claims.

Do not initiate another large downstream suite during Attempt 1.

---

# PART IV — PHASE 0: PRESERVATION AND RESEARCH GOVERNANCE

## 13. Preserve the repository

The repository may still contain an uncommitted staged merge from `proj654` into `icaps_27`.

Inspect:

```bash
pwd
git status
git branch --show-current
git rev-parse HEAD
git diff --stat
git diff --cached --stat
```

Check the merge state and unmerged index entries.

Preserve all existing user changes.

Do not:

- Reset or abort the merge.
- Commit or push without permission.
- Delete prior evidence.
- Overwrite historical outputs.
- Replace the existing scheduler with an experimental implementation.
- Reconfigure unrelated services.

---

## 14. New study organization

Suggested documentation:

```text
docs/icaps2027/gated_tail_closure/
```

Suggested experiment directory:

```text
outputs/parsec_vl/icaps2027-closure/<run_id>/
```

Suggested research source modules:

```text
openvlharness/parsec_vl/research/
    gated_tail_model.py
    gated_tail_closure.py
    gated_tail_bruteforce.py
    gated_tail_budget.py
    gated_tail_relaxation.py
    gated_tail_parametric.py
    gated_tail_study.py
```

Actual names should follow repository conventions.

The closure solver must initially remain isolated from the default production execution path.

Production integration is conditional on Attempt 2.

---

## 15. Required prospective documents

Before the main validation, create:

```text
RESEARCH_PROTOCOL.md
THEOREM_REGISTER.md
MODEL_CONFORMANCE.md
DEVELOPMENT_LOG.md
LITERATURE_MATRIX.md
REQUIREMENTS_ACCEPTANCE.md
```

The theorem register must distinguish:

```text
PROPOSED
PROOF_IN_PROGRESS
PROOF_ESTABLISHED
COMPUTATIONALLY_VALIDATED
COUNTEREXAMPLE_FOUND
REVISED_ASSUMPTIONS
UNSUPPORTED
PRIOR_ART_EQUIVALENCE
```

Every theorem should have:

- Exact statement.
- Assumptions.
- Proof.
- Known counterexamples.
- Reference class.
- Validation evidence.
- Complexity argument.
- Literature status.
- Human-author review status.

Passing numerical tests does not by itself prove a theorem.

---

# PART V — PRECISE FORMAL MODEL

## 16. Four operational policy classes

Define:

| Information regime | Observation-gated dispatch | Early conditional dispatch |
|---|---|---|
| Nonanticipative | \(V_0\) | \(V_1\) |
| Perfect information | \(W_0\) | \(W_1\) |

Use the same:

- Physical operations.
- Mandatory obligations.
- Costs.
- Durations.
- Renewable resources.
- Global and actor budgets.
- Artifact applicability.
- Evidence requirements.
- Evidence-ready stopping semantics.

Only two dimensions change:

1. Whether the scheduler knows the true supported world in advance.
2. Whether authorized conditional operations may execute before physical guard resolution.

Use the terminology **early conditional dispatch** or **guard-anticipating execution** where appropriate.

Under perfect information, executing a known-required operation early may not be speculation in the ordinary uncertainty-related sense.

The paper must not obscure that distinction.

---

## 17. Required reference ordering

For feasible matched minimization problems:

\[
V_1\leq V_0,
\]

\[
W_1\leq W_0,
\]

\[
W_0\leq V_0,
\]

\[
W_1\leq V_1.
\]

Do not assume an ordering between \(W_0\) and \(V_1\).

Verify these relationships independently.

If a class is infeasible, unsupported, or unknown, propagate its status correctly rather than replacing it with a fabricated finite value.

---

## 18. Speculation semantics audit

Before implementing the theorem, inspect how the current scheduler and references determine:

- Whether an operation is active.
- Whether its guard has physically resolved.
- Whether its necessity is known from current support.
- Whether the operation may execute privately.
- Whether its predecessors are completed.
- Whether its predecessors are adopted.
- When its physical charge occurs.
- When its evidence can satisfy a requirement.
- Whether its result may be reused.
- Whether speculative execution may reveal new information.

Produce an explicit semantic comparison between:

```text
PRIVATE_COMPLETED_DEPENDENCIES
ADOPTED_VISIBLE_DEPENDENCIES
PHYSICAL_GUARD_GATING
KNOWLEDGE_BASED_ACTIVATION
```

A theorem established for one must not be presented as exact for another without proof.

---

## 19. Initial theorem subclass

The reviewer proposes a theorem under assumptions A1–A7.

We require a more explicit contract.

### A1 — Fixed mandatory obligations

There is a finite explicitly represented supported world set \(\Omega\).

Each world has a mandatory operation set \(M_\omega\).

These sets are closed under required physical dependencies.

All required operations execute successfully under the supported model.

### A2 — Single fixed revelation

One mandatory observation reveals the true world at time \(\tau\).

Its completion time is fixed and independent of scheduling decisions within the subclass.

No earlier outcome, completion time, survival observation, or speculative result provides world information.

### A3 — Ample renewable capacity

All eligible operations can execute immediately without delaying another operation.

Include any actor-level, worker-level, and service-pool limits in this condition.

A large global worker count alone does not establish ample capacity if a particular tool pool remains constrained.

### A4 — World-invariant durations

Every operation has a known deterministic duration that does not vary across supported worlds.

No hidden duration information changes pre-revelation decisions.

### A5 — Nonbinding irreversible budget

Every speculative set relevant to the theorem is affordable in every supported world.

The first exact closure theorem should not include binding budget constraints.

### A6 — Additive irreversible costs

Costs are nonnegative and additive over distinct physical operation identities.

Physical charges occur at dispatch.

Each operation can be physically charged at most once under its valid reuse identity.

The objective is:

\[
J=\mathbb E[T_{\mathrm{evidence}}]+\lambda\mathbb E[C].
\]

Require \(\lambda\geq0\).

### A7 — Physical observation gating

Without early dispatch, designated conditional operations cannot start until their physical guard resolves.

With early dispatch, explicitly authorized operations may start when their physical predecessors are legally available.

Perfect information does not itself waive physical guard gating.

### A8 — Valid speculative dependencies

A speculative descendant may execute only if its required predecessor artifacts are legally accessible.

The initial theorem may assume private completed dependencies if necessary.

Any restriction or relaxation relative to production must be documented.

### A9 — Pre-revelation selection and post-revelation completion

Before revelation, the policy cannot use the true world.

After revelation, all required remaining operations may execute at their earliest legal times.

Optional operations that are no longer required must not be started unnecessarily.

### A10 — Evidence-ready completion

The objective ends when all required evidence has become valid and available.

Already-started unused work may continue to occupy resources and incur its irreversible charge.

Resource-drained time must not silently replace evidence-ready time.

---

## 20. Explicit unsupported conditions

The initial theorem must reject or separately classify instances containing:

- Policy-dependent revelation time.
- Timing-informative durations.
- Binding renewable resources.
- Binding irreversible budgets.
- Alternative fulfillment routes.
- Unknown or dynamic operation identities.
- Unmodeled physical failures.
- Cyclic dependencies.
- Unsupported speculative artifact access.
- Observations that can themselves be speculated in a way that changes information timing.
- Conditional work whose authorized inputs do not exist before its guard.

Do not silently map these instances into the exact theorem class.

A relaxed lower bound may later support some of them.

---

# PART VI — PHASE 1: THE GATED-TAIL THEOREM

## 21. Definitions

For each world \(\omega\):

- \(M_\omega\): required operation set.
- \(C=\bigcap_\omega M_\omega\): common mandatory operations.
- \(G_\omega\): operations physically gated by the revelation.
- \(L_\omega\): earliest-start makespan of the required DAG when the designated gate restrictions are removed but physical dependencies remain.
- \(\operatorname{tail}_\omega(o)\): longest duration-weighted path from the start of operation \(o\) to required evidence completion.
- \(h_\omega(o)=\tau+\operatorname{tail}_\omega(o)\).

Distinguish conditionality from physical gating.

Not every operation outside \(C\) is necessarily authorized to execute early.

Likewise, an operation belonging to every world may still be physically observation-gated.

The simplest theorem may restrict:

\[
G_\omega=M_\omega\setminus C.
\]

If using this assumption, state it explicitly.

Do not assume this identity holds throughout the actual repository.

---

## 22. Candidate makespan lemma

For a selected early-dispatch set \(S\), the reviewer proposes:

\[
T_\omega(S)=
\max\left(
L_\omega,
\max_{o\in G_\omega\setminus S}h_\omega(o)
\right).
\]

The inner maximum over an empty set must be handled consistently.

This formula follows from longest paths with release times if:

- Selected operations have their release restriction removed.
- Unselected gated operations have release time \(\tau\).
- Physical dependencies remain unchanged.
- Resource capacities do not constrain earliest execution.
- Evidence adoption is compatible with the modeled completion time.

Investigate and prove the exact statement for the supported contract.

---

## 23. Recommended proof structure

Add a virtual source and sink where helpful.

In an unlimited-resource deterministic DAG with release times:

\[
t_o=
\max\left(
r_o,
\max_{u\in\mathrm{pred}(o)}(t_u+d_u)
\right).
\]

The completion time is determined by the largest release-time-plus-tail contribution.

For the single-gate model:

\[
r_o=
\begin{cases}
\tau & o\in G_\omega\setminus S,\\
0 & \text{otherwise}.
\end{cases}
\]

Derive the makespan formula through a rigorous longest-path argument.

The proof must account for:

- Physical predecessor edges.
- Required observation completion.
- Common operations.
- Conditional descendants.
- Any mandatory adoption delay.
- Valid evidence completion.

This is a candidate proof approach, not permission to assume the result holds in the production contract.

---

## 24. Critical issue: selected sets versus actually paid operations

The reviewer's initial cost expression is:

\[
\lambda\sum_{o\in S}c(o)(1-p_o).
\]

This is valid only when selecting \(o\) causes an irreversible pre-revelation execution in every relevant world history.

If \(o\) cannot start before \(\tau\), then it need not be speculatively charged.

If \(o\) depends on an unselected gated predecessor, removing its own gate may not make it executable early.

Therefore, prove that the optimized closure can be converted into a canonical speculative set whose selected operations actually start before revelation.

Potential approach:

1. Restrict benefit-level requirements to operations whose gated tail exceeds \(L_\omega\).
2. Show that such an operation has an ungated earliest start before \(\tau\).
3. Show that any necessary gated ancestor has a sufficiently large tail to belong to the same or an earlier threshold requirement.
4. Remove unused or non-beneficial selected operations under a canonical tie-breaking rule.
5. Validate the actual early-start operation identities by independent simulation.

This argument may establish that useful threshold sets already contain the needed gated ancestors.

Do not assume it without proof.

If explicit dependency implications are needed, include them.

If the original closure theorem cannot accommodate valid speculative execution without changing its objective, revise the theorem's scope.

---

## 25. Static policy sufficiency

The reviewer proposes that a static pre-revelation speculation selection is optimal within the subclass.

Prove or refute the following:

Because:

- There is no new information before \(\tau\).
- Durations are fixed.
- Renewable resources do not constrain execution.
- Irreversible budget is nonbinding.
- Costs are incurred once per selected operation.
- Starting a legal selected operation earlier cannot worsen the objective.

There exists an optimal policy that chooses its pre-revelation operations in advance and starts each at its earliest legal time.

Important:

This does not mean every selected operation starts at time zero.

It means a static selection of early permissions is sufficient, with execution respecting dependencies.

The policy must stop launching unnecessary operations after revelation.

Show that delaying a selected operation before \(\tau\) cannot improve the operational objective under the stated assumptions.

---

## 26. Private versus adopted-dependency theorem variants

Attempt the theorem in the following order.

### Variant P — Private completed dependencies

Speculative descendants may consume valid private completed predecessor artifacts before the observation.

This is the natural starting point for the gated-tail formula.

### Variant A — Adopted visible dependencies

A speculative predecessor must be adopted before a dependent operation may start.

If adoption waits for revelation, the effective release structure changes.

Investigate whether:

- A modified release-time DAG remains sufficient.
- Only a restricted set of directly speculatable operations is needed.
- The same closure theorem applies after transforming the eligibility sets.
- The private variant is only a lower bound for the adopted variant.

Do not conflate these results.

Produce an exact classification of which existing research references and production execution paths correspond to each theorem variant.

---

# PART VII — PHASE 2: MAXIMUM-WEIGHT CLOSURE SOLVER

## 27. Construct benefit levels

For each world, define the distinct gated-tail values exceeding its ungated makespan:

\[
H_{\omega,1}>
H_{\omega,2}>
\cdots>
H_{\omega,k}>
L_\omega.
\]

Set:

\[
H_{\omega,k+1}=L_\omega.
\]

Create a benefit-level node \(y_{\omega,\ell}\) with weight:

\[
b_{\omega,\ell}
=
p_\omega
(H_{\omega,\ell}-H_{\omega,\ell+1}).
\]

Selecting that level requires all eligible gated operations whose gated tail is at least \(H_{\omega,\ell}\).

The selected benefit levels represent reductions from the fully gated makespan.

Verify the threshold direction carefully.

Do not invert the required operation set.

---

## 28. Operation-node weights

For an operation \(o\), define:

\[
p_o=
\sum_{\omega:o\in M_\omega}p_\omega.
\]

Under the canonical actual-pre-revelation dispatch condition, define expected waste:

\[
w_o=c(o)(1-p_o).
\]

The closure operation node has weight:

\[
-\lambda w_o.
\]

Shared operations receive one operation node, not one separately charged node per world.

Required physical charges contribute the constant:

\[
K=
\lambda\sum_\omega p_\omega c(M_\omega).
\]

The closure objective accounts only for additional expected speculative waste.

Verify this decomposition against actual per-world charge traces.

---

## 29. Exact maximum-weight closure construction

Create a directed network with:

- Source \(s\).
- Sink \(t\).
- Positive benefit-level nodes.
- Negative operation-cost nodes.
- Directed implication edges.

For each positive-weight node, add source capacity equal to its weight.

For each negative-weight operation node, add sink capacity equal to the absolute negative weight.

For each implication, add a sufficiently large capacity that prevents a minimum cut from violating closure.

Use a rigorously sufficient finite capacity.

For example, a capacity larger than the total finite selectable benefit is sufficient when cutting all source edges is always feasible.

Do not use an arbitrary machine infinity that can overflow or produce numerical errors.

Extract the selected closure from the appropriate residual reachability or canonical minimum-cut partition.

---

## 30. Exact arithmetic

Use exact rational or properly scaled integer arithmetic.

Probabilities, durations, and cost weights may be rational.

Requirements:

- Preserve exact probabilities.
- Preserve exact objective weights.
- Document common denominator scaling.
- Check integer overflow for the selected flow backend.
- Fall back to arbitrary-precision arithmetic when needed.
- Do not convert approximate floating-point equality into an exact theorem certificate.

If a high-performance floating-point solver is used for a scaling experiment, it must be separately identified and validated against exact results.

The proof of polynomial complexity must account for the input bit length.

---

## 31. Return a complete solution certificate

The solver should return:

```text
instance_identity
theorem_variant
assumption_validation
operation_count
world_count
gate_time
level_count
network_node_count
network_edge_count
exact_capacity_scale

selected_operation_ids
selected_benefit_levels

total_positive_weight
maximum_closure_value
minimum_cut_capacity
expected_waste

V0
V1
W0
W1

speculation_value
information_value_without_early_dispatch
information_value_with_early_dispatch
interaction_value

per_world_evidence_time
per_world_paid_identities
per_world_expenditure

solver_status
computation_time
certificate_verification_status
```

The exact class must also provide an independently replayable policy.

A numerical maximum-flow value alone is insufficient evidence that a valid speculative schedule attains the predicted objective.

---

# PART VIII — PHASE 3: COMPACT CLOSURE NETWORK

## 32. Dense reference construction

First implement the straightforward closure representation:

Each benefit level implies every operation required by that threshold.

This is the correctness reference.

Record its node and edge counts.

---

## 33. Compact threshold-chain construction

Investigate a compact equivalent representation.

For a world with decreasing threshold levels:

- Level \(\ell+1\) implies level \(\ell\).
- Level \(\ell\) implies only the operation group newly introduced at threshold \(H_{\omega,\ell}\).

The transitive implications should recover the complete required threshold set.

Prove that:

- Every dense-closure feasible selection maps to a compact-closure selection with equal objective, after canonicalizing levels where necessary.
- Every compact-closure selection satisfies the dense requirements.
- Both have the same optimum.
- Both recover a valid speculative operation selection.

Some zero-weight or tied selections may differ without changing the optimum.

Do not require identical arbitrary tie-breaking unless the canonical rules match.

---

## 34. Compact-network success criteria

Validate equality of:

- Maximum closure value.
- Minimum-cut value.
- Four reference objectives.
- Replayed objective.
- Valid selected operation dependencies.

Measure:

- Construction time.
- Network nodes.
- Network edges.
- Peak memory.
- Maximum-flow time.
- Total solve time.

Establish a complexity expression in terms of:

- Number of operations \(n\).
- Number of worlds \(m\).
- Number of world-operation incidences.
- Number of distinct threshold values.

The target is to avoid quadratic duplication of threshold implication edges.

This compact representation is a supporting algorithmic improvement, not automatically an independently novel contribution.

---

# PART IX — PHASE 4: EXACT QUADRANT VALUES

## 35. Candidate exact identities

Under the verified subclass assumptions, define:

\[
R=
\sum_\omega p_\omega
[T_\omega(\emptyset)-L_\omega].
\]

Let \(\Phi^*\) denote the maximum closure value.

The proposed identities are:

\[
V_0=W_0=
K+\sum_\omega p_\omega T_\omega(\emptyset),
\]

\[
W_1=
K+\sum_\omega p_\omega L_\omega,
\]

\[
V_1=V_0-\Phi^*.
\]

Hence:

\[
G_{\mathrm{spec}}=V_0-V_1=\Phi^*,
\]

\[
G_{\mathrm{early}}^{\mathrm{PI}}=W_0-W_1=R,
\]

\[
I_1=V_1-W_1=R-\Phi^*.
\]

By maximum-weight closure duality:

\[
R-\Phi^*=\operatorname{mincut}(s,t).
\]

This is the central candidate scientific result.

Prove each equality separately.

Do not establish one equality numerically and assume the others.

---

## 36. Correct zero-information-value condition

The reviewer incorrectly suggests that selecting every benefit level is sufficient for zero information value.

Correct this.

If all positive benefit levels are selected but the selected operations incur positive expected waste penalty, then:

\[
\Phi^*<R.
\]

Zero information value requires:

\[
\Phi^*=R.
\]

Equivalently, under the valid closure formulation, there must exist a closure attaining the entire positive benefit with zero total expected waste penalty.

At \(\lambda=0\), the waste penalty vanishes.

Under loose budgets and complete legal early-dispatch permissions, the information value may therefore be zero.

Validate all required assumptions.

---

## 37. Correct interaction terminology

Define:

\[
\mathcal I=
(V_0-V_1)-(W_0-W_1).
\]

Then, in the verified gating subclass:

\[
\mathcal I=-I_1\leq0.
\]

With this sign convention, negative interaction means advance information and early dispatch exhibit benefit-based complementarity.

Outside the theorem subclass, the sign need not remain nonpositive.

Do not impose this conclusion on contended, timing-informative, or policy-dependent observation problems.

---

## 38. Singleton-support structural certificates

Correct the existing information-gap analysis.

When there is exactly one possible world and both reference classes otherwise have identical semantics:

\[
V_{\mathrm{NA}}=V_{\mathrm{PI}}.
\]

This establishes zero information value without establishing the numerical optimum.

The previous audit identified eleven primary and six larger singleton instances lacking such structural certificates.

Verify these counts.

Report separately:

- Exact objective values.
- Endpoint-based zero-information certificates.
- Structural zero-information certificates.
- Multiple-world zero-information certificates.

Do not artificially increase exact-optimization coverage.

---

# PART X — PHASE 5: INDEPENDENT FALSIFICATION

## 39. Independent subset enumerator

Implement a solver that does not import:

- Closure-network construction.
- Closure threshold scoring.
- Closure-derived objective calculations.
- The gated-tail formula being tested.

For tiny instances, enumerate every candidate early-dispatch subset.

For each subset, independently simulate:

1. Legal operation dispatch.
2. Physical completion events.
3. Revelation.
4. Post-revelation mandatory execution.
5. Actual physical charges.
6. Valid evidence completion.

Use exact arithmetic.

Compare the simulated objective and per-world makespan with the candidate theorem.

---

## 40. Important limitation of subset enumeration

Enumerating static subsets validates the objective over static subsets.

It does not independently establish that static policies suffice.

Therefore, also compare against the existing event-driven exact nonanticipative scheduling reference or an independently implemented tiny event-policy enumerator.

The independent reference must allow all legal dispatch and waiting decisions in the declared policy class.

It must not reuse the static-policy assumption being tested.

This is essential to establish global optimality, rather than optimality within an assumed restricted family.

---

## 41. Mandatory falsification population

The reviewer proposes at least 5,000 random tiny subclass instances.

Use a staged design.

### Stage A — Handwritten smoke witnesses

Approximately 12–20 analytical instances.

### Stage B — Development falsification

Approximately 100 diverse tiny cases.

### Stage C — Frozen broad falsification

At least 5,000 tiny cases, if computationally feasible.

Target:

- Up to ten gated operations.
- Two to four supported worlds.
- Independent and shared operations.
- Parallel branches.
- Conditional chains.
- Multiple gated ancestors.
- Varying guard times.
- Different world-invariant durations.
- Zero and positive costs.
- Different rational probabilities.
- Different charge weights.
- Different physical dependency patterns.

All validation instances must satisfy the precise theorem contract being tested.

Do not remove a valid counterexample from the validation set.

If the proposed theorem is revised, preserve the counterexample and record why it falls outside the revised assumptions.

---

## 42. Existing exact-reference validation

Compare the closure algorithm against the general event-driven exact reference on approximately 200 tractable subclass instances.

Prioritize genuinely diverse topologies.

If runtime limits make 200 complete solves impossible:

- Record all attempted instances.
- Retain solver-limit outcomes.
- Report exact agreement only on completed matched references.
- Use the independent subset enumerator for the complete tiny population.
- Do not classify unresolved exact references as agreement.

The required correctness target is zero unexplained mismatches.

One genuine counterexample invalidates the affected theorem statement.

---

## 43. Adversarial cases

Include cases designed to expose:

- Selected descendants with unselected gated predecessors.
- Speculative operations whose earliest start is after revelation.
- Operations completing exactly at revelation.
- Guard-dependent input artifacts.
- Private versus adopted dependencies.
- Shared operations required in multiple worlds.
- Zero-cost operations.
- Equal benefit thresholds.
- Equal optimal closures.
- Unequal rational probabilities.
- Large rational denominators.
- Physical observation required under perfect information.
- Different supported worlds with identical obligations.
- No gated operation with a tail exceeding \(L_\omega\).
- Common operations extending the critical path.
- Incompatible early-dispatch permissions.

Explicitly test unsupported cases as rejection tests.

---

## 44. Counterexample governance

If the makespan formula fails:

- Determine whether the failure arises from physical release-time semantics, adoption semantics, or theorem assumptions.
- Minimize the failing graph.
- Attempt a justified correction.
- Rerun the independent simulator.
- Record the exact revised theorem.

If the closure optimum fails but the makespan formula holds:

- Investigate threshold construction.
- Investigate actual expected waste accounting.
- Investigate implication direction.
- Investigate canonical set extraction.
- Investigate prerequisite closure.

Do not simply narrow the generator until the test passes.

If the theorem cannot be repaired, stop the affected theory track and use the fallback plan.

---

# PART XI — PHASE 6: REQUIRED ANALYTICAL WITNESSES

## 45. Reviewer worked example

Construct:

- Guard duration: 100 ms.
- Two equiprobable worlds.
- World A requires \(a_1\rightarrow a_2\), each 100 ms.
- World B requires \(b\), duration 100 ms.
- Unit charges.
- Ample resources.
- Loose budget.
- Guard required in every world.

Expected required expenditure:

\[
\mathbb E[C_{\mathrm{required}}]=2.5.
\]

Fully gated expected evidence time:

\[
\mathbb E[T_0]=250.
\]

Ungated perfect-information expected evidence time:

\[
\mathbb E[T_{\mathrm{PI},1}]=150.
\]

Total early-activation benefit:

\[
R=100.
\]

At \(\lambda=50\), selecting early operations \(a_1,b\) should yield:

```text
Expected evidence-ready time: 150
Expected expenditure: 3.5
Objective: 325
Fully gated objective: 375
Optimal speculation value: 50
Perfect-information value with early dispatch: 275
Price of uncertainty: 50
```

These values depend on the precise valid dependency and adoption contract.

Verify them independently.

The example also disproves the incorrect claim that selecting all levels necessarily gives zero information value.

---

## 46. AND-coupled benefit witness

Construct two parallel conditional operations required together in one world.

Each operation independently produces zero makespan reduction.

Selecting both produces positive reduction.

Test the following policies:

- Independent immediate marginal gain.
- Independent critical-path score.
- Pair or bundle-aware heuristic.
- Exact closure.

This witness establishes a limitation of certain individual-operation scoring rules.

It does not by itself establish superiority over B-PASTE or other branch-level speculative planners.

---

## 47. Shared-operation witness

Construct multiple worlds whose useful threshold reductions depend on a common speculative operation identity.

Verify:

- The shared operation is physically charged once.
- Its expected waste is calculated from the union of worlds requiring it.
- Its benefit is credited across all appropriate world levels.
- Independent per-world accounting may fail to optimize the shared cost correctly.

Compare against a strong global subset or bundle-based baseline.

---

## 48. Adoption-boundary witness

Construct:

\[
a_1\rightarrow a_2
\]

with both conditional operations useful before the guard resolves.

Compare:

- Private completed-dependency execution.
- Adopted visible-dependency execution.

Verify whether the original closure formula matches both.

If not, establish the precise restricted theorem or relaxation relationship.

---

## 49. Information without speculation witness

Construct a contended instance where knowing the future world changes the optimal pre-revelation scheduling order even though early conditional dispatch is forbidden.

This should demonstrate why the zero-information-without-speculation theorem requires stronger assumptions than physical gating alone.

Do not force the result if the selected instance does not exhibit it.

Use independent exact search.

---

## 50. Additional required witnesses

Include:

- No useful gated-tail reduction.
- Zero charge penalty.
- Strictly positive charge penalty.
- Multiple optimal closures at a breakpoint.
- Tight budget blocking useful early dispatch.
- World-disjoint budgeted selection.
- Shared-operation budget hardness reduction.
- An unsupported timing-informative case.
- A case where naive single-revelation relaxation is invalid.
- A case where an explicitly justified relaxation is valid.

Every witness must have a precise expected mathematical result or a documented discovered outcome.

---

# PART XII — PHASE 7: PARAMETRIC CHARGE-WEIGHT FRONTIER

## 51. Value-function properties

For a valid static speculative set \(S\), define:

\[
\Phi_S(\lambda)=R(S)-\lambda W(S),
\]

where:

- \(R(S)\): expected makespan benefit.
- \(W(S)\): expected extra speculative expenditure.

Then:

\[
\Phi^*(\lambda)=\max_S\Phi_S(\lambda).
\]

For nonnegative costs, prove:

- Convexity.
- Piecewise linearity.
- Monotonic nonincrease.

The information value within the theorem subclass is:

\[
I_1(\lambda)=R-\Phi^*(\lambda).
\]

Therefore, it is concave, piecewise linear, and nondecreasing when \(R\) is independent of \(\lambda\).

Validate the assumptions.

---

## 52. Nested canonical closures

Investigate parametric minimum-cut theory.

Use a consistent canonical source-side or sink-side selection.

Prove or cite the correct nestedness result for the actual capacity parameterization.

Distinguish:

- Canonical optimal closure.
- All possible optimal closures.
- Zero-cost degeneracy.
- Equality at breakpoints.

An arbitrary solver's selected operation sets may not appear nested because of tie-breaking.

Do not treat arbitrary tie differences as a theorem counterexample without examining the canonical solution.

---

## 53. Exact parameter frontier

The mandatory initial implementation may evaluate a frozen finite charge-weight grid.

Suggested grid:

```text
0
10
25
50
100
125
250
500
1000
2000
```

Use exact arithmetic.

An optional stronger implementation computes the complete piecewise-linear frontier, including exact breakpoints.

Possible approaches:

- A verified parametric maximum-flow implementation.
- Recursive line-intersection search using exact closure oracles.
- Another established exact parametric optimization method.

Document the actual complexity.

Do not claim the entire frontier has the runtime of one ordinary maximum-flow call unless you implement or invoke a method with a proven corresponding bound.

---

## 54. Parametric validation

Validate on the tiny falsification population:

- Monotonic speculation value.
- Convex slopes.
- Nondecreasing information value.
- Concavity.
- Nested canonical optimal sets.
- Exact breakpoint behavior where available.

If a claimed property fails:

- Check numerical arithmetic.
- Check tie-breaking.
- Check objective decomposition.
- Check theorem-class membership.

Retain genuine counterexamples.

---

# PART XIII — PHASE 8: COMPLEXITY BOUNDARY

## 55. Complexity objective

The theory becomes scientifically stronger if it identifies where tractability ends.

Do not state a broad complexity table without proving the relevant decision problems.

The required boundary should distinguish:

- Explicitly represented finite worlds.
- Scalar versus vector budgets.
- Unit versus general integer costs.
- World-disjoint versus shared operation identities.
- Ample versus general renewable capacities.
- Fixed versus policy-dependent revelation.
- Fixed versus alternative fulfillment.

---

## 56. Loose-budget polynomial result

Once the closure theorem is valid, establish the input representation and network size.

Prove that:

- Longest-path calculations are polynomial in DAG size.
- Threshold sorting is polynomial.
- Closure construction is polynomial.
- Maximum flow is polynomial in the encoded input size.
- Schedule and certificate recovery are polynomial.

Do not claim polynomial time in an implicitly represented exponential scenario space.

The theorem assumes an explicitly represented finite supported world set unless a separate result proves otherwise.

---

## 57. Tight-budget formulation

At the initial valid state, for a selected actual early-dispatch set \(S\), robust affordability requires:

\[
c_j(S\cup M_\omega)\leq B_j.
\]

Equivalently:

\[
c_j(S\setminus M_\omega)
\leq B_j-c_j(M_\omega).
\]

This adds side constraints to the closure problem.

Ordinary maximum-weight closure does not automatically solve closure with binding budget constraints.

Do not pass a budgeted instance to the loose-budget exact solver and label the result feasible.

Investigate tractable restricted subclasses.

---

## 58. World-disjoint gated operations

Consider the restricted case:

- Each gated operation is required in exactly one world.
- One scalar irreversible budget.
- Unit charges.
- Fixed single revelation.
- Ample renewable capacity.
- Verified gated-tail threshold structure.

For each world \(\omega\), let \(s_\omega\) be the number of selected speculative operations in that world's group.

Let:

\[
X=\sum_\omega s_\omega.
\]

Then robust affordability can take the form:

\[
X-s_\omega\leq\sigma_\omega,
\]

where \(\sigma_\omega\) is the remaining world-specific budget slack.

Investigate a dynamic program that enumerates the total selected spend \(X\) and combines per-world threshold choices.

---

## 59. Budgeted dynamic-programming requirements

For each world, construct valid options containing:

```text
speculative operation set
operation count
benefit
expected waste
net objective improvement
dependency validity
```

Use canonical threshold sets where their sufficiency is proven.

For each candidate total spend:

- Enforce the world-specific robust constraints.
- Optimize the sum of world-option values.
- Track the exact total selected spend.
- Recover the selected operation identities.

Prove completeness of the threshold options.

Do not assume that choosing the best threshold independently per world yields a globally optimal budget allocation.

Derive actual time and memory complexity.

The reviewer suggests approximately \(O(|\Omega|n^3)\), but this must be derived from the implemented recurrence.

---

## 60. General integer charges

Investigate whether the world-disjoint scalar-budget case admits a pseudo-polynomial dynamic program over integer expenditure.

If asserting weak NP-hardness:

- Define the decision problem.
- Construct a complete polynomial reduction from an appropriate knapsack-type problem.
- Show every constructed instance satisfies the scheduling assumptions.
- Show both directions of the reduction.
- Explain how numerical input encoding affects complexity.

Do not claim weak NP-hardness merely because a dynamic program contains a budget dimension.

Do not extend the result to arbitrary multidimensional actor budgets without a separate proof.

---

## 61. Shared-operation hardness candidate

The reviewer proposes a reduction from densest \(k\)-subgraph or \(k\)-clique.

Given an undirected graph and integer \(k\):

- Create one unit-charge, unit-duration early-eligible gated operation per graph vertex.
- Create one mandatory revelation guard with duration \(\tau\geq2\).
- Create one supported world per graph edge \(\{u,v\}\), requiring the guard and both endpoint operations.
- Create an additional supported world requiring the guard and \(z\geq2\) dummy operations.
- Dummy operations have physical dependencies on the guard and cannot benefit from early execution.
- Set the total scalar budget to \(B=k+1+z\).
- Set the charge penalty to zero.

In the dummy world, at most \(k\) vertex operations may be speculatively charged.

In each edge world, the makespan improves only if both endpoints are selected early.

The optimization therefore corresponds to selecting at most \(k\) vertices maximizing the number of induced edges.

---

## 62. Hardness proof corrections and obligations

The hardness reduction must explicitly establish:

1. Polynomial instance construction.
2. Positive rational probabilities with polynomial encoding length.
3. Fixed observation completion time.
4. No earlier information.
5. Legal early dispatch of vertex operations.
6. Dummy operations cannot produce speculative benefit.
7. All required mandatory work is affordable initially.
8. Robust affordability imposes the intended cardinality limit.
9. Other world constraints do not introduce unintended restrictions.
10. Every selected vertex set corresponds to a legal schedule.
11. Every relevant legal policy maps to a selected vertex set.
12. Objective threshold corresponds exactly to the original graph decision problem.
13. The proof's strength under bounded numerical quantities.

If isolated vertices create operations that appear in no mandatory world, either handle them correctly or remove them through a justified preprocessing step.

A reduction using multiple explicit worlds must remain polynomial in the original graph size.

If the reduction establishes NP-hardness but not the stronger statement claimed, report the weaker proven result.

---

## 63. Small computational reduction validation

For a collection of small graphs:

- Enumerate all vertex subsets of size at most \(k\).
- Compute the densest induced subgraph objective.
- Construct the scheduling instance.
- Independently enumerate speculative selections.
- Verify equality of the translated objectives.
- Verify the affordability constraints.
- Verify the decision-threshold equivalence.

Computational validation does not replace the formal reduction proof.

It helps identify construction errors.

---

## 64. Renewable-contention boundary

The general renewable-resource-constrained scheduling class can contain known NP-hard precedence-constrained makespan problems.

Investigate a precise reduction.

Do not claim that any amount or form of renewable contention is sufficient for strong NP-hardness.

Some special resource-constrained scheduling classes are polynomial.

State exactly:

- Number and type of workers.
- Whether worker count is fixed or part of the input.
- Duration restrictions.
- Precedence restrictions.
- Resource types.
- Number of supported worlds.

Use a verified classical complexity result.

The contribution may be the complete tractability map rather than novelty of the underlying classical hardness result.

---

## 65. Progressive revelation extension

The reviewer suggests a maximum-weight closure construction using release-by-observation-tree variables.

Treat this as optional.

Do not make it part of the mandatory first theorem.

Investigate only if the single-revelation proof and validation are complete.

Potential difficulties:

- Costs may be incurred at different observation-tree nodes.
- A speculative operation started at an ancestor is reused in descendants.
- Different branches may need different release decisions.
- Physical dependencies may cross observation boundaries.
- Observation times may depend on scheduling.
- A threshold requirement may not be representable by one release variable.

A valid extension must prove the exact objective representation and policy correspondence.

Validate against independent event-driven enumeration.

Do not claim polynomial tractability of progressive revelation merely because an observation tree can be drawn.

---

# PART XIV — PHASE 9: SOUND CLOSURE-BASED RELAXATIONS

## 66. Research objective

The exact theorem's assumptions may be too restrictive for many existing PARSEC-VL graphs.

To make the contribution more useful, investigate whether its solution supplies a stronger valid lower bound for general instances.

This is potentially the most important bridge from the new theory to the existing production research.

---

## 67. Relaxation validity condition

Let \(V_{\mathrm{original}}\) be the original optimal nonanticipative objective.

Let \(V_{\mathrm{relaxed}}\) be the closure-solvable relaxation.

To establish:

\[
V_{\mathrm{relaxed}}\leq V_{\mathrm{original}},
\]

prove that every original feasible policy can be mapped to a relaxed feasible policy with objective no larger.

Do not infer this solely from some constraints being removed.

A transformation that simultaneously introduces a more restrictive observation or release condition may not be a valid relaxation.

---

## 68. Straightforward candidate relaxations

Potentially remove:

- Renewable capacity constraints.
- Worker availability limits.
- Binding irreversible expenditure caps.
- Adoption restrictions, where private completed dependencies are a valid relaxation.
- Additional speculative permission restrictions, if all newly admitted actions are explicitly part of the mathematical relaxation.

Preserve physical required work and charge semantics unless deliberately relaxing them and labeling the resulting lower bound accordingly.

An information relaxation must not accidentally remove a mandatory observation operation from the cost objective.

---

## 69. Critical single-revelation transformation

The reviewer suggests revealing the full world when the first informative observation completes.

This is not automatically sound.

For the relaxed revelation time \(\tau_{\mathrm{relax}}\), establish that it occurs no later than any information event relevant to the original policy class, if the relaxation requires static pre-revelation choices.

Consider:

- Initially known observations.
- Timing-informative completion.
- Survival information.
- Optional probes.
- Speculative probes.
- Policy-dependent probe start times.
- Multiple independent observations.

A sound positive lower bound on the earliest possible information time may be useful.

If no positive bound is established, using time zero may be safe but substantially weaker.

Do not invent a positive revelation time simply to strengthen the resulting closure bound.

---

## 70. Guard eligibility relaxation

Replacing all progressive gates with a single artificial gate can introduce additional restrictions.

For every original operation, verify that the relaxed eligibility rules do not prohibit an operation earlier than the original model permits.

Common mandatory work may remain executable before revelation.

Previously guarded operations may need their gates removed entirely if a common valid artificial release cannot be established.

If the transformation cannot be proved sound, return:

```text
UNSUPPORTED_RELAXATION
```

and use an existing valid lower bound.

---

## 71. Duration relaxation

For instances with world-dependent durations, do not simply replace durations by their expectation.

Expected durations are not generally safe deterministic lower bounds on a stochastic makespan.

Possible sound approaches may use:

- Per-operation minimum supported durations.
- Explicit per-world deterministic relaxations.
- A separately proved lower-duration construction.

However, a transformation must also preserve the intended information and nonanticipativity relationships.

Investigate applicability rather than assume universal support.

---

## 72. Root-state relaxation first

Initially implement lower bounds for complete root instances.

Do not immediately implement arbitrary mid-execution state relaxation.

Residual states include:

- Already-paid operations.
- Running operations.
- Remaining durations.
- Pending reservations.
- Adopted versus private artifacts.
- Updated compatible worlds.
- Conditional obligations already satisfied.
- Changed resource occupancy.

State-level bounds require a separate proof of correct residual cost and timing treatment.

Root-bound validity is sufficient for the mandatory first investigation.

---

## 73. Lower-bound verifier

For every supported relaxed instance, record:

```text
original_instance_id
original_policy_class
relaxation_id
removed_constraints
changed_information_semantics
changed_release_semantics
changed_duration_semantics
changed_dependency_semantics
cost_mapping
mapping_proof_reference
closure_lower_bound
historical_lower_bound
matched_exact_value_if_available
validation_status
```

Validate:

\[
L_{\mathrm{closure}}\leq V^*_{\mathrm{original}}.
\]

An observed lack of violations is necessary but does not replace the proof.

Reject any unsupported transformation.

---

## 74. Existing 348-instance application

Apply the proved relaxation where possible to:

```text
240 historical primary problems
60 historical larger problems
48 existing fresh structural problems
```

For every case report:

- Exact theorem applicability.
- Relaxation applicability.
- Unsupported assumptions.
- Existing valid lower bound.
- New closure lower bound.
- Strongest combined lower bound.
- Bound improvement.
- Additional optimality certificate.
- Additional speculation-value certificate.
- Additional information-value certificate.

Use:

\[
L_{\mathrm{combined}}
=
\max(L_{\mathrm{existing}},L_{\mathrm{closure}})
\]

only when both bounds refer to the same target objective and policy class.

Do not require 348 numerical closure bounds if some transformations are mathematically unsupported.

Require an explicit disposition for all 348 cases.

---

# PART XV — PHASE 10: CERTIFIED SPECULATION VALUE ON EXISTING POPULATIONS

## 75. Reuse established exact references

The existing repository contains extensive adopted-dependency and perfect-information reference values.

Reuse valid records when their:

- Instance identity.
- Cost objective.
- Speculation semantics.
- Physical gating.
- Information availability.
- Dependency class.

match the new comparison.

Do not recompute every expensive reference unnecessarily.

Only solve missing or incompatible classes.

---

## 76. Matched no-early-dispatch transformation

For a given base problem, disable early conditional dispatch without deleting mandatory requirements or changing durations, costs, capacities, or worlds.

Verify the transformation with structural hashes and explicit field comparison.

The two variants must differ only in the intended permission.

Cases originally lacking speculative permissions remain negative controls.

Do not artificially introduce early permissions into historical cases merely to increase observed gains.

---

## 77. Certified speculation-value intervals

For:

\[
L_0\leq V_0\leq U_0,
\]

\[
L_1\leq V_1\leq U_1,
\]

use:

\[
\max(0,L_0-U_1)
\leq V_0-V_1
\leq U_0-L_1.
\]

Classify:

```text
EXACT_ZERO
EXACT_POSITIVE
CERTIFIED_POSITIVE
CERTIFIED_NEAR_ZERO
UNRESOLVED
INFEASIBLE_CLASS
UNSUPPORTED_CLASS
```

A positive speculation-value certificate requires a valid lower bound on the no-early-dispatch optimum exceeding a verified feasible early-dispatch policy value.

A zero certificate can follow from:

\[
L_1=U_0.
\]

Do not infer zero from failure to discover an improvement.

---

## 78. Information and interaction intervals

Compute matched intervals for:

\[
I_0=V_0-W_0,
\]

\[
I_1=V_1-W_1.
\]

For:

\[
\mathcal I=V_0-V_1-W_0+W_1,
\]

use exact values where available.

Otherwise derive valid bounds using the four objective intervals.

Optionally tighten them using the known class-order constraints.

A small linear optimization over the four unknown objective values can provide tighter certified intervals.

Use exact arithmetic or independently verified rational endpoints where feasible.

Do not infer an interaction sign from an interval containing both positive and negative values.

---

## 79. Correct scheduling-headroom decomposition

For a feasible no-early-dispatch baseline \(\pi_0\):

\[
J(\pi_0)-V_1
=
[J(\pi_0)-V_0]+[V_0-V_1].
\]

The first term is ordinary scheduling headroom.

The second is the additional value of early dispatch.

A further decomposition is:

\[
J(\pi_0)-W_1
=
[J(\pi_0)-V_0]
+[V_0-V_1]
+[V_1-W_1].
\]

Do not use the existing speculative protected-base policy as \(\pi_0\) unless it has been validly restricted.

This analysis should clarify how much of the previous scheduling improvement genuinely depends on speculation.

---

## 80. Deterministic and uncertain populations

Report separately:

- Singleton support.
- Multiple distinct supported worlds.
- Multiple worlds with identical required obligations and operational behavior.
- Decision-relevant uncertainty where identifiable.

The previous independent audit found:

```text
Primary:
60 singleton cases
180 multiple-world cases
28 endpoint-zero information certificates among multiple-world cases

Larger:
15 singleton cases
45 multiple-world cases
25 endpoint-zero information certificates among multiple-world cases
```

Verify the counts.

Do not inflate uncertainty-related findings using deterministic controls.

---

# PART XVI — PHASE 11: LITERATURE AND NOVELTY CHECK

## 81. Mandatory focused literature investigation

The closure reduction is established.

Minimum cuts have previously been used for project selection, compiler speculation, project crashing, and other combinatorial optimization problems.

The novelty claim must concern the specific scheduling structure and its consequences.

Investigate the following references:

### Classical closure and parametric optimization

- Picard, maximum closure of a graph.
- Rhys, project selection.
- Balinski, project selection and closure.
- Gallo, Grigoriadis and Tarjan, A Fast Parametric Maximum Flow Algorithm and Applications.
- Phillips and Dessouky, minimum-cut project crashing.
- Discrete time–cost tradeoff complexity.

### Conditional scheduling and speculative compilation

- Incorporating Speculative Execution in Exact Control-Dependent Scheduling.
  https://bears.ece.ucsb.edu/cad/papers/DAC94.pdf
- A Systematic Approach to Branch Speculation.
  https://escholarship.org/uc/item/9hq0d4t5
- Cai and Xue's minimum-cut speculative code-motion and PRE literature.
- Allocation and Scheduling of Conditional Task Graphs.
- Stochastic conditional task graph scheduling.
- Conditional DAG complexity and shared-node structures.
  https://ir.cwi.nl/pub/30164/cdag.pdf

### Modern speculative execution

- PASTE.
  https://arxiv.org/abs/2603.18897
- B-PASTE.
  https://arxiv.org/abs/2604.16469
- Speculative Actions.
- TomasuLLM.
- INTENT.
- Agent JIT.
- Relevant speculative tool-call planning methods.

### Other threshold-closure applications

- Exact memory–time optimization for prefix-cached LLM serving.
  https://arxiv.org/abs/2610.02766

Verify every bibliographic identity before publication.

---

## 82. Targeted novelty searches

Search specifically for:

1. Speculative execution reduced to maximum-weight closure.
2. Conditional scheduling with release-time threshold closure.
3. Branch speculation with expected makespan and execution waste.
4. Time–cost tradeoff under common release times.
5. Early activity activation in stochastic project networks.
6. Exact speculative scheduling in high-level synthesis.
7. Maximum closure with shared conditional tasks.
8. Budgeted closure and knapsack-constrained closure complexity.
9. Perfect-information value represented by network cuts.
10. Parametric speculation selection under increasing execution penalties.

Read method and theorem sections where accessible.

Do not describe abstract-only access as complete review.

---

## 83. Required literature method cards

For each highly relevant work record:

- Bibliographic identity.
- Access status.
- Problem formulation.
- Objective.
- Information semantics.
- Resource assumptions.
- Irreversible costs.
- Conditional execution semantics.
- Exact versus heuristic method.
- Mathematical reduction.
- Complexity result.
- Direct overlap with Gated-Tail Closure.
- Material differences.
- Consequences for the novelty claim.

If prior work contains the same theorem in substance, cite it and withdraw the stronger originality claim.

A new application domain is not sufficient evidence of new optimization theory.

---

## 84. Critical B-PASTE correction

Do not describe B-PASTE as merely an independent operation-level heuristic.

Its reported mechanism maintains multiple future branch hypotheses and evaluates speculative execution subgraphs using expected critical-path reduction.

The AND-coupling witness establishes a limitation of independent operation scoring, but may not distinguish the proposed closure solver from a competent bundle-aware B-PASTE-style policy.

Therefore:

- Read the actual B-PASTE method.
- Identify its branch and beam semantics.
- Adapt the strongest relevant mechanism fairly.
- Label the adaptation clearly.
- Include a bundle-aware comparator in Attempt 2.

Do not claim full reproduction of the external system if only its scheduling principle is adapted.

---

# PART XVII — ATTEMPT 1 EXPERIMENTAL DELIVERABLES

## 85. Mandatory Experiment A — Exact theorem verification

Deliver:

- Precise theorem statement.
- Corrected assumptions.
- Mathematical proof.
- Independent subset-enumeration results.
- Independent event-policy exact-reference results.
- Counterexample log.
- Dense and compact closure equivalence.
- Valid replayed policies.

Target zero unexplained discrepancies.

---

## 86. Mandatory Experiment B — Four-class identity verification

For the valid subclass, compare:

```text
V0
V1
W0
W1
```

against independent references.

Verify:

```text
V0 == W0
V0 - V1 == maximum_closure_value
W0 - W1 == total_positive_level_weight
V1 - W1 == minimum_cut_capacity
```

These exact identities apply only if their assumptions are proved.

For broader instances, report the general reference ordering rather than imposing subclass identities.

---

## 87. Mandatory Experiment C — Complexity witnesses

Deliver:

- Loose-budget polynomial complexity proof.
- World-disjoint unit-charge dynamic-programming investigation.
- Shared-operation hardness reduction.
- Small exhaustive computational validation.

General integer-charge and progressive-revelation claims are conditional.

If their proofs remain incomplete, label them unresolved rather than including them in the established complexity map.

---

## 88. Mandatory Experiment D — Parametric objective behavior

Deliver:

- Exact finite-grid charge-weight evaluation.
- Convexity and monotonicity checks.
- Canonical nested closure checks.
- Breakpoint examples.
- Complete frontier if implemented correctly.

Distinguish finite-grid verification from an exact complete parametric frontier.

---

## 89. Mandatory Experiment E — General-instance applicability

For all 348 existing problems, determine:

- Exact theorem applicability.
- Sound relaxation applicability.
- Unsupported status.
- Valid existing lower bound.
- New bound, where applicable.
- Any strengthened certificate.

The number of actual supported instances is itself a research finding.

If the theorem applies only to a small subclass and the relaxation is weak, report that.

Do not transform unsupported instances and claim exactness merely to increase coverage.

---

## 90. Preliminary scaling experiment

Before the end of Attempt 1, demonstrate that the closure implementation handles a meaningful size increase.

Suggested pilot:

```text
20 operations
50 operations
100 operations
200 operations
500 operations
```

Use several explicitly represented world counts.

Measure exact solution validity, construction time, flow time, total solve time, and memory.

Compare against brute force or existing exact references where tractable.

Larger scaling belongs primarily to Attempt 2.

---

# PART XVIII — GATE A: SCIENTIFIC DECISION

## 91. Separate validity from novelty

Do not use a single ambiguous pass/fail label.

Assess four separate gates.

### A1 — Mathematical validity

Pass only if the theorem has a complete proof under its explicitly stated assumptions and no unexplained counterexamples.

### A2 — Algorithmic correctness

Pass only if the implementation agrees with independent references and returns valid replayable policies.

### A3 — Prior-art differentiation

Assess whether the precise structural result is already known.

Possible statuses:

```text
PLAUSIBLY_DIFFERENTIATED
KNOWN_SPECIALIZATION
DIRECT_PRIOR_ART_EQUIVALENCE
LITERATURE_UNRESOLVED
```

Absence of a discovered prior theorem is not proof of firstness.

### A4 — Broader relevance

Determine whether the theorem:

- Covers a useful nontrivial scheduling class.
- Produces stronger valid bounds on broader instances.
- Establishes a meaningful complexity distinction.
- Suggests an efficient constrained scheduling mechanism.

---

## 92. Human proof review

Prepare a complete proof dossier for a human co-author.

The coding agent must not fabricate human sign-off.

Use:

```text
HUMAN_REVIEW_PENDING
HUMAN_REVIEW_APPROVED
HUMAN_REVIEW_REQUIRES_REVISION
```

according to actual author review.

Mathematical correctness, computational agreement, and human-author approval are separate statuses.

---

## 93. Gate A outcomes

### Outcome 1 — Strong candidate

- Valid theorem.
- Exact algorithm.
- Independent validation.
- Plausible prior-art differentiation.
- Useful complexity characterization.

Proceed to Attempt 2.

### Outcome 2 — Valid theorem but existing specialization

- Mathematical and algorithmic validity established.
- Closest prior work substantially overlaps.

Retain the theorem as an explicit specialization.

Proceed only with genuinely useful empirical or constrained-scheduling consequences.

### Outcome 3 — Narrower valid theorem

- Original theorem was too broad.
- A meaningful corrected restricted class remains.

Evaluate whether the narrower theorem is sufficiently significant before implementing the second phase.

### Outcome 4 — Invalid theory

- Genuine unresolved counterexamples.
- Incomplete proof.
- Invalid cost or information semantics.

Stop the affected closure claims.

Fallback to the existing four-class speculation and information-value investigation.

### Outcome 5 — Valid but practically weak

- The subclass solver works.
- Broader relaxation offers little value.
- Strong general methods remove the practical advantage.

Retain the structural result if scientifically worthwhile.

Do not force a production algorithm.

---

# PART XIX — CONDITIONAL ATTEMPT 2

The following tasks are not automatically authorized as part of Attempt 1.

Execute them after the user or research supervisor reviews Gate A, unless explicitly instructed otherwise.

---

## 94. Closure-guided speculation

If the theoretical core is valid, investigate a constrained scheduling policy provisionally named:

```text
Closure-Guided Speculation (CGS)
```

The purpose is to exploit the AND-coupled threshold structure when real renewable resources and irreversible budgets constrain execution.

The closure result is then a guide, not necessarily the exact constrained optimum.

---

## 95. Candidate CGS decision process

At an observable scheduling state:

1. Obtain the current compatible supported worlds.
2. Identify legal remaining operation identities.
3. Account for already-paid and running operations.
4. Construct a valid residual closure model or an explicitly approximate model.
5. Solve the relaxed speculative selection.
6. Extract candidate operation groups and threshold benefits.
7. Prioritize legal available operations.
8. Apply the actual scenario-wise affordability filter.
9. Apply renewable capacity constraints.
10. Atomically revalidate the final dispatch.
11. Recompute after relevant observations or state changes.

Do not dispatch an entire closure set blindly.

The loose-budget closure optimum may violate the original constraints.

---

## 96. Residual-state semantics

A residual closure model must account for:

- Existing paid expenditure.
- Irreversible costs that are already sunk.
- Running operations.
- Remaining operation durations.
- Already-adopted artifacts.
- Private completed artifacts.
- Current support.
- Pending reservations.
- Valid dependency readiness.

Do not charge already-paid work again.

Do not allow speculative reuse of an incompatible artifact.

If residual closure is only a heuristic, say so.

Do not describe its objective as a certified lower bound without a separate soundness proof.

---

## 97. Constrained-policy trial variants

Investigate a small bounded collection of meaningful variants.

### CGS-A — Strict closure filter

Only closure-selected speculative operations become candidates.

### CGS-B — Closure as a priority signal

Preserve all legal candidates but prioritize closure-selected operations.

### CGS-C — Bundle-aware admission

Evaluate threshold-required operation groups jointly before admitting their currently legal portions.

### CGS-D — Closure-guided rollout

Use the closure result to order candidates or initialize a feasible rollout incumbent.

This may preserve more opportunities than strict filtering.

Do not evaluate dozens of variations on the held-out population.

Select variants on a separate development set.

Preserve a strong base fallback.

---

## 98. Strong comparators

The constrained policy must compete against:

- Protected base.
- Canonical protected priority.
- Historical one-observation lookahead.
- Existing 8 ms anytime rollout.
- Generously bounded offline rollout.
- Strong critical-path heuristic.
- Independent per-operation expected-benefit heuristic.
- Bundle-aware or branch-aware heuristic.
- Appropriate B-PASTE-inspired adaptation.
- Generic exact reference where tractable.

For the exact subclass, additionally compare against:

- Exhaustive subset enumeration.
- Generic integer programming or another exact project-selection formulation.
- Existing event-policy exact search.
- Dense closure representation.
- Compact closure representation.

Do not claim algorithmic superiority based only on comparison against the old weak policies.

---

## 99. Policy safety

All proposed speculative dispatches must pass the existing production-compatible atomic affordability check.

Retain:

- Global budgets.
- Actor budgets.
- Pending reservations.
- Physical charge semantics.
- Valid cancellation behavior.
- Dependency and artifact constraints.

The new algorithm is not permission to bypass the existing ledger.

Require robust completion under the declared fixed-obligation contract.

---

## 100. CGS success criteria

Evaluate the computation–quality frontier.

A useful constrained method should establish at least one meaningful outcome:

- Comparable operational quality to 8 ms rollout at substantially lower measured decision cost.
- Better serialized objective than the strongest cheap policy.
- Better feasible incumbent quality within a matched planning deadline.
- Stronger valid bounds or fewer exact-search expansions.
- A useful structural advantage on a prospectively defined regime.

Report actual absolute and relative effects.

A method being statistically indistinguishable from a weak baseline is not sufficient.

If the constrained method underperforms, retain the negative result and do not promote it as the principal contribution.

---

# PART XX — ATTEMPT 2 GENERALIZATION

## 101. Matched-capacity intervention

The reviewer proposes 24 fresh base instances.

For each base instance, construct two versions:

1. Ample renewable capacity satisfying the theorem.
2. Constrained renewable capacity.

Keep all other properties identical:

- Graph.
- Durations.
- World support.
- Probabilities.
- Mandatory requirements.
- Guard.
- Early-dispatch permissions.
- Budget.
- Cost objective.

Evaluate all four information and early-dispatch classes.

This is a more interpretable intervention than the previous coupled factorial generator.

---

## 102. Prospective matched-capacity hypotheses

Within the verified theorem subclass:

- Closure equals the exact operational reference.
- \(V_0=W_0\).
- Information value with early dispatch equals the minimum-cut value.
- The interaction is nonpositive under the specified sign convention.

Outside the subclass:

- Do not assume these identities remain true.
- Investigate how contention changes them.
- Record positive, negative, and zero interactions.

The reviewer predicts that information value without speculation appears only in constrained variants.

Test this prediction under the matched-capacity experiment's particular assumptions.

Do not claim it for arbitrary observation-dependent scheduling problems.

---

## 103. Fresh structural diversity

Include genuinely different graph families:

- Independent conditional operations.
- Fork–join structures.
- Shared operation identities.
- Parallel co-critical operations.
- Long conditional chains.
- Common critical-path operations.
- Wide ready sets.
- Narrow ready sets.
- Tight and loose budgets, in appropriate separate studies.
- No-useful-speculation controls.

Freeze generator identity, seeds, and factor definitions before evaluation.

Do not alter the fresh population to make the proposed method appear better.

---

## 104. Scaling demonstration

Target sizes:

```text
200
500
1000
2000
5000 operations
```

and several world counts up to approximately 64.

The actual upper scale should depend on memory, graph density, and available CPU resources.

Measure:

- Graph generation time.
- Longest-path and tail computation.
- Threshold-network construction.
- Network size.
- Flow computation.
- Total wall-clock solve time.
- Peak memory.
- Verification time.
- Exact objective certificate.

Use both dense and compact representations where feasible.

The goal is to show practical polynomial-time exact solving in the verified subclass at scales inaccessible to exhaustive subset search.

Do not claim the general exact solver would necessarily time out unless the experiment actually checks an appropriate limit or establishes the relevant computational infeasibility.

---

## 105. Budget and charge sensitivity

For a small frozen subset:

- Vary charge weight.
- Vary budget slack.
- Vary shared-operation structure.

For loose-budget cases, exploit the exact closure frontier.

For binding budgets, use the proved dynamic program or general exact reference where tractable.

Re-optimize at each condition.

Do not assume monotonic speculation benefit under arbitrary budget changes.

The value-function monotonicity theorem in \(\lambda\) applies only to its verified subclass.

---

## 106. Broader downstream generalization

The user wants future research evaluated across more diverse task domains.

Retain this objective, but do not launch uncontrolled natural-agent evaluations while the new theorem is unverified.

For the final paper, the strongest immediate generalization is across conditional scheduling structures.

If time and authorization permit, prepare a small set of diverse host-declared workflows representing:

- OCR.
- Grounding and cropping.
- Counting and detection.
- Spatial evidence.
- Multi-image evidence acquisition.
- Search-related workflows.

These workflows should exercise the actual mathematical mechanism.

Distinguish:

```text
Analytical synthetic instances
Generated scheduling instances
Host-declared local runtime fixtures
Actual external visual tools
Natural model-generated plans
```

Do not present one category as another.

Actual natural-agent generalization remains unestablished.

---

# PART XXI — COMPUTATION AND STATISTICAL METHODOLOGY

## 107. Objective components

Always report separately:

- Expected evidence-ready time.
- Expected expenditure.
- Weighted operational objective.
- Root planning time.
- Expected planning time along execution histories.
- Serialized computation-adjusted objective.
- Deadline fallback frequency.
- Robust completion.

Do not subtract total offline computation across all explored worlds from an online expected objective.

Do not confuse simulated ms-equivalent with physical latency.

---

## 108. Timing comparisons

Use:

- Warm and cold measurements where relevant.
- Balanced or randomized policy execution order.
- Identical machine and worker configuration.
- Comparable input identities.
- Separate network construction and solver execution measurements.

Record shared-host load where available.

Report mean, median, quantiles, and meaningful paired differences.

Tiny root timing differences may be dominated by overhead and host variability.

A large difference in asymptotic candidate-space size does not automatically establish a practical runtime advantage at small graph sizes.

---

## 109. Statistical units

Use the graph instance or structural template as the appropriate unit.

Do not count:

- Supported worlds.
- Threshold levels.
- Candidate subsets.
- Solver repetitions.

as independent problem populations.

Report exact deterministic validation counts without unnecessary sampling uncertainty.

For empirical performance comparisons, use paired instance effects and template-aware analysis when justified.

Clearly distinguish exploratory historical populations from newly frozen confirmation.

---

# PART XXII — REPRODUCIBILITY AND PUBLICATION EVIDENCE

## 110. Suggested research CLI

Extend the existing research interface.

Example proposed commands:

```bash
.venv/bin/python scripts/parsec.py research closure --help

.venv/bin/python scripts/parsec.py research closure validate-model ...

.venv/bin/python scripts/parsec.py research closure witnesses ...

.venv/bin/python scripts/parsec.py research closure falsify ...

.venv/bin/python scripts/parsec.py research closure compare-exact ...

.venv/bin/python scripts/parsec.py research closure parametric ...

.venv/bin/python scripts/parsec.py research closure budgeted ...

.venv/bin/python scripts/parsec.py research closure hardness ...

.venv/bin/python scripts/parsec.py research closure historical ...

.venv/bin/python scripts/parsec.py research closure scaling ...

.venv/bin/python scripts/parsec.py research closure verify ...
```

These are suggested names.

Implement appropriate commands consistent with the repository and verify actual syntax.

---

## 111. Launcher tiers

Provide:

```text
smoke
pilot
attempt1
attempt2
verify
package
```

Attempt 1 should not depend on GPU or external tools.

Checkpoint long-running CPU validation.

Resume only compatible source, manifest, seed, and configuration identities.

Do not overwrite historical results.

---

## 112. Required output organization

Suggested structure:

```text
outputs/parsec_vl/icaps2027-closure/<run_id>/
    environment.json
    source_identity.json
    protocol.json

    model_conformance/
    theory/
    witnesses/
    falsification/
    exact_reference/
    dense_compact/
    parametric/
    budgeted/
    hardness/
    relaxation/
    historical/
    scaling/

    constrained_policy/
    fresh_capacity/

    tables/
    figures/

    independent_audit.json
    CLAIMS.json
    REQUIREMENTS_ACCEPTANCE.json
    GATE_A.json
    GATE_B.json
    NUMBERS_FREEZE.json

    REPORT.md
    REPRODUCIBILITY.md
    VERIFICATION.md

    delivery/
```

Unused conditional stages must be explicitly marked unexecuted rather than represented by misleading empty success files.

---

## 113. Required figures

Generate publication-quality vector figures.

### Figure 1 — Gated-tail structure

Show how multiple unresolved gated operations determine the evidence-ready bottleneck.

### Figure 2 — Maximum-weight closure

Show operation costs, threshold benefits, and implication edges.

### Figure 3 — Speculation and information value

Illustrate the four exact policy classes and the minimum-cut identity.

### Figure 4 — Exact scaling

Compare closure computation with exhaustive and generic exact references where available.

### Figure 5 — Parametric charge-weight frontier

Show speculation value, information value, and selected operation counts.

### Figure 6 — Complexity boundary

Present only proved tractable and hard subclasses.

### Figure 7 — Historical lower-bound improvement

Report actual applicable population coverage and additional certificates.

### Figure 8 — Constrained compute–quality frontier

Conditional on Attempt 2.

Every figure must derive from verified raw records or explicitly labeled analytical witnesses.

---

## 114. Required tables

Produce:

1. Theorem assumption table.
2. Exact policy-class semantics.
3. Analytical witnesses.
4. Falsification coverage and mismatches.
5. General exact-reference agreement.
6. Dense versus compact network comparison.
7. Parametric validation.
8. Complexity classification.
9. Budgeted dynamic-programming validation.
10. Hardness-reduction validation.
11. Historical applicability.
12. Lower-bound tightness.
13. Additional certificates.
14. Exact scaling.
15. Strong constrained-policy comparisons, if executed.
16. Fresh matched-capacity outcomes, if executed.
17. Literature overlap.
18. Verification status.
19. Failed hypotheses and unsupported extensions.
20. Final claim evidence.

Generate CSV, JSON, and suitable publication-ready table fragments.

---

## 115. Claim manifest

Each claim must record:

```json
{
  "claim_id": "...",
  "statement": "...",
  "status": "...",
  "theorem_variant": "...",
  "assumptions": [],
  "proof_reference": "...",
  "independent_validation": [],
  "population": "...",
  "objective": "...",
  "reference_class": "...",
  "effect_size": {},
  "limitations": [],
  "prior_art_status": "...",
  "human_review_status": "..."
}
```

The manifest must reject:

- General optimality claims from restricted-class validation.
- Minimum-cut information-value claims outside the theorem.
- Exact certificates using incompatible references.
- Unsupported complexity classifications.
- Universal complementarity claims.
- Unproved general lower bounds.
- Claims of physical acceleration from abstract scheduling.
- Fabricated human proof approval.
- Unsupported novelty claims.

---

## 116. Acceptance ledger

Include one explicit requirement entry for every central theorem, algorithm, experiment, and verification step.

Use:

```text
PASS
FAIL
BLOCKED
NEGATIVE_SCIENTIFIC_RESULT
UNSUPPORTED_THEOREM
DEFERRED_OPTIONAL
INSUFFICIENT_EVIDENCE
```

Distinguish implementation completion from scientific hypothesis success.

The negative outcome of a correctly executed falsification study is not a software failure.

An unexecuted validation is not a negative scientific result.

---

# PART XXIII — FULL VERIFICATION

## 117. Targeted tests

At minimum, add tests for:

- Valid subclass detection.
- Invalid assumption rejection.
- Physical guard gating.
- No hidden-world leakage.
- Private/adopted dependency distinction.
- Earliest legal dispatch.
- Actual irreversible charge timing.
- Correct shared operation costs.
- Gated-tail formula.
- Threshold direction.
- Benefit-node weights.
- Dense closure construction.
- Compact closure construction.
- Exact network capacities.
- Selected-set reconstruction.
- Independent objective replay.
- Four-class identities.
- Zero-information counterexample.
- Canonical optimal closure.
- Parametric tie behavior.
- Budgeted dynamic program.
- Hardness-reduction translation.
- Valid lower-bound transformation.
- Invalid revelation-time transformation.
- Unsupported relaxation.
- Historical reference compatibility.
- Unknown solver status.
- Exact and bounded gain intervals.
- Corrupted certificate rejection.
- Checkpoint identity mismatch.

Do not write tests that merely restate the same implementation expression.

Independent behavior validation is required.

---

## 118. Independent numerical audit

The audit should independently reconstruct:

- Makespan from release times and DAG dependencies.
- Actual expected physical expenditure.
- Closure objective from selected nodes.
- Cut capacity.
- Valid closure implications.
- Four-class objective identities.
- Gain and information intervals.
- Parametric properties.
- Historical certificate improvements.
- Budgeted feasibility.
- Hardness-witness correspondence.

Deliberately corrupt several records and verify the audit rejects them.

Avoid importing the same aggregation functions used to create the results.

---

## 119. Full repository regression

Run:

- Targeted theorem and closure tests.
- Existing headroom and recovery tests.
- Full Python regression.
- Applicable lint.
- Shell syntax checks.
- Research CLI checks.
- Existing experiment compatibility checks.

Latest reported historical baseline:

```text
1,144 Python tests
451 subtests
```

Perform a clean branch-wide verifier run before the final research package where feasible.

Do not claim 28/28 stages unless they actually pass.

---

## 120. Isolated reproducibility

Deliver:

```text
source.zip
research-evidence.tar.gz
review-evidence.zip
SHA256SUMS
environment.json
```

The anonymous review supplement should include enough material to reproduce the principal theorem validation without needing private repository history:

- Minimal scheduling model.
- Exact closure implementation.
- Independent brute-force simulator.
- General exact reference or a minimal independent reference.
- Generators or frozen manifests.
- Proof notes.
- Raw validation summaries.
- Exact certificates.
- Reproduction commands.
- Required dependency versions.
- Relevant negative results.

Respect the conference's current supplementary material constraints.

Verify anonymity and actual execution from an extracted archive.

Do not include `.env`, credentials, private account paths, or unauthorized dataset contents.

---

# PART XXIV — OPERATIONAL CONSTRAINTS

## 121. CPU-first research

Attempt 1 is an offline CPU investigation.

Use appropriate CPU parallelism for independent validation instances.

Check available storage and process limits.

Do not occupy every available system resource without considering shared-machine usage.

The previous project experienced a full `/home` filesystem.

Do not delete unrelated data.

---

## 122. GPU and external service constraints

Existing authorized configuration:

```text
Qwen: GPU 2
OCR/SAM3/depth: GPU 3
```

Do not touch GPUs 0 or 1 while other users occupy them.

Do not restart the existing router or external tool services without specific authorization.

The previous 1,500-call Serper cap was a total suite authorization, not a new remaining balance.

Reverse image search remains disabled.

New large downloads require approval.

No external service calls are needed to establish the closure theorem.

---

## 123. Preserve production behavior

Do not replace the existing runtime scheduler with the closure implementation during Attempt 1.

If Attempt 2 introduces a production-compatible experimental policy:

- Make it opt-in.
- Preserve existing modes.
- Preserve the original budget ledger.
- Preserve the actual capability lifecycle.
- Preserve artifact adoption.
- Retain a safe fallback.
- Rerun affected integration tests.

Do not introduce unnecessary Studio or benchmark UI work.

---

# PART XXV — FINAL PAPER POSITIONING

## 124. Preferred paper if the theory succeeds

Provisional title:

**Speculation as Project Selection: Exact Values of Early Dispatch and Information under Irreversible Budgets**

Alternative:

**Gated-Tail Closure: A Tractability Boundary for Budget-Constrained Speculative Scheduling**

Do not finalize the title until the theorem, prior-art comparison, and algorithmic relevance are established.

---

## 125. Candidate contributions

### Contribution C1 — Structural characterization

A precisely stated gated-tail makespan lemma and static-policy sufficiency theorem.

### Contribution C2 — Exact optimization

Maximum-weight closure reduction computing optimal early conditional dispatch in a nontrivial explicit-world subclass.

### Contribution C3 — Information value

A quantitative minimum-cut characterization of the gap between optimal nonanticipative and perfect-information scheduling within the verified subclass.

### Contribution C4 — Complexity boundary

Polynomial tractability for specified loose-budget and possibly world-disjoint unit-budget classes, contrasted with a proved hardness result for shared-operation tight-budget scheduling.

### Contribution C5 — Algorithmic extension

A valid closure-derived lower bound and possibly closure-guided constrained scheduling.

Only include C5 as an established advantage if supported by actual results.

---

## 126. Claims explicitly prohibited

Do not claim:

- First minimum-cut formulation of speculation.
- First maximum-weight closure application to scheduling.
- Exact optimal speculative scheduling in general.
- Exact production scheduling when only private-dependency semantics are solved.
- Polynomial optimization over arbitrary implicit world spaces.
- Strong NP-hardness for every kind of contention.
- Polynomial dynamic programming for arbitrary vector budgets.
- Universal nestedness of arbitrary tied optimal operation sets.
- Universal complementarity between speculation and information.
- A general valid lower bound without a policy-mapping proof.
- Superiority over B-PASTE based only on an individual-operation witness.
- General real-agent acceleration.
- Guaranteed ICAPS acceptance.

---

## 127. Fallback publication strategy

If the closure theory fails:

Retain the established paper:

**Admission Before Optimization: Certified Headroom in Budget-Constrained Speculative Scheduling**

Strengthen it with:

- Valid four-class early-dispatch comparisons.
- Certified speculation value.
- Deterministic versus multiple-world stratification.
- Correct information-value certificates.
- Consistent historical and replay reference identities.
- Final reproducibility.

If the theorem is valid but prior art establishes the same result, present it as a transparent specialization and determine whether the empirical or algorithmic consequences remain significant.

Do not discard the previous successful research package.

---

# PART XXVI — FINAL ATTEMPT 1 REPORT

## 128. Required report

Produce:

```text
docs/ICAPS2027_GATED_TAIL_CLOSURE_REPORT.md
```

Include the following sections.

### A. Executive verdict

Whether the theory and exact algorithm are established.

### B. Model semantics

Precise distinctions between physical gating, knowledge, private artifacts, and adopted artifacts.

### C. Assumptions and applicability

Which graph classes are supported.

### D. Gated-tail theorem

Formal statement, proof, and limitations.

### E. Static-policy sufficiency

Proof and independent event-reference validation.

### F. Maximum-weight closure algorithm

Construction, exact arithmetic, policy reconstruction, and complexity.

### G. Compact representation

Proof of equivalence and network-size improvements.

### H. Information-value characterization

Four quadrant values and corrected zero-price condition.

### I. Parametric behavior

Value-function and canonical nestedness results.

### J. Budgeted complexity boundary

Proved dynamic programs, reductions, and unresolved rows.

### K. Falsification experiments

All validation outcomes and counterexamples.

### L. General relaxation

Proof scope, applicability, tightness, and additional certificates.

### M. Existing population analysis

Results across the historical 348 problems.

### N. Scaling pilot

Runtime, memory, and exactness.

### O. Literature and novelty

Established overlap and possible differentiated contribution.

### P. Failed approaches

Every meaningful negative finding.

### Q. Verification and reproducibility

Tests, independent audits, archive identities, commands.

### R. Gate A decision

Whether Attempt 2 is scientifically justified.

### S. Recommended Attempt 2

The smallest strong next investigation.

### T. ICAPS contribution assessment

Short paper, long methodology paper, or fallback recommendation.

---

## 129. Mandatory final questions

Answer every question using actual evidence.

1. Is the gated-tail formula valid?
2. Under exactly which assumptions?
3. Does the theorem require private completed-dependency semantics?
4. Does it also apply to adopted-dependency execution?
5. Is static pre-revelation selection sufficient?
6. How are selected permissions distinguished from actual paid speculative work?
7. Does the closure construction return a valid optimal policy?
8. Does the compact network preserve the optimum?
9. What is the exact network complexity?
10. How many independent tiny instances were attempted?
11. How many exact agreements were established?
12. Were any genuine counterexamples found?
13. How were the counterexamples addressed?
14. How many existing event-driven exact-reference comparisons completed?
15. Do the four quadrant identities hold?
16. Does minimum-cut capacity equal the information gap in the verified subclass?
17. What is the correct zero-information condition?
18. Are the parametric properties proved?
19. Is nestedness established for a canonical family?
20. Is the complete parameter frontier implemented?
21. Is the world-disjoint unit-budget case polynomial?
22. Is the general-integer budget complexity established?
23. Is shared-operation tight-budget hardness proved?
24. What precise renewable-contention hardness claim is justified?
25. Is progressive revelation supported?
26. Is the broader closure relaxation mathematically sound?
27. How many of the 348 existing problems does it support?
28. Does it improve previous lower bounds?
29. Does it establish additional certificates?
30. What is the largest exactly solved subclass instance?
31. What is the strongest directly relevant prior work?
32. Is the proposed theorem differentiated from that work?
33. What scientific claims remain unproved?
34. Does the evidence justify Attempt 2?
35. What is the strongest potential ICAPS contribution?

---

## 130. Required final response format

Return actual results using this structure:

```text
OVERALL ATTEMPT 1 STATUS:
    COMPLETED / NOT COMPLETED

GATE A1 — MATHEMATICAL VALIDITY:
    ...

GATE A2 — ALGORITHMIC CORRECTNESS:
    ...

GATE A3 — PRIOR-ART DIFFERENTIATION:
    ...

GATE A4 — BROADER RELEVANCE:
    ...

GATED-TAIL MAKESPAN THEOREM:
    ...

STATIC-POLICY SUFFICIENCY:
    ...

PRIVATE VS ADOPTED SEMANTICS:
    ...

MAXIMUM-WEIGHT CLOSURE SOLVER:
    ...

DENSE VS COMPACT NETWORK:
    ...

FOUR-CLASS EXACT IDENTITIES:
    ...

INFORMATION-VALUE CHARACTERIZATION:
    ...

PARAMETRIC FRONTIER:
    ...

TIGHT-BUDGET DYNAMIC PROGRAM:
    ...

SHARED-OPERATION HARDNESS:
    ...

RENEWABLE-CONTENTION BOUNDARY:
    ...

PROGRESSIVE REVELATION:
    ...

INDEPENDENT FALSIFICATION:
    Attempted:
    Complete:
    Agreed:
    Mismatches:
    Counterexamples:
    Corrected:

GENERAL EXACT-REFERENCE VALIDATION:
    ...

HISTORICAL 348-INSTANCE APPLICATION:
    Exact subclass:
    Sound relaxation:
    Unsupported:
    Improved lower bounds:
    Additional certificates:

SCALING PILOT:
    ...

STRONGEST NEW SCIENTIFIC RESULT:
    ...

LITERATURE OVERLAP:
    ...

NEGATIVE RESULTS:
    ...

UNSUPPORTED CLAIMS:
    ...

HUMAN PROOF REVIEW STATUS:
    ...

MANDATORY REQUIREMENTS:
    Total:
    Passed:
    Negative scientific results:
    Failed:
    Blocked:

VERIFICATION:
    ...

SOURCE AND EVIDENCE DELIVERY:
    ...

ATTEMPT 2 RECOMMENDATION:
    PROCEED / PROCEED WITH REVISED SCOPE / DO NOT PROCEED

ICAPS SHORT-PAPER ASSESSMENT:
    ...

ICAPS LONG-METHODOLOGY ASSESSMENT:
    ...

REMAINING LIMITATIONS:
    ...
```

Provide exact paths, reproduction commands, raw numerical summaries, proof notes, failed attempts, and archive checksums.

---

# FINAL EXECUTION INSTRUCTION

The project has already completed extensive research and implementation.

The main remaining limitation is not software maturity.

It is the absence of a clearly differentiated theoretical and algorithmic mechanism.

The reviewer has proposed that optimal speculative scheduling under a fixed-revelation, ample-capacity, loose-budget contract may reduce to maximum-weight closure.

This is a promising hypothesis, but several parts of the original proposal require correction.

Your assignment is to establish the correct mathematical result, not simply implement the reviewer's formulas.

Your highest-priority tasks are:

1. Recover the exact scheduling semantics.
2. Prove or correct the gated-tail makespan lemma.
3. Establish whether static speculative selection is sufficient.
4. Implement exact dense and compact closure solvers.
5. Independently validate actual feasible schedules and irreversible expenditure.
6. Establish the four-class information-value identities.
7. Validate the correct parametric properties.
8. Investigate the budgeted tractability and hardness boundary.
9. Derive only mathematically sound broader relaxations.
10. Apply the valid methods to the existing research populations.
11. Check the closest literature.
12. Produce a decisive Gate A recommendation.

If the theory fails, investigate why.

If an assumption is missing, strengthen it explicitly.

If the cost model is wrong, correct it.

If the selected operations cannot execute legally, repair the policy correspondence.

If the lower bound is invalid, withdraw it.

If an external method already establishes the same result, acknowledge that.

If the constrained extension cannot beat strong baselines, retain the valid exact subclass result and report the negative finding.

Continue through meaningful trial-and-error investigation until the central scientific questions are answered within the available research window.

Do not stop at a superficial minimum-cut implementation.

Do not count brute-force agreement as a substitute for a proof.

Do not force positive performance or novelty claims.

Preserve the completed empirical research as a fallback.

The ultimate objective is a valid structural theorem, an exact algorithm that follows from that theorem, a meaningful tractability boundary, and independently reproducible evidence of why this advances the study of speculative conditional scheduling.

**Prove the structure first. Implement the algorithm second. Falsify both independently. Extend the method only when its foundation is established.**