# Development log (Additional Phase 2, 2026-12-05)

All runs were CPU-only, used 6 workers, and set
`CUDA_VISIBLE_DEVICES=""`. There were no GPU, network-model, paid or live-tool
experiments. Every run directory is retained under
`outputs/parsec_vl/icaps2027-capacity/`.

## Runs

| Run | Role | Outcome |
|---|---|---|
| `additional-phase2-20261205-r1` | pilot 1 | starting state captured; historical reconciliation produced; the 53-vs-3 counterexample preserved; defects found (below) |
| `additional-phase2-20261205-r2` | pilot 2 | all stages and Audits A–H PASS; symbolic population had only 12 distinct structures and one V5 UNKNOWN at 20 s |
| `additional-phase2-20261205-r3` | **final** | preregistration sha `5854b604…`; all stages error-free, Audits A–H PASS; numbers in `NUMBERS_FREEZE.json` |

Comparing the r2 and r3 preregistrations, r3 differs only in:
* the symbolic population digest: 20 distinct structures;
* the protocol field `symbolic_timeout_ms = 60000`;
* the source hashes of `capacity_phase2_cases.py` and `capacity_phase2_study.py`.

Every non-symbolic count is identical between r2 and r3. r3 copies `raw/start`,
`counterexamples/` and `historical-reconciliation/` from the earlier runs: the
starting state is captured once, and reconciliation is deterministic.

## Defects found and fixed during development

1. **Reference D load check.** It checked capacity with the durations of
   `support[0]` only. Fixed: the load is checked in every world of the support.
   Found when Reference D disagreed with CP-SAT on a dedicated model.
2. **Status-name mismatch.** The Phase 1 CP comparator returns `EXACT_OPTIMAL`,
   while a development script expected `OPTIMAL`. The script was fixed; no
   result had been affected.
3. **Invalid observability declaration.** Forcing `public_releases = ∅` on
   tiny models produced `INVALID_OBSERVABILITY_DECLARATION`. The generator now
   skips to the next family instead.
4. **Population C was too easy** at first: roots sat at the floor. An
   interaction generator with 8 kinds was added before the freeze. The pilot
   numbers are retained.
5. **Certificate level not bound.** A W3 certificate verified at W0. The
   checker now binds the level; the mutation `level_changed` is rejected.
6. **Regression-stage signature errors** in `issue()` and in the argument order
   of `verify_interval_certificate`. Fixed.
7. **OverflowError in scaling** from an infinite floor. `floors_of` and
   `hierarchy` now keep `inf` and return `RELAXATION_INFEASIBLE_FLOOR`.
8. **Audit B was over-strict.** It required that no optimum be "newly
   established". Four genuinely new optima exist, so the condition was replaced
   by a check that newly established and previously known are mutually
   exclusive.
9. **Figures.** Fixed a missing import; F01 redesign; F03 now selects a
   W2 > W1 model; F11 changed to a ratio scatter; F17 title.
10. **Symbolic diversity and timeout:** 12 → 20 structures; 20 s → 60 s.
11. **Documentation correction.** The task's five-job witness interval
    `[15/2, 12)` has excess 0. The strict witness is `[8, 12)`.

## Attempted and failed or refuted ideas (retained, not hidden)

* **Smaller parametric candidate sets.** "Paid-set removal dates only" (9/120
  misses) and "incidence thresholds only" (4/120 misses) are both refuted.
* **Practical value of W3 over W2.** W3 improves the root in only 3/192 fresh
  models. Valid, but weak.
* **Guided realization as a better heuristic.** Refuted: it loses more often
  than it wins on matched budgets. It is useful only as an additional candidate
  source.
* **Improving historical lower bounds.** No improvement in 348 records: the
  reconciled lower bound already includes exact references.
* **The larger historical cohort (60).** No interval improvement.
* **X5 exactness everywhere.** 22 fresh models stalled. Their bounds are valid,
  but their exactness is unproven.
* **Mechanisms B (observation reordering) and D (tied repair).** Not
  implemented.

## Environment

The ortools path is `/tmp/parsec-budgeted-ortools`, as in Phase 1. libz3 is
loaded through ctypes. The PSPLIB J30 archive is at
`/tmp/parsec-capacity-psplib/j30.sm.tgz`, verified by sha in Phase 1; it was
not downloaded again. Details: `environment.json` in r3.
