# Diagnostics: retained Phase 2 archive and new Phase 3 package (task Section 226)

## Retained Additional Phase 2 independent diagnostic archive

**Location.** The supplied archive is kept unchanged:

- in the frozen Phase 2 run: `outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r3/diagnostics/`;
- in the Phase 3 run: `additional-phase3-20261205-r2/diagnostics_phase2/`;
- in the delivery: `delivery/audit-package.zip → diagnostics_phase2/`.

**Contents.**

- `README.md` and `SHA256SUMS`;
- `counterexamples.py` and `counterexamples.json`;
- `recheck.py`, `strict_smt.py` and `coupling_diagnostic.py`, with their JSON outputs;
- `independent_summary.json`.

**Integrity.** Check with `(cd diagnostics_phase2 && sha256sum -c SHA256SUMS)`.

**Disposition of every finding.** All findings were reproduced against the frozen Phase 2 code before any repair
(`counterexamples/phase2_frozen_reproduction.json`) and repaired or scope-restricted (PHASE2_CORRECTNESS_REPAIRS.md):

| finding in the archive | Phase 3 record |
|---|---|
| strict-local optional dispatch (12 vs 11) | C-3 |
| lex / affine-charge DP (34/3 vs 32/3; (10, 4/3) vs (10, 2/3)) | C-4 |
| forged global scalar certificate (13/3) | C-1, C-2, C-9 |
| historical checker weakness (forged exact interval) | C-8 |
| three-job deadline/charge coupling witness (X6 = 6 < 19/3) | T3.10 (W01); closed by X7/LD/LE |
| 10 raw positive gaps ≤ 1e-9 | residual group, removed by the C-5 ray root |
| 24 material attained X5 gaps (coupling diagnostic) | Population C, GAP_DIAGNOSIS.md |

## New Phase 3 diagnostic package (`delivery/audit-package.zip`)

| component (Section 226) | content | reproduce |
|---|---|---|
| previously discovered defect reproductions | `counterexamples/phase2_frozen_reproduction.json` | REPRODUCIBILITY.md items 3–8 |
| verified repair regressions | `diagnostics_phase3/repair_*/results.json`; `tests/parsec_vl/test_capacity_phase3.py` | `pytest -q tests/parsec_vl/test_capacity_phase3.py`; `phase3 stage repair_scalar|repair_flexible|repair_fresh|repair_history` |
| new structural witnesses | `diagnostics_phase3/witness/` (29; 88/88 checks), `lambda/` | `phase3 stage witness`; `phase3 bounds --instance instances/W01-three-operation.json --exact` |
| failed theorem counterexamples | W02, W22, W23b, W24, W25 rows; O3.1 refuted (GAP_DIAGNOSIS.md) | `phase3 stage witness` |
| independent physical reference results | `expected_optimum`, `robust_optimum` and cut validation in every population stage | `phase3 stage tiny|interaction|broad` |
| substantive-gap classifications | `diagnostics_phase3/gaps/` | `phase3 stage gaps` |
| mechanism-specific ablations | LA…LE, X7, X10 and B4 columns in `tiny`, `interaction`, `broad`, `development` | `phase3 tables` (T06, T07, T21, T23) |
| historical reconciliation | `diagnostics_phase3/repair_history/`, `historical/`, `audits/historical_counts.json` | `phase3 stage repair_history`; `scripts/capacity3_manifests.py` |
| semantic certificate corruptions | `diagnostics_phase3/corruption/` (88 rows: 48 classes, 18 controls) | `phase3 stage corruption` |
| proof dependency examples | `certificates/W01_implication_D34.json` (11-step cone) | `phase3 certify --instance instances/W01-three-operation.json --deadlines 3,4 --target PRESENT:1:2` |
| defects found in the final run | C-11 (X10 time limit), C-12 (PSPLIB reporting): PHASE3_DEFECTS_AND_DEVIATIONS.md; `logs/task_budget_*.json`; `audits/psplib_supplement.json` | `scripts/capacity3_task_budget.py`; `scripts/capacity3_psplib_supplement.py --out <run>` |
| final independent audit | `audits/audit.json` | `phase3 audit --out <run>` |

Here `phase3` stands for `.venv/bin/python scripts/parsec.py research capacity phase3` with
`--out <new directory>`, as in REPRODUCIBILITY.md.
