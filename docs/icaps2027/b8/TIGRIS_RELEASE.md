# BICAS-VL TIGRIS release

Current disposition is **NO-GO for native submission**. The source awaits publication approval. The historical campaign storage requires an interactive Duo-authenticated TIGRIS login. Proceed through each authorization gate separately. Keep the original checkout and experiment storage in place.

## Approved source and development inputs

On TIGRIS, create /shared/rc/defake/agentic_security/bite-b8-final-release. Transfer the development inputs from PI.

~~~
rsync -av /home/ai5377/BITE-harness/outputs/b8-tigris-release-20261210/development-inputs.tar.gz \
  ai5377@tigris.rc.rit.edu:/shared/rc/defake/agentic_security/bite-b8-final-release/
~~~

After source publication, use the full immutable SHA from the approval receipt. Run the TIGRIS blocks in the same login shell.

~~~
set -euo pipefail
base=/shared/rc/defake/agentic_security
historic="$base/BITE-harness"
release_dir="$base/bite-b8-final-release"
checkout="$base/BITE-harness-b8"
mkdir -p "$release_dir"
read -r -p 'Full SHA from approved publication: ' approved_sha
[[ "$approved_sha" =~ ^[0-9a-f]{40}$ ]]
git -C "$historic" fetch --no-tags origin refs/heads/icaps_27-b8
test "$(git -C "$historic" rev-parse FETCH_HEAD)" = "$approved_sha"
git -C "$historic" worktree add --detach "$checkout" "$approved_sha"
cd "$checkout"
test "$(git rev-parse HEAD)" = "$approved_sha"
tar -xzf "$release_dir/development-inputs.tar.gz" -C "$release_dir"
printf '%s\n' "$approved_sha" > "$release_dir/source-approved.sha"
~~~

## Native CPU recovery and authorized smoke

~~~
export RC_CLUSTER=tigris RC_ACCOUNT=defake RC_UV_PYTHON_PREFERENCE=only-managed
export SBATCH_QOS=coll_golisano_college_of_computing_and_information_sciences
export RC_HF_CACHE="$base/.cache/huggingface" PARSEC_SPORC_DATA="$historic/data" LMUData="$historic/data"
export BITE_TIGRIS_BASE="$base/bite-tigris-recovery-46fa239"
export BITE_TIGRIS_DELTA="$base/bite-tigris-recovery-cu129-delta"
export BITE_TIGRIS_DELTA_SHA256=a7807eb97ca3ec278392467e77fd580622889e9329fa4986ffe64ebd59c65296
gpu_nodes=$(sinfo -h -N -p tigris -o '%N %G' | awk '$2 ~ /gpu:/ {print $1}' | sort -u | paste -sd, -)
test -n "$gpu_nodes"
srun --account=defake --partition=tigris --qos="$SBATCH_QOS" --exclude="$gpu_nodes" \
  --nodes=1 --ntasks=1 --cpus-per-task=8 --mem=32G --time=02:00:00 \
  bash scripts/tigris/recover.sh "$approved_sha"
py="${RC_ENV_ROOT:-$HOME/venvs}/BITE-harness-b8-tigris/bin/python"
export PYTHONPATH="$checkout"
out="$checkout/outputs/parsec_vl/icaps2027-agentic-experiments"
submit() {
  local output job
  output=$(bash rc/submit.sh "$@" 2>&1) || { printf '%s\n' "$output" >&2; return 1; }
  printf '%s\n' "$output" >&2
  job=$(sed -nE 's/.* as job ([0-9]+) on tigris.*/\1/p' <<< "$output")
  [[ "$job" =~ ^[0-9]+$ ]] || return 1
  printf '%s\n' "$job"
}
tag=$(date -u +%Y%m%d-%H%M%S)
smoke=$(RC_GPUS=1 RC_TIME=01:30:00 submit "exec python scripts/sporc/run.py smoke --b8-pilot --run-id b8-smoke-$tag")
bash rc/wait.sh "$smoke"
test -s "logs/tigris/parsec/$smoke-0/smoke-passed.json"
cp "logs/tigris/parsec/$smoke-0/hardware.json" "$release_dir/hardware.json"
~~~

## E0 and calibration, after calibration authorization

Enter the actual distinct GH200 node names selected using the current account quota and queue. Start the E0s together. Preserve any failed comparability receipts.

~~~
sinfo -h -N -p tigris -o '%N %T %G'
squeue --me --start
read -r -a nodes -p 'Distinct selected GH200 nodes: '
workers=${#nodes[@]}
test "$workers" -ge 1
test "$(printf '%s\n' "${nodes[@]}" | sort -u | wc -l)" -eq "$workers"
ids=()
for i in "${!nodes[@]}"; do
  ids+=("$(RC_GPUS=1 RC_TIME=03:00:00 submit \
    "exec python scripts/sporc/run.py e0 --run-id b8-e0-$tag-$i" --nodelist="${nodes[$i]}")")
done
compare_args=()
for id in "${ids[@]}"; do
  bash rc/wait.sh "$id"
  path=$(sed -n 's/^TIGRIS E0 profile: //p' "logs/tigris/BITE-harness-b8-custom_$id.out")
  test -s "$path"
  compare_args+=(--profile "$path")
done
e0=${compare_args[1]}
comparison=()
if ((workers > 1)); then
  "$py" -m openvlharness.parsec_vl.agentic.distributed compare "${compare_args[@]}" --output "$release_dir/e0-comparability.json"
  comparison=(--comparability "$release_dir/e0-comparability.json")
fi
printf '%s\n' "$e0" > "$release_dir/e0-path"
historic_main="$historic/outputs/parsec_vl/icaps2027-agentic-experiments/tigris-main-20261210-022956"
"$py" scripts/parsec_vl/experiments/b8_release_data.py calibration \
  --logs "$historic/logs" --hardware "$release_dir/hardware.json" --input "$historic_main" \
  --input "$(dirname "$e0")/tool_profile.json" --output "$release_dir/historical-calibration"
"$py" -c 'import json,sys; print(json.load(open(sys.argv[1]))["dispositions"])' "$release_dir/historical-calibration/corpus.json"
~~~

Only explicit artifact-ready traces bound to the selected hardware qualify for the fixed-plan timing corpus. Historical E0 and incompatible action traces remain separately counted. If compatible samples are insufficient, run the following separately authorized bounded development calibration. It uses up to 24 frozen development plans and two historical methods with calibration instrumentation.

~~~
cal_run="b8-calibration-$tag"
cal=$(RC_GPUS=1 RC_TIME=03:00:00 submit \
  "exec python scripts/sporc/run.py b8-calibration --run-id $cal_run --profile $e0 --b8-calibration-plans $release_dir/calibration-plans")
bash rc/wait.sh "$cal"
"$py" scripts/parsec_vl/experiments/b8_release_data.py calibration \
  --logs "$checkout/logs" --hardware "$release_dir/hardware.json" --input "$out/$cal_run" \
  --input "$(dirname "$e0")/tool_profile.json" --output "$release_dir/native-calibration"
"$py" scripts/parsec_vl/experiments/b8_calibrate.py --fixed-plan-corpus "$release_dir/native-calibration/corpus.json" \
  --hardware "$release_dir/hardware.json" --deployment tigris_gh200_colocated \
  --output "$release_dir/calibration-report.json" --freeze-profile "$release_dir/duration-profile.json"
~~~

If historical samples suffice, feed historical-calibration/corpus.json to the last command and skip the extra job. Review coverage and censoring before choosing compute and dispatch/timer allowances. The native planner uses shared p50 scheduling estimates and empirical p90 witnesses. The profile makes a model assumption about duration rather than a physical timing guarantee.

~~~
read -r -p 'Reviewed compute allowance in seconds: ' compute
read -r -p 'Reviewed timing margin in seconds: ' margin
printf '%s\t%s\n' "$compute" "$margin" > "$release_dir/timing.tsv"
"$py" scripts/parsec_vl/experiments/b8_points.py --plans "$release_dir/pilot-plans" \
  --profile "$release_dir/duration-profile.json" --hardware "$release_dir/hardware.json" \
  --compute-allowance-s "$compute" --timing-margin-s "$margin" --output "$release_dir/pilot-points"
"$py" scripts/parsec_vl/experiments/b8_inventory.py physical-pilot --plans "$release_dir/pilot-plans" \
  --points "$release_dir/pilot-points/operating_points.json" --e0 "$e0" \
  --duration-profile "$release_dir/duration-profile.json" --replicas "$workers" \
  --compute-allowance-s "$compute" --timing-margin-s "$margin" --output "$release_dir/pilot-inventory.json"
~~~

## Pilot authorization, submission and merge

Require 96 READY cells before requesting pilot authorization. A failed or unresolved p90 reference after the timing allowance blocks the affected cell.

~~~
run_shards() {
  local campaign="$1" inventory="$2" hours="$3" review="$4" i
  local -a jobs=() gate=()
  if [[ -n "$review" ]]; then gate=(--b8-pilot-receipt "$review"); fi
  for i in "${!nodes[@]}"; do
    jobs+=("$(RC_GPUS=1 RC_TIME="$hours" submit \
      "exec python scripts/sporc/run.py b8-worker --b8-inventory $inventory --run-id $campaign --shard-index $i ${comparison[*]} ${gate[*]}" \
      --nodelist="${nodes[$i]}" --no-requeue)")
  done
  printf '%s\n' "${jobs[@]}" > "$release_dir/$campaign-jobs"
}
watch_shards() {
  "$py" scripts/parsec_vl/experiments/b8_inventory.py status --inventory "$2" --run-root "$out" --run-id "$1" --merged "$3"
  squeue --me --start
}
wait_shards() {
  local job
  while IFS= read -r job; do bash rc/wait.sh "$job" || return; done < "$release_dir/$1-jobs"
}
pilot_run="tigris-b8-m03-$tag"
run_shards "$pilot_run" "$release_dir/pilot-inventory.json" 03:00:00 ""
watch_shards "$pilot_run" "$release_dir/pilot-inventory.json" "$release_dir/pilot-merged"
wait_shards "$pilot_run"
"$py" scripts/parsec_vl/experiments/b8_inventory.py merge --inventory "$release_dir/pilot-inventory.json" \
  --run-root "$out" --run-id "$pilot_run" --output "$release_dir/pilot-merged"
~~~

For a terminal infrastructure interruption, enter the existing shard index and job ID from the campaign job list. Repeat the same command and node with resume enabled. For the core campaign add the compatible pilot receipt just as in its original command.

~~~
read -r -p 'Terminal interrupted pilot job ID: ' previous_job
bash rc/status.sh "$previous_job"
read -r -p 'Interrupted pilot shard index: ' shard
[[ "$shard" =~ ^[0-9]+$ && "$shard" -lt "$workers" ]]
RC_GPUS=1 RC_TIME=03:00:00 submit \
  "exec python scripts/sporc/run.py b8-worker --b8-inventory $release_dir/pilot-inventory.json --run-id $pilot_run --shard-index $shard ${comparison[*]} --resume" \
  --nodelist="${nodes[$shard]}" --no-requeue
~~~

## Exposure inventory and independent freeze

The actual TIGRIS historical main has a known path. Enumerate supplementary archives and other accessed runs by reviewing the experiment inventory. Include PI historical development, previous B8 development, historical and new calibration, and the actual pilot. The exposure extractor accepts repeated input arguments. Use fresh output directories when adding sources. When a root contains administrative records, enumerate the underlying scientific identity files so that format gaps can be resolved without discarding real exposures.

~~~
"$py" scripts/parsec_vl/experiments/b8_release_data.py exposure --input "$historic_main" --output "$release_dir/exposure-main"
"$py" scripts/parsec_vl/experiments/b8_release_data.py exposure \
  --input "$release_dir/calibration-plans/index.json" --input "$release_dir/pilot-plans/index.json" \
  --input "$(dirname "$e0")/tool_profile.json" --output "$release_dir/exposure-development-start"
"$py" scripts/parsec_vl/experiments/b8_release_data.py candidates --output "$release_dir/candidates"
~~~

The PI source run store is /home/ai5377/BITE-harness/outputs/parsec_vl/icaps2027-agentic-experiments. The retained B8 development index is /home/ai5377/BITE-harness/outputs/b8-preservation-20261210.9AyHdk/plans/index.json. Review the completeness and checksums of every actual coverage receipt. After review, write /shared/rc/defake/agentic_security/bite-b8-final-release/exposure-review.json with decision COMPLETE_EXPOSURE_REVIEW and one sources object entry for each of historical_main, historical_supplementary, development_and_calibration, and other_accessed_populations. Each entry names the absolute directory of the normalized exposure export, its reviewed scope, and the SHA-256 values of coverage.json and identities.json as coverage_sha256 and identities_sha256. The ledger tool rejects missing scopes and unresolved extraction gaps. Do not fill that review file with inferred coverage.

~~~
"$py" scripts/parsec_vl/experiments/b8_release_data.py ledger \
  --review "$release_dir/exposure-review.json" --output "$release_dir/exclusions"
"$py" scripts/parsec_vl/experiments/b8_population.py --candidates "$release_dir/candidates/candidates.json" \
  --exclusions "$release_dir/exclusions/exclusion-ledger.json" --seed bicas-vl-b8-confirm-20261210 \
  --per-family 16 --per-dataset 8 --output "$release_dir/independent"
"$py" scripts/parsec_vl/experiments/b8_release_data.py plans \
  --population "$release_dir/independent/population.json" --e0 "$e0" --output "$release_dir/core-plans"
"$py" scripts/parsec_vl/experiments/b8_points.py --plans "$release_dir/core-plans" \
  --profile "$release_dir/duration-profile.json" --hardware "$release_dir/hardware.json" \
  --compute-allowance-s "$compute" --timing-margin-s "$margin" --output "$release_dir/core-points"
"$py" scripts/parsec_vl/experiments/b8_inventory.py core --plans "$release_dir/core-plans" \
  --points "$release_dir/core-points/operating_points.json" --e0 "$e0" \
  --population-receipt "$release_dir/independent/population_receipt.json" \
  --duration-profile "$release_dir/duration-profile.json" --replicas "$workers" \
  --compute-allowance-s "$compute" --timing-margin-s "$margin" --output "$release_dir/core-inventory.json"
~~~

## Core production authorization, execution and export

Require the passing compatible 96-cell pilot, 768 READY physical cells, 1,536 READY modeled companion cells, an independent freeze, and explicit production authorization. A scientific failure remains in the cohort. Retry unresolved infrastructure failures on the same shard.

~~~
core_run="tigris-b8-m04-$tag"
run_shards "$core_run" "$release_dir/core-inventory.json" 12:00:00 "$release_dir/pilot-merged/merge_receipt.json"
watch_shards "$core_run" "$release_dir/core-inventory.json" "$release_dir/core-merged"
srun --account=defake --partition=tigris --qos="$SBATCH_QOS" --exclude="$gpu_nodes" \
  --cpus-per-task=8 --mem=32G --time=04:00:00 "$py" scripts/parsec_vl/experiments/b8_inventory.py modeled \
  --inventory "$release_dir/core-inventory.json" --output "$release_dir/core-modeled"
wait_shards "$core_run"
"$py" scripts/parsec_vl/experiments/b8_inventory.py merge --inventory "$release_dir/core-inventory.json" \
  --run-root "$out" --run-id "$core_run" --output "$release_dir/core-merged"
(cd "$release_dir" && tar -czf b8-paper-evidence.tar.gz core-inventory.json timing.tsv calibration-report.json \
  core-merged/merge_receipt.json core-merged/physical_tables.json core-merged/paired_endpoints.json \
  core-modeled/modeled_receipt.json && sha256sum b8-paper-evidence.tar.gz > b8-paper-evidence.sha256)
~~~

The controlled core and modeled companion have executable routes. Supplementary entries listed in the registry remain inventory labels except where an existing analysis command has been independently qualified.

## Frozen E2 analysis

The primary unit is the plan. Across OP1 and OP2, compare the number of joint successes first. When those counts tie, compare unnecessary credits at operating points both arms jointly succeed. A tied comparison with no common successful point stays a tie. Evidence completeness, deadline and budget determine joint success. Native answer accuracy is separate. Unconditional total expenditure includes all terminal scientific records. Report identifiable unnecessary expenditure with its denominator, paired joint success differences, and the both-points jointly successful expenditure comparison as secondary.

E1, E2 and E3 use two-sided exact sign tests with ties excluded from the test denominator and counted in the report. Report Wilson 95% intervals for the fraction of wins among non-ties, and Holm-adjusted p-values across the three tests at 0.05. Missing infrastructure records block the primary analysis until resolved. Under the most stringent Holm threshold, eight non-tied plans with true win probability 0.8 have about 16.8% power under the independent sign approximation. The native discordance and power remain to be measured.
