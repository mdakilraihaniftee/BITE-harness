# Reproducibility

## 1. Run identity

Every run directory contains:

| File | Content |
|---|---|
| `starting_state.json` | command, UTC time, git branch, commit, staged/unstaged/untracked state, merge state |
| `source_identity.json` | git branch and commit; SHA-256 of every framework source file, config and script; aggregate hashes (practical, research, overall) |
| `environment.json` | platform, Python version, `CUDA_VISIBLE_DEVICES`, read-only GPU occupancy snapshot, service reachability |
| `resolved_config.yaml` | the fully merged configuration (common + mode + experiment configs) |
| `sample_manifest.json` | frozen examples per experiment with dataset revisions and `manifest_fingerprint` |
| `experiment_manifest.json`, `execution_plan.json` | planned jobs, new, reused, blocked and already-done counts |
| `checkpoints/` | per-experiment configuration fingerprint and identity |

The audit warns when the framework sources have changed since the run
(`source identity unchanged`). Earlier runs therefore stay interpretable after later code
changes.

## 2. Fingerprints

* `run_identity.fingerprint` is SHA-256 over canonical JSON: sorted keys, and `Fraction`
  values kept exact as `"p/q"` strings.
* **Configuration fingerprint (per experiment checkpoint):** a resume with a different
  fingerprint is refused (`IncompatibleResume`).
* **Rollout fingerprint:** a hash of the plan, the policy *behaviour* (`PolicyConfig`
  without method, variant or label), the settings, the estimates, the seed and the mode.
  Two configurations that behave identically share a fingerprint. A0 ↔ B7 is the
  canonical example.

## 3. Exact result reuse

`checkpoints.ReuseIndex` indexes completed, original (non-reused) records across the run.
When a job's rollout fingerprint matches, the record is copied with:

* `reused_from = {run, experiment, rollout_key}`;
* the trace path re-pointed;
* labels taken from the new job.

Failed and blocked records are never reused. In the final smoke run 29 rollouts were reused
(for example E05 supplementary ← main, E07 ← E02, and E11/E12 ← E02/E03/E04).

## 4. Checkpointing and resume

* Each record is appended to `raw_results.jsonl` with fsync. A torn final line is tolerated.
* Reports use the **latest record per rollout key**, so a resumed run appends without
  double counting.
* `--resume` skips completed rollouts and retries blocked dispositions.
* A run directory with results is never overwritten. A run without `--resume` exits 1 with
  "already holds results; pass --resume (or a new --run-id)".
* Verified on `smoke-e02-live-20261206-r3`:
  * first run: 12 records;
  * re-run without `--resume`: refused (rc = 1);
  * `--resume`: 2 completed rollouts skipped, 10 blocked rollouts retried;
  * reports: 12 records.

## 5. Determinism

* Sampling uses frozen orders (seed 654) and a declared selection rule.
* Replay duration draws are seeded per (plan, seed). The realized world is fixed per seed.
* Bootstrap: 2,000 resamples, seed 20261206.
* Policies are deterministic for a fixed input (a test checks this).
* Live runs are not deterministic. Measured durations and the measured probe outcome rule
  are stored in each record and trace.

## 6. Preserved previous research

* No tracked file was modified (`git status`: 0 modified tracked files).
* The frozen research modules (`openvlharness/parsec_vl/research/`) and earlier outputs
  under `outputs/parsec_vl/icaps2027-capacity/` were read, never written.
* E5 re-reads the retained `FINAL_NUMBERS_FREEZE.json` artefacts and checksums them.

## 7. Official, superseded and scratch runs

All runs are under `outputs/parsec_vl/icaps2027-agentic-experiments/`.

| Run | Status |
|---|---|
| `smoke-main-20261206-r3` (main + supplementary) | **final official smoke run** (current code) |
| `smoke-e02-live-20261206-r3` | **final official live-path smoke run** |
| `smoke-main-20261206`, `smoke-main-20261206-r2` | superseded (earlier code; kept, not deleted) |
| `smoke-e02-live-20261206`, `smoke-e02-live-20261206-r2` | superseded (earlier code; kept, not deleted) |

The superseded runs were produced before the final audit-timing, plan-loader,
selection-rotation and diagnostic-labelling fixes. Their audits warn that the source identity
has changed. Scratch verification runs were written to the session scratchpad only.

## 8. Refinement (2026-12-06): two-stage freeze and frozen agent plans

1. **Stage 1 (protocol).** `freeze.py --freeze-id <id> --estimates-profile <E0> --calibration
   <cal> --deployment <dep>` pins everything in `freeze.CHECKED`, including
   `refinement_protocol`:
   - the planner and answer prompts (sha256) and their decoding;
   - the eligibility rules and the p_ok prior;
   - the generator schedules and the credit rule;
   - the strata definitions and quotas;
   - the operating point, the factorial definitions and the primary endpoints;
   - the development/confirmatory offsets.
2. **E1P-F plan generation** writes `_agent_plans/<id>/`:
   - `candidates.json` (outcome-blind candidates);
   - `generation/<cid>.json` (raw planner output; never regenerated: an interrupted generation
     resumes from the stored files);
   - `plans/<cid>.json`, `index.json` and `inventory.json`;
   - `FROZEN.json` (sha256 per plan file). An existing FROZEN.json is never overwritten.
3. **Stage 2 (plans).** `freeze.py --freeze-id <id>-plans ... --stage1 <stage-1 json>
   --agent-plans <dir>`. Stage 1 must still verify. Stage 2 hashes the plan files themselves.
   `freeze.py --verify` reports a difference if any plan file changes, and `agent_plans.load`
   refuses a changed plan at execution time.

The wrappers run all three steps automatically when E01F is selected (`_common.sh`:
`agent_plan_stage`, `freeze_plans`). SMALL wrappers run on the development split and label every
report PILOT. FULL wrappers run on the test split.

The answer-generation identity (prompt sha256, decoding, evidence limits) is part of every
physical record's fingerprint, so changing the answer protocol never reuses old records.
