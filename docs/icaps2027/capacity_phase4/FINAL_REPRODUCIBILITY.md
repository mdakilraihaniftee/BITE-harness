# Final reproducibility (Sections 103–107, 155–156)

Every command below uses an interface that exists in this repository. Commands not executed in this environment are marked as such.

## Environment

```bash
cd <repository root>
export PYTHONPATH=/tmp/parsec-budgeted-ortools:$PWD OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
PY=.venv/bin/python                                   # Python 3.11; z3 via the system libz3 (symbolic stages)
R2=outputs/parsec_vl/icaps2027-capacity/additional-phase3-20261205-r2     # frozen Phase 3 run (read-only)
R4=outputs/parsec_vl/icaps2027-capacity/additional-phase4-20261205-r1     # frozen Phase 4 principal run
OUT=outputs/parsec_vl/icaps2027-capacity/additional-phase4-$(date +%Y%m%d-%H%M%S)   # any NEW run
TMPD=$(mktemp -d)
```

**Dependencies.**
- OR-Tools (`/tmp/parsec-budgeted-ortools`) is needed only by the Phase 1 comparator inside `lower_bounds`. Every stage runs with `cp_seconds=0`.
- PSPLIB is read from `/tmp/parsec-capacity-psplib/j30.sm.tgz`, the public j30 archive. It is not redistributed.
- No GPU, network or paid service is used.

## Two reproduction modes

- **Mode A (standalone core).** Runs from the `standalone-core.zip` archive with the Python standard library alone. The archive includes the Phase 2 parametric population and the historical inputs that the forgery check rebuilds. z3 is optional: the V16 check needs z3, here the system libz3 through ctypes; it is not pip-installed in `.venv`.
  - It reproduces the seven defect-regression suites, the five Phase 3 counterexamples (repaired), the param-063 and historical forgeries, the W01 demonstration and the V16 defect.
  - Command 37. About 5 s.
- **Mode B (full).** `scripts/run_icaps_capacity_phase4.sh full --out $OUT`.
  - Reruns every stage on the frozen populations (23 stages; about 45 min wall clock with 12 workers, dominated by two scaling layouts).
  - Then runs the registers, analysis, demonstration and audit.

The launcher refuses the r2 directory. A directory frozen with a different source identity is refused by the stage driver.

## Launcher (Section 156): implemented interface

```bash
scripts/run_icaps_capacity_phase4.sh smoke   --out "$OUT"   # Phase 4 tests + new stages + 2-task slices of the main stages
scripts/run_icaps_capacity_phase4.sh repairs --out "$OUT"   # tests + checks, counterexamples, symbolic4
scripts/run_icaps_capacity_phase4.sh verify  --out "$OUT"   # smt_strict, legacy certificates, v16_rerun, analysis, audit
scripts/run_icaps_capacity_phase4.sh full    --out "$OUT"   # all stages + registers + analysis + demo + audit
scripts/run_icaps_capacity_phase4.sh package --out "$OUT"   # 8 archives + clean-extraction verification
```

Without `--out`, a new timestamped directory is used. Option: `--workers N` (default 12). The commands below that read the frozen records use `$R4`. To regenerate, substitute `$OUT`.

## The 42 commands (Section 155)

| # | Purpose | Command |
|---|---|---|
| 1 | Starting-state inspection | `$PY scripts/capacity4_starting_state.py --out $OUT` → `$OUT/starting-state.json` |
| 2 | Previous run identity | `test "$(sha256sum $R2/preregistration.json \| cut -d' ' -f1)" = "$(cat $R2/preregistration.sha256)" && (cd $R2/delivery && sha256sum -c SHA256SUMS)` |
| 3 | Diagnostic archive extraction | `unzip -q $R2/PARSEC_VL_Additional_Phase3_Independent_Diagnostics.zip -d $TMPD/p3diag && unzip -q $R2/PARSEC_VL_Additional_Phase2_Independent_Diagnostics.zip -d $TMPD/p2diag` |
| 4 | Diagnostic checksums | `(cd $R2/diagnostics_phase3 && sha256sum -c SHA256SUMS) && (cd $R2/diagnostics_phase2 && sha256sum -c SHA256SUMS)` |
| 5 | Frozen DEADLINE counterexample (frozen Phase 3 source) | `mkdir $TMPD/r2 && unzip -q $R2/delivery/review-evidence-anonymous.zip -d $TMPD/r2 && (cd $TMPD/r2 && PYTHONPATH=. $OLDPWD/$PY $OLDPWD/$R2/diagnostics_phase3/counterexamples.py)`. Prints `deadline_scope.forged = JOINT_DEADLINE_CHARGE_CONFLICT_VERIFIED`, `cut_scope.forged_master.value = 13/2`, `require_optional.default.status = INFEASIBLE_PROVEN`. Verified in this environment. |
| 6 | Repaired DEADLINE regression | `$PY -m pytest -q tests/parsec_vl/test_capacity_phase4.py -k "deadline"` |
| 7 | Invalid 13/2 master (frozen) | command 5 (field `cut_scope`); Phase 4 record: `$R4/counterexamples/phase3_frozen_counterexamples.json` |
| 8 | Repaired conversion regression | `$PY -m pytest -q tests/parsec_vl/test_capacity_phase4.py -k "conversion or 13_over_2"` |
| 9 | Required-optional reference (frozen) | command 5 (field `require_optional`) |
| 10 | Repaired reference regression | `$PY -m pytest -q tests/parsec_vl/test_capacity_phase4.py -k "reference_controls or required_optional"` |
| 11 | Cooperative time budgets | `$PY -m pytest -q tests/parsec_vl/test_capacity_phase4.py -k budget` |
| 12 | PSPLIB rational parsing | `$PY -m pytest -q tests/parsec_vl/test_capacity_phase4.py -k numeric` |
| 13 | A7 validation | `$PY -m pytest -q tests/parsec_vl/test_capacity_phase4.py -k semantic` (rows `A7-*`) |
| 14 | INFORMATION_EVENT scope | `$PY -m pytest -q tests/parsec_vl/test_capacity_phase4.py -k "semantic or capability"` |
| 15 | V16 symbolic checks | `$PY scripts/capacity4_run.py stage symbolic4 --out $OUT && $PY scripts/capacity4_run.py stage v16_rerun --out $OUT` |
| 16 | Rule-level certificate audit | `$PY scripts/capacity4_run.py stage checks --out $OUT` (7 suites) and `$PY scripts/capacity4_audit.py --out $R4` (group C) |
| 17 | W01 analytical reproduction | `$PY scripts/capacity4_run.py stage witness --out $OUT && $PY scripts/capacity4_run.py stage lambda --out $OUT` |
| 18 | Retained scalar certificates | `$PY scripts/capacity4_run.py stage repair_scalar --out $OUT` |
| 19 | Flexible reference | `$PY scripts/capacity4_run.py stage repair_flexible --out $OUT && $PY scripts/capacity4_run.py stage flexible --out $OUT` |
| 20 | Confirmatory references | `for s in tiny interaction broad; do $PY scripts/capacity4_run.py stage $s --out $OUT; done` |
| 21 | Strict-below SMT | `$PY scripts/capacity4_run.py stage smt_strict --out $OUT` (636 queries) |
| 22 | Retained semantic cut verification | included in command 20 (`cut_validation` per row); totals in `FINAL_NUMBERS_FREEZE.json: aggregate.cuts` |
| 23 | Confirmatory certificate verification | included in command 20 (`certificates_verified`, `certificates_rejected`); audit group B |
| 24 | Scaling certificate verification | `$PY scripts/capacity4_run.py stage scaling --out $OUT` (`certificates_verified` per row) |
| 25 | Historical reconciliation | `$PY scripts/capacity4_run.py stage repair_history --out $OUT` |
| 26 | Historical open intervals | `$PY scripts/capacity4_run.py stage historical --out $OUT` |
| 27 | External overlays (PSPLIB) | `$PY scripts/capacity4_run.py stage psplib --out $OUT` |
| 28 | Scaling | command 24; long-loop explanation: `$PY scripts/capacity4_cutloop_profile.py --out $R4` |
| 29 | Deduplicated evidence analysis | `$PY scripts/capacity4_analysis.py --out $R4` (fields `aggregate.numeric_models_without_names`, `aggregate.labelled_structure_keys`) |
| 30 | Final numerical audit | `$PY scripts/capacity4_audit.py --out $R4` → `audits/audit.json`, `VERIFICATION.md` |
| 31 | Table regeneration | `$PY scripts/capacity4_analysis.py --out $R4 && $PY scripts/capacity4_figures.py --out $R4` |
| 32 | Figure regeneration | `$PY scripts/capacity4_figures.py --out $R4 --no-tables` (W01 figure; inherited figures via command 31) |
| 33 | Targeted tests | `$PY -m pytest -q tests/parsec_vl/test_capacity_phase4.py tests/parsec_vl/test_capacity_phase3.py tests/parsec_vl/test_capacity_phase2.py tests/parsec_vl/test_capacity_phase1.py` |
| 34 | Full PARSEC-VL tests | `$PY -m pytest -q tests/parsec_vl` |
| 35 | Full repository tests | `$PY -m pytest -q` |
| 36 | Branch verification | `git rev-parse --abbrev-ref HEAD && git status --short && git log -1 --format=%H` |
| 37 | Standalone clean reproduction (Mode A) | `mkdir $TMPD/core && unzip -q $R4/delivery/standalone-core.zip -d $TMPD/core && cd $TMPD/core && sha256sum -c --quiet SHA256SUMS && PYTHONPATH=. python scripts/capacity4_core.py --out run --expected core_expected.json` |
| 38 | Full reproduction smoke | `scripts/run_icaps_capacity_phase4.sh smoke --out $OUT` |
| 39 | Final archive creation | `$PY scripts/package_icaps_capacity_phase4.py --out $R4 --no-verify` |
| 40 | Archive verification | `$PY scripts/package_icaps_capacity_phase4.py --out $R4` (clean extraction + Mode A + anonymity scan) |
| 41 | Publication draft | `$PY scripts/capacity4_latex.py --figure $R4/figures/w01_figure.pdf`, then compile `docs/icaps2027/capacity_phase4/latex/main.tex` with the AAAI-27 kit (`pdflatex main; bibtex main; pdflatex main; pdflatex main`). **Not executed: no LaTeX engine is installed here.** |
| 42 | Advisor demonstration | `$PY scripts/capacity4_demo.py $R4` → `$R4/demo/advisor_demo_phase4.md` |

Supporting regeneration steps (outputs of the principal run):

- registers: `$PY scripts/capacity4_registers.py --out $R4`;
- claim manifest: `$PY scripts/capacity4_claims.py --out $R4`, which refuses to write if any number disagrees with the freeze;
- legacy-certificate reclassification (C-22): `$PY scripts/capacity4_legacy_normalize.py --out $R4`.
- readiness ratings, classifications, stop decision and Section 154 summary: `$PY scripts/capacity4_stop_decision.py --out $R4`;
- requirements acceptance (gates A–H, P0 items): `$PY scripts/capacity4_acceptance.py --out $R4`.

## Reproducibility audit (Section 107)

`scripts/capacity4_audit.py` has groups A–H:
- A: source and model identity
- B: mathematical counterexamples
- C: certificate semantics
- D: reference scope
- E: numerical evidence
- F: historical and external
- G: reproduction
- H: publication claims

Groups B–D re-execute every previously discovered false claim against the current code and require its rejection. The audit does not rely on stored status fields. It also re-runs the Phase 3 audit groups on the Phase 4 directory. The result is in `$R4/VERIFICATION.md`.
