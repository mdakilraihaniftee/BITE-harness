---
title: "When Contention Delays Information: Exact Acquisition Structure and Certified Purchase Deductions for Deadline-Constrained Scheduling under Progressive Information"
author: "Anonymous submission"
---

<!-- DRAFT for the human authors. Not approved; not submitted. Every number is bound to R4/FINAL_CLAIMS.json.
     Proofs: HUMAN_REVIEW_PENDING. Citations marked [verify] must be checked against the publisher record. -->

# Abstract

In scheduling under progressive information, a planner pays irreversibly for operations whose results reveal the current scenario. Later decisions may differ only once two scenarios have been distinguished. We study deadline-constrained problems of this kind with shared acquisition budgets and renewable resources.

For ample capacity, we give an exact acquisition structure:

- an observe-early, commit-late normal form;
- a closed-form greatest deadline table;
- the least set of identities that every feasible policy must pay for;
- simultaneously attainable minimum budgets.

Under finite capacity these characterizations become necessary conditions. We show that resource contention can *delay* the date at which scenarios become distinguishable, and that the delay can *force* additional irreversible purchases. We derive certified, parametric acquisition implications and conflicts, and a master problem whose optimum is a valid lower bound on the expected objective.

On 318 generated models with exact original optima, a capacity-relaxation bound leaves 106 gaps. Capacity-conditioned cuts close or materially reduce 68 of them; combined with generic scenario grouping, the count is 88. Finite-capacity results are lower bounds, not exact optimization.

# 1 Introduction

Many planning problems interleave *acquiring information* with *committing resources*:

- diagnostic pipelines that run tests before choosing a treatment;
- inspection before repair;
- perception queries before an agent commits to an action plan.

Two features make these problems hard.

- **Irreversible charges.** An operation, once launched, has to be paid for, even if later evidence shows it was unnecessary.
- **Nonanticipativity.** The planner can act differently in two scenarios only after it has *observed* something that distinguishes them.

Under deadlines, these features interact. An operation that must start before the scenarios can be told apart has to be started, and paid for, in all of them.

This paper studies what happens when the observations themselves compete for **finite renewable resources**. Contention delays an observation. Delaying the observation delays the moment the planner learns which scenario it is in. That delay can force purchases that would be unnecessary with ample capacity.

Figure 1 shows the effect on a three-operation instance (W01):

- the earliest separation of scenarios A and B moves from 1 to 3;
- an extra identity K must be bought in scenario B;
- the optimal trade-off between expected time and charge changes regime at λ = 1/2.

**Two regimes.** We are explicit about what is exact.

- *Capacity-free regime.* We characterize the acquisition structure exactly (Section 3).
- *Finite-capacity regime.* Everything we derive is a **valid necessary deduction or lower bound** (Sections 4–5). We do not claim exact finite-capacity or exact expected optimization.

**Contributions.**

- **C1 (exact capacity-free structure).** Observe-early/commit-late normal form (NF); a closed-form greatest deadline table (T1); least acquisitions (LA); and minimum shared budgets attained simultaneously (MB).
- **C2 (transfer).** Each capacity-free table entry remains a necessary start bound and acquisition for original policies under finite capacity (Lemma C2).
- **C3 (capacity-conditioned information).**
  - A resource-conditioned separation bound (T3.2).
  - Resource-induced acquisition forcing, with the strict inequality shown to be necessary (T3.4).
  - Certified parametric implications and conflicts, and an expected-objective master whose optimum is a valid lower bound (T3.8). We prove soundness relative to a documented rule set, and identify exactly which certificates may become cuts.

The evaluation (Section 6) validates every bound against exact original optima and isolates the mechanism. It also reports where the mechanism does not help.

# 2 Model

**Worlds and identities.**
- A finite set W of worlds (scenarios), with rational masses p_w > 0.
- A set N of identities (operations). An identity o has, in world w, a positive duration p_w(o) (assumption A7), a release r_w(o), demands a_{o,r} on renewable pools r of capacity k_r, and an irreversible vector charge c(o) ≥ 0.

**Obligations.**
- A mandatory common backbone H of observations; the outcome and duration of each observation may differ by world.
- Each world w has a mandatory evidence set M_w ⊇ H. Its evidence-ready time is T_w = max_{o∈M_w}(s_{w,o} + p_w(o)).

**Policies.**
- A policy is nonanticipative: until the first date δ^π(w, v) at which w and v are distinguished by an observed completion, duration or outcome, it takes identical decisions in w and v.
- Observation precedes dispatch at equal times.
- P_w^π is the set of identities the policy launches, and therefore pays for, in w.
- A deadline vector D is met if T_w ≤ D_w for all w.

**Objective.** Expected objective E[T] + λ·E[c(P)]; a robust variant uses max_w T_w.

Notation is summarized in the supplement (FINAL_NOTATION).

# 3 Exact acquisition structure (ample capacity)

Throughout this section capacity is ample and the timed contract holds (supplement, assumptions A1–A7).

**Theorem NF (observe-early, commit-late).** Every feasible policy π has a normalized policy π^NF that satisfies T_w^{NF} ≤ T_w^π and P_w^{NF} ⊆ P_w^π in every world.

*Sketch.*
1. Run the backbone as early as releases and precedence allow, and emulate π on a virtual clock. Durations are start-independent, so the virtual run observes exactly what π observes.
2. Omit discretionary work only when its guard is no longer enabled.
3. Commit every residual launch as late as the greatest table allows.

Finite capacity breaks step 1. Moving an observation earlier can collide with residual work: a unit-pool instance raises completion from 10 to 11. NF is therefore used under capacity only through relaxation (Lemma C2).

**Theorem T1 (greatest deadline table).** Let ℓ_w(o) be the required tail of o in w, x_w(o) = D_w − ℓ_w(o), and δ(w, v) the first-distinction date of the earliest backbone. Define

$$q_{v,o}(D) = \min\{x_w(o) : o \in M_w,\ x_w(o) < \delta(w,v)\} \quad (\min\emptyset = +\infty).$$

Then q(D) is the componentwise greatest start table meeting D, and every finite entry is a necessary launch. At x = δ observation precedes dispatch, so the launch is not forced; this is why the inequality is strict.

T1 is the closed form of latest-start propagation for conditional temporal networks (Hunsberger, Posenato, and Combi 2015; Comin and Rizzi 2015), specialized to presence that is *chosen*. We credit it as an integration.

**Theorem LA (least acquisitions).** For every policy π meeting D, P_v^D := M_v ∪ {o : q_{v,o}(D) < ∞} ⊆ P_v^π.

**Theorem MB (minimum shared budgets).** B_j^{min}(D) = max_v c_j(P_v^D) for every coordinate j. The greatest-table policy attains all coordinates simultaneously.

# 4 Finite capacity: transfer, separation and forcing

**Lemma C2 (transfer).** If q_{v,o}(D) = x < ∞, every original policy meeting D, under finite renewable capacity, acquires o in v and starts it by x.

*Proof idea.* Capacity can only delay observations, so δ^π ≥ δ. The forcing argument of T1 then applies verbatim.

C2 is a necessary condition, not a characterization. Under contention the true separation can be much later than δ, and we exploit that next.

**Theorem T3.2 (capacity-conditioned separation).** Let E_{w,h} be valid earliest starts of observation h, derived from resource orders under D. Let H_{wv} be the set of observations whose (duration, outcome) differ between w and v. Every original policy meeting D satisfies

$$\delta^\pi(w,v) \ge \min_{h\in H_{wv}} \big[\max(E_{w,h},E_{v,h}) + \min(p_w(h),p_v(h))\big].$$

The difference-set form is the durational analogue of the conditional-temporal-network characterization (Comin and Rizzi 2015). What is new is that the start bounds E are conditioned on resources.

**Theorem T3.4 (resource-induced acquisition forcing).** Suppose o is necessarily present in v with s_{v,o} ≤ x in every policy meeting D, and δ(w, v) ≥ d with **x < d**. Then every original policy meeting D executes o in w by x. If o is illegal in w, D is infeasible.

The logical step is the conditional nonanticipativity disjunction (Goel and Grossmann 2006) applied once a separation bound is known. Our contribution is the resource-conditioned trigger. The strict inequality is necessary: with x = d a world-specific launch at the distinction date is legal (an SMT control confirms this).

**Propagation.** An engine alternates four kinds of deduction to a bounded fixpoint:

- resource orders (detectable precedence; Vilím, Barták, and Čepek 2005);
- conditioned earliest and latest starts;
- separation bounds;
- forcing.

Each derived fact carries a proof DAG.

Soundness of the checker (T3.5, T4.1) holds relative to a documented rule set. One rule, DEADLINE, is restricted to mandatory identities: a paid optional identity may legitimately run past the deadline.

# 5 Certified cuts and the expected master

The engine is run at a deadline point D. A fact whose proof cone reads only some deadline coordinates (its *core*) and whose side conditions are affine along a ray D + t·d holds on a certified interval [0, hi) (T3.7). Two kinds of fact become master cuts:

- **implications**: (T_w < θ_w on the core) ⇒ z_{v,o} = 1;
- **conflicts**: no point below all core thresholds is feasible.

**Only presence (PRESENT) and infeasibility certificates are converted** (T4.2). A genuine certificate for a *conditional earliest start* does not imply a purchase. Converting it would produce an invalid bound: 13/2 on an instance whose optimum is 11/2.

```
Algorithm 1  Certified cut loop (expected master)
  input: model, floors, normalized implications I0, relaxation conflicts C0
  C <- C0 ; I <- I0
  repeat
     (T*, z*) <- solve master: min sum_w p_w (T_w + lambda c(z_w))
                 s.t. floors, conflicts C, implications I      // exact rationals
     run conditioned engine at D = T*                          // levels A..E
     for each derived PRESENT / INFEASIBLE fact f:
         cert <- proof DAG of f; verify(cert)                  // independent checker
         cut  <- from_certificate(cert)                        // scope, query, core, target checked
         add cut to C or I if violated by (T*, z*)
  until no violated cut or budget exhausted
  return master value (a valid lower bound by T3.8)
```

**Theorem T3.8 (master validity).** Every original feasible policy maps to a master point satisfying all validated cuts. Hence the master optimum is at most OPT.

The proof snaps T^π to the candidate threshold of its cell. Every cut premise evaluates identically there, and the implied acquisitions are a subset of P^π.

# 6 Evaluation

**Setup.**
- Three preregistered confirmatory populations: tiny, interaction and broad, 318 evaluated models with exact original expected optima from an exact policy-search reference.
- Strict-below SMT checks: for every model, a z3 query asks whether any original policy lies strictly below the claimed optimum. All 636 queries (expected and robust) are UNSAT.
- Exact rational arithmetic throughout.
- CPU-only, single-threaded workers; time limits as preregistered.
- Hardware and software versions are reported in the supplement.

**Arms.**
- X6: the strongest capacity-relaxation bound from prior work.
- X7: the master with normalized (capacity-free) implications only.
- X9 = LE: the master with capacity-conditioned engine cuts.
- X10: generic scenario grouping (Sandıkçı, Kong, and Schaefer 2013).
- X11 = max(X6, X9, X10).
- B4: deadline-only pairwise coupling.

A gap is *materially reduced* if at least 50 % of X6's gap to OPT is closed.

**Table 1. Confirmatory populations (106 gaps among 318 models).**

| Arm | closed or materially reduced | closed |
|---|---|---|
| X7 (normalized implications) | 29 | 24 |
| X9 = LE (capacity-conditioned) | 68 | 50 |
| X11 (adds scenario grouping) | 88 | 74 |

By cohort:
- *sampled* models (124; 13 gaps): X7 closes 10, and X9 and X11 close all 13;
- *structured* models (194; 93 gaps): X11 closes 61 and closes or materially reduces 75.

The 318 records are **313 numerically distinct configurations and 183 labelled structural signatures**, not 318 distinct graphs.

**Table 2. Comparators on the 165 models with three or more worlds.**

| Comparison | LE stronger | LE weaker |
|---|---|---|
| LE vs X10 (scenario grouping) | 20 | 30 |
| LE vs B4 (pairwise coupling) | 28 | 14 |

**Validity.** No bound exceeds an exact optimum. Across the confirmatory populations:
- 1157 certificates were verified by the independent checker, and 0 were rejected;
- 479 engine cuts were confirmed semantically by exact-reference slack queries, and 0 were invalid.

**Retrospective gaps (Table 3).** Of the 29 gaps left by the previous best method and classed substantive, X11 closes 20, reduces 1 and leaves 7 unchanged; the remaining case is a $10^{-18}$ floating-point residual of the old relaxation rather than a substantive gap. Closures by the structural mechanism are concentrated in one structural family.

**Where it does not help.**
- No improvement over the strongest earlier bounds on 96 PSPLIB j30-derived overlays (22 improve the root relaxation).
- On 57 archived instances with open intervals, a single non-material lower-bound improvement and no closure.
- Exact search is as fast as, or faster than, the bounding pipeline on tiny models.

**Robustness of the evidence.** An adversarial suite of 70 semantic certificate corruptions is entirely rejected, while 18 genuine controls are accepted. Bounded symbolic verification on 24 structures gives 201 theorem queries UNSAT; this is evidence, not proof.

# 7 Related work

**Decision-dependent uncertainty.** Stochastic programs in which decisions determine the timing of information (Jonsbråten, Wets, and Woodruff 1998; Goel and Grossmann 2006) use conditional nonanticipativity. Later work reduces the set of such constraints (Boland et al. 2016; Apap and Grossmann 2017). Resource-constrained testing under endogenous uncertainty (Colvin and Maravelias 2008, 2010) is the closest model; we could consult it only through abstracts. Our separation bound and forcing rule make explicit consequences that such MILP formulations contain only implicitly.

**Conditional temporal networks.** Dynamic consistency of CSTNs and their extensions (Hunsberger, Posenato, and Combi 2015; Comin and Rizzi 2015; Cairo et al. 2017) characterizes nonanticipative timing. There, presence is fixed by labels, and there are no costs and no cumulative capacity.

**Scheduling with optional activities.** Conditional intervals (Laborie and Rogerie 2008) and optional-activity filtering (Vilím, Barták, and Čepek 2005) provide the propagation machinery we reuse.

**Bounds and decomposition.** Logic-based Benders decomposition (Hooker and Ottosson 2003; Elçi and Hooker 2022) and scenario grouping (Sandıkçı, Kong, and Schaefer 2013) are established techniques. Our cut *content* (information-derived cross-world implications) and certificate format are what differ. Parametric energetic bounds for uniform shifts are known (Carlier, Jouglet, and Sahli 2024).

# 8 Conclusion and limitations

With ample capacity, irreversible acquisition under progressive information has an exact structure. Under finite capacity, that structure survives as necessary conditions. Contention adds a new effect: it delays information, and the delay forces purchases. Certified deductions of this kind strengthen expected-objective lower bounds substantially on generated models.

They do **not** give exact finite-capacity optimization, and they are not complete. Seven retrospective gaps remain unchanged, and generic scenario grouping is stronger on 30 of 165 models. No gain appeared on external benchmarks. Certificate soundness is relative to the documented rule set.

<!-- Before submission: (1) human review of NF, T1, LA, MB, C2, T3.2, T3.4, T3.8 (HUMAN_PROOF_REVIEW_PACKET.md);
     (2) read Colvin & Maravelias in full; (3) verify every citation; (4) fit 8 pages in the AAAI-27 kit. -->
