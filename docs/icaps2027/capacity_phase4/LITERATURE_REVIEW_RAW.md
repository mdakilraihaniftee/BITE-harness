# Capacity Phase 4: Theorem-Level Prior-Art Review (RAW)

Access date for everything below: 2026-12-05. Every web query used technical terms only.

**Access levels**
- **FULL**: the full text was read (PDF text extraction or HTML).
- **PARTIAL**: some full text was read (slides, a conference version, a preprint of a different version, or excerpts).
- **ABSTRACT_ONLY**: only the abstract and bibliographic metadata were read.
- **UNAVAILABLE**: nothing could be read.

**Rule.** If a paper is not FULL, this review makes **no** claim that a result is absent from it. Where this review states bibliographic details from background knowledge and did not confirm them online in this session, it marks them "(verify)". The ICAPS-27 CFP says hallucinated citations can lead to desk rejection, so every "(verify)" item must be checked before it is cited.

---

## Part A. Official ICAPS 2027 facts (verified on the live site, 2026-12-05)

| Item | Verified content | Source URL |
|---|---|---|
| Conference | 37th ICAPS, Columbia, SC, USA. Main conference June 30 to July 2, 2027. Workshops and tutorials June 28–29. Doctoral Consortium June 27. Summer School June 22–26. | https://icaps27.icaps-conference.org/ , https://icaps27.icaps-conference.org/dates/ |
| Time zone | "The reference timezone for all deadlines is UTC-12." | https://icaps27.icaps-conference.org/calls/cfp , /dates/ |
| Abstract deadline | **December 7, 2026, 11:59 PM UTC-12** (CONFIRMED) | /calls/cfp |
| Full paper deadline | **December 14, 2026, 11:59 PM UTC-12** (CONFIRMED) | /calls/cfp |
| Author response | February 4–8, 2027, per both the CFP page and the dates page. (One search-engine summary said Feb 1–4; the official pages say **Feb 4–8**.) | /calls/cfp , /dates/ |
| Notification | February 26, 2027 | /calls/cfp |
| Long paper limit | "8 pages plus additional page(s) for references". Over-length papers are rejected without review. A long paper is over length if page 9 holds anything other than references and the optional ethical impact statement. | /calls/cfp |
| Short paper limit | 4 pages plus references. The category must be declared at submission. | /calls/cfp |
| References / ethics | References and the optional ethical impact statement do not count toward the limit. The ethics statement may sit in the main body or on the reference pages. | /calls/cfp |
| Supplementary material | Optional and submitted separately. It does not count toward the page limit. "Reviewers are not required to read or evaluate supplementary material." It must be anonymized, at most 100 MB total, and is due by the paper deadline (no separate deadline). Anonymized external links are allowed, but their content must not change after the deadline. | /calls/cfp |
| Anonymity | "Submissions must be double-blind." Omit names and affiliations, and cite your own work in the third person. Acknowledgments and ethics statements must not identify the authors. Posting to arXiv or similar repositories is discouraged from before the submission deadline through notification. | /calls/cfp |
| Format | "must be formatted using the AAAI-27 Author Kit", using ICAPS-27 page limits. The AAAI reproducibility checklist is not required. | /calls/cfp |
| Review process | A single review round with author feedback. The fixed-length author response may not include external links or new results. | /calls/cfp |
| Reciprocal reviewing | Each submission needs at least one author on the PC or Senior PC, unless no author qualifies. To qualify, an author needs at least one peer-reviewed planning/scheduling (or related) publication plus prior reviewing experience, including as a sub-reviewer. Qualified authors must accept a PC invitation or self-nominate **by the abstract deadline (Dec 7)**. A submission can be rejected if its reviewers fail to review or to join discussions. | /calls/cfp , /calls/pc_nominations |
| Authorship | No authors may be added or removed after the paper deadline; name corrections are allowed. Only minor title changes are allowed after submission. Each author may appear on at most 10 submissions. | /calls/cfp |
| Generative AI (authors) | ICAPS-27 follows the AAAI-27 policy: authors "may judiciously use generative AI tools" and need not disclose this use. Authors remain responsible for all content, including the accuracy of every reference. AI tools cannot be authors. If generative AI is part of the research method, the paper must describe that use under the reproducibility requirements. | /calls/cfp |
| Generative AI (reviewers) | Reviewers must not upload or paste any part of a submission into an AI tool. They may use AI only to improve the language of their own text. | /calls/cfp |
| Hidden prompts | Submissions containing hidden text or instructions aimed at AI tools are rejected without review. | /calls/cfp |
| Desk rejection | Possible for rule violations, insufficient clarity, **hallucinated citations**, or plagiarism. | /calls/cfp |
| Reproducibility | Papers with experiments must report: hardware, OS, time and memory limits, exact benchmarks, software versions, and non-default parameters. Foundation-model methods must also report model IDs, decoding parameters, prompts, and query dates. Multi-run results need dispersion measures. Releasing code and data is strongly encouraged. | /calls/cfp |
| Dual submission | The paper may not be under review elsewhere during the ICAPS review period. Papers already under review, accepted, or published elsewhere are ineligible. | /calls/cfp |
| Submission system | EasyChair https://easychair.org/conferences/?conf=icaps27 . Authors choose the main track or the special track "Planning Under a Different Name" (https://icaps27.icaps-conference.org/calls/special_tracks). | /calls/cfp |
| Attendance | In person. At least one author must register and present. Papers whose authors do not show up are removed from the proceedings. | /calls/cfp |
| Awards | Best paper and best student paper winners are invited to submit extended versions to AIJ or JAIR via fast track. | /calls/cfp |

The site was reachable and all of the facts above were read directly from it. Related pages: CFP announcement https://icaps27.icaps-conference.org/news/call-for-papers-2027/ ; ICAPS umbrella page https://www.icaps-conference.org/conference/icaps-2027/ .

---

## Part B. Nearest papers (per-paper records)

Notation used in the mappings:
- worlds w, v
- mandatory set M_w
- paid set P_w
- first-distinction date δ(w,v)
- tail length ℓ_w(o)
- deadline vector D

### B1. Goel & Grossmann: conditional non-anticipativity (decision-dependent information timing)
- **Citation.** V. Goel, I. E. Grossmann. "A class of stochastic programs with decision dependent uncertainty." *Mathematical Programming* 108(2–3):355–394, 2006. DOI 10.1007/s10107-006-0715-7.
  - Conference version read in full: V. Goel, I. E. Grossmann. "A Lagrangean duality based branch and bound for solving linear stochastic programs with decision dependent uncertainty." *ESCAPE-15* (Elsevier), 2005. https://skoge.folk.ntnu.no/prost/proceedings/escape15/papers/CM-033.pdf
- **Access.** 2006 journal paper: ABSTRACT_ONLY (Springer paywall). 2005 ESCAPE version: FULL.
- **Relevant part.** ESCAPE §2–3, model (P1), constraints (5)–(10).
  - D(s,s′) is the set of endogenous sources that distinguish s and s′.
  - Z_t^{s,s′} ⇔ ∧_{τ≤t} ∧_{i∈D(s,s′)} ¬b_{i,τ}^s, i.e. the scenarios are indistinguishable until some distinguishing source is invested in.
  - Disjunction (8) says Z ⇒ equal decisions, else free.
- **Their model.** A discrete-time multistage MILP or MINLP. Investing in a source (b=1) reveals its parameter at once, at the end of the period. Costs are linear. There are no explicit precedence DAG, durations, or capacity-induced orders.
- **Mapping.**
  - Their scenario s corresponds to our world w.
  - Their Z_t^{s,s′}=1 corresponds to t < δ(w,v).
  - Their disjunction (8) is our nonanticipativity condition.
  - Their investment b corresponds to starting an observation in our model; our observation additionally has a world-dependent duration.
- **Equivalent assumptions.** Finite worlds with probabilities. Information timing is decided by the policy. Decisions must be equal while worlds are indistinguishable.
- **Different assumptions.**
  - Their time is discrete and an observation resolves at once. Ours is continuous, an observation's duration can differ by world, and its outcome is revealed at completion.
  - They have no explicit mandatory/optional operation sets with per-world deadlines.
  - They do no renewable-capacity reasoning on the timing of information.
- **Implication.**
  - R6's logical core follows directly from their disjunction (8). If worlds are still indistinguishable at the start date of o, o's execution must be the same in both worlds. "o needed in v by x and δ(w,v) > x ⇒ o ∈ P_w" is therefore immediate *once a lower bound on δ is known*.
  - Their framework does not give R5's resource-derived lower bound on δ (in the version read), nor R1–R3 or R9.
  - In their full MILP, a solver would derive such consequences only implicitly.
- **Remaining differentiation.**
  - Resource-conditioned bounds on δ (R5).
  - An explicit propagation rule with certificates (R6–R8).
  - The normal-form and least-acquisition theorems (R1, R3).
- **Unresolved.** The 2006 MP paper (not read) has theoretical properties about NAC redundancy. Per Apap & Grossmann's (FULL) restatement, these are scenario-pair structural reductions, not time or resource bounds, but this is not verified first-hand.

### B2. Jonsbråten, Wets & Woodruff (1998)
- **Citation.** T. W. Jonsbråten, R. J.-B. Wets, D. L. Woodruff. "A class of stochastic programs with decision dependent random elements." *Annals of Operations Research* 82:83–106, 1998. DOI 10.1023/A:1018943626786.
- **Access.** ABSTRACT_ONLY, plus the description in Pantuso (arXiv 2102.07131, FULL).
- **Their model.**
  - First-stage decisions determine both the probability measure and the time at which random variables are observed. Once the timing of discovery is fixed, a scenario tree exists.
  - They use branch-and-bound over "branching vectors" with entries 0, 1, #.
- **Mapping and implication.** This is the earliest source for the idea that the policy controls information timing. There is no scheduling, capacity, or optional-operation structure. It does not imply any of R1–R9.
- **Unresolved.** The full text was not read.

### B3. Boland, Dumitrescu, Froyland & Kalinowski (2016)
- **Citation.** N. Boland, I. Dumitrescu, G. Froyland, T. Kalinowski. "Minimum cardinality non-anticipativity constraint sets for multistage stochastic programming." *Mathematical Programming, Ser. B* 157(1):69–93, 2016. DOI 10.1007/s10107-015-0970-6. Author copy: https://web.maths.unsw.edu.au/~froyland/BDFK16p.pdf
- **Access.** FULL (author PDF; the introduction and framework were read, the matroid theorems skimmed).
- **Result.** They characterize minimal sufficient sets of conditional NACs under endogenous observation and prove a matroid structure, which yields minimum-cardinality NAC sets efficiently under general conditions on the scenario set.
- **Mapping.** This is about which (w,v) pairs need explicit NACs. It concerns the *structure* of the scenario set, not when distinction can happen.
- **Implication.** It does not imply R5 or R6. It is complementary: our forcing rules could be restricted to their minimal pairs.
- **Differentiation.** No time, deadline, or capacity reasoning is involved.

### B4. Apap & Grossmann (2017)
- **Citation.** R. M. Apap, I. E. Grossmann. "Models and computational strategies for multistage stochastic programming under endogenous and exogenous uncertainties." *Computers & Chemical Engineering* 103:233–274, 2017 (verify volume and pages). Preprint: https://egon.cheme.cmu.edu/Papers/Apap_Grossmann_MSSP_Endogenous_Exogenous.pdf
- **Access.** FULL (preprint).
- **Relevant part.** Properties 1–5 and Propositions 1–3 (NAC reduction). Property 3, from Goel & Grossmann: only pairs differing in a single endogenous parameter are needed. Property 4: only consecutive scenarios within an endogenous group are needed.
- **Implication.** These are scenario-pair reductions only. The properties read contain no resource- or time-conditioned bounds on distinguishability. This does not imply R5 or R6.

### B5. Colvin & Maravelias: clinical trials and testing-task scheduling under endogenous uncertainty (closest *model*, closed access)
- **Citations.**
  - (a) M. Colvin, C. T. Maravelias. "A stochastic programming approach for clinical trial planning in new drug development." *Computers & Chemical Engineering* 32(11):2626–2642, 2008 (verify pages).
  - (b) "Scheduling of testing tasks and resource planning in new product development using stochastic programming." *Computers & Chemical Engineering* 33, 2009 (journal confirmed only via the Princeton record; verify).
  - (c) "Modeling methods and a branch and cut algorithm for pharmaceutical clinical trial planning using stochastic programming." *EJOR* 203(1):205–215, 2010.
  - (d) "R&D pipeline management: Task interdependencies and risk management." *EJOR* 215(3):616–628, 2011.
- **Access.** ABSTRACT_ONLY for all four (paywalled). They are also described secondhand in Christiano et al., arXiv 1908.01792 (FULL).
- **Their model.**
  - Testing tasks (trials) have pass/fail outcomes and general precedence constraints in (d).
  - Tasks are executed only if earlier tests pass.
  - Resources are limited (capacity and outsourcing in (b) and (d)).
  - Multistage SP with conditional NACs.
  - (c) presents "theoretical properties to reduce size and improve tightness, primarily for NACs" and a branch-and-cut algorithm that adds NACs lazily.
- **Mapping.**
  - A trial is an observation whose outcome distinguishes worlds.
  - Development costs are irreversible charges (P_w).
  - Resource constraints delay trials and so delay distinction. This is exactly the phenomenon behind R5.
  - Optional downstream tasks correspond to our optional operations.
- **Implication.** This is the most direct risk for R5, R6 and R8. Their MILP contains all the constraints from which R5 and R6 consequences could be derived implicitly, but no abstract read states an explicit resource-conditioned distinction bound or forced-acquisition rule.
- **Unresolved (HIGH PRIORITY).** Obtain the full text of (a) and (c) and check whether any "property" bounds the earliest period at which two scenarios can become distinguishable using resource capacity. Until then, R5 and R6 cannot be rated above PLAUSIBLY_DIFFERENTIATED.

### B6. Christiano, Vinel, Zheng & Cremaschi (graph-theoretic NAC generation)
- **Citation.** "A graph theoretic approach to non-anticipativity constraint generation in multistage stochastic programs with incomplete scenario sets." arXiv 1908.01792. Published in *Computers & Operations Research*, 2022 (ScienceDirect S030505482200154X; verify author list and volume).
- **Access.** FULL (arXiv).
- **Relevant part.** §2.1, general NAC form (1): Z_t^{rs} indicates whether r and s are distinguishable at time t, and τ(r,s) is the latest exogenous-indistinguishable period. It handles gradual realization (partial information events) and finds minimum NAC sets via cuts.
- **Implication.** "Gradual realization" is analogous to our progressive information. There are no resource-conditioned timing bounds. It does not imply R2, R5 or R6.

### B7. Hunsberger, Posenato & Combi: CSTN DC checking by labeled propagation
- **Citation.** L. Hunsberger, R. Posenato, C. Combi. "A sound-and-complete propagation-based algorithm for checking the dynamic consistency of conditional simple temporal networks." *Proc. TIME 2015*, IEEE, pp. 4–18 (verify pages and DOI). PDF: https://www.cs.vassar.edu/~hunsberg/__papers__/cstn_time15.pdf
- **Access.** FULL.
- **Relevant definitions.**
  - Defs 5 and 7: well-definedness. Under **WD2**, every time-point labelled with p must occur strictly after the observation P?.
  - Def 13: a dynamic execution strategy. If Hist(t,s1)=Hist(t,s2), then [σ(s2)]_X = t.
  - Def 15: instantaneous reaction (IR) dynamic strategy.
  - Propagation rules with "q-literals" (unknown ?p) encode constraints that hold while p is not yet observed.
  - §III-A gives an earliest-first execution strategy.
- **Their model.** An STN plus observation time-points. Labels fix *in which scenarios* a node is executed. There are no resources, costs, or optional choices.
- **Mapping.**
  - Their scenario is our world.
  - The label of X fixes M_w-membership exogenously, so P_w = M_w is forced.
  - Hist(t,·) equality corresponds to t < δ(w,v).
  - Their q-labeled lower and upper bounds correspond to deadline-implied latest starts that hold across undistinguished worlds, i.e. the spirit of R2.
- **Equivalent.** Nonanticipativity semantics. Instantaneous reaction is our normalized δ convention. Propagation of latest-start information across worlds that are not yet distinguished.
- **Different.**
  - (i) WD2 *forbids* executing a scenario-specific node before its observation, so speculative cross-world execution (R6) cannot be expressed. A node absent in s2 is simply not executed there.
  - (ii) They have no per-world charges, so there is no R1 or R3 dominance in P.
  - (iii) They have no renewable capacity, so there is no R5.
  - (iv) Observations are instantaneous time-points; our observations have world-dependent durations.
- **Implication.** For operations mandatory in every world (unlabelled nodes with scenario-labelled deadline constraints), the temporal content of R2 is a special case of what their sound-and-complete propagation derives, though not in our closed form. They do not imply R1's charge dominance, R3, R5, R6 or R9.
- **Remaining differentiation.** Presence as a policy choice with charges. Durational and resource-delayed observations.

### B8. Comin & Rizzi (TIME 2015) and Cairo, Comin & Rizzi: difference sets, HyTN encoding, earliest strategies
- **Citations.**
  - C. Comin, R. Rizzi. "Dynamic consistency of conditional simple temporal networks via mean payoff games: a singly-exponential time DC-checking." *Proc. TIME 2015*, IEEE (verify pages). arXiv 1505.00828.
  - M. Cairo, C. Comin, R. Rizzi. "Instantaneous reaction-time in dynamic-consistency checking of conditional simple temporal networks." *TIME 2016*; extended version arXiv 1608.04132.
- **Access.** FULL (arXiv versions).
- **Relevant part.**
  - Def 10: difference set Δ(s1;s2) = {O_p ∈ V+_{s1} : s1(p) ≠ s2(p)}.
  - **Lemma 1 (L1).** σ is dynamic iff, for every u ∈ V+_{s1,s2} (**nodes present in both scenarios**), if [σ(s1)]_u ≤ [σ(s1)]_v for all v ∈ Δ(s1;s2), then [σ(s1)]_u = [σ(s2)]_u.
  - DC ⇔ consistency of a Hyper Temporal Network (Thm 6 and its sequel).
  - Their algorithm returns an *earliest* execution strategy (arXiv 1608.04132, line ~1462: "always deliver an earliest ES").
  - CSTN-DC is coNP-hard (Thm 2).
- **Mapping.**
  - Δ(s1;s2) is our set of distinguishing observations h.
  - L1 is exactly our nonanticipativity condition with δ(w,v) = min_{h∈Δ} completion(h).
  - The earliest ES corresponds to the "observe-early" half of R1.
- **Different.**
  - L1 applies only to nodes present in both scenarios. Presence is never forced across scenarios, which is the opposite of R6.
  - They have no costs and no capacity.
  - Their observations have zero duration, whereas our δ bound in R5 uses min(p_w(h), p_v(h)) because durations differ by world.
- **Implication.**
  - The form of R5's bound, a min over distinguishing observations of the observation's start plus duration, is the natural durational generalization of L1's difference-set condition. That part is not new.
  - What R5 adds is that the start lower bounds E_{w,h} are resource-conditioned.
  - R1's "observe-early" half is analogous to the existence of earliest strategies. R1's charge-dominance half is not covered.

### B9. Cairo, Combi, Comin, Hunsberger, Posenato, Rizzi & Zavatteri: CSTN with decisions (CSTND)
- **Citation.** "Incorporating decision nodes into conditional simple temporal networks." *Proc. TIME 2017*, LIPIcs vol. 90, art. 9, pp. 9:1–9:18. DOI 10.4230/LIPIcs.TIME.2017.9. PDF: https://iris.univr.it/bitstream/11562/968813/1/cstnWithDecisionCameraReady.pdf
- **Access.** FULL (abstract and model sections read; the algorithms were skimmed).
- **Their model.**
  - Adds decision time-points, at which the agent chooses a truth value; this generalizes Labeled STNs and Temporal Plans with Choice.
  - DC checking is PSPACE-complete.
  - They give algorithms for the subclass with only decision nodes and the subclass with all decisions made up front.
- **Mapping.** Optional execution of o in w can be encoded by a decision letter d, with o labelled d. Deciding d=true before the distinguishing observation makes o present in all undistinguished worlds, i.e. speculative acquisition. **This is the CSTN-family formalism closest to R6's semantics.**
- **Different.**
  - They have no charges or costs, so there is no notion of "least" acquisitions (R3).
  - They have no capacity, so there is no R5.
  - DC is checked globally (PSPACE). No local forcing rule or closed form of R6's kind is stated in the parts read.
- **Implication.** R6's *semantics* (speculative presence before information) is expressible in CSTND. The forcing rule and its resource-conditioned trigger are not stated in the parts read.
- **Unresolved.** Whether a subsequent CSTND or CSTNUD propagation paper (e.g. M. Zavatteri, "Conditional simple temporal networks with uncertainty and decisions," TIME 2017, LIPIcs.TIME.2017.23, ABSTRACT_ONLY; Zavatteri & Viganò 2019 journal version, ABSTRACT_ONLY) contains decision-forcing propagation rules.

### B10. Combi, Posenato, Viganò & Zavatteri: CSTNs with uncertainty and resources (CSTNUR)
- **Citation.** C. Combi, R. Posenato, L. Viganò, M. Zavatteri. "Conditional simple temporal networks with uncertainty and resources." *JAIR* 64:931–985, 2019. DOI 10.1613/jair.1.11453. https://jair.org/index.php/jair/article/view/11453
- **Access.** FULL (PDF text extracted; §1–4 read).
- **Their model.** "Resources" are *users or agents assigned to execute time-points*, with temporal availability expressions and runtime resource constraints (e.g. a pilot's rest time). They check DC by encoding into timed game automata. There is no cumulative or renewable capacity, no energy, and no costs.
- **Implication.** Despite the title, this is not capacity-constrained scheduling. It does not imply R5, R8 or R9.
- **Differentiation.** Our cumulative capacities delay *observations*, and that delay creates information separation. This mechanism is absent from the model.

### B11. Cimatti, Hunsberger, Micheli, Posenato & Roveri: DC via timed game automata (CDTNU)
- **Citation.** A. Cimatti, L. Hunsberger, A. Micheli, R. Posenato, M. Roveri. "Dynamic controllability via timed game automata." *Acta Informatica* 53(6–8):681–722, 2016. DOI 10.1007/s00236-016-0257-2. PDF: https://www.cs.vassar.edu/~hunsberg/__papers__/2016-acta-DC-via-TGA.pdf
- **Access.** PARTIAL (definitions sections skimmed).
- **Their model.** Conditional and disjunctive temporal networks with uncertainty. Disjunctions can encode unary-resource sequencing. Their encoding gives sound and complete DC checking.
- **Implication.** A unary-capacity version of our problem without charges could in principle be checked for DC this way. Their approach is global game solving, not closed-form bounds. Labels fix presence, as in B7.
- **Differentiation.** Charges, cumulative capacity, and explicit forcing rules.

### B12. Bit-Monnot & Morris: partially observable STNU
- **Citation.** A. Bit-Monnot, P. Morris. "Dynamic controllability of temporal plans in uncertain and partially observable environments." *JAIR* 77:1311–1369, 2023.
- **Access.** FULL (abstract and introduction read).
- **Relevance.** Only some contingent events are observable. They give a polynomial DC algorithm using generalized max/min labels. This relates to "which events reveal information". There is no presence, cost, or capacity.
- **Implication.** None for R1–R9 beyond general nonanticipativity semantics.

### B13. Laborie & Rogerie: conditional time-intervals (CP Optimizer)
- **Citation.** P. Laborie, J. Rogerie. "Reasoning with conditional time-intervals." *Proc. FLAIRS-21*, AAAI Press, 2008, pp. 555–560.
  - Follow-up: Laborie, Rogerie, Shaw, Vilím. "Reasoning with conditional time-intervals. Part II: an algebraical model for resources." FLAIRS-22, 2009 (verify).
- **Access.** PARTIAL (abstract plus slide fragments; the AAAI page was blocked by Cloudflare).
- **Their model.** Interval variables carry a presence literal. A logical network of implications between presence literals (2-SAT-like) is combined with conditional temporal bounds. Absent intervals are ignored by resources.
- **Mapping.** A world-indexed copy o_w with presence literal x_{o,w} corresponds to "o ∈ P_w". NAC constraints can be posted as reified equalities.
- **Implication.** R6-type deductions would be obtained by a CP model once nonanticipativity is encoded as start/presence equalities conditioned on δ bounds. The *inference engine* is known. The *information-derived* constraint and its resource-derived trigger are not in their paper (as far as read).
- **Unresolved.** The full paper was not read.

### B14. Vilím, Barták & Čepek: unary filtering with optional activities
- **Citation.** P. Vilím, R. Barták, O. Čepek. "Extension of O(n log n) filtering algorithms for the unary resource constraint to optional activities." *Constraints* 10(4):403–425, 2005. DOI 10.1007/s10601-005-2814-0.
- **Access.** ABSTRACT_ONLY.
- **Result.** Overload checking, detectable precedences and not-first/not-last for optional activities, using Θ-Λ-trees.
- **Mapping.** "Deadline-implied resource orders" in R5 are detectable precedences or edge-finding orders. If p_i + est_i > lst_j, then j precedes i.
- **Implication.** It provides the resource-order machinery that R5 uses as a black box. It has no worlds or information.

### B15. Barták & Čepek: temporal networks with alternatives; Kuster, Jannach & Friedrich: RCPSP with alternative activities
- **Citations.**
  - R. Barták, O. Čepek. "Temporal networks with alternatives: complexity and model." *FLAIRS-20*, 2007, pp. 641–646 (ABSTRACT_ONLY). Nested TNA: SAC 2008, DOI 10.1145/1363686.1363729.
  - J. Kuster, D. Jannach, G. Friedrich. "Handling alternative activities in resource-constrained project scheduling problems." *IJCAI 2007*, pp. 1960–1965 (FULL).
- **Results.** Selecting a consistent set of nodes in a TNA is NP-complete, with a polynomial nested subclass. Kuster et al. extend the RCPSP with alternative activities and solve it with a genetic algorithm. Both are deterministic, with no information or worlds.
- **Implication.** They supply presence-choice structure only. They do not imply any of R1–R9.

### B16. Möhring, Radermacher & Weiss; Möhring & Stork: stochastic scheduling policies
- **Citations.**
  - R. H. Möhring, F. J. Radermacher, G. Weiss. "Stochastic scheduling problems I: General strategies." *ZOR* 28:193–260, 1984; "II: Set strategies." *ZOR* 29:65–104, 1985 (verify).
  - R. H. Möhring, F. Stork. "Linear preselective policies for stochastic project scheduling." *Math. Methods of OR* 52(3):501–515, 2000.
- **Access.** ABSTRACT_ONLY.
- **Their model.** Random durations, nonanticipative policies, ES, preselective and linear preselective policies, and AND/OR precedences. All activities are mandatory, so there is no optional presence and there are no charges.
- **Mapping.** Their nonanticipativity matches ours. ES policies correspond to "start each mandatory operation at earliest", i.e. R1's observe-early half when there are no resources.
- **Implication.** That ES-type dominance holds for regular objectives without capacity is classical background for the timing half of R1. They do not cover charge dominance (P^NF ⊆ P^π).
- **Unresolved.** The exact dominance statements in MRW 1984 were not verified first-hand.

### B17. Hooker & Ottosson (2003), Hooker (2007), Elçi & Hooker (2022): logic-based Benders decomposition (LBBD)
- **Citations.**
  - J. N. Hooker, G. Ottosson. "Logic-based Benders decomposition." *Math. Programming* 96(1):33–60, 2003 (verify DOI 10.1007/s10107-003-0375-9).
  - J. N. Hooker. "Planning and scheduling by logic-based Benders decomposition." *Operations Research* 55(3):588–602, 2007. DOI 10.1287/opre.1060.0371.
  - Ö. Elçi, J. N. Hooker. "Stochastic planning and scheduling with logic-based Benders decomposition." *INFORMS J. Computing* 34(5):2428–2442, 2022. DOI 10.1287/ijoc.2022.1184. arXiv 2012.14074.
- **Access.** Elçi & Hooker: FULL (arXiv abstract and introduction). Hooker 2003 and 2007: ABSTRACT_ONLY.
- **Elçi & Hooker result.** Two-stage stochastic planning with a scheduling second stage, with an MILP master and a CP subproblem. They use nogood cuts and analytical logic-based cuts, including new makespan cuts, and compare against the integer L-shaped method.
- **Mapping.** R7's master/subproblem loop with logic cuts is LBBD.
- **Different.** Their setting is two-stage with exogenous scenarios. Recourse is fully scenario-separable, there is no decision-dependent information timing, and there are no cross-world implication cuts such as "T_A < 4 ⇒ K ∈ P_B" derived from nonanticipativity. There are no proof-DAG certificates.
- **Implication.** The method in R7 is established. The cut *content* (information-derived cross-world implications) is not found in these papers.

### B18. Proof logging for scheduling constraints
- **Citation.** CP 2024 proof-logging papers in LIPIcs vol. 307, e.g. LIPIcs.CP.2024.11 and LIPIcs.CP.2024.9, covering pseudo-Boolean justification of the cumulative constraint with VeriPB (verify exact titles and authors). M. McIlree, PhD thesis, Glasgow, 2026.
- **Access.** ABSTRACT_ONLY (search snippets).
- **Implication.** Certified propagation of cumulative reasoning exists in VeriPB form. R7's "proof DAG certificates" are a methodological instance of certification, not a new idea in themselves. Their content (information/charge implications) differs.

### B19. Carlier, Jouglet & Sahli (and Pinson): exact energetic lower bounds parametrized by makespan
- **Citations.**
  - J. Carlier, A. Jouglet, A. Sahli. "Algorithms to compute the energetic lower bounds of the cumulative scheduling problem." *Annals of OR* 337(2):683–713, 2024 (online 2023). DOI 10.1007/s10479-023-05596-9.
  - J. Carlier, A. Jouglet, A. Sahli. "Computing lower bounds for the cumulative scheduling problem." PMS 2020/2021 workshop paper, https://pms2020.sciencesconf.org/348759/PMS2021_CarlierEtAl_version_finale.pdf .
  - Carlier, Pinson, Sahli, Jouglet. "Comparison of three classical lower bounds for the parallel machines scheduling problem." *RAIRO-OR* 59(3):1475–1500, 2025. DOI 10.1051/ro/2025043.
  - Carlier, Pinson, Sahli, Jouglet. "An O(n²) algorithm for time-bound adjustments for the cumulative scheduling problem." *EJOR* 286(2):468–476, 2020.
  - Slides: https://schedseminar.github.io/presentations/SchedulingSeminar_JacquesCarlier.pdf
- **Access.** PMS paper and slides: FULL. Annals 2024: ABSTRACT_ONLY (via Crossref and IDEAS). RAIRO 2025: ABSTRACT_ONLY.
- **Their model.**
  - CuSP decision version with **deadlines d_i(C_max) = C_max − q_i** (uniform shift by one scalar C_max).
  - They reformulate energetic reasoning on triples (α, γ, C_max).
  - The energetic bound is the smallest C_max accepted by the ER checker, i.e. max(LB2^ER, LB3^ER), using crossing tasks.
  - The algorithms are O(n log n) for LB2 and O(n²) for LB3.
  - All tasks are mandatory and there is a single scenario.
- **Mapping.** Their deadline ray is D(λ) = λ·**1** − q, i.e. a uniform shift. R9 uses heterogeneous affine rays D_w(λ) = a_w + λ·b_w across worlds, with operation presence that depends on information, so the energy contributed by o in world w depends on whether o is forced into P_w.
- **Implication.** R9 is a generalization. In the special case with one world, b = **1**, and all operations mandatory, R9 should reduce to their exact energetic bound, which must be stated as such.
- **Remaining differentiation.**
  - Heterogeneous slopes break the uniform-shift structure. The breakpoints of the slack function become ray-dependent.
  - Presence that changes along the ray, because forced acquisitions switch on at thresholds, introduces discontinuities.
- **Related.** Derrien & Petit (CP 2014, "A new characterization of relevant intervals for energetic reasoning") show the ER checker function is piecewise linear. Schwindt's ER-based lower bound appears in Derrien & Petit's discussion (verify Schwindt citation).
- **Unresolved.** The full text of the Annals 2024 paper was not read. It may contain a more general parametrization than the uniform C_max shift, but the abstract and the PMS version both use the uniform shift.

### B20. Scenario grouping (R10)
- **Citations.**
  - B. Sandıkçı, N. Kong, A. J. Schaefer. "A hierarchy of bounds for stochastic mixed-integer programs." *Math. Programming* 138:253–272, 2013 (verify pages). DOI 10.1007/s10107-012-0526-y. Preprint: https://optimization-online.org/2009/06/2311/
  - K. Ryan, S. Ahmed, S. S. Dey, D. Rajan, A. Musselman, J.-P. Watson. "Optimization-driven scenario grouping." *INFORMS J. Computing* 32(3):805–821, 2020. DOI 10.1287/ijoc.2019.0924.
- **Access.** ABSTRACT_ONLY for both.
- **Result.** Group subproblems built on a partition of the scenarios give a hierarchy of lower bounds (expected group-subproblem objective). Optimizing the grouping strengthens nonanticipative-relaxation bounds; the grouping problem is NP-hard in general.
- **Implication.** R10 is prior art, as stated.

### B21. Scheduling with testing / explorable uncertainty (value-of-information scheduling)
- **Citations.**
  - R. Levi, T. Magnanti, Y. Shaposhnik. "Scheduling with testing." *Management Science* 65(2):776–793, 2019. DOI 10.1287/mnsc.2017.2973. MIT open-access manuscript: https://dspace.mit.edu/handle/1721.1/128492
  - C. Dürr, T. Erlebach, N. Megow, J. Meißner. "An adversarial model for scheduling with testing." *Algorithmica* 82:3630–3675, 2020. DOI 10.1007/s00453-020-00742-2. Preliminary version ITCS 2018.
- **Access.** ABSTRACT_ONLY.
- **Their model.** A single machine. Testing a job (an observation) consumes machine time and reveals or reduces the job's processing time. They analyse structural policy results and competitive ratios.
- **Implication.** These papers capture the information–resource tradeoff in a scheduling objective, but have no deadlines-to-forcing logic, multiple worlds with mandatory sets, or optional charges. They do not imply R1–R9.

### B22. Influence diagrams with conditional information revelation
- **Citation.** O. Herrala, T. Ekholm, F. Oliveira. "Solving decision problems with endogenous uncertainty and conditional information revelation using influence diagrams." *Computational Management Science*, 2025 (verify; Springer s10287-025-00543-4). arXiv 2304.02338.
- **Access.** ABSTRACT_ONLY.
- **Relevance.** Conditional NACs inside decision-programming formulations of influence diagrams. They model decision-dependent information structure. There is no scheduling or capacity.

### B23. Other items checked (peripheral)
- **Tsamardinos, Vidal, Pollack.** "CTP: a new constraint-based formalism for conditional, temporal planning." *Constraints* 8(4):365–388, 2003 (verify). The deepblue PDF download returned HTML, so access is ABSTRACT_ONLY. It is the origin of observation nodes and labels, with the same presence semantics as B7.
- **Pantuso.** "A node formulation for multistage stochastic programs with endogenous uncertainty." arXiv 2102.07131 (FULL). It concerns type-1 endogeneity, i.e. decisions change probabilities. Not relevant to R1–R9.
- **Menon, Fukasawa (and Ricardez-Sandoval).**
  - Two-stage SP for batch scheduling with decision-dependent time of uncertainty realization. *Annals of OR* 305, 2021 (ABSTRACT_ONLY). NACs are enforced implicitly through material balances.
  - Multistage follow-up, "A multistage stochastic programming approach for short-term scheduling of batch processes under type II endogenous uncertainty," *Optimization and Engineering*, 2026 (Springer s11081-026-10097-2). UNAVAILABLE (paywall redirect; only the title and authors were seen).
  - **This is a recent, related scheduling-plus-endogenous-timing paper and should be checked before submission.**
- **Carreno, Petillot, Petrick.** "Temporal planning with incomplete knowledge and perceptual information." EPTCS 362, 2022 (ABSTRACT_ONLY). Contingent temporal planning with sensing actions in PDDL; no theorems of R-type.
- **Hellemo, Barton, Tomasgard.** "Decision-dependent probabilities in stochastic programs with recourse." *Computational Management Science* 15:369–395, 2018 (verify). UNAVAILABLE (the Springer redirect blocked access). Per Pantuso's FULL description, it concerns probability distortion (type 1), not information timing.

---

## Part C. Dispositions for R1–R10

**R1: Observe-early/commit-late normal form, worldwise dominance in both T and P (ample capacity). PLAUSIBLY_DIFFERENTIATED.**
- The timing half is a known specialization. Earliest-start dominance is classical for nonanticipative policies without capacity (MRW 1984 ES policies, ABSTRACT_ONLY), and CSTN algorithms return earliest execution strategies (B7, B8, FULL).
- No paper read gives simultaneous worldwise dominance T^NF ≤ T^π and P^NF ⊆ P^π, because no CSTN-family model has charges and presence choices together.
  - Presence is label-fixed in CSTN, CSTNU and CSTNUR.
  - CSTND has choices but no costs.
  - The endogenous-SP papers read (B1, B3, B4, B6) contain no normal-form theorem.
- The paper should explicitly credit the ES-policy and earliest-strategy lineage for the observation half.

**R2: Greatest deadline-feasible start table q_{v,o}(D). USEFUL_METHODOLOGICAL_INTEGRATION.**
- Operationally, q is the closed-form fixpoint of latest-start propagation under the dynamic-consistency constraint: Comin–Rizzi L1 with δ as the difference-set completion, or Hunsberger et al.'s q-labeled propagation.
- For operations present in all worlds, its temporal content is subsumed by sound-and-complete CSTN DC propagation (B7, B8).
- What is new is the explicit closed form with per-world tails and deadlines, and its use for operations whose presence is a policy decision. CSTN's WD2 rules out pre-observation execution of scenario-specific nodes.
- Present it as a closed-form specialization and integration of known DC propagation, not as a new principle.

**R3: Least acquisitions P^D_v and simultaneous minimum shared budgets B_j^min(D) = max_v c_j(P^D_v). PLAUSIBLY_DIFFERENTIATED.**
- No paper read shows that the set of policies meeting a deadline vector has a least element in paid sets, uniformly over all worlds, nor the derived budget vector.
- Two analogues exist:
  - presence entailment in CP Optimizer's logical network (B13, PARTIAL);
  - the least or earliest schedule of an STN or HyTN (B8).
- Neither concerns charges under nonanticipativity. Closed-access endogenous-SP work (B5) might contain cost-minimal acquisition properties, so this remains not fully resolved.

**R4: Original start-window transfer (normalized necessity implies physical necessity under finite capacity and delayed observations). KNOWN_SPECIALIZATION.**
- This is an instance of relaxation monotonicity. Adding capacity can only shrink the set of feasible policies, and delayed observations can only postpone δ. Both make nonanticipativity forcing stronger, so necessary conditions in the relaxation stay necessary.
- The proof pattern is standard and appears implicitly in every relaxation-based bound. The specific statement is useful but should be presented as a lemma.

**R5: Resource-conditioned information-separation bound δ^π(w,v) ≥ min_h [max(E_{w,h}, E_{v,h}) + min(p_w(h), p_v(h))]. PLAUSIBLY_DIFFERENTIATED.**
- Both ingredients are known:
  - the difference-set form of distinction (Comin–Rizzi L1, FULL; the Goel–Grossmann Z indicator, FULL);
  - deadline-implied resource orders (detectable precedences, edge-finding, energetic reasoning: B14, B19).
- No paper read combines them to derive a *lower bound on the first-distinction date from capacity reasoning*.
  - CSTNUR's "resources" are agents, not capacity.
  - The NAC-reduction properties read (B3, B4, B6) are structural, not temporal or resource-based.
- The closest model, resource-constrained clinical-trial and testing-task scheduling (B5, closed access), could contain such a property. It must be checked before the claim is upgraded.

**R6: Resource-induced acquisition forcing (o ∈ M_v must start by x, and x < LB δ(w,v), therefore o ∈ P_w by time x). PLAUSIBLY_DIFFERENTIATED.**
- The deductive step is an immediate consequence of conditional nonanticipativity (Goel–Grossmann disjunction (8)) once a δ lower bound is available. A CP or MILP solver would derive it implicitly from a world-indexed model.
- Its semantics (speculative presence before information) is expressible in CSTND (B9).
- It cannot be expressed in CSTN, CSTNU or CSTNUR. There, presence is label-fixed, and L1 applies only to nodes present in both scenarios.
- The novelty therefore rests on (i) the resource-conditioned trigger (R5) and (ii) stating and certifying it as an explicit forcing rule with charges. If R5 falls, R6 drops to KNOWN_SPECIALIZATION.

**R7: Deadline-conditioned acquisition-charge implication cuts in an expected-objective master, certified by proof DAGs. USEFUL_METHODOLOGICAL_INTEGRATION.**
- The loop is LBBD (Hooker–Ottosson 2003; Hooker 2007), and stochastic LBBD with scheduling recourse exists (Elçi–Hooker 2022, FULL).
- Certified propagation for scheduling constraints exists in VeriPB form (B18, ABSTRACT_ONLY).
- Cross-world implications derived from information timing ("T_A < 4 ⇒ K ∈ P_B") do not appear in those papers, because Elçi–Hooker has exogenous two-stage scenarios. The contribution is the cut family, not the decomposition scheme.

**R8: Bidirectional information–resource propagation fixpoint. USEFUL_METHODOLOGICAL_INTEGRATION.**
- Running propagators to a fixpoint is standard CP. Each direction uses known machinery: resource orders → δ bounds uses edge-finding and energetic reasoning, and δ bounds → presence is NAC logic.
- The coupling loop, in which forced presences add energy that tightens resource orders, which further delay distinction, was not found in any paper read, including CSTN DC propagation (no capacity) and CP Optimizer presence reasoning (no worlds or information).
- B5 (closed access) remains an unresolved risk.

**R9: Exact parametric energetic bounds with information-dependent presence along heterogeneous affine deadline rays. PLAUSIBLY_DIFFERENTIATED.**
- This directly generalizes Carlier–Jouglet–Sahli's exact energetic bound for uniform deadline shifts d_i = C_max − q_i (PMS FULL; Annals 2024 ABSTRACT_ONLY) and Derrien–Petit's piecewise-linear structure.
- No source read treats heterogeneous ray slopes or presence that switches along the ray.
- The paper must show reduction to the Carlier et al. bound in the uniform, single-world, all-mandatory case. The Annals 2024 full text still needs checking for a more general parametrization.

**R10: Scenario-grouping bound. ESTABLISHED_PRIOR_ART.**
- This is exactly the group-subproblem lower bound of Sandıkçı–Kong–Schaefer (2013) and its optimized grouping in Ryan et al. (2020). Cite it as used, not contributed.

**DIRECT_EQUIVALENCE found: none.** No paper read proves any of R1–R9 as stated.

---

## Part D. Three closest papers (risk ranking)
1. **Colvin & Maravelias (2008, 2010, 2011): resource-constrained testing and trial scheduling with conditional NACs (B5).** Same phenomenon: capacity delays tests, which delays distinction, while costs are irreversible. Closed access, so this is the main open risk for R5, R6 and R8.
2. **Goel & Grossmann (2005/2006): conditional NAC disjunction (B1).** R6's logical step follows from it once a δ bound is known.
3. **CSTN DC theory: Hunsberger–Posenato–Combi 2015, Comin–Rizzi 2015 (L1 and difference sets), and CSTND (Cairo et al. 2017) (B7–B9).** Covers the R2 temporal propagation, the earliest-strategy half of R1, and the semantics of speculative presence (CSTND). It has no charges and no capacity.
- **For R9 specifically:** Carlier–Jouglet–Sahli 2024 (B19).

## Part E. Open verification tasks before submission
1. Full text of Colvin & Maravelias, CCE 2008 and EJOR 2010. Check the NAC "theoretical properties" for any resource- or time-based distinguishability bounds.
2. Full text of Carlier–Jouglet–Sahli, Annals OR 2024. Check for any non-uniform deadline parametrization.
3. The *Optimization and Engineering* 2026 multistage batch scheduling paper with type-II endogenous uncertainty (Menon and Fukasawa).
4. CSTNUD and CSTND propagation follow-ups by Zavatteri and others, for decision-forcing rules.
5. Laborie & Rogerie (FLAIRS 2008) and Part II (2009), full text, for presence-propagation statements usable as a baseline citation.
6. Confirm every "(verify)" bibliographic field. ICAPS-27 treats hallucinated citations as grounds for desk rejection.
