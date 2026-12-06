# Literature matrix and theorem-level differentiation (Additional Phase 3; task Sections 139–143)

**Access legend:**

- **FULL**: the full text was opened;
- **ABSTRACT**: only the abstract or publisher metadata was read;
- **SECONDARY**: the content comes from a later paper that was opened;
- **search-verified**: the bibliographic data (venue, volume, pages, DOI) was confirmed by a web search on 2026-12-05.

Full texts behind paywalls or bot protection were not opened, and no access control was circumvented. Only titles and
author names were sent to the search service; no user or project information was. The Phase 2 matrix
(`../capacity_phase2/LITERATURE_MATRIX.md`) is retained and still applies to the inherited results (energetic
reasoning, Theorem P, CSTN). This file adds the directions that matter for Phase 3. It is also machine-readable as
`literature-matrix.json` in the run directory.

## Matrix

| work | area | access | result | relation to Phase 3 |
|---|---|---|---|---|
| Vilím 2004, CPAIOR, LNCS 3011, doi:10.1007/978-3-540-24664-0_23 | disjunctive reasoning | ABSTRACT, search-verified | detectable precedences, not-first/not-last, O(n log n) | **T3.1 is this classical rule**, restated for the conditioned semantics. Not claimed |
| Vilím, Barták, Čepek 2005, Constraints 10:403–425, doi:10.1007/s10601-005-2814-0 | optional activities | ABSTRACT, search-verified | unary filtering with optional activities | presence there is a solver decision. Here presence is forced by information timing |
| Baptiste, Le Pape, Nuijten 1999 / 2001 | energetic reasoning | SECONDARY ×3 | relevant intervals; adjustments | ENERGETIC and SHAVE steps use this. Not claimed |
| Martin, Shmoys 1996, IPCO, LNCS 1084, doi:10.1007/3-540-61310-2_29 | lower bounds / shaving | ABSTRACT, search-verified | new lower-bounding procedures for job shop; usually cited for shaving (the term is not confirmed in the abstract) | level-E SHAVE is a shaving test. Not claimed |
| Hooker, Ottosson 2003, Math. Prog. 96:33–60, doi:10.1007/s10107-003-0375-9 | logic-based Benders | ABSTRACT, search-verified | cuts from inference duals of subproblems | **the master + engine loop has this architecture**. The contribution is the *content* of the cuts (information–capacity–charge deductions), not the loop |
| Schutt et al. 2011 (lazy clause generation for cumulative) | explanations / nogoods | metadata | explanations of cumulative overloads | conflict cores are explanations over world deadline coordinates; analogue |
| Goel, Grossmann 2006, Math. Prog. 108:355–394, doi:10.1007/s10107-006-0715-7 | decision-dependent uncertainty | ABSTRACT, search-verified | conditional nonanticipativity; disjunctive formulation; Lagrangian B&B | separation here is decision-dependent. No capacity-induced forcing rule and no energetic reasoning there |
| Sandıkçı, Kong, Schaefer 2013, Math. Prog. 138:253–272, doi:10.1007/s10107-012-0526-y | scenario grouping | ABSTRACT, search-verified | hierarchy of group-subproblem bounds | **X10 is a specialization**. Used only as a comparator |
| Ryan et al. 2020, INFORMS J. Comput. 32(3):805–821, doi:10.1287/ijoc.2019.0924 | scenario grouping | ABSTRACT, search-verified | optimization-driven grouping | X10 overlapping-group packing; comparator |
| CSTN family (Tsamardinos et al. 2003; Hunsberger and Posenato 2015–2018; Cairo et al. 2016) | conditional temporal networks | FULL (one), ABSTRACT | labelled propagation; dynamic consistency | temporal analogue of conditioned separation and forcing. No cumulative capacity, no charges, no expectation |
| Stork 2001; Möhring and Stork 2000 | stochastic RCPSP policies | FULL (thesis) | conflict bound valid only for preselective policies | Phase 3 bounds are proved for adaptive (nonanticipative) policies. The warning is addressed in T3.8 |
| Colvin and Maravelias 2008–2010 | endogenous-outcome test scheduling | ABSTRACT | full MILP with resources | closest application. No relaxation theory |
| Carlier, Pinson, Sahli, Jouglet 2025, RAIRO | constructive energetic bound | ABSTRACT + slides | exact bound under a uniform deadline shift | inherited Theorem P only |

## Theorem-level verdicts (Section 142 categories)

| Phase 3 result | verdict | wording for the paper |
|---|---|---|
| T3.1 resource orders | **ESTABLISHED / EQUIVALENT** | "We use classical detectable-precedence reasoning, restated for policies meeting a deadline vector." |
| T3.2 conditioned separation | **SPECIALIZATION (temporal) / NONE FOUND with capacity** | "Under shared capacity, observations may be forced later; we bound the physical first-distinction time of every policy meeting a deadline vector." |
| T3.3 closure | ELEMENTARY | not claimed |
| T3.4 acquisition forcing | **NONE FOUND** (targeted, not exhaustive) | "Capacity-delayed information forces additional irreversible acquisitions." Principal candidate |
| T3.5–T3.6 propagation | standard framework; soundness proof is ours for this rule set | supporting |
| T3.7 joint deadline–charge conflicts | **NONE FOUND as a class**; logic-based Benders architecture ESTABLISHED | "Certified implications linking deadlines of world subsets to forced charges, over certified parameter intervals." Principal candidate |
| T3.8 expected master | NONE FOUND for these cuts; architecture standard | supporting |
| T3.9 X10 | **EQUIVALENT in kind** to scenario grouping | comparator only |
| T3.10–T3.11 witness | new witness | illustration |
| T3.12 certificates | the format is new; the method (proof cones, re-derivation) is standard | supporting |

## Remaining literature uncertainty

1. **Search coverage.** The search was not exhaustive. Robust and stochastic job-shop papers and scenario-based
   branch and bound were not systematically covered, and the conditional-planning literature under resource
   constraints was searched only by keyword.
2. **Possible closest prior art.** A dynamic-controllability paper with cumulative resources (as opposed to agents)
   would be the closest possible prior art to T3.2/T3.4. None was found; CSTNUR treats resources as agents.
3. **Phase 2 open items still open:** the Derrien–Petit CP 2014 case table; BLN proposition and page numbers; the
   full text of Carlier et al. 2025.
4. **No human review.** No human literature or proof review has been performed (Gate G: PARTIAL).
