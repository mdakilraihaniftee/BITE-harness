# Paper contribution selection and outline (Sections 108–113, 120–121)

## Principal contributions

- **C1. Exact capacity-free acquisition structure.**
  - Main paper: NF (statement plus proof sketch); LA and MB (statement and proof); T1 (closed form, credited to DC
    propagation).
  - Exact regime: ample capacity, timed contract.
- **C2. Transfer to physical resource constraints.**
  - C2 lemma (relaxation monotonicity).
  - In the finite-capacity regime the characterizations become *necessary* conditions.
- **C3. Capacity-conditioned information and acquisition feedback.**
  - T3.2 (separation) and T3.4 (forcing; strict inequality); the W01 running example.
  - T3.8 master validity with certified PRESENT/INFEASIBLE cuts (T4.1–T4.3 in brief).

## Exactness distinction (must appear in the introduction and the conclusions)

- **Exact regime.** Least paid sets, minimum budgets and greatest starts are characterizations.
- **Finite-capacity regime.** All results are valid necessary deductions and lower bounds. Exactness is claimed per
  instance only, where an exact original reference, an original replay and a strict-below SMT query agree.

## Main-paper theorems

NF, T1, LA, MB, C2 (lemma), T3.2, T3.4, T3.8, plus the W01 frontier (T3.10–11).

## Supplementary material

- T3.1, T3.3, T3.5 (with the rule matrix), T3.6 (restricted), T3.7, T3.9, T4.1–T4.3.
- Theorem P; the complexity results.
- Negative boundary results N3.x; the reference contract; the symbolic verification.
- The historical and PSPLIB evidence.

## Main-paper evidence

- **Table 1.** Confirmatory 318 records: the X6 gap, and X7/X9/X11 closed and material counts, overall and per
  sampled/structured cohort.
- **Table 2.** Comparators: LE vs X10, and LE vs B4, on the 165 models with three or more worlds.
- **Table 3.** The 29 substantive retrospective gaps, with dispositions and the deep-family concentration.
- **Figure 1.** The W01 vector figure: separation delayed 1 → 3, forced purchase of K in B, and OPT(λ) with the
  transition at 1/2.

## Limitations that must remain visible (Section 113)

- No exact finite-capacity or expected optimization.
- LE is not exact (7 substantive gaps unchanged).
- The mechanism closures are concentrated in the deep family.
- Generic scenario grouping beats LE on 30 of 165 models.
- 0/96 PSPLIB improvements over the strongest Phase 2 bound; no material historical gain.
- No general speedup: exact search is as fast or faster on tiny models.
- Certificate soundness is relative to the documented rules.
- HUMAN_REVIEW_PENDING; the prior-art review is partly abstract-only.

## Candidate title

"Capacity-Conditioned Information: Exact Acquisition Structure and Certified Cross-World Purchase Deductions for
Deadline-Constrained Scheduling Under Progressive Information"

Shorter alternative: "When Contention Delays Information: Certified Purchase Deductions under Progressive
Information".

## Eight-page allocation

| Section | Pages |
|---|---|
| 1 Introduction (W01 teaser, the two regimes, contributions) | 1.0 |
| 2 Model and notation | 0.75 |
| 3 Exact acquisition structure (NF, T1, LA, MB) | 1.5 |
| 4 Finite capacity: transfer, separation, forcing (C2, T3.2, T3.4; W01 figure) | 1.5 |
| 5 Certified cuts and expected master (T3.7, T3.8, T4.x in brief; algorithm box) | 1.0 |
| 6 Evaluation (Tables 1–3; comparators; limitations) | 1.5 |
| 7 Related work | 0.5 |
| 8 Conclusion and limitations | 0.25 |
