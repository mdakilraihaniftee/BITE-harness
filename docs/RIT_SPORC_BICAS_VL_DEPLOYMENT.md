# BICAS-VL on RIT SPORC

BICAS-VL uses the existing PARSEC-VL implementation and the ICAPS-27 `FULL_PLANNED` protocol. The source inspected on PI was branch `icaps_27` at `ad3e373ba3a6855aa5dcbed84b462b6c01d55a58`. The working PI environments and results stay in their current checkout. Use separate SPORC campaign IDs and keep the SPORC checkout and outputs on RIT storage. [Campaign protocol](icaps2027/agentic_experiments/FINAL_COPY_PASTE_COMMANDS.md)

The deployment uses rc-kit v5 and requests a single x86_64 node on `sporc-gpu` under account `defake`. Four A100 GPUs are requested by default. Slurm mask slots 2 and 3 serve replica A, and slots 0 and 1 serve replica B. Each pair has one Qwen GPU and one SAM3, OCR and depth GPU. A separately profiled two-GPU allocation uses slots 0 and 1 for replica A. Every matched group stays on its assigned replica. RIT lists 40 GB A100s and shows four-GPU nodes in examples for the `sporc` partition. Confirm the account's partition and actual allocated GPU memory in Slurm. If `sporc-gpu` is unavailable and the account is authorized for GPUs on `sporc`, use `RC_PARTITION=sporc` for the GPU submissions. [RIT Research Computing FAQ](https://research-computing.git-pages.rit.edu/docs/faq.html) · [RIT Slurm tutorial](https://research-computing.git-pages.rit.edu/docs/slurm_quick_start_tutorial.html)

## Verify the published revision on PI

```bash
cd /home/ai5377/BITE-harness
git branch --show-current
git rev-parse HEAD
git ls-remote origin refs/heads/icaps_27
git status --short --untracked-files=no
```

## Log in and inventory SPORC

Use the RIT user's interactive Duo session. Use the full SHA from the publication handoff. Check your association, partition limits, shared checkout and home quotas before a build or submission.

```bash
ssh ai5377@sporcsubmit.rc.rit.edu
hostname
uname -m
getconf GNU_LIBC_VERSION
sinfo -p sporc,sporc-gpu -o '%P %a %l %G %C'
scontrol show partition sporc-gpu
sacctmgr -nP show assoc user=ai5377 account=defake format=Account,Partition,QOS,MaxTRES,MaxWall
squeue --me -o '%.18i %.12P %.10T %.12M %.10l %R'
quota -s
base=/shared/rc/defake/agentic_security
ls -ld "$base" "$base/.cache" "$base/.cache/huggingface" "$base/.cache/torch" "$HOME"
df -h "$base" "$HOME"
```

For a private repository with no existing read-only access, create a dedicated RIT deploy key and register its public key in the GitHub repository settings. Use a dedicated GitHub SSH alias pointing to that key, then set `repo_url=git@github-BITE-harness:mdakilraihaniftee/BITE-harness.git` before cloning. Test the alias with `git ls-remote "$repo_url" refs/heads/icaps_27`. Obtain only the access needed to read the reviewed branch.

```bash
repo_url=${repo_url:-https://github.com/mdakilraihaniftee/BITE-harness.git}
checkout="$base/BITE-harness"
read -r -p 'Approved deployment SHA: ' reviewed_sha
if [[ "$reviewed_sha" =~ ^[0-9a-f]{40}$ ]]; then
  if [[ ! -e "$checkout" ]]; then
    git clone --branch icaps_27 -- "$repo_url" "$checkout"
  fi
  cd "$checkout" &&
    test "$(git remote get-url origin)" = "$repo_url" &&
    test "$(git branch --show-current)" = icaps_27 &&
    test -z "$(git status --short --untracked-files=no)" &&
    test "$(git rev-parse HEAD)" = "$reviewed_sha" &&
    git rev-parse HEAD
else
  printf 'Enter the approved full Git SHA.\n' >&2
fi
```

If the checks fail on an existing checkout, verify its origin and drain any tracked and unmanaged jobs before changing its revision. Start a new checkout with its own environment root if the current checkout is in use. The master `rc-clone` runs setup during cloning, so the commands above use Git directly and schedule setup on a CPU node.

## Stage and verify assets

Generate a manifest on PI using the loaders' actual dataset catalog and pinned Hub snapshots. It covers the prepared main and supplementary TSVs, offline archive images, GLIP annotations and the two local E05 evidence files. It records SHA-256 for files and link destinations for the Hub snapshot symlinks. The PI inventory contains approximately 5.21 GB of benchmark assets, 33.13 GB of model blobs and metadata, and 89 KB of retained evidence. The amount to transfer depends on the shared cache inventory.

| Model | Offline revision | Required serving identity |
| --- | --- | --- |
| Qwen3-VL-8B-Instruct | `0c351dd01ed87e9c1b53cbc748cba10e6187ff3b` | Qwen/Qwen3-VL-8B-Instruct |
| PaddleOCR-VL-1.5 | `2a4195faa5e7914c12f2fc601d72c81caf8d2da5` | PaddlePaddle/PaddleOCR-VL-1.5 |
| Depth Anything 3 | `8615eefb62f2db4f8d6ebaa59160086981672829` | depth-anything/DA3NESTED-GIANT-LARGE |
| SAM3 | `3c879f39826c281e95690f02c7821c4de09afae7` | facebook/sam3 |

On PI:

```bash
cd /home/ai5377/BITE-harness
stage=$(mktemp -d /tmp/bite-sporc-assets.XXXXXX)
LMUData="$PWD/data" HF_HUB_CACHE="$PWD/.cache/huggingface/hub" \
  .venv/bin/python -m scripts.sporc.assets inventory --manifest "$stage/sporc-assets.json"
for group in data hub retained; do
  .venv/bin/python -m scripts.sporc.assets files --manifest "$stage/sporc-assets.json" \
    --group "$group" > "$stage/$group.files"
done
sha256sum "$stage/sporc-assets.json"
```

On SPORC, inspect the shared Hugging Face cache before transfer. For example:

```bash
export RC_HF_CACHE="$base/.cache/huggingface"
for model in models--Qwen--Qwen3-VL-8B-Instruct models--PaddlePaddle--PaddleOCR-VL-1.5 \
  models--depth-anything--DA3NESTED-GIANT-LARGE models--facebook--sam3; do
  printf '%s ' "$model"
  cat "$RC_HF_CACHE/hub/$model/refs/main"
done
du -sh "$RC_HF_CACHE"/hub/models--{Qwen--Qwen3-VL-8B-Instruct,PaddlePaddle--PaddleOCR-VL-1.5,depth-anything--DA3NESTED-GIANT-LARGE,facebook--sam3}
```

If an existing cache has conflicting refs or content, choose `$base/.cache/BITE-harness/huggingface` and carry that `RC_HF_CACHE` value through setup and every submission. Keep group permissions on approved shared storage. Use an existing prepared dataset root by setting `PARSEC_SPORC_DATA` consistently, or stage it in the checkout's `data/` as below.

On PI, set `rit_hf` to the verified target cache root. Run the three `rsync` commands with `--dry-run --stats` first to see what is missing. The transfer skips existing files and retains partial files for retry. The scheduled CPU `prep` compares the transferred checksums with the PI manifest.

```bash
rit=ai5377@sporcsubmit.rc.rit.edu
rit_base=/shared/rc/defake/agentic_security
rit_checkout="$rit_base/BITE-harness"
rit_hf="$rit_base/.cache/huggingface"
retained=outputs/parsec_vl/icaps2027-capacity/additional-phase4-20261205-r1
ssh "$rit" "mkdir -p '$rit_checkout/data' '$rit_checkout/$retained' '$rit_hf/hub'"
rsync -a --ignore-existing --partial-dir=.rsync-partial --files-from="$stage/data.files" \
  data/ "$rit:$rit_checkout/data/"
rsync -a --ignore-existing --partial-dir=.rsync-partial --files-from="$stage/hub.files" \
  .cache/huggingface/hub/ "$rit:$rit_hf/hub/"
rsync -a --ignore-existing --partial-dir=.rsync-partial --files-from="$stage/retained.files" \
  "$retained/" "$rit:$rit_checkout/$retained/"
rsync -a --ignore-existing "$stage/sporc-assets.json" "$rit:$rit_checkout/data/"
```

The existing `scripts/download_models.py` can acquire the same pinned revisions into a separate staging cache if transfer is unavailable. SAM3 requires authorized checkpoint access. This downloader changes model-ID refs in its target cache. Verify the staged copies with the recorded PI manifest before using them. The GPU jobs use local assets with Hugging Face and Transformers offline settings. The batch interface exposes no external search, paid judges or additional backbone activation.

## Build and check the isolated environments

rc-kit creates `$HOME/venvs/BITE-harness-sporc` using the root lock and the pinned managed CPython 3.11.18. `parsec-services/vllm`, `sam3`, `da3` and `ortools` under that environment are independent. Installed PI interpreters were all CPython 3.11.2. The target adjusts the maintenance release and preserves the CPython 3.11 ABI. The PI environments together use roughly 28.4 GB before the package and native build caches. Allow space for rc-kit’s backup of a prior stamped installation during upgrades. PyTorch CUDA 12.8 packages and drivers must support A100 SM80. Imports and package selection alone establish no native-kernel readiness.

Use the login storage and account checks to select a valid CPU partition first.

```bash
cd /shared/rc/defake/agentic_security/BITE-harness
export RC_CLUSTER=sporc RC_ACCOUNT=defake
export RC_HF_CACHE=${RC_HF_CACHE:-/shared/rc/defake/agentic_security/.cache/huggingface}
srun --account=defake --partition=sporc --nodes=1 --ntasks=1 --cpus-per-task=8 \
  --mem=32G --time=02:00:00 bash rc/setup.sh

submit_sporc() {
  local result
  result=$(bash rc/submit.sh "$@" 2>&1) || { printf '%s\n' "$result" >&2; return 1; }
  printf '%s\n' "$result" >&2
  sed -nE 's/.* as job ([0-9]+) on sporc.*/\1/p' <<< "$result"
}

prep_job=$(submit_sporc prep)
bash rc/wait.sh "$prep_job"
cpu_job=$(RC_GPUS=0 submit_sporc check --mem=32G --cpus-per-task=8)
bash rc/wait.sh "$cpu_job"
gpu_job=$(submit_sporc check)
bash rc/wait.sh "$gpu_job"
cat "logs/sporc/parsec/$gpu_job-0/allocation.json"
```

Review actual GPU memory, UUID mapping, CUDA matmul in all three PyTorch environments, drivers and glibc after the four-GPU check. The supervisor uses the original Slurm mask and validates every logical slot against the CUDA driver's UUID and NVML's process records. An absent mask, a duplicate token or a CUDA/NVML mismatch stops the job. The default proposal is 16 CPUs and 128 GB of host RAM. Use `RC_CPUS`, `RC_MEM`, `RC_TIME` and Slurm overrides after seeing actual limits and smoke measurements.

## Job-scoped services, physical smoke and restart drill

The supervisor selects job-local loopback ports, checks that the listener belongs to the service's own process session, and distributes the same endpoints to services and workers. It starts SAM3 and depth before OCR, then Qwen and both routers. It checks inference, grounding, OCR recovery, depth at native resolution, camera operations, zoom and concurrent tool calls on the development split. It records service logs, PIDs, GPU UUIDs, timing and telemetry, and cleans up the job's processes on exit. The smoke uses a one-replica pilot E0 for a bounded controlled workload and exercises both replicas with the full functional service probes. It requires an answer and native score for both a natural and a controlled scheduling example, plus the strict audit.

```bash
smoke_job=$(submit_sporc smoke)
bash rc/wait.sh "$smoke_job"
cat "logs/sporc/parsec/$smoke_job-0/smoke-passed.json"
cat "logs/sporc/parsec/$smoke_job-0/cleanup.json"
```

Review `verify-A.json`, `verify-B.json`, `placement.json` and `gpu.jsonl` in the same directory. The Qwen context remains 131072 with 0.90 GPU-memory utilization. PaddleOCR-VL remains at 0.25, with SAM3 and native-resolution DA3 sharing its GPU. If any model fails to initialize or simultaneous tools exhaust memory, stop at that gate and record the observed GPU class and error. An A100 with more memory can be evaluated with the same settings if one is available. Changes to context, precision, resolution, models or quantization require scientific approval.

When four GPUs cannot be scheduled, run `RC_GPUS=2 submit_sporc check` and `RC_GPUS=2 submit_sporc smoke` with a distinct prefix for the later E0 and campaign. Apply `RC_GPUS=2` to every submission for that deployment. Actual one-replica runtime needs measurement. PI development rates suggest that two replicas improved natural throughput by approximately 1.6–2×.

Use a stable development run name to check interruption and recovery before full execution:

```bash
drill=sporc-smoke-resume
drill_job=$(submit_sporc "exec python scripts/sporc/run.py smoke --run-id $drill")
# After smoke-rollouts.log shows written results, read the supervisor PID from the job record.
pid=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["pid"])' \
  "logs/sporc/parsec/$drill_job-0/supervisor.json")
srun --jobid="$drill_job" --overlap --ntasks=1 --cpus-per-task=1 --gres=none kill -USR1 "$pid"
bash rc/wait.sh "$drill_job"
drill_resume=$(submit_sporc "exec python scripts/sporc/run.py smoke --run-id $drill --resume")
bash rc/wait.sh "$drill_resume"
```

The signal step depends on RIT allowing overlapping steps on the allocation. Allow checkpoint cleanup before Slurm's hard limit. For a node failure or hard cancellation, wait for accounting and resume in a fresh allocation. The recovery uses the persisted JSONL records and replica assignment per group.

## Hardware-specific E0 and full campaigns

Before E0, verify the PI campaign's freeze and plan inventory. The inspected PI full folders are previews, and the discovered generated plans are development-only. SPORC assigns its own physical identity to the E0 and result fingerprints. Cluster, GPU model and per-slot memory, driver, CUDA runtime, environment fingerprint, service parameters, model revisions and replica count identify a compatible class. Node, GPU UUID and Slurm job ID are recorded as allocation provenance. The bounded E0 stage preserves one full development profile plus one permitted reprofile if replica agreement fails. Reject an incompatible profile or a failed second comparison.

```bash
e0=sporc-a100-e0-v1
e0_job=$(RC_TIME=03:00:00 submit_sporc "exec python scripts/sporc/run.py e0 --run-id $e0")
bash rc/wait.sh "$e0_job"
grep 'SPORC E0 profile:' "logs/sporc/BITE-harness-custom_$e0_job.out"
out=outputs/parsec_vl/icaps2027-agentic-experiments
export PARSEC_E0_PROFILE=$(sed -n 's/^SPORC E0 profile: //p' "logs/sporc/BITE-harness-custom_$e0_job.out")
test -s "$PARSEC_E0_PROFILE"
```

Review measured startup, fixed-plan and natural rollout rates, replay and storage time before choosing the full wall time. The existing L40S estimates are 8–12 hours for main, 40–70 minutes for essential supplementary, and 8 hours 45 minutes to 12 hours 15 minutes for complete supplementary. For the A100 estimate, use measured wall throughput with both replicas, then add calibration, plan generation, reporting and a scheduling margin. The Slurm defaults are initial sizing proposals.

Use the following only after full execution has been approved. Run IDs, profiles and the main reuse source remain explicit. The job runs the principal master wrapper, which performs development calibration, stage-1 freeze, frozen test-plan generation, eligibility and stage-2 freeze, then runs the comparisons on matched plans. Review the result and strict audit before submitting supplementary work.

```bash
export PARSEC_RUN_ID=sporc-a100-main-full-v1
main_job=$(submit_sporc full --no-requeue)
bash rc/wait.sh "$main_job"
cat "$out/$PARSEC_RUN_ID/VERIFICATION.md"
test -s "$out/$PARSEC_RUN_ID/sporc_complete.json"
```

Run either the complete supplementary program directly, or run essential followed by `remaining`. The latter path preserves the existing E13L repetitions without scheduling them a second time. The explicit main source must have passed its strict audit on the same E0 and hardware identity. Unavailable E09 backbones remain blocked.

```bash
essential_job=$(RC_TIME=03:00:00 submit_sporc \
  "exec python scripts/sporc/run.py essential --run-id sporc-a100-supp-essential-v1 --main-run $PARSEC_RUN_ID --profile $PARSEC_E0_PROFILE")
bash rc/wait.sh "$essential_job"
remaining_job=$(RC_TIME=18:00:00 submit_sporc \
  "exec python scripts/sporc/run.py remaining --run-id sporc-a100-supp-e09-e10-v1 --main-run $PARSEC_RUN_ID --profile $PARSEC_E0_PROFILE")
bash rc/wait.sh "$remaining_job"
```

Alternatively, run the complete profile in one job.

```bash
complete_job=$(RC_TIME=18:00:00 submit_sporc \
  "exec python scripts/sporc/run.py complete --run-id sporc-a100-supp-complete-v1 --main-run $PARSEC_RUN_ID --profile $PARSEC_E0_PROFILE")
bash rc/wait.sh "$complete_job"
```

## Optional FULL_DATASET workloads

The PI prepared data contains 5,478 main questions and 591 supplementary expansion questions. The separate full-dataset runs would schedule 27,390 and 1,773 physical rollouts respectively. At the reported PI mean of 46 seconds per natural rollout and ideal two-replica concurrency, the four-GPU arithmetic yields about 700 and 45 GPU-hours before overhead. Measure SPORC rates and plan multiple resumed allocations if the wall time exceeds a partition limit. These commands run only the requested full-dataset expansion using the already validated E0.

```bash
main_fd=$(submit_sporc \
  "exec python scripts/sporc/run.py main --run-id sporc-a100-main-dataset-v1 --profile $PARSEC_E0_PROFILE --full-dataset" \
  --time=18:00:00 --no-requeue)
supp_fd=$(submit_sporc \
  "exec python scripts/sporc/run.py complete --run-id sporc-a100-supp-dataset-v1 --profile $PARSEC_E0_PROFILE --full-dataset" \
  --time=18:00:00 --no-requeue)
```

## Monitor, resume, audit and transfer

Run the login-node progress monitor on shared files and inspect the recorded compute-node GPU readings.

```bash
squeue -j "$main_job" -o '%.18i %.12P %.10T %.12M %.10l %R'
scontrol show job "$main_job"
sacct -j "$main_job" --format=JobID,State,ExitCode,AllocTRES,Elapsed,MaxRSS
bash rc/status.sh "$main_job"
tail -F "logs/sporc/parsec/$main_job-0/campaign.log" "logs/sporc/parsec/$main_job-0/gpu.jsonl"
"$HOME/venvs/BITE-harness-sporc/bin/python" -m openvlharness.parsec_vl.agentic.monitor "$PARSEC_RUN_ID" --once
cat "$out/$PARSEC_RUN_ID/CAMPAIGN_PROGRESS.md"
cat "$out/$PARSEC_RUN_ID/VERIFICATION.md"
```

The progress view includes recent throughput, ETA, incomplete work and blockers. The job's `placement.json` identifies service GPUs and processes. To resume a stopped main campaign, keep the original ID and E0 file. Use the same action, main source and `--full-dataset` flag when resuming a supplementary or dataset job. Recreated services can use different loopback ports and physical UUIDs on equivalent hardware.

```bash
resume_job=$(RC_TIME=18:00:00 submit_sporc \
  "exec python scripts/sporc/run.py main --run-id $PARSEC_RUN_ID --profile $PARSEC_E0_PROFILE --resume" --no-requeue)
bash rc/wait.sh "$resume_job"
audit_job=$(RC_GPUS=0 RC_CPUS=4 RC_MEM=16G submit_sporc \
  "exec python scripts/parsec_vl/experiments/audit_results.py --run-dir $out/$PARSEC_RUN_ID --strict")
bash rc/wait.sh "$audit_job"
```

On SPORC, after jobs finish, create a checksum index for the complete campaign tree and its Slurm evidence:

```bash
cd /shared/rc/defake/agentic_security/BITE-harness
out=outputs/parsec_vl/icaps2027-agentic-experiments
find "$out" logs/sporc -type f -print0 | sort -z | xargs -0 -r sha256sum > logs/sporc-results.sha256
```

On PI, retrieve under a dedicated archive root. Repeat the transfers after interruption to resume.

```bash
ri_login=ai5377@sporcsubmit.rc.rit.edu
ri_checkout=/shared/rc/defake/agentic_security/BITE-harness
pi_archive=/home/ai5377/BITE-harness/outputs/rit_sporc_archive
mkdir -p "$pi_archive"
rsync -aR --partial-dir=.rsync-partial "$ri_login:$ri_checkout/./outputs/parsec_vl/icaps2027-agentic-experiments/" "$pi_archive/"
rsync -aR --partial-dir=.rsync-partial "$ri_login:$ri_checkout/./logs/sporc/" "$pi_archive/"
rsync -aR "$ri_login:$ri_checkout/./logs/sporc-results.sha256" "$pi_archive/"
(cd "$pi_archive" && sha256sum -c logs/sporc-results.sha256)
```

The deployment validation report records what has been measured and the remaining SPORC gates. Treat unavailable authentication, quota or mismatched cache refs as operator dependencies. If environment setup is stale, re-run the CPU setup at the reviewed commit after all tracked jobs reach a terminal state. Keep job logs for resource, kernel or OOM failures and inspect the actual error before retrying. TIGRIS has a separate ARM64 environment and validation path. [SPORC validation report](RIT_SPORC_BICAS_VL_VALIDATION.md) · [TIGRIS deployment guide](RIT_TIGRIS_BICAS_VL_DEPLOYMENT.md)
