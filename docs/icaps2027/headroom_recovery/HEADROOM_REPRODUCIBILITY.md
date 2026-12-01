# Reproducing Track A (headroom) and Track D (recoverable admission)

All commands run from the repository root with the project environment (`.venv`). Track A and
Track D experiments are CPU-only. If anything is ever launched on a GPU, keep `CUDA_VISIBLE_DEVICES=1,2,3`
so GPU 0 stays free for another user. Only the pending real-tool study would need one.

Prerequisite: the archived publication study at
`outputs/parsec_vl/icaps2027-publication/final/`. It is verified with
`bash scripts/run_icaps_publication.sh --verify outputs/parsec_vl/icaps2027-publication/final`.

## Track A

| Purpose | Command | Output |
|---|---|---|
| Smoke (two development cases plus bound and closure tests) | `bash scripts/run_icaps_headroom.sh --smoke outputs/parsec_vl/icaps2027-headroom/smoke` | `…/smoke/admission_development/raw/` |
| Freeze the protocol | `.venv/bin/python scripts/parsec.py research headroom freeze RUN --protocol docs/icaps2027/headroom_recovery/headroom_analysis_protocol.json` | `RUN/analysis_protocol.json` plus its `.sha256` |
| One tier (resumable) | `.venv/bin/python scripts/parsec.py research headroom run RUN --tier bounds_heldout --workers 24` | `RUN/bounds_heldout/raw/*.json`, `results.json` |
| Verify a tier | `.venv/bin/python scripts/parsec.py research headroom verify RUN --tier bounds_heldout` | prints the checkpoint count |
| All CPU tiers, then analysis | `bash scripts/run_icaps_headroom.sh --full RUN` | every tier, then `RUN/analysis/summary.json` |
| Verify everything and recompute | `bash scripts/run_icaps_headroom.sh --verify RUN` | the same analysis |
| Independent analysis only | `.venv/bin/python scripts/icaps_headroom_analysis.py RUN` | `RUN/analysis/summary.json`, `headroom_*.csv` |
| Runtime test–retest (timing; run on a quiet host) | `.venv/bin/python scripts/icaps_runtime_repeatability.py run RUN --blocks 5` | `RUN/runtime/raw/*.json` |
| Recalibrated fidelity | `.venv/bin/python scripts/icaps_runtime_repeatability.py analyze RUN` | `RUN/runtime/analysis.json` |
| Figures and tables | `.venv/bin/python scripts/icaps_headroom_figures.py RUN` | `RUN/figures/`, `RUN/tables/` |
| Tests | `.venv/bin/python -m pytest -q tests/parsec_vl/test_headroom.py tests/parsec_vl/test_information_closure.py` | |

Tier names: `admission_development`, `bounds_heldout`, `offline_heldout`, `admission_heldout`,
`model_error`, `bounds_larger`, `offline_larger`, `admission_larger`.

Resumption: a checkpoint is reused only when its identity matches. The identity covers the protocol hash,
tier, archived manifest and analysis-source fingerprints. A changed source or protocol needs a new run
directory.

## Track D

| Purpose | Command | Output |
|---|---|---|
| Analytical witnesses (30) | `.venv/bin/python scripts/parsec.py research recovery run RUND --tier analytical --workers 4` | `RUND/analytical/` |
| Development (60) | `.venv/bin/python scripts/parsec.py research recovery run RUND --tier development --workers 8` | `RUND/development/` |
| Scaling profiles (48) | `.venv/bin/python scripts/parsec.py research recovery run RUND --tier stress --workers 8` | `RUND/stress/` |
| Held-out confirmation (120; after the preregistration freeze) | `.venv/bin/python scripts/parsec.py research recovery run RUND --tier heldout --workers 8` | `RUND/heldout/` |
| Verify a tier | `.venv/bin/python scripts/parsec.py research recovery verify RUND --tier heldout` | |
| Analysis | `.venv/bin/python scripts/icaps_recovery_analysis.py RUND analytical development stress heldout` | `RUND/analysis/summary.json` |
| Tests | `.venv/bin/python -m pytest -q tests/parsec_vl/test_recovery.py` | |

The Track D preregistration lives at `outputs/parsec_vl/icaps2027-recovery/run-20261130/preregistration.json`
with `preregistration.sha256`. It was written before the held-out tier was run.

## Real-tool study (external; not executed)

The six-plan, 72-dispatch real visual-tool manifest (`docs/icaps2027/REAL_VISUAL_CONTINUATION.json`)
needs an explicitly authorized OCR, grounding and Zoom router. The status is
**NOT EXECUTED — EXTERNAL AUTHORIZATION REQUIRED**. The preflight command is in
`docs/icaps2027/final/REPRODUCIBILITY.md`.

## Verification, claims, delivery and demonstration (executed 2026-11-30)

| Purpose | Command | Output |
|---|---|---|
| Independent numerical audit (no analysis imports) | `python scripts/audit_icaps_headroom.py RUN RUN_D` | `RUN/audit.json` (42 checks, 0 discrepancies) |
| Claim manifests (validated schema) | `python scripts/icaps_headroom_claims.py RUN RUN_D` | `RUN/CLAIMS.json`, `RUN_D/CLAIMS.json` |
| Substantive acceptance ledger | `python scripts/accept_icaps_headroom.py RUN RUN_D` | `docs/icaps2027/headroom_recovery/REQUIREMENTS_ACCEPTANCE.md` and `.json` |
| Delivery package (per track) | `python scripts/package_icaps_recovery.py RUN OUTPUTS/.../delivery-20261130` | `source.zip`, `research-evidence.tar.gz`, `review-evidence.zip` (anonymised), `environment.json`, `SHA256SUMS` |
| Verify a delivery | `cd outputs/parsec_vl/icaps2027-headroom/delivery-20261130 && sha256sum -c SHA256SUMS` | |
| Advisor demonstration (CPU only) | `python scripts/icaps_recovery_demo.py RUN RUN_D` | 15 numbered sections, each computed live or read from verified outputs |

Here `RUN = outputs/parsec_vl/icaps2027-headroom/run-20261130` and
`RUN_D = outputs/parsec_vl/icaps2027-recovery/run-20261130`.

**Isolated reproduction**, recorded in `RUN/isolated-reproduction.log`:
1. Unzip `source.zip` into an empty directory.
2. Copy the archived publication study (`outputs/parsec_vl/icaps2027-publication/final`; prerequisite, not repackaged).
3. Extract both `research-evidence.tar.gz` archives under `outputs/parsec_vl/<track>/`.
4. Set `PYTHONPATH=<extracted root>`, then run:
   - an import-identity check, including worker processes;
   - `bash scripts/run_icaps_headroom.sh --smoke`;
   - the 168 targeted tests;
   - a fresh Track D analytical tier, then verification of all delivered checkpoints;
   - the audit, figure regeneration and the demonstration.

Notes:
- The Track D development rerun with the hybrid arm (`outputs/parsec_vl/icaps2027-recovery/run-20261130-dev2`)
  is development evidence kept beside the run directory. It is not inside the Track D `research-evidence.tar.gz`.
- Completed run directories embed the source fingerprints current at execution. Behaviour-neutral lint edits
  were made afterwards (DEVELOPMENT_LOG A-9), so resuming those runs with today's source is refused by design.
  Start a new run directory instead.
