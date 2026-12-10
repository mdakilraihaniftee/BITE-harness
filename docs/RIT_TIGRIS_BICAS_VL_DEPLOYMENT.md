# BICAS-VL on RIT TIGRIS

TIGRIS is the fast-track candidate for the ICAPS 2027 campaign. The repository retains PI and SPORC execution and adds independent one-GH200 jobs to the existing rc-kit v5 and master launchers. TIGRIS uses its own physical topology, timing calibration and result fingerprints. Model revisions, BF16 precision, the 131,072-token Qwen context, input preprocessing and the scientific protocol are shared with the existing campaign.

RIT describes TIGRIS as `aarch64` with 128 GH200 GPUs. Its published 18-minute TIGRIS and six-hour SPORC batch averages are historical, cluster-wide measurements. Use live Slurm inventory and start estimates for your account and request size. The operator logs in with Duo and reviews each command before submission. Service processes stay inside their scheduled compute job. [RIT cluster FAQ](https://research-computing.git-pages.rit.edu/docs/faq.html) · [RIT newsletter](https://research-computing.git-pages.rit.edu/docs/news.html)

## 1. Login and collect live inventory

```bash
ssh ai5377@tigris.rc.rit.edu
```

```bash
hostname
uname -m
getconf GNU_LIBC_VERSION
my-accounts
sinfo
sinfo -N -p tigris -o '%N %t %c %m %G %E'
scontrol show partition tigris
squeue --me
squeue --me --start
sacctmgr -nP show assoc user="$USER" account=defake format=Account,Partition,QOS,MaxTRES,MaxSubmitJobs,MaxWall
sacctmgr -nP show qos format=Name,MaxWall,MaxTRESPU,MaxJobsPU,MaxSubmitJobsPU
if command -v time-until-maintenance >/dev/null; then time-until-maintenance; fi
base=/shared/rc/defake/agentic_security
checkout="$base/BITE-harness"
ls -ld "$base" "$checkout" "$HOME/venvs" "$base/.cache/huggingface" "$base/.cache/torch"
find "$HOME/venvs" -maxdepth 3 -name pyvenv.cfg -print
df -h "$base" "$HOME"
quota -s
```

`scontrol show node NODE` shows configured versus allocated TRES for a node selected from `sinfo`. Use `sbatch --test-only` for a feasibility estimate when the site supports it. A reported start is an estimate tied to that request. Keep queue wait and elapsed runtime separate.

```bash
sbatch --test-only --account=defake --partition=tigris --nodes=1 --ntasks=1 \
  --cpus-per-task=16 --mem=128G --gres=gpu:gh200:1 --time=01:30:00 --wrap=true
```

For inventory inside a scheduled one-GPU allocation, record the driver, actual memory and topology with `nvidia-smi`. Keep any maintenance limitation and `epower` constraint in the feasibility comparison. Standard checkpointed execution is the default. [RIT Slurm reference](https://research-computing.git-pages.rit.edu/docs/slurm_reference.html) · [RIT maintenance](https://research-computing.git-pages.rit.edu/docs/maintenance.html)

## 2. Update the existing shared checkout

Pause submissions from this checkout. Run the following on the SPORC and TIGRIS login nodes. It checks the live queue for the checkout and reconciles terminal markers on their originating scheduler.

```bash
(
  set -euo pipefail
  cd /shared/rc/defake/agentic_security/BITE-harness
  unset RC_CLUSTER
  source rc/common.sh
  rows=$(squeue --local --all --noheader --format='%i|%T|%j|%Z')
  active=$(awk -F'|' -v dir="$PROJECT_ROOT" 'index($3, "BITE-harness") == 1 || $4 == dir || index($4, dir "/") == 1' <<< "$rows")
  if [[ -n "$active" ]]; then printf '%s\n' "$active" >&2; exit 1; fi
  shopt -s nullglob
  for marker in "$RUNDIR/${CLUSTER}_"*; do
    id=${marker##*_}
    [[ "$id" =~ ^[0-9]+$ ]] || continue
    code=0
    TAIL=0 bash rc/status.sh "$id" >/dev/null || code=$?
    if ((code > 1)); then printf 'Unverified job %s on %s\n' "$id" "$CLUSTER" >&2; exit 1; fi
  done
  printf 'Queue clear on %s\n' "$CLUSTER"
)
```

After both checks pass, update the shared checkout from the TIGRIS login node. Use the full publication SHA. Git aborts if an existing ignored file would be overwritten.

```bash
(
  set -euo pipefail
  cd /shared/rc/defake/agentic_security/BITE-harness
  export RC_CLUSTER=tigris
  read -r -p 'Published SHA of the reviewed recovery checkout: ' reviewed_commit
  [[ "$reviewed_commit" =~ ^[0-9a-f]{40}$ ]]
  source rc/common.sh
  rc_require_target
  rc_checkout_lock
  rc_guard_jobs
  test -z "$(git status --porcelain --untracked-files=no)"
  git fetch --no-tags origin refs/heads/icaps_27
  git merge-base --is-ancestor "$reviewed_commit" FETCH_HEAD
  git merge --ff-only --no-autostash --no-overwrite-ignore "$reviewed_commit"
  test "$(git rev-parse HEAD)" = "$reviewed_commit"
  git rev-parse HEAD
)
```

## 3. Build the ARM64 environment and validate shared assets

Stage the approved delta next to the existing recovery bundle. Preserve the original bundle and use the independently supplied delta manifest SHA-256. Complete the shared asset staging before the CPU recovery starts. The wheel closure targets native ARM64 glibc 2.34. The existing native uv executable, managed CPython 3.11.18, root uv cache, and rc-kit environment are reused.

```bash
export RC_CLUSTER=tigris RC_ACCOUNT=defake
export RC_HF_CACHE=${RC_HF_CACHE:-$base/.cache/huggingface}
export SBATCH_QOS=${SBATCH_QOS:-coll_golisano_college_of_computing_and_information_sciences}
export BITE_TIGRIS_BASE="$base/bite-tigris-recovery-46fa239"
export BITE_TIGRIS_DELTA="$base/bite-tigris-recovery-cu129-delta"
read -r -p 'Reviewed delta manifest SHA-256: ' BITE_TIGRIS_DELTA_SHA256
export BITE_TIGRIS_DELTA_SHA256
read -r -p 'Published SHA of the reviewed recovery checkout: ' reviewed_commit
rc_python="${RC_ENV_ROOT:-$HOME/venvs}/BITE-harness-tigris/bin/python"
gpu_nodes=$(sinfo -h -N -p tigris -o '%N %G' | awk '$2 ~ /gpu:/ {print $1}' | sort -u | paste -sd, -)
test -n "$gpu_nodes" && srun --account="$RC_ACCOUNT" --partition=tigris --qos="$SBATCH_QOS" --exclude="$gpu_nodes" \
  --nodes=1 --ntasks=1 --cpus-per-task=8 --mem=32G --time=02:00:00 \
  bash scripts/tigris/recover.sh "$reviewed_commit"

submit_tigris() {
  local result
  result=$(bash rc/submit.sh "$@" 2>&1) || { printf '%s\n' "$result" >&2; return 1; }
  printf '%s\n' "$result" >&2
  sed -nE 's/.* as job ([0-9]+) on tigris.*/\1/p' <<< "$result"
}
```

The recovery receipt is under `logs/tigris/recovery/JOB-RESTART/`. It contains CPU-node ABI and wheel tags, manifest verification, the shared asset inventory, and the ready fingerprint. The operation verifies hashes, checks the root offline lock, synchronizes the four effective component locks, runs native imports and CP-SAT, and verifies the shared assets before rc-kit writes the ready stamp. Keep the bundle exports in every later submission shell. Stage only missing scientific assets from the existing four-snapshot asset inventory. [Asset staging and checksums](RIT_SPORC_BICAS_VL_DEPLOYMENT.md#stage-and-verify-assets)

### TIGRIS DA3 dependency

The staged DA3 wheel is built offline from pinned commit `3d835ec1a5802d64a8b8b15f817a1ab54809bfe4` using the reviewed patches. PyCOLMAP serves explicit COLMAP export and Open3D serves the standalone DA3 benchmark. The readiness check exercises their explicit missing-package errors. DA3 and SAM3 retain CUDA 12.8. The vLLM/OCR environment pairs the release’s ARM64 CUDA 12.9.1 build with the official PyTorch CUDA 12.9 trio and its matched NVIDIA dependencies. [DA3 wheel build](../scripts/tigris/build_da3.sh) · [Patch and artifact verification](../scripts/tigris/bundle.py)

## 4. Run one bounded GH200 smoke

```bash
smoke_run="tigris-smoke-$(date -u +%Y%m%d-%H%M%S)"
smoke_job=$(RC_TIME=01:30:00 submit_tigris "exec python scripts/sporc/run.py smoke --run-id $smoke_run")
bash rc/wait.sh "$smoke_job"
cat "logs/tigris/parsec/$smoke_job-0/smoke-passed.json"
ls "logs/tigris/parsec/$smoke_job-0"
```

The smoke records GPU-node ABI, driver and CUDA API in `platform.json`, verifies SM90 placement and the independent PyTorch runtimes, and starts the services with empty job-local kernel caches. Qwen and OCR initially reserve approximately 44 and 13 GiB. Inspect `placement.json` for the CUDA libraries actually mapped by each GPU service, both vLLM logs for selected attention backends and effective dtypes, and `verify-A.json`, `gpu.jsonl` and `cleanup.json` for validation evidence. The smoke checks near-limit multimodal Qwen inference while tools overlap, camera, CPU zoom, grounding, OCR, native-resolution depth, and native-scored B3, B6R and B7 development rollouts. If it stops after checkpointing, confirm the original job ended and rerun the same smoke command and run ID with `--resume`. Review measured contention before accepting the existing logical resource model for colocated hardware. Any required change to scientific assumptions needs separate approval.

TIGRIS GPU jobs set `CC` and `CXX` to the site Spack GCC and G++ under `py4r4jm` after rc-kit activation. Both drivers must report GCC 12.3.1 and target `aarch64-unknown-linux-gnu`. The absolute paths, version, target and Spack hash are recorded in `allocation.json` and `hardware.json` and included in the hardware fingerprint checked by smoke, full E0 and campaign workers. The existing recovery bundles can be reused. Rerun §3 after updating the checkout because the changed runner is a TIGRIS environment fingerprint input.

The smoke requests three E0 calls per tool on development inputs. Repetition zero is cold. Each of the five tools must have a positive finite measured warm median and at least one measured warm call. The fixed-plan positive control freezes `resource_delayed_observation` on CountQA development item `countqa_0170_q0`. The plan grounds the object and vents, then requires depth if the vent probe succeeds or a center crop if it does not. OCR is exercised independently with known text during service verification. Fixed-plan acceptance still requires completed B3, B6R and B7 results with final answers and native scores, including a valid score of zero.

## 5. Profile one GH200 and compare independent replicas

Run a full E0 on development examples after the smoke succeeds. This produces the TIGRIS profile for the same commit and validated GPU configuration. Use its exact path throughout the campaign.

```bash
out=outputs/parsec_vl/icaps2027-agentic-experiments
e0=tigris-gh200-e0-a
e0_job=$(RC_TIME=03:00:00 submit_tigris "exec python scripts/sporc/run.py e0 --run-id $e0")
bash rc/wait.sh "$e0_job"
profile=$(sed -n 's/^TIGRIS E0 profile: //p' "logs/tigris/BITE-harness-custom_$e0_job.out")
test -s "$profile"
```

For two or four workers, collect independent full E0 profiles on two or four distinct compute nodes. Use unique IDs and, if Slurm reuses a node, exclude that node for the next measurement using the supported `--exclude` option. Each assessment uses the established 1.25 max/min warm-median tolerance, retains its profile and records the allocation. Use one compatible profile for all work in the campaign. If agreement fails, preserve those reports and perform at most the protocol's one authorized reprofile before choosing fewer workers. The current launch interface supports one, two and four workers. Eight remains pending account and scaling validation.

```bash
e0_b=tigris-gh200-e0-b
e0_b_job=$(RC_TIME=03:00:00 submit_tigris "exec python scripts/sporc/run.py e0 --run-id $e0_b")
bash rc/wait.sh "$e0_b_job"
profile_b=$(sed -n 's/^TIGRIS E0 profile: //p' "logs/tigris/BITE-harness-custom_$e0_b_job.out")
compare="$checkout/$out/tigris-gh200-comparison-2.json"
"$rc_python" -m openvlharness.parsec_vl.agentic.distributed compare \
  --profile "$profile" --profile "$profile_b" --output "$compare"
```

For four workers, repeat with `e0-c` and `e0-d`, then pass all four profile paths as repeated `--profile` options and use a new receipt path. To measure queue and execution separately, record `sacct -j "$e0_job" --format=JobID,Submit,Start,End,Elapsed,AllocTRES,MaxRSS`, and preserve model/tool timing and GPU logs. Use two- and four-worker rates only after collecting them from actual independent workers.

## 6. Prepare and run the approved campaign

Choose one or more workers after checking the feasibility, measured throughput and hardware comparisons. The centralized preparation job uses the existing master launcher. It creates the protocol freeze before generating confirmatory test plans, then pins their eligibility and complete execution population with the second freeze. Workers verify these inputs and reconstruct the exact same rollout identities. Every matched group and any identical reusable physical configuration belong to a single shard. Intentional physical timing repetitions retain unique keys. The runtime rejects incompatible GPU deployments. Keep any PI confirmatory campaign and its results under the original identity.

The following launches the approved one-worker distributed main campaign. This splits CPU work from GPU work even with one physical worker. For two or four, set the count and provide the corresponding tested comparison receipt. Use only one preparation for the campaign ID.

```bash
main="tigris-main-full-$(date +%Y%m%d-%H%M%S)"
workers=1
comparison_flags=
# For two or four validated workers, set workers=2 or workers=4 and:
# comparison_flags="--comparability $compare"
prepare_job=$(RC_TIME=04:00:00 submit_tigris \
  "exec python scripts/sporc/run.py main --run-id $main --profile $profile --prepare-shards $workers $comparison_flags")
bash rc/wait.sh "$prepare_job"
test -s "$out/$main/tigris_dispatch.json"
```

Each physical submission uses one GPU and can start independently. The CPU stage can run at the same time. It creates per-experiment reports and an incomplete-campaign index under `dispatch/INTERIM.md`. Trace-dependent E02F and E06 are scheduled by the final merge after physical results are present.

```bash
submit_shards() {
  local run="$1" count shard job
  count=$("$rc_python" -m openvlharness.parsec_vl.agentic.distributed count "$run") || return
  for ((shard=0; shard<count; shard++)); do
    job=$(submit_tigris "exec python scripts/sporc/run.py worker --run-id $run --shard-index $shard" --no-requeue) || return
    "$rc_python" -m openvlharness.parsec_vl.agentic.distributed register "$run" \
      --shard-index "$shard" --job-id "$job" || return
  done
}

submit_shards "$main"
cpu_job=$(RC_GPUS=0 RC_CPUS=8 RC_MEM=32G RC_TIME=04:00:00 submit_tigris \
  "exec python scripts/sporc/run.py cpu --run-id $main")
```

The existing one-job full path is also available if startup overhead dominates and a single slot can finish within the wall limit. Use a different run ID, select `main` with `--profile`, and omit `--prepare-shards`. `--experiments E02L` runs an approved individual experiment. `main --full-dataset` or `complete --full-dataset` explicitly selects the separate exhaustive benchmark. Optional paid search, judges and unavailable backbones stay disabled.

## 7. Monitor, resume, merge and verify

```bash
"$rc_python" -m openvlharness.parsec_vl.agentic.monitor "$main" --once
"$rc_python" -m openvlharness.parsec_vl.agentic.distributed status "$main"
squeue --me --start
cat "$out/$main/dispatch/INTERIM.md"
```

The monitor reads the shared campaign and worker files, shows Slurm's estimated start when available, and otherwise displays UNKNOWN. `dispatch/allocation-N.json` points to the compute job's GPU telemetry and `dispatch/worker-N.json` records the live service health and rates measured in that session. Use `sacct` for scheduler-recorded submit/start times and exit states. A runtime extrapolation from a started worker is distinct from its queue estimate.

After a time limit or interruption, confirm the affected Slurm job has ended. Resubmit the same shard index, campaign ID and compatible environment. The worker preserves completed scientific outcomes, retries infrastructure failures and repairs the append boundary after a torn record. It leaves an audit trail of failed attempts.

```bash
shard=0
retry_job=$(submit_tigris "exec python scripts/sporc/run.py worker --run-id $main --shard-index $shard" --no-requeue)
"$rc_python" -m openvlharness.parsec_vl.agentic.distributed register "$main" \
  --shard-index "$shard" --job-id "$retry_job"
bash rc/wait.sh "$retry_job"
```

When all shards and the CPU stage finish, run merge and the independent strict audit in one CPU allocation. The merger validates assignments and complete physical populations. The strict auditor writes its own evidence.

```bash
merge_job=$(RC_GPUS=0 RC_CPUS=8 RC_MEM=32G RC_TIME=04:00:00 submit_tigris \
  "python scripts/sporc/run.py merge --run-id $main && exec python scripts/parsec_vl/experiments/audit_results.py --run-dir $out/$main --strict")
bash rc/wait.sh "$merge_job"
test -s "$out/$main/tigris_complete.json"
cat "$out/$main/VERIFICATION.md"
```

## 8. Essential and complete supplementary campaigns

Each supplementary dispatch uses the explicit verified main run and the same compatible E0. Choose complete alone, or essential followed by the remaining E09/E10 workloads. Use the same `submit_shards`, zero-GPU `cpu` and zero-GPU `merge` sequence with the chosen supplementary run ID. A larger worker count requires its matching comparability receipt.

```bash
supp="tigris-supp-essential-$(date +%Y%m%d-%H%M%S)"
supp_prepare=$(RC_TIME=03:00:00 submit_tigris \
  "exec python scripts/sporc/run.py essential --run-id $supp --main-run $main --profile $profile --prepare-shards $workers $comparison_flags")
bash rc/wait.sh "$supp_prepare"
submit_shards "$supp"
```

For the complete supplementary program instead:

```bash
supp="tigris-supp-complete-$(date +%Y%m%d-%H%M%S)"
supp_prepare=$(RC_TIME=03:00:00 submit_tigris \
  "exec python scripts/sporc/run.py complete --run-id $supp --main-run $main --profile $profile --prepare-shards $workers $comparison_flags")
bash rc/wait.sh "$supp_prepare"
submit_shards "$supp"
```

And for either chosen supplementary run:

```bash
supp_cpu=$(RC_GPUS=0 RC_CPUS=8 RC_MEM=32G RC_TIME=04:00:00 submit_tigris \
  "exec python scripts/sporc/run.py cpu --run-id $supp")
bash rc/wait.sh "$supp_cpu"
# Run after the independent shards have completed:
supp_merge=$(RC_GPUS=0 RC_CPUS=8 RC_MEM=32G RC_TIME=04:00:00 submit_tigris \
  "exec python scripts/sporc/run.py merge --run-id $supp")
bash rc/wait.sh "$supp_merge"
cat "$out/$supp/VERIFICATION.md"
```

After the essential program passes, an explicitly scoped `remaining --prepare-shards ...` runs E09/E10 without repeating E13L. Preserve all original main and supplementary records and transfer the shared results with the existing rsync and checksum procedure, using `logs/tigris` and the TIGRIS SSH host. [Result transfer](RIT_SPORC_BICAS_VL_DEPLOYMENT.md#monitor-resume-audit-and-transfer)

## 9. Choose by time to verified evidence

Compare the measured remaining preparation and queue times, then estimate `slowest shard = max(queue start + initialization + remaining assignments / measured rate)`. Add the longer of the CPU branch and physical branch, then add merge and verification time. Compute a separate estimate for supplementary. Use the frozen sharding population and per-experiment rates where available. Prefer the ready platform with the lowest estimated completion time for the complete scientific population.

PI is the established L40S baseline. The idle-device snapshot used for the DA3 comparison was temporary. SPORC A100 remains a fallback after its own memory and native validation. An H100 configuration needs confirmed account access, separate hardware gating and its own validated E0. TIGRIS becomes a candidate after native setup, the colocated smoke and compatible E0. If current PI availability gives it the earlier measured finish, use PI after production approval. Preserve the original hardware identity when resuming a physical campaign. [Validation and decision matrix](RIT_TIGRIS_BICAS_VL_VALIDATION.md)

## Fast execution catalog for the existing TIGRIS checkout

Use the researcher's interactive SSH and Duo session. After both clusters' queues are checked and the shared checkout is updated using §2, stage the delta and missing assets while collecting the Slurm inventory. Begin GPU work with one bounded smoke, then submit the independent E0 profiles together. Campaign preparation and workers require the researcher's production approval after the smoke and profile checks.

### 2. Inspect allocated GPUs and estimate Slurm starts

```bash
base=/shared/rc/defake/agentic_security
checkout="$base/BITE-harness"
qos=coll_golisano_college_of_computing_and_information_sciences
hostname; uname -m; getconf GNU_LIBC_VERSION
my-accounts
scontrol show partition tigris
sinfo -h -N -p tigris -O NodeHost:24,StateComplete:22,CPUsState:16,Memory:12,Gres:36,GresUsed:40
squeue --me --start
sacctmgr -nP show assoc user="$USER" account=defake format=Account,Partition,QOS,GrpTRES,MaxTRES,MaxJobs,MaxSubmitJobs,MaxWall
sacctmgr -nP show qos name="$qos" format=Name,MaxWall,GrpTRES,MaxTRESPU,MaxJobsPU,MaxSubmitJobsPU
ls -ld "$base" "$checkout" "$base/.cache/huggingface/hub" "$HOME/venvs"
df -h "$base" "$HOME"
for wall in 01:30:00 03:00:00 12:00:00; do
  for slots in 1 2 4; do
    args=(--test-only --account=defake --partition=tigris --qos="$qos" \
      --cpus-per-task=16 --mem=128G --gres=gpu:gh200:1 --time="$wall")
    printf 'Testing %s independent GH200 request(s), wall time %s\n' "$slots" "$wall"
    if ((slots == 1)); then
      sbatch "${args[@]}" --nodes=1 --ntasks=1 --wrap=true
    elif ! sbatch "${args[@]}" --nodes=1 --ntasks=1 --array="0-$((slots - 1))%$slots" --wrap=true; then
      printf 'Checking simultaneous %s-node feasibility\n' "$slots"
      sbatch "${args[@]}" --nodes="$slots" --ntasks="$slots" --ntasks-per-node=1 --wrap=true
    fi
  done
done
```

Check `GresUsed` on mixed nodes and use `scontrol show node NODE` to inspect a candidate node's configured and allocated TRES. The three request lengths cover smoke, full E0, and workers. Slurm test mode returns a feasibility estimate for a request without submitting a job. The array requests one GH200 per task. A returned time is a scheduler estimate, and the multi-node fallback estimates simultaneous availability. Independent starts can only be observed from the individual jobs after submission. Use the association and QoS limits to check whether four jobs can run together. [Slurm test mode](https://slurm.schedmd.com/sbatch.html#OPT_test-only) · [Slurm allocated GRES fields](https://slurm.schedmd.com/sinfo.html#OPT_GresUsed)

### 3. Stage the pinned inputs from PI

In your TIGRIS shell, inspect the shared model refs and dataset path first. Compare the refs with the pinned revisions in the asset guide. If they differ, use the dedicated cache path below and set the same path as `rit_hf` in the PI terminal. If there is a verified prepared dataset directory on RIT, set the same path as `PARSEC_SPORC_DATA` on TIGRIS and `rit_data` on PI. [Pinned assets and cache inspection](RIT_SPORC_BICAS_VL_DEPLOYMENT.md#stage-and-verify-assets)

```bash
base=/shared/rc/defake/agentic_security
export RC_HF_CACHE=${RC_HF_CACHE:-$base/.cache/huggingface}
for model in models--Qwen--Qwen3-VL-8B-Instruct models--PaddlePaddle--PaddleOCR-VL-1.5 \
  models--depth-anything--DA3NESTED-GIANT-LARGE models--facebook--sam3; do
  printf '%s ' "$model"
  ref="$RC_HF_CACHE/hub/$model/refs/main"
  if [[ -r "$ref" ]]; then cat "$ref"; else printf 'missing\n'; fi
done
# With incompatible shared refs, use this cache for this checkout:
# export RC_HF_CACHE="$base/.cache/BITE-harness/huggingface"
```

In a PI shell, prepare the approved file lists and measure what the target needs. `Total transferred file size` estimates the missing content for each group. The CPU recovery verifies the destination against the manifest.

```bash
cd /home/ai5377/BITE-harness
stage=$(mktemp -d /tmp/bite-tigris-assets.XXXXXX)
verified=/tmp/bite-sporc-assets-verified.json
if printf '%s  %s\n' 1f937ba2f297218d2ff56b17360db7adb356ffd44440b64f1c87694cb1806586 "$verified" | sha256sum --check --status; then
  cp "$verified" "$stage/sporc-assets.json"
else
  LMUData="$PWD/data" HF_HUB_CACHE="$PWD/.cache/huggingface/hub" \
    .venv/bin/python -m scripts.sporc.assets inventory --manifest "$stage/sporc-assets.json"
fi
for group in data hub retained; do
  .venv/bin/python -m scripts.sporc.assets files --manifest "$stage/sporc-assets.json" \
    --group "$group" > "$stage/$group.files"
done

rit=ai5377@tigris.rc.rit.edu
base=/shared/rc/defake/agentic_security
checkout="$base/BITE-harness"
rit_hf=${rit_hf:-$base/.cache/huggingface}
rit_data=${rit_data:-$checkout/data}
retained=outputs/parsec_vl/icaps2027-capacity/additional-phase4-20261205-r1
ssh "$rit" "mkdir -p '$checkout/data' '$rit_data' '$checkout/$retained' '$rit_hf/hub'"
transfer_assets() {
  local -a args=(-a --ignore-existing --partial-dir=.rsync-partial "$@")
  rsync "${args[@]}" --files-from="$stage/data.files" data/ "$rit:$rit_data/" &&
    rsync "${args[@]}" --files-from="$stage/hub.files" .cache/huggingface/hub/ "$rit:$rit_hf/hub/" &&
    rsync "${args[@]}" --files-from="$stage/retained.files" "$retained/" "$rit:$checkout/$retained/" &&
    rsync "${args[@]}" "$stage/sporc-assets.json" "$rit:$checkout/data/"
}
transfer_assets --dry-run --stats
```

```bash
transfer_assets
```

If CPU recovery reports a mismatch in a file already present on RIT, use the checksum repair procedure before retrying. [Asset staging and checksums](RIT_SPORC_BICAS_VL_DEPLOYMENT.md#stage-and-verify-assets)

### 4. Install the complete ARM64 environment on a CPU-only node

Run the single CPU recovery in §3 after staging the assets and delta. Keep its bundle exports in the submission shell. Define these helpers for subsequent profiling and campaign dispatch.

```bash
cd /shared/rc/defake/agentic_security/BITE-harness
export RC_CLUSTER=tigris RC_ACCOUNT=defake
export SBATCH_QOS=coll_golisano_college_of_computing_and_information_sciences
export RC_HF_CACHE=${RC_HF_CACHE:-/shared/rc/defake/agentic_security/.cache/huggingface}
rc_python="${RC_ENV_ROOT:-$HOME/venvs}/BITE-harness-tigris/bin/python"
out=outputs/parsec_vl/icaps2027-agentic-experiments

gpu_nodes=$(sinfo -h -N -p tigris -o '%N %G' | awk '$2 ~ /gpu:/ {print $1}' | sort -u | paste -sd, -)
job() {
  local output status id
  output=$(bash rc/submit.sh "$@" 2>&1); status=$?
  printf '%s\n' "$output" >&2
  ((status == 0)) || return "$status"
  id=$(sed -nE 's/.* as job ([0-9]+) on tigris.*/\1/p' <<< "$output")
  [[ "$id" =~ ^[0-9]+$ ]] || return 1
  printf '%s\n' "$id"
}
wait_ok() {
  local id
  for id in "$@"; do bash rc/wait.sh "$id" || return; done
}
```

### 5. Run one bounded GH200 smoke after CPU recovery

After the CPU recovery receipt includes the ready fingerprint and verified assets, run the smoke in §4. It records the GPU-node platform evidence on the same GH200 used by the services.

```bash
smoke_run="tigris-smoke-$(date -u +%Y%m%d-%H%M%S)"
smoke=$(RC_TIME=01:30:00 job "exec python scripts/sporc/run.py smoke --run-id $smoke_run") &&
  wait_ok "$smoke" && cat "logs/tigris/parsec/$smoke-0/smoke-passed.json"
```

Review `allocation.json`, `verify-A.json`, `gpu.jsonl`, service logs, and `cleanup.json` for that smoke job. Confirm the full context, native scoring, complete service coexistence, and the observed GPU memory before E0. The smoke uses development inputs and exercises B3, B6R and B7.

```bash
smoke_logs="logs/tigris/parsec/$smoke-0"
"$rc_python" -c 'import json, sys; print("Peak sampled MiB", max(int(json.loads(line)["used_mib"]) for line in open(sys.argv[1])))' "$smoke_logs/gpu.jsonl"
"$rc_python" -c 'import json, sys; v=json.load(open(sys.argv[1])); print(json.dumps({"long_context": v["long_context"], "contention": v["contention"]}, indent=2))' "$smoke_logs/verify-A.json"
grep -E 'starting (verify-A|smoke-natural|smoke-fixed|audit)' "logs/tigris/BITE-harness-custom_$smoke.out"
sacct --jobs "$smoke" --format=JobID,State,Submit,Start,End,Elapsed,AllocTRES,MaxRSS
```

Use the smoke stage timestamps and native-scored result counts to record separate pilot rates for natural and fixed-plan rollouts. Keep their elapsed stage times separate from Slurm wait and service initialization. Record sampled memory and utilization from the 15-second job telemetry and the one-second contention diagnostic. The verifier recommends a shared GPU group when the maximum pairwise slowdown exceeds 1.3×. It reports the triple slowdown separately. In historical job `1388502`, the 1.198× pairwise maximum yielded `PER_TOOL_POOLS_ADEQUATE` under this rule and the 1.353× triple slowdown exceeded 1.3×. Use both values when interpreting the approximation for colocated service traffic.

### 6. Submit independent E0 profiles together

Compare one and two workers first, with two provisional. Evaluate four if feasible starts and measured throughput predict an earlier audited finish. Queue the required calibrations together. Use one authoritative E0 after checking the compatibility receipt. If the same node supplied more than one profile, retain the existing receipts and submit a replacement on a distinct node with `--exclude=NODE`. Follow the bounded reprofile rule in the guide if timings disagree.

```bash
profile_tigris() {
  local n="$1" i id path tag="$(date +%Y%m%d-%H%M%S)"
  local -a ids=() profiles=() compare_args=()
  profile=
  compare_flags=()
  for ((i=0; i<n; i++)); do
    id=$(RC_TIME=03:00:00 job "exec python scripts/sporc/run.py e0 --run-id tigris-e0-$tag-$i") || return
    ids+=("$id")
  done
  wait_ok "${ids[@]}" || return
  for id in "${ids[@]}"; do
    path=$(sed -n 's/^TIGRIS E0 profile: //p' "logs/tigris/BITE-harness-custom_$id.out")
    [[ -s "$path" ]] || return 1
    profiles+=("$path")
    compare_args+=(--profile "$path")
  done
  if ((n > 1)); then
    compare="$PWD/$out/tigris-e0-comparison-$tag.json"
    "$rc_python" -m openvlharness.parsec_vl.agentic.distributed compare "${compare_args[@]}" --output "$compare" || return
    compare_flags=(--comparability "$compare")
  fi
  profile="${profiles[0]}"
  printf 'Authoritative E0 %s\n' "$profile"
}

workers=2
profile_tigris "$workers"
```

Set `workers=1` if the account limits or measured completion estimate favor one worker. Evaluate `workers=4` when the queue and measured rates predict an earlier audited finish, with four comparable E0 profiles from distinct nodes. Once the first E0 completes, use the measured startup and per-experiment rates to compare the remaining wait for each worker count. Use distinct nodes and the compatibility receipt for the selected count.

For the fallback comparison, check PI with `nvidia-smi`. On SPORC use `sinfo -p sporc,sporc-gpu`, `squeue --me --start`, and `sbatch --test-only --account=defake --partition=sporc-gpu --nodes=1 --ntasks=1 --cpus-per-task=16 --mem=128G --gres=gpu:a100:4 --time=12:00:00 --wrap=true`. Use the authorized GPU partition from your account if it differs. RIT's historical averages do not enter this comparison as current wait estimates.

### 7. Run the approved main, essential, and remaining campaigns

The helper checks preparation before submitting workers, then submits the physical shards independently alongside one CPU job. A failed CPU job or shard stops the helper before merge. After fixing an interrupted shard, resume only that shard and use the restart and merge commands below. A failed merge or audit stops the next campaign.

```bash
run_phase() {
  local phase="$1" run="$2" source="${3:-}" prep id i cpu merge
  local -a prior=() shard_jobs=()
  [[ -z "$source" ]] || prior=(--main-run "$source")
  test -s "${profile:-}" || return 1
  prep=$(RC_TIME=04:00:00 job "exec python scripts/sporc/run.py $phase --run-id $run --profile $profile --prepare-shards $workers ${compare_flags[*]} ${prior[*]}") || return
  wait_ok "$prep" && test -s "$out/$run/tigris_dispatch.json" || return
  cpu=$(RC_GPUS=0 RC_CPUS=8 RC_MEM=32G RC_TIME=04:00:00 job \
    "exec python scripts/sporc/run.py cpu --run-id $run" --exclude="$gpu_nodes") || return
  for ((i=0; i<workers; i++)); do
    id=$(RC_TIME=12:00:00 job "exec python scripts/sporc/run.py worker --run-id $run --shard-index $i" --no-requeue) || return
    shard_jobs+=("$id")
    "$rc_python" -m openvlharness.parsec_vl.agentic.distributed register "$run" --shard-index "$i" --job-id "$id" || return
  done
  wait_ok "$cpu" "${shard_jobs[@]}" || return
  merge_and_verify "$run"
}
merge_and_verify() {
  local run="$1" merge
  merge=$(RC_GPUS=0 RC_CPUS=8 RC_MEM=32G RC_TIME=04:00:00 job \
    "python scripts/sporc/run.py merge --run-id $run && exec python scripts/parsec_vl/experiments/audit_results.py --run-dir $out/$run --strict" \
    --exclude="$gpu_nodes") || return
  wait_ok "$merge" && test -s "$out/$run/tigris_complete.json" && cat "$out/$run/VERIFICATION.md"
}

tag=$(date +%Y%m%d-%H%M%S)
main="tigris-main-$tag"
essential="tigris-essential-$tag"
remaining="tigris-remaining-$tag"
run_phase main "$main" &&
  run_phase essential "$essential" "$main" &&
  run_phase remaining "$remaining" "$main"
```

### 8. Monitor, recover and estimate completion

```bash
run="$main"
"$rc_python" -m openvlharness.parsec_vl.agentic.monitor "$run" --once
squeue --me --start
if [[ -s "$out/$run/dispatch/INTERIM.md" ]]; then cat "$out/$run/dispatch/INTERIM.md"; fi

# Resume one failed or interrupted shard after its prior job is terminal.
shard=0
retry=$(RC_TIME=12:00:00 job "exec python scripts/sporc/run.py worker --run-id $run --shard-index $shard" --no-requeue) &&
  "$rc_python" -m openvlharness.parsec_vl.agentic.distributed register "$run" --shard-index "$shard" --job-id "$retry" &&
  wait_ok "$retry"

# Run after all other shards and the CPU phase are complete.
merge_and_verify "$run"
```

Use `sacct --jobs JOB_IDS --format=JobID,State,Submit,Start,End,Elapsed,AllocTRES,MaxRSS` to measure actual wait and execution time. The slowest worker's remaining queue, initialization and rolling execution time determine the physical branch. Add the longer of the CPU and physical branches, then measured merge and audit time. Record natural and fixed-plan throughput separately from the worker's per-experiment logs and progress. Keep the full-dataset campaign separate.
