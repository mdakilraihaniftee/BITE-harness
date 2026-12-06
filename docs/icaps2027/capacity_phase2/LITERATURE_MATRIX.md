# Literature matrix and differentiation (Additional Phase 2)

**Access legend:**
* **FULL**: the full text was opened;
* **ABSTRACT**: only the abstract or metadata was read;
* **SECONDARY**: the content comes from a later paper that was opened;
* **SNIPPET**: search extracts only;
* **UNVERIFIED**: not confirmed by any opened source.

Several full texts were paywalled or blocked by bot protection (HAL, Springer,
Elsevier, ZIB OPUS). No access control was circumvented. All DOIs were checked
through Crossref. No user or project information was sent to any external
service.

## Energetic reasoning

| Work | Access | Result | Overlap with Phase 2 |
|---|---|---|---|
| Erschler, Lopez, Thuriot 1989–1991; Lopez thesis 1991 | citation | origin of energetic reasoning | ω, Lemma 0 are **theirs** |
| Baptiste, Le Pape, Nuijten 1999 (AOR 92) / 2001 book | SECONDARY ×3 | finite relevant intervals O1×O2 ∪ O(t); O(n³) adjustments | Lemma C's interval families are **established**; Phase 1's omission of O(t) was an implementation defect, not a gap in the literature |
| Derrien, Petit, CP 2014 (arXiv 1310.5564 FULL) | FULL (precursor) | reduced sufficient set | further reduction possible; not needed |
| Ouellet, Quimper, CPAIOR 2018 | FULL | O(n log² n) checker; Monge structure | faster than our O(n² log n); not claimed as ours |
| Tesch, CP 2016 / 2018 | ABSTRACT | O(n² log n) propagation; energetic edge-finding | candidate for W4 |
| Carlier, Sahli, Jouglet, Pinson, EJOR 2020 / IJPR 2021 | slides FULL | O(n²) adjustments; O(α(n) n log n) checker | none |
| **Carlier, Pinson, Sahli, Jouglet, RAIRO 2025** | ABSTRACT + slides | **exact constructive energetic bound under a uniform deadline shift** | **closest prior art to Theorem P**; narrows our claim to the information-induced, heterogeneous, budgeted case |
| Klein, Scholl 1999; Baptiste, Demassey 2004; Brucker, Knust 2000 | ABSTRACT / FULL | destructive bounds by scanning or bisecting the trial makespan | S1 bisection is this method; S2 is exact instead |
| Artigues, Lopez 2015 | metadata | energetic reasoning with a continuous energy resource | different kind of budget |
| Schutt et al. 2011 | metadata | explanations for cumulative overloads | analogue of our conflict provenance (bound literals, not worlds) |

## Contingent, conditional and stochastic scheduling

| Work | Access | Model | Overlap |
|---|---|---|---|
| Rintanen ICAPS 2013 | FULL | contingent resources and tasks; unary; complexity only | information semantics; no bounds |
| CSTN family: Tsamardinos et al. 2003; Hunsberger, Posenato 2015, 2018; Comin, Rizzi 2015; Cairo et al. 2016 | FULL (IJCAI 2018) | labelled temporal propagation, π-dynamic consistency | temporal analogue of start transfer and world-subset conflicts; **no capacity, no expectation** |
| CSTNUR (Combi et al., JAIR 2019) | FULL | "resources" are agents, not capacity | none |
| Igelmund, Radermacher 1983; Möhring, Stork 2000; **Stork 2001** | FULL (thesis) | stochastic RCPSP policies, nonanticipativity | **Lemma 6.4.3 fails for adaptive policies.** Our X3/X4 avoid assuming an order; see EXPECTED_RELAXATION_PROOF |
| Goel, Grossmann 2006; Jonsbråten et al. 1998; Boland et al. 2016 | ABSTRACT | decision-dependent uncertainty, conditional nonanticipativity | MILP analogue of separation; no energetic reasoning |
| Colvin, Maravelias 2008–2010 | ABSTRACT | test scheduling with endogenous outcomes and resources | closest application; full MILP with no relaxation theory |
| Vilím et al. 2005; Beck, Fox 2000; Laborie 2003 | metadata | optional activities, decision-based presence | presence is decided, not revealed |

## Claim-by-claim verdict

| # | Phase 2 claim | Verdict | Wording we will use |
|---|---|---|---|
| 1 | Complete fixed-query separator | **EQUIV** (BLN, Derrien–Petit) | "We use the classical BLN characterization, prove it self-containedly for rational data, and repair the Phase 1 implementation." |
| 2 | Original window transfer under shared capacity | SPEC (temporal CSTN) / NONE (with capacity) | "We extend conditional latest-start reasoning to cumulative resources whose contention delays observations." |
| 3 | Exact parametric scalar relaxation | SPEC (Carlier et al. 2025, uniform shift) | "We generalize exact constructive energetic bounds to information-induced job sets and windows, with heterogeneous slopes and budgets." |
| 4 | Finite candidate set including zero crossings | SPEC | as in 3; refuted smaller candidate sets are reported |
| 5 | Global scalar relaxation certificates | NONE found (not exhaustive) | "independently checkable coverage certificates" |
| 6 | World-subset deadline conflicts → expected bounds (X3–X6) | NONE found (not exhaustive) | "expected-objective bounds from world-subset deadline conflicts, valid for adaptive policies" |
| 7 | Flexible shared-capacity exact reference | method ESTABLISHED (AND-OR search) | a validation instrument, not a contribution |
| 8 | Conflict-guided realization | heuristic; no novelty claim | supplementary |

Remaining manual checks: Derrien–Petit CP 2014 case table; BLN proposition and
page numbers; full text of Carlier et al. RAIRO 2025.
