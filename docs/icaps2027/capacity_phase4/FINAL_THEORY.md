# Final theory (Phase 4 consolidation)

This document gives the final statements and proofs. The authoritative status of every result is in
`FINAL_THEOREM_REGISTER.md`. Notation follows `FINAL_NOTATION.md` and assumptions follow
`FINAL_ASSUMPTION_LEDGER.md`.

No result here has been reviewed by a human mathematician. **Status: HUMAN_REVIEW_PENDING.**

The theory has two regimes, and they must not be conflated.

- **Exact regime (capacity-free; NF, T1, LA, MB).** Ample renewable capacity and the timed contract. Here the greatest
  table, the least paid sets and the minimum budgets are *characterizations*: they are both necessary and sufficient.
- **Finite-capacity regime (C2, T3.1–T3.8).** Shared renewable pools. The results transfer only the *necessary*
  direction, as valid deductions and lower bounds. Nothing here claims exact finite-capacity scheduling.

---

## NF — observe-early, commit-late normal form (reaudited) {#nf}

**Statement.** Assume the capacity-free timed contract:

- the mandatory backbone H is common to all worlds and predecessor-closed;
- backbone durations and outcomes are start-independent;
- backbone releases are invariant dates or public announcements;
- residual data are world-invariant;
- discretionary identities are noninformative;
- obligations are guard-consistent;
- every residual has a mandatory predecessor closure;
- each identity is executed physically at most once;
- charges are irreversible and nonnegative;
- renewable capacity is ample.

Then every feasible policy π has a normalized policy π^NF with T_w^NF ≤ T_w^π and P_w^NF ⊆ P_w^π in every world w.

**Proof (reaudited).** The proof follows `progressive_phase2/NORMAL_FORM_PROOF.md`, step by step.

1. *Early backbone.* Run H at S_i = max(r_i, max_{j≺i} C_j). A topological induction shows S_i is weakly earlier
   than in any legal policy. The controller is causal because it reacts only to releases and completions.
2. *Virtual emulation.* Simulate π on its virtual clock. A virtual backbone job started at s ≤ t is queried at
   the physical time S_i + t − s ≤ t. Because data are start-independent, this yields exactly the same completion,
   outcome, elapsed duration and survival information.
3. *Guard-safe omission.* A residual job is kept iff its guard still permits it and its physical predecessors were
   kept. World-required jobs have true guards and required parents, so by induction they all survive. An omitted job
   is noninformative, so omission removes no information. Advanced positive guard or adoption proof only moves
   eligibility earlier.
4. *Paid sets.* Every survivor was paid by π, so P_w^NF ⊆ P_w^π. Kept residual jobs keep their original physical
   starts, so evidence-ready completions do not increase.
5. *Commit late.* Apply the greatest residual table (T1) at D = T(π). Each finite latest start had a finite start
   in the retained schedule, so the paid-set inclusion persists.

**Where it fails under finite capacity.** The failure is in step 2. Moving backbone observations earlier while
keeping the original residual starts can put an observation into a pool that the residual schedule occupies at that
time. The verified unit-pool witness shows this: a one-tick observation sharing a unit pool with a 5 + 5 critical
chain raises completion from 10 to 11.

NF is therefore a capacity-free theorem only. Its only use in the finite-capacity regime is through the relaxation
argument of C2.

**Other boundaries.**
- Guarded informative actions: expected time 5 → 11/2.
- Start-dependent outcomes.
- Strict local replay: 11 vs 23/2.

---

## T1 — greatest deadline table {#t1}

For a required incidence (w, o), let ℓ_w(o) be the longest required-path duration starting at o, and let
x_w(o) = D_w − ℓ_w(o). Define

  q_{v,o}(D) = min { x_w(o) : o ∈ M_w, x_w(o) < δ(w, v) },   with min ∅ = +∞.

Here δ(w, v) is the first-distinction date of the normalized (earliest) backbone, and δ = +∞ when w and v are
permanently indistinguishable.

**Statement.** q(D) is the componentwise greatest start table of the normalized residual problem that meets D.
Every finite entry is a necessary presence. The table meets D iff D dominates the release floor, with equality
allowed.

**Proof.**

*Necessity.* In any normalized policy meeting D, o must start in w by x_w(o), because the tail ℓ_w(o) follows it.
If x_w(o) < δ(w, v), then at that time w and v have identical histories. Decisions are nonanticipative and
observation precedes dispatch, so o has started in v at the same time.

*Greatest.* Starting every forced incidence exactly at its minimum, and nothing else, respects precedence. This is
by the tail recursion: a parent's x is at most its child's x minus the parent's duration. It also respects
nonanticipativity, because worlds sharing a history at time x receive identical forced sets: the condition
x < δ(w, v) is evaluated on the active subtree.

*At equality.* When x = δ, the worlds are already distinguished. Observation precedes dispatch, so the launch may
differ: it is not forced. This is why the condition is strict.

*Release floor.* The floor collects every world in the block at x whose release is later than x, delayed by its
tail. The aggregation by clipped sibling maxima is in `progressive_phase3/TREE_DEADLINE_AND_FLOOR_PROOFS.md`. ∎

The greatest start table is not the earliest realization; the two must be kept distinct.

## LA — least acquisitions {#la}

P_v^D := M_v ∪ {o : q_{v,o}(D) < ∞}.

**Statement.** For every policy π meeting D, P_v^D ⊆ P_v^π.

**Proof.** By NF, π has a normalized policy π′ with P′ ⊆ P^π and T′ ≤ T^π ≤ D. By the necessity part of T1
applied to π′, every finite entry of q(D) is launched in v by π′. So P_v^D ⊆ P_v^{π′} ⊆ P_v^π. ∎

## MB — minimum sufficient budgets {#mb}

**Statement.** If D is feasible, then B_j^min(D) = max_v c_j(P_v^D) for every charge coordinate j. All
coordinates are attained simultaneously by one policy: the greatest-table policy.

**Proof.**

*Necessity.* Charges are nonnegative and P_v^D ⊆ P_v^π (LA), so c_j(P_v^π) ≥ c_j(P_v^D) in every world.

*Sufficiency.* The greatest-table policy pays exactly P_v^D in world v:
- it launches only mandatory and forced identities;
- each physical identity is paid once per world, so there is no double counting;
- it meets D exactly when D dominates the floor (T1).

Each coordinate is maximized independently over worlds, so different coordinates may be maximized by different
worlds. ∎

## C2 — original start transfer (publication-critical) {#c2}

**Statement.** Suppose q_{v,o}(D) = x < ∞. Then every ORIGINAL policy π meeting D acquires o in v and starts it no
later than x. This holds even with finite renewable capacity and observations delayed by contention.

**Proof.** Let x = x_w(o) with o ∈ M_w and x < δ(w, v), where δ is computed on the earliest (normalized)
backbone.

1. In π, o starts in w no later than x, because of its tail and D_w.
2. Every backbone observation h completes in π no earlier than its earliest completion. This holds by induction on
   the backbone DAG: releases are invariant, durations are positive and start-independent, and capacity contention
   only delays. Hence the first distinction satisfies δ^π(w, v) ≥ δ(w, v) > x.
3. By time x, therefore, w and v have identical histories in π. Decisions are nonanticipative and observation
   precedes dispatch, so π launches o in v at the same time, s_{v,o} = s_{w,o} ≤ x.

Capacity appears nowhere except in step 2, where it can only delay observations. So the transfer is a valid
necessary condition under finite capacity. ∎

Delayed observations make forcing *more* likely (δ^π ≥ δ). The normalized-versus-actual distinction affects only
sufficiency, which is not claimed in the finite-capacity regime.

---

## T3.2 — conditioned separation {#t32}

**Statement.** Let π be an original policy meeting D, and let E_{w,h} be valid earliest-start facts for backbone
observation h in world w. Then

  δ^π(w, v) ≥ min_{h ∈ H_{wv}} [ max(E_{w,h}, E_{v,h}) + min(p_w(h), p_v(h)) ],

where H_{wv} is the set of backbone observations whose (duration, outcome) differ between w and v. The bound is
strict when every chosen earliest fact is strict. It is +∞ when H_{wv} = ∅.

**Proof.** Before the first distinction, w and v have identical histories, so π makes identical decisions in both
worlds:
- by A2, only backbone identities are informative;
- by A3, data are start-independent;
- by A4, releases are world-invariant, so release dates reveal nothing.

A distinction can only be observed through some h ∈ H_{wv}, and h must be launched before the distinction, at a
common start s. Since s is a start of h in both worlds, s ≥ max(E_{w,h}, E_{v,h}).

- If the durations differ, the difference is first observable when the shorter execution completes while the other
  survives, at s + min(p_w, p_v).
- If only the outcomes differ, the durations are equal and the difference is observable at completion,
  s + p_w = s + min(p_w, p_v).

Durations are positive (A7, now enforced), so the observation strictly follows the launch.

Every distinguishing channel is in H_{wv}. The omitted-channel control is SAT, which shows that dropping any channel
over-claims. ∎

**Change from Phase 3.** The zero-duration discussion is removed. A7 is enforced by `validate()` and by the
independent guard, so zero durations are outside the theorem.

## T3.4 — resource-induced acquisition forcing {#t34}

**Statement.** Suppose:
- o is necessarily present in v (MANDATORY, or a previously proved PRESENT fact) with s_{v,o} ≤ x in every policy
  meeting D (a valid LATEST fact);
- δ(w, v) ≥ d in every such policy (a valid SEP fact);
- x < d, or x ≤ d when the SEP fact is strict.

Then every original policy meeting D executes o in w with s_{w,o} ≤ x. If o is illegal in w, no policy meets D.

**Proof.** In any policy meeting D, o starts in v at time s ≤ x < d ≤ δ^π(w, v). So w and v are not yet
distinguished at s, and nonanticipativity launches o in w at s.

If the separation premise is only non-strict (δ ≥ d) and x = d, a world-specific launch exactly at the distinction
date is legal, because observation precedes dispatch. The Phase 4 equality-sensitive control confirms this: the
weakened premise q ≤ d is SAT on a minimal structure, while the strict V14 is UNSAT.

An illegal o would have to be launched in w, which is a contradiction. ∎

*Source presence.* The premise needs a *proved* presence. A FORCE-derived PRESENT fact in v can serve as a premise,
because it holds in every policy meeting D. A merely conditional timing fact cannot (see C-14).

## T3.5 — iterative soundness (repaired) {#t35}

**Statement.** Every fact accepted by the repaired checker holds for every original policy meeting the conditioning
deadlines. Here "repaired" means every rule with the premises of `CERTIFICATE_PROOF_OBLIGATIONS.md`, and in
particular DEADLINE only on M_w (C-13).

**Proof.** Induction over the id-ordered acyclic proof DAG. Each rule's conclusion follows from its premises and the
original data by the obligation listed in the matrix.

- *DEADLINE.* D_w bounds the evidence-ready completion of M_w only. A present optional or speculative identity may
  continue past D_w. The SMT check `deadline-requires-mandatory` is SAT on W03, so without o ∈ M_w the rule is false.

Premises have smaller ids, so circular support is impossible. ∎

## T3.6 — convergence (restricted) {#t36}

**Proved.** PRESENT and ORDER facts are only ever added, never retracted. So there are at most N·m presence changes
and N²·m order changes. Each round either adds a boolean fact, strictly tightens a value, or stops. The engine stops
at the round cap (20) with a sound fact set (T3.5).

**Not claimed.** Numeric values could tighten through an unbounded sequence. The independent planner noted that the
lattice argument did not account for:
- arbitrary releases;
- identities without finite windows;
- all-infinite deadlines;
- infinite separations;
- SHAVE values.

No global finite value bound is proved. The paper needs only sound bounded-round propagation. Empirically, at most 6
rounds were used.

## T3.7 — parametric implications {#t37}

Fix a positive ray d ≥ 0 and a certified interval I = [0, hi) (or [0, hi] when closed is proved). Every side
condition of a proof cone is affine in t. A fact holds throughout I if:
- each strict side condition holds at both endpoints, at the right endpoint only up to an open limit unless closed;
- each non-strict condition holds at both endpoints.

Point-only energetic steps are accepted only at t = 0.

**Cut conversion.** Let θ_w = D_w + hi·d_w on the core coordinates. Suppose an original policy has T_w < θ_w
(≤ θ_w when closed) for all core w. Then some t ∈ I satisfies T_w ≤ D_w + t·d_w on the core. The cone reads only
core deadline coordinates, so the conclusion holds for that policy.

When d_w = 0, the cut uses the same strict flag, which only strengthens the premise and so weakens the cut. ∎

## T3.8 — expected master validity {#t38}

**Statement.** Map an original feasible policy π to the point (T_w = T_w^π, z_w = P_w^π). The master contains
floors, VALID conflicts and VALID implications, where implications come only from PRESENT and INFEASIBLE
certificates (C-14).

The candidate thresholds (value plus open/closed flag) are exactly the cell representatives of the arrangement of
all cut thresholds. So the largest candidate below T^π lies in the same cell, and every conflict and every
implication premise evaluates identically there.

At that snapped point:
- the master's z = mandatory ∪ implied ⊆ P^π;
- charges are nonnegative;
- probability masses are exact rationals.

Hence the master objective is at most the original objective, and X7, X8, X9 ≤ OPT. Delays are counted once, through
T_w, and purchases once, through z_w. ∎

**Remark.** The master optimum is the optimum of a relaxation. It is not original optimality.

## Theorem P (supplementary)

Phase 2 established a finite candidate set {t0} ∪ Θ ∪ Ω ∪ Z and root attainment for the normalized windows
relaxation with heterogeneous positive rays, together with weighted and lexicographic scalar optima. The proof is in
`capacity_phase2/PARAMETRIC_CANDIDATE_PROOF.md`.

Phase 4 rechecks:
- the true param-063 root 88/21, in the `repair_scalar` stage;
- rejection of the forged 13/3 certificate (C-1 regression);
- that all interval-exclusion items need a sufficient argument.

Scope must stay separate:
- ordinary energetic reasoning (established);
- uniform-shift parametric bounds (Carlier–Jouglet–Sahli 2024);
- information-dependent presence plus heterogeneous rays (new);
- exact *relaxation* optimization, which is not exact original scheduling.

## Complexity (supplementary)

The inherited results were re-read for encoding lengths, rational arithmetic and reduction directions. No defect was
found, and they were not re-proved in Phase 4. Polynomial fixed-query propagation is *not* polynomial expected
optimization: the master is exponential in m.

## Closedness — open

The upward-closure and positive-ray attainment argument of Phase 2 applies to the scalar relaxation along one ray.
Phase 4 did not establish that it extends to the multidimensional region of the Phase 3 relaxation. Closedness is
therefore **unresolved**. No statement relies on it, and brackets keep the status CERTIFIED_RATIONAL_BRACKET.
