# Development and attempt ledger (task Sections 149–152)

Failure categories follow Section 150:

- IMPLEMENTATION_DEFECT;
- DERIVATION_ERROR (a hand derivation was wrong; the code was right);
- SEMANTIC_GAP (an unstated assumption);
- SOLVER_LIMITATION;
- DESIGN_REVISION;
- NEGATIVE_RESULT.

Every entry below happened during Phase 3. None was hidden or rewritten.

| # | attempt | outcome | category | resolution | evidence |
|---|---|---|---|---|---|
| 1 | Reproduce the supplied Phase 2 diagnostics before any repair | all six frozen counterexamples reproduced against the unmodified code (local event 12 vs 11; lex; affine 34/3 vs 32/3; false 13/3 accepted; forged historical accepted; X6 = 6 < 19/3) | — | basis for C-1…C-9 | `counterexamples/phase2_frozen_reproduction.json` |
| 2 | Scalar certificate v1 sampled exclusion | false root accepted | IMPLEMENTATION_DEFECT (Phase 2) | C-1 sufficient-argument coverage; full-scan fallback for 17 left neighbourhoods | PHASE2_CORRECTNESS_REPAIRS.md |
| 3 | First witness run (29 witnesses) | hand-derived expectations failed on W18, W23 and W24 | DERIVATION_ERROR | the expected values of W18, W23 and W24 were re-derived by hand; W23 and W24 were redesigned to give the third world slack so that the stated mechanism is the *only* one. W18 is now documented as needing level E. No engine semantic failure was involved; the corrected checks pass in r2 | `witness/results.json`; ANALYTICAL_WITNESSES.md |
| 4 | Ambiguous-order variant W23b | the engine derives nothing, as expected | NEGATIVE_RESULT | recorded as N3.5; only groups close W23 | ANALYTICAL_WITNESSES.md |
| 5 | Symbolic V19 (group arithmetic) as one nonlinear z3 query | z3 ignored the timeout on the nonlinear query; forked workers deadlocked inside z3 | SOLVER_LIMITATION | exact Gauss–Jordan vertex enumeration with one QF_LRA query per vertex; spawn-started pool; UNSAT for m = 3 and 4 (the sizes where X10 is used) and SAT overweight control for both | PARAMETER_SYMBOLIC_VERIFICATION.md |
| 6 | PSPLIB lower-bound job (first design: one engine call at the Phase 2 root) | could not exceed the Phase 2 root by construction | DESIGN_REVISION | iterate verified engine conflicts: up to 30 rounds at levels B and E, every certificate checked before the shift is applied | `psplib/results.json` |
| 7 | Smoke runs (four scratch runs) | first smoke: the historical stage was too slow for smoke limits; the audit failed on the param-063 limit | IMPLEMENTATION_DEFECT (tooling) | smoke limit on reconciliation; the audit falls back to the corruption-suite forged root | scratch only; not scientific evidence |
| 8 | Pilot full run r1 | crash (UnboundLocalError) in `charge_cells` on `broad-terminal-078` | IMPLEMENTATION_DEFECT (Phase 2 latent) | exposed C-10: stale inner status could skip a cell and overstate X6. Fixed. r1 stopped (sources changed mid-run would break identity) and retained as a pilot; r2 launched from a fresh freeze | `additional-phase3-20261205-r1/logs/full.log`; PHASE2_CORRECTNESS_REPAIRS.md |
| 9 | Assumption audit of T3.1 | the proof needs positive duration for positive-demand identities (A7); the engine and checker do not test it | SEMANTIC_GAP | A7 added to the ledger; 0 violations in all populations; guard deferred to Phase 4 P0-1 (it would change the frozen source identity) | ASSUMPTION_LEDGER.md; RESOURCE_ORDER_PROOF.md |
| 10 | Regression "master without Phase 2 cuts reaches 19/3" | it gives 17/3. The Phase 2 floors contribute part of the W01 lift | DERIVATION_ERROR (test expectation) | test replaced by monotonicity and duplicate-invariance assertions | `tests/parsec_vl/test_capacity_phase3.py` |
| 11 | Documentation claim "SEP_CLOSURE contributed to no certificate" | false: it appears in 5 certificates, but never raises a value beyond level D | DERIVATION_ERROR (documentation) | statement corrected from rule counts | CONDITIONED_SEPARATION_PROOF.md §4 |
| 12 | Gap attribution of flex-131 | the first improving arm (LB) was initially read as the closing arm | DERIVATION_ERROR (documentation) | X10 closes it; attribution computed by `capacity3_exhibits.attribution` | GAP_DIAGNOSIS.md |
| 13 | Stronger robust path | the conditioned engine at the robust root closes 1 of 6 retained robust gaps | NEGATIVE_RESULT | recorded | T05 |
| 14 | Packing gaps flex-034, -070, -106 | no Phase 3 rule detects the nonpreemptive obstruction | NEGATIVE_RESULT | recorded as CJ3.2 (untested); not pursued (stop rule) | GAP_DIAGNOSIS.md |
| 15 | Historical stage of r2 | stalled at 38/57 checkpoints for 31 minutes; a profile showed one X10 group call enumerating 2^n subsets inside a single search node, past its 10 s budget | IMPLEMENTATION_DEFECT (Phase 3, termination only) | recorded as C-11; frozen sources unchanged; supporting stages run under the external per-task budget PD-1 (`scripts/capacity3_task_budget.py`, 1,800 s); limited tasks are reported as not evaluated; repair deferred to Phase 4 P0-1b | PHASE3_DEFECTS_AND_DEVIATIONS.md; `logs/task_budget_*.json` |
| 16 | PSPLIB stage of r2 | 2 of 48 tasks (j3013_6, j3029_8) ERROR: Fraction compared with a JSON string after the bounds were computed | IMPLEMENTATION_DEFECT (Phase 3, reporting only) | recorded as C-12; supplementary recomputation with typed inputs (`scripts/capacity3_psplib_supplement.py`): equal to the root and to Phase 2 on all four rows; the stage keeps its ERROR rows | `audits/psplib_supplement.json` |
| 17 | First audit of r2 | bracket check failed on 9/9 brackets | IMPLEMENTATION_DEFECT (audit tooling) | the check mixed the direct-relaxation scale (`X5_upper`, width) with X5 (which includes the base charge); corrected to `width > 0` and `X5 ≥ upper − width`; holds on 9/9 | `scripts/capacity3_audit.py`; PHASE3_DEFECTS_AND_DEVIATIONS.md |
| 18 | Symbolic documentation | the docs stated V19 for m = 2, 3, 4 and "controls SAT"; the run covers m = 3, 4, and the W23b equality control is UNSAT (no power there) | DERIVATION_ERROR (documentation) | corrected from the r2 rows | PARAMETER_SYMBOLIC_VERIFICATION.md |

## Runs

| run | role | status |
|---|---|---|
| `additional-phase3-20261205-r1` | pilot full run | **superseded** (C-10). Retained unchanged |
| `additional-phase3-20261205-r2` | final run, frozen source identity in `preregistration.json`; supporting stages completed under PD-1 | principal evidence |
| scratch smoke runs | debugging only | not evidence; not delivered |
