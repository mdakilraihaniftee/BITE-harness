# Final literature matrix (Sections 72–74)

Extracted from THEOREM_LEVEL_DIFFERENTIATION.md (authoritative). Per-paper records and access levels: LITERATURE_REVIEW_RAW.md. A paper read only as an abstract supports no claim that a result is absent from it.

## Literature matrix

| Area | Closest work (raw record) | Access | What it already gives | What it does not give |
|---|---|---|---|---|
| Decision-dependent information | Goel–Grossmann conditional NAC (B1); Jonsbråten–Wets–Woodruff (B2); Boland et al. (B3); Apap–Grossmann (B4); Christiano et al. (B6) | B1 full; others abstract or partial | the conditional nonanticipativity disjunction; NAC reduction (structural) | temporal or resource lower bounds on the distinction date; least paid sets |
| Resource-constrained testing under endogenous uncertainty | Colvin & Maravelias (B5) | abstract only | the same phenomenon: capacity delays tests, irreversible costs, conditional NAC | unknown (closed access); **main open risk** for R5, R6 and R8 |
| Conditional temporal networks | HPC 2015 (B7); Comin–Rizzi, Cairo et al. (B8); CSTND (B9); CSTNUR (B10); CDTNU (B11); POSTNU (B12) | full (B7–B9) | DC propagation, latest starts under DC (Lemma 1), difference sets, earliest strategies, decisions | charges, cumulative capacity, presence choices with costs (CSTNUR "resources" are agents) |
| Optional activities and constraint propagation | Laborie–Rogerie (B13); Vilím–Barták–Čepek (B14); Barták–Čepek, Kuster et al. (B15) | partial | presence entailment, filtering with optional activities, detectable precedence, edge-finding | worlds and information; cross-world presence |
| Stochastic scheduling policies | Möhring–Radermacher–Weiss; Möhring–Stork (B16) | abstract | earliest-start (ES) policies | paid-set dominance |
| Decomposition | Hooker–Ottosson; Hooker; Elçi–Hooker 2022 (B17) | full (2022) | logic-based Benders, stochastic LBBD with scheduling recourse (two-stage, exogenous) | cross-world implications from information timing |
| Proof logging | VeriPB-style cumulative logging (B18) | abstract | certified propagation exists | this rule family |
| Parametric resource bounds | Carlier–Jouglet–Sahli 2024; Derrien–Petit (B19) | PMS full; Annals abstract | exact energetic bound for uniform shifts | heterogeneous rays; presence switching along the ray |
| Scenario grouping | Sandıkçı–Kong–Schaefer 2013; Ryan et al. 2020 (B20) | — | group-subproblem bound | (it is exactly X10) |
| Explorable uncertainty; influence diagrams | B21, B22 | — | value-of-information scheduling | — |

## Equivalence investigations (Section 75)

| # | Result | Disposition | Reason |
|---|---|---|---|
| 1 | Earliest mandatory observation normalization with irreversible acquisitions (NF) | PLAUSIBLY_DIFFERENTIATED | Earliest-start dominance is classical (ES policies; CSTN earliest strategies). No paper gives simultaneous T and P dominance. |
| 2 | Worldwise subset dominance of paid identities (NF, LA) | PLAUSIBLY_DIFFERENTIATED | Not found. Presence is label-fixed in the CSTN family; CSTND has no costs. |
| 3 | Greatest deadline-feasible starts (T1) | USEFUL_METHODOLOGICAL_INTEGRATION | Closed form of DC latest-start propagation (Comin–Rizzi L1) for always-present nodes. New only for chosen presence. |
| 4 | Simultaneous minimum shared vector budgets (MB) | PLAUSIBLY_DIFFERENTIATED | Not found. B5 is unresolved. |
| 5 | Original start-window transfer (C2) | KNOWN_SPECIALIZATION | Relaxation monotonicity; present as a lemma. |
| 6 | Resource-conditioned separation bound (T3.2) | PLAUSIBLY_DIFFERENTIATED | Difference sets and detectable precedence are each known. Their combination was not found. B5 is unresolved. |
| 7 | Cross-world presence caused by delayed information (T3.4) | PLAUSIBLY_DIFFERENTIATED | The logical step follows from the conditional NAC once a δ lower bound exists. The novelty rests on the resource-conditioned trigger. |
| 8 | Deadline-conditioned acquisition-charge implications (T3.7, T3.8) | USEFUL_METHODOLOGICAL_INTEGRATION | The LBBD scheme is known; the cut family is new. |
| 9 | Bidirectional information–resource propagation (T3.5) | USEFUL_METHODOLOGICAL_INTEGRATION | Fixpoint propagation is standard; the coupling loop was not found. |
| 10 | Exact parametric information-dependent resource bounds (P) | PLAUSIBLY_DIFFERENTIATED | Generalizes Carlier–Jouglet–Sahli's uniform shift. The paper must show reduction to their bound in the single-world, all-mandatory, uniform-shift case. |
| — | Scenario grouping (T3.9) | ESTABLISHED_PRIOR_ART | Sandıkçı et al.; Ryan et al. |

**DIRECT_EQUIVALENCE found: none.** No result is rated SUBSTANTIALLY_DIFFERENTIATED, because the closest-model papers
(B5) were read only as abstracts. Items 4, 6, 7 and 9 are also LITERATURE_UNRESOLVED until B5 is read in full.

