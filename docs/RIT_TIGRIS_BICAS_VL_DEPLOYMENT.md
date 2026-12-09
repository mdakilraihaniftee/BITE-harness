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

## 2. Prepare the reviewed shared checkout

Use the full `icaps_27` SHA from the publication handoff. SPORC and TIGRIS can read the same approved checkout and staged inputs. Drain pending and running jobs before changing the shared checkout or its environments. rc-kit protects tracked jobs from both schedulers.

```bash
base=/shared/rc/defake/agentic_security
checkout="$base/BITE-harness"
if [[ ! -d "$checkout" ]]; then
  git clone --branch icaps_27 https://github.com/mdakilraihaniftee/BITE-harness.git "$checkout"
fi
cd "$checkout"
git remote get-url origin
git branch --show-current
git rev-parse HEAD
git status --short --untracked-files=no
```

Compare the checkout SHA to the reviewed publication SHA before setup. For a private checkout, use the existing approved read-only deploy key procedure. Keep source updates separate from active jobs. [SPORC deployment guide](RIT_SPORC_BICAS_VL_DEPLOYMENT.md)

## 3. Build the ARM64 environment and validate shared assets

Run setup on a compute node. First inspect accessible ARM64 artifacts and environments from step 1. A verified package cache is reusable. rc-kit creates its own environment under `$HOME/venvs/BITE-harness-tigris` and does not mutate another project's environment. It shares the immutable asset cache with SPORC and uses the TIGRIS uv and native caches.

```bash
export RC_CLUSTER=tigris RC_ACCOUNT=defake
export RC_HF_CACHE=${RC_HF_CACHE:-$base/.cache/huggingface}
rc_python="$HOME/venvs/BITE-harness-tigris/bin/python"
srun --account=defake --partition=tigris --nodes=1 --ntasks=1 --cpus-per-task=8 \
  --mem=32G --time=02:00:00 bash rc/setup.sh

submit_tigris() {
  local result
  result=$(bash rc/submit.sh "$@" 2>&1) || { printf '%s\n' "$result" >&2; return 1; }
  printf '%s\n' "$result" >&2
  sed -nE 's/.* as job ([0-9]+) on tigris.*/\1/p' <<< "$result"
}

prep_job=$(RC_CPUS=8 RC_MEM=32G submit_tigris prep)
bash rc/wait.sh "$prep_job"
```

This installs the main ARM64 environment, all four service environments and the exact-reference solver. The scheduled `prep` verifies the existing `data/sporc-assets.json` manifest against the shared models, datasets and retained evidence. Look in `logs/tigris/parsec/$prep_job-0/assets.json` for the inventory. Use the existing SPORC asset staging instructions only for missing or incompatible files. There are four pinned model revisions and about 38.34 GB of inputs in the PI manifest before shared-cache reuse. [Asset staging and checksums](RIT_SPORC_BICAS_VL_DEPLOYMENT.md#stage-and-verify-assets)

### TIGRIS DA3 dependency

The installer verifies and applies the [approved DA3 patch](../scripts/tigris/da3-3d835ec-lazy-colmap.patch) to upstream commit `3d835ec1a5802d64a8b8b15f817a1ab54809bfe4`. Its SHA-256 is `bc055cc0c9682a61331f74b4f67330320c872b25d86149b701b97ab337a61eae`. It builds the patched Python package and installs it alongside the existing pinned DA3 dependencies. PyCOLMAP is an optional dependency for explicit COLMAP export. `prep` checks ordinary DA3 imports and the explicit error when COLMAP export is requested. The patch, dependency pins and setup files are inputs to the TIGRIS environment stamp.

## 4. Run one GH200 check and bounded smoke

```bash
check_job=$(submit_tigris check)
bash rc/wait.sh "$check_job"
cat "logs/tigris/parsec/$check_job-0/allocation.json"

smoke_job=$(submit_tigris smoke)
bash rc/wait.sh "$smoke_job"
cat "logs/tigris/parsec/$smoke_job-0/smoke-passed.json"
ls "logs/tigris/parsec/$smoke_job-0"
```

The CUDA check verifies one allocated SM90 GH200, its UUID and independent PyTorch runtimes. The supervisor starts all model and tool services on that GPU with per-job localhost ports, verifies compute-process placement, and cleans up its own processes. Qwen and OCR initially reserve approximately 44 and 13 GiB respectively, using fractions calculated from the GPU's reported memory. These allocations are starting settings for fit validation. The smoke measures full-context Qwen inference under tool activity, checks camera, zoom, grounding, OCR and native-resolution depth, and runs bounded development rollouts with native scoring. The fixed-plan check uses B3, B6R and B7. Inspect `verify-A.json`, `gpu.jsonl`, the sampled contention memory, service logs and `cleanup.json`. Record observed initialization and sampled memory. A failed model or simultaneous tool check pauses the campaign at this gate. Review measured contention before accepting the existing logical resource model for colocated hardware. Any required change to scientific assumptions needs separate approval.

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

When all shards have completed and the CPU stage has exited, run the CPU merge and strict verification. The merger checks every assigned configuration and refuses missing, duplicate or wrong-shard scientific results. It feeds the original hierarchy of analysis and reporting with checkpointed physical records. A missing worker never triggers model inference in the CPU merger.

```bash
merge_job=$(RC_GPUS=0 RC_CPUS=8 RC_MEM=32G RC_TIME=04:00:00 submit_tigris \
  "exec python scripts/sporc/run.py merge --run-id $main")
bash rc/wait.sh "$merge_job"
cat "$out/$main/VERIFICATION.md"
test -s "$out/$main/tigris_complete.json"

audit_job=$(RC_GPUS=0 RC_CPUS=4 RC_MEM=16G submit_tigris \
  "exec python scripts/parsec_vl/experiments/audit_results.py --run-dir $out/$main --strict")
bash rc/wait.sh "$audit_job"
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

PI is the established L40S baseline. GPUs 0–2 were occupied in the latest local check. SPORC A100 remains a fallback after its own memory and native validation. An H100 configuration needs confirmed account access, separate hardware gating and its own validated E0. TIGRIS becomes a candidate after native setup, the colocated smoke and compatible E0. If PI clears sooner and its estimated finish is earlier, use PI after production approval. Preserve the original hardware identity when resuming a physical campaign. [Validation and decision matrix](RIT_TIGRIS_BICAS_VL_VALIDATION.md)

## Fast execution catalog for a fresh TIGRIS install

Use the researcher's interactive SSH and Duo session. After the exact checkout is ready, run CPU setup, asset staging, and Slurm inventory in parallel from separate terminals. Run `prep` after both setup and staging finish. Begin GPU work with one bounded smoke, then submit the independent E0 profiles together. Campaign preparation and workers require the researcher's production approval after the smoke and profile checks.

### 1. Clone the reviewed commit on TIGRIS

```bash
ssh ai5377@tigris.rc.rit.edu
```

```bash
base=/shared/rc/defake/agentic_security
checkout="$base/BITE-harness"
repo_url=${repo_url:-https://github.com/mdakilraihaniftee/BITE-harness.git}
read -r -p 'Published deployment commit SHA: ' release

fresh_checkout() {
  [[ "$release" =~ ^[0-9a-f]{40}$ ]] || return 1
  if [[ ! -e "$checkout" ]]; then
    git clone --branch icaps_27 -- "$repo_url" "$checkout" &&
      git -C "$checkout" merge-base --is-ancestor "$release" origin/icaps_27 &&
      git -C "$checkout" checkout --detach "$release" || return
  fi
  cd "$checkout" &&
    test "$(git rev-parse HEAD)" = "$release" &&
    test -z "$(git status --porcelain --untracked-files=no)"
}
fresh_checkout && git rev-parse HEAD
```

Continue from the exact reviewed SHA. For a private GitHub repository, use your approved read-only GitHub endpoint as `repo_url`.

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

In a PI shell, prepare the approved file lists and measure what the target needs. `Total transferred file size` estimates the missing content for each group. The CPU `prep` job verifies the destination against the manifest.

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

If `prep` reports a mismatch in a file already present on RIT, use the checksum repair procedure before retrying. [Asset staging and checksums](RIT_SPORC_BICAS_VL_DEPLOYMENT.md#stage-and-verify-assets)

### 4. Install the complete ARM64 environment on a CPU-only node

Run this in your TIGRIS shell while assets are being staged. Setup builds the approved DA3 package from pinned source and checks all service dependency locks.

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
setup_tigris() {
  [[ -n "$gpu_nodes" ]] || { printf 'TIGRIS GPU node inventory is empty\n' >&2; return 1; }
  srun --account=defake --partition=tigris --qos="$SBATCH_QOS" --exclude="$gpu_nodes" --nodes=1 --ntasks=1 \
    --cpus-per-task=8 --mem=32G --time=02:00:00 bash rc/setup.sh
}

setup_tigris
```

### 5. Verify the inputs, then run one bounded GH200 smoke

Run this after asset staging and CPU setup succeed. The smoke runs the CUDA probe on the same GH200 used by the services.

```bash
test -n "${gpu_nodes:-}" &&
  prep=$(RC_GPUS=0 RC_CPUS=8 RC_MEM=32G job prep --exclude="$gpu_nodes") && wait_ok "$prep" &&
  cat "logs/tigris/parsec/$prep-0/assets.json" &&
  smoke=$(job smoke) && wait_ok "$smoke" &&
  cat "logs/tigris/parsec/$smoke-0/smoke-passed.json"
```

Review `allocation.json`, `verify-A.json`, `gpu.jsonl`, service logs, and `cleanup.json` for that smoke job. Confirm the full context, native scoring, complete service coexistence, and the observed GPU memory before E0. The smoke uses development inputs and exercises B3, B6R and B7.

```bash
smoke_logs="logs/tigris/parsec/$smoke-0"
"$rc_python" -c 'import json, sys; print("Peak sampled MiB", max(int(json.loads(line)["used_mib"]) for line in open(sys.argv[1])))' "$smoke_logs/gpu.jsonl"
"$rc_python" -c 'import json, sys; v=json.load(open(sys.argv[1])); print(json.dumps({"long_context": v["long_context"], "contention": v["contention"]}, indent=2))' "$smoke_logs/verify-A.json"
grep -E 'starting (verify-A|smoke-natural|smoke-fixed|audit)' "logs/tigris/BITE-harness-smoke_$smoke.out"
sacct --jobs "$prep,$smoke" --format=JobID,State,Submit,Start,End,Elapsed,AllocTRES,MaxRSS
```

Use the smoke stage timestamps and native-scored result counts to record separate pilot rates for natural and fixed-plan rollouts. Keep their elapsed stage times separate from Slurm wait and service initialization. Record sampled memory and utilization from the 15-second job telemetry and the one-second contention diagnostic. Compare isolated and concurrent tool medians, the reported slowdown decision and the full-context result. If the observed shared-GPU contention makes the logical per-tool pools unsuitable, stop before campaign use and review the scientific assumptions.

### 6. Submit independent E0 profiles together

Set `workers` to 4, 2, or 1 according to actual account capacity. This queues each calibration before waiting on any of them. Use one authoritative E0 after checking the compatibility receipt. If the same node supplied more than one profile, retain the existing receipts and submit a replacement on a distinct node with `--exclude=NODE`. Follow the bounded reprofile rule in the guide if timings disagree.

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

workers=4
profile_tigris "$workers"
```

Set `workers=2` or `workers=1` if the account limits or start estimates favor a smaller run. Once the first E0 completes, use the measured startup and per-experiment rates to compare the remaining wait for each worker count. Use distinct nodes and the compatibility receipt for the selected count.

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
  local run="$1" merge audit
  merge=$(RC_GPUS=0 RC_CPUS=8 RC_MEM=32G RC_TIME=04:00:00 job "exec python scripts/sporc/run.py merge --run-id $run" --exclude="$gpu_nodes") || return
  wait_ok "$merge" && test -s "$out/$run/tigris_complete.json" || return
  audit=$(RC_GPUS=0 RC_CPUS=4 RC_MEM=16G job \
    "exec python scripts/parsec_vl/experiments/audit_results.py --run-dir $out/$run --strict" --exclude="$gpu_nodes") || return
  wait_ok "$audit" && cat "$out/$run/VERIFICATION.md"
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
