# B8 operator commands

Run CPU development in the isolated worktree using the existing environment. Native submissions require a reviewed source revision, a healthy queue and the separate approvals in the brief. Existing B7 checkouts and running jobs retain their frozen revisions.

## Reproduce the corrected CPU study

```bash
cd /tmp/bite-bicas-vl-b8
source_repo=/home/ai5377/BITE-harness
preserved="$source_repo/outputs/b8-preservation-20261210.9AyHdk"
python="$source_repo/.venv/bin/python"
results=$(mktemp -d "$source_repo/outputs/b8-reproduction.XXXXXX")
export PYTHONDONTWRITEBYTECODE=1 LMUData="$source_repo/data"
"$python" scripts/parsec_vl/experiments/b8_development.py \
  --plans "$preserved/plans" --output "$results/m01" --reference-seconds 2 --paired-grid
cat "$results/m01/development_summary.csv"
```

## TIGRIS recovery and smoke

Run in the separately approved B8 checkout on TIGRIS. Use the reviewed source SHA supplied at publication. The native compiler and CUDA package settings are inherited from the existing TIGRIS runner. The runner changes the environment fingerprint, while the recovery bundle's tracked script hashes still match.

```bash
base=/shared/rc/defake/agentic_security
export RC_CLUSTER=tigris RC_ACCOUNT=defake RC_UV_PYTHON_PREFERENCE=only-managed
export SBATCH_QOS=coll_golisano_college_of_computing_and_information_sciences
export RC_HF_CACHE="${RC_HF_CACHE:-$base/.cache/huggingface}"
export BITE_TIGRIS_BASE="$base/bite-tigris-recovery-46fa239"
export BITE_TIGRIS_DELTA="$base/bite-tigris-recovery-cu129-delta"
export BITE_TIGRIS_DELTA_SHA256=a7807eb97ca3ec278392467e77fd580622889e9329fa4986ffe64ebd59c65296
gpu_nodes=$(sinfo -h -N -p tigris -o '%N %G' | awk '$2 ~ /gpu:/ {print $1}' | sort -u | paste -sd, -)
test -n "$gpu_nodes" && srun --account=defake --partition=tigris --qos="$SBATCH_QOS" \
  --exclude="$gpu_nodes" --nodes=1 --ntasks=1 --cpus-per-task=8 --mem=32G \
  --time=02:00:00 bash scripts/tigris/recover.sh "$(git rev-parse HEAD)"
```

After recovery passes, submit the approved native development smoke.

```bash
run="tigris-b8-smoke-$(date -u +%Y%m%d-%H%M%S)"
RC_GPUS=1 RC_TIME=01:30:00 bash rc/submit.sh \
  "exec python scripts/sporc/run.py smoke --b8-pilot --run-id $run"
```

Use `bash rc/wait.sh JOB_ID`, `bash rc/status.sh JOB_ID`, and the smoke receipt in `logs/tigris/parsec/JOB_ID-0`. Inspect timings, native tool outputs, evidence and scoring, allocation and cleanup. The smoke exercises all six controlled arms and uses three E0 attempts per tool.

## Native calibration, references and pilot

After the native smoke, use the existing E0 calibration procedure for the selected distinct workers. Submit the calibrations before waiting. Compare their full matched E0 receipts and use the same hardware class. A validated fixed-plan corpus uses schema `b8-fixed-plan-calibration-v2`, verified hardware, explicit source receipts, a `commitment_to_artifact_ready` measurement contract, and development or historically accessed calls. Comparable regime, observed image dimensions and stable grouping are needed for contextual cells. Keep censored and reused-row accounting.

```bash
python scripts/parsec_vl/experiments/b8_calibrate.py \
  --fixed-plan-corpus "$reviewed_corpus" --hardware "$hardware_json" \
  --deployment tigris_gh200_colocated --output "$calibration_report" \
  --freeze-profile "$native_duration_profile"
python scripts/parsec_vl/experiments/b8_points.py \
  --plans "$pilot_plans" --profile "$native_duration_profile" \
  --hardware "$hardware_json" --output "$pilot_points"
python scripts/parsec_vl/experiments/b8_inventory.py physical-pilot \
  --plans "$pilot_plans" --points "$pilot_points/operating_points.json" \
  --e0 "$full_e0" --duration-profile "$native_duration_profile" --replicas "$workers" \
  --compute-allowance-s "$compute_allowance" --timing-margin-s "$timing_margin" \
  --output "$pilot_inventory"
```

Review the exact inventory before the authorized pilot. Each shard keeps all arms of an investigation together. For one TIGRIS shard per GH200, submit all shards with unique job IDs. Use an absolute inventory path. Include the comparable-node receipt for multiple workers. Keep job IDs and wait for strict audit of each shard.

```bash
root=outputs/parsec_vl/icaps2027-agentic-experiments
run="tigris-b8-m03-$(date -u +%Y%m%d-%H%M%S)"
comparison=()
if ((workers > 1)); then comparison=(--comparability "$comparison_json"); fi
for ((shard=0; shard<workers; shard++)); do
  RC_GPUS=1 RC_TIME=03:00:00 bash rc/submit.sh \
    "exec python scripts/sporc/run.py b8-worker --b8-inventory $pilot_inventory --run-id $run --shard-index $shard ${comparison[*]}"
done
```

On infrastructure interruption, wait for the previous Slurm job to become terminal and resubmit that shard with the same inventory and run ID plus `--resume`. The ordinary checkpoint and scientific terminal rules apply. Perform the strict B8 merge only after all workers finish their own strict audit.

```bash
python scripts/parsec_vl/experiments/b8_inventory.py merge \
  --inventory "$pilot_inventory" --run-root "$root" --run-id "$run" --output "$pilot_merge"
```

## Independent core and supplementary work

Use the current all-accessed ledger for the independent identity freeze. The authoritative declaration, population, final calibration and configuration freeze depend on the missing TIGRIS exports and the successful physical pilot.

```bash
python scripts/parsec_vl/experiments/b8_population.py \
  --candidates "$candidate_rows" --exclusions "$complete_exclusion_ledger" \
  --per-family 16 --per-dataset 8 --seed "$approved_seed" --output "$independent_population"
python scripts/parsec_vl/experiments/b8_points.py \
  --plans "$frozen_core_plans" --profile "$native_duration_profile" \
  --hardware "$hardware_json" --output "$core_points"
python scripts/parsec_vl/experiments/b8_inventory.py core \
  --plans "$frozen_core_plans" --points "$core_points/operating_points.json" \
  --population-receipt "$independent_population/population_receipt.json" \
  --e0 "$full_e0" --duration-profile "$native_duration_profile" --replicas "$workers" \
  --compute-allowance-s "$compute_allowance" --timing-margin-s "$timing_margin" \
  --output "$core_inventory"
```

After separate production approval, submit the same worker commands with a new core run ID, `--b8-inventory "$core_inventory"`, and `--b8-pilot-receipt "$pilot_merge/merge_receipt.json"`. Run the modeled companion in a CPU allocation, using the same approved inventory. Merge the physical shards with the same strict merge command and the new core paths.

```bash
python scripts/parsec_vl/experiments/b8_inventory.py modeled \
  --inventory "$core_inventory" --output "$modeled_companion"
```

Read `paired_endpoints.json` after strict merge. The essential and complete registry modes enumerate follow-on modules. Existing CPU study, reference, calibration and reuse evidence cover the implemented analysis routes. Supplemental physical repetitions, contention and cross-platform expansion require their own approved freezes and validation.

## PI and SPORC

On PI, check authorized device occupancy and service status, validate the native split placement, and provide a frozen PI hardware profile before using a physical inventory with the fixed-plan runner. The direct PI preview procedure is in the earlier guide. SPORC uses the existing x86-64 CPU validation and two- or four-GPU supported layouts, followed by `scripts/sporc/run.py smoke --b8-pilot` through rc-kit. A SPORC physical run uses a SPORC-calibrated inventory. The TIGRIS E0 profile is hardware-specific. [Existing PI and SPORC commands](EXECUTION_GUIDE.md)
