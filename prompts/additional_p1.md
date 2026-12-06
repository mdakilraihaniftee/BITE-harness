# PARSEC-VL — Additional Research Phase 1 of 4

## Capacity-Aware Exact Bounds, Causal Policy Realization, Information-Dependent Resource Constraints, and the Optional-Information Complexity Boundary

**Project:** PARSEC-VL

**Research title:** Observe Early, Commit Late: Exact Speculative Scheduling under Irreversible Budgets and Progressive Information

**Repository:** `/home/ai5377/BITE-harness`

**Expected branch:** `icaps_27`

**Target conference:** ICAPS 2027

**Target publication:** Main-track LONG PAPER

**Current assignment:** Additional Research Phase 1 of 4

**Research priority:** Mathematical novelty, methodological improvement, correctness, practical applicability, and convincing independent validation.

---

# PART I — YOUR ROLE, OBJECTIVE, AND RESEARCH STRATEGY

## 1. Your role

Act as a senior automated planning researcher, theoretical computer scientist, mathematical optimization specialist, scheduling algorithm researcher, and experienced research software engineer.

You should have expertise in:

- Automated planning and scheduling.
- Conditional and contingent scheduling.
- Nonanticipative stochastic optimization.
- Resource-constrained project scheduling.
- Progressive information acquisition.
- Speculative execution.
- Renewable and irreversible nonrenewable resources.
- Combinatorial optimization.
- Scenario-tree algorithms.
- Computational complexity.
- Approximation algorithms.
- Energetic reasoning.
- Conditional temporal networks.
- Exact mathematical certification.
- Independent experimental validation.
- Scientific reproducibility.

This is not an ordinary software implementation assignment.

The primary objective is to strengthen the scientific contribution of PARSEC-VL so that it becomes more competitive as an ICAPS main-track long paper.

Writing more code, passing more tests, or producing more figures is not sufficient.

You must investigate whether the proposed mathematical extensions are valid, whether they provide genuinely useful knowledge beyond the existing work, and whether their experimental results justify their inclusion in the paper.

## 2. User objective and remaining research opportunities

The advisor requires a long paper.

A short-paper submission is not the intended outcome.

The existing research has already completed several implementation, empirical, and theoretical development phases. Three major final theoretical phases were recently completed.

The independent reviewer subsequently identified significant remaining concerns:

- The central theorem assumes ample renewable capacity.
- Optional informative speculation is excluded.
- The theoretical model is substantially restricted.
- Existing practical applicability is limited.
- The strongest prior-art differentiation remains unresolved.
- Experimental workloads are predominantly internally constructed.
- The final mathematical scheduler has not demonstrated natural downstream adoption.

The advisor has permitted another four tightly bounded research-development phases.

This is the first of those four phases.

The first phase should perform as much of the important mathematical investigation, implementation, falsification, and initial experimental evaluation as reasonably possible.

Do not intentionally postpone an important task merely because later phases are available.

The subsequent phases will be determined using the actual findings of this phase.

## 3. Overall four-phase strategy

The provisional four-phase structure is:

### Additional Phase 1 — Current assignment

Establish and implement:

- Capacity-aware lower bounds.
- Causal feasible policy construction.
- Independently verified original-instance optimality intervals.
- Information-aware compulsory resource reasoning.
- Restricted finite-capacity approximation results, if mathematically justified.
- Optional informative-probe complexity boundaries.
- Initial symbolic mathematical falsification.
- Broad initial benchmark validation.
- Closest-prior-art investigation.
- A comprehensive research report identifying the strongest remaining opportunities.

### Additional Phase 2

Use Phase 1 evidence to improve whichever new methodological contribution appears strongest.

Potential examples include tighter information-capacity interaction bounds, stronger exactness conditions, better causal realization, or stronger structural complexity results.

Do not preselect this phase before obtaining Phase 1 findings.

### Additional Phase 3

Independent confirmation, external structural benchmarks, stronger comparators, generalization, and targeted scientific stress tests.

### Additional Phase 4

Final mathematical and originality audit, evidence integration, reproducibility, and publication-quality closeout.

These latter three phases are provisional.

Your current assignment is to front-load scientific discovery so that later decisions can be based on actual results rather than speculation.

---

# PART II — EXISTING PROJECT CONTEXT

## 4. Original PARSEC-VL architecture

PARSEC-VL originated as an extension of OpenVLHarness, a multimodal tool-using agent framework.

The original system includes:

- Coordinator and worker agents.
- Parallel model and tool execution.
- Conditional physical task graphs.
- Shared worker and service capacities.
- Global and per-actor irreversible budgets.
- Selective speculative execution.
- Private speculative artifacts.
- Artifact adoption and reuse.
- Communication and memory.
- Dependency-aware scheduling.
- Monte Carlo planning.
- Budget-protected speculative execution.
- Investigation Studio visualization.
- Exact and approximate scheduling references.

Earlier research investigated performance improvements through critical-path scheduling, parallel Monte Carlo planning, speculative execution, protected admission, and rollout-based decisions.

However, several promising heuristics failed to establish sufficiently differentiated scientific contributions.

Examples:

- Mandatory-charge rollout bounds reduced simulated continuations by approximately 27.4%, but a strong generic bound already captured equivalent unavoidable costs.
- Certificate reuse was faster but rejected some viable proposals.
- Certificate repair was not consistently faster than solving from scratch.
- Hybrid recovery failed its preregistered computational advantage threshold.
- Scheduling portfolios did not consistently outperform strong constant policies.
- General production latency improvement was not established.
- Natural VLM action-plan adoption was extremely limited.

Consequently, the research evolved toward exact structural scheduling theory.

Do not restart these earlier research directions unless there is a compelling mathematical reason.

## 5. Existing theoretical Phase 1

The earlier progressive Phase 1 established:

- Progressive observable information.
- A separation-tail deadline characterization.
- Componentwise greatest feasible start tables.
- Worldwise least irreversible paid identity sets.
- Minimum sufficient shared vector budgets.
- Horizon-independent optimization.
- Maximum-closure expected optimization under loose budgets.
- Binding-budget expected optimization.
- XP complexity in explicit world count.

Reported validation included:

- 10,000 independent deadline-oracle agreements.
- 1,152 exact optimization agreements.
- 138 strict budget-loss cases.
- 5,760 reproduced single-revelation records.

The principal limitation was that the information calendar was initially externally prescribed.

## 6. Existing theoretical Phase 2

The earlier Phase 2 established:

- Earliest causal mandatory observation normalization.
- Mandatory physical observation backbones.
- Timing-informative and survival observations.
- Observe-early, commit-late normal form.
- Greatest residual deadline tables.
- Exact robust and affine optimization.
- Bottleneck-plus-expected-expenditure optimization.
- Lexicographic objectives.
- Minimum sufficient scalar-budget frontiers.
- Strong NP-completeness of an explicit chance-deadline problem.
- Objective-dependent information-critical budgets.
- Capacity-relaxed original-instance lower bounds.
- Original physical optimality certificates.

Reported historical applicability:

| Population | Original optimum certificates |
|---|---:|
| Primary archived instances | 86/240 |
| Larger archived instances | 0/60 |
| Structural generalization instances | 20/48 |
| Combined | 106/348 |

All 106 certificates confirmed previously known optimal values.

No newly resolved historical optimum was established.

## 7. Existing theoretical Phase 3

The final Phase 3 established:

- Compact information trees constructed directly from physical histories.
- Exact tree-based physical floors.
- Greatest start-table aggregation.
- Common-slope acquisition-removal thresholds.
- Heterogeneous affine thresholds.
- Tree-based nonanticipativity.
- Tree-based release-observability checks.
- Independently checkable exact scalar certificates.
- Repair of previously identified certificate defects.
- Expected-objective subtree closure compression.

Final reported validation:

| Study | Result |
|---|---|
| Retained scalar frontiers | 1,188 verified |
| Reconstructed scalar objective comparisons | 2,304 exact agreements |
| Fresh physical models | 96 |
| Exact physical CP-SAT matches | 170 |
| Matching infeasibility outcomes | 22 |
| Historical normalized bounds | 348 |
| Original optimum certificates | 106 |
| Retained regression tests | 1,350 |
| Retained subtests | 451 |
| Branch-wide verification | 28/28 stages |

Maximum verified scale:

- 2,048 explicit worlds for common-slope optimization.
- 1,024 explicit worlds for heterogeneous affine optimization.
- 64 operations together with 2,048 worlds.
- 128 operations in other scaling layouts.

Final matched timing:

- 2.50× median trial-level matched solve ratio.
- 2.21× median layout-level matched solve ratio.
- 3.68× median complete solve-and-proof ratio.
- Some small and sparse cases favor the pairwise algorithm.

Important limitations:

- No general finite-capacity exact theorem.
- No general optional informative sensing theorem.
- No newly resolved historical optima.
- Zero original optimum certificates on the larger 60-instance population.
- Limited measured total-memory improvement.
- Tree closure compression increased aggregate arc count.
- Definitive theorem-level originality remains unresolved.

## 8. Original downstream evidence

The repository retains:

- 33 downstream benchmark identifiers.
- 198 investigations.
- 182 distinct official benchmark examples.
- Zero naturally generated action plans in the audited investigation population.

Do not claim that the final exact scheduling methodology has been naturally exercised by these investigations.

The current theoretical contribution concerns host-declared contingent physical scheduling contracts.

The visual-agent framework is a motivation and source of trace-grounded examples, not demonstrated evidence of production speedup.

---

# PART III — CURRENT MATHEMATICAL BASELINE

## 9. Supported exact scheduling model

The existing core model contains:

- A common physical precedence DAG \(G=(O,E)\).
- Stable physical operation identities.
- Explicit finite supported worlds \(W\).
- Positive rational probabilities.
- Fixed predecessor-closed mandatory sets \(M_w\).
- Positive deterministic residual processing durations.
- World-invariant, noninformative discretionary operations.
- Nonnegative additive irreversible acquisition costs.
- Shared global and per-actor resource budgets.
- Progressive refining observable histories.
- Supported physical releases, guards, and adoption semantics.
- At-most-once physical execution per identity per world.
- Ample renewable capacity for the principal exact theorem.

A common mandatory predecessor-closed physical observation backbone is supported.

Backbone durations and outcomes may depend on the realized world but not on chosen execution starts.

Completion and revelation precede dispatch at equal physical times.

The model distinguishes:

1. Evidence-ready completion.
2. Observable termination.
3. Physical resource drain.
4. Host-return time.

Do not conflate them.

## 10. Existing normal-form theorem

Under the supported assumptions, for every feasible nonanticipative policy \(\pi\), there exists a normal-form policy \(\pi^{NF}\) satisfying:

\[
T_w(\pi^{NF})\leq T_w(\pi)
\]

and:

\[
P_w(\pi^{NF})\subseteq P_w(\pi)
\]

for every world \(w\).

Here:

- \(T_w\) is the relevant evidence-ready completion time.
- \(P_w\) is the set of irreversibly paid physical identities.

This means each supported policy can be weakly dominated by its normal form.

It does not mean one universally optimal policy simultaneously minimizes completion and expenditure across every possible objective.

## 11. Greatest feasible start table

Let:

- \(\delta(w,v)\) be the first observable separation time between worlds.
- \(\ell_w(o)\) be the mandatory completion tail for identity \(o\).
- \(D_w\) be the prescribed deadline in world \(w\).

The greatest feasible start characterization is:

\[
q_{v,o}(D)=
\min_{\substack{
w:o\in M_w\\
D_w-\ell_w(o)<\delta(w,v)
}}
[D_w-\ell_w(o)].
\]

An empty minimum equals infinity.

Under the supported contract, the finite entries determine the least irreversible acquisition set associated with the deadline vector.

## 12. Minimum sufficient budget

For least paid set \(P_v^D\):

\[
B_j^{\min}(D)=
\max_v c_j(P_v^D).
\]

The deadline vector is feasible exactly when:

- Its physical deadline floors are satisfied.
- Its derived minimum sufficient budgets fit the declared shared caps.

The existing algorithms exploit this structure for exact robust, affine, and expected-objective optimization.

Preserve this mathematical machinery.

The additional phases must extend or strengthen it rather than replace it with an unrelated solver architecture.

## 13. Existing objective-dependent complexity map

The reported results include:

| Problem | Classification |
|---|---|
| Prescribed deadline feasibility | Polynomial |
| Loose-budget expected objective | Polynomial maximum closure |
| Binding expected objective with fixed explicit world count | XP |
| Binding expected objective with unrestricted worlds | Strongly NP-hard |
| Common robust completion | Polynomial |
| Affine bottleneck plus expected expenditure | Polynomial |
| Lexicographic robust optimization | Polynomial |
| Scalar minimum sufficient budget frontier | Polynomial |
| Explicit chance-deadline decision | Strongly NP-complete |

The proposed additional work should investigate two new boundaries:

1. Finite renewable capacity.
2. Optional informative physical operations.

---

# PART IV — SCIENTIFIC FINDINGS FROM THE LATEST REVIEW

## 14. Independent reviewer concerns

The latest independent reviewer identified the following important publication risks:

1. The existing methodology uses established mathematical techniques.
2. The problem may have been restricted excessively to obtain tractability.
3. Conditional temporal-network overlap remains insufficiently resolved.
4. Speculative operations cannot reveal world information.
5. The principal benchmarks are internally constructed.
6. There is limited practical evidence for naturally generated contingent plans.
7. Renewable contention breaks the principal exact theorem.
8. Explicit worlds may be exponentially numerous in a compact representation.
9. Continuous-time proof details require additional scrutiny.
10. Stronger external optimization baselines are desirable.
11. Expected objectives assume known probabilities.
12. The paper risks containing too many disconnected contributions.

The reviewer proposed finite-capacity bounds, list scheduling, optional-information hardness, symbolic verification, formal temporal-network comparison, and PSPLIB evaluation.

The planner subsequently identified several mathematical problems with the original finite-capacity proposal.

You must address those problems before claiming any new theorem.

## 15. Principal research direction selected for this phase

The integrated research direction is:

**Characterize how information-forced irreversible acquisitions interact with renewable physical capacity, and establish what changes computationally when informative operations become optional.**

The intended scientific contribution is not merely:

> We combine a scheduling heuristic with a lower bound.

The intended stronger contribution is:

> The existing exact acquisition characterization can generate necessary physical resource obligations, strengthening certified optimization beyond the ample-capacity tractable core. Furthermore, relaxing the information-source restriction changes the complexity of prescribed-deadline feasibility.

This is the direction to investigate.

It remains a research objective until proved and independently validated.

---

# PART V — STARTING-STATE AUDIT AND RESEARCH GOVERNANCE

## 16. Inspect the actual repository before modifying it

Locate and inspect the existing research modules, proof documents, experiment runners, manifests, and archives.

Important reports include:

```text
docs/ICAPS2027_FINAL_LONG_PAPER_RESEARCH_REPORT.md

docs/icaps2027/progressive_phase3/
docs/icaps2027/progressive_phase2/
docs/icaps2027/progressive_phase1/
docs/icaps2027/gated_tail_budgeted/
docs/icaps2027/gated_tail_closure/
docs/icaps2027/closeout/
```

Final Phase 3 run:

```text
outputs/parsec_vl/icaps2027-tree-final/
    phase3-20261204-r4/
```

Historical research populations may be stored under:

```text
outputs/parsec_vl/icaps2027-publication/
outputs/parsec_vl/icaps2027-headroom/
outputs/parsec_vl/icaps2027-recovery/
outputs/parsec_vl/icaps2027-closeout/
outputs/parsec_vl/icaps2027-progressive/
outputs/parsec_vl/icaps2027-normalform/
```

The paths are starting references, not guarantees that every file exists.

Resolve the actual locations.

Identify:

- Existing exact deadline solver.
- Information-tree solver.
- Independent certificate checker.
- Existing finite-capacity event reference.
- Historical original physical replay.
- Existing capacity repair mechanisms.
- Existing CP-SAT comparators.
- Protected admission rules.
- Historical known-optimum provenance.
- Current benchmark serialization and checkpoint contracts.

Reuse these components.

Avoid creating unnecessary parallel implementations.

## 17. Freeze the starting state

Before changing the research implementation:

- Record repository branch and commit.
- Record staged and unstaged changes.
- Preserve the existing staged merge.
- Record source hashes.
- Record existing experiment manifest hashes.
- Verify available archived principal results.
- Record dependency versions.
- Record CPU and memory configuration.
- Record available disk space.
- Record missing archives or historical source identities.

Create a versioned starting-state manifest and a recoverable source snapshot.

Do not commit, push, reset, abort the staged merge, or delete unrelated work.

Do not overwrite existing scientific results.

## 18. Prospective research protocol

Create a preregistration for the new phase before inspecting the new held-out outcomes.

Include:

- Research questions.
- Candidate theorems.
- Primary hypotheses.
- Alternative explanations.
- Planned counterexamples.
- Benchmark populations.
- Development versus held-out separation.
- Primary metrics.
- Statistical procedures.
- Computational limits.
- Exclusion rules.
- Negative-result handling.
- Acceptance criteria.

The 348 archived workloads have already been inspected in earlier research.

They are a retrospective transfer and applicability population, not an untouched confirmatory set.

Create fresh independently generated workloads for confirmatory testing of the new methodology.

Do not repeatedly modify the method using held-out results and then describe the final results as preregistered.

---

# PART VI — RESEARCH QUESTIONS AND HYPOTHESES

## 19. Principal research questions

Answer the following.

### RQ1 — Capacity-aware lower bounds

Can the existing normal-form relaxation be strengthened with worldwise resource-constrained completion bounds without losing mathematical validity?

### RQ2 — Information-capacity interaction

Can the greatest deadline table identify compulsory speculative resource usage that ordinary mandatory-work capacity bounds miss?

### RQ3 — Causal feasible realization

Can a normal-form-guided scheduler produce independently verified original physical policies without using hidden information or violating irreversible budgets?

### RQ4 — Restricted finite-capacity guarantees

Can the existing methodology admit a rigorous additive or approximation guarantee under a meaningful restricted finite-capacity contract?

### RQ5 — Optional informative speculation

Does allowing optional informative probes change prescribed-deadline feasibility from polynomial to strongly NP-hard within the same physical acquisition framework?

### RQ6 — Task-relevant information

Can the amount of necessary optional information be characterized using conflicts between mandatory physical obligations rather than requiring complete world identification?

### RQ7 — Scientific applicability

Do the new lower and upper bounds improve original-instance certification, including on the previously unresolved larger archived population?

## 20. Main hypotheses

Treat these as hypotheses, not results.

- H1: Combining normal-form and per-world capacity constraints produces a lower bound at least as strong as either component alone.
- H2: Information-induced compulsory resource reasoning strictly strengthens ordinary capacity bounds on some nontrivial instances.
- H3: Causal normal-form-guided realization produces feasible upper bounds on a meaningful fraction of the original instances.
- H4: The new method improves certified optimality intervals over existing normal-form relaxation and standard feasible-policy baselines.
- H5: Optional informative probes make prescribed-deadline feasibility strongly NP-hard even with simple processing and resource assumptions.
- H6: A recognizable restricted finite-capacity contract permits a mathematically valid completion guarantee.
- H7: The improvements are not restricted to one hand-designed counterexample or one internally generated workload family.

Hypotheses may fail.

Do not alter their definitions after observing unfavorable results.

---

# PART VII — A1: CAPACITY-AWARE LOWER BOUNDS

## 21. Implement the basic worldwise energy lower bound

For each world \(w\), mandatory identity set \(M_w\), resource pool \(r\), resource demand \(a_{or}\), processing duration \(p_o\), and capacity \(\kappa_r\), investigate:

\[
E_{w,r}=
\frac{\sum_{o\in M_w}a_{or}p_o}{\kappa_r}.
\]

If all relevant mandatory work must finish before the objective's evidence-ready completion, then:

\[
T_w\geq E_{w,r}.
\]

Explicitly establish:

- Which operations belong in the mandatory workload.
- Which mandatory probes must be counted.
- Whether already-paid reusable work is included once.
- Whether work after evidence readiness is excluded.
- Whether release times or an initial time origin modify the expression.
- Whether resource occupation is represented by service slots or general cumulative demands.

Do not include optional drain-only work in a mandatory completion lower bound unless the objective requires its completion.

Implement the bound for the original resource semantics.

## 22. Implement stronger deterministic per-world bounds

For each world, construct a matched perfect-information physical scheduling relaxation.

The comparator should preserve:

- Original mandatory operations.
- Original physical durations.
- Original precedence constraints.
- Original cumulative resource demands.
- Original renewable capacities.
- Relevant original release dates.
- Mandatory observation work required by the contract.

It may relax nonanticipativity.

It must not introduce constraints that exclude an original feasible policy.

For exact deterministic per-world optimum:

\[
C_w^{PI,\mathrm{cap}},
\]

establish:

\[
T_w(\pi)\geq C_w^{PI,\mathrm{cap}}
\]

for every feasible original policy.

Use a layered hierarchy:

### Level 0

Existing normalized physical floors.

### Level 1

Mandatory critical-path and energy bounds.

### Level 2

Stronger deterministic resource bounds, where sound.

### Level 3

Exact or bounded deterministic CP-SAT optimization.

Maintain distinct statuses:

```text
EXACT_OPTIMAL
CERTIFIED_LOWER_BOUND
FEASIBLE_INCUMBENT
INFEASIBLE_PROVEN
TIME_LIMIT
UNKNOWN
UNSUPPORTED
```

An unproven feasible CP-SAT incumbent is not a lower bound.

When exact scaling is required, use a justified integer representation of rational data.

Do not round rational durations or releases in a way that invalidates the lower-bound direction.

## 23. Integrate the capacity floors into the existing solver

Investigate:

\[
\widehat F_w=
\max(F_w^{NF},L_w^{PI,\mathrm{cap}})
\]

where \(L_w^{PI,\mathrm{cap}}\) is an exact or certified deterministic lower bound.

Then use the existing acquisition and budget optimizer with the strengthened floor constraints.

Define the resulting bound as \(L_{\mathrm{cap}}\).

The intended guarantee is:

\[
L_{\mathrm{norm}}
\leq L_{\mathrm{cap}}
\leq OPT_{\mathrm{original}}.
\]

Prove this formally for each supported objective.

The proof should use the following general principle:

Every feasible original policy has a completion vector satisfying the capacity floors, and its capacity-relaxed normal-form representation can meet those deadlines without increasing irreversible paid sets.

The strengthened optimization minimizes over a necessary relaxation of the original feasible policy set.

Verify that the argument applies to the actual historical translation.

Do not assume every archived objective is supported.

## 24. Objective-specific correctness

Independently handle:

- Expected completion.
- Expected completion plus nonnegative expected expenditure.
- Worst-case completion.
- Robust completion plus expected expenditure.
- Rational affine bottleneck objectives.
- Lexicographic objectives.
- Scalar-budget frontiers.

For expected and robust objectives, make the monotonicity argument explicit.

For objectives involving negative affine offsets, do not use ordinary multiplicative approximation ratios without justification.

For unsupported or nonmonotone objectives, return an explicit unsupported disposition.

If stronger floors change an existing closure or breakpoint construction, verify the modified optimization independently.

Do not assume the old candidate completeness proof survives every new constraint automatically.

## 25. Compare complementary lower bounds

For each instance, compute where applicable:

```text
L_norm:
    Existing capacity-relaxed normal-form optimum.

L_energy:
    Objective lower bound from ordinary mandatory-work energy.

L_PIcap:
    Objective lower bound from per-world capacity scheduling.

L_max:
    Maximum of individually valid existing lower bounds.

L_combined:
    Existing exact deadline-budget optimizer with capacity floors.

L_info_capacity:
    Additional information-induced resource reasoning,
    only if mathematically justified.
```

It is important to compare the combined method against the strongest simple composition.

Otherwise, the paper may only demonstrate that adding more constraints produces a stronger bound.

Measure:

- Absolute bound improvement.
- Relative bound improvement where meaningful.
- Cases of strict improvement over every simpler bound.
- Bound computation time.
- Objective-specific behavior.
- Dependence on information structure.
- Dependence on resource tightness.
- Dependence on irreversible budget tightness.

---

# PART VIII — A1+: INFORMATION-INDUCED COMPULSORY RESOURCE REASONING

## 26. Principal differentiated research opportunity

This section is potentially the most important new scientific opportunity.

Ordinary capacity bounds only count mandatory workload within the realized world.

The existing greatest-start theorem can force a physical acquisition in a world where it is not ultimately mandatory.

This happens because a scheduler must start the acquisition before the relevant worlds become distinguishable.

Therefore, information constraints may create compulsory renewable-resource usage.

Investigate whether the existing exact acquisition characterization yields new necessary energetic or compulsory-part resource constraints.

This would connect:

- Information history.
- Deadline requirements.
- Nonanticipativity.
- Irreversible acquisition decisions.
- Physical resource capacity.

A strict bound improvement over ordinary per-world resource reasoning would be scientifically more interesting than a simple combination of known bounds.

## 27. Establish the safe theorem scope first

Begin with one of the following supported contracts:

### Contract A

Fixed exogenous observable information calendar.

### Contract B

Mandatory observation execution on dedicated noninterfering resources, such that residual contention cannot change observation dates.

### Contract C

A precisely proved information-dominating relaxed calendar that remains a necessary reference for the original physical policy.

Do not assume Contract C automatically.

The existing normalization theorem provides completion and paid-set dominance. It does not automatically imply every normalized operation-specific latest start is a valid latest start for every original finite-capacity policy.

If you use the greatest relaxed table to derive original necessary start constraints, prove the operation-level implication.

If that proof fails, retain the theorem only for Contracts A or B.

A narrower valid theorem is preferable to an unsupported general theorem.

## 28. Forced paid identities

For a feasible target deadline vector \(D\), the existing greatest table identifies:

\[
P_w^D=\{o:q_{w,o}(D)<+\infty\}.
\]

Under the supported fixed-calendar contract, every feasible original capacity-constrained policy meeting \(D\) must acquire every identity in \(P_w^D\).

These include:

- Mandatory operations.
- Forced speculative extras.
- Permanently indistinguishable obligations.
- Necessary physical predecessors.

Do not count an identity more than once.

Artifact adoption must retain the original physical identity and acquisition charge.

Prove the inclusion property for the finite-capacity subclass being considered.

## 29. Necessary start windows

For each forced identity, investigate a necessary physical start window:

\[
e_{w,o}\leq s_{w,o}\leq q_{w,o}(D).
\]

Here:

- \(e_{w,o}\) is a valid earliest physical start bound.
- \(q_{w,o}(D)\) is the information-induced latest permissible start.

Possible valid earliest bounds include:

- Original physical releases.
- Mandatory predecessor completion bounds.
- Already established physical earliest-start constraints.
- Fixed backbone completion constraints.

Every earliest bound must be justified.

If \(e_{w,o}>q_{w,o}(D)\), the deadline vector is infeasible.

If a required identity has infinite release, handle its legality exactly.

## 30. Compulsory interval resource load

Suppose a nonpreemptive identity has duration \(p_o\) and its start lies in:

\[
[e_{w,o},q_{w,o}(D)].
\]

For an interval \([a,b]\), define a candidate minimum required overlap:

\[
\omega_{w,o}([a,b])
=
\min_{s\in[e_{w,o},q_{w,o}(D)]}
|[s,s+p_o]\cap[a,b]|.
\]

Investigate and independently prove or verify the equivalent closed form:

\[
\omega_{w,o}([a,b])
=
\max\left(
0,
\min\left(
p_o,b-a,e_{w,o}+p_o-a,b-q_{w,o}(D)
\right)
\right).
\]

The expression assumes a nonempty valid start window and positive interval length.

For resource pool \(r\), any feasible schedule must satisfy:

\[
\sum_{o\in P_w^D}
a_{or}\omega_{w,o}([a,b])
\leq
\kappa_r(b-a).
\]

If the inequality fails, the original deadline target is impossible in the supported contract.

This is a necessary condition, not a general sufficient condition for resource feasibility.

## 31. Separate three levels of resource reasoning

Implement and compare:

### Ordinary mandatory resource reasoning

Only mandatory operations in each world are included.

### Information-forced acquisition reasoning

Include additional identities forced by nonanticipativity and the deadline vector.

### Information-forced temporal reasoning

Include their necessary latest starts and compulsory overlap intervals.

The scientific question is whether each additional level captures previously missed infeasibility or strengthens an objective bound.

Do not combine them into one unexplained optimization.

## 32. Mandatory analytical witness

Implement and independently verify the following witness, adapting notation to the existing schema.

- Two worlds A and B.
- A fixed observable separation time of 2.
- World A requires private operation A.
- World B requires private operation B.
- Each private operation takes two time units.
- Both are legal from time zero.
- Both use one slot of the same capacity-one pool.
- Irreversible budget permits purchasing both identities.
- Common deadline is 3.

Each private operation must start by time 1.

The worlds cannot be distinguished until time 2.

Therefore, both private operations must start by time 1 in the common history.

Since their durations are two, both necessarily occupy interval \([1,2]\).

The compulsory resource demand is two over an interval of length one.

Capacity is one.

Thus, deadline 3 is infeasible even though:

- The ample-capacity normal form satisfies it.
- Each individual world's mandatory workload fits its deadline.
- Each perfect-information single-world schedule satisfies it.

At common deadline 4, dispatching the appropriate private operation at revelation time 2 can be feasible.

Verify all details independently.

This witness is important because it demonstrates that information-induced compulsory workload can reveal a genuine interaction missed by separate ordinary relaxations.

If the actual model requires a physical observation operation, place it on a dedicated resource and account for its mandatory charge.

## 33. Interval generation and algorithmic complexity

Investigate a mathematically justified finite set of relevant intervals.

Candidate endpoints may include:

- Earliest starts.
- Earliest completions.
- Latest starts.
- Latest completions.
- Observation split dates.
- Fixed resource reservation boundaries.

Do not claim a complete finite interval characterization without proof.

A subset of tested intervals still provides valid necessary constraints.

Distinguish:

- Complete separation over all relevant intervals.
- Restricted interval enumeration.
- A heuristic subset of candidate intervals.

Measure the computational cost of each.

Investigate efficient prefix aggregation or event sweeps if they follow naturally from the existing implementation.

Do not spend substantial effort on generic micro-optimization before demonstrating that the new bound is scientifically useful.

## 34. Convert deadline infeasibility into objective lower bounds

For a common or affine scalar deadline family:

\[
D_w(t)=a_w+b_wt,\qquad b_w>0,
\]

investigate whether the compulsory resource test is monotone as \(t\) increases.

The expected structural behavior is:

- Greatest permissible starts do not move earlier.
- Forced paid identity sets can shrink.
- Compulsory interval demands should not increase under a fixed valid earliest-bound contract.

Prove the precise result before using it for search.

If monotonicity holds, develop a safe scalar lower-bound search or breakpoint procedure.

Do not claim exact scalar optimization under finite capacity merely because every tested necessary resource inequality is satisfied.

For weighted completion-plus-expenditure objectives, do not assume that the old acquisition-removal breakpoints alone are sufficient after adding capacity-related timing constraints.

Either:

- Derive the necessary additional candidates.
- Compute an explicitly relaxed lower bound.
- Or restrict the new objective bound to the supported completion component.

## 35. Certificate of compulsory resource infeasibility

Develop an independently checkable witness containing:

```text
Original model fingerprint
Expected query fingerprint
World identity
Resource pool
Target deadline vector
Information-contract identity
Forced physical identity set
Earliest and latest starts
Processing durations
Resource demands
Interval endpoints
Each compulsory overlap
Total compulsory demand
Available interval capacity
Strict violation
Proof scope
```

The checker must independently reconstruct relevant necessary start constraints.

It must not simply trust a serialized claimed \(q\) table or claimed compulsory load.

Test:

- Missing identities.
- Duplicated identities.
- Incorrect latest starts.
- Incorrect earliest bounds.
- Incorrect resource capacities.
- Incorrect interval endpoints.
- Corrupted arithmetic.
- Wrong deadline query.
- Wrong model identity.
- Unsupported observation semantics.

A false infeasibility certificate is a serious correctness failure.

---

# PART IX — CAUSAL FINITE-CAPACITY POLICY REALIZATION

## 36. Do not implement naive per-world list scheduling

The earlier reviewer suggested delaying normal-form starts until physical capacity is available.

That proposal is not automatically valid.

The relaxed normal form may obtain information earlier than the actual constrained scheduler.

Independent scheduling of each realized world's table can silently use hidden information.

Simply rounding a planned dispatch date to a later completion event is also not automatically safe.

The resulting histories, guards, and obligations must be re-evaluated.

You must implement a genuinely causal policy.

## 37. Mandatory observation-delay counterexample

Construct the following counterexample.

- Two worlds.
- Two mandatory physical probes.
- Each probe lasts one time unit.
- Both use one capacity-one resource pool.
- Only the second probe distinguishes the worlds.
- After distinguishing the worlds, different private physical operations are required.

The ample-capacity normal form starts both probes at zero and reveals the world at time one.

Under capacity one, both probes cannot complete at time one.

A scheduler cannot select a world-specific private operation at time one using the relaxed information calendar.

Validate that:

- The naive implementation can be detected as nonanticipative-invalid.
- Executing both private alternatives can violate a tight irreversible budget.
- A valid causal realization waits for actual information or uses a separately proved safe common action.

This counterexample is mandatory.

## 38. Causal policy state

The new policy should maintain:

```text
Actual physical time
Actual observed history
Currently compatible world support
Currently running operations
Completed physical identities
Actually paid physical identities
Available renewable resources
Remaining declared mandatory obligations
Resolved and unresolved guards
Artifact availability
Adoption state
Normal-form dispatch intentions
Resource and budget reservations
Observable completion status
```

The scheduler may inspect only information observable at that decision point.

The hidden realized world may exist inside the simulator, but it must never be passed to the policy's decision function.

Use a strong software separation between:

- World simulator.
- Observation interface.
- Policy state.
- Policy decision function.
- Independent replay verifier.

## 39. Safe dispatch rule

Before physical dispatch, verify:

1. The identity is not already paid or physically executed.
2. The identity is eligible under actual observations.
3. Physical predecessors and adoption prerequisites are satisfied.
4. Required artifacts are available.
5. Relevant guards permit execution.
6. Renewable capacity is available.
7. Starting the operation preserves the declared pathwise budget contract.
8. The decision is consistent across indistinguishable histories.
9. The actual event contract permits dispatch.
10. Physical execution is authorized by the selected policy.

The existing fixed-obligation affordability condition can support admission:

\[
c_j(P\cup A\cup M_w)\leq B_j
\]

for every currently compatible world and coordinate.

This protects declared remaining mandatory expenditure.

It does not itself establish deadline feasibility or general renewable-capacity feasibility.

If an operation is not legal, do not dispatch it merely because the relaxed normal form selected it.

## 40. Normal-form guidance

Investigate several causal ways to use the relaxed normal form:

### Policy P0 — Existing protected baseline

Use the existing protected scheduler without new normal-form guidance.

### Policy P1 — Conventional causal list scheduler

Use actual readiness and a deterministic conventional priority.

### Policy P2 — Normal-form latest-start priority

Among currently safe eligible actions, prioritize by derived normal-form deadlines or slack.

### Policy P3 — Information-aware causal realization

Use current actual compatible support and previously selected normal-form intentions to determine whether an acquisition remains useful.

### Policy P4 — Bounded candidate portfolio

Evaluate a small prospectively defined set of target deadline or priority choices and retain the best independently replayed original-feasible policy.

Do not allow hidden-world-specific selection among the policies.

Policy selection must be based on information available before execution or on actual observable history.

## 41. Safe omission

The statement "delays only remove purchases" is not universally true.

Prove it under a restricted contract or do not claim it.

An identity may be omitted only if doing so is compatible with:

- Every currently possible world's obligations.
- Mandatory predecessor closure.
- Artifact dependencies.
- Adoption semantics.
- Guard eligibility.
- Observable termination.
- Previously made commitments.

A delayed operation can become unnecessary after observation.

It can also become newly required because a different acquisition route was selected.

The latter is outside simple fixed-obligation paid-set dominance unless separately justified.

The proposed implementation should begin with fixed declared obligations and stable physical identities.

## 42. Independent joint policy replay

Every claimed upper bound must come from a feasible policy over the complete supported world population.

A collection of independently feasible per-world schedules is not sufficient.

The verifier must establish:

- Joint nonanticipativity.
- Identical decisions under identical observable histories.
- Original dispatch-event semantics.
- Original capacity feasibility.
- Original pathwise budget feasibility.
- All relevant physical dependencies.
- Correct artifact identity and adoption.
- Correct irreversible charge accounting.
- All required obligations completed.
- Observable termination where required.

For every upper bound, record the policy and authoritative replay evidence.

If no original-feasible policy is established, report:

```text
UPPER_BOUND_UNRESOLVED
```

Do not fabricate a finite upper bound.

---

# PART X — RESTRICTED FINITE-CAPACITY COMPLETION THEOREM

## 43. Important warning

The reviewer proposed a Graham-type completion guarantee.

The proposed argument is not valid under arbitrary resource demands, arbitrary information-dependent eligibility, or arbitrary strict local-event dispatch.

Your assignment is to determine a precise supported theorem.

Do not publish or implement an unrestricted approximation claim.

## 44. Mandatory counterexample for arbitrary demands

Use the following deterministic example:

- One resource pool of capacity 3.
- Six independent jobs.
- Each job requires 2 resource units.
- Each job lasts one time unit.

Only one job can execute at a time.

The actual makespan is 6.

The ample-capacity makespan is 1.

Total resource-time demand is 12.

A naive full-pool chain-subtracted bound gives:

\[
1+\frac{12-2}{3}
=
\frac{13}{3}<6.
\]

The failure occurs because a ready job can be blocked even while one resource unit remains idle.

Preserve this as a regression test against unsupported generalization.

## 45. Investigate the restricted unit-slot theorem

Begin with:

- Fixed observable information calendar or proved noninterfering observation resources.
- Unit-slot demands.
- Fixed resource-pool assignments.
- Nonpreemptive residual jobs.
- A fixed feasible planned acquisition set.
- Planned starts usable as observable dispatch-release constraints.
- Predecessor-closed acquisition requirements.
- Monotone physical eligibility, or a separately proved omission rule.
- Timed or information-event dispatch.
- A deterministic work-conserving causal list scheduler.

Investigate whether, for each world:

\[
T_w^{cap}
\leq
D_w+
\sum_r\frac{W_r(P_w^D)}{\kappa_r}.
\]

Here \(W_r(P_w^D)\) is planned physical workload assigned to resource pool \(r\).

This is a candidate theorem.

You must prove it or identify why it fails.

## 46. Critical-chain proof strategy to investigate

Trace backward from the last relevant required operation.

At each operation, identify:

- Its planned observable release.
- The actual completion of the predecessor that determines readiness.
- Its actual execution start.
- Its processing duration.
- Any waiting caused by renewable contention.

Under the restricted contract, after actual eligibility and predecessor readiness, an undispatched unit-slot job in a work-conserving pool should imply that its assigned pool is full.

Investigate whether the total noncontention chain contribution can be bounded by the original target deadline.

If successful, derive a tighter candidate:

\[
T_w^{cap}
\leq
D_w+
\sum_r
\frac{
W_r(P_w^D)-W_r^{chain}(w)
}{\kappa_r}.
\]

The proof must establish:

- Waiting intervals do not overlap chain execution.
- Every charged waiting interval is attributable to a saturated resource.
- All chain operations satisfy the relevant precedence and deadline bounds.
- Information or guard waiting is accounted for separately.
- Mandatory backbone completion is included correctly.
- The objective's completion definition matches the chain endpoint.

Do not merely cite Graham and assume the result follows.

## 47. Stronger cumulative-resource extension

Only after the unit-slot theorem is established, investigate whether the reasoning can support integer resource demands.

For a blocked job requiring \(a_{or}\) units on a pool of capacity \(\kappa_r\), integer resource occupation may imply:

\[
\text{occupied capacity}\geq
\kappa_r-a_{or}+1.
\]

This suggests a weaker but potentially sound workload bound using a justified blocking-occupancy threshold.

Investigate:

- Single-resource non-unit demands.
- Multiple simultaneously required resources.
- Deterministic attribution of blocked intervals.
- Chain-resource-time subtraction.
- Worst-case loss when large jobs fragment capacity.

This extension is conditional.

Do not claim it without proof.

If established, it may significantly improve the relevance of the finite-capacity theory to standard project scheduling benchmarks.

## 48. Objective-specific approximation consequences

For a one-pool unit-slot expected-completion setting, investigate a consequence of the form:

\[
J_{\mathrm{list}}
\leq
2OPT+
\frac{\mathbb E[W_{\mathrm{extra}}]}{\kappa}.
\]

However, establish all prerequisites:

- Correct relaxed objective.
- Nonnegative objective components.
- Correct relationship between mandatory workload and the original optimum.
- No unsupported increase in irreversible expenditure.
- Appropriate expected versus worst-case treatment.
- Correct normalization of costs and physical durations.

Do not call this an ordinary 2-approximation if it contains an unbounded extra-work term.

Call it an additive guarantee or a conditional approximation bound unless the additional term is itself appropriately bounded.

For robust completion, derive the corresponding worst-case statement separately.

Do not transfer a completion guarantee to arbitrary affine, lexicographic, negative, or expenditure-weighted objectives without a new argument.

## 49. Theorem status and stopping rule

Classify every attempted result as:

```text
PROVED
PROVED_RESTRICTED_SCOPE
COUNTEREXAMPLE_FOUND
CONJECTURE_SUPPORTED_BY_TESTS
OPEN
UNSUPPORTED
```

If the proposed approximation theorem fails, preserve the counterexample.

Continue with sound certified lower and upper bounds.

Do not modify the theorem assumptions repeatedly until it becomes empirically true without explaining the scientific scope.

A useful negative boundary result may be valuable to the paper.

---

# PART XI — CERTIFIED ORIGINAL OPTIMALITY INTERVALS

## 50. Central optimization guarantee

Combine:

\[
L_{\mathrm{norm}}
\leq
L_{\mathrm{cap}}
\leq
OPT_{\mathrm{original}}
\leq
U_{\mathrm{verified}}.
\]

Only include terms with independently justified meaning.

The strongest lower bound may include:

- Existing normal-form optimization.
- Mandatory resource-energy bounds.
- Exact or certified perfect-information capacity bounds.
- Information-induced compulsory capacity constraints.

The upper bound must come from an original-feasible causal policy.

## 51. Gap metrics

For positive lower bounds:

\[
g_{\mathrm{rel}}=
\frac{U-L}{L}.
\]

Also report:

\[
g_{\mathrm{abs}}=U-L.
\]

For zero or negative objectives:

- Use absolute gaps.
- Or use a separately justified normalization.
- Do not report misleading multiplicative percentages.

Record:

- Old certified gap.
- New certified gap.
- Absolute gap reduction.
- Relative gap reduction.
- Lower-bound improvement.
- Upper-bound improvement.
- Bound-computation overhead.
- End-to-end verified computation time.

## 52. Exactness status

Distinguish:

```text
PREVIOUSLY_CERTIFIED_OPTIMUM
NEW_CERTIFICATE_OF_PREVIOUSLY_KNOWN_OPTIMUM
NEWLY_RESOLVED_ORIGINAL_OPTIMUM
CERTIFIED_NONZERO_GAP
VALID_LOWER_BOUND_ONLY
FEASIBLE_UPPER_BOUND_ONLY
INFEASIBLE_PROVEN
UNRESOLVED
UNSUPPORTED
```

A newly generated certificate of an already-known optimum is not the same as discovering a previously unknown optimum.

Check actual archive provenance for the 60 larger cases.

Do not assume their exact optima were never known simply because the existing normal-form method failed to certify them.

---

# PART XII — A2: OPTIONAL INFORMATIVE PROBES AND COMPLEXITY

## 53. Scientific objective

The existing exact model permits supported mandatory physical information and noninformative discretionary operations.

A major reviewer objection is that actual speculative work can reveal information.

Investigate the computational boundary introduced when optional informative probes are permitted.

The target result is:

**Prescribed-deadline feasibility becomes strongly NP-hard under optional informative probes, even when the corresponding mandatory-information problem is polynomial and the physical scheduling structure is highly restricted.**

Treat this as a theorem to prove, not a result already established.

## 54. Minimum Test Cover reduction

Start from the decision version of Minimum Test Cover:

Given a finite item set, binary tests, and integer \(k\), determine whether at most \(k\) tests distinguish every pair of items.

Construct:

- One scheduling world per item.
- One optional informative operation per test.
- Each probe lasts one time unit.
- Each probe costs one unit.
- Its binary observation reveals test membership.
- One private required operation per world.
- Each private operation lasts one time unit.
- Each private operation costs \(k+1\).
- Common deadline 2.
- Shared budget \(2k+1\).
- Ample renewable capacity.
- No precedence constraints.
- Nonnegative start times.
- No other informative operations.
- Observation before dispatch at equal time.

Show both directions.

### Forward direction

A test cover of size at most \(k\) yields a feasible physical scheduling policy.

Execute selected probes at time zero.

At time one, identify the world and execute its private mandatory operation.

### Reverse direction

Every world must pay its own private operation.

There is insufficient remaining budget to execute an additional private operation.

Therefore, each world must be distinguishable from all other worlds by time one.

Information available by time one comes from probes started at zero.

Those probe selections must constitute a test cover of size at most \(k\).

Verify all assumptions.

In particular:

- Private operation legality must not reveal the hidden world before execution.
- Private operations must not introduce unintended information.
- Starting a private operation must not automatically reveal which world is realized.
- Positive durations and time-zero availability must prevent later adaptive testing from bypassing the construction.
- Every world must fulfill its obligations.
- All pathwise charges must be accounted for.

## 55. Investigate a stronger all-unit-charge theorem

The previous construction uses private operation cost \(k+1\).

Investigate a stronger reduction in which every physical operation has unit duration and unit irreversible charge.

Replace each private operation with a world-specific bundle of \(k+1\) independent mandatory unit-charge, unit-duration operations.

Use:

- Common deadline 2.
- Ample renewable capacity.
- Shared cap \(2k+1\).
- Unit-duration, unit-charge informative probes.
- No precedence constraints.

Each world's private bundle must start by time one.

A history block containing two indistinguishable worlds would require purchasing both distinct bundles to satisfy both worlds.

That costs \(2k+2\), exceeding the cap even before probe purchases.

Therefore, the same test-cover equivalence may hold with all physical durations and charges equal to one.

Prove this carefully.

Ensure the construction has polynomial size.

Handle trivial test-cover cases and cap \(k\) by the number of available tests if necessary.

This stronger result would provide a sharper computational boundary than the original proposed reduction.

Do not claim general strong NP-completeness unless membership in NP is established for the specified problem.

It may be possible to establish NP-completeness for the restricted two-stage family even if the more general adaptive continuous-time problem requires a different complexity analysis.

Distinguish them.

## 56. Task-relevant information: exact two-stage characterization

A scheduler does not necessarily need to identify every individual world.

It only needs enough information to select physically affordable common commitments.

Investigate the following two-stage model:

- Select informative tests before observing outcomes.
- Execute all selected tests in the first stage.
- Observe their joint outcome.
- Execute a second-stage set of required physical identities.
- All second-stage identities must fit the residual budget.
- The execution contract permits common physical obligations to be shared within an information block.

For a selected test set \(S\), let \(\mathcal P(S)\) be the induced information partition.

For each terminal block \(C\in\mathcal P(S)\), define:

\[
U_C=\bigcup_{w\in C}M_w.
\]

Investigate the exact feasibility condition:

\[
c_j(S)+c_j(U_C)\leq B_j
\]

for every information block \(C\) and budget coordinate, under the appropriate ample-capacity two-stage contract.

If the assumptions make this necessary and sufficient, prove the result.

This connects optional information directly to the existing least-acquisition theorem.

## 57. Obligation-conflict structure

For a fixed residual obligation budget, investigate minimally unaffordable world subsets.

A subset \(C\) is a conflict set if:

\[
c_j\left(\bigcup_{w\in C}M_w\right)>B_j^{res}
\]

for some coordinate.

A selected binary probe separates a conflict set if its outcomes are not constant across all worlds in the set.

Investigate whether feasible information selection is equivalent to ensuring that no minimally conflicting subset remains inside a single information block.

Do not assume conflicts are only pairwise.

Construct this mandatory witness:

- Three worlds.
- Each requires one distinct unit-charge identity.
- Residual budget is two.

Every pair is jointly affordable.

The union of all three worlds is unaffordable.

Thus, pairwise conflict reasoning misses the three-world conflict.

Investigate an appropriate hypergraph or conflict-set characterization.

If probe expenditure and residual budget share the same coordinate, account for the dependence of residual capacity on the selected tests.

Do not incorrectly claim an ordinary fixed set-cover equivalence when conflict sets change with the selection cost.

A separate probe-count coordinate may yield a cleaner restricted characterization.

## 58. Novelty requirements for A2

Minimum Test Cover and information-selection hardness are established research areas.

Do not claim to discover the general hardness of selecting informative tests.

The potential differentiated contribution is the precise transition within the PARSEC-VL acquisition scheduling contract:

- Mandatory informative backbone: polynomial prescribed-deadline feasibility.
- Optional informative physical probes: strong hardness even under very simple scheduling assumptions.
- Task-relevant information: affordability of indistinguishable obligation unions.

Investigate closest prior art involving:

- Minimum Test Cover.
- Minimum Test Collection.
- Optimal decision trees.
- Time-critical testing and search.
- Costly information acquisition.
- Diagnostic test selection.
- Contingent planning with sensing.
- Decision-dependent information.

Read relevant complete papers and theorem statements where accessible.

Report exact overlap.

If a prior theorem directly implies the proposed result, narrow the claim accordingly.

---

# PART XIII — A3: SYMBOLIC CONTINUOUS-TIME FALSIFICATION

## 59. Motivation

Previous validation extensively used:

- Rational or integer physical grids.
- CP-SAT comparisons.
- Explicit event enumeration.
- Independently generated test cases.

These are valuable but do not establish arbitrary continuous-time correctness.

Investigate bounded symbolic verification using exact real arithmetic.

If Z3 or another suitable solver is already available, use it.

If installation is required, follow existing environment authorization constraints.

Do not falsely claim symbolic verification was completed if the dependency is unavailable.

Prepare the exact runnable symbolic study even if execution is blocked by a missing dependency.

## 60. Symbolic verification targets

For small fixed structures, encode real-valued:

- Positive processing durations.
- Releases.
- Separation dates.
- Deadlines.
- Physical start values.
- Execution indicators.

Search for counterexamples to:

### S1 — Deadline sufficiency

Claimed physical floors are satisfied but the canonical greatest table is illegal.

### S2 — Deadline necessity

A physically feasible table meets a deadline that violates the claimed floor.

### S3 — Greatestness

A feasible policy meeting the same deadlines contains an operation start strictly later than the canonical greatest start.

### S4 — Least paid identities

A feasible policy omits an identity that the canonical greatest table requires.

### S5 — Minimum sufficient budget

A feasible policy fits a shared budget smaller than the derived coordinatewise minimum.

### S6 — Information-induced compulsory resource necessity

A physically feasible finite-capacity schedule violates the proposed necessary compulsory resource inequality.

### S7 — Optional-information gadget correctness

A small symbolic or exact scheduling construction disagrees with the test-cover reference.

## 61. Encoding independence

Do not build the independent symbolic verifier by directly reusing the optimizer's recurrence as the definition of physical feasibility.

Represent physical constraints independently.

For nonexecution, use explicit Boolean execution indicators rather than arbitrary large numerical constants.

Correctly encode:

- Strict separation inequalities.
- Observation-before-dispatch at equality.
- Permanent indistinguishability.
- Predecessor closure.
- Infinite nonexecution.
- Empty mandatory sets.
- Hidden releases where supported.
- Positive durations.
- Resource capacity.
- Actual legal starts.

Distinguish:

```text
UNSAT:
    No counterexample in the encoded bounded domain.

SAT:
    Candidate counterexample requiring physical replay.

UNKNOWN:
    No established result.

TIMEOUT:
    Unresolved.

ENCODING_ERROR:
    Independent diagnosis required.
```

All SAT witnesses must be independently replayed.

Do not describe bounded symbolic checks as a complete proof for arbitrary-size instances.

## 62. Bounded structure population

Prioritize:

- Two and three worlds.
- One to three residual operations.
- Several nonisomorphic precedence DAGs.
- Balanced and progressive information partitions.
- Permanent indistinguishability.
- Empty and overlapping obligations.
- Simultaneous observation dates.
- Hidden release boundary cases.
- Unit-slot capacity conflicts.

Attempt systematic coverage of small structures.

Record the exact number of distinct structures, not merely the number of solver invocations.

If full enumeration becomes expensive, freeze a justified bounded subset and report omitted structures.

---

# PART XIV — A4: FORMAL PRIOR-ART DIFFERENTIATION

## 63. This task is publication-critical

The new research must not merely improve performance.

It must improve the differentiated scientific contribution.

Perform theorem-level comparison against the closest planning and scheduling literature.

Do not rely exclusively on titles, abstracts, or secondary summaries.

For each primary paper, document the mathematical model, assumptions, principal theorem, and exact overlap.

## 64. Required literature directions

Prioritize:

### Conditional temporal networks

- Conditional simple temporal networks.
- Conditional temporal networks with decisions.
- Conditional temporal networks with uncertainty.
- Dynamic consistency.
- Dynamic controllability.
- Instantaneous reaction.
- Conditional execution and temporal decisions.

Relevant researchers include Hunsberger, Posenato, Combi, Cairo, and Zavatteri.

### Contingent scheduling

Jussi Rintanen:

*Scheduling with Contingent Resources and Tasks*, ICAPS 2013.

### Minimum-cut project scheduling

Möhring, Schulz, Stork, and Uetz:

*Solving Project Scheduling Problems by Minimum Cut Computations.*

DOI: `10.1287/mnsc.49.3.330.12737`

### Resource-constrained scheduling

Investigate:

- Graham list scheduling.
- Cumulative resource constraints.
- Energetic reasoning.
- Compulsory-part propagation.
- Resource-constrained project scheduling lower bounds.
- Resource-constrained scheduling approximation algorithms.
- Stochastic project scheduling.
- Nonanticipative resource-constrained project scheduling.

### Information acquisition

Investigate test-cover hardness, costly information acquisition, conditional observation selection, decision-dependent information, and task-relevant diagnostic distinctions.

## 65. Formal temporal-network mapping

Investigate whether the existing budget-free scheduling problem can be faithfully represented as a restricted conditional temporal network with decisions.

Map:

- Physical starts and completions.
- Mandatory observations.
- Conditional task requirements.
- Optional execution.
- Physical durations.
- Information availability.
- Nonanticipativity.
- Same-time reaction.
- Permanent indistinguishability.

Pay special attention to survival information.

Do not claim equivalence merely because both models contain temporal variables.

A valid encoding must establish preservation of relevant policy feasibility in both directions, or explicitly state that it is only one-directional.

If the full physical model is not equivalent, identify the restricted subclass for which the mapping works.

## 66. Information-capacity novelty audit

Investigate specifically whether prior work already establishes the same combination of:

1. Nonanticipative information-induced compulsory acquisitions.
2. Exact latest starts from contingent deadlines.
3. Irreversible paid-set minimality.
4. Compulsory renewable-resource intervals derived from information constraints.
5. Simultaneous budget protection.
6. Capacity-aware certified optimality gaps.

Ordinary energetic reasoning is established prior art.

The potential novelty is the derivation of resource obligations from the exact nonanticipative acquisition characterization.

If existing contingent scheduling methods already derive equivalent constraints, identify that equivalence.

Do not overstate originality.

## 67. Literature method-card format

For every central source, provide:

```text
Publication
Authors
Year
Venue
DOI or verified URL
Full-text access status
Relevant theorem and page
Mathematical model
Information semantics
Physical acquisition semantics
Renewable resource semantics
Irreversible resource semantics
Objective
Complexity
Main result
Direct overlap
Material differences
Potential implication for our theorem
Unresolved questions
```

Classify every proposed new contribution as:

```text
ESTABLISHED_PRIOR_ART
DIRECT_EQUIVALENCE
KNOWN_SPECIALIZATION
PLAUSIBLY_DIFFERENTIATED
SUBSTANTIALLY_DIFFERENTIATED
LITERATURE_UNRESOLVED
```

Do not claim definitive global novelty from a bounded literature investigation.

---

# PART XV — BENCHMARK DESIGN AND VALIDATION

## 68. General benchmark principle

The user explicitly requires sufficiently diverse examples and benchmarks before any new scientific claim is made.

Therefore, validate on:

1. Analytical witnesses.
2. Independent small exact references.
3. Fresh development workloads.
4. Fresh frozen confirmatory workloads.
5. All 348 archived scheduling instances.
6. Resource-capacity stress workloads.
7. Optional-information complexity workloads.
8. External scheduling graph structures, where available.
9. Existing trace-grounded physical workflows.
10. Adversarial invalid and unsupported controls.

Do not validate only on the simplest cases.

Do not describe repeated seeds or identical model definitions as distinct structural instances.

## 69. Population A — Analytical witnesses

Create at least 25–40 genuinely distinct analytical witnesses, subject to reasonable computational feasibility.

Cover:

- Ample-capacity recovery.
- Capacity-one serialization.
- Capacity greater than one.
- Non-unit demands.
- Simultaneous multi-resource demands.
- Information-forced speculative workload.
- Ordinary mandatory workload dominance.
- Observation-delay nonanticipativity failure.
- Strict local-event delay.
- Guard-safe omission.
- Permanent indistinguishability.
- Empty mandatory sets.
- Shared predecessor workload.
- Artifact adoption.
- Tight global budgets.
- Tight actor budgets.
- Multiple binding budget coordinates.
- Conflicting resource and budget requirements.
- Deadline equality.
- Release equality.
- Unsupported hidden information.
- Optional informative probes.
- Pairwise and higher-order obligation conflicts.
- Known feasible and infeasible test-cover gadgets.
- Genuine approximation counterexamples.

Every analytical witness should have an independently derived expected outcome.

## 70. Population B — Tiny exact finite-capacity references

Create approximately 100–200 distinct small models for independent exact comparison.

Use manageable sizes such as:

- Two to four worlds.
- Two to seven operations.
- One to three renewable resource pools.
- Diverse budget tightness.
- Fixed and physically generated observation calendars.
- Unit and non-unit resource demands.
- Sparse and overlapping obligations.

Use appropriate independent reference methods:

- Exhaustive legal schedule enumeration.
- Exact dynamic event-policy search.
- Direct physical CP-SAT when the contract is faithfully representable.
- Independent symbolic reference for selected small structures.

Where possible, solve exact original optima rather than only normalized optima.

Check:

\[
L_{\mathrm{norm}}\leq
L_{\mathrm{cap}}\leq OPT\leq U.
\]

Every violation must be investigated.

Do not count time-limit cases as exact matches.

## 71. Population C — Fresh capacity-information development set

Create a separate development population of approximately 40–60 diverse base instances.

Use it to select:

- List scheduling priorities.
- Deadline-target portfolios.
- Interval-generation strategy.
- Capacity-bound computation limits.
- Optional resource-bound strengthening.
- Symbolic verification organization.

Allow genuine trial and error here.

Record unsuccessful attempts.

Once selected, freeze the confirmatory method and parameter settings.

## 72. Population D — Fresh frozen capacity-information study

Create approximately 160–240 fresh base instances if computationally tractable.

Use a prospectively specified design covering at least these families:

1. Independent operation workloads.
2. Long precedence chains.
3. Fork-join graphs.
4. Shared physical prefixes.
5. Deep progressive information.
6. Wide simultaneous information splits.
7. Permanent terminal information blocks.
8. Dense overlapping mandatory requirements.
9. Sparse mutually incompatible requirements.
10. Tight renewable bottlenecks.
11. Multiple interacting resource pools.
12. Information-forced compulsory overlap.

Vary relevant factors:

```text
World count:
    2, 4, 8, 16 where appropriate

Operation count:
    6, 10, 16, 24 and larger selected cases

Capacity:
    1, 2, 4 and ample

Resource demands:
    Unit-slot and non-unit

Information timing:
    Early, intermediate, late

Obligation overlap:
    Low, medium, high

Budget tightness:
    Loose, moderately binding, strongly binding

Observation execution:
    Fixed calendar, dedicated resources,
    shared resources as a boundary population

Dispatch contract:
    Timed, information-event, original local-event
```

A balanced fractional-factorial design is acceptable.

Do not create a huge full Cartesian product solely to increase sample count.

Ensure meaningful numbers of cases actually exhibit:

- Information-forced extra acquisitions.
- Binding resource capacity.
- Binding irreversible budgets.
- Nontrivial resource-information interaction.

A large population in which almost every instance is trivial is not scientifically useful.

## 73. Population E — All archived instances

Evaluate all 348 archived instances:

```text
240 primary
60 larger
48 structural generalization
```

For every instance, preserve:

- Original ID.
- Original input fingerprint.
- Original objective.
- Original execution semantics.
- Original capacities.
- Original global and actor budgets.
- Existing normalized optimum.
- Existing known original optimum, if available.
- Existing certificate status.

Compute new bounds and upper-bound policies where supported.

Do not silently translate an unsupported original instance into an easier problem and report the result as original.

Produce a complete per-instance disposition even if some cases remain unresolved.

Particular attention must be given to the 60 larger instances.

The current zero-certificate coverage in that cohort is one of the strongest practical weaknesses of the existing paper.

## 74. Population F — Optional-information complexity experiments

Create at least approximately 60–100 distinct test-cover scheduling constructions.

Include:

- Solvable and unsolvable test-cover instances.
- Exact-budget feasibility.
- Redundant probes.
- Repeated probe outcomes.
- Nonseparable item pairs.
- Sparse and dense test collections.
- Small and larger \(k\).
- Duplicate mandatory obligations.
- Pairwise obligation conflicts.
- Higher-order obligation conflicts.
- All-unit-charge construction.
- Original non-unit private-cost construction.

Use an independent test-cover optimizer or exhaustive subset reference.

For each construction, compare:

- Test-cover feasibility.
- Minimum number of selected probes.
- Scheduling feasibility.
- Pathwise irreversible charges.
- Required operation completion.
- Nonanticipativity.
- Selected probe count.

The reduction must agree in both directions.

Record distinct mathematical instances separately from repeated executions.

## 75. Population G — Capacity and scale stress

Conduct an initial scalability study.

Suggested ranges:

```text
Worlds:
    4, 8, 16, 32, 64

Operations:
    10, 20, 40, 80 where supported

Resource pools:
    1, 2, 4

Capacity tightness:
    Loose through severe contention
```

Use appropriate bounded reference comparisons.

Measure:

- Lower-bound computation time.
- Policy construction time.
- Original replay time.
- Independent certificate verification time.
- Total verified computation time.
- Number of forced acquisition cells.
- Number of resource intervals tested.
- Number of strict compulsory-load violations.
- Exact-certificate coverage.
- Finite certified-gap coverage.
- Peak tracked memory where practical.

Do not claim exact optimization at scales where only necessary bounds were computed.

## 76. Population H — External PSPLIB structures

The reviewer identified PSPLIB as a useful external anchor.

Investigate whether original PSPLIB instances or suitable external resource-constrained project scheduling data already exist locally.

If available and authorized, prepare an initial diverse J30 population.

Target approximately 30–60 original deterministic instances and corresponding contingent overlays.

If downloading the external benchmark requires authorization, do not bypass that requirement.

Instead:

- Complete the parser and validation design.
- Record the intended source and revision.
- Report download size.
- Prepare the reproducible acquisition command.
- Clearly mark external execution pending.
- Continue the other benchmark populations.

Do not fabricate external benchmark evidence.

## 77. Preserve PSPLIB semantics

For original deterministic instances preserve:

- Activity durations.
- Original precedence.
- Multiple renewable resources.
- All original resource demands.
- Original resource capacities.
- Dummy source and sink semantics.
- Published reference values and their proof status.

Only compare against published original optima if the original instance is preserved.

If the model is modified to unit-slot demands, label it:

```text
PSPLIB_DERIVED_UNIT_SLOT
```

If only graph topology is retained, label it:

```text
PSPLIB_DERIVED_DAG
```

If hypothetical information and conditional obligations are introduced, label it:

```text
PSPLIB_DERIVED_CONTINGENT_OVERLAY
```

Do not call these transformed instances original PSPLIB scheduling problems.

For contingent overlays, report:

- What information is externally sourced.
- What is synthetically constructed.
- How worlds are generated.
- How mandatory probes are chosen.
- How probabilities and irreversible charges are assigned.
- How the original resource constraints are preserved or changed.

Freeze the overlay generator before evaluating its held-out outcomes.

## 78. Population I — Existing trace-grounded workflows

Inspect the five existing trace-grounded declared workflows.

Determine whether the new finite-capacity methods can be meaningfully applied to them.

Distinguish:

- Actual observed tool identities.
- Actual backend execution intervals.
- Actual recorded statuses.
- Actual recorded dependencies.
- Constructed world alternatives.
- Constructed resource interventions.
- Constructed irreversible charges.

Reuse retained traces without external calls.

Do not claim measured physical speedup from offline rescheduling of historical durations.

---

# PART XVI — BASELINES AND FAIR COMPARISONS

## 79. Required lower-bound baselines

At minimum compare:

| Baseline | Purpose |
|---|---|
| Existing normalized exact bound | Historical comparison |
| Critical-path floor | Standard precedence bound |
| Mandatory-work energy bound | Standard renewable resource bound |
| Per-world capacity-constrained optimum or lower bound | Strong perfect-information reference |
| Maximum of independent valid bounds | Strong simple composition |
| Combined exact acquisition and capacity floors | Proposed integrated bound |
| Information-forced compulsory resource bound | Proposed interaction-aware extension |

Report whether the proposed bound improves over the strongest baseline, not only the weakest baseline.

## 80. Required upper-bound baselines

Where the original execution contract supports them:

| Baseline | Purpose |
|---|---|
| Existing protected priority policy | Historical safe baseline |
| Mandatory-first causal list scheduling | Simple safe scheduling |
| Critical-path priority | Standard precedence heuristic |
| Latest-start or minimum-slack priority | Strong deadline-aware comparator |
| Existing capacity repair method | Previous original reconstruction |
| Normal-form-guided causal realization | Proposed method |
| Bounded causal portfolio | Optional stronger method |

Use matched computational budgets.

A method allowed to search many policies should not be compared only against one cheap baseline without reporting the additional effort.

## 81. Exact-reference independence

For small instances, use at least one reference that does not call the proposed optimization recurrence.

Acceptable approaches may include:

- Exhaustive physical policy search.
- Direct physical CP-SAT.
- Independent backward event enumeration.
- Independent discrete-time model where time discretization is exact for the tested family.
- Symbolic satisfiability checking.

Report exactness scope.

An integer-grid optimum is not automatically the continuous-time optimum.

Do not describe agreement between two implementations of the same recurrence as completely independent physical validation.

---

# PART XVII — EXPERIMENTAL ANALYSIS

## 82. Primary metrics

Compute:

- Number of valid original lower bounds.
- Number of independently verified feasible upper bounds.
- Number of known-optimum violations.
- Number of nonanticipativity violations.
- Number of capacity violations.
- Number of budget violations.
- Number of false infeasibility certificates.
- Newly certified original optima.
- Newly solved previously unknown original optima.
- Old and new certified-gap distributions.
- Strict bound improvement frequency.
- Strict improvement over the strongest simple bound.
- Upper-bound quality versus conventional policies.
- Bound tightness by workload family.
- Planning and verification overhead.
- Information-induced compulsory-load detection.
- Exact optional-information reduction agreement.

## 83. Report distributions rather than selected successful cases

For each relevant population report:

- Number attempted.
- Number supported.
- Number completed.
- Number unresolved.
- Number unsupported.
- Mean.
- Median.
- Standard deviation where appropriate.
- Interquartile range.
- Upper quantiles.
- Maximum observed gap.
- Paired improvement statistics.
- Wins, ties, and losses.
- Per-family results.

Do not report only the average improvement of successful cases.

For incomplete populations, show missingness and comparator-limit statuses.

For paired comparisons, use the same instance IDs and objective definitions.

Use uncertainty intervals and appropriate paired tests for performance claims.

## 84. Capacity-information interaction ablation

For the fresh benchmark, explicitly compare:

```text
A: Ample capacity + existing information contract

B: Finite capacity + perfect information

C: Finite capacity + progressive information

D: Finite capacity + progressive information
   + binding irreversible budget

E: Same as D, with information-induced
   compulsory resource reasoning
```

The exact comparison structure may need adaptation to ensure objective and feasibility semantics match.

The purpose is to distinguish:

- Pure capacity difficulty.
- Pure information difficulty.
- Pure budget difficulty.
- Interaction between information and capacity.
- Interaction between all three.

Do not attribute all improvement to the new information-capacity method if ordinary deterministic resource bounds explain it.

## 85. Required strong scientific witness

At least one validated nontrivial class should demonstrate:

\[
L_{\mathrm{info\_capacity}}
>
\max(
L_{\mathrm{norm}},
L_{\mathrm{ordinary\_capacity}}
).
\]

If the proposed information-induced resource bound never improves over existing and ordinary capacity bounds outside isolated hand-designed examples, report that as a negative empirical result.

Investigate whether a different structural workload or stronger proof is justified.

Do not select a favorable confirmatory population after observing results.

## 86. Historical coverage targets

The following are research targets, not required favorable outcomes:

- At least five additional original optimum certificates.
- At least one genuinely newly resolved original optimum, if previously unknown instances exist.
- Meaningful certified-gap reduction on the 60 larger cases.
- A useful finite-gap coverage rate.
- Improvement over strong simple lower-bound combinations.
- No known-optimum violations.

A median certified gap of approximately 10% or less on larger cases would be useful, but it is not sufficient alone.

Interpret the result relative to:

- Strong conventional baselines.
- Coverage.
- Worst-case gaps.
- Computation cost.
- Exact known references.
- Whether the methodology provides a differentiated advantage.

Do not force numerical success.

---

# PART XVIII — ADDITIONAL MATHEMATICAL OPPORTUNITIES

## 87. Structural exactness conditions

Investigate whether the new capacity machinery reveals a recognizable exactness class.

Possible directions:

- Dedicated observation resources.
- Fixed information calendars.
- Noninterfering residual resource pools.
- Resource-separated mandatory branches.
- Forced acquisitions with nonoverlapping compulsory intervals.
- Resource profiles in which the greatest table is guaranteed feasible.
- Restricted capacity and information-tree interactions.

Do not present successful replay of one schedule as a new structural theorem.

A useful theorem should provide a recognizable sufficient condition or a necessary-and-sufficient characterization.

The strongest version would explain why some original instances can be certified directly while others require capacity repair or remain unresolved.

## 88. Information-forced resource cuts

Investigate whether information-induced compulsory resource constraints can yield:

- New valid inequalities.
- Stronger scalar deadline lower bounds.
- An explanation of finite-capacity infeasibility.
- A compact witness of unavoidable information-resource conflict.
- A meaningful hierarchy of lower bounds.

If such a result can be proved within this phase, prioritize it.

This may be more differentiated than the ordinary list-scheduling approximation result.

## 89. Task-relevant sensing extensions

Investigate restricted tractable cases of the optional-information model only if the main reduction and two-stage characterization are completed.

Possible examples:

- Laminar mandatory obligation unions.
- Tests that only split nodes of a fixed information hierarchy.
- Single resource-coordinate obligation conflicts.
- Uniform probe costs with fixed test count.
- Bounded numbers of conflict sets.

Do not start a general adaptive sensing solver.

A precise restricted tractability result could be valuable, but it is a stretch objective.

Document counterexamples and failed conjectures.

---

# PART XIX — PROBABILITY ROBUSTNESS

## 90. Initial probability sensitivity

If the principal mathematical and implementation tasks are completed, perform an initial probability-sensitivity study.

Let \(p\) be the nominal distribution and \(p'\) a perturbed distribution.

Evaluate:

\[
R(p,p')=
J_{p'}(\pi_p)-J_{p'}(\pi_{p'}).
\]

Use the same physical support and constraints.

Investigate:

- Mild probability perturbations.
- Moderate perturbations.
- Severe perturbations.
- Reversed probability rankings.
- Uniform versus concentrated distributions.

For robust completion and pathwise budget feasibility, verify the expected invariance to probability changes within fixed support where applicable.

Expected expenditure terms can still depend on probabilities.

Changing support is a separate intervention.

Do not claim protection for worlds absent from the declared support.

This is secondary to the capacity-information theorem and optional-information complexity boundary.

---

# PART XX — IMPLEMENTATION ORGANIZATION

## 91. Keep the codebase coherent

Do not create another large unrelated research framework.

Integrate into the existing research module and CLI organization.

Possible components include:

```text
capacity_bounds
causal_realization
information_energy
capacity_certificates
optional_information
symbolic_falsification
capacity_benchmarks
```

These are conceptual names.

Inspect the repository and reuse existing modules where appropriate.

Prefer a small number of coherent modules with explicit contracts.

Avoid duplicated:

- Physical model definitions.
- Budget ledgers.
- Resource simulators.
- Observation processing.
- Historical instance parsers.
- Exact rational utilities.
- Certificate identity logic.
- Benchmark infrastructure.

The core mathematical solver should remain reusable independently of the experiments.

## 92. Expected CLI

Provide a coherent research command group.

For example:

```bash
.venv/bin/python scripts/parsec.py research capacity --help
```

Expose actual implemented commands for:

```text
smoke
theorems
analytical
development
freeze
heldout
historical
lower-bounds
realization
information-energy
optional-information
symbolic
scaling
external-preflight
report
audit
verify
```

The final exact command names may follow the existing repository conventions.

Provide one convenient versioned shell launcher, for example:

```bash
bash scripts/run_icaps_capacity_phase1.sh smoke --out "$OUT"

bash scripts/run_icaps_capacity_phase1.sh development --out "$OUT"

bash scripts/run_icaps_capacity_phase1.sh full --out "$OUT"

bash scripts/run_icaps_capacity_phase1.sh verify --out "$OUT"
```

These are proposed interfaces.

The final report must contain the real commands that you actually implemented and executed.

## 93. Resume and identity protection

Every completed experiment record should bind:

- Source identity.
- Instance identity.
- Query identity.
- Policy configuration.
- Manifest identity.
- Comparator configuration.
- Seed.
- Computational limits.
- Result status.

Resume only compatible runs.

If the source or frozen method changes materially, create a new run directory.

Never silently mix records from incompatible revisions.

Preserve earlier failures and correction history.

---

# PART XXI — REQUIRED TRIAL-AND-ERROR RESEARCH PROCESS

## 94. Do not stop at the first implementation

The first candidate may fail.

You are expected to investigate failures and improve the method.

For each major task:

1. Write the mathematical contract.
2. Formulate the candidate theorem or algorithm.
3. Construct adversarial examples.
4. Implement the smallest meaningful version.
5. Compare against independent exact references.
6. Diagnose discrepancies.
7. Correct the theory or implementation.
8. Repeat on the development population.
9. Freeze the justified final method.
10. Run the confirmatory and retrospective populations.

Do not conceal failed attempts.

Do not manipulate held-out examples to obtain desirable conclusions.

## 95. Priority when a theorem fails

Use the following order:

### First

Determine whether the failure is:

- Implementation error.
- Comparator error.
- Unsupported model.
- Missing assumption.
- Genuine theorem counterexample.

### Second

Try to repair the result without making its assumptions trivial.

### Third

Investigate a precise restricted theorem.

### Fourth

Preserve and report the negative boundary.

### Fifth

Continue the other independent research tasks.

Do not spend the entire phase trying to force a single failing approximation theorem.

## 96. Development log

For every significant attempt record:

```text
Attempt ID
Scientific question
Initial hypothesis
Mathematical assumptions
Algorithm or proof attempt
Code revision
Development population
Observed outcome
Counterexample
Root-cause diagnosis
Correction
Revalidated outcome
Scientific implication
Final status
```

Record genuinely unsuccessful attempts.

This document is important for the next reviewer and the remaining three research phases.

---

# PART XXII — INDEPENDENT CERTIFICATE AND CORRECTNESS AUDIT

## 97. Capacity certificate types

Implement clear independent verification for:

```text
LOWER_BOUND_VERIFIED
COMPULSORY_INTERVAL_INFEASIBILITY_VERIFIED
ORIGINAL_POLICY_FEASIBILITY_VERIFIED
ORIGINAL_OBJECTIVE_VERIFIED
CERTIFIED_GAP_VERIFIED
ORIGINAL_OPTIMALITY_VERIFIED
```

Do not upgrade a feasible incumbent to an optimality claim merely because it matches a serialized alleged lower bound.

The lower bound must itself be independently justified.

## 98. Query binding

The external verifier should bind results to the expected:

- Original model fingerprint.
- Objective type.
- Objective coefficients.
- Probability vector where relevant.
- Shared caps.
- Physical execution semantics.
- Deadline query.
- Resource capacities.
- Supported world set.

The earlier Phase 3 certificate system verifies the query contained inside the certificate.

Improve the external trust boundary so that a certificate for a different valid query cannot accidentally be accepted as the expected query.

Retain compatibility where appropriate.

## 99. Adversarial corruption tests

Test at least the following classes:

- Wrong original model.
- Wrong normalized model.
- Wrong expected objective.
- Changed affine coefficients.
- Changed probabilities.
- Changed capacities.
- Changed global caps.
- Changed actor caps.
- Missing supported world.
- Missing mandatory identity.
- Duplicated physical identity.
- Incorrect lower-bound direction.
- Unproven incumbent labeled lower bound.
- Incorrect compulsory overlap.
- Incorrect interval capacity.
- Incorrect observation date.
- Hidden-world-dependent action.
- Illegal dispatch event.
- Incorrect resource interval.
- Incorrect physical dependency.
- Incorrect artifact adoption.
- Invalid paid-set accounting.
- Incorrect objective value.
- Unsupported model marked exact.
- Incorrect optimality gap.
- Wrong certificate scope.

Rehash corrupted records where appropriate so that semantic validation is exercised rather than only checksum verification.

## 100. Zero unexplained correctness discrepancy

The principal acceptance gate is not a performance target.

It is:

```text
Zero unexplained lower-bound violations.
Zero falsely accepted infeasible original policies.
Zero falsely accepted nonanticipative violations.
Zero falsely accepted budget violations.
Zero unsupported optimality claims.
```

If any unresolved discrepancy remains, clearly mark the affected theorem or method incomplete.

Do not promote it to the paper's principal contribution.

---

# PART XXIII — PRIORITY AND EXECUTION ORDER

## 101. Mandatory priorities

Complete the following first:

### P0 — Publication-critical

1. Starting-state audit.
2. Formal capacity lower-bound proof.
3. Capacity lower-bound implementation.
4. Independent original-reference comparisons.
5. Causal upper-bound policy realization.
6. Joint original-policy replay.
7. Information-induced compulsory resource theorem investigation.
8. Mandatory information-capacity witness.
9. Optional-information hardness proof.
10. All-unit-charge reduction investigation.
11. Full retrospective evaluation of the 348 archived instances.
12. Fresh diverse confirmatory evaluation.
13. Independent correctness and certificate audit.
14. Final scientific report.

### P1 — High-value

15. Restricted finite-capacity completion theorem.
16. Stronger resource-demand extension.
17. Task-relevant information characterization.
18. Symbolic bounded verification.
19. Focused primary-source differentiation.
20. Initial scale stress.
21. External benchmark parser and preflight.
22. PSPLIB execution where available and authorized.

### P2 — Conditional supporting work

23. Stronger exactness subclass.
24. Stronger information-aware capacity cuts.
25. Probability sensitivity.
26. Additional trace-grounded workflows.
27. Further analytical complexity refinement.

Attempt all high-value work reasonably possible in this phase.

Do not intentionally defer P0 work.

However, do not sacrifice mathematical correctness to satisfy a task count.

## 102. Recommended internal milestones

Within this Phase 1 assignment, use internal milestones:

### Milestone A — Establish validity

Baseline audit, proof ledger, known counterexamples, independent small references.

### Milestone B — Build the actual method

Capacity lower bounds, information-induced constraints, causal realization, certified intervals.

### Milestone C — Falsify and repair

Tiny exact comparisons, adversarial tests, proof corrections, optional-information reduction.

### Milestone D — Freeze and evaluate

Development selection, fresh confirmatory population, all archived populations, scale and external preflight.

### Milestone E — Deliver evidence

Independent audit, figures, tables, reproduction scripts, source and evidence packaging, scientific report.

If a milestone reveals a mathematical error, correct it before promoting the affected result.

---

# PART XXIV — REQUIRED FIGURES AND TABLES

## 103. Research figures

Generate publication-quality vector PDF figures and corresponding PNG previews where useful.

Required where evidence exists:

1. Existing versus strengthened capacity lower bounds.
2. Old versus new certified optimality gaps.
3. Exact-certificate coverage by historical population.
4. Gap distribution for the 60 larger archived instances.
5. Information-induced compulsory resource witness.
6. Ordinary capacity versus information-aware capacity bound.
7. Capacity-information-budget interaction ablation.
8. Causal policy upper-bound comparison.
9. Verified computation time versus instance size.
10. Optional-information reduction validation.
11. Task-relevant higher-order obligation conflict witness.
12. Restricted approximation guarantee comparison, if proved.

Optional figures:

- External PSPLIB comparison.
- Probability sensitivity.
- Symbolic verification coverage.
- Resource demand fragmentation boundary.

Figures must be generated from raw result records.

Do not manually invent plotted values.

## 104. Required publication tables

Provide:

- Model and assumption ledger.
- Theorem register.
- Closest-prior-art comparison.
- Lower-bound comparison.
- Upper-bound policy comparison.
- Original certificate coverage.
- Larger-instance gap distribution.
- Information-capacity ablation.
- Resource-energy constraint effectiveness.
- Exact-reference validation.
- Optional-information complexity validation.
- Symbolic verification dispositions.
- Benchmark population diversity.
- Negative results.
- Computational cost.
- Scope and unsupported cases.
- Development attempts.
- Reproduction verification.

Provide CSV or JSON data together with readable Markdown and relevant LaTeX tables.

---

# PART XXV — RESEARCH DELIVERABLES

## 105. Suggested documentation structure

Create a new additive research directory, following existing repository conventions.

For example:

```text
docs/icaps2027/capacity_phase1/
    THEORY.md
    ASSUMPTION_LEDGER.md
    THEOREM_REGISTER.md
    CAPACITY_LOWER_BOUND_PROOF.md
    INFORMATION_ENERGY_PROOF.md
    CAUSAL_REALIZATION_CONTRACT.md
    FINITE_CAPACITY_APPROXIMATION.md
    OPTIONAL_INFORMATION_COMPLEXITY.md
    TASK_RELEVANT_INFORMATION.md
    SYMBOLIC_VERIFICATION.md
    LITERATURE_MATRIX.md
    DEVELOPMENT_LOG.md
    BENCHMARK_PROTOCOL.md
    CERTIFICATE_SOUNDNESS.md
    REQUIREMENTS_ACCEPTANCE.md
    RESEARCH_ANSWERS.md
    REPRODUCIBILITY.md
    PHASE2_HANDOFF.md
```

Use fewer documents if a simpler organization is preferable.

Do not omit their scientific contents.

Create the principal report:

```text
docs/ICAPS2027_CAPACITY_PHASE1_RESEARCH_REPORT.md
```

## 106. Versioned output directory

Use a fresh directory such as:

```text
outputs/parsec_vl/icaps2027-capacity/
    additional-phase1-<run-id>/
```

Retain:

```text
starting-state.json
preregistration.json
manifest.json
environment.json
theorem-register.json
raw/
checkpoints/
logs/
tables/
figures/
audits/
CLAIMS.json
NUMBERS_FREEZE.json
REQUIREMENTS_ACCEPTANCE.json
REPORT.md
VERIFICATION.md
PHASE2_HANDOFF.md
delivery/
```

The precise naming may follow established project conventions.

## 107. Claim manifest

Every scientific claim must contain:

```text
Claim ID
Exact claim
Mathematical or empirical status
Assumptions
Evidence category
Applicable population
Independent reference
Number of observations
Effect size
Uncertainty where applicable
Known counterexamples
Limitations
Relevant source files
Relevant raw result files
Publication disposition
```

Evidence categories must distinguish:

```text
THEOREM
ANALYTICAL_WITNESS
EXACT_REFERENCE
SYMBOLIC_BOUNDED_VERIFICATION
SYNTHETIC
ARCHIVED_BENCHMARK
EXTERNAL_ORIGINAL_BENCHMARK
EXTERNAL_DERIVED_BENCHMARK
TRACE_GROUNDED
REAL_PHYSICAL_EXECUTION
```

Do not label offline fixture or trace-grounded rescheduling as new real physical execution.

## 108. Delivery package

Provide:

- Source archive.
- Research evidence archive.
- Standalone benchmark suite.
- Anonymous review evidence archive.
- SHA-256 checksums.
- Environment manifest.
- Independent audit.
- Reproduction instructions.
- Advisor demonstration.

Verify the delivered archives through clean extraction.

The review package should remove unnecessary identifying metadata, credentials, and local account information.

---

# PART XXVI — RESOURCE AND SAFETY CONSTRAINTS

## 109. Preserve other users' resources

This research phase is CPU-first.

Do not interfere with other users' GPU workloads.

Existing historical assignments are:

```text
GPU 0: Do not use without explicit current authorization.
GPU 1: Do not use; previously occupied by another user's jobs.
GPU 2: Qwen allocation when separately authorized.
GPU 3: OCR, SAM3 and depth allocation when separately authorized.
```

Do not restart unrelated services.

Do not use old environment settings that assign GPUs 0 and 1.

No additional real GPU or external-router experiment is automatically authorized by this prompt.

## 110. External services and downloads

The previous Serper cap of 1,500 calls belongs to the earlier approved suite.

It is not a fresh authorization.

Do not use reverse image search, public tunnels, paid services, or large dataset downloads without the appropriate authorization.

Use locally available academic sources and existing authorized access methods.

If additional software or a benchmark download requires permission, isolate the dependency and complete other work first.

Do not allow one unavailable external component to block the entire offline study.

## 111. Computational limits

Use bounded CPU worker pools.

Avoid launching excessive subprocesses.

Monitor:

- Available CPU cores.
- Memory.
- Disk capacity.
- Remaining storage.
- Checkpoint size.

The project previously encountered a full `/home` filesystem.

Do not delete unrelated data to free space.

Use resumable experiment checkpoints and bounded logs.

If exact references exceed their preset limits, record the limits and retain valid bounds.

Do not run unlimited exact search merely to eliminate an unfavorable unresolved status.

---

# PART XXVII — REGRESSION AND REPRODUCTION

## 112. Required tests

Create meaningful targeted tests for:

- Basic capacity floor validity.
- Deterministic capacity comparator correctness.
- Exact versus incumbent lower-bound handling.
- Objective-specific lower-bound validity.
- Information-induced forced acquisitions.
- Compulsory overlap arithmetic.
- Information-induced capacity infeasibility.
- Resource-capacity boundary.
- Causal policy decisions.
- Observation-delay safety.
- Nonanticipativity.
- Guard eligibility.
- Safe omission.
- Budget reservations.
- Physical identity accounting.
- Artifact adoption.
- Original event semantics.
- Permanent indistinguishability.
- Approximation theorem supported scope.
- Approximation theorem counterexamples.
- Optional-information reduction.
- All-unit-charge reduction.
- Higher-order obligation conflicts.
- Symbolic verification infrastructure.
- Certificate query binding.
- Certificate corruption.
- Historical compatibility.

Run the relevant existing test suites.

Run the full retained suite and branch-wide verifier if feasible under the available environment.

Report exact counts, skips, warnings, failures, and unresolved dependencies.

## 113. Independent reproduction

From a clean source extraction:

- Verify source identity.
- Verify parent and spawned-worker import paths.
- Run mathematical smoke tests.
- Reproduce representative exact references.
- Reproduce the information-capacity witness.
- Reproduce the optional-information gadget.
- Verify original lower and upper bounds.
- Regenerate principal tables.
- Regenerate figures.
- Run the advisor demonstration.
- Validate archive checksums.

Do not claim clean reproduction if the extraction only verifies checksum files without executing the relevant scientific computations.

## 114. Preserve all previous scientific evidence

The previous Phase 1–3 theoretical results must remain intact.

Verify that:

- Existing exact objective records do not change.
- Existing historical bounds remain valid.
- Existing 106 original certificates remain valid.
- Existing certificate-defect regression witnesses remain rejected.
- Existing benchmark manifests remain unchanged.
- Existing archive identities remain recoverable.

If an actual previous scientific defect is discovered, report it explicitly.

Do not silently revise frozen historical numbers.

---

# PART XXVIII — SCIENTIFIC ACCEPTANCE GATES

## 115. Gate A — Mathematical validity

Pass only when the claimed new lower bounds have:

- Precise assumptions.
- Complete correctness arguments.
- Appropriate independent references.
- No unexplained counterexamples.

A restricted result can pass within its declared scope.

An unsupported generalization cannot.

## 116. Gate B — Causal policy validity

Pass only when every claimed original feasible upper bound has:

- Joint nonanticipative replay.
- Correct renewable resources.
- Correct global and actor budgets.
- Correct physical dependencies.
- Correct observed information.
- Correct original dispatch semantics.

## 117. Gate C — Information-capacity contribution

Evaluate:

- Whether the proposed bound is mathematically valid.
- Whether it captures genuinely forced speculative workload.
- Whether it improves over ordinary mandatory-work capacity bounds.
- Whether improvements occur on diverse nontrivial instances.
- Whether the computational overhead is reasonable.
- Whether the result is differentiated relative to existing literature.

A valid but empirically weak result must be classified accordingly.

## 118. Gate D — Optional-information complexity

Pass when:

- The reduction is mathematically complete.
- Both directions hold.
- Numeric encoding and construction size are correct.
- Nonanticipativity is correctly handled.
- Independent test-cover and scheduling references agree.
- Strong hardness and NP membership are separately and correctly scoped.
- Closest prior-art implications are disclosed.

## 119. Gate E — Original applicability

Evaluate:

- All 348 archived-instance dispositions.
- Original upper-bound coverage.
- Exact-certificate coverage.
- New original optima.
- Certified gap improvement.
- Larger-cohort results.
- Strong comparator results.
- Unsupported cases.

Do not classify applicability as solved merely because a lower bound exists.

## 120. Gate F — Experimental generalization

Evaluate:

- Distinct structural instances.
- Fresh frozen workloads.
- Binding-resource difficulty.
- Information diversity.
- Independent exact reference coverage.
- External benchmark applicability.
- Negative controls.
- Scale results.

## 121. Gate G — Scientific novelty

This gate must distinguish:

1. Established mathematical techniques.
2. Standard techniques applied to the existing contract.
3. Useful new methodological integration.
4. Plausibly differentiated structural theorems.
5. Strong differentiated results supported by proof and literature.

Do not claim Gate G fully passes merely because the implementation works.

Human proof and global originality review may remain pending.

## 122. Gate H — Technical and reproducibility completion

Evaluate:

- Targeted tests.
- Full regression.
- Branch-wide checks.
- Raw numerical audit.
- Certificate corruption tests.
- Clean archive reproduction.
- Complete documentation.
- Advisor demo.
- Actual runnable scripts.

---

# PART XXIX — REQUIRED DIRECT RESEARCH ANSWERS

## 123. Mathematical questions

Answer:

1. Is the proposed combined capacity lower bound valid?
2. For which objectives is it valid?
3. Does it always dominate the previous normalized bound?
4. Does it strictly dominate the strongest simple capacity combination?
5. Which original-to-normalized mapping assumptions are required?
6. Can the greatest table yield necessary original start constraints?
7. Under exactly which information contracts?
8. What fails when mandatory observations share residual resources?
9. Is the information-induced compulsory overlap formula correct?
10. Does it yield valid resource infeasibility certificates?
11. Is interval generation complete or only sufficient for finding some violations?
12. Is scalar deadline infeasibility monotone?
13. Can stronger scalar bounds be computed without losing validity?
14. Is the proposed restricted completion theorem correct?
15. Can the critical-chain expression be proved?
16. Does the theorem extend to non-unit resource demands?
17. Does it extend to simultaneous multiple resource demands?
18. What assumptions are genuinely required?
19. Which assumptions can be weakened?
20. What are the strongest discovered counterexamples?

## 124. Causal realization questions

21. Does the new scheduler avoid hidden-world information?
22. Does it use actual or relaxed observation dates?
23. How is safe dispatch established?
24. When can speculative identities be omitted?
25. Are paid sets always preserved or reduced?
26. If not, when can they grow?
27. Does original replay verify all supported worlds jointly?
28. Which original event semantics are supported?
29. Does rounding dispatch dates ever invalidate the policy?
30. Is the new scheduler guaranteed to complete or only empirically feasible?
31. Which instances remain unresolved?
32. Does normal-form guidance improve over conventional safe list scheduling?
33. What is the strongest causal upper-bound method?

## 125. Optional-information questions

34. Is the Minimum Test Cover reduction correct?
35. Is the all-unit-duration and unit-charge version correct?
36. Is strong NP-hardness established?
37. For which restricted class can NP membership be established?
38. Does the construction require precedence?
39. Does it require finite renewable capacity?
40. Does it rely on world-specific operation legality?
41. Can task-relevant information replace complete world identification?
42. Is terminal-block obligation union the correct sufficient condition?
43. Are higher-order conflicts necessary?
44. Can the problem be expressed using conflict-set separation?
45. How does shared probe expenditure affect the characterization?
46. Is any restricted optional-information subclass tractable?
47. What existing prior work overlaps these results?

## 126. Experimental questions

48. How many original instances obtained valid strengthened lower bounds?
49. How many obtained independently verified upper bounds?
50. How many new exact original certificates were found?
51. How many were certificates of already-known optima?
52. How many previously unknown optima were resolved?
53. What is the new larger-cohort gap distribution?
54. What is the improvement over previous certified intervals?
55. What is the improvement over ordinary capacity-only bounds?
56. How often does information-induced compulsory reasoning strictly improve the bound?
57. Which families exhibit the strongest interaction?
58. Which families exhibit no benefit?
59. How does resource tightness affect the method?
60. How does budget tightness affect the method?
61. How does information timing affect the method?
62. What is the computation overhead?
63. Are the strongest comparisons independent and matched?
64. How many fresh distinct structural configurations were tested?
65. How many exact-reference comparisons completed?
66. How many reached limits?
67. Were any benchmark populations unexpectedly easy?
68. Which external benchmark evidence exists?
69. What generalization remains untested?

## 127. Scientific contribution questions

70. What is the strongest new proved theorem?
71. What is the strongest new empirical finding?
72. What is the most differentiated algorithmic result?
73. What is merely established mathematics applied to our model?
74. What closest prior art was identified?
75. Did any proposed novelty claim collapse into known equivalence?
76. Has the finite-capacity applicability objection been materially addressed?
77. Has the optional informative speculation objection been materially addressed?
78. Has the mathematical rigor improved?
79. Are the new results strong enough to become principal paper contributions?
80. Which should remain supplementary?
81. Which should be omitted?
82. What remains the largest publication risk?
83. Which research direction should the next phase prioritize?
84. Which direction should the next phase avoid?
85. What is the most promising unresolved theorem?
86. What exact additional evidence would change your scientific assessment?

---

# PART XXX — FINAL PHASE 1 REPORT

## 128. Return a comprehensive research report

The report must be understandable to a researcher who has not followed the implementation process.

Required sections:

### A. Executive outcome

State:

- What was completed.
- What was mathematically proved.
- What was implemented.
- What was independently validated.
- What remains unresolved.

### B. Starting state

Repository and scientific baseline identities.

### C. Research questions and protocol

Original hypotheses, populations, and acceptance criteria.

### D. Mathematical investigations

Every major candidate theorem and its outcome.

### E. Capacity lower bounds

Proof, implementation, and experimental results.

### F. Information-induced resource constraints

The strongest differentiated theorem or negative result.

### G. Causal finite-capacity realization

Policy architecture, safety, and independent replay.

### H. Approximation theorem

Supported proof, restricted scope, or counterexamples.

### I. Optional-information complexity

Reduction, unit-charge strengthening, and independent validation.

### J. Task-relevant information

Obligation unions and conflict-set characterization.

### K. Symbolic verification

Encoded domain, structures, outcomes, and limitations.

### L. Prior-art comparison

Theorem-level differentiation.

### M. Benchmark populations

Diversity, difficulty, independence, and exact reference status.

### N. Historical applicability

All 348 instances and the larger cohort.

### O. Performance

Computation cost, bound tightness, upper-bound quality, and scale.

### P. Negative scientific results

All failed hypotheses and their explanations.

### Q. Correctness and verification

Tests, certificates, corruptions, and independent audit.

### R. Scientific contribution assessment

What is actually new, what is supporting, and what remains unresolved.

### S. Reproduction

Every runnable command and dependency.

### T. Next-phase recommendation

The strongest evidence-based direction for Additional Phase 2.

Do not return a generic handoff.

The next planner and reviewer need enough detail to determine how the research should evolve.

## 129. Required final summary table

Provide a concise summary resembling:

```text
OVERALL PHASE 1 STATUS:

CAPACITY LOWER-BOUND THEORY:
CAPACITY LOWER-BOUND IMPLEMENTATION:
INFORMATION-INDUCED RESOURCE THEOREM:
CAUSAL POLICY REALIZATION:
ORIGINAL POLICY REPLAY:
RESTRICTED APPROXIMATION THEOREM:
GENERAL RESOURCE-DEMAND EXTENSION:
OPTIONAL-INFORMATION HARDNESS:
ALL-UNIT-CHARGE HARDNESS:
TASK-RELEVANT INFORMATION CHARACTERIZATION:
SYMBOLIC VERIFICATION:
PRIOR-ART DIFFERENTIATION:

ARCHIVED INSTANCES ATTEMPTED:
VALID ORIGINAL LOWER BOUNDS:
VERIFIED ORIGINAL UPPER BOUNDS:
PREVIOUS ORIGINAL CERTIFICATES:
NEW ORIGINAL CERTIFICATES:
NEWLY RESOLVED ORIGINAL OPTIMA:
LARGER-COHORT CERTIFIED GAPS:
STRICT INFORMATION-CAPACITY BOUND IMPROVEMENTS:

FRESH DISTINCT STRUCTURAL INSTANCES:
INDEPENDENT EXACT COMPARISONS:
EXACT REFERENCE LIMITS:
KNOWN-OPTIMUM VIOLATIONS:
FALSE FEASIBILITY CERTIFICATES:
FALSE INFEASIBILITY CERTIFICATES:

EXTERNAL BENCHMARK STATUS:
REAL PHYSICAL EXECUTION STATUS:
NEGATIVE SCIENTIFIC RESULTS:
MANDATORY REQUIREMENTS:
VERIFICATION:
REPRODUCTION:

STRONGEST NEW SCIENTIFIC CONTRIBUTION:
LARGEST REMAINING SCIENTIFIC WEAKNESS:
RECOMMENDED PHASE 2 OBJECTIVE:
```

## 130. Final report on research maturity

Provide your own evidence-based assessment of whether the new phase improved:

- Mathematical correctness.
- Mathematical depth.
- Theoretical contribution.
- Differentiated originality.
- Complexity contribution.
- Algorithmic contribution.
- Practical applicability.
- Benchmark diversity.
- Independent validation.
- Long-paper contribution strength.

Explain what changed.

Do not claim publication acceptance is guaranteed.

Do not inflate maturity assessments merely because many tasks completed.

The actual evidence will be provided to another independent reviewer.

---

# PART XXXI — SCRIPTS THE USER MUST BE ABLE TO RUN

## 131. Required reproduction commands

At the end, provide exact commands for:

1. Checking the starting state.
2. Running the mathematical smoke suite.
3. Running all analytical witnesses.
4. Running the capacity lower-bound study.
5. Running the causal realization study.
6. Running the information-induced resource study.
7. Running the optional-information complexity study.
8. Running the symbolic checks.
9. Running the full historical evaluation.
10. Running fresh confirmatory benchmarks.
11. Running the scaling study.
12. Running external benchmark preflight.
13. Running external benchmark experiments when authorized.
14. Regenerating figures.
15. Regenerating publication tables.
16. Running the independent numerical audit.
17. Verifying certificates.
18. Running targeted tests.
19. Running full regression.
20. Reproducing the clean source archive.
21. Running the advisor demonstration.

Provide a short recommended demonstration sequence for the advisor.

The demonstration should illustrate:

- The original exact normal form.
- A finite-capacity failure missed by the original relaxation.
- A stronger information-induced resource constraint.
- A verified causal feasible policy.
- The certified optimality interval.
- Optional informative-probe hardness.
- A higher-order task-relevant information conflict.
- The strongest measured experimental improvement.

If a proposed result fails, the demonstration must reflect the actual validated result.

---

# PART XXXII — FINAL INSTRUCTIONS

## 132. What not to do

Do not:

- Replace the existing methodology with a generic scheduler.
- Introduce a new unrelated agent architecture.
- Start another large Monte Carlo optimization campaign.
- Claim unrestricted finite-capacity exactness.
- Claim unrestricted approximation guarantees.
- Use hidden realized-world information.
- Treat independent per-world schedules as a nonanticipative policy.
- Treat a feasible incumbent as a lower bound.
- Treat necessary energy conditions as sufficient general feasibility conditions.
- Treat a test-cover reduction as entirely novel without literature comparison.
- Count repeated identical models as independent structural examples.
- Hide failed hypotheses.
- Tune on frozen held-out outcomes.
- Mislabel constructed scenarios as real-world benchmark evidence.
- Claim production acceleration from modeled rescheduling.
- Overwrite previous evidence.
- Commit or push.
- Bypass external-service or resource authorization.
- Claim human proof approval.
- Claim definitive acceptance at ICAPS.

## 133. What success means

The minimum scientifically useful outcome is:

- Sound stronger capacity lower bounds.
- Independently verified causal upper bounds.
- Certified original-instance gaps.
- A correct optional-information complexity result.
- Diverse exact and empirical validation.
- Transparent negative results.

The target outcome is:

- A differentiated information-induced compulsory resource characterization.
- Meaningful improvement over ordinary deterministic capacity bounds.
- Better original-instance certification and smaller gaps.
- A meaningful restricted finite-capacity guarantee.
- A stronger optional-information complexity boundary, ideally with unit processing and charges.
- Task-relevant obligation-conflict characterization.
- Convincing benchmark generalization.

The stretch outcome is:

- A mathematically substantial information-capacity interaction theorem.
- A recognizable finite-capacity exactness or approximation subclass.
- Strong external relevance.
- A clearly differentiated theoretical result that materially strengthens the ICAPS long paper.

These are research targets, not guaranteed favorable outcomes.

## 134. Final assignment

This is the first of only four additional research-development phases.

Use this opportunity to investigate and implement the highest-value scientific improvements aggressively but rigorously.

Do not merely produce a minimal preliminary implementation and postpone everything important.

Attempt the main mathematical, algorithmic, experimental, and verification tasks in this phase.

Use genuine trial and error.

When a conjecture fails, find the reason, investigate a corrected formulation, and validate it against independent references.

When a proposed method succeeds, challenge it with harder examples and stronger baselines before claiming a contribution.

The central scientific objective is:

**Extend the existing observe-early, commit-late scheduling theory into a stronger characterization of the interaction between progressive information, irreversible physical acquisitions, and finite renewable capacity, while establishing the computational boundary introduced by optional informative work.**

The final report should give the planner and independent reviewer enough evidence to determine whether the next three phases should strengthen the capacity-information theory, improve an identified exactness subclass, refine the information complexity result, or stop investigating unsuccessful directions.

Complete as much scientifically meaningful work as possible.

Preserve mathematical honesty.

Deliver working code, reproducible experiments, independent validation, diverse benchmark results, explicit proofs and counterexamples, and a comprehensive research report based on what actually happened.

The goal is not another partially described engineering improvement.

The goal is to establish the strongest defensible new scientific contribution that can materially improve the quality and competitiveness of the intended ICAPS main-track long paper.