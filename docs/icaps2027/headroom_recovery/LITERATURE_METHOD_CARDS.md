# Literature Method Cards: Headroom Recovery / Track D (Alternative Fulfillment Routes)

Compiled 2026-11-30. Scope: (1) a faithful specification of the INTENT admission rule, (2) method cards for
the closest prior work on recovery certificates, (3) a novelty decision, and (4) the ICAPS 2027 CFP facts.

How to read the access labels:
- FULL TEXT REVIEWED: I read the full text of the version cited.
- PARTIAL TEXT REVIEWED: I read part of the text, or a different version (preprint or working paper) from the published one.
- FULL TEXT UNAVAILABLE: I saw only the abstract or bibliographic records.

Section, theorem and equation identifiers are given only when I saw them in the text I read. A "[secondary]" tag
marks bibliographic data taken from index or search records rather than from the publisher page.

Our problem in one line (used in every "Differences" item below): DAG tool operations with renewable pools and
worker capacity; each dispatch is an irreversible nonrenewable charge against global and per-actor budgets; a
finite world set W is narrowed by probe operations; speculative dispatch is allowed; completed operations are
reusable by identity; requirements may be met by alternative routes. Goal: maintain a verified nonanticipative
recovery policy (a strong contingent AND-OR solution) and reuse or repair it after each admission and observation.

---

## 1. INTENT: exact admission rule and risk parameter

**Reference.** H. Liu, C. Tian, N. An, Z. Wang, P. Lu, C. Yu, Q. Qi. "Budget-Constrained Agentic Large Language
Models: Intention-Based Planning for Costly Tool Use." arXiv:2602.11541v1 [cs.AI], 12 Feb 2026.
https://arxiv.org/html/2602.11541v1 . The HTML keyword line reads "Machine Learning, ICML". The venue is not stated.
**Access.** FULL TEXT REVIEWED (arXiv HTML v1, including Appendices A–E).

**Section map.** §2.4 Task Formulation; §3.1 Language World Model; §3.2 Monte Carlo Oracle (MCO); §3.3
Intention-Based Oracle (INTENT); App. A.2 Additional Mechanisms; App. A.3 Algorithms 1–3; App. B.2
hyperparameters; App. D.1 and D.3 ablations and sensitivity. **No equation in §3.3 is numbered.** Cite by section
and algorithm (Algorithm 3), not by equation number.

**Hard constraint (§2.4), verbatim:** "R(τ) = J(a_K, q) · 𝕀(∑_{t=1}^{K} Cost(a_t) ≤ B), where 𝕀(·) is an
indicator function enforcing a hard budget constraint."

**Projected future cost (§3.3).**
1. *Ideal Trajectory Simulation.* Starting at the current step t, the paper builds τ̃* "by explicitly forcing the
   conditional generator to satisfy the intention (z_k = 1) at every subsequent step k ≥ t". The agent policy keeps
   proposing actions on this simulated history until it proposes Answer. The result is one deterministic, success-only
   path, and it covers only the remaining steps. Cost already spent is not included; it is reflected in B_t.
2. *Geometric Cost Calibration*, verbatim: "By modeling the number of trials as a geometric distribution with a
   constant initial success probability ρ̃_k (ignoring potential information gain during retries), we derive an
   upper bound for the expected cost of each step c̃_k = Cost(a_k)/ρ̃_k."
3. ρ̃_k = 𝒲_ρ(z = 1 | r_k, T_k, u_k) comes from the "Intention Predictor". This is a Qwen3-0.6B-Embedding model
   with a classification head, trained with cross-entropy on whether a call meets the agent's stated intention, then
   calibrated with post-hoc temperature scaling (App. A.1). ρ̃ is not a probability over environment worlds.

**Admission rule (§3.3), verbatim:** "The Oracle accepts the proposed action a_t if it is immediately affordable
(Cost(a_t) ≤ B_t) and the risk-adjusted total cost remains within limits, i.e, γ ∑_{ã_k ∈ τ̃*} c̃_k ≤ B_t."
In Algorithm 3: "If Cost(a_t) ≤ B_t and γ·σ ≤ B_t", where σ is the "Total Expected Cost σ ← 0 … σ ← σ + c̃_k".
The loop starts at k ← t, so σ includes the proposed action a_t itself. B_t is the remaining budget: Algorithm 1
initializes B_t ← B and charges Cost(a_t) on execution.

**Risk parameter: exact semantics.**
- Name and symbol: "risk preference parameter γ" (§3.3); "Global: Risk Factor γ" (Algorithm 3).
- What it multiplies: a **scalar multiplier on the projected remaining expected cost** σ = ∑_{k≥t} Cost(a_k)/ρ̃_k,
  summed along the single ideal path. It is **not** a variance term, a quantile, or a chance-constraint level.
- Paper's interpretation, verbatim: "γ serves as a discount factor on our pessimistic estimate, allowing the system
  to balance between strict safety (γ ≥ 1) and aggressive goal-seeking (γ < 1)."
- Default, verbatim from App. B.2: "Across all experiments, we fix the risk preference parameter γ = 0.5 and the
  rejection tolerance δ = 0.1. No task-specific hyperparameter tuning is performed." The default is therefore on
  the *aggressive* side.
- Sensitivity (App. D.3, Figure 7, no numeric table): "a broad sweet spot at intermediate values of γ (e.g.,
  γ ≈ 0.5–0.7)". As γ rises, average cost falls and pass rate falls.
- δ is named inconsistently. Algorithm 3 calls it "Blacklist Threshold δ" and App. B.2 calls it "rejection tolerance
  δ = 0.1". Its only use is that if ρ̃_k < δ, tool T_k is permanently removed from the market for that task (App. A.2).
- Ablation (App. D.1): "Optimistic" sets ρ̃ = 1, which reduces c̃_k to Cost(a_k).

**Is the hard cap always enforced?**
- Every accept path requires Cost(a_t) ≤ B_t. The App. A.2 text says so for the Rollout Cache and the Last Call
  Cache. In the Algorithm 3 pseudocode, however, the Rollout Cache branch returns Accept on a ≈-match without
  restating the Cost check, while the Last Call Cache branch does state it.
- Because each accepted call is individually affordable, cumulative spend can never exceed B. This is a
  per-call guarantee only. The γ test is a heuristic filter with no worst-case guarantee, because σ estimates an
  *expected* cost along one simulated path.
- Empirically, the Enforce and oracle methods report a 100% Feasible Rate (Table 1).

**Experimental defaults (§4.1).** B = 50 per query; per-tool prices drawn from U(5, 50); 20 retrieved tools;
765 StableToolBench test instances; Conditional Generator temperature 0.3; Rollout Cache, Last Call Cache and
Blacklist all enabled.

**Faithful adaptation for PARSEC-VL.** Admit batch A at state (Paid, W) iff:
- (i) the hard-cap check c_j(Paid ∪ A) ≤ B_j holds for all j, the analogue of Cost(a_t) ≤ B_t; and
- (ii) γ · ∑_{o ∈ π̂ \ (Paid ∪ A)} c_j(o)/ρ̂_o ≤ B_j − c_j(Paid ∪ A) for all j, where π̂ is a single "ideal" completion
  path (for example, the cheapest route under the most likely world) and ρ̂_o is a per-operation success
  probability (ρ̂ = 1 reproduces the "Optimistic" ablation).

Use γ = 0.5 as the faithful default and also report γ = 1. Two departures should be stated in any paper: INTENT
has a single scalar budget (we have multiple coordinates j), and INTENT has no world set. Under our model, condition
(ii) is not a robustness certificate.

**Differences from our problem.** INTENT has one scalar budget, no renewable resources, no DAG or concurrency, and no
explicit worlds or probes. Its lookahead is a learned simulator, not a verified policy. Its "Simulation Reuse"
(Rollout Cache) is the closest analogue to certificate reuse: if a_{t+1} ≈ the cached ã_{t+1}, the paper says
"Since the remaining trajectory has already satisfied the risk-adjusted budget constraint, we bypass the simulation
and grant immediate approval." This is reuse of a single linear plan by prefix match, with no branching and no
verification.

---

## 2. Method cards

### 2.1 Liebchen, Lübbecke, Möhring, Stiller (2009): recoverable robustness
**Reference.** C. Liebchen, M. Lübbecke, R. Möhring, S. Stiller. "The Concept of Recoverable Robustness, Linear
Programming Recovery, and Railway Applications." In *Robust and Online Large-Scale Optimization*, LNCS 5868,
pp. 1–27, Springer 2009. DOI 10.1007/978-3-642-05465-5_1 (pages from DBLP [secondary]).
**Access.** FULL TEXT REVIEWED. Copy hosted by RWTH Aachen OR, with LNCS running heads.

- **Formulation.** §2: an instance O = (P, f), a scenario set S, and a class 𝒜 of "admissible recovery algorithms".
  - Def. 2: a *precaution* is a pair (x, A) ∈ P × 𝒜.
  - Def. 3: a precaution is recovery robust iff A(x, s) ∈ P_s for all s ∈ S.
  - Def. 4: an optimal precaution minimizes f(x).
  - §2.3 adds a recovery cost d(y^s) with either a "Fixed Limit" λ or a "Planned Limit".
  - §4.1, Def. 5: the Linear Recovery Robust Program (LRP) is min c^T x s.t. A_0 x ≥ b_0, ∀(A, b) ∈ S ∃y: Ax + Ây ≥ b,
    d^T y ≤ D, with a "scenario expansion" LP.
- **Information structure.** Two-stage. x is fixed, then the scenario is fully revealed, then recovery runs. There is
  no progressive or decision-dependent revelation.
- **Resources.** These are generic. The recovery budget D is a single nonrenewable-like limit on recovery cost.
- **Alternative fulfillment.** Implicit in the recovery set; there are no explicit routes.
- **Nonanticipativity.** Trivial (one-shot first stage).
- **Recovery representation.** The pair (x, A): the paper says "It does not only state that recovery is possible for
  x, but explicitly specifies how this recovery can be found."
- **Incremental reuse.** None.
- **Safety.** Feasibility in every s ∈ S after recovery.
- **Complexity and theorems.** Theorem 1: an LRP over S^k (k right-hand-side deviations) is solvable by an LP of size
  polynomial in n, n̂, m and m^k. Corollaries 1–2 cover k = 1 and fixed k. The introduction cites NP-hardness of
  recoverable robust timetabling for some scenario sets.
- **Differences.** Single recovery stage, exogenous revelation, no irreversible incremental commitments, no repair
  over time.
- **Possible equivalence.** Our certificate restricted to "one probe reveals w completely, then route selection
  under fixed limit λ_j = B_j − c_j(Paid ∪ A)" is exactly a recovery-robust precaution (x = Paid ∪ A,
  A = per-world route selection). Our multi-stage AND-OR certificate generalizes the precaution to decision-dependent
  partial revelation.

### 2.2 Büsing, Koster, Kutschka (2011): recoverable robust knapsack, discrete scenarios
**Reference.** C. Büsing, A. M. C. A. Koster, M. Kutschka. "Recoverable robust knapsacks: the discrete scenario
case." *Optimization Letters* 5(3):379–392, 2011. DOI 10.1007/s11590-011-0307-1 [secondary].
**Access.** PARTIAL TEXT REVIEWED. I read the full preprint (Optimization Online 2011/02/2941, dated August 2010).
The published version was not accessed, so its numbering may differ.

- **Formulation.** Preprint Def. 1.1, (k, ℓ)-rrKP: choose X with first-stage weight ≤ c^0. For every scenario S the
  recovery set X_X^{(k,ℓ)} = {X' : |X \ X'| ≤ k, |X' \ X| ≤ ℓ} must intersect the scenario-feasible sets. The objective
  is first-stage profit plus the min over S of the max recovered profit. ILP1 is constraints (1)–(8), with
  per-scenario copies x^S.
- **Information structure.** Two-stage; the scenario is fully revealed before recovery.
- **Resources.** One knapsack capacity per scenario (a nonrenewable-style capacity).
- **Alternative fulfillment.** Recovery may add up to ℓ items or remove up to k items. There are no route alternatives.
- **Nonanticipativity.** First stage only.
- **Recovery representation.** Explicit per-scenario recovered set x^S, scenario-expanded.
- **Incremental reuse.** None.
- **Complexity.**
  - Lemma 2.1: weakly NP-hard even for one scenario.
  - For a bounded number of scenarios the problem is weakly NP-complete, with a pseudo-polynomial DP (Theorem 2.4).
  - Theorem 2.2: strongly NP-complete for an unbounded number of discrete scenarios, even if p^0 = 0, by reduction
    from 3SAT.
  - Theorem 2.3: the same holds even when p^S = 0.
- **Other results.** Extended cover inequalities (§3). Computationally, recovery yields "a gain of up to 45%".
- **Differences.** Removal (k > 0) has no analogue for us, because our charges are irreversible. There is no
  progressive information and a single capacity.
- **Possible equivalence.** Our fixed-obligation check ∀w,j: c_j(Paid ∪ A ∪ M_w) ≤ B_j is a k = 0, ℓ-unbounded,
  multi-capacity rrKP *feasibility* test with mandatory per-scenario additions M_w. The strong NP-completeness for
  unbounded scenario count transfers in spirit only: their model has profits and a single capacity, and I have not
  checked an exact reduction.

### 2.3 Strong planning under partial observability (Bertoli, Cimatti, Roveri, Traverso)
**References.**
- (a) P. Bertoli, A. Cimatti, M. Roveri, P. Traverso. "Planning in Nondeterministic Domains under Partial
  Observability via Symbolic Model Checking." IJCAI 2001 (ijcai.org/proceedings/2001/66).
- (b) Same authors. "Strong planning under partial observability." *Artificial Intelligence* 170(4–5):337–384,
  2006. DOI 10.1016/j.artint.2006.01.004 [secondary].

**Access.** (a) FULL TEXT REVIEWED (6 pp.). (b) FULL TEXT UNAVAILABLE: abstract only. The FBK repository lists no
file, and the Elsevier version was not accessed.

- **Formulation (a).**
  - Def. 1: a partially observable domain (propositions, states, actions, transition relation, observation
    variables, observation relation).
  - Def. 2: execution of conditional plans on sets of states.
  - Def. 3: π is a solution iff Exec[π](I) is non-empty and contained in G, i.e. *strong* success from every initial
    state under all nondeterministic outcomes.
- **Information structure.** Belief states (sets of states) are refined by observations, and observations may depend
  on the action.
- **Resources.** None.
- **Alternative fulfillment.** Generic OR-nodes, i.e. a choice of action.
- **Nonanticipativity.** Built in: the plan branches only on observation variables, so states with the same
  observations get the same action.
- **Recovery representation.** A conditional plan tree, if-then-else on observations, built from an AND-OR graph
  over belief states (§4, Figure 2: OrSrch / AndSrch / BsSrch).
- **Incremental reuse.**
  - Within a single search, belief states are memoized with marks NONE / PROCESSING / SOLVED / VISITED.
  - Failure reasons are stored (MemoizeFailure / RetrieveFailure).
  - The worked example notes that "Belief state 6 is a subset of [G] and is thus associated with the empty plan."
  - Reuse is not carried across executions, and there is no repair after commitment.
- **Safety.** Strong (guaranteed) goal achievement. (b)'s abstract claims termination, correctness and completeness
  (not checked in full text).
- **Complexity.** Rintanen (ICAPS 2004, pp. 345–354; abstract and secondary records only) reports that plan existence
  for non-probabilistic conditional planning with partial observability is 2-EXP-complete for succinct (propositional)
  representations. Our explicit finite world set is a different (explicit-belief) regime.
- **Differences.** No budgets or resource coordinates, no concurrency, no irreversible charges with identity reuse,
  and no online maintenance.
- **Possible equivalence: direct.** Our robust-viability certificate *is* a strong solution of a contingent planning
  problem with these components:
  - uncertain initial state (the world w ∈ W);
  - deterministic actions given w (dispatches; Paid grows);
  - sensing actions (probes);
  - a goal of "all requirements fulfilled with c_j(Paid) ≤ B_j along the branch".
  The belief is (Paid, W') with W' ⊆ W. One property is standard: a strong plan for belief W' remains strong for any
  W'' ⊆ W', since the plan executes unchanged and every state is still covered. That is exactly our
  "reuse after observation" case.
- **AO*/LAO* note.** E. A. Hansen, S. Zilberstein. "LAO*: A heuristic search algorithm that finds solutions with
  loops." *AIJ* 129(1–2):35–62, 2001, DOI 10.1016/S0004-3702(01)00106-0 [secondary]. FULL TEXT UNAVAILABLE. Cited only
  as the AND-OR heuristic-search lineage. Our certificates are acyclic, because Paid grows monotonically, so AO*
  rather than LAO* is the right base.

### 2.4 Resource-constrained contingent planning: closest verified examples
**(a) HAO*.** N. Meuleau, E. Benazera, R. I. Brafman, E. A. Hansen, Mausam. "A Heuristic Search Approach to Planning
with Continuous Resources in Stochastic Domains." *JAIR* 34:27–59, 2009 (arXiv:1401.3428). It builds on Mausam et al.
"Planning with Continuous Resources in Stochastic Domains," IJCAI 2005.
**Access.** PARTIAL TEXT REVIEWED (abstract, §2.2, §3.3 Theorems 1–2; the remainder was skimmed).

- **Formulation.** A hybrid-state MDP in which the continuous variables are "monotonic resources" included in the
  state. §2.2 assumes "an initial allocation of one or more non-replenishable resources" and that "once resources are
  exhausted, no further action can be taken". Resource limits act as executability constraints A_n(x).
- **Explicit contrast with constrained MDPs.** In a constrained MDP the policy "cannot be conditioned upon resource
  availability".
- **Information structure.** Full observability of discrete state and resources. Outcomes are stochastic.
- **Recovery representation.** An acyclic conditional plan from AO*-style search (HAO*, §3.2).
- **Theorems.** Theorem 1: under admissible heuristics, positive resource consumption, exact backups and finite
  branching, HAO* terminates and its values are upper bounds. Theorem 2 bounds the error of the current best policy.
- **Incremental reuse.** None across executions.
- **Safety.** Expected-reward optimal subject to hard executability. This is not a worst-case viability guarantee.
- **Differences.** Probabilistic and fully observable, with no world set or probes. Resources are continuous and the
  model is single-agent.
- **Relevance.** HAO* is the closest *verified* precedent for putting nonrenewable budgets into the state of an
  AND-OR search. This is the same design choice as our (Paid, W') belief.

**(b) RAO*.** P. Santana, S. Thiébaux, B. Williams. "RAO*: An Algorithm for Chance-Constrained POMDP's." AAAI 2016,
DOI 10.1609/aaai.v30i1.10423 [secondary].
**Access.** FULL TEXT UNAVAILABLE. The MIT DSpace download was rate-limited (HTTP 429).

According to the abstract and records, RAO* is a forward AND-OR heuristic search over beliefs that returns
deterministic finite-horizon policies satisfying a bound on execution risk, and it prunes with an admissible risk
heuristic. **Do not cite any specific claim** beyond the abstract. Whether a zero risk bound reduces to strong
planning with resources was not verified.

**Not found.** I did not find a verified paper titled "Planning with Resources under Uncertainty" matching the
request, so **do not cite** that title. The UNRESOLVED gap is a deterministic-action, finite-world contingent planner
with multi-coordinate hard budgets and incremental certificate maintenance. I found no such paper. Absence from my
search is not proof of absence.

### 2.5 Vayanos, Georghiou, Yu: robust optimization with decision-dependent information discovery
**Reference.** P. Vayanos, A. Georghiou, H. Yu. "Robust Optimization with Decision-Dependent Information Discovery."
*Management Science*, DOI 10.1287/mnsc.2021.00160. The INFORMS table of contents lists vol. 72(2):1509–1528, online
20 June 2025 [secondary; the article page returned 403]. Preprint arXiv:2004.08490 (v3, 22 Aug 2022). The title is
verified exactly.
**Access.** PARTIAL TEXT REVIEWED (arXiv v3, 67 pp.: §3 and Theorems 1–3 read; later sections skimmed).

- **Formulation.** §3.2, Problem (3): min max over ξ ∈ Ξ of ξ^T C x + ξ^T D w + ξ^T Q y(ξ), subject to y(ξ) ∈ 𝒴 and
  Tx + Vw + Wy(ξ) ≤ Hξ.
  - Observation decisions w ∈ {0,1}^{N_ξ}, with observation costs through D and possible budgets
    such as ∑ w_i ≤ Q inside 𝒲.
  - The decision-dependent non-anticipativity constraint is y(ξ) = y(ξ') ∀ξ, ξ' : w∘ξ = w∘ξ'.
  - Theorem 1 gives an equivalent formulation (P) over the observed part δ = w∘ξ and builds a non-anticipative y.
- **Approximation.** K-adaptability: K candidate recourse policies are chosen here-and-now. Lemma 1, Observation 1,
  and Theorems 2 and 4 reformulate this as finite MBLP or bilinear programs.
- **Multi-stage.** Generalized in a later section (stated in §1; not read in detail).
- **Complexity.** Theorem 3: "Evaluating the objective of Problem (5) if K is not fixed is strongly NP-hard."
  Observation 2: polynomial evaluation for fixed K.
- **Applications.** Pandora box, preference elicitation, best box, R&D portfolio.
- **Information structure.** Decision-dependent, which is exactly our probes. Uncertainty sets may be polyhedral or
  finite.
- **Resources.** Generic linear constraints. A budget on observations or investments appears in the applications.
- **Alternative fulfillment.** Through binary recourse choices.
- **Recovery representation.** A decision rule, or K candidate policies.
- **Incremental reuse.** None. Each instance is solved from scratch.
- **Safety.** Robust feasibility for all ξ.
- **Differences.** A static (re)formulation solved offline, not maintained across irreversible online admissions. No
  DAG, concurrency or speculative execution.
- **Possible equivalence: strong.** Our robust-viability question (does a nonanticipative probe-and-dispatch policy
  exist that meets every budget coordinate in every compatible world?) is a *feasibility* instance of multi-stage
  robust optimization with DDID, with a finite Ξ = W and binary decisions. Our certificate is a nonanticipative policy
  in their sense. Our "per-world affordability does not imply robust viability" observation is an instance of the
  general gap that decision-dependent non-anticipativity constraints create (cf. their §3 discussion). **It should not
  be claimed as a new phenomenon.**

### 2.6 Multi-mode RCPSP with nonrenewable resources: Kolisch & Drexl
**Reference.** R. Kolisch, A. Drexl. "Local search for nonpreemptive multi-mode resource-constrained project
scheduling." *IIE Transactions* 29(11):987–999, 1997, DOI 10.1080/07408179708966417 [secondary]. Earlier version:
Manuskripte aus den Instituten für Betriebswirtschaftslehre der Universität Kiel, No. 360, 1994 (EconStor
hdl 10419/155429).
**Access.** PARTIAL TEXT REVIEWED. I read the 1994 working paper (digitized, OCR), not the 1997 journal version.

- **Result (working paper §2).** "Theorem: The MAP is NP-complete for |N| ≥ 2 and M_j ≥ 2". The OCR renders ≥ as
  ">"; the proof's construction uses |N| = 2 and M_j = 2.
  - MAP is the mode assignment problem: choose one mode per activity subject to the nonrenewable limits
    ∑_j ∑_m k_{jmr} y_{jm} ≤ K_r, constraint (8).
  - The proof transforms knapsack, using two nonrenewable resources (capacity and negated value). The paper
    concludes that the MRCPSP feasibility problem is NP-complete.
- **The request's claim** ("feasibility is NP-complete with ≥ 2 nonrenewable resources") is **verified for the 1994
  working paper**. The 1997 journal wording was not checked; the abstract records agree that "the feasibility
  problem is already NP-complete".
- **Information structure.** Deterministic.
- **Resources.** Renewable plus nonrenewable.
- **Alternative fulfillment.** Modes, exactly one per activity.
- **Nonanticipativity, recovery and incremental reuse.** None.
- **Differences.** No uncertainty or observations, and no reuse by identity.
- **Possible equivalence.** With routes as modes and budget coordinates (global plus per-actor, ≥ 2) as nonrenewable
  resources, single-world route selection within budgets contains MAP. *Our inference:* checking even one leaf of our
  certificate is NP-hard in general. So "certificate verification" must mean checking a *given* policy, which is
  polynomial in the policy size. *Finding or repairing* a certificate is NP-hard. A separate inference, not from the
  paper: identity reuse across routes (shared operations) makes route selection set-cover-like even with one budget
  coordinate.

### 2.7 Yu, Wang, Chen (2025): rollout for RCPSP with flexible project structure (brief)
**Reference.** C. Yu, X. Wang, Q. Chen. "Efficient Rollout Algorithms for Resource-Constrained Project Scheduling
with a Flexible Project Structure and Uncertain Activity Durations." *Mathematics* 13(9):1395, 2025.
DOI 10.3390/math13091395.
**Access.** PARTIAL TEXT REVIEWED (MDPI HTML, about the first 100k characters, which cover §§1–5).

- **Alternative and optional semantics (§3.2).**
  - The set V holds mandatory activities; "the activities not in V are considered optional".
  - Each triggering activity i ∈ E has a disjoint option set O_i: if i is implemented, "exactly one activity in O_i
    must be implemented". Choices can be nested, since triggers may themselves be optional.
  - A dominant activity j carries dependent activities β_j, which are implemented together with j or not at all.
- **Timing.** The selection is an action of the MDP (§4.1: start a set of activities and declare optional activities
  not implemented). Choices are not deferred to observe a hidden world. The only uncertainty is duration, which is
  exogenous and revealed by execution.
- **Resources.** Renewable only. No nonrenewable budget.
- **Method.** Stochastic DP on a small example. One-step rollout, post-decision rollout (PRollout) and common random
  numbers (§5.3). PRollout' is reported 44.37% faster than Rollout' with a 0.02% gap.
- **Differences.** Expected makespan objective, no budgets, no worlds or probes, no hard guarantee.
- **Use for us.** The E/O_i "exactly-one-of" trigger semantics is a reasonable precedent for encoding alternative
  routes in a scheduling DAG, and rollout is a natural *heuristic* baseline, not a certificate.

### 2.8 TomasuLLM (brief)
**Reference.** J. Yu, C. Xu, M. Li, S. Huang, Y. Xia, J. Weng, H. Xue, H. Mai, Z. Xie, Y. Xie. "TomasuLLM:
Out-of-Order Speculative Execution for LLM Agents." arXiv:2609.38201 (v2 header dated 1 Oct 2026).
**Access.** PARTIAL TEXT REVIEWED (HTML, first ~100k of 137k characters).

- **Mechanism.** Out-of-order execution of drafted tool calls in copy-on-write overlays (§3.5), committed in
  trajectory order after validation (§3.6).
- **Validation checks.** Action identity (Vact), dependency freshness (Vdep), observation integrity (Vrecord) and
  effect safety (Veffect). Prediction consistency (Vpred) only triggers squash (§3.7).
- **Speculation barriers.** Non-deferrable or untraceable effects (§3.1) run serially.
- **Cost.** Reported as compute per wall-clock second saved (§5.4), with no hard budget.
- **Differences.** Speculation is confined to reversible or sandboxed effects. There are no irreversible
  nonrenewable charges, no worlds, and no robust guarantee.
- **Relevance.** Precedent for identity-keyed reuse of completed operations and for latency-motivated speculation.
  It is orthogonal to budget-safety certificates.

### 2.9 Speculative Actions (ICLR 2026)
**Reference.** N. Ye, A. Ahuja, G. Liargkovas, Y. Lu, K. Kaffes, T. Peng. "Speculative Actions: A Lossless Framework
for Faster AI Agents." ICLR 2026. OpenReview id P0GOk5wslg (the digit zero; the iclr.cc poster page links this id).
iclr.cc lists both a poster page (10009726) and an oral page (10009727). Preprint arXiv:2510.04371 (v2, 23 Apr 2026),
titled "...Faster Agentic Systems".
**Access.**
- PARTIAL TEXT REVIEWED for the ICLR version: OpenReview is behind a browser check and was not accessed.
- FULL TEXT REVIEWED for arXiv v2 (25 pp.). The PDF at cs.columbia.edu/~kkaffes/papers/speculative-actions-iclr26.pdf
  is byte-identical to arXiv v2.

- **Mechanism.** Fast speculators predict the next actions, which execute in parallel and commit only when the slow
  actor's choice matches (Algorithm 1). Losslessness is achieved with "semantic guards", "safety envelopes (only
  idempotent, reversible, or sandboxed speculative side effects)" and "repair paths".
- **Safety, verbatim (§2).** "many systems involve irreversible or externally visible effects … where naive
  speculation is harmful. Thus, speculation must be limited to cases where mispredictions are reversible".
- **Theory.** Proposition 1 gives a latency-reduction bound (at most 50% under its assumptions). Theorem 3 covers the
  cost of breadth speculation, and §5.2 a cost-latency objective. Numbering is from arXiv v2.
- **Differences.** Speculation is explicitly excluded for irreversible charges, which is exactly our regime. There is
  no budget-feasibility guarantee and no world set.
- **Relevance.** This defines the gap: speculation with *irreversible* nonrenewable charges needs an admission
  certificate, and this paper does not provide one.

### 2.10 Incremental SAT with assumptions (generic incremental comparator)
**References.**
- (a) N. Eén, N. Sörensson. "Temporal Induction by Incremental SAT Solving." *ENTCS* 89(4):543–560, 2003 (BMC'03),
  DOI 10.1016/S1571-0661(05)82542-3 [secondary].
- (b) N. Eén, N. Sörensson. "An Extensible SAT-solver." SAT 2003, LNCS 2919, pp. 502–518, 2004,
  DOI 10.1007/978-3-540-24605-3_37 [secondary].

**Access.** (a) FULL TEXT UNAVAILABLE (abstract only). (b) PARTIAL TEXT REVIEWED (the "extended version 1.2" PDF
from minisat.se, §2 API).

- **Mechanism, (b) §2.** `solve(assumptions)` "temporarily assumes the literals to be true. After finding a model or a
  contradiction, these assumptions are undone, and the solver is returned to a usable state", so learned clauses
  persist across a sequence of related problems. Clauses can be added between calls.
- **Mapping.** Encode "a certificate exists from (Paid, W')" as CNF or a MIP. Pass the newly admitted operations and
  the observed world-eliminations as assumption literals (or added unit clauses, since they are permanent). Re-solve,
  keeping learned clauses. This is the "generic incremental solving" baseline the proposal must beat.
- **Differences.** Domain-agnostic. It reuses learned constraints, not an explicit policy object. It does not exploit
  the restriction-monotonicity of strong plans.
- **Note.** Because admissions and observations only *add* constraints (Paid grows, W shrinks), the problem sequence
  is monotone. That is the best case for clause reuse.

### 2.11 Supervisory control and viability kernel (brief; FULL TEXT UNAVAILABLE for both)
- P. J. Ramadge, W. M. Wonham. "Supervisory Control of a Class of Discrete Event Processes." *SIAM J. Control
  Optim.* 25(1):206–230, 1987, DOI 10.1137/0325013 [secondary]. Supervisor synthesis restricts plant behaviour to a
  specification, with maximally permissive supervisors.
- J.-P. Aubin. *Viability Theory.* Birkhäuser, 1991 [secondary]. The viability kernel is the largest set of states
  from which some evolution stays in the constraint set forever. See also Saint-Pierre, "Approximation of the
  viability kernel," *Appl. Math. Optim.* 29:187–209, 1994 [secondary; volume number conflicts between sources].
- **Mapping (conceptual, not from text read).** Let K be the set of (Paid, W') states from which a robust viable
  policy exists. K is the viability kernel, or the maximally permissive safe set, of the budget-constrained system
  under the adversarial choice of w. The admission rule "admit A iff the successor stays in K" is the standard
  safe-set (maximally permissive supervisor) filter. Our certificate is a *membership witness* for K, and certificate
  reuse is witness maintenance.

---

## 3. Novelty decision

**Classification: (3), a meaningful computational specialization.** It falls back to (5), an empirical opportunity
without algorithmic originality, if repair does not beat generic incremental solving in measured terms. It is not
(4) unless one of the theorem candidates below is actually proved.

**Why not (1), already directly established.** None of the texts I reviewed maintains a verified nonanticipative
recovery policy across *repeated irreversible admissions* that carry multi-coordinate budget charges, identity reuse,
and decision-dependent observations:
- Liebchen et al. and Büsing et al.: one-shot two-stage.
- Vayanos et al.: offline reformulation, re-solved per instance.
- Bertoli et al.: memoization within one search only.
- HAO*: no partial observability, no reuse across executions.
- INTENT: reuses only a linear plan by prefix match, without verification.
- Speculative Actions and TomasuLLM: avoid irreversible effects entirely.

Caveats: the AIJ 2006 Bertoli paper, RAO*, LAO*, the 1997 Kolisch & Drexl journal version, and the
supervisory-control literature were not read in full. Literature on plan repair and replanning in contingent and FOND
planning, and on multi-stage recoverable robustness, was **not** searched. **UNRESOLVED OVERLAP** remains there.

**Why not (4), novel combination with nontrivial theoretical consequences, as things stand.** The constituent facts
are standard or immediate:
- (i) The certificate is a strong contingent AND-OR solution (Bertoli et al. Def. 3), equivalently a non-anticipative
  DDID policy (Vayanos et al. Problem (3)).
- (ii) The admission gate "stay inside the kernel" is the standard safe-set or supervisory filter.
- (iii) Reuse after observation is immediate by restriction to W'' ⊆ W'.
- (iv) "Per-world affordability does not imply robust viability" is the familiar wait-and-see versus non-anticipative
  gap, and should be presented as motivation, not as a contribution.
- (v) Hardness follows from MAP (Kolisch & Drexl) and rrKP (Büsing et al.).

**Why (3) and not (2), standard method applicable without modification.** A generic AND-OR re-solve or incremental
SAT does not exploit the structure specific to our setting:
- monotone Paid with identity-reused charges, so an admitted A that lies on every certificate branch consistent with
  W' costs nothing extra;
- a finite explicit world set with probe-induced partitions;
- per-coordinate slack along branches;
- local subtree repair confined to the branches whose budget slack the admission violated.

A specialized repair procedure that is (a) sound (it outputs a re-verified certificate), (b) complete relative to
re-solving whenever it falls back, and (c) shown to cut solver work against a fair incremental-SAT/MIP or memoized
AO* baseline is a legitimate computational specialization.

**What would upgrade it to (4).** A proved locality or complexity result. Examples:
- a characterization of admissions that preserve certificate validity, checkable in time linear in certificate size;
- a bound showing that repair touches only branches whose world sets intersect a specific set;
- a separation showing that greedy fixed-obligation admission is strictly weaker than certificate admission by an
  unbounded factor in admitted speculative work.

Each of these is currently a hypothesis.

**Do not claim.**
- A "new robustness concept": recoverable robustness and DDID already cover it.
- "First AND-OR certificate for budgets": HAO* already puts resources into the state of an AND-OR search.
- That INTENT's γ provides a safety guarantee: it does not.

---

## 4. ICAPS 2027 call for papers (verified 2026-11-30)

Source: https://icaps27.icaps-conference.org/calls/cfp/ (fetched and parsed directly).

- **Conference.** 37th ICAPS, Columbia, SC, USA, June 27 – July 2, 2027. At least one author must present in person.
- **Deadlines.** "The reference timezone for all deadlines is UTC-12."

  | Item | Date |
  |---|---|
  | Abstract submission | December 7, 2026, 11:59 PM UTC-12 |
  | Paper submission | December 14, 2026, 11:59 PM UTC-12 |
  | Author response | February 4–8, 2027 |
  | Notification | February 26, 2027 |

- **Page limits.**
  - Long papers: 8 pages plus additional page(s) for references.
  - Short papers: 4 pages plus additional page(s) for references.
  - Over-length means content other than references and the optional ethical impact statement on page 9 (long) or
    page 5 (short). Over-length papers are rejected without review.
  - Use the AAAI-27 Author Kit (https://aaai.org/authorkit27/) but follow the ICAPS page limits. The AAAI
    reproducibility checklist is not required.
  - Long or short must be indicated at submission.
- **Supplementary material.**
  - Optional: a PDF appendix, videos, code, datasets.
  - Must be anonymized, total ≤ 100 MB, due by the paper deadline with no separate deadline.
  - Reviewers are not required to read it, so the main paper must be self-contained, for example with proof sketches.
  - Anonymized external links are allowed but must not be modified after the deadline.
  - It is not part of the proceedings.
- **AI-use policy.** **No AI/LLM-use policy and no link to one appears on the CFP page.** The page's only outbound
  links are EasyChair, the AAAI-27 Author Kit, PC nominations, special tracks, and an email address.
  - The CFP does require that methods using foundation models report exact model identifiers and versions, decoding
    parameters, prompts, and query dates. Lengthy prompts may go in the supplement.
  - The AAAI-27 author kit or AAAI policies may contain an AI-use policy; I did not check them.
- **Other rules.**
  - Double-blind.
  - Avoid posting to arXiv from two weeks before the submission deadline until notification.
  - At most 10 submissions per author.
  - Reciprocal reviewing.
  - Reproducibility details are required: hardware, OS, time and memory limits, benchmark sets, versions.
  - Tracks: main, and the special track "Planning Under a Different Name".
  - Submission via EasyChair: https://easychair.org/conferences/?conf=icaps27
