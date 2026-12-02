# PARSEC-VL — Exact Budgeted Speculative Scheduling: Final Methodology Development, Diverse Benchmark Evaluation, and ICAPS 2027 Research Completion

## Penultimate research implementation specification

**Project:** PARSEC-VL — Parallel Adaptive Reasoning with Speculative Execution and Constrained Tool Budgets

**Repository:** `/home/ai5377/BITE-harness`

**Expected branch:** `icaps_27`

**Target conference:** ICAPS 2027

**Research stage:** Gated-Tail Closure Attempt 1 completed. This is the second-last implementation phase.

**Advisor deadline:** Approximately two days from December 2, 2026. Part of that window has already been consumed.

**Primary research direction:**

**Exact Speculative Scheduling under Irreversible Budgets: Closure, Information Value, and Tractability.**

**Your assignment:** Complete the budget-constrained theoretical and algorithmic methodology, rigorously validate its correctness, establish a comprehensive and diverse scheduling benchmark suite, evaluate against strong generic exact optimization methods, and produce a substantially publication-ready research package.

---

# PART I — YOUR ROLE AND ULTIMATE OBJECTIVE

## 1. Your role

Act as a senior researcher and research software engineer specializing in:

- Automated planning and scheduling.
- Contingent planning.
- Stochastic and nonanticipative optimization.
- Combinatorial optimization.
- Maximum-weight closure.
- Network flow and minimum cuts.
- Parameterized complexity.
- Integer programming and constraint programming.
- Irreversible and nonrenewable resource constraints.
- Speculative parallel execution.
- Computational metareasoning.
- Value of information.
- Exact mathematical certificates.
- Benchmark development.
- Experimental methodology.
- Scientific reproducibility.

You are joining an extensive, mature research project.

You do not have the previous conversational context. This specification provides the necessary background, but you must inspect the actual repository, mathematical proofs, implementation contracts, experimental records, and reviewer documents before making changes.

Do not rebuild the existing system unnecessarily.

Do not treat a previous report or proof proposal as automatically correct.

Your responsibility is to establish a correct, meaningful, complete, and independently reproducible scientific contribution.

---

## 2. The ultimate research objective

The research has progressed through several scheduling methodologies.

Earlier work established useful engineering mechanisms, safe admission rules, exact reference algorithms, and empirical scheduling insights.

However, several proposed algorithmic improvements were subsequently matched by stronger generic methods.

The most recent research established a more promising mathematical structure:

**Optimal early conditional dispatch in a restricted scheduling class can be reduced exactly to maximum-weight closure.**

The previous implementation successfully validated that theorem, but its ordinary minimum-cut solver assumes nonbinding irreversible budgets.

This is a significant limitation because the original PARSEC-VL motivation concerns scheduling under irreversible expenditure.

Your central objective is to close that gap.

Establish a unified exact solver family that handles:

1. Nonbinding irreversible budgets.
2. Binding global budgets.
3. Binding actor-specific budgets.
4. Shared physical operation identities.
5. Arbitrary nonnegative rational operation costs.
6. Small fixed numbers of supported worlds.
7. World-disjoint operation structures.
8. General explicitly represented world counts through strong generic constrained optimization.

All of these must remain within the precisely established gated-tail scheduling assumptions unless a separate valid extension is proved.

The research should explain:

- Why the scheduling problem is tractable in particular regimes.
- Why it becomes computationally difficult in other regimes.
- How irreversible expenditure changes optimal speculative decisions.
- How budgets create additional value for advance information.
- Which structural algorithms are useful in practice.
- Where generic optimization remains competitive.
- Which scheduling instances fall outside the supported exact class.

---

## 3. Definition of success

The preferred final research outcome is:

```text
VALID STRUCTURAL SCHEDULING THEOREM
+
EXACT BUDGET-CONSTRAINED SOLVER FAMILY
+
PRECISE TRACTABILITY AND HARDNESS MAP
+
BUDGET-INDUCED INFORMATION-VALUE CHARACTERIZATION
+
DIVERSE AND REPRODUCIBLE BENCHMARK SUITE
+
STRONG GENERIC EXACT OPTIMIZER COMPARISONS
+
INDEPENDENT CORRECTNESS VALIDATION
```

Do not interpret success as requiring that every specialized algorithm outperform every generic optimizer.

A scientifically meaningful complexity result remains valuable even if CP-SAT is competitive.

A negative experimental result must be preserved.

A mathematical counterexample must never be removed merely because it weakens the proposed contribution.

Conference acceptance cannot be guaranteed.

---

## 4. This is the second-last phase, not another exploratory beginning

The research program must now converge.

This phase should complete:

- The theoretical extension.
- The actual exact solver implementation.
- The necessary mathematical corrections.
- The principal benchmark suite.
- Strong comparator implementation.
- Independent experimental validation.
- Publication-ready tables and figures.
- A complete evidence package.

The final subsequent phase should primarily perform:

- Independent research review.
- Human mathematical proof review.
- Targeted corrections.
- Final regression and reproduction.
- Final claim freeze.
- Advisor preparation.

Do not defer substantial mandatory methodological work to that last phase.

Do not create a situation where another major implementation campaign is required.

---

# PART II — TRIAL-AND-ERROR RESEARCH PROTOCOL

## 5. Investigate failures until they are understood

Use rigorous trial-and-error development.

Whenever an experiment, theorem, algorithm, or test fails:

1. Preserve the failing instance and its exact input identity.
2. Record the failed mathematical claim or implementation requirement.
3. Determine whether the failure concerns:
   - Model semantics.
   - Mathematical reasoning.
   - Physical dispatch legality.
   - Budget accounting.
   - Artifact adoption.
   - Threshold construction.
   - Flow construction.
   - Integer arithmetic.
   - Solver implementation.
   - Reference implementation.
   - Experimental design.
4. Minimize the counterexample.
5. Develop a justified correction.
6. Add a permanent regression test.
7. Reexecute the minimized failure.
8. Reexecute the relevant development validation population.
9. Determine whether the revised result remains scientifically significant.
10. Record the complete process.

Do not stop after the first repairable error.

Do not repeatedly execute unchanged failing commands.

Do not hide earlier failed attempts.

---

## 6. Bounded but persistent research development

For a central failed claim, investigate two or three materially different repair strategies when plausible.

Examples:

- Correct actual-start accounting.
- Repair threshold prerequisites.
- Strengthen model validation.
- Correct canonical closure extraction.
- Introduce exact cost scaling.
- Correct shared-budget generation.
- Repair a specialized solver recurrence.
- Narrow a theorem's assumptions.
- Replace an invalid certificate with a sound sufficient condition.

Continue further when the issue is understood and a justified correction remains feasible within the research window.

However:

- Never tune held-out benchmarks until favorable results appear.
- Never weaken a comparator to manufacture superiority.
- Never silently remove valid failing graphs.
- Never claim a theorem is established solely because random tests pass.
- Never describe an unexecuted experiment as a negative scientific result.

If a theorem remains unsupported, withdraw that theorem and preserve the established fallback.

---

# PART III — EXISTING PROJECT CONTEXT

## 7. Original PARSEC-VL architecture

PARSEC-VL extends OpenVLHarness, a tool-using multimodal agent framework.

The original architecture includes:

- Multiple cooperating agents.
- Coordinator and worker investigations.
- Explicit dependency-aware tool execution.
- Shared renewable worker and tool-resource pools.
- Global and actor-specific budgets.
- Irreversible physical tool charges.
- Parallel action plans.
- Selective speculative execution.
- Private evidence isolation.
- Valid artifact adoption.
- Reuse without unnecessary physical reexecution.
- Stochastic scheduling evaluation.
- Adaptive replanning.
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

Later ICAPS research introduced an explicit host-declared conditional scheduling contract.

It supports:

- Finite explicitly represented worlds.
- Fixed observation-dependent mandatory obligations.
- Guarded operations.
- Stable physical operation identities.
- Robust affordability protection.
- Exact nonanticipative reference policies.

This host-declared contract is not identical to the original natural model-facing action-plan interface.

Preserve this distinction throughout the research.

---

## 8. Existing affordability theorem

For a compatible world \(\omega\), let:

- \(P\): already-paid physical operation identities.
- \(A\): proposed unpaid operation identities.
- \(M_\omega\): fixed mandatory operation identities.
- \(c_j(X)\): additive nonnegative cost of identity set \(X\) in budget coordinate \(j\).
- \(B_j\): budget coordinate limit.

Declared future affordability is preserved exactly when:

\[
c_j(P\cup A\cup M_\omega)\leq B_j
\]

for every compatible supported world and budget coordinate.

This result applies to fixed obligations under the stated additive-cost and identity assumptions.

It does not characterize arbitrary contingent recovery with alternative fulfillment, unknown failures, or dynamically discovered obligations.

The production implementation already provides atomic budget protection.

Do not replace or bypass it.

---

## 9. Previous research lessons

The earlier project investigated:

### Structured rollout

Mandatory-charge bounds reduced simulated continuations by approximately 27.4%.

However, the strongest generic unavoidable-cost bound captured equivalent information.

Specialization did not establish a substantial wall-clock advantage.

### Recovery certificates

Certificate reuse was faster but less permissive.

Certificate repair was slower than solving from scratch.

Hybrid reuse failed to achieve its preregistered improvement over standard incremental search.

### Policy portfolios

Development-selected policy portfolios failed to consistently beat the strongest constant policies.

### Alternative fulfillment

A strong complete-route comparator reduced mean operational regret from approximately 36.83% to 0.98%.

### Production execution

No general physical runtime improvement has been established for the advanced conditional scheduling methodology.

These findings explain why this phase must begin with exact structure and strong comparators.

Do not repeat the previous pattern of developing a heuristic first and subsequently discovering that a standard method already solves the same problem.

---

# PART IV — ESTABLISHED ATTEMPT 1 RESEARCH

## 10. Inspect the existing repository evidence

Inspect:

```text
docs/ICAPS2027_GATED_TAIL_CLOSURE_REPORT.md

docs/icaps2027/gated_tail_closure/
    THEORY.md
    DEVELOPMENT_LOG.md
    THEOREM_REGISTER.md
    RESEARCH_PROTOCOL.md
    MODEL_CONFORMANCE.md
    LITERATURE_MATRIX.md
    REQUIREMENTS_ACCEPTANCE.md
    REPRODUCIBILITY.md
```

Latest experiment directory:

```text
outputs/parsec_vl/icaps2027-closure/
    attempt1-20261202/
```

Important artifacts include:

```text
GATE_A.json
CLAIMS.json
NUMBERS_FREEZE.json
figures/
tables/
logs/
delivery/source.zip
delivery/research-evidence.tar.gz
delivery/review-evidence.zip
delivery/SHA256SUMS
```

Inspect the actual implementation modules for:

- Gated-tail model validation.
- Exact closure construction.
- Dense and compact threshold networks.
- Independent physical subset replay.
- Event-driven exact references.
- Parametric charge-weight frontiers.
- World-disjoint budgeted dynamic programming.
- Hardness reductions.
- Root relaxation.
- Independent certificate verification.

Reuse existing functions where their semantics match.

Do not introduce duplicate implementations without a scientific or independent-verification reason.

---

## 11. Attempt 1 established results

The previous implementation reported:

```text
26 mandatory requirements passed
1 verified negative scientific result
1 unsupported theorem extension
1 deferred optional investigation
```

Gate A:

| Category | Result |
|---|---|
| Mathematical validity | Passed |
| Algorithmic correctness | Passed |
| Prior-art differentiation | Plausible |
| Broader practical relevance | Weak |
| Human proof approval | Pending |

The mathematical and computational validation included:

- 16 analytical witnesses.
- 100 development graphs.
- 5,000 frozen tiny graphs.
- Both private and adopted dependency variants.
- 200 dynamic-reference comparisons.
- 1,592 reproduced exact objective values.
- Eight unresolved objective values at solver limits.
- 96 budgeted-DP validation cases.
- 48 shared-operation hardness-validation cases.

The final regression reportedly passed:

```text
1,196 Python tests
451 subtests
28/28 branch-wide verifier stages
```

The subsequent independent audit reran the frozen and dynamic mathematical validations and the 52 new targeted tests.

These are starting evidence, not substitutes for final verification.

---

## 12. Established scaling results

The previous largest threshold-dense stress graph contained 500 operations and 16 worlds.

| Quantity | Dense network | Compact network |
|---|---:|---:|
| Arcs | 128,003 | 6,471 |
| Median root solve time | 268.28 ms | 33.55 ms |

Both networks attained the same objective.

The compact network was faster on all 15 threshold-dense stress graphs.

However, it was faster on only 6 of 15 broad generated graphs.

The median dense-to-compact timing ratio was:

- Broad generated graphs: approximately 1.00.
- Threshold-dense graphs: approximately 2.27.
- Largest highlighted stress graph: approximately 8.00.

The reported independent replay and verification overhead on the largest compact case was approximately 964 ms.

Preserve all these qualifications.

Do not claim a general eightfold scheduling speedup.

---

## 13. Established historical applicability limitations

The previous research evaluated 348 existing scheduling problems:

```text
240 primary
60 larger
48 fresh structural
```

Results:

```text
Conservative exact-class recognition: 0/348
Sound root relaxation: 348/348
Improvement over archived strongest lower bound: 1/348
New exact optimum attributable to closure: 0
```

The independent auditor additionally reconstructed all 300 primary and larger instances.

The majority fail one or more assumptions involving:

- Renewable resource capacity.
- Multiple observations.
- Information-bearing execution events.
- Single-reveal world identification.
- Artifact applicability.
- Binding budgets.

Some ample-capacity recognition failures are conservative.

Others represent genuine structural incompatibility.

Do not claim that the new theory already solves all historical PARSEC-VL workloads.

This phase must build a more diverse and directly relevant benchmark suite for the exact model.

---

## 14. Established historical early-dispatch findings

The archived matched-reference classifications are:

| Population | Exact positive | Additional certified positive | Exact zero | Unresolved |
|---|---:|---:|---:|---:|
| Primary 240 | 152 | 8 | 50 | 30 |
| Larger 60 | 2 | 3 | 19 | 36 |
| Fresh 48 | 4 | 1 | 35 | 8 |
| Total | 158 | 12 | 104 | 74 |

These values require a small structural-zero correction later in this specification.

The certified mean intervals were:

| Population | Ordinary scheduling headroom | Optimal early-dispatch benefit |
|---|---:|---:|
| Primary | 39.20–120.92 | 462.25–556.60 |
| Larger | 0.00–220.40 | 27.55–250.96 |
| Fresh | 24.54–115.61 | 25.68–123.70 |

All quantities are weighted ms-equivalent.

The primary results establish substantial genuine early-dispatch opportunity beyond the specified ordinary scheduling baseline.

The larger and fresh populations provide weaker evidence.

Do not treat unresolved references as zero gain.

---

# PART V — THE FINAL RESEARCH METHODOLOGY

## 15. Unified exact solver family

Implement a unified exact optimization interface for the supported gated-tail class.

Suggested provisional name:

**Budgeted Gated-Tail Optimization (BGTO).**

The name is optional.

The methodology should route valid problems through the most appropriate structural mechanism.

```text
Validate the mathematical and physical contract
                    |
Verify initial mandatory affordability
                    |
Compute inclusion-minimal unconstrained closure
                    |
        Check original robust budgets
               /                 \
           Affordable          Unaffordable
               |                   |
        Exact optimum       Constrained optimization
                                   |
                    Select the appropriate method
                    /       |       |       \
             Two-world   Fixed-m    DP    CP-SAT
               scan      threshold
                         unions
                    \       |       |       /
                       Recover exact policy
                              |
                     Independently replay
                              |
                    Return verified result
```

This must remain a research solver family for the verified class.

Do not describe it as an exact replacement for the general production scheduler.

---

## 16. Required model assumptions

Retain the verified Attempt 1 contract:

1. Finite explicitly represented supported worlds.
2. Positive rational probabilities summing to one.
3. Fixed successful mandatory operation sets.
4. Mandatory sets closed under required physical predecessors.
5. Positive deterministic durations shared across worlds.
6. Nonnegative additive irreversible cost vectors.
7. Stable reusable physical identities.
8. One mandatory physical reveal.
9. Fixed revelation time \(\tau\).
10. No distinguishing information before revelation.
11. Ample renewable capacity for the exact theorem.
12. Explicit authorization of early conditional operations.
13. Valid physical and artifact dependencies.
14. Evidence-ready completion.
15. Nonnegative scalar charge penalty \(\lambda\).

The new extension permits binding irreversible budgets.

Do not simultaneously introduce arbitrary progressive revelation, dynamic identities, uncertain durations, or alternative fulfillment.

Keep strictly positive duration assumptions unless a separate extension to zero durations is proved and independently validated.

---

## 17. Precise early-dispatch semantics

An operation is early-dispatched when it physically starts strictly before the revelation time:

\[
t_o<\tau.
\]

Observations are processed at \(\tau\).

An operation becoming ready exactly at \(\tau\) is not speculative under this definition.

Important distinctions:

- Selecting an early permission does not necessarily incur a charge.
- Actual physical starts incur irreversible charges.
- A selected dependent operation does not automatically start at time zero.
- Unneeded operations that have not started must not be dispatched after revelation.
- Required operations must not be executed twice when valid reuse is available.
- Private completed artifacts and adopted visible artifacts remain distinct.

Deterministic policies suffice under the stated model because robust feasibility must hold for every realization of any randomized policy and the objective is linear in mixtures.

Include these conventions explicitly in the proof dossier.

---

# PART VI — P0: COMPLETE THE THEORETICAL EXTENSION

## 18. Preserve the established gated-tail theorem

For every world \(\omega\), retain:

- \(M_\omega\): required physical operation identities.
- \(E\): authorized early-dispatch identities.
- \(L_\omega\): earliest evidence-ready time with removable gates removed and permanent physical restrictions retained.
- \(h_\omega(o)\): reveal time plus the relevant longest duration-weighted tail.
- \(S\): actual useful pre-revelation operation set.

The established formula is:

\[
T_\omega(S)=
\max\left(
L_\omega,
\max_{o\in(E\cap M_\omega)\setminus S}
h_\omega(o)
\right).
\]

Recheck the assumptions and proof.

Preserve the reveal operation in the physical dependency graph.

Do not remove physical observation or adoption requirements under perfect information.

The adopted-dependency model must retain permanent reveal-to-consumer edges where required.

---

## 19. Theorem T1 — Threshold-union completeness

For each world, construct the nested useful threshold prerequisite sets:

\[
P_{\omega,0}=\varnothing
\subseteq
P_{\omega,1}
\subseteq\cdots\subseteq
P_{\omega,k_\omega}.
\]

Each prefix represents attaining a particular removable makespan threshold.

Prove the following:

**Under the verified gated-tail contract, with binding nonnegative additive vector budgets, some optimal feasible early-dispatch set is the union of one useful threshold prefix per supported world.**

For an optimal feasible actual early set \(S^*\), let \(\ell_\omega^*\) be the deepest attained threshold in each world.

Define:

\[
S'=\bigcup_\omega P_{\omega,\ell_\omega^*}.
\]

Since every attained prefix is contained in \(S^*\):

\[
S'\subseteq S^*.
\]

The proof must establish:

1. Every originally attained threshold remains attained.
2. No world's evidence-ready time increases.
3. Expected extra expenditure cannot increase.
4. Every robust budget remains satisfied.
5. Required physical predecessors remain legally available.
6. Useful threshold operations actually start strictly before revelation.
7. The selected union can execute jointly under ample capacity.

Check the proof separately for private and adopted dependencies.

The prior strict-tail ancestor argument is central.

Do not assume that removing unnecessary permissions is safe without proving that actual required early dependencies remain present.

---

## 20. Theorem T2 — Fixed-world polynomial tractability

The threshold-union theorem implies that the solver can enumerate at most:

\[
\prod_{\omega=1}^{m}(k_\omega+1)
\leq(n+1)^m
\]

threshold tuples.

Here:

- \(n\): number of relevant operations.
- \(m\): number of explicitly represented worlds.
- \(d\): number of budget coordinates.

Each tuple can be evaluated through polynomial-time union construction, threshold scoring, cost accumulation, and robust feasibility checks.

Establish the complete arithmetic-operation and bit-complexity bounds.

The correct parameterized-complexity classification is:

```text
Polynomial for each fixed explicit world count m.
XP with respect to m.
```

Do not claim fixed-parameter tractability.

Do not claim polynomial complexity jointly in unrestricted \(n\) and \(m\).

Do not claim tractability in an implicitly represented exponentially large scenario space.

The method must support arbitrary nonnegative rational costs and binding vector budgets without pseudo-polynomial dependence on the numerical budget magnitude when \(m\) is fixed.

---

## 21. Important threshold-union objective correction

A tuple requesting one prefix in each world may incidentally attain additional benefit levels.

For example, an operation selected for world A can satisfy a deeper threshold in world B.

Therefore:

- Construct the actual physical identity union.
- Recompute all attained thresholds.
- Recompute actual expected benefit.
- Recompute actual expected waste.
- Recompute every robust budget constraint.

Do not report only the benefits requested by the original tuple.

Although requested-prefix benefit can serve as a lower bound on actual attained benefit, the final certificate must use the true union objective.

Canonicalize or deduplicate equivalent unions when computationally useful.

---

## 22. Theorem T3 — Exact two-world decomposition

For two supported worlds, A and B, partition authorized useful early identities into:

- A-exclusive identities.
- B-exclusive identities.
- Universally required identities, if permitted by the actual contract.

For exclusive selected sets \(S_A\) and \(S_B\), robust feasibility becomes:

\[
c_j(S_A)\leq B_j-c_j(M_B),
\]

\[
c_j(S_B)\leq B_j-c_j(M_A).
\]

The proposed result is that the exclusive threshold choices can be optimized independently.

The reason is that A-exclusive work creates additional expenditure only in B, while B-exclusive work creates additional expenditure only in A.

### Important qualification

The reviewer stated that every gated operation is world-exclusive when there are two worlds.

This is true only if gating is defined by nonuniversal obligation membership.

The actual scheduling model may permit universally mandatory operations that remain physically gated.

Therefore, inspect the actual contract.

Either:

- Prove that universally required gated identities are excluded by definition; or
- Explicitly handle them as zero-waste and zero-extra-budget operations while respecting physical gating and dependencies.

Never remove a permanent physical gate simply because an operation is known to be required.

Prove that legally useful common early work can be included without additional expenditure and without requiring illegal exclusive predecessors.

---

## 23. Two-world algorithm

Implement the specialized algorithm.

Expected procedure:

1. Compute world-specific useful gated tails.
2. Construct nested threshold prefixes.
3. Account for legally useful universal identities, if supported.
4. Construct cumulative exclusive-operation cost vectors.
5. Determine the feasible threshold segment for world A using world B's slack.
6. Determine the feasible threshold segment for world B using world A's slack.
7. Evaluate the best net-benefit threshold independently in each segment.
8. Construct the union of selected physical identities.
9. Recompute all attained benefits.
10. Independently replay both worlds.

The expected arithmetic-operation complexity is:

\[
O(n\log n+nd+|E_{\mathrm{DAG}}|),
\]

subject to the actual representation and preprocessing requirements.

Derive the bound from the implemented algorithm.

State additional rational-arithmetic bit complexity.

Do not claim a near-linear implementation if repeated prefix construction introduces quadratic work.

---

## 24. Theorem T4 — Inclusion-minimal closure affordability certificate

This is a required central result.

Let \(S_{\min}\) be the physical-operation part of the inclusion-minimal optimal unconstrained closure.

The proposed identity is:

\[
\Phi_B^*=\Phi^*
\iff
S_{\min}\text{ is robustly affordable}.
\]

Here:

- \(\Phi^*\): unconstrained optimal net early-dispatch benefit.
- \(\Phi_B^*\): constrained optimal net benefit.

Prove the result using:

- The lattice property of optimal closures.
- Inclusion-minimal optimal source-side cut extraction.
- Downward-closed nonnegative budget feasibility.
- Valid physical early-dispatch correspondence.

The proof must establish both directions.

### Practical consequence

A single minimum-cut solution and affordability test determines whether the constrained optimum equals the unconstrained optimum.

If the inclusion-minimal optimal closure is affordable, no constrained optimization is required.

If it is unaffordable, no equal-valued unconstrained closure can satisfy the downward-closed budget constraints.

An arbitrary optimal cut does not necessarily provide this stronger result.

Implement canonical residual-reachability extraction correctly.

---

## 25. Tied-optimum validation

Create analytical cases where:

- An arbitrary unconstrained optimal closure is unaffordable.
- An inclusion-minimal optimal closure is affordable.
- Multiple optimal closures have different selected operations.
- Zero-cost operations produce redundant selections.
- The inclusion-minimal optimum is unaffordable and no equal-valued constrained optimum exists.

Independently enumerate all optimal sets on these tiny cases.

Verify the claimed if-and-only-if certificate.

Do not confuse:

- Inclusion-minimal closure.
- Minimum-cardinality closure.
- Minimum-cost closure.
- An arbitrary solver-returned cut.

The theorem uses the inclusion-minimal optimal closure.

---

# PART VII — P0: BUDGET-INDUCED INFORMATION VALUE

## 26. Four matched policy classes

Retain the established four classes:

| Information condition | Observation-gated | Early conditional dispatch |
|---|---|---|
| Nonanticipative | \(V_0\) | \(V_1\) |
| Perfect information | \(W_0\) | \(W_1\) |

Under binding budgets, use:

\[
V_{0,B},V_{1,B},W_{0,B},W_{1,B}.
\]

All classes must preserve the same:

- Physical graph.
- Required observations.
- Mandatory obligations.
- Operation identities.
- Durations.
- Costs.
- Budgets.
- Artifact applicability.
- Evidence-ready termination.

Perfect information changes decision knowledge, not physical evidence requirements.

---

## 27. Theorem T5 — Budgeted information-gap decomposition

Let:

\[
R
\]

be the total expected removable latency benefit under perfect information.

Let:

\[
\Phi^*=
\max_S\{R(S)-\lambda W(S)\}
\]

be the unconstrained optimal net early-dispatch benefit.

Let:

\[
\Phi_B^*=
\max_{S\in\mathcal F_B}
\{R(S)-\lambda W(S)\}
\]

be the robust-budget-constrained optimum.

Assume every world's fixed mandatory obligations are initially affordable.

Prove:

\[
V_{0,B}=W_{0,B}=V_0.
\]

Prove:

\[
W_{1,B}=W_1.
\]

The perfect-information policy should execute only the required identities and therefore incur no unnecessary wrong-world expenditure.

Prove:

\[
V_{1,B}=V_0-\Phi_B^*.
\]

Consequently:

\[
I_B=V_{1,B}-W_{1,B}
=R-\Phi_B^*.
\]

Decompose:

\[
\boxed{
I_B=
(R-\Phi^*)+
(\Phi^*-\Phi_B^*)
}
\]

Define:

\[
I_{\mathrm{loose}}=R-\Phi^*
\]

and:

\[
\Delta I_{\mathrm{budget}}=
\Phi^*-\Phi_B^*.
\]

The second term should be called the **budget-induced information gap**.

Do not call it a universal independent value of budget information.

The decomposition must be explicitly scoped to the verified gated-tail contract.

---

## 28. Theorem T6 — Budgets alone can create information value

At zero charge penalty:

\[
\lambda=0,
\]

the loose-budget model can attain all removable benefit under the verified assumptions.

Thus:

\[
I_{\mathrm{loose}}(0)=0.
\]

But robust budgets may prevent jointly useful early operations from being dispatched.

Therefore:

\[
I_B(0)>0
\]

is possible.

Prove the sharper condition:

**At zero charge penalty, the information gap is positive exactly when no jointly affordable early-operation set attains every positive removable benefit level.**

Individual useful thresholds may each be affordable, while their union is not.

Do not replace the joint compatibility condition with a claim about an individual threshold being infeasible.

---

## 29. Mandatory three-operation witness

Construct:

| Operation | Duration | Charge | Requirement |
|---|---:|---:|---|
| \(g\) | 100 ms | 1 | Both worlds |
| \(a\) | 100 ms | 1 | World A |
| \(b\) | 100 ms | 1 | World B |

Worlds are equiprobable.

The guard reveals the world at 100 ms.

Both conditional operations are legally early-dispatchable.

Use ample resources.

At \(\lambda=0\) and shared budget \(B=2\):

```text
Observation-gated optimum: 200 ms
Nonanticipative early-dispatch optimum: 200 ms
Perfect-information early-dispatch optimum: 100 ms
Loose-budget information gap: 0 ms
Budget-induced information gap: 100 ms
```

At budget \(B=3\):

```text
Nonanticipative early-dispatch optimum: 100 ms
Perfect-information early-dispatch optimum: 100 ms
Budget-induced information gap: 0 ms
```

Validate using:

- Exact structural solver.
- Independent subset replay.
- Independent event-driven exact reference.
- Strong generic constrained optimizer.

This witness is central to the final scientific narrative.

---

## 30. Information-value complexity consequence

Investigate the computational complexity of determining the budgeted information gap.

If:

\[
I_B=R-\Phi_B^*
\]

and \(R\) is polynomially computable under the model, then computing exact information value inherits the complexity of computing \(\Phi_B^*\).

State the precise implications for:

- Loose budgets.
- Two-world vector budgets.
- Fixed explicit world count.
- World-disjoint scalar unit budgets.
- World-disjoint scalar integer budgets.
- Shared-identity scalar unit budgets with unrestricted world count.

Distinguish optimization complexity from the complexity of a decision version.

Do not claim NP-completeness for a numerical function without specifying the associated decision problem.

---

# PART VIII — PARAMETRIC PROPERTIES UNDER BINDING BUDGETS

## 31. Theorem T7 — Surviving value-function properties

For a fixed budget-feasible set family \(\mathcal F_B\):

\[
\Phi_B^*(\lambda)
=
\max_{S\in\mathcal F_B}
\{R(S)-\lambda W(S)\}.
\]

Prove:

- Convexity.
- Piecewise linearity.
- Monotonic nonincrease in \(\lambda\).
- Monotonic nonincrease of optimal waste as \(\lambda\) increases.

Prove the corresponding information-gap properties:

- Concavity.
- Piecewise linearity.
- Monotonic nondecrease.

These properties require the feasible set family and latency benefits to remain fixed while \(\lambda\) changes.

Reoptimize at each charge weight.

Do not assume an optimal policy at one charge weight remains optimal at another.

---

## 32. Mandatory corrected non-nestedness counterexample

The reviewer proposed a three-world counterexample showing that optimal speculative sets need not remain nested under binding budgets.

The original example needs a shared-budget correction.

Use the following valid construction:

- Guard \(g\): duration 400 ms, charge 1.
- Early operation \(a\): duration 400 ms, charge 1.
- Early operation \(b\): duration 150 ms, charge 1.
- Permanently gated dummy \(c\): positive duration, charge 1.
- World A probability: 0.3, requires \(g,a\).
- World B probability: 0.6, requires \(g,b\).
- World C probability: 0.1, requires \(g,c\).
- Shared budget: \(B=3\).
- Ample capacity.

The dummy operation cannot execute early.

Each world has one unit of extra budget slack.

The union \(\{a,b\}\) is unaffordable in world C.

The net benefit of \(a\) is:

\[
120-0.7\lambda.
\]

The net benefit of \(b\) is:

\[
90-0.4\lambda.
\]

At \(\lambda=0\), \(a\) is optimal.

At \(\lambda=150\), \(b\) is optimal.

The resulting optimal sets are not nested.

Independently validate this witness.

Do not transfer unconstrained canonical nestedness to the general budgeted model.

---

## 33. Two-world parametric frontier

Investigate the stronger two-world consequence.

Each world's feasible threshold choices form a fixed initial segment of a nested prefix chain.

Determine whether canonical optimal levels move monotonically toward smaller prefixes as \(\lambda\) increases.

If valid, implement the exact two-world charge-weight frontier using an upper envelope of affine benefit-minus-waste functions.

Target:

- Exact rational breakpoints.
- Correct tie handling.
- Canonical selected prefixes.
- Combined global frontier.
- Verified objective values between breakpoints.

Derive the actual complexity.

A finite grid is mandatory.

A complete frontier is required if the proof and implementation are straightforward; otherwise retain the finite-grid results and explicitly document the unresolved extension.

---

# PART IX — CORRECTED COMPLEXITY MAP

## 34. Required complexity statements

Preserve and complete the following map.

| Regime | Required characterization |
|---|---|
| Loose budgets, arbitrary explicit worlds | Polynomial maximum-weight closure |
| Two worlds, binding vector budgets | Polynomial independent threshold scans |
| Fixed \(m\) worlds, binding vector budgets | Polynomial for fixed \(m\), XP in \(m\) |
| World-disjoint scalar unit budgets | Polynomial dynamic programming |
| World-disjoint scalar binary integer budgets | Weakly NP-complete, pseudo-polynomial algorithm |
| Shared identities, scalar unit budget, unrestricted worlds | Strongly NP-complete under the established reduction |
| General renewable contention | Contains strongly NP-hard scheduling subclasses |
| Arbitrary progressive revelation | Unsupported or open |
| Unrestricted vector budgets with world-disjoint identities | Not fully characterized |

All rows must retain the appropriate fixed-revelation, world-invariant duration, fixed-obligation and ample-capacity assumptions unless explicitly stated otherwise.

---

## 35. Do not overstate the hardness characterization

The attractive narrative is that strong hardness arises from:

- Binding irreversible budgets.
- Partially shared operation identities.
- Unrestricted numbers of worlds.

But this statement must be restricted to the relevant scalar unit-charge class.

The world-disjoint case with general binary integer costs is already weakly NP-complete.

Arbitrary vector-budget cases may have additional complexity.

Therefore, the defensible claim is:

**Within the specified scalar unit-charge, ample-capacity, fixed-revelation setting, each of the three restrictions—loose budgets, world-disjoint useful identities, or fixed world count—provides polynomial tractability, whereas allowing their unrestricted combination permits strong NP-completeness.**

Verify every part against the actual proofs.

Do not claim that every instance exhibiting all three ingredients is computationally difficult.

Do not claim every form of renewable contention is strongly NP-hard.

---

# PART X — P0: IMPLEMENT THE EXACT SOLVER FAMILY

## 36. Required solver interfaces

Create a consistent research API.

Suggested methods:

```text
validate_gated_tail_instance
solve_unconstrained_closure
solve_budgeted_two_world
solve_budgeted_threshold_unions
solve_budgeted_world_disjoint_dp
solve_budgeted_cpsat
solve_budgeted_auto
replay_budgeted_policy
verify_budgeted_certificate
```

Names may follow existing repository conventions.

The automatic router must expose which algorithm it selected and why.

Do not hide a generic optimizer behind a misleading specialized algorithm label.

---

## 37. Required result structure

Every solver result should include:

```json
{
  "instance_id": "...",
  "model_variant": "...",
  "solver": "...",
  "status": "...",
  "assumptions_validated": [],
  "world_count": 0,
  "operation_count": 0,
  "budget_coordinates": 0,
  "threshold_counts": [],
  "selected_early_identities": [],
  "attained_levels": {},
  "expected_evidence_time": "...",
  "expected_required_charge": "...",
  "expected_extra_charge": "...",
  "expected_total_charge": "...",
  "objective": "...",
  "objective_lower_bound": "...",
  "objective_upper_bound": "...",
  "maximum_net_benefit": "...",
  "loose_budget_optimum": "...",
  "budget_induced_information_gap": "...",
  "per_world_paid_identities": {},
  "per_world_budget_usage": {},
  "certificate_type": "...",
  "certificate_verified": false,
  "timing": {},
  "limitations": []
}
```

Use exact rational serialization for mathematical quantities.

Do not silently round fractions into exact-looking decimal values.

---

## 38. Required solver statuses

Use explicit statuses:

```text
OPTIMAL
FEASIBLE_WITH_BOUND
LIMIT_REACHED
INFEASIBLE
INVALID_INPUT
UNSUPPORTED
```

You may refine these statuses where necessary.

Requirements:

- A timeout is not infeasibility.
- A feasible incumbent is not an exact optimum.
- An unsupported model is not an unsuccessful optimization.
- An integer solver's returned status must be interpreted according to its documented semantics.
- A missing valid bound must remain missing.
- A contradictory bound interval must fail validation.

Use a consistent minimized-operational-objective bound convention:

\[
L\leq J^*\leq U.
\]

Translate maximized-benefit bounds into this convention carefully.

---

## 39. Fixed-world threshold-union implementation

Implement a correct basic enumerator first.

Then improve it using justified methods:

- Incremental physical identity unions.
- Bitsets or another efficient identity representation.
- Prefix cost arrays.
- Monotone budget-infeasibility pruning.
- Canonical attained-level tuples.
- Duplicate-union elimination.
- Feasible incumbent initialization.
- Sound remaining-benefit bounds.

Every optimization must preserve exactness.

Add an ablation comparing:

1. Basic threshold-tuple enumeration.
2. Incremental union evaluation.
3. Duplicate elimination.
4. Monotone affordability pruning.
5. The final selected implementation.

Measure actual candidate counts and elapsed computation.

Do not claim novelty for ordinary branch-and-bound, bitsets, or generic incremental accounting.

The scientific contribution is the structural reduction of scheduling to this exact search space.

---

## 40. Safe bounded execution

Threshold enumeration can become expensive for larger world counts.

Implement:

- Configurable limits.
- Valid feasible incumbents.
- Preserved objective bounds where justified.
- Deterministic checkpoint identities.
- Explicit incomplete status.

If the enumeration is interrupted, do not report the best observed solution as exact.

At minimum, the unconstrained closure provides a valid operational lower bound within the matched class.

An observation-gated feasible policy provides a baseline upper bound when initial obligations are affordable.

Any stronger interrupted-search bound must be mathematically justified.

---

# PART XI — P0: STRONG GENERIC EXACT OPTIMIZATION COMPARATOR

## 41. Integer CP-SAT model

Implement an OR-Tools CP-SAT adaptation of the compact threshold-closure problem, if the dependency is already available or can be installed under applicable authorization.

Let:

\[
x_o\in\{0,1\}
\]

represent selection of useful early operation \(o\).

Let:

\[
y_{\omega,\ell}\in\{0,1\}
\]

represent attainment of benefit level \(\ell\).

Maximize:

\[
\sum_{\omega,\ell}
b_{\omega,\ell}y_{\omega,\ell}
-\lambda\sum_o w_ox_o.
\]

Add threshold-chain implications:

\[
y_{\omega,\ell}\leq y_{\omega,\ell-1}.
\]

For each newly required operation:

\[
y_{\omega,\ell}\leq x_o.
\]

For each world and budget coordinate:

\[
\sum_{o\notin M_\omega}c_j(o)x_o
\leq B_j-c_j(M_\omega).
\]

Use the same model semantics and objective as the structural solvers.

If the threshold ancestor theorem is sufficient, additional dependency constraints may be unnecessary for optimal value. Nevertheless, canonicalize redundant selections and independently verify actual physical dispatch.

Do not return a selected set containing illegal or unexecuted operations as a valid physical schedule.

---

## 42. Exact integer arithmetic safeguards

CP-SAT must not be treated as automatically providing arbitrary-precision mathematical certificates.

Implement:

- Exact rational-to-integer coefficient conversion.
- Denominator management.
- Integer coefficient range checks.
- Linear expression overflow checks.
- Explicit relative and absolute optimality-gap configuration.
- Recalculation of integer objectives from returned assignments.
- Validation of every returned budget constraint.
- Careful interpretation of API-reported objective bounds.
- Physical policy replay.

Avoid relying on floating-point displayed objective values when exact integers can be reconstructed from the assignment.

When exact encoding exceeds safe integer ranges:

- Do not approximate coefficients silently.
- Return an appropriate unsupported-comparator status.
- Continue with the arbitrary-precision structural solver.
- Record the reason for exclusion.

The structural theorem must continue to support rational instances outside CP-SAT's numerical range.

Consult the actual installed OR-Tools documentation and version.

Distinguish a generic solver-reported optimum from a separately checkable mathematical certificate.

---

## 43. Secondary generic comparator

Where already available, optionally implement a MILP formulation using an established solver such as HiGHS.

Use the same compact model.

Floating-point feasibility tolerances are not exact arithmetic.

Independently verify any returned physical policy.

The primary requirement is at least one genuinely strong generic constrained optimizer.

Do not substitute exhaustive subsets for the strong generic comparison merely because exhaustive enumeration is easier to implement.

If a new dependency cannot be installed, investigate existing installed integer or mixed-integer optimization libraries and document the strongest available alternative.

---

## 44. Required comparison methods

Use the following methods where applicable:

| Method | Purpose |
|---|---|
| Independent exhaustive physical replay | Tiny exact correctness reference |
| Event-driven exact reference | Dynamic-policy optimality validation |
| Unconstrained closure plus minimal-set certificate | Exact early termination |
| World-disjoint budgeted DP | Existing specialized exact method |
| Basic threshold-union enumeration | Structural correctness and ablation |
| Optimized threshold-union solver | Proposed fixed-world method |
| Two-world threshold scan | Proposed specialized method |
| CP-SAT | Strong generic constrained optimizer |
| MILP | Optional secondary generic comparator |

Report the complete applicable comparison set for each benchmark population.

Not every method applies to every instance.

Do not classify an inapplicable method as a computational failure.

---

# PART XII — P1: INDEPENDENT CERTIFICATE VERIFICATION

## 45. Strengthen the independent network verifier

The existing certificate checker verifies flow, cut capacity, closure properties, and replayed objectives.

However, a correct flow certificate is insufficient if the supplied network is not the correct reduction of the original scheduling instance.

Implement an independent reconstruction path.

Starting from the original graph, independently recompute or verify:

1. Required mandatory operation sets.
2. Physical dependencies.
3. Permanent adoption dependencies.
4. Early-dispatch authorization.
5. Reveal time.
6. Earliest-start evidence floor.
7. Gated tails.
8. Useful thresholds.
9. Threshold prerequisite sets.
10. Benefit weights.
11. Expected waste weights.
12. All required implications.
13. Exact network capacities.
14. Selected cut.
15. Physical selected identities.
16. Actual early starts.
17. Actual expenditure.
18. Evidence-ready time.
19. Robust affordability.
20. Exact objective.

Avoid simply importing the same network-construction function into both solver and verifier.

A shared construction bug must not be able to validate itself.

---

## 46. Budgeted solution certificates

The verifier must distinguish:

- A verified feasible policy.
- An exact closure certificate.
- A complete threshold enumeration certificate.
- A verified two-world scan certificate.
- A dynamic-programming result.
- A generic optimizer result.
- An interrupted optimization with valid bounds.

For a threshold-union exact optimum, provide evidence that every required search region was either:

- Evaluated.
- Safely deduplicated.
- Pruned by a valid infeasibility argument.
- Pruned by a sound objective bound.

For the two-world solver, independently verify every feasible threshold option and the selected maxima.

Do not describe a feasible physical replay as proof of global optimality unless the associated optimization certificate is valid.

---

## 47. Deliberate corruption tests

Add tests that alter one evidence field at a time.

At minimum, corrupt:

- A world probability.
- A physical dependency.
- An adoption edge.
- A useful tail.
- A threshold level.
- A benefit weight.
- A waste cost.
- A required implication.
- A network capacity.
- A selected operation identity.
- A physical start time.
- A per-world charge.
- A budget limit.
- A claimed optimum.
- A reported information gap.
- A solver completion status.
- A source or manifest hash.

The independent verifier must reject every deliberately invalid certificate.

Record the actual rejection reason.

---

# PART XIII — BUILD THE COMPLETE DIVERSE BENCHMARK SUITE

## 48. Benchmark objectives

A central requirement from the user is broader generalization.

Do not merely run another thousand graphs from one narrow generator.

Build a structured benchmark suite that covers:

- Distinct scheduling topologies.
- Distinct information-support sizes.
- Shared and exclusive operation identities.
- Different cost models.
- Binding and nonbinding budgets.
- Multiple budget coordinates.
- Private and adopted dependency variants.
- Different levels of threshold complexity.
- Important negative controls.
- Explicitly unsupported models.
- Interpretable tool-workflow examples.

The benchmark suite should provide complete coverage of the declared research contract and meaningful boundary cases.

It cannot establish universal generalization to every planning or scheduling problem.

Use the term comprehensive only with respect to the defined benchmark coverage.

---

## 49. Benchmark suite organization

Create a versioned benchmark suite, provisionally named:

```text
PARSEC Conditional Scheduling Benchmark
```

Suggested identifier:

```text
parsec-budgeted-v1
```

Organize it into these cohorts:

| Cohort | Target | Scientific purpose |
|---|---:|---|
| B1 | 24 analytical witnesses | Exact mathematical boundary cases |
| B2 | 600 newly frozen base graphs | Diverse exact validation |
| B3 | 60–120 stress graphs | Genuine binding-budget difficulty |
| B4 | 100 base graphs selected from B2/B3 | Dynamic-policy exact validation |
| B5 | 72 scaling base cases | Strong exact-optimizer comparisons |
| B6 | 348 historical graphs | Compatibility and certificate corrections |
| B7 | 12 declared workflows | Tool-domain structural generalization |
| B8 | Unsupported-model controls | Verify safe rejection and model boundaries |

B4 is a selected subset, not an additional independent benchmark population.

B6 is historical and already inspected.

Report all sample counts without double counting variants or repetitions.

---

## 50. B1 — Analytical witnesses

Create approximately 24 precise witnesses.

Required coverage:

1. No authorized early operations.
2. Early dispatch authorized but no useful tail.
3. One-world zero information value.
4. Two-world independent threshold choices.
5. Three-world partially shared identities.
6. Universal gated identities, if supported.
7. Parallel co-critical AND-coupled benefit.
8. Shared identity serving multiple world thresholds.
9. Conditional chain with actual early dependent starts.
10. Operation becoming ready exactly at revelation.
11. Selected permission that never creates an early start.
12. Permanent physical gate.
13. Private versus adopted dependency difference.
14. Zero-charge operations.
15. Unequal rational probabilities.
16. Rational vector costs.
17. Binding global budget.
18. Binding actor budget.
19. Three-operation budget-induced information witness.
20. Corrected non-nestedness witness.
21. Minimal optimal closure affordable despite another optimum being unaffordable.
22. No feasible unconstrained-optimal closure.
23. Infeasible mandatory obligations.
24. Shared-operation hardness and world-disjoint knapsack translation.

Where appropriate, include paired variants of a witness.

Every analytical case must have a precisely derived expected result or a documented discovery established by an independent exact reference.

---

## 51. B2 — Six graph families

Generate 600 newly frozen base graphs.

Target approximately 100 per family.

### Family F1 — Independent conditional branches

Include:

- World-exclusive operations.
- Independent acquisitions.
- Different useful tail lengths.
- Two-world and multi-world controls.
- Different branch probabilities.

Purpose:

Validate basic early-dispatch selection and the two-world specialization.

### Family F2 — Parallel co-critical branches

Include:

- Multiple operations that must jointly execute early to reduce makespan.
- AND-coupled benefit thresholds.
- Parallel fork–join structures.
- Equal and unequal tail lengths.

Purpose:

Test whether exact structural optimization captures collective benefit missed by individual operation scoring.

### Family F3 — Conditional chains

Include:

- Multiple gated ancestors.
- Delayed legal early starts.
- Operations near the reveal boundary.
- Chains crossing revelation.
- Different private and adopted dependency effects.

Purpose:

Validate the actual-start theorem and dependency closure.

### Family F4 — Shared prefixes and reconvergence

Include:

- Physical identities appearing in multiple worlds.
- Shared prefix operations.
- Reconvergent structures.
- Partial sharing across three or more worlds.
- Different shared-operation incidence patterns.

Purpose:

Validate reuse accounting and constrained cross-world coupling.

### Family F5 — Common and permanently gated work

Include:

- Common mandatory operations.
- Physical evidence floors.
- Irremovable guard dependencies.
- Dominant common critical paths.
- Cases where all speculative benefit is suppressed.
- Universal gated identities only if supported by the model.

Purpose:

Test exactness near important structural boundaries.

### Family F6 — Budget-stress incidence structures

Include:

- Partially shared identities.
- Competing affordability constraints.
- Different actor-specific charges.
- Multiple threshold chains.
- Sparse and dense world-operation incidence patterns.

Purpose:

Exercise genuine constrained optimization rather than only loose-budget closure.

---

## 52. B2 — Factor coverage

Across the 600 base graphs, prospectively balance:

| Factor | Levels |
|---|---|
| Early-operation count | 4–10 |
| Supported worlds | 2, 3, 4 |
| Dependency semantics | Private and adopted matched variants |
| Costs | Unit, heterogeneous integer, rational |
| Budget coordinates | 1, 2, 3 |
| Probabilities | Uniform, moderately skewed, strongly skewed |
| Sharing | World-disjoint and partially shared where possible |
| Budget slack | 0, 0.25, 0.5, 1 |
| Useful thresholds | Sparse, repeated, dense |
| Revelation timing | Early, intermediate, late relative to operation lengths |

Evaluate every base graph in both supported dependency variants.

This yields a target of 1,200 primary matched solver comparisons.

Use a balanced fractional design rather than a complete Cartesian product.

Some factor combinations are structurally impossible.

For example, a partially shared but nonuniversal identity cannot exist with exactly two worlds.

Do not manufacture impossible cells.

Document achieved rather than merely requested factor coverage.

---

## 53. Important corrected shared-budget generation

The reviewer suggested assigning world-specific slack independently.

Do not do that in the primary shared-budget benchmark.

A single global or actor-specific budget coordinate must be shared across supported worlds.

For each coordinate \(j\), define:

\[
Q_j=\max_\omega c_j(M_\omega).
\]

Define:

\[
U_j=c_j\left(\bigcup_\omega M_\omega\cup E\right).
\]

For a prospectively assigned slack parameter \(\alpha\), define:

\[
B_j(\alpha)=Q_j+\alpha(U_j-Q_j).
\]

Use exact arithmetic.

This construction ensures:

- Initial mandatory affordability.
- One actual shared budget per coordinate.
- Consistent derived world slacks.
- Valid tight and loose budget regimes.

Then derive:

\[
\sigma_{\omega,j}=B_j-c_j(M_\omega).
\]

Do not independently generate incompatible \(\sigma_{\omega,j}\) values and label them as one shared-budget contract.

If a separate generalized scenario-specific side-constraint benchmark is useful, clearly identify it as an extended mathematical model rather than the original PARSEC-VL budget semantics.

The primary theorem and experiment should remain rooted in actual shared budgets.

---

## 54. Freeze and reproducibility requirements

Before evaluating the frozen B2 population:

- Finalize graph-family definitions.
- Finalize factor allocation.
- Finalize generation algorithms.
- Finalize seeds.
- Finalize budget construction.
- Finalize solver limits.
- Finalize outcome metrics.
- Finalize evaluation and exclusion rules.

Create:

```text
BENCHMARK_SPECIFICATION.md
benchmark_protocol.json
benchmark_protocol.sha256
generation_manifest.json
generation_manifest.sha256
```

Generate instance-level structural hashes.

Separate development and frozen populations.

Use approximately 60–100 development graphs for solver engineering if necessary.

Never modify the frozen population because a result is unfavorable.

If a correctness defect requires a new frozen version, preserve the previous results and explain the revision.

---

## 55. B3 — Genuine binding-budget stress benchmark

The earlier exploratory threshold-union pilot reported:

```text
600 matched comparisons
600 exact agreements
572 unconstrained optima already affordable
28 strict budget-induced objective losses
```

That pilot did not sufficiently exercise difficult binding-budget optimization.

Therefore, create a separate stress cohort.

Target 60–120 base graphs.

A practical minimum is 72 well-designed cases.

Include:

- Two-world binding vector budgets.
- Three-world partially shared identities.
- Four-world partially shared identities.
- Multiple active actor-budget constraints.
- Multiple useful threshold combinations excluded by affordability.
- Cases where individual prefixes fit but their joint union does not.
- Cases where every unconstrained-optimal closure is unaffordable.
- Cases where redundant tied optima differ in feasibility.

### Stress construction rules

Prefer prospectively defined structural constructions that guarantee relevant budget tension.

If some cases use the unconstrained optimum to construct a just-binding budget, disclose that these are conditional/adversarial stress cases.

Do not present them as representative random workloads.

Freeze the complete stress-generation procedure before evaluation.

Report separately:

1. Natural structural-budget population.
2. Conditional adversarial stress population.

A useful target is at least 30% strict-loss coverage in the structural population, but this is a design diagnostic, not a required favorable scientific result.

If the observed fraction is smaller, retain the original population and report it. Do not regenerate it until the target is achieved.

---

## 56. Required achieved budget-regime classifications

For every base graph, dependency variant and tested charge weight, classify:

### Regime R1 — Unconstrained optimum affordable

The minimal-closure certificate settles the instance.

### Regime R2 — Conservative loose-budget check fails, but optimum is affordable

The exact post-solve certificate avoids unnecessary constrained search.

### Regime R3 — Arbitrary tied optimum unaffordable, minimal optimum affordable

Tests canonical closure selection.

### Regime R4 — Strict constrained objective loss

No unconstrained-optimal policy satisfies the budgets.

### Regime R5 — Initial mandatory infeasibility

The declared obligations cannot be satisfied within the original budgets.

### Regime R6 — Unsupported model

At least one exact-model assumption is violated.

### Regime R7 — Unresolved constrained solve

The applicable exact solver reaches its configured limit.

Where classifications overlap, store both the primary disjoint outcome and additional diagnostic flags.

Never inflate the number of genuinely constrained problems by counting every problem with a nominally finite budget.

---

# PART XIV — INDEPENDENT BENCHMARK VALIDATION

## 57. Exhaustive physical replay

For the tiny B2 and applicable B3 populations, enumerate all authorized early-operation subsets independently.

For each subset:

1. Determine legal actual early execution.
2. Process physical completion events.
3. Process revelation.
4. Discard unnecessary not-yet-started work.
5. Complete the required operations.
6. Check every world-specific budget.
7. Check actual physical identity charges.
8. Compute evidence-ready time.
9. Compute expected objective.

The independent enumerator must not simply reuse the proposed threshold objective.

The subset evaluator should simulate physical behavior.

Compare every completed structural result against the independent optimum.

Require zero unexplained discrepancies.

---

## 58. B4 — Dynamic-policy exact reference

Static subset enumeration does not independently establish that static policies suffice.

Select approximately 100 base graphs prospectively from B2 and B3.

Balance:

- World counts.
- Binding-budget severity.
- Shared identity patterns.
- Graph families.
- Private and adopted variants.
- Charge models.
- Budget dimensions.

Compare against the general event-driven exact policy reference.

The reference must permit every legal dispatch and waiting decision in the matched contract.

Where possible, validate all four policy classes in both dependency variants.

Record:

- Total attempted objective values.
- Completed exact values.
- Exact agreements.
- Unexplained discrepancies.
- Solver-limit outcomes.
- Unsupported cases.

Do not treat limited references as agreement.

The correctness target is 100% agreement among completed matched exact references, with no unexplained counterexample.

---

## 59. Validate the information-value decomposition

For every applicable exact comparison, independently verify:

\[
V_{0,B}=W_{0,B}=V_0,
\]

\[
W_{1,B}=W_1,
\]

\[
V_{1,B}=V_0-\Phi_B^*,
\]

\[
I_B=I_{\mathrm{loose}}+\Delta I_{\mathrm{budget}}.
\]

Verify nonnegativity of the two gap components.

At \(\lambda=0\), verify:

\[
I_{\mathrm{loose}}=0
\]

under the established assumptions.

Report the fraction and magnitude of positive budget-induced information gaps by:

- Graph family.
- World count.
- Sharing structure.
- Budget severity.
- Budget dimensions.
- Dependency semantics.

These are central scientific results.

---

# PART XV — BUDGET AND CHARGE-WEIGHT SENSITIVITY

## 60. Required charge-weight evaluation

Evaluate:

```text
λ = 0
λ = 50
λ = 250
λ = 1000
```

Use weighted ms-equivalent units consistent with the established objective.

Reoptimize all applicable references at each charge weight.

Prefer reusing exact per-subset physical replay components:

- Evidence-ready time.
- Required charges.
- Extra charges.

when mathematically valid, to avoid unnecessary repeated simulation.

Do not reuse an optimal decision from one charge weight as an exact result at another.

Report:

- Expected latency.
- Expected total expenditure.
- Expected extra speculative expenditure.
- Net speculative benefit.
- Loose-budget information gap.
- Budget-induced information gap.
- Total information gap.
- Selected physical operation count.

---

## 61. Matched budget interventions

Select a prospectively frozen balanced subset of approximately 48 base graphs.

For each graph, vary only shared budget limits using:

```text
α = 0
α = 0.25
α = 0.5
α = 1
```

Combine with the four charge weights where tractable.

Preserve:

- Graph.
- Worlds.
- Probabilities.
- Durations.
- Costs.
- Physical dependencies.
- Adoption semantics.
- Early-dispatch permissions.

This is a controlled intervention.

Measure how increasing budget slack changes:

- Optimal objective.
- Achievable early-dispatch benefit.
- Expected waste.
- Information gap.
- Minimal-closure certificate frequency.
- Solver difficulty.

Under the verified model, enlarging a feasible budget set cannot worsen the optimal constrained objective.

Check the corresponding information-gap monotonicity when the perfect-information value remains unchanged.

Do not assume that selected operation identities remain nested under budget changes.

---

# PART XVI — B5: STRONG EXACT SOLVER SCALING BENCHMARK

## 62. Scaling design

Create a prospectively frozen scaling population.

The objective is to characterize:

- Two-world specialized tractability.
- Fixed-world threshold enumeration.
- The effect of world count.
- The effect of threshold-chain length.
- Generic optimizer competitiveness.
- The value of the minimal-closure certificate.

Suggested core cells:

### Group S1 — Two-world scaling

- Operation counts: 50, 200, 1,000, 5,000.
- Budget dimensions: 1, 3.
- Different threshold densities and budget severities.

Compare:

- Two-world scan.
- Unconstrained closure with certificate.
- CP-SAT.
- Existing DP where applicable.

### Group S2 — Fixed-world shared-identity scaling

- Worlds: 3, 4.
- Operations: 20, 50, 100.
- Binding shared budgets.

Compare:

- Basic threshold unions on tractable cells.
- Optimized threshold unions.
- CP-SAT.
- Relevant closure certificates.

### Group S3 — Variable-world stress

- Worlds: 8, 16.
- Operations: 50, 200.
- Shared and world-disjoint structures.

Compare:

- Budgeted DP where applicable.
- CP-SAT.
- Bounded threshold enumeration.
- Unconstrained closure with certificate.

These are 18 nominal size/world/budget-dimension configurations before additional factors.

Do not unnecessarily multiply every configuration by every possible factor.

Target 72 base cases through a frozen balanced allocation, approximately four distinct cases per nominal configuration.

Use larger populations only if sufficient time remains.

---

## 63. Scaling limits

Use a prospective per-solver limit, suggested maximum 60 seconds.

Add a global experimental wall-clock and resource budget.

The worst-case number of solver calls across all cases and repetitions must fit the remaining advisor window.

If an expensive scaling cell reaches its limit:

- Preserve its valid incumbent.
- Preserve its valid bound.
- Record the limit.
- Continue to the next cell.

Do not repeatedly extend limits until the specialized method finishes.

If necessary, prioritize:

1. Two-world scaling.
2. Three- and four-world constrained comparisons.
3. Generic optimizer crossover.
4. Larger variable-world stress.

The 5,000-operation target is useful but must not delay mathematical validation or final evidence packaging.

---

## 64. Fair timing methodology

Measure separately:

- Model validation.
- Tail calculation.
- Threshold construction.
- Compact network construction.
- Generic model construction.
- Optimization.
- Policy reconstruction.
- Exact cost recomputation.
- Independent certificate verification.
- End-to-end execution.
- Peak memory.

Use balanced or randomized arm order.

Use the same machine and comparable solver thread configurations.

Prefer three timing repetitions on completed representative cases.

Do not count repetitions as independent instances.

Report:

- Mean.
- Median.
- Quantiles.
- Paired timing differences.
- Exact coverage.
- Solver-limit rates.
- Candidate counts.
- Solver-reported search statistics where available.

Record whether timing includes:

- Process startup.
- Imports.
- Solver initialization.
- Model construction.
- Independent certificate checking.

Do not compare solver-only times from one method with complete verified times from another.

---

## 65. Performance claims

A specialized exact solver may have several advantages:

- Guaranteed complexity for fixed-world structure.
- Smaller candidate spaces.
- Arbitrary rational arithmetic.
- More direct certificates.
- Faster runtime in particular regimes.
- Lower memory usage.
- Better exact coverage under matched limits.

Any claimed practical advantage must be measured.

If CP-SAT matches or beats the specialized method, retain the result.

Do not invent an artificial benchmark where generic optimization is intentionally disadvantaged.

The theory remains potentially meaningful even when the generic solver is competitive.

---

# PART XVII — B6: HISTORICAL COMPATIBILITY AND CORRECTIONS

## 66. Structural zero-speculation certificates

When an instance authorizes no early conditional dispatch, the two early-permission classes coincide.

Therefore:

\[
V_0=V_1,
\]

\[
W_0=W_1.
\]

This equality is valid even when the underlying numerical optimum is unresolved.

Previous results suggest at least ten primary no-early controls may lack the corresponding structural zero certificate.

Independently inspect the actual historical manifests.

Do not assume the reported counts are exact without recomputation.

Correct the classification.

Distinguish:

- Exact numerical objective.
- Exact numerical difference.
- Structural zero difference.
- Endpoint-certified zero difference.
- Unresolved objective.

Do not artificially increase exact numerical optimization coverage.

---

## 67. Structural zero-information certificates

For a singleton supported world, matched nonanticipative and perfect-information policy classes coincide.

Thus:

\[
V_{\mathrm{NA}}=V_{\mathrm{PI}}.
\]

Verify that the existing correction remains valid.

Report singleton worlds separately from genuinely multiple-world cases.

If several worlds have identical operational behavior, optionally report that equivalence separately.

Do not use deterministic controls to inflate uncertainty-related findings.

---

## 68. Historical versus replay-verified feasible portfolios

Preserve the previous correction.

The larger historical achievable-headroom value and replay-verified value differ because deadline-sensitive policies can produce different decisions.

Use an explicitly identified replay-verified reference convention in the principal final scientific tables where applicable.

Archive historical values separately.

Never silently combine:

- Lower bounds from one reference class.
- Feasible upper values from an incompatible reference class.
- Objective values from different charge weights.
- Historical and reconstructed policies with unexplained provenance.

---

## 69. Historical applicability report

For every historical instance, record:

```text
exact_model_supported
fixed_revelation_supported
private_dependency_supported
adopted_dependency_supported
initial_mandatory_affordable
budgeted_structural_solver_supported
conservative_capacity_check
a_posteriori_capacity_check
unsupported_reasons
```

Do not force all 348 historical cases into the exact subclass.

The original general root relaxation was practically weak.

Do not spend this phase trying to manufacture a stronger general lower-bound result.

Preserve the existing negative finding.

---

# PART XVIII — P1/P2: A POSTERIORI CAPACITY CERTIFICATES

## 70. Exactness when the relaxed optimum is feasible

Investigate a conservative capacity-feasibility certificate.

Start with an instance whose information semantics already satisfy the exact single-reveal contract.

Remove only the relevant renewable capacity restrictions.

Solve the ample-capacity problem exactly while retaining original budgets.

Recover the optimal policy.

Independently verify:

- Original worker capacities.
- Per-tool resource capacities.
- Actor execution limits.
- Original revelation time.
- Physical dependencies.
- Artifact adoption.
- Original budgets.
- Nonanticipative decisions.

If the optimal relaxed policy satisfies every original constraint, the relaxed lower value is attained by a feasible original policy.

Therefore, it certifies the original optimum.

This is a sufficient condition only.

Failure to certify does not establish that the relaxed and constrained optima differ.

---

## 71. Do not confuse capacity and budget certificates

The inclusion-minimal closure yields an if-and-only-if budget certificate because affordability is downward closed in selected identities.

Capacity feasibility is not generally downward closed in the same useful way.

Changing early selections can shift start times and create or remove contention elsewhere.

Therefore:

- The budget certificate can be an exact iff result.
- The recovered capacity-feasible optimal schedule is only a sufficient certificate.

Do not apply either argument to a transformed policy that gains information earlier than the original scheduler.

Check actual nonanticipativity under the original observation history.

---

## 72. Small matched-capacity experiment

If the central proof and exact solver validation pass, evaluate approximately 12 fresh base graphs.

For each base graph, create:

1. An ample-capacity instance.
2. A moderately contended variant.
3. A more tightly contended variant, if tractable.

Preserve all other instance properties.

Measure:

- Exact ample-capacity objective.
- Relaxed policy feasibility under original capacities.
- Number of a posteriori exact certificates.
- Matched constrained exact objective where available.
- Relaxation gap.
- Strong ordinary scheduling reference.
- Existing protected scheduling behavior.

This is supporting boundary evidence.

Do not develop another general closure-guided heuristic merely to improve the contended result.

If time is insufficient, reduce the population while preserving the principal comparisons and disclose the reduction.

---

# PART XIX — B7: DIVERSE TOOL-WORKFLOW BENCHMARKS

## 73. Broader downstream generalization is an explicit requirement

The user wants the methodology evaluated across diverse examples and benchmark domains.

The existing repository already supports:

```text
33 benchmark identifiers
198 retained investigations
182 distinct official examples
0 naturally declared parallel action plans
```

Therefore, additional ordinary natural-agent runs may not exercise the new scheduling methodology.

Instead, build a small explicit conditional tool-workflow benchmark that demonstrates the structural model's relevance.

This should remain offline and use existing available inputs wherever possible.

Do not start new paid services or GPU experiments.

---

## 74. Required workflow domains

Target approximately 12 distinct workflow graphs across six categories.

### Domain W1 — OCR and document understanding

Possible structures:

- Full-image OCR plus conditional crop OCR.
- Shared text evidence across different supported requirements.

### Domain W2 — Counting and detection

Possible structures:

- Multiple independent candidate-region grounding operations.
- Conditional zoom and count confirmation.

### Domain W3 — Visual grounding

Possible structures:

- Parallel candidate localization.
- Reusable localization identities required in multiple worlds.

### Domain W4 — Spatial and depth reasoning

Possible structures:

- Shared image grounding.
- Conditional depth acquisition.
- Permanently gated evidence dependencies.

### Domain W5 — Multi-image reasoning

Possible structures:

- Independent evidence acquisition across multiple images.
- Shared intermediate evidence supporting different conditional conclusions.

### Domain W6 — Negative and unsupported controls

Include:

- Inherently sequential workflow.
- No useful early dispatch.
- Progressive observations outside the theorem.
- Capacity-constrained workflows requiring fallback.

Use two or more structurally distinct examples per principal domain where feasible.

Do not merely rename identical synthetic graphs using different tool names.

---

## 75. Workflow provenance

Every workflow must specify:

```text
workflow_id
domain
source_example_reference
input_provenance
declared_goal
physical_operations
tool_types
required_observation
supported_outcomes
mandatory_operation_sets
physical_dependencies
artifact_dependencies
early_dispatch_permissions
operation_durations
duration_provenance
physical_charge_model
global_budget
actor_budgets
resource_capacities
exact_model_applicability
unsupported_assumptions
```

Use durations from clearly identified local fixtures, archived measured profiles, or explicitly synthetic values.

Do not present assigned durations as actual new tool measurements.

Do not use hidden official answer labels to construct supposedly online scheduling decisions.

Where no actual benchmark example is available, label the workflow as a synthetic domain-inspired example.

---

## 76. Workflow evaluation requirements

For each supported workflow:

- Solve the observation-gated reference.
- Solve the exact loose-budget early-dispatch problem.
- Solve the exact budgeted early-dispatch problem.
- Compute perfect-information values.
- Compute the budget-induced information gap.
- Verify actual physical operation accounting.
- Compare against the strong generic exact optimizer.
- Evaluate at least one tight and one loose budget.

For unsupported workflows:

- Record the precise violated assumption.
- Confirm that the exact solver rejects or appropriately classifies the problem.
- Preserve the existing safe fallback.

If feasible, exercise a small number of host-declared workflows through the existing production scheduler using local controlled transports.

This runtime exercise is supporting engineering validation only.

Do not require complete production integration of the new exact solver.

---

## 77. Evidence categories must remain separate

Use explicit labels:

```text
ANALYTICAL_SYNTHETIC
GENERATED_SCHEDULING_BENCHMARK
DOMAIN_INSPIRED_WORKFLOW
HOST_DECLARED_LOCAL_RUNTIME_FIXTURE
ACTUAL_EXTERNAL_TOOL_EXECUTION
NATURALLY_GENERATED_AGENT_PLAN
```

Do not present a domain-inspired graph as an actual external execution.

Do not present a local transport fixture as a real OCR or grounding performance result.

Do not claim downstream answer-quality improvements unless actual answer quality has been measured.

The primary paper remains a scheduling-theory contribution.

The workflow benchmark demonstrates structural relevance, not general deployed-agent acceleration.

---

# PART XX — B8: UNSUPPORTED MODEL AND SAFETY CONTROLS

## 78. Explicit unsupported cases

Construct negative model-validation tests covering:

- Multiple progressive observations.
- Timing-informative durations.
- Optional informative probes.
- Unknown future operation identities.
- Dynamic obligation sets.
- Alternative fulfillment routes.
- Hidden required-operation failures.
- Binding renewable capacities without a valid certificate.
- Invalid probabilities.
- Negative costs.
- Cyclic dependencies.
- Missing physical prerequisites.
- Invalid artifact applicability.
- Invalid or negative budget coordinates.
- Unsupported rational encoding in a generic solver.

The exact structural solver must not silently solve a different problem.

Return:

```text
INVALID_INPUT
```

or:

```text
UNSUPPORTED
```

according to the actual cause.

Provide a machine-readable list of violated assumptions.

---

# PART XXI — BENCHMARK QUALITY AND SCIENTIFIC ANALYSIS

## 79. Report achieved structural coverage

For every generated benchmark family, calculate actual:

- Number of physical operations.
- Number of authorized early operations.
- Number of useful early operations.
- Number of worlds.
- Number of distinct threshold levels.
- Threshold-chain lengths.
- World-operation incidences.
- Shared identity fraction.
- Partially shared identity fraction.
- Universal identity fraction.
- DAG depth.
- DAG edge count.
- Fork–join structure.
- Reveal-to-duration ratios.
- Cost heterogeneity.
- Probability concentration.
- Budget dimensions.
- Actual world slack.
- Binding-budget classification.
- Private versus adopted applicability.

Do not rely solely on nominal generator labels.

Show that the benchmark families genuinely differ.

Report duplicate structural hashes and near-duplicate template concentrations.

Avoid presenting seed variations of one graph template as entirely independent structural discoveries.

---

## 80. Benchmark-level evaluation metrics

The final benchmark report must include:

### Correctness

- Exact objective agreement.
- Valid early-start identities.
- Physical schedule feasibility.
- Robust budget feasibility.
- Valid certificate coverage.
- Unsupported-model detection.
- Unexplained discrepancies.

### Structural computation

- Threshold counts.
- Candidate tuples.
- Unique physical unions.
- Pruned infeasible candidates.
- Bound-pruned candidates.
- Dense and compact network sizes.

### Optimization

- Exact completion rate.
- Valid incumbent quality.
- Certified gap.
- Solver-limit frequency.
- Generic optimizer agreement.
- Solver runtime.
- End-to-end runtime.
- Peak memory.

### Information value

- Optimal early-dispatch gain.
- Loose-budget information gap.
- Budget-induced information gap.
- Positive gap at zero charge penalty.
- Charge-weight sensitivity.
- Budget sensitivity.

### Generalization

- Results by graph family.
- Results by world count.
- Results by sharing pattern.
- Results by budget dimensions.
- Results by dependency semantics.
- Results by tool-workflow domain.
- Unsupported-case distribution.

---

## 81. Statistical interpretation

Use the base graph or structural template as the experimental unit.

Do not count:

- Supported worlds.
- Individual candidate subsets.
- Private and adopted variants of the same graph.
- Timing repetitions.
- Charge-weight reruns.
- Budget reruns.

as independent benchmark examples.

Use paired comparisons where appropriate.

Report deterministic exact-validation agreement counts directly.

For timing and empirical performance effects, report paired distributions and uncertainty where justified.

Do not confuse optimization intervals with statistical confidence intervals.

Do not claim that the designed benchmark's positive-gain frequency estimates the prevalence of positive speculation value in arbitrary real-world workloads.

---

# PART XXII — LITERATURE AND NOVELTY VERIFICATION

## 82. Mandatory focused literature review

The maximum-weight closure problem is established.

The general budget-constrained closure problem is related to established project-selection, set-union knapsack and precedence-constrained knapsack research.

The potential novelty is the scheduling-specific structural correspondence and resulting complexity and information-value characterization.

Investigate:

- Picard's maximum closure work.
- Classical project selection.
- Parametric maximum flow.
- Minimum-cut project crashing.
- Resource-constrained maximum closure.
- Set-union knapsack.
- Precedence-constrained knapsack.
- Exact control-dependent scheduling.
- Speculative instruction scheduling.
- Speculative code motion.
- Conditional DAG scheduling.
- Stochastic scheduling and information value.
- Modern speculative tool execution.

---

## 83. Closest references requiring review

Relevant references include:

- Radivojević and Brewer, Incorporating Speculative Execution in Exact Control-Dependent Scheduling.
- The corresponding journal work on symbolic control-dependent scheduling.
- Lakshminarayana, Raghunathan and Jha on speculative scheduling of control-flow-intensive behavioral descriptions.
- Phillips and Dessouky on minimum-cut project crashing.
- Goldschmidt, Nehme and Yu on set-union knapsack.
- Samphaiboon and Yamada on precedence-constrained knapsack.
- Borradaile, Heeringa and Wilfong on knapsack with neighbour constraints.
- Gallo, Grigoriadis and Tarjan on parametric maximum flow.
- Cai and Xue on minimum-cut speculative code motion.
- PASTE.
- B-PASTE.
- Speculative Actions.
- TomasuLLM.
- INTENT.
- Agent JIT.
- Relevant recent maximum-closure applications in agent and LLM systems.

Inspect actual method and theorem sections wherever available.

Do not claim complete review when only an abstract or excerpt is accessible.

Verify bibliographic details before publication.

---

## 84. Required novelty matrix

For every closely related paper, document:

```text
problem formulation
information structure
scheduling objective
physical operation model
speculative execution semantics
resource constraints
irreversible expenditure
shared identities
optimization method
complexity result
information-value result
direct overlap
material differences
access status
novelty implications
```

Classify proposed claims as:

```text
ESTABLISHED_PRIOR_ART
KNOWN_SPECIALIZATION
DIRECT_PRIOR_ART_EQUIVALENCE
PLAUSIBLY_DIFFERENTIATED
LITERATURE_UNRESOLVED
```

The reviewer considers the fixed-world threshold enumeration and two-world separation to be useful structural specializations, not fundamentally new optimization theory.

Respect that assessment.

If a prior publication establishes the same gated-tail scheduling theorem in substance, withdraw or narrow the corresponding originality claim.

---

# PART XXIII — IMPLEMENTATION GOVERNANCE

## 85. Preserve the repository and existing work

Before modifying anything, inspect:

```bash
pwd
git status
git branch --show-current
git rev-parse HEAD
git diff --stat
git diff --cached --stat
```

The repository reportedly retains a staged merge from `proj654` into `icaps_27`.

Preserve all user changes.

Do not:

- Abort the merge.
- Reset the branch.
- Commit.
- Push.
- Delete historical evidence.
- Overwrite prior run directories.
- Modify unrelated services.
- Expose credentials.

Record the starting source identity.

---

## 86. Suggested source and documentation organization

Extend the existing gated-tail research modules rather than creating a separate unrelated system.

Suggested supporting modules:

```text
openvlharness/parsec_vl/research/
    gated_tail_budgeted.py
    gated_tail_two_world.py
    gated_tail_threshold_union.py
    gated_tail_integer_reference.py
    gated_tail_certificate.py
    gated_tail_benchmarks.py
    gated_tail_budgeted_study.py
```

Suggested documentation directory:

```text
docs/icaps2027/gated_tail_budgeted/
```

Suggested output directory:

```text
outputs/parsec_vl/icaps2027-closure/
    attempt2-<run_id>/
```

These names are suggestions.

Use the existing project's conventions where appropriate.

---

## 87. Required prospective documents

Create:

```text
RESEARCH_PROTOCOL.md
THEOREM_REGISTER.md
BUDGETED_THEORY.md
MODEL_CONFORMANCE.md
BENCHMARK_SPECIFICATION.md
DEVELOPMENT_LOG.md
LITERATURE_MATRIX.md
REQUIREMENTS_ACCEPTANCE.md
```

Every mathematical claim should record:

- Statement.
- Assumptions.
- Proof.
- Counterexamples.
- Implementation location.
- Independent validation.
- Literature status.
- Human proof-review status.

Use explicit states:

```text
PROPOSED
PROOF_ESTABLISHED
COMPUTATIONALLY_VALIDATED
COUNTEREXAMPLE_FOUND
REVISED_ASSUMPTIONS
UNSUPPORTED
HUMAN_REVIEW_PENDING
```

A coding agent must not fabricate human proof approval.

---

# PART XXIV — RESOURCE AUTHORIZATION

## 88. CPU-first research

The primary research is entirely offline and CPU-based.

Use appropriate parallelism for independent graph evaluations.

Check:

- Available disk space.
- Available RAM.
- CPU availability.
- Process limits.
- Existing user jobs.

The repository previously encountered a full `/home` filesystem.

Do not delete unrelated data.

Use checkpointing for longer validation stages.

---

## 89. GPU and external-service restrictions

Do not initiate GPU work for the central theory.

Existing applicable GPU assignments are:

```text
Qwen: GPU 2
OCR, SAM3, depth: GPU 3
```

Do not interfere with GPUs 0 or 1 while other users occupy them.

Do not restart or contact the existing router without specific authorization.

The previously authorized Serper usage had a total suite cap of 1,500 calls. It is not a fresh allowance.

Reverse image search remains disabled.

New large dataset downloads require approval.

Do not bypass TLS certificate failures.

The existing six-plan real-tool study remains externally gated.

No new actual external-tool experiment is required for this implementation phase.

---

# PART XXV — RESEARCH CLI AND REPRODUCIBILITY

## 90. Extend the existing research CLI

Provide appropriate commands consistent with the repository.

Suggested interface:

```bash
.venv/bin/python scripts/parsec.py research closure-budgeted --help

.venv/bin/python scripts/parsec.py research closure-budgeted witnesses ...

.venv/bin/python scripts/parsec.py research closure-budgeted freeze ...

.venv/bin/python scripts/parsec.py research closure-budgeted validate ...

.venv/bin/python scripts/parsec.py research closure-budgeted dynamic-reference ...

.venv/bin/python scripts/parsec.py research closure-budgeted information ...

.venv/bin/python scripts/parsec.py research closure-budgeted scaling ...

.venv/bin/python scripts/parsec.py research closure-budgeted workflows ...

.venv/bin/python scripts/parsec.py research closure-budgeted historical ...

.venv/bin/python scripts/parsec.py research closure-budgeted verify ...
```

These commands are illustrative.

Implement and report actual runnable commands.

---

## 91. Required launcher tiers

Provide:

```text
smoke
development
mandatory
full
verify
package
```

The mandatory tier should execute all P0 and essential P1 scientific work.

The full tier should additionally execute the broader benchmark and supporting studies.

Both must produce explicit stage dispositions.

Do not silently skip an unavailable stage and return a misleading complete status.

Resume only when:

- Source identity matches.
- Configuration matches.
- Manifest matches.
- Seeds match.
- Relevant dependency versions match.

Use a new run directory for changed execution identities.

---

## 92. Required output structure

Suggested:

```text
attempt2-<run_id>/
    environment.json
    source_identity.json
    protocol.json
    preregistration.json
    preregistration.sha256

    theory/
    witnesses/
    development/
    frozen_validation/
    binding_stress/
    dynamic_reference/
    information_value/
    sensitivity/
    scaling/
    comparator/
    historical/
    capacity/
    workflows/
    unsupported/

    raw/
    tables/
    figures/
    logs/

    BENCHMARK_MANIFEST.json
    COVERAGE_REPORT.json
    independent_audit.json
    CLAIMS.json
    REQUIREMENTS_ACCEPTANCE.json
    GATE_B.json
    NUMBERS_FREEZE.json

    REPORT.md
    REPRODUCIBILITY.md
    VERIFICATION.md

    delivery/
```

Every important numerical figure must trace to raw records or a valid mathematical witness.

Conditional studies that were not executed must be explicitly marked.

---

# PART XXVI — PUBLICATION-QUALITY EXHIBITS

## 93. Required figures

Generate publication-quality vector PDF figures.

### Figure 1 — Exact scheduling structure

Illustrate gated tails, physical revelation, useful threshold sets and actual early starts.

### Figure 2 — Unified exact solver family

Show the minimum-closure affordability test and specialized constrained methods.

### Figure 3 — Tractability boundary

Show only proved complexity regimes.

### Figure 4 — Budget-induced information value

Illustrate the three-operation witness and the information-gap decomposition.

### Figure 5 — Diverse benchmark coverage

Show achieved graph families, world counts, costs and budget regimes.

### Figure 6 — Binding-budget information gap

Compare zero and positive charge weights across budget regimes.

### Figure 7 — Two-world scaling

Compare specialized scan and strong generic optimizer.

### Figure 8 — Fixed-world scaling

Show threshold enumeration and generic solver crossover.

### Figure 9 — Canonical closure certificate coverage

Show when constrained optimization is unnecessary.

### Figure 10 — Charge-weight frontier

Include valid nested and non-nested behavior.

### Figure 11 — Private versus adopted dependencies

Compare matched objective differences across graph families.

### Figure 12 — Tool-workflow generalization

Summarize supported and unsupported workflow structures and exact results.

### Figure 13 — Solver computation breakdown

Distinguish construction, solve, reconstruction and verification.

### Figure 14 — Practical limitations

Show historical applicability and matched-capacity boundaries.

Generate only scientifically meaningful figures.

If an optional study is not executed, omit its data figure and document why.

---

## 94. Required tables

Produce machine-readable and publication-ready tables covering:

1. Model assumptions.
2. Established theorem register.
3. Complexity classification.
4. Analytical witness outcomes.
5. Benchmark population counts.
6. Achieved structural coverage.
7. Independent exact validation.
8. Dynamic-reference agreement and limits.
9. Binding-budget classifications.
10. Minimal-closure certificate correctness.
11. Two-world exact solver results.
12. Threshold-union exact solver results.
13. Generic integer optimizer results.
14. World-disjoint DP comparisons.
15. Exact scaling.
16. End-to-end timing breakdown.
17. Budget-induced information gaps.
18. Zero-charge-weight information values.
19. Budget and charge sensitivity.
20. Parametric properties.
21. Historical classification corrections.
22. Historical applicability.
23. Matched-capacity certificates.
24. Diverse tool-workflow results.
25. Unsupported model tests.
26. Literature overlap.
27. Negative scientific results.
28. Verification results.
29. Final claim-to-evidence summary.

Avoid redundant exhibits merely to increase the apparent volume of the contribution.

Generate CSV, JSON and suitable LaTeX table fragments.

---

# PART XXVII — TESTING AND INDEPENDENT AUDIT

## 95. Required targeted tests

Add comprehensive tests for:

- Model validation.
- Actual-start semantics.
- Exact rational costs.
- Shared budgets.
- Initial affordability.
- Threshold-union completeness.
- Shared identity accounting.
- Incidentally attained threshold benefits.
- Two-world decomposition.
- Universal gated identities.
- Prefix cost accumulation.
- Minimal optimal closure.
- Tied closure feasibility.
- Exact constrained routing.
- World-disjoint DP compatibility.
- CP-SAT scaling.
- CP-SAT overflow rejection.
- CP-SAT status interpretation.
- Physical replay.
- Exact budgeted information identities.
- Positive information gap at zero charge weight.
- Parametric non-nestedness.
- Two-world frontier.
- Safe pruning.
- Duplicate-union handling.
- Interrupted solver bounds.
- Independent network reconstruction.
- Structural zero certificates.
- Unsupported model rejection.
- Corrupted certificate rejection.
- Checkpoint identity validation.

Do not write tests that merely reproduce the same implementation expression.

Independent behavior and reference agreement are required.

---

## 96. Independent numerical audit

Create a separate audit implementation that independently reconstructs:

- Population counts.
- Solver completion counts.
- Exact objective agreement.
- Expected physical charges.
- Budget violations.
- Threshold-union objectives.
- Information-gap decomposition.
- Minimal-closure certificate accuracy.
- Scaling summaries.
- Solver-status distributions.
- Structural-zero corrections.
- Negative results.

Do not import the same aggregation functions used to create the publication tables.

The audit must verify that all principal numbers match the frozen raw records.

---

## 97. Full regression and compatibility

Run:

- Existing 52 gated-tail tests.
- New budgeted structural tests.
- Existing headroom and recovery tests.
- Existing production affordability tests.
- Applicable lint.
- Shell syntax checks.
- Research CLI checks.
- Full Python regression.
- Branch-wide verifier.

Previous reported baseline:

```text
1,196 Python tests
451 subtests
28/28 branch-wide verifier stages
```

Report actual new results.

Do not assume that previous successful results remain valid after modifying source.

---

# PART XXVIII — CLAIM MANIFEST AND ACCEPTANCE LEDGER

## 98. Claim manifest

Every central claim must include:

```json
{
  "claim_id": "...",
  "statement": "...",
  "status": "...",
  "assumptions": [],
  "proof_reference": "...",
  "implementation_reference": "...",
  "independent_validation": [],
  "benchmark_population": "...",
  "effect_size": {},
  "uncertainty_or_bounds": {},
  "limitations": [],
  "prior_art_status": "...",
  "human_review_status": "..."
}
```

The claim verifier must reject:

- Exactness claims outside the supported model.
- Unproved general scheduling lower bounds.
- FPT claims from XP enumeration.
- Universal hardness statements.
- General budgeted nestedness claims.
- Unsupported exact solver statuses.
- Wall-clock superiority without measurements.
- Production acceleration claims from abstract objectives.
- Broad visual-agent generalization claims from declared workflows.
- Fabricated human proof approval.

---

## 99. Acceptance ledger

Create a requirement entry for each mandatory contribution and verification task.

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

Each entry must identify:

- Requirement.
- Priority.
- Implementation.
- Executed validation.
- Expected result.
- Actual result.
- Evidence paths.
- Evidence hash.
- Final status.
- Explanation.

Implementation completion and positive scientific results are separate.

A correctly executed study can conclude with a negative scientific finding.

An unexecuted study cannot.

---

# PART XXIX — PRIORITIES, TIME ALLOCATION, AND STOP RULES

## 100. P0 — Highest priority

Complete these before optional expansion:

1. Model semantics and proof corrections.
2. Threshold-union completeness theorem.
3. Fixed-world complexity result.
4. Exact two-world solver.
5. Inclusion-minimal closure certificate.
6. Budget-induced information-value theorem.
7. Strong generic constrained optimizer.
8. Unified exact solver API.
9. Analytical witnesses.
10. Independent tiny and dynamic validation.

These establish the central research contribution.

---

## 101. P1 — Mandatory experimental and publication evidence

After P0 passes:

1. Complete diverse six-family validation.
2. Complete genuinely binding-budget stress cases.
3. Complete strong solver scaling.
4. Complete budget and charge-weight sensitivity.
5. Correct historical structural certificates.
6. Strengthen the independent checker.
7. Complete focused literature comparison.
8. Produce publication tables and figures.
9. Produce claim manifest.
10. Reproduce the research package in isolation.

These make the contribution defensible.

---

## 102. P2 — Supporting generalization

Complete these after core correctness is established:

1. Diverse offline declared tool-workflow benchmark.
2. A posteriori capacity certificates.
3. Small matched-capacity study.
4. Complete two-world parametric frontier, if not already finished.
5. Additional stress scaling.

The workflow benchmark is an explicit user priority.

Protect a reasonable amount of time for it after core validation.

If the complete 12-workflow target cannot be reached, provide the completed diverse subset and explain the limitation rather than replacing it with twelve superficial copies of the same graph.

---

## 103. P3 — Do not implement in this phase

Defer:

- General progressive revelation.
- Arbitrary alternative fulfillment.
- Multiple concurrent declarations.
- Learned policy selectors.
- New generic rollout optimization.
- General closure-guided production heuristics.
- Complete production scheduler replacement.
- New Studio features.
- Large GPU experiments.
- Hundreds of additional natural-agent investigations.
- Integration of the remaining inherited dataset loaders.
- Large external downloads.

These are not necessary to establish the central contribution.

---

## 104. Suggested working allocation

Adapt to the actual remaining advisor deadline.

| Working interval | Priority |
|---|---|
| First 3–4 hours | Repository inspection, proof audit, analytical witnesses, protocol freeze |
| Next 5–7 hours | Exact structural algorithms and integer comparator |
| Next 4–6 hours | Frozen independent validation and bug correction |
| Next 4–6 hours | Information-value analysis, stress benchmarks, scaling |
| Next 3–4 hours | Diverse workflows, certificate improvements, historical corrections |
| Remaining time | Full verification, reproducibility, final report and evidence freeze |

These are internal maximum planning allocations, not guaranteed completion times.

Do not consume the full advisor window with implementation.

Leave time for the subsequent independent closeout and human-author review.

---

## 105. Gate B1 — Mathematical correctness

Before the frozen main evaluation, require:

- A coherent proof of threshold-union completeness.
- A valid two-world characterization.
- Correct shared-budget semantics.
- Correct minimal-closure certificate.
- Correct information-gap decomposition.
- Independent analytical witness agreement.

If a result fails:

- Preserve the failure.
- Attempt justified correction.
- Retest.
- Withdraw the unsupported statement if necessary.

Do not discard the established Attempt 1 theorem.

---

## 106. Gate B2 — Algorithmic correctness

Require:

- Zero unexplained discrepancies against independent exhaustive physical replay.
- Zero unexplained discrepancies against completed dynamic references.
- Valid original budget feasibility.
- Valid physical early dispatch.
- Valid selected identity accounting.
- Correct exact and incomplete solver statuses.

Any unresolved correctness discrepancy affecting a central result prevents that claim from entering the final freeze.

---

## 107. Gate B3 — Benchmark completeness

Require:

- All six planned graph families represented.
- Multiple world counts.
- Shared and world-disjoint structures.
- Private and adopted variants.
- Heterogeneous and rational costs.
- Multiple budget dimensions.
- Genuine binding-budget cases.
- Exact generic optimizer comparison.
- Negative and unsupported controls.
- Achieved structural coverage report.

The benchmark must exercise every principal established theorem.

Do not claim comprehensive generalization if an important supported regime was never evaluated.

---

## 108. Gate B4 — Scientific contribution

Assess separately:

- Mathematical novelty.
- Scheduling-specific differentiation.
- Algorithmic structural value.
- Practical runtime competitiveness.
- Empirical generalization.
- Reproducibility.

Do not fail this gate solely because CP-SAT is faster.

Do not pass it solely because the specialized solver beats exhaustive subsets.

Determine the strongest defensible contribution supported by all evidence.

---

## 109. Gate B5 — Publication evidence freeze

Require:

- Reconciled exact numbers.
- Verified claim manifest.
- Complete assumptions.
- Correct complexity statements.
- Independent certificate audit.
- Reproducible principal benchmarks.
- Explicit negative findings.
- Strong related-work positioning.
- Clear practical limitations.
- Human proof-review status.

Human approval must remain pending unless an actual human co-author has approved the proof.

Do not let pending human review prevent delivery of a technically complete proof dossier.

---

# PART XXX — FINAL DELIVERY

## 110. Required research report

Produce:

```text
docs/ICAPS2027_BUDGETED_CLOSURE_RESEARCH_REPORT.md
```

Include:

### A. Executive verdict

What was established, what failed, and overall research completion.

### B. Previous research context

Concise explanation of the transition from generic rollout to exact structural optimization.

### C. Formal scheduling model

Complete assumptions and physical execution semantics.

### D. Threshold-union theorem

Statement, proof, complexity and limitations.

### E. Two-world theorem

Statement, proof, implementation and complexity.

### F. Minimal-closure certificate

Proof, tie behavior and empirical coverage.

### G. Budget-induced information value

Exact identities, three-operation witness and sensitivity results.

### H. Parametric behavior

Surviving properties, non-nestedness and two-world frontier.

### I. Complexity map

All proved and unresolved regimes.

### J. Exact solver architecture

Routing, implementation and status handling.

### K. Independent correctness validation

Analytical, exhaustive and dynamic-reference results.

### L. Benchmark suite

All graph families, factor definitions and achieved diversity.

### M. Binding-budget stress study

Exact results and genuine constrained difficulty.

### N. Strong generic comparator

Fair comparison against CP-SAT or the strongest available alternative.

### O. Scaling and computation

Solver-only and end-to-end performance.

### P. Historical compatibility

Corrected certificates and applicability.

### Q. Diverse workflow study

Domain-level examples and supported/unsupported cases.

### R. Novelty and related work

Precise differentiation and known specializations.

### S. Negative results

Every important unsupported or unsuccessful claim.

### T. Verification and reproducibility

Actual commands, tests, audits and archive identities.

### U. Final research status

What remains for the last verification and publication phase.

---

## 111. Required standalone benchmark delivery

Provide a complete benchmark artifact containing:

```text
benchmark-manifest.json
benchmark-specification.md
instance-schema.json
generator-source/
analytical-witnesses/
frozen-instances/
stress-instances/
scaling-instances/
workflow-instances/
unsupported-instances/
reference-results/
verification/
README.md
SHA256SUMS
```

If large populations are generated deterministically from manifests and seeds, include the generator and exact generation identities rather than unnecessary duplicated files.

The benchmark package should be usable by an independent researcher without access to the private repository history.

Include a small smoke reproduction.

Include the complete principal validation reproduction.

Identify optional dependencies.

Do not include unauthorized dataset contents.

---

## 112. Required final archives

Deliver:

```text
source.zip
research-evidence.tar.gz
review-evidence.zip
benchmark-suite.zip
SHA256SUMS
environment.json
```

The anonymous review supplement should contain:

- Precise formal model.
- Proof dossier.
- Exact closure implementation.
- Budgeted structural implementation.
- Two-world solver.
- Generic comparator adapter.
- Independent subset simulator.
- Independent event reference.
- Benchmark generator or frozen manifests.
- Main per-instance results.
- Independent certificate checker.
- Numerical audit.
- Reproduction commands.
- Relevant negative results.

Respect the conference's applicable supplementary material limits.

Verify anonymity.

Exclude:

- Credentials.
- `.env`.
- Personal account details.
- Identifying private filesystem paths where unnecessary.
- Private service endpoints.
- Unauthorized data.

Execute the principal verification from an isolated extraction.

Do not claim isolation merely because files were compressed.

---

# PART XXXI — FINAL PAPER POSITIONING

## 113. Preferred paper title

Provisional title:

**Exact Speculative Scheduling under Irreversible Budgets: Closure, Information Value, and Tractability**

Alternative:

**From Minimum Cuts to Budgeted Threshold Unions: Exact Conditional Scheduling with Few Worlds**

Choose the title after proof and literature verification.

The title must not imply general exact scheduling outside the supported subclass.

---

## 114. Three central contributions

The short paper should emphasize three coherent contributions.

### Contribution C1 — Structural scheduling characterization

Establish the gated-tail makespan formula, static-policy sufficiency, and exact closure optimization under the supported fixed-revelation contract.

Show that the unconstrained minimum cut represents the information gap in that subclass.

### Contribution C2 — Irreversible-budget tractability and information value

Establish:

- Exact fixed-world threshold optimization.
- Specialized two-world vector-budget solving.
- The inclusion-minimal closure affordability certificate.
- The relevant polynomial and NP-complete regimes.
- The budget-induced information-gap decomposition.
- Positive information value caused solely by robust budgets.

### Contribution C3 — Independent experimental evidence

Provide:

- Exact validation across diverse structures.
- Genuinely binding-budget benchmarks.
- Strong generic exact optimization comparisons.
- Structural and computational scaling.
- Diverse declared tool-workflow relevance.
- Honest historical applicability and production limitations.

The earlier admission, rollout, recovery and headroom research should support the motivation or supplement.

Do not attempt to fit every historical mechanism into the central paper narrative.

---

## 115. Claims explicitly prohibited

Do not claim:

- First maximum-weight closure algorithm.
- First use of minimum cut for speculative execution.
- New generic set-union knapsack theory without differentiation.
- General exact conditional scheduling.
- General polynomial complexity with unrestricted worlds.
- FPT complexity from fixed-world enumeration.
- Universal hardness of every contended graph.
- Universal nestedness under binding budgets.
- Unconditional information-value identities.
- Arbitrary-precision exactness from a floating-point solver interface.
- Universal wall-clock superiority.
- General natural-agent acceleration.
- General visual benchmark quality improvement.
- Production deployment effectiveness from offline graph experiments.
- Guaranteed ICAPS acceptance.

The strongest legitimate contribution is the scheduling-specific tractability structure and its information-value consequences.

---

# PART XXXII — REQUIRED FINAL ANSWERS

## 116. Mathematical questions

Answer explicitly:

1. Is the original gated-tail theorem still valid?
2. Is static-policy sufficiency valid under binding budgets?
3. Is threshold-union completeness proved?
4. Does it hold for shared identities?
5. Does it hold for arbitrary nonnegative rational vector costs?
6. What is the complete fixed-world arithmetic and bit-complexity statement?
7. Is XP the correct classification?
8. Is the two-world decomposition valid?
9. How are universally required gated identities handled?
10. What is the actual two-world algorithmic complexity?
11. Is the inclusion-minimal closure affordability certificate an iff result?
12. Are all four budgeted information identities valid?
13. Can budgets alone create positive information value at zero charge weight?
14. What is the precise joint-affordability condition?
15. Which parametric properties survive binding budgets?
16. Does the corrected non-nestedness witness behave as predicted?
17. Is the two-world complete frontier established?
18. Which complexity regimes remain unsupported?

---

## 117. Algorithmic questions

19. Which exact solver methods are implemented?
20. How does the unified solver select a method?
21. Are all recovered physical policies feasible?
22. Are exact and limited results distinguished?
23. How is rational arithmetic preserved?
24. What generic comparator was implemented?
25. How are integer coefficient limits handled?
26. How many tied-optimum certificate cases were verified?
27. How much candidate-space reduction does threshold enumeration provide?
28. How much improvement comes from incremental search optimizations?
29. Where does the specialized solver outperform the generic optimizer?
30. Where does the generic optimizer outperform the specialized solver?
31. What is the largest solved two-world instance?
32. What is the largest solved shared-identity fixed-world instance?
33. How often does the minimal-closure certificate avoid constrained search?

---

## 118. Benchmark and generalization questions

34. How many independent graph families were evaluated?
35. How many unique base graphs were generated?
36. How many matched dependency variants were evaluated?
37. What proportion of cases have genuine strict budget-induced objective loss?
38. What proportion exercise shared useful identities?
39. What proportion exercise multiple active budget constraints?
40. How many independent exhaustive exact comparisons completed?
41. How many dynamic exact references completed?
42. Were any unexplained correctness discrepancies found?
43. How many unsupported cases were correctly rejected?
44. How does information value vary by world count?
45. How does information value vary by graph family?
46. How does information value vary by budget severity?
47. How often is information valuable at zero charge penalty?
48. How many historical structural certificates were corrected?
49. How many historical cases are supported by the final exact model?
50. How many a posteriori capacity certificates were established?
51. Which declared tool-workflow domains were evaluated?
52. What practical generalization is established?
53. What practical generalization remains unsupported?

---

## 119. Scientific contribution questions

54. What is the strongest established new theorem?
55. What is the strongest established new algorithmic contribution?
56. Which results are known optimization specializations?
57. Which scheduling-specific results remain plausibly differentiated?
58. What is the closest prior work?
59. Are any originality claims unresolved?
60. Does the evidence justify a focused ICAPS short paper?
61. Is a long methodology paper justified?
62. What negative findings must be prominently disclosed?
63. What is the final recommended paper narrative?
64. What exactly remains for the last research closeout?
65. Is another major implementation phase necessary?

Answer using actual evidence, not aspiration.

---

# PART XXXIII — REQUIRED FINAL RESPONSE FORMAT

## 120. Final coding-agent report

Return:

```text
OVERALL PENULTIMATE IMPLEMENTATION STATUS:
    COMPLETED / NOT COMPLETED

CENTRAL SCIENTIFIC CONTRIBUTION:
    ...

GATE B1 — MATHEMATICAL CORRECTNESS:
    ...

GATE B2 — ALGORITHMIC CORRECTNESS:
    ...

GATE B3 — BENCHMARK COMPLETENESS:
    ...

GATE B4 — SCIENTIFIC CONTRIBUTION:
    ...

GATE B5 — PUBLICATION EVIDENCE:
    ...

THRESHOLD-UNION THEOREM:
    ...

FIXED-WORLD COMPLEXITY:
    ...

TWO-WORLD DECOMPOSITION:
    ...

MINIMAL-CLOSURE AFFORDABILITY CERTIFICATE:
    ...

BUDGET-INDUCED INFORMATION VALUE:
    ...

ZERO-CHARGE-WEIGHT INFORMATION VALUE:
    ...

PARAMETRIC FRONTIER:
    ...

UNIFIED EXACT SOLVER FAMILY:
    ...

STRONG GENERIC OPTIMIZER:
    ...

INDEPENDENT EXACT VALIDATION:
    Base graphs:
    Matched variants:
    Complete exact comparisons:
    Exact agreements:
    Unresolved:
    Counterexamples:
    Corrected:
    Unexplained discrepancies:

DIVERSE BENCHMARK SUITE:
    Graph families:
    Base instances:
    Binding stress instances:
    World counts:
    Budget dimensions:
    Private/adopted coverage:
    Genuine strict-loss coverage:
    Unsupported controls:

SCALING:
    Two-world:
    Fixed-world:
    Variable-world:
    Generic comparison:
    End-to-end timing:

INFORMATION-VALUE FINDINGS:
    ...

HISTORICAL CORRECTIONS:
    ...

CAPACITY CERTIFICATES:
    ...

TOOL-WORKFLOW GENERALIZATION:
    Domains:
    Distinct workflows:
    Exact-supported workflows:
    Unsupported workflows:
    Actual runtime fixtures:
    External calls:

NEGATIVE SCIENTIFIC RESULTS:
    ...

LITERATURE AND NOVELTY:
    ...

HUMAN PROOF REVIEW STATUS:
    ...

MANDATORY REQUIREMENTS:
    Total:
    Passed:
    Negative scientific results:
    Failed:
    Blocked:
    Deferred:

VERIFICATION:
    Targeted tests:
    Full regression:
    Branch-wide verifier:
    Independent audit:
    Deliberate corruption tests:
    Isolated reproduction:
    Checksums:

DELIVERY:
    Report:
    Theory dossier:
    Benchmark package:
    Source archive:
    Evidence archive:
    Anonymous supplement:
    Reproduction commands:

ICAPS PAPER RECOMMENDATION:
    ...

REMAINING WORK FOR FINAL CLOSEOUT:
    ...
```

Report all limitations.

Provide exact file locations and runnable reproduction commands.

Do not summarize only favorable numbers.

---

# FINAL EXECUTION INSTRUCTION

PARSEC-VL has already undergone extensive implementation and scientific investigation.

The strongest currently established result is the exact gated-tail closure formulation of speculative conditional scheduling under fixed revelation, ample resources, and loose irreversible budgets.

The principal limitation is its assumption of nonbinding budgets.

This implementation phase must complete that missing part.

Your central assignment is to establish, validate, and integrate a mathematically precise family of exact optimization methods for budget-constrained gated-tail scheduling.

The most important results are:

1. Exact threshold-union completeness.
2. Polynomial tractability for fixed explicit world count.
3. Efficient two-world vector-budget optimization.
4. Inclusion-minimal closure as an exact affordability certificate.
5. Budget-induced information-value decomposition.
6. A precise complexity map.
7. Strong generic constrained optimization comparisons.
8. Comprehensive independent correctness validation.
9. Diverse scheduling and tool-workflow benchmark coverage.
10. Publication-ready reproducibility.

Work through repairable mathematical and implementation failures using meaningful trial and error.

Investigate why a proposed method fails.

Correct its assumptions or implementation.

Preserve counterexamples.

Rerun independent validations.

Continue until the mandatory research questions are resolved or a scientifically justified unsupported result is established.

Do not stop after a superficial implementation.

Do not benchmark only simple cases where the unconstrained optimum already fits the budget.

Do not count many random seeds as structural diversity.

Do not weaken strong generic baselines.

Do not force favorable performance.

Do not introduce another broad scheduling architecture.

The final research package should answer one coherent question:

**When is optimal speculative scheduling under irreversible budgets tractable, what structural properties make it difficult, and how do those budgets change the value of advance information?**

The benchmark suite must test that answer across diverse graph structures, budget regimes, dependency semantics, world counts, and interpretable tool workflows.

The subsequent final phase should be able to concentrate on independent verification, targeted corrections, human proof review, and publication preparation.

**Complete the mathematics. Implement the exact methods. Falsify them independently. Establish meaningful benchmark diversity. Compare against strong optimization methods. Preserve every important limitation. Deliver the research as a coherent, reproducible scientific contribution.**