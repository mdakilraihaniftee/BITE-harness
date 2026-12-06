# Additional Phase 4 handoff (task Sections 216–218)

**Default purpose:** independent mathematical review, consolidation, final certificate verification,
closest-prior-art differentiation and publication preparation.

**Stop classification:** STOP_NEW_METHODS_REPAIR_AND_VERIFY_ONLY (FINAL_STOP_DECISION.md).

## Answers to Section 217

1. **Strongest established result across the project?** The observe-early/commit-late normal form, with the exact
   greatest deadline table and least-acquisition characterization (original theory). It is complete and exact.
   Theorem P (Phase 2) is the strongest exact relaxation result.
2. **Strongest Phase 3 result?** T3.4 with T3.2: capacity-conditioned separation forces irreversible acquisitions.
   T3.7 lifts it to certified parametric deadline–charge cuts.
3. **A genuinely differentiated theorem?** Plausibly. No equivalent was found in a targeted search. Not established
   beyond that (no human review; search not exhaustive).
4. **Which theorem defines the main contribution?** T3.4 + T3.7, presented with the normal form as background.
5. **Most urgent human review?** T3.2 (the common-launch step under post-observation semantics), then T3.4 (strict
   boundary) and T3.7 (interval endpoints).
6. **Assumptions most likely to be criticized?**
   - A2: noninformative discretionary identities.
   - A4: world-invariant releases.
   - A7: positive durations, unenforced.
   - Two- to four-world support.
7. **Claims to narrow before submission?**
   - The "12 retrospective closures": one topology family.
   - X11 headline: report X9 (relaxation-only, 68/106) next to X11 (88/106).
   - Originality wording: "no equivalent found".
8. **Results needing independent reproduction?** The confirmatory D/F/G stages; Population C attribution; the
   corruption suite; W01/λ analytics.
9. **Incomplete certificate checks?** A7 is not tested. The checker shares model and energetic-separator code with
   the engine. Separately, the X10 reference has a non-cooperative time limit (C-11; termination, not soundness).
10. **Unresolved prior-art equivalences?** Dynamic controllability with cumulative resources; robust and stochastic
    job-shop bounds; Derrien–Petit and BLN page-level details (inherited).
11. **Benchmark evidence for the paper?** W01 + λ sweep; Population C attribution (with the family caveat); the
    confirmatory D/F/G headline with arms (T06, T07, F-figures); validation counts.
12. **Supplementary evidence?** Historical (H), PSPLIB (I), symbolic (J), scaling (K), Phase 2 repairs, X10/B4
    comparators.
13. **Negative results to include?**
    - LB never improves X6.
    - SEP_CLOSURE never changes a value.
    - Packing gaps remain.
    - X10 > LE on 30/165.
    - No material historical or external gains (one historical interval narrowed by about 1%; six not evaluated).
    - Robust path 1/6.
14. **Historical counts needing final reconciliation?** None open. All planner counts reproduced
    (`audits/historical_counts.json`). Keep the 49 vs 53 distinction explicit.
15. **Unsupported practical claims?** Production benefit; real-workload gains; scalability of X10/B4/references.
16. **Notation to unify?**
    - `δ` (normalized) versus `δ^π` (physical).
    - `SEP0` versus `SEP`.
    - X-level numbering across phases (X1–X11 versus LA–LE).
    - EARLIEST/LATEST versus `e`/`q` tables.
17. **Strongest final proofs?** CONDITIONED_SEPARATION_PROOF.md, ACQUISITION_FORCING_PROOF.md,
    JOINT_DEADLINE_CHARGE_THEORY.md, EXPECTED_COUPLING_RELAXATION.md and INFORMATION_CAPACITY_FEEDBACK.md.
18. **Source modules?** `capacity_conditioned.py` (engine), `capacity_conditioned_check.py` (checker),
    `capacity_joint_master.py` (master, X10, B4), `capacity_joint_reference.py` (reference) and
    `capacity_phase3_method.py` (hierarchy).
19. **Additional mathematical development necessary?** No.
20. **Restricted theorem remaining?** None required. CJ3.1 and CJ3.2 are recorded as open and out of scope.
21. **Another external benchmark campaign?** No.
22. **Another live-agent experiment?** No.
23. **Explicitly excluded from Phase 4?** New propagation rules, packing cuts, new populations, GPU or paid runs, and
    widening novelty claims.
24. **Publication blockers?** Human review (P0-2); the A7 guard (P0-1); the C-11 time-limit repair (P0-1b); the
    narrowed claims (P0-3); a literature check (P1-1); a clean-room reproduction (P1-2).
25. **Order for closing them?** P0-1 with P0-1b (one shared re-run) → P0-3 → P0-2 (reviewers read the narrowed
    text) → P1-1 → P1-2 → P2-1.

## Tasks (Section 218 format)

### P0-1: Enforce assumption A7 in engine and checker

| field | content |
|---|---|
| priority | P0 |
| issue | T3.1 assumes positive duration for positive-demand identities (A7). Neither the engine nor the checker tests it, so a violating model could receive an invalid ORDER fact |
| affected claims | T3.1 and everything that depends on ORDER (T3.5, T3.7, T3.12) |
| current evidence | 0 violating models in every Phase 3 population (audit); the proof is correct under A7 |
| limitation | unenforced assumption |
| required action | reject with `UNSUPPORTED_ZERO_DURATION_DEMAND`, or skip ORDER for such pairs, in `Engine.orders` and in `verify`. Add a regression with a zero-duration demanding identity |
| independent verification | new regression; corruption class with a zero-duration ORDER; re-run of the frozen pipeline into a new directory; values must be identical (0 affected models) |
| benefit | removes the only known unenforced soundness assumption |
| computation | one full run (about the r2 wall time), CPU only |
| completion | regression passes; new run identical in all values; audit PASS |
| stop | if any value changes, stop and record a correction record (C-13) before anything else |
| files | `capacity_conditioned.py`, `capacity_conditioned_check.py`, `capacity_phase3_corruptions.py`, `tests/parsec_vl/test_capacity_phase3.py` |
| artifacts | RESOURCE_ORDER_PROOF.md, ASSUMPTION_LEDGER.md |

### P0-1b: Cooperative time limit in the exact group reference (C-11) and PSPLIB typing (C-12)

| field | content |
|---|---|
| priority | P0 |
| issue | `capacity_joint_reference.batches` enumerates every subset of the eligible operations inside one search node without checking the budget. X10 calls on larger models can run far past `group_reference_seconds` (C-11) |
| affected claims | none on soundness; termination of every stage that computes X10; the historical population (models limited under PD-1); machine-dependence of X10 near the budget |
| current evidence | profile of `pub-larger-006`; r2 historical stall; PHASE3_DEFECTS_AND_DEVIATIONS.md |
| limitation | budget-limited historical models are not evaluated |
| required action | check the budget inside `batches` (for example every 1,024 subsets) and return LIMIT; add a per-task timeout to `capacity_runner.stage`, recording a LIMIT row. In the same change, parse the retained Phase 2 PSPLIB values as rationals (C-12) |
| independent verification | regression with ≥ 25 eligible operations returning within twice the budget; re-run into a new directory together with P0-1; all non-historical values identical |
| benefit | removes the only known termination defect; the historical population becomes fully evaluable |
| computation | shared with the P0-1 re-run |
| completion | regression passes; the new run finishes without PD-1 |
| stop | any changed value on a non-historical row: record C-13 and stop |
| files | `capacity_joint_reference.py`, `capacity_runner.py`, `capacity_phase3_study.py` (C-12), `tests/parsec_vl/test_capacity_phase3.py` |
| artifacts | PHASE3_DEFECTS_AND_DEVIATIONS.md |

### P0-2: Independent human mathematical review

| field | content |
|---|---|
| priority | P0 |
| issue | No result has had human review |
| affected claims | T3.2, T3.4, T3.5, T3.7, T3.8; Phase 2 event-driven dominance (recorded as "PROVED (sketch)") |
| current evidence | written proofs; checker; symbolic V11–V17 (bounded); exact-reference validation |
| limitation | machine evidence is bounded or instance-level |
| required action | a reviewer checks each proof against THEORY.md §1–2 semantics, with the explicit focus points: the common-launch step, the strict/equality boundary, interval endpoints and acyclicity |
| independent verification | the reviewer's written report |
| benefit | moves theorems from "written proof" to "reviewed" |
| computation | none |
| completion | signed-off review notes per theorem; corrections applied as correction records |
| stop | any error found: fix the proof or narrow the statement; do not add new results |
| files | `docs/icaps2027/capacity_phase3/*_PROOF.md`, JOINT_DEADLINE_CHARGE_THEORY.md, EXPECTED_COUPLING_RELAXATION.md |
| artifacts | THEOREM_REGISTER.md |

### P0-3: Narrow and freeze the manuscript claims

| field | content |
|---|---|
| priority | P0 |
| issue | The headline X11 mixes the new mechanism with reference-dependent X10. The retrospective closures share one family |
| affected claims | CLAIMS.json `expected_hierarchy`, `retrospective_target`, `forcing_mechanism` |
| current evidence | `NUMBERS_FREEZE.json → attribution` |
| limitation | — |
| required action | report X7, X9 and X11 side by side. State the deep-family caveat. Use "no equivalent found" for originality |
| independent verification | a second reader checks every number in the paper against `NUMBERS_FREEZE.json` |
| benefit | removes the main reviewer objection about inflated gains |
| computation | none |
| completion | every number in the paper traced to a frozen key |
| stop | — |
| files | `scripts/capacity3_exhibits.py` (attribution) |
| artifacts | the report, CLAIMS.json |

### P1-1: Closest-prior-art check (dynamic controllability with resources)

| field | content |
|---|---|
| priority | P1 |
| issue | A paper on conditional temporal networks with cumulative resources, or on decision-dependent scheduling with forcing rules, would be the closest prior art to T3.2/T3.4 |
| affected claims | Gate G; LITERATURE_MATRIX.md verdicts |
| current evidence | targeted search: none found |
| required action | full-text reading of the CSTN/CSTNU-with-resources and decision-dependent-scheduling literature through institutional access |
| independent verification | a second reader |
| completion | every verdict row has FULL access, or is narrowed |
| stop | if an equivalent is found, reclassify T3.4 as a specialization and narrow the paper accordingly |
| artifacts | LITERATURE_MATRIX.md, `literature-matrix.json` |

### P1-2: Clean-room reproduction

| field | content |
|---|---|
| priority | P1 |
| issue | Reproduction has been done only by the packager's `--verify` on the same machine |
| required action | on a fresh checkout: `bash scripts/run_icaps_capacity_phase3.sh full --out <new>`; compare NUMBERS_FREEZE keys |
| completion | identical exact values (timing-limited rows excepted and listed) |
| stop | on a discrepancy: report it; do not patch silently |
| artifacts | REPRODUCIBILITY.md, `delivery/` |

### P2-1: Optional presentation of the W01 frontier

| field | content |
|---|---|
| priority | P2 |
| issue | The analytical λ-frontier of W01 is the clearest illustration |
| required action | one figure and one paragraph; no new computation (lambda stage frozen) |
| completion | figure in the manuscript |
| stop | — |
