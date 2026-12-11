# BICAS-VL B8 execution guide

## Reproduce the CPU development study

Run in the isolated B8 worktree. These commands use the existing local Python and the frozen PI E0 receipt. They write a fresh development directory.

```bash
cd /tmp/bite-bicas-vl-b8
source_repo=/home/ai5377/BITE-harness
python="$source_repo/.venv/bin/python"
e0="$source_repo/outputs/parsec_vl/icaps2027-agentic-experiments/e00-dev-20261206-r2/main/E00_system_profile"
development=$(mktemp -d /tmp/bicas-b8-study.XXXXXX)
export LMUData="$source_repo/data" PYTHONDONTWRITEBYTECODE=1

"$python" scripts/parsec_vl/experiments/exp02_generate_plans.py \
  --mode full --split development --per-family 24 --deployment two_gpu_shared \
  --estimates-profile "$e0/duration_estimates.json" --plans-dir "$development/plans"
"$python" scripts/parsec_vl/experiments/b8_development.py \
  --plans "$development/plans" --output "$development/study" --reference-seconds 2 \
  --methods B3 B6R B7 B6R-T B8 B8-NoTimer B8-LevelB B8-NoWait
"$python" scripts/parsec_vl/experiments/b8_calibrate.py \
  --tool-profile "$e0/tool_profile.json" --deployment four_gpu_replicated \
  --output "$development/calibration.json"
cat "$development/study/development_summary.csv"
```

The receipt is nominal deterministic replay. The CLI rejects a test-split index. The plan generator accepts the architecture shared by the source E0 and the declared replay deployment. Separate GPU allocations require their own measured profile.

## PI development deployment

Use an approved isolated B8 checkout and the existing PI environment. Inventory the authorized devices and inspect live service health before an approved smoke. The proven configurations use two GPUs per replica. A three-GPU inventory alone establishes neither a third complete replica nor safe asymmetric placement.

```bash
nvidia-smi --query-gpu=index,uuid,name,memory.total,memory.free,driver_version --format=csv
nvidia-smi --query-compute-apps=gpu_uuid,pid,used_gpu_memory --format=csv
python scripts/parsec_vl/experiments/services.py status
```

After authorizing the pilot, start or verify the approved replica using the existing PI guide. Use a matching development E0 and the frozen development-plan index. Preview with all five explicit methods and run a bounded selection with the same arguments when approved.

```bash
run="b8-pi-fixed-$(date -u +%Y%m%d-%H%M%S)"
python scripts/parsec_vl/experiments/exp02_conditional_execution.py \
  --mode smoke --split development --deployment two_gpu_shared --replicas A \
  --live-counterpart --plans "$pilot_plans" --estimates-profile "$pilot_e0" \
  --methods B3,B6R,B7,B6R-T,B8 --run-id "$run" --plan-only
```

Set `pilot_plans` to the reviewed bounded plan directory and `pilot_e0` to the compatible E0 JSON. Use `--execute` in place of `--plan-only` only for the approved pilot. Audit the resulting run with `audit_results.py --strict --run-dir`. The pilot uses the existing live module's operating point. Revised physical budget/deadline anchoring and a structural-effect study remain pending. [PI operations and service ownership](../agentic_experiments/FINAL_COPY_PASTE_COMMANDS.md)

## TIGRIS development deployment

Use the isolated reviewed B8 checkout, current ARM64 glibc 2.34 recovery inputs, and staged assets. The updated runner requires a fresh readiness fingerprint. Its source is outside the recovery bundle's script hash list, so the existing bundle receipts still apply. Run the existing verified offline CPU recovery in the isolated checkout with its approved immutable SHA before submitting any B8 job.

```bash
sinfo -N -p tigris -o '%N %t %c %m %G'
squeue --me --start
run="tigris-b8-smoke-$(date -u +%Y%m%d-%H%M%S)"
RC_GPUS=1 RC_TIME=01:30:00 bash rc/submit.sh \
  "exec python scripts/sporc/run.py smoke --b8-pilot --run-id $run"
```

The bounded TIGRIS request reserves one GH200, 16 CPUs, 128 GiB host memory, and up to 90 minutes. Historical smoke sampled 90,608 MiB out of 97,871 MiB on its GH200. The opt-in smoke checks native deployment, known tool inputs, a controlled development fixed plan, and B3, B6R, B7, B6R-T, and B8 native-scored completed results. Natural smoke retains B7. Review the recorded witness status, timer lateness, fallbacks, service coexistence, and cleanup before expanded timing tests. An accepted fixed-plan smoke is a deployment gate. The effect of waiting at a binding physical deadline needs a separate instrumented pilot.

Use `bash rc/wait.sh JOB_ID`, `bash rc/status.sh JOB_ID`, and the existing per-job logs. On interruption preserve the run ID, wait until the prior job is terminal, and resubmit the same approved command with `--resume`. For independent workers, submit full E0 calibrations together, use one full profile per distinct node, and require a successful all-worker comparability receipt. The revised dispatch accepts a positive shard count, including odd counts; each worker still requires one independently validated GH200 and a compatible environment. [TIGRIS recovery, smoke, E0, and distributed operations](../../RIT_TIGRIS_BICAS_VL_DEPLOYMENT.md)

## SPORC development deployment

Use a reviewed isolated x86-64 checkout with the existing SPORC package locks. Validate assets and the project environment in the approved CPU allocation. Use a supported model/tool GPU split, with each replica health and GPU residency recorded. Check the account's allocated partition and memory before selecting a two- or four-GPU pilot.

```bash
sinfo -p sporc,sporc-gpu
squeue --me --start
run="sporc-b8-smoke-$(date -u +%Y%m%d-%H%M%S)"
RC_GPUS=2 RC_TIME=01:30:00 bash rc/submit.sh \
  "exec python scripts/sporc/run.py smoke --b8-pilot --run-id $run"
```

Use the existing four-GPU deployment and its own calibration for a separately approved two-replica pilot. Apply the same strict audits and inspect B8's timing receipts. Physical B8 validation remains pending. [SPORC environment and monitoring](../../RIT_SPORC_BICAS_VL_DEPLOYMENT.md)

## Freeze and campaign release

Once the historical exclusion records have been reviewed, prepare an array of public candidate identities and a ledger named by the four coverage classes defined in `confirmation.py`. Each ledger entry names a JSON array file, its SHA-256, and its coverage scope. Each identity row supplies dataset, question ID, investigation ID when applicable, full content SHA-256, and original-image SHA-256 values. A reviewed explanation is required for an empty source group.

```bash
python scripts/parsec_vl/experiments/b8_population.py \
  --candidates "$reviewed_candidates" --exclusions "$reviewed_exclusion_ledger" \
  --seed "$declared_seed" --per-family 16 --output "$new_population_dir"
```

The population command freezes identities and their exclusions. Full B8 main, essential supplementary, and complete supplementary execution require integration of the new populations and operating points with the campaign registry and a separate approval. The existing full launchers still describe the historical protocol. Use the existing dispatch workflow for checkpoint, merge, and audit once the B8 campaign registry is frozen. Measure queue start, service startup, accepted rollouts per wall hour, and strict merge time as separate terms before estimating physical completion. The packable CPU evidence consists of the manifest, summary, exact operating-point receipt, calibration scores, and the source/report checksums.
