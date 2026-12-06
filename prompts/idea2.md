# **PARSEC-VL — Independent assessment of the reviewer feedback and final Phase 2 strategy**

## **1. Executive verdict**

I have read the complete reviewer report, including its mathematical proofs, proposed complexity results, historical applicability analysis, experimental recommendations, and long-paper strategy. I also reopened our independent diagnostic archive, verified its five internal checksums, inspected both experimental scripts, and recomputed the principal results.

**I agree with the reviewer's decision to proceed, but I would not implement the Phase 2 specification unchanged.**

The reviewer has made an important improvement to our proposed research direction by organizing the existing methodology around a single unifying principle:

> **Observe early, commit late.**

Instead of presenting mandatory-probe normalization, deadline closure, and robust optimization as separate contributions, the reviewer proposes a normal-form theorem that connects them.

This is a much stronger scientific narrative for an ICAPS long paper.

However, my independent analysis identifies several mathematical qualifications and one important counterexample to the reviewer's proposed event-realization theorem. These must be addressed before the coding agent implements the next phase.

My recommendation is to retain the reviewer's central research direction, correct its unsupported generalizations, and concentrate Phase 2 on establishing four integrated results.

**C1 — Observe-early, commit-late normal form**

Derive the information calendar from mandatory physical work and characterize the least irreversible acquisitions needed to meet contingent deadlines.

**C2 — Objective-dependent tractability**

Establish why worst-case objectives are polynomially solvable while expected-value and chance-constrained objectives can be strongly NP-hard under the same scheduling contract.

**C3 — Structural information-budget theory**

Determine when the value of advance information comes entirely from irreversible expenditure and binding budgets rather than physical scheduling restrictions.

**C4 — Certified original-instance applicability**

Establish sound normalized lower bounds and recover feasible original schedules that certify exactness on finite-capacity historical instances.

These contributions remain directly connected to the methodology established during Phase 1.

We should not replace the current architecture.

# **Part I — What the reviewer got right**

## **2. Assessment of the principal recommendations**

| Reviewer recommendation                                                   | My assessment                             |
| ------------------------------------------------------------------------- | ----------------------------------------- |
| Unify normalization and deadline closure into one theorem                 | Strongly agree                            |
| Make the normal form the central paper contribution                       | Strongly agree                            |
| Pair robust optimization with a hardness result                           | Agree                                     |
| Add chance-constrained complexity                                         | Agree, with a correction to the reduction |
| Establish zero physical information gap under observable releases         | Agree, with scope qualifications          |
| Formalize historical translation soundness                                | Essential                                 |
| Correct permitted-negative-observation handling                           | Essential                                 |
| Reduce unnecessary experimental expansion                                 | Agree                                     |
| Include an explicit assumption ledger                                     | Essential                                 |
| Defer compressed temporal optimization comparator                         | Agree                                     |
| Reduce trace-grounded workflow count                                      | Agree                                     |
| Claim general event realization                                           | Disagree as currently stated              |
| Claim strongly polynomial optimization for arbitrary increasing functions | Requires a narrower statement             |
| Support permanently indistinguishable worlds without further changes      | Incomplete                                |

The reviewer is correct that simply adding a robust-objective sweep and more mandatory-probe experiments would not necessarily establish long-paper depth.

The stronger contribution is the structural explanation of why these algorithms work and how they relate.&#x20;

PARSEC-VL — Phase 1 Audit and Phase 2 Long-Paper Specification.md



## **3. The reviewer's scientific restructuring is better than our original Phase 2 plan**

Our previous plan had two major research directions:

- Mandatory observation normalization.
- Polynomial robust-objective optimization.

The reviewer reorganizes these into a single theory:

**General feasible nonanticipative policy**

Flexible mandatory observations and discretionary acquisitions

**Observe early**

Normalize mandatory informative work

**Commit late**

Recover least required acquisitions using separation tails

**Optimize contingent deadline vectors**

**Worst-case**

Polynomial

**Expected value**

Hard in general

**Chance-constrained**

Hard in general

Proposed unified Phase 2 framework. Complexity classifications apply under their precise assumptions and remain subject to the new proof and implementation gates.

This provides a coherent answer to three questions:

1. What physical execution structure can an optimal policy have?
2. How can we represent that structure without enumerating every policy?
3. Which objectives make the resulting optimization tractable or hard?

Those are appropriate theoretical questions for an automated planning and scheduling conference.

# **Part II — Independent numerical verification of the reviewer findings**

## **4. Robust-objective diagnostic results**

I independently reopened and checked the raw records in our previous diagnostic archive.

The reviewer correctly identified an important weakness in the earlier sweep experiment.

Total objective comparisons

# **2,304**

Exact agreements previously recorded

# **2,304/2,304**

Average removal breakpoints

# **2.76**

Maximum removal breakpoints

# **40**

### **Actual sweep difficulty coverage**

1,176

1,128

Zero removal breakpoints — 51.0%

At least one removal breakpoint — 49.0%

The 2,304 agreements are genuine recorded results, but more than half of the comparisons only test the physical lower endpoint.

They do not substantially exercise the breakpoint-removal algorithm.

### **My conclusion**

The reviewer is justified in requesting a more demanding Phase 2 benchmark.

We must distinguish:

| Difficulty class         | Meaning                                                    |
| ------------------------ | ---------------------------------------------------------- |
| Trivial                  | No acquisition-removal breakpoint above the physical floor |
| Nontrivial               | At least one acquisition-removal breakpoint                |
| Budget-binding           | Physical floor cannot be afforded                          |
| Charge-sensitive         | Positive charge weight changes the selected optimum        |
| Multi-coordinate binding | Multiple budget coordinates constrain the decision         |

The new benchmark should exercise all five classes.

This is more important than merely increasing the number of generated graphs.

## **5. Historical applicability verification**

I independently recomputed the historical translation results from the raw JSON records.

| Measurement                            | Primary | Larger |
| -------------------------------------- | ------- | ------ |
| Translated and structurally solved     | 240/240 | 60/60  |
| Earliest realization event-legal       | 240/240 | 60/60  |
| Earliest realization guard-legal       | 240/240 | 60/60  |
| Earliest realization capacity-feasible | 71/240  | 0/60   |
| Strict budget-induced objective loss   | 8/240   | 2/60   |

These numbers confirm the reviewer's recomputation.

The most important interpretation is that **renewable capacity is the only failed check among the three recorded earliest-realization checks.**

That does not establish that capacity is the only possible theoretical obstacle. The original-to-normalized lower-bound mapping still requires proof.

### **Historical conditional scheduling population**

Primary non-singleton graphs

**71/180**

Larger non-singleton graphs

**0/45**

Singleton controls

**0/75**

Capacity-feasible recovered schedules in the exploratory normalized translation. Not yet independent original-optimality certificates.

The reviewer is correct to emphasize 71 of 180 non-singleton primary graphs, rather than only 71 of 240 total primary graphs.

That represents 39.4% of the conditional primary population.

Nevertheless, the complete denominator must always be reported, including the larger and singleton controls.

## **6. Historical budget difficulty is surprisingly weak**

Only ten of the 300 historical primary/larger graphs exhibit strict budget loss under the exploratory translated model.

That is approximately 3.3%.

This finding has an important consequence for the paper.

The historical workloads should primarily validate:

- Observation normalization.
- Physical model translation.
- Guard and adoption semantics.
- Capacity boundaries.
- Structural optimality certification.

They should not be the principal evidence for the new irreversible-budget complexity theorem.

The budget theory needs its own diverse, deliberately constructed population.

The reviewer correctly separates these two empirical purposes.&#x20;

PARSEC-VL — Phase 1 Audit and Phase 2 Long-Paper Specification.md



# **Part III — Deep mathematical assessment of the normal-form theorem**

## **7. The proposed normal form is the right central research idea**

The reviewer proposes that every feasible policy is weakly dominated by a policy that:

1. Executes its mandatory informative work as early as physically possible.
2. Starts its remaining irreversible acquisitions as late as the contingent deadlines permit.

Let the original policy be \\(\pi\\), with world-specific completion vector:

\\[ D=T(\pi). \\]

The proposed normalized policy \\(\pi^\*\\) satisfies:

\\[ T_w(\pi^\*)\leq T_w(\pi), \\]

and:

\\[ P_w(\pi^\*)\subseteq P_w(\pi). \\]

The second condition is particularly powerful.

It implies that normalization does not merely improve an expected weighted objective. It preserves or improves irreversible expenditure **in every realized world and every nonnegative additive budget coordinate**.

If proved, the result applies to an entire family of objectives that are nondecreasing in completion times and paid identity sets.

This is more general than our previous expected-time-plus-charge formulation.

The normal form would establish that the full policy space can be reduced to a structured family indexed by contingent deadlines.

I believe this should become the central theorem of the paper.

## **8. The causal-emulation proof is promising**

The reviewer proposes normalizing mandatory observations by running them at their earliest starts while virtually simulating the original policy's delayed observations.

Suppose:

- \\(s_E(h)\\) is the normalized earliest start of observation \\(h\\).
- \\(s\_\pi(h)\\) is its start under the original policy.
- \\(d_w(h)\\) is its deterministic duration in realized world \\(w\\).

If:

\\[ s_E(h)\leq s\_\pi(h), \\]

then:

\\[ s_E(h)+d_w(h) \leq s\_\pi(h)+d_w(h). \\]

Thus the normalized observation completes no later.

The more interesting part concerns survival information.

At time \\(t\\), the original virtual probe would have completed if:

\\[ d_w(h)\leq t-s\_\pi(h). \\]

The normalized policy can determine this from its recorded physical observation history through time:

\\[ s_E(h)+t-s\_\pi(h). \\]

Because \\(s_E(h)\leq s\_\pi(h)\\), that required history is already available at time \\(t\\).

This is a valid foundation for causal emulation, including timing-informative observations.

However, the proof needs an explicit induction ensuring that:

- Every virtual probe-start decision is causally computable.
- The normalized backbone itself executes nonanticipatively.
- All relevant physical release information is observable.
- Outcomes remain independent of the chosen execution time.
- Removing discretionary work does not remove information needed by the simulated policy.

The underlying principle of information dominance is established prior art. The potentially differentiated contribution is its precise application to speculative physical scheduling with irreversible costs, guards, dependencies, and survival information.

## **9. The guard-revocation argument is also promising**

The reviewer correctly identifies a weakness in naive early-information arguments.

Earlier observations may revoke permission to execute speculative operations.

Suppose an operation was speculative while its guard remained unresolved. Once a mandatory observation disproves the guard, the operation becomes illegal.

The normalized policy cannot blindly imitate the original execution.

The reviewer's proposed solution is to omit operations whose guards have already been disproved, together with optional descendants depending on those operations.

This is valid under the appropriate conditions:

- The disproved operation is not required in the realized world.
- Mandatory sets are predecessor-closed.
- Discretionary operations reveal no hidden information.
- The removed operation cannot alter mandatory observation outcomes.
- No alternative fulfillment or recovery obligation is introduced.

The guard lemma is especially useful.

If operation \\(o\\) is forced in world \\(v\\) by the deadline of world \\(w\\), its start satisfies:

\\[ q\_{v,o}<\delta(w,v). \\]

If the guard is true in \\(w\\) but disproved in \\(v\\) at time \\(g\\), then:

\\[ \delta(w,v)\leq g. \\]

Consequently:

\\[ q\_{v,o}\<g. \\]

The forced acquisition occurs before the disproof.

This establishes a useful connection between the least-acquisition theorem and the original speculative authorization contract.

I agree with incorporating this result into Phase 2.&#x20;

PARSEC-VL — Phase 1 Audit and Phase 2 Long-Paper Specification.md



# **Part IV — Important problems I found in the reviewer proposal**

## **10. Problem 1: General event realization is not correct as stated**

This is the most consequential mathematical issue in the review.

The reviewer claims that the normalized greatest start table always has an event-driven realization with the same paid sets and completion no later than the requested deadlines.

That is not necessarily true when information is provided by the **noncompletion of a mandatory probe**.

I constructed the following counterexample.

### **Analytical counterexample**

Consider two equally probable worlds, A and B, with ample renewable capacity.

A mandatory observation probe starts at time zero.

| Physical identity | World A               | World B               | Charge |
| ----------------- | --------------------- | --------------------- | ------ |
| Probe \\(h\\)     | Duration 1            | Duration 2            | 1      |
| Operation \\(a\\) | Required, duration 10 | Not required          | 1      |
| Operation \\(b\\) | Not required          | Required, duration 10 | 1      |

Both worlds require the probe.

The shared irreversible budget is two.

Therefore, no policy can speculatively execute both \\(a\\) and \\(b\\). Starting either before distinguishing the worlds would violate the budget in the opposite world.

At time one:

- In world A, the probe completes.
- In world B, the probe remains running.

The worlds are distinguishable at time one through completion or survival information.

Mandatory probe

Required work

Delayed dispatch

A timed scheduler can dispatch \\(b\\) in world B at time one by observing that the probe has not completed.

But a scheduler permitted to dispatch **only at actual local physical completion events** cannot dispatch \\(b\\) at time one in world B.

No operation has completed there.

It must wait until the probe completes at time two.

| Objective                     | Timed policy | Local-event-only policy |
| ----------------------------- | ------------ | ----------------------- |
| World A completion            | 11           | 11                      |
| World B completion            | 11           | 12                      |
| Expected completion           | 11           | 11.5                    |
| Worst-case completion         | 11           | 12                      |
| Physical charge in each world | 2            | 2                       |

The normalized timed optimum cannot be realized by the local completion-event-only policy at the same deadlines.

This is a mathematical counterexample, not a newly executed repository experiment.

### **Why it matters**

The reviewer treats a separation date as though it must be a physical completion event in the currently realized world.

That is false for survival information.

The proposed event-realization argument can therefore fail even when:

- Renewable capacity is ample.
- Every observation is mandatory.
- Durations are deterministic conditional on the world.
- Discretionary work is noninformative.
- All costs are nonnegative.
- The backbone is independent.

The issue is entirely about the permitted dispatch epochs.

## **11. My correction: Three distinct execution models**

Phase 2 must formally distinguish these classes.

| Execution contract              | Available dispatch opportunities                                                     |
| ------------------------------- | ------------------------------------------------------------------------------------ |
| Timed policies                  | Any causally valid scheduled time                                                    |
| Information-event policies      | Physical completions, observable releases, and scheduled survival-information checks |
| Local completion-event policies | Time zero and actual local physical completion events                                |

The main observe-early, commit-late theorem should initially be proved for timed policies.

A separate realization theorem can extend it to information-event policies.

For local completion-event policies, exact realization must be proved under stronger conditions or independently checked per recovered schedule.

The appropriate relationship is:

\\[ J^\*\_{\mathrm{timed}} \leq J^\*\_{\mathrm{info\text{-}event}} \leq J^\*\_{\mathrm{local\text{-}event}}. \\]

This does not destroy the research contribution.

In fact, it creates a useful additional structural boundary.

**Earlier information and an opportunity to act on that information are different capabilities.**

We should preserve that distinction in the paper.

The temporal-planning literature explicitly treats reaction-time conventions as part of the semantics of dynamic execution. This reinforces the importance of specifying our own observation and dispatch conventions precisely.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.ijcai.org\&sz=32)

ijcai.org+2



## **12. Problem 2: Backbone elimination may accidentally prohibit valid speculation**

The reviewer proposes removing the normalized mandatory backbone and representing its physical effects through residual operation release times.

This is a sound general strategy.

However, the proposed release formula includes completion times of guard sources for every residual operation.

That is too restrictive if applied indiscriminately.

Consider a speculative OCR operation guarded by the result of a mandatory detection probe.

If the original contract explicitly authorizes the OCR operation before the probe resolves, then requiring it to wait for the probe's completion eliminates precisely the speculative behavior we are trying to optimize.

**Original early-authorized speculative operation**

**Incorrectly translated as observation-gated work**

We must distinguish:

| Constraint                          | Correct residual treatment                                  |
| ----------------------------------- | ----------------------------------------------------------- |
| Physical predecessor completion     | Always retain                                               |
| Required physical backbone artifact | Always retain                                               |
| Non-speculative guard authorization | Wait for the required guard proof                           |
| Early-authorized speculative guard  | Do not impose a blanket observation delay                   |
| Adopted parent artifact             | Retain required completion and adoption conditions          |
| Post-disproof prohibition           | Enforce through the guard lemma or explicit legality checks |

The original diagnostic translator already makes an important distinction between speculative and non-speculative operations.

The coding agent must preserve that distinction rather than replace it with the reviewer's more general but insufficiently qualified formula.

An excessively restrictive translation could produce a value that is not a valid lower bound on the original problem.

## **13. Problem 3: Observable releases may themselves provide information**

The reviewer assumes that the normalized observation calendar can be derived from the completion and outcome traces of backbone operations.

For the restricted backbone model, that is valid.

However, the reviewer also proposes allowing world-specific exogenous releases when those releases are observable.

An observable release difference can distinguish worlds even before any probe completes.

For example:

- Operation \\(h\\) becomes available at time zero in world A.
- It becomes available at time five in world B.
- Availability is publicly observable.

The worlds can already be distinguished at time zero.

A separation matrix constructed only from backbone completions would miss that observation.

This creates an inconsistency between the stated information model and the actual release semantics.

### **Required correction**

For the principal theorem, I recommend initially supporting:

- World-invariant exogenous backbone releases.
- Releases determined by previously observed backbone completions.
- Explicit additional public release events only when they are included in the information history.

If arbitrary observable world-specific releases are supported, the normalized information trace must include those release events.

Do not assume that the completion-only separation formula remains complete.

## **14. Problem 4: Permanently indistinguishable worlds require more than accepting infinite separation**

The reviewer recommends allowing:

\\[ \delta(w,v)=\infty \\]

for distinct worlds.

The direct deadline formula can accommodate this.

If two worlds remain indistinguishable forever, an operation required in one may also be forced in the other.

However, the existing optimization architecture assumes that an observation-gated baseline can eventually identify the required operations and pay exactly \\(M_w\\).

That assumption can fail.

### **Analytical example**

Consider two permanently indistinguishable worlds.

| World | Mandatory identity |
| ----- | ------------------ |
| A     | \\(a\\)            |
| B     | \\(b\\)            |

Each identity costs one.

Both are always physically executable.

The shared budget is one.

A perfect-information scheduler can satisfy its realized obligation at cost one.

But a robust nonanticipative scheduler must execute both identities because the worlds never separate.

The minimum sufficient shared budget is two.

There is no feasible mandatory-only baseline at budget one.

### **Required correction**

The direct oracle can retain infinite separation, but the optimization framework must account for permanently forced extra identities.

One valid approach is to construct a mandatory baseline for each terminal information block using the union of all obligations within that block.

Then:

- Permanently required acquisitions become baseline commitments.
- Their costs must be included in every affected realized world.
- Infinite breakpoints must not be treated as ordinary removable thresholds.
- Baseline affordability must be rechecked.
- Closure and robust-sweep completeness must be proved under the revised baseline.

Alternatively, retain final distinguishability in the principal theorem and treat infinite-separation support as a separate extension.

I would prioritize the former only after the central normalization proof is secure.

## **15. Problem 5: The flexible-probe reference needs greater independence**

The reviewer suggests enumerating flexible probe-start strategies and solving each resulting fixed-calendar problem with the existing Phase 1 solver.

That is useful for testing normalization.

But it is not a completely independent physical reference.

If both the proposed algorithm and the comparator use the same deadline-reduction theorem, some shared modeling errors could remain undetected.

There is also a more subtle issue: the original policy may condition later probe-start decisions on discretionary completion events or its own earlier actions. An enumerator restricted to previous probe outcomes must justify why it still covers all relevant flexible policies.

I recommend two references.

| Reference                                                         | Purpose                                                            |
| ----------------------------------------------------------------- | ------------------------------------------------------------------ |
| Flexible-probe strategy enumeration with the Phase 1 exact solver | Directly test whether earliest normalization loses objective value |
| Independent tiny physical event or integer-time policy search     | Detect common reduction and information-model errors               |

The second reference should independently represent:

- Physical running operations.
- Flexible observation starts.
- Current compatible worlds.
- Completion and survival information.
- Guard authorization.
- Physical costs.
- Available dispatch epochs.
- Actual evidence completion.

It need not solve hundreds of large problems.

A carefully selected tiny population with strong independent enumeration is more valuable than hundreds of comparisons sharing the same mathematical reduction.

# **Part V — Assessment of the new complexity contribution**

## **16. The bottleneck-objective theorem is correct in its central form**

I agree with the reviewer's proof of the scalar deadline sweep.

For common deadlines:

\\[ D_w(t)=t, \\]

an extra acquisition \\((v,o)\\) is forced precisely when:

\\[ t<\Theta\_{v,o}, \\]

where:

\\[ \Theta\_{v,o} = \max\_{w:o\in M_w} [\ell_w(o)+\delta(w,v)]. \\]

Each extra identity can disappear from the required paid set at most once as \\(t\\) increases.

The physical floor and these removal breakpoints are sufficient for exact optimization.

For affine maximum-completion objectives:

\\[ D_w(t)=a_w+b_wt,\qquad b_w>0, \\]

the corresponding removal threshold is:

\\[ \Theta\_{v,o}^{a,b} = \max\_{w:o\in M_w} \frac{\ell_w(o)+\delta(w,v)-a_w}{b_w}. \\]

The expected irreversible expenditure becomes a nonincreasing step function of \\(t\\).

Therefore, the following objective can also be optimized over the same scalar candidates:

\\[ J\_{\max} = \max_w\frac{T_w-a_w}{b_w} + \lambda\mathbb E[C]. \\]

This is a valid and useful consequence of the least-acquisition theorem.

## **17. Why this provides more theoretical depth**

The problem is no longer classified only by the number of worlds.

The aggregation objective changes computational complexity.

Proposed objective-dependent complexity map for the restricted model with binding irreversible budgets and unrestricted explicit world count.

This is scientifically stronger than simply reporting that our maximum-completion solver is fast.

The structural explanation is that protecting every world at a single common deadline creates one monotone sequence of required acquisition sets.

Protecting expected performance, or selecting which worlds should meet a deadline, creates a combinatorial allocation problem.

I agree with the reviewer that this contrast deserves a dedicated long-paper section.

## **18. Problem 6: Strongly polynomial claims need precise qualification**

The reviewer extends the sweep to arbitrary strictly increasing continuous world-specific functions \\(g_w\\).

The breakpoint argument is mathematically plausible in that generality.

However, the algorithmic complexity claim cannot automatically follow.

An arbitrary continuous increasing function may be expensive or impossible to evaluate exactly under a finite input encoding.

Its values may be irrational.

Its inverse may not admit exact efficient computation.

Therefore, we should distinguish:

| Function class                               | Defensible complexity statement                                                                |
| -------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Rational affine functions                    | Candidate strongly polynomial arithmetic algorithm with polynomial intermediate encoding sizes |
| Explicit rational piecewise-linear functions | Potential polynomial extension with representation-size accounting                             |
| Arbitrary increasing continuous functions    | Structural breakpoint result under appropriate evaluation assumptions                          |
| Arbitrary black-box functions                | No unconditional strongly polynomial complexity claim                                          |

For the long paper, rational affine objectives are already sufficient.

We do not need to overgeneralize.

The primary complexity statement should include the representation and arithmetic assumptions explicitly.

## **19. Problem 7: Computing an entire budget frontier costs more than checking one budget**

The reviewer derives the arithmetic complexity:

\\[ O\left( m(n+|E|) + m^2(n+K) + mn\log(mn) + mnd \right), \\]

where \\(d\\) is the number of budget coordinates.

This is a reasonable candidate bound for a sweep that checks one fixed vector of budget caps.

Maintain:

- Spend in each world and coordinate.
- The number of currently violated world-coordinate inequalities.
- Expected irreversible expenditure.

Each acquisition removal updates only its realized world's coordinates.

However, the reviewer also wants the complete minimum sufficient budget frontier:

\\[ B_j^{\min}(t)=\max_v c_j(P_v^t). \\]

Maintaining these coordinatewise maxima at every breakpoint may require additional data structures.

For example, per-coordinate heaps or balanced structures can maintain each maximum as world expenditures decrease.

The complexity of the complete frontier should be proved separately from the fixed-budget sweep.

This is a relatively small correction, but an important one for a theoretical paper.

## **20. The chance-constrained hardness idea is genuinely useful**

The reviewer introduces a new hardness result for:

> Given a deadline and a required probability of meeting it, determine whether a robustly budget-feasible policy exists.

The proposed reduction uses CLIQUE.

The idea is correct and closely connected to the project's earlier shared-acquisition hardness results.&#x20;

PARSEC-VL — Phase 1 Audit and Phase 2 Long-Paper Specification.md



However, I found two details that need correction in the written reduction.

First, an operation with duration \\(L\\) must start at time zero to complete by deadline \\(L\\). Starting merely before revelation at time one is not sufficient.

Second, the dummy-world accounting needs to distinguish vertex acquisitions from the dummy world's own mandatory operations.

Both problems can be repaired without abandoning the reduction.

## **21. My corrected chance-constrained hardness construction**

Given an undirected graph \\(G=(V,E)\\) and integer \\(k\\):

- Create one physical operation for every vertex, with duration \\(L\\) and unit charge.
- Create one world for every edge.
- An edge world requires the operations corresponding to its two endpoints.
- Add one dummy world requiring two distinct private operations of duration one.
- Add a common mandatory physical observation probe of duration one and unit charge.
- The probe distinguishes all worlds at time one.
- Choose \\(L\geq2\\).
- Set the shared irreversible budget to \\(k+3\\).
- Use equal positive world probabilities.

The deadline is \\(L\\).

The extra unit in the budget accounts for the physical observation probe.

Let \\(S\\) contain the vertex operations started before revelation.

In the dummy world, the policy must pay for:

\\[ |S|+2+1 \\]

physical identities.

Consequently:

\\[ |S|\leq k. \\]

An edge world can meet deadline \\(L\\) only if both endpoint operations start at time zero.

Thus, among the edge worlds, the maximum number of protected worlds is the number of edges induced by a selected set of at most \\(k\\) vertices.

The dummy world can meet the deadline by running its two private operations after revelation.

Set the required protected probability to:

\\[ q= \frac{\binom{k}{2}+1}{|E|+1}. \\]

Handle trivial graph cases where the target probability would exceed one separately.

A feasible policy attaining this probability exists if and only if the graph contains a \\(k\\)-clique.

### **Small illustrative example**

Each graph edge corresponds to a conditional world requiring its two endpoint operations.

Because the construction uses unit physical charges, small fixed durations, polynomially represented probabilities, and no physical precedence edges, the strong NP-hardness result is plausible and should be formally completed.

Membership in NP can also be established using a certificate identifying the protected world subset and applying the polynomial deadline-feasibility oracle with sufficiently loose deadlines for the remaining worlds.

This is a cleaner reduction than the reviewer originally supplied.

It should be incorporated and mechanized in Phase 2.

I have not yet executed a new exhaustive implementation of this corrected gadget, so it remains a mathematical derivation requiring independent validation.

# **Part VI — The information-budget contribution**

## **22. The reviewer's "information is economic" result is mathematically interesting**

The reviewer introduces a release-observability condition:

\\[ r\_{v,o}>r\_{w,o} \Longrightarrow \delta(w,v)\leq r\_{w,o}. \\]

Intuitively, if an operation becomes available earlier in one world than another, those worlds must already be distinguishable when the earlier release occurs.

Under that condition:

\\[ \min(r\_{v,o},\delta(w,v)) \leq r\_{w,o}. \\]

The diagonal term in the existing physical-floor formula attains \\(r\_{w,o}\\).

Consequently:

\\[ F_w= \max\_{o\in M_w} [\ell_w(o)+r\_{w,o}]. \\]

That equals the matched perfect-information physical floor.

With a normalized mandatory backbone, its world-specific evidence completion must also be retained in this maximum.

This establishes an important interpretation:

**Under observable monotone releases, ample capacity, and the supported timed-information contract, uncertainty need not impose an additional physical completion delay when irreversible budgets are sufficiently large and expenditure is unpenalized.**

The information gap instead arises through unnecessary acquisitions, binding budget constraints, or positive expenditure penalties.

This is a useful explanation of why irreversible expenditure matters in speculative execution.

## **23. But "information is economic" is too broad as an unrestricted claim**

The result is scoped to the supported mathematical contract.

It does not establish that information has no physical scheduling value in general.

Physical information gaps can arise through:

- Renewable resource contention.
- Hidden release restrictions.
- Delayed reaction opportunities.
- Policy-dependent sensing.
- World-dependent discretionary durations.
- Irreversible decisions other than simple operation acquisition.

Moreover, release observability is a sufficient condition for equality of physical floors, not necessarily a necessary condition.

For instance, another longer mandatory critical path may dominate both the progressive and perfect-information physical floors, even when a particular release difference is hidden.

I would therefore formulate the contribution as:

> **Economic characterization of information value under observable releases.**

That is more defensible than presenting "information is economic" as a general planning theorem.

## **24. A stronger interpretation of the critical budget**

For each world, let \\(D_w^{PI}\\) be its matched earliest perfect-information completion time.

The minimum sufficient shared budget for attaining those completion times nonanticipatively is:

\\[ B_j^{\mathrm{crit}} = \max_v c_j(P_v^{D^{PI}}). \\]

If the perfect-information deadline vector is physically feasible under progressive information, then:

\\[ B\geq B^{\mathrm{crit}} \\]

componentwise is necessary and sufficient to eliminate the expected-completion information gap at zero charge weight.

For a worst-case completion objective, the critical budget can instead be evaluated using the common deadline:

\\[ t^{PI}=\max_w D_w^{PI}. \\]

This distinction matters.

Matching perfect-information worst-case completion does not necessarily require matching every world's individually earliest completion time.

The worst-case objective may attain zero information gap using a smaller irreversible budget.

That follows naturally from our existing deadline oracle and would strengthen the objective-dependent interpretation.

### **Recommended new analytical investigation**

Compare the minimum budgets needed to eliminate:

| Information gap           | Required deadline target                                     |
| ------------------------- | ------------------------------------------------------------ |
| Expected completion gap   | Every world attains its own perfect-information floor        |
| Worst-case completion gap | Every world meets the perfect-information maximum completion |
| Affine maximum gap        | Every world meets its corresponding affine deadline          |

The critical budget for a robust maximum objective can be strictly smaller than that needed to match every worldwise completion.

This is a useful additional consequence to investigate in Phase 2. It requires little architectural change and fits the central theory.

# **Part VII — Historical applicability and certification**

## **25. The reviewer's eight-condition translation theorem is a strong proposal**

The reviewer identifies eight conditions governing the historical translation.

| Condition                                     | Purpose                                                                     | My assessment       |
| --------------------------------------------- | --------------------------------------------------------------------------- | ------------------- |
| T1 — Mandatory root information sources       | Fixed information-source structure                                          | Appropriate         |
| T2 — World-invariant historical durations     | Preserve original physical timing                                           | Appropriate         |
| T3 — Permitted observation failures           | Distinguish observation from required-success failure                       | Essential           |
| T4 — Release observability                    | Prevent hidden-legality mismatch                                            | Essential           |
| T5 — Dispatch permissiveness                  | Translation must not exclude original feasible behavior after normalization | Needs precise proof |
| T6 — Objective domination                     | Preserve or improve completion and expenditure                              | Essential           |
| T7 — Probe normalization                      | Justify earlier mandatory information                                       | Central theorem     |
| T8 — Relaxation of capacities and event rules | Establish valid lower bound                                                 | Appropriate         |

These conditions could establish:

\\[ L\_{\mathrm{norm}}\leq J^\*\_{\mathrm{original}}. \\]

If a recovered original-feasible policy satisfies:

\\[ J(\pi)=L\_{\mathrm{norm}}, \\]

then:

\\[ J(\pi)=J^\*\_{\mathrm{original}}. \\]

This is a rigorous structural optimality certificate.

The generic relaxation-and-matching-incumbent argument is established optimization methodology.

The research-specific contribution is constructing the normalized bound, recognizing its assumptions, and recovering physically valid original policies.

## **26. My correction to the translation theorem**

T5 must be formulated carefully.

The reviewer states that the translated model permits every dispatch the original model permits.

That is not literally true before normalization.

For example, an original policy may delay a mandatory probe, whereas the translated model fixes the probe's start at zero.

The appropriate requirement is:

> Every original-feasible policy can be mapped to a normalized relaxed policy whose physical dispatches and objective are supported by the translated contract, without increasing completion or irreversible expenditure.

This makes T5 dependent on the normalization theorem rather than treating translation as a simple feasible-set superset.

The distinction is essential for lower-bound soundness.

## **27. What can realistically be established on the historical cases?**

The independent raw records confirm:

- 71 successful original capacity-feasible conditional replays.
- 13 cases where the translated objective equals an archived exact value, but the recovered schedule violates capacity.
- 49 cases where the translated value is strictly below an archived exact optimum.

The 13 equal-but-infeasible cases form useful positive controls for capacity-aware recovery.

The 49 strict-lower cases form useful negative controls.

### **Historical certificate recovery study**

## **71**

**Existing successful replays**

Potential structural certificates once normalization and translation are proved.

## **13**

**Positive recovery controls**

Known original optima equal the relaxed value, but the selected schedule violates capacity.

## **49**

**Negative recovery controls**

Known original optima exceed the relaxed value; recovery at that lower value must not succeed.

The reviewer estimates that 72–90 conditional primary graphs might ultimately be certifiable.

I consider that a reasonable research aspiration, but it is not an evidence-based prediction.

It must not become a required favorable outcome.

## **28. Capacity repair must preserve original semantics**

The reviewer proposes one bounded CP-SAT feasibility search with the objective constrained to the normalized lower value.

This is useful, but there are two different versions of the repair problem.

### **Restricted repair**

Fix the paid identity sets from the normalized optimum and search for another capacity-feasible physical schedule.

This is less expensive.

However, failure does not establish that the normalized lower value is unattainable.

Another optimal policy with different acquisitions might attain it.

### **Full repair**

Allow every original legal paid-set decision and search for an original-feasible policy satisfying:

\\[ J(\pi)\leq L\_{\mathrm{norm}}. \\]

This is stronger but potentially much more expensive.

The repair experiment should distinguish these two methods.

It should also independently verify any solution through the original `MatchedReference` contract.

A generic CP-SAT schedule satisfying capacity constraints is insufficient if it violates the original event-only dispatch, guard, adoption, or admission rules.

Most importantly, a timeout on a positive control is not evidence of successful recovery.

The reviewer's criterion allowing positive controls to be either found or marked `LIMIT_REACHED` is acceptable as experimental completion, but not as evidence of algorithmic effectiveness.

Report those outcomes separately.

## **29. Practical performance comparisons**

The reviewer recommends comparing structural certificate time against archived exact event-search time.

I agree that this could become one of the strongest practical results.

However, archived timings may involve:

- Different source revisions.
- Different exact-search limits.
- Different hardware conditions.
- Different verification overhead.
- Different process configurations.

Therefore, archived timing comparisons should be treated as contextual.

For a defensible speed comparison, rerun a selected matched subset under the same environment.

Measure:

| Structural route              | Original exact route   |
| ----------------------------- | ---------------------- |
| Instance recognition          | Instance validation    |
| Backbone normalization        | State initialization   |
| Deadline construction         | Event-state search     |
| Exact structural optimization | Exact optimization     |
| Physical reconstruction       | Policy reconstruction  |
| Original replay               | Original replay        |
| Lower-bound verification      | Exactness verification |

The final comparison should report total verified computation, not merely the fastest internal solver component.

This is particularly important because the earlier gated-tail research already demonstrated large optimization-component speed ratios that became substantially smaller when measured end to end.

# **Part VIII — Theoretical originality and long-paper positioning**

## **30. I agree with the reviewer's more conservative novelty assessment**

The reviewer lowers the current differentiated-originality rating from my earlier 7.0 to 6.0.

That is understandable.

The individual mathematical mechanisms have close precedents:

| Mechanism                          | Closely related established research |
| ---------------------------------- | ------------------------------------ |
| Latest feasible temporal schedules | Temporal networks                    |
| Nonanticipative execution          | Contingent and stochastic planning   |
| Early-information dominance        | Blackwell information ordering       |
| Maximum closure                    | Minimum-cut project scheduling       |
| Scalar feasibility optimization    | Parametric optimization              |
| CLIQUE reductions                  | Standard combinatorial hardness      |
| Relaxation-based certification     | Mathematical optimization            |

The novelty must reside in the precise structural statements that result from combining the physical scheduling contract, information structure, and irreversible acquisitions.

My additional literature search confirms that conditional temporal networks already investigate instantaneous reaction and uncertain-duration execution, while decision-dependent information discovery is an established robust optimization research area.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.sciencedirect.com\&sz=32)

sciencedirect.com+2



This makes the closest-formulation comparison particularly important.

Neither the reviewer nor I have completed a comprehensive new full-text originality audit in this turn.

Therefore, the research should continue to describe its central theorems as plausibly differentiated, not definitively unprecedented.

## **31. The long paper should lead with the normal form**

I prefer the reviewer's proposed title:

**Observe Early, Commit Late: Exact Speculative Scheduling under Irreversible Budgets and Progressive Information**

This is substantially stronger than a title focused exclusively on deadline closure.

It communicates the conceptual scheduling result rather than the optimization machinery.

However, the title is justified only if the observe-early theorem passes its mathematical and independent validation gates.

If the normalization result must be narrowed substantially, the safer title is:

**Least-Commitment Speculative Scheduling under Irreversible Budgets and Progressive Information**

Both preserve the established methodology.

# **Part IX — My revised Phase 2 research program**

## **32. Final scientific direction**

We have two research cycles remaining.

Phase 2 should be the final major theory-development phase.

Phase 3 should focus on scientific hardening and publication verification rather than introduce another broad methodology.

I recommend the following seven work packages.

1

**Correct semantics and verification**

Fix model edge cases, observability, terminal indistinguishability and assumption checks.

2

**Prove the normal form**

Mandatory backbone normalization, causal emulation, guard-safe least acquisition and timing-information boundaries.

3

**Complete objective-dependent complexity**

Robust and affine breakpoint optimization, chance-constrained hardness and exact complexity.

4

**Establish historical soundness**

Check translation conditions and certify original finite-capacity schedules.

5

**Strengthen information-budget theory**

Observable-release floors, critical budgets and information versus reaction opportunities.

6

**Run diverse confirmatory validation**

Independent physical references, nontrivial binding populations and scaling.

7

**Resolve originality and freeze evidence**

Closest-formulation comparison, proof dossier, negative findings and reproducibility.

## **33. Work Package 1 — Mathematical contract and software corrections**

**Priority: P0**

Before extending the current solver, correct the following.

| Task                                     | Required outcome                                                         |
| ---------------------------------------- | ------------------------------------------------------------------------ |
| Negative deadline with empty obligations | Consistent infeasibility or invalid-input status                         |
| Mandatory expenditure exceeding cap      | Explicit budget-infeasible result                                        |
| Infinite required release                | Correct physical-infeasibility classification                            |
| Permitted negative observations          | Correct observation-fulfillment semantics                                |
| Release observability                    | Explicit mathematical lemma and machine check                            |
| Information histories                    | Include every supported informative event                                |
| Dispatch semantics                       | Distinguish timed, information-event and local completion-event policies |
| Permanently indistinguishable worlds     | Correct baseline construction or explicitly reject                       |
| Optimality certificates                  | Preserve previous corrected verification behavior                        |

Introduce an assumption ledger.

Each mathematical result must identify which assumptions it uses, and every machine-checkable assumption must have a corresponding validator.

This makes the proof and applicability boundaries substantially clearer.

## **34. Work Package 2 — Observe-early, commit-late normal form**

**Priority: Highest**

I agree with the reviewer that N1, N2 and N3 should share one general proof where possible.

Nevertheless, implementation should proceed in increasing difficulty.

| Stage    | Model                                             | Required result                                       |
| -------- | ------------------------------------------------- | ----------------------------------------------------- |
| N1       | Independent mandatory invariant-duration probes   | Earliest-start normalization                          |
| N2       | Independent mandatory timing-informative probes   | Causal completion/survival information dominance      |
| N3       | Predecessor-closed mandatory observation backbone | Causal earliest backbone and exact residual reduction |
| N4       | Information-event realization                     | Correct dispatch opportunity theorem                  |
| Boundary | Local completion-event policies                   | Explicit counterexample and scoped certification      |

The central theorem should establish simultaneous dominance in completion and paid identity sets for timed policies.

The event-realization statement must be separate.

### **Additional mathematical opportunity**

Investigate whether mandatory backbone capacity can be reserved independently of discretionary work.

For example, a mandatory observation backbone may have enough dedicated service slots to execute its earliest physical schedule without competing with discretionary acquisitions.

That could allow normalization beyond globally ample capacity.

However, separate service pools are not sufficient if both kinds of work compete for a common worker limit.

The agent must account for every renewable resource.

Also, normalizing a noninterfering backbone does not make the residual discretionary scheduling problem tractable under arbitrary remaining contention.

The correct result may be a broader normalization theorem followed by an ample-capacity residual relaxation.

I would make this a high-value supporting investigation, not require it at the expense of the core proof.

## **35. Work Package 3 — Objective-dependent tractability**

**Priority: P0**

Complete the following results.

| ID | Scientific result                                                             |
| -- | ----------------------------------------------------------------------------- |
| R1 | Exact common-deadline breakpoint optimization                                 |
| R2 | Rational affine maximum-completion objectives                                 |
| R3 | Maximum latency plus expected irreversible expenditure                        |
| R4 | Lexicographic minimum expenditure at optimal robust completion                |
| R5 | Complete minimum sufficient budget frontier                                   |
| R6 | Strongly polynomial arithmetic complexity under explicit rational assumptions |
| H1 | Corrected chance-constrained strong NP-hardness reduction                     |
| H2 | Membership in NP and precise decision-problem formulation                     |

The desired final complexity map is:

| Objective                                            | Binding irreversible budgets             |
| ---------------------------------------------------- | ---------------------------------------- |
| Prescribed contingent deadline vector                | Polynomial                               |
| Worst-case completion                                | Polynomial                               |
| Affine maximum completion plus expected expenditure  | Polynomial                               |
| Expected completion, fixed number of explicit worlds | Polynomial for fixed worlds; XP          |
| Expected completion, unrestricted worlds             | Strongly NP-hard in established subclass |
| Chance-constrained completion                        | Candidate strongly NP-complete           |
| Conditional value-at-risk                            | Unresolved; defer                        |

This is a more comprehensive theoretical contribution than we had before receiving the reviewer feedback.

## **36. Work Package 4 — Historical applicability and capacity certificates**

**Priority: P0**

Run the historical pipeline on all 348 available archived graphs.

Separate:

- The 240 primary publication graphs.
- The 60 larger publication graphs.
- The 48 additional historical graphs.

For every graph:

1. Record all compatibility and rejection reasons.
2. Identify mandatory information sources.
3. Distinguish permitted negative outcomes.
4. Verify normalization assumptions.
5. Verify translation soundness assumptions.
6. Compute the normalized exact optimum.
7. Recover and verify the original physical schedule.
8. Check capacities, event semantics, guards, adoption and admission.
9. Issue a structural exactness certificate only when all required proofs and replay checks pass.

Use the 13 positive and 49 negative recovery controls for bounded capacity repair.

Attempt restricted repair first, then full repair on a smaller prospectively chosen subset.

Do not require a predetermined number of newly solved historical cases.

The important result is the exactness of issued certificates.

## **37. Work Package 5 — Information and irreversible resources**

**Priority: P0/P1**

Establish:

- Observable-release equality of progressive and perfect-information physical floors.
- Closed-form critical budget for zero expected-completion information gap.
- Critical budget for zero robust maximum-completion gap.
- Matched information-disclosure interventions.
- Timing-information versus dispatch-opportunity distinctions.
- Cases where a physical information gap remains.
- Cases where positive expenditure weight creates information value despite loose caps.

This makes the information-value contribution an integral consequence of the scheduling theory.

Avoid turning it into a separate general information-acquisition project.

# **Part X — Diverse benchmark and validation plan**

## **38. I agree with reducing the benchmark size, not its scientific coverage**

The reviewer proposes approximately 156 fresh benchmark bases rather than several hundred.

This is sensible given the user's limited remaining research cycles and advisor deadline.

However, I would distinguish the confirmatory benchmark from theorem-specific exhaustive validation.

They serve different purposes.

### **Proposed Phase 2 benchmark design**

| Cohort                                    | Proposed scope                    | Scientific purpose                 |
| ----------------------------------------- | --------------------------------- | ---------------------------------- |
| Phase 1 regression                        | All 1,152 comparisons             | Preserve exactness                 |
| Robust/affine exploratory regression      | All 2,304 comparisons             | Reproduce previous sweep evidence  |
| Flexible-probe tiny reference             | Approximately 200 cases           | Independently test normalization   |
| Feasible-by-construction deadline queries | 60 or more                        | Greatest-table validation          |
| Fresh confirmatory benchmark              | 156 bases                         | Generalization                     |
| Chance-hardness witnesses                 | 20–30 small graph problems        | Mechanize reduction                |
| Historical compatibility                  | All 348 graphs                    | Practical model boundaries         |
| Capacity repair                           | 13 positive, 49 negative controls | Original exactness recovery        |
| Robust scaling                            | 24–36 layouts                     | World-count and breakpoint scaling |
| Trace-grounded declared workflows         | 4–6 examples                      | Practical interpretation           |

Some of these populations may overlap by prospectively defined design.

Do not double-count selected subsets, dependency variants, objective weights, and repeated timings as independent benchmark instances.

The counts are research-design recommendations, not ICAPS requirements.

## **39. Proposed fresh confirmatory population**

I would largely retain the reviewer's allocation.

### **156 proposed fresh benchmark bases**

Flexible and dependent mandatory probes

**27**

Timing-only and mixed information

**24**

Permitted failures and guarded adoption

**18**

Positive-weight vector-budget coupling

**36**

Breakpoint-relative charge stress

**27**

Capacity boundary controls

**12**

Unsupported sensing controls

**12**

Proposed prospective allocation. The final manifest should record actual achieved structural coverage.

I would additionally require explicit representation of:

- Survival distinctions without local completion events.
- Observable exogenous release events.
- Guard disproof before discretionary dispatch.
- Permanently indistinguishable world pairs.
- Multiple active budget coordinates.
- Positive-weight nontrivial breakpoints.
- Distinct expected and robust critical budgets.

These additions address the mathematical weaknesses identified in this review.

## **40. Avoid another large but easy benchmark**

The previous sweep validation contained 1,176 zero-breakpoint comparisons.

The next study should prospectively allocate demanding stress cases rather than rely on randomly generated instances to exercise the algorithm.

Record:

- Number of distinct acquisition-removal events.
- Number of budget violations at the physical floor.
- Number of feasible but suboptimal breakpoints.
- Number of active resource coordinates.
- Number of positive charge-weight decisions.
- Number of timing-only distinctions.
- Number of genuine intermediate-information improvements.
- Number of normalized policies changing mandatory-probe starts.

The reviewer proposes at least 150 binding robust-objective comparisons.

I agree that this is a useful targeted validation goal, provided those comparisons come from a prospectively designed stress cohort.

Do not regenerate frozen workloads until that number happens to be reached.

If the achieved coverage is lower, report it honestly.

## **41. Robust-objective scaling**

The robust sweep should be tested at substantially larger world counts than full deadline-tuple enumeration supports.

The reviewer suggests up to 256 worlds and 64 operations.

I would use a representative scaling design across:

| Dimension              | Proposed values                       |
| ---------------------- | ------------------------------------- |
| Explicit worlds        | 4, 8, 16, 32, 64, 128, 256            |
| Physical operations    | 16, 32, 64                            |
| Informative stages     | Shallow and deep refining calendars   |
| Budget coordinates     | 1, 2, 4 or more                       |
| Acquisition thresholds | Sparse and dense                      |
| Costs                  | Unit, heterogeneous integer, rational |

Not every cross-product is necessary.

Use direct physical CP-SAT and exhaustive tuple enumeration on matched tractable subsets.

Larger sweep-only cases should include verified physical reconstruction and independently checked breakpoint accounting.

The purpose is to demonstrate the new tractability regime, not manufacture a large speed ratio by comparing against an unnecessarily exponential implementation.

# **Part XI — Research priorities and the remaining two chances**

## **42. My final Phase 2 execution order**

The reviewer recommends approximately 36 agent-hours for Phase 2.

That estimate is speculative. The mathematical tasks may take less or substantially more effort depending on the counterexamples encountered.

The user's earlier advisor deadline is also more restrictive than the conference's full submission window.

Therefore, I would not organize the remaining research around exact hour-by-hour estimates.

Instead, prioritize decision gates.

| Order | Task                                       | Priority     | Stop condition                                     |
| ----- | ------------------------------------------ | ------------ | -------------------------------------------------- |
| 1     | Correct model and verifier semantics       | P0           | Required regression tests pass                     |
| 2     | Prove timed-policy mandatory normalization | P0           | Valid proof or minimized counterexample            |
| 3     | Prove residual separation-tail reduction   | P0           | Preserve physical releases and acquisitions        |
| 4     | Implement robust/affine sweep              | P0           | Independent physical optimization agreement        |
| 5     | Complete chance-constrained hardness       | P0           | Correct proof and mechanized witnesses             |
| 6     | Establish event-realization boundaries     | P0           | Correct scoped theorem and survival counterexample |
| 7     | Certify historical instances               | P0           | Sound lower bounds and original replay             |
| 8     | Establish information-budget consequences  | P1           | Exact proofs and matched witnesses                 |
| 9     | Run frozen diverse benchmark               | P1           | Complete protocol and explicit limits              |
| 10    | Complete closest-prior-art matrix          | P0, parallel | Every claim classified                             |
| 11    | Package and independently verify           | P0           | Reproducible evidence                              |

The normal form should receive the most intellectual effort.

The robust-objective algorithm and corrected hardness theorem are likely less implementation-intensive because they build directly on the existing deadline solver.

## **43. Final Phase 2 gates**

I recommend replacing the reviewer's broad gates with five more precise gates.

### **A**

**Normal-form validity**

Causal mandatory normalization, guard-safe acquisition omission, and sound residual reduction.

### **B**

**Complexity validity**

Exact scalar sweep, qualified polynomial complexity, corrected chance-constrained hardness.

### **C**

**Physical and event semantics**

Correct survival observations, dispatch opportunities, release observability and model boundaries.

### **D**

**Original applicability**

Sound normalized lower bounds and original-feasible matching certificates.

### **E**

**Scientific evidence and differentiation**

Independent reference agreement, diverse frozen coverage, closest prior art and reproducibility.

A failure of the unrestricted event-realization conjecture must not invalidate a correct timed-policy normal form.

Likewise, an inability to recover many finite-capacity original optima does not invalidate a mathematically sound lower-bound theorem.

These results need separate dispositions.

## **44. What should remain for Phase 3?**

The final cycle must not become another full research expansion.

Its objective depends on the actual Phase 2 results.

| Phase 2 outcome                                                | Phase 3 focus                                                   |
| -------------------------------------------------------------- | --------------------------------------------------------------- |
| Normal form, dichotomy and certificates succeed                | Independent proof and reproducibility hardening                 |
| Timing normalization succeeds but event realization is limited | Strengthen reaction and dispatch boundary theory                |
| Historical certificates remain weak                            | Targeted capacity recovery and dedicated-resource normalization |
| Closest prior art overlaps substantially                       | Narrow claims and strengthen differentiated results             |
| Robust sweep proves strong but normal form is narrower         | Reorganize the paper around the strongest valid theorem         |
| Serious proof defect remains                                   | Resolve it before making publication claims                     |

I would reserve the final chance for correcting the largest remaining scientific objection.

Do not spend it implementing another broad solver architecture.

The official conference dates remain December 7 for abstracts and December 14 for papers, both at 11:59 PM UTC−12. I rechecked these dates, but our priorities should respect your advisor's earlier deadline rather than assume all of that additional time is available.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://icaps27.icaps-conference.org\&sz=32)

ICAPS 2027+2



# **Part XII — Updated research maturity assessment**

## **45. Comparing my previous ratings with the independent reviewer**

The reviewer is more conservative than I was, especially concerning originality, empirical difficulty, and practical applicability.

After reading the complete review and identifying the event-realization counterexample, I would revise my assessment slightly downward for current long-paper readiness.

These ratings concern **research maturity, not acceptance probabilities**.

| Dimension                      | My previous rating | Reviewer | My updated rating |
| ------------------------------ | ------------------ | -------- | ----------------- |
| Mathematical correctness       | 8.5                | 8.0      | 8.5               |
| Theoretical contribution       | 8.0                | 7.0      | 8.0               |
| Algorithmic contribution       | 7.5                | 6.5      | 7.0               |
| Differentiated originality     | 7.0                | 6.0      | 6.5               |
| Benchmark diversity            | 8.5                | 7.5      | 8.0               |
| Independent validation         | 8.5                | 8.0      | 8.5               |
| Computational evaluation       | 7.5                | —        | 7.5               |
| Practical applicability        | 6.0                | 5.0      | 5.5               |
| Information-value contribution | 8.0                | 7.0      | 7.5               |
| Reproducibility                | 9.0                | 9.0      | 9.0               |
| Scientific coherence           | 8.5                | 7.5      | 8.0               |

My mathematical correctness rating concerns the completed Phase 1 theory.

It does not include unimplemented Phase 2 conjectures.

## **46. Current paper-readiness assessment**

Short-paper research readiness

# **8.5/10**

Strong scoped theory and substantial exact validation.

Current long-paper research readiness

# **6.8/10**

Credible foundation, with significant generalization and originality questions still open.

Conditional target after successful Phase 2

# **8.0–8.5/10**

Requires the corrected normal form, objective-dependent complexity, rigorous certificates and stronger prior-art differentiation.

Conditional target after final Phase 3

# **8.5–9.0/10**

Requires resolution of major remaining objections, human mathematical review, reproducibility and a strong manuscript.

The latter two ranges are conditional targets, not established future outcomes.

The advisor's requirement for a long paper is clear. We should work toward that requirement without inflating the current scientific evidence.

# **Part XIII — Final long-paper strategy**

## **47. What the completed paper should ideally establish**

If Phase 2 succeeds, our contribution will no longer be merely a specialized speculative scheduling solver.

The central scientific structure would be:

**Physical contingent scheduling problem**

**Mandatory observation normalization**

Derive information from physical execution

**Separation-tail deadline characterization**

Determine unavoidable irreversible acquisitions

**Least-commitment normal form**

Reduce policy optimization to contingent deadline selection

**Tractability theory**

Polynomial robust objectives and hard expected/chance objectives

**Information-budget theory**

Critical caps, expenditure and physical information boundaries

**Original-instance structural certificates**

Independently validated scheduling evidence and practical applicability

This is a coherent sequence of related theoretical results.

It is not a collection of unrelated optimization improvements.

## **48. What I would consider sufficient scientific progress**

For the long-paper objective, the most convincing Phase 2 outcome would be:

| Contribution                        | Required evidence                                         |
| ----------------------------------- | --------------------------------------------------------- |
| Observe-early theorem               | Complete proof and independent flexible-policy validation |
| Commit-late theorem                 | Preserve Phase 1 exactness under the normalized reduction |
| Timing-information support          | Correct completion and survival semantics                 |
| Event boundary                      | Explicit theorem and counterexamples                      |
| Robust optimization                 | Independent direct physical exact comparisons             |
| Chance-constrained hardness         | Correct reduction and mechanized validation               |
| Information-budget characterization | Exact critical-budget and physical-floor results          |
| Historical relevance                | Verified original-instance certificates                   |
| Benchmark diversity                 | Fresh, structurally demanding populations                 |
| Originality                         | Precise closest-formulation comparison                    |

A production speedup or actual visual-agent accuracy improvement is not required for this particular theoretical contribution.

Those earlier results should motivate the problem, not define the paper's central claims.

# **49. Final decision**

**Proceed with the reviewer's observe-early, commit-late methodology, incorporating the mathematical corrections identified above.**

I consider this the strongest available direction that preserves the current PARSEC-VL research and uses the two remaining cycles effectively.

The reviewer has improved our plan by introducing:

- A unifying normal-form theorem.
- An objective-dependent complexity dichotomy.
- Chance-constrained hardness.
- Observable-release information-budget characterization.
- Formal historical translation conditions.
- A more focused benchmark program.

My own analysis adds the following necessary corrections.

| Finding                                                                        | Required Phase 2 action                                           |
| ------------------------------------------------------------------------------ | ----------------------------------------------------------------- |
| Survival information is not always a local dispatch event                      | Separate timed, information-event and local-event theories        |
| Backbone releases can accidentally prohibit speculation                        | Preserve early authorization and adoption semantics               |
| Observable releases can convey additional information                          | Include them in the effective history                             |
| Infinite separation changes the mandatory-only baseline                        | Correct permanent acquisition accounting                          |
| Shared solver reductions weaken reference independence                         | Add a direct flexible physical reference                          |
| Arbitrary continuous objectives do not imply strongly polynomial algorithms    | Restrict primary complexity claims to encoded rational objectives |
| Complete budget-frontier maintenance has additional complexity                 | Prove its own data-structure bound                                |
| Chance-constrained reduction needs physical-probe and start-time corrections   | Implement the corrected CLIQUE construction                       |
| Original translation needs a dominance mapping, not literal dispatch inclusion | Formalize normalization before lower-bound certification          |
| Capacity-repair timeouts are not successful repairs                            | Preserve separate scientific dispositions                         |

These are not reasons to abandon the methodology.

They are the kinds of precise theoretical corrections that can make the final research substantially more defensible.

**My recommendation is that Phase 2 establish the corrected normal form, the objective-dependent complexity results, and the original-instance certification theorem together.** Phase 3 should then concentrate on whichever of these remains weakest.

I have independently verified the diagnostic archive's internal checksums and raw numerical summaries in this review. The newly identified counterexample and corrected hardness construction are mathematical analyses, not freshly executed repository tests. Human proof approval, full originality review, and implementation of the new theorems remain outstanding.

I have deliberately focused this response on evaluating the reviewer and deciding the research direction rather than generating another full coding-agent prompt immediately. The next implementation specification should incorporate these corrections rather than simply forwarding the reviewer's Section 7 unchanged.

This is the research direction I would now pursue for the ICAPS long paper.