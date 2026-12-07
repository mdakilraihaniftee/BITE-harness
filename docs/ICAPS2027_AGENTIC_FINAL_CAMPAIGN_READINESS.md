# PARSEC-VL — Final campaign readiness (2026-12-06)

Branch `icaps_27`. All changes are uncommitted. Neither the small nor the full campaign has
been executed. The only runs were bounded smoke verifications.

## 1. Four-GPU execution

The user confirmed authorization for all four L40S GPUs. Each replica has its own endpoints:

| Replica | Qwen3-VL-8B (131072 context) | SAM3 + OCR + depth | Router | Variables |
|---|---|---|---|---|
| A | GPU 2, :8222 | GPU 3, :8086/:8085/:8087 | :18103 (reused, never restarted) | `.env` |
| B | GPU 0, :8223 | GPU 1, :8186/:8185/:8187 | :18104 | `configs/parsec_vl/experiments/replicas/replica_b.env` |

**How the replicas are separated**
- `scripts/env.sh` reads replica B's variables through `PARSEC_ENV_OVERRIDE`.
- The agent profile takes its router from `PARSEC_TOOL_ROUTER_URL`.

**Deployments** (`services.yaml`)
- `two_gpu_shared`: replica A only.
- `four_gpu_replicated`: replicas A and B. This is the default.
- Both share the architecture `shared_tool_gpu_v1` (one tool GPU per replica), so their rollouts are comparable and can be reused.

**The parallel controller** (`agentic/replicas.py`)
- **Assignment:** physical rollouts are grouped by question or plan. Every arm of a matched comparison runs on the same replica. Groups are assigned round-robin to healthy replicas, and a group that has started keeps its replica.
- **Workers:** each replica has its own worker process with its own shard checkpoint. A worker checks health before every rollout and stops with exit code 3 if its replica becomes unavailable.
- **Merging:** shards are merged with the first record winning. Duplicates are listed in `merge_report.json`.
- **Unrun rollouts:** anything not executed is recorded as NOT_EXECUTED and retried on resume.
- **Offline work:** experiments that need no GPU run in one concurrent thread (`--concurrent-offline`).

**Not done**
- The §14 deployment comparison (two-GPU vs four-GPU throughput on natural rollouts).
- The §17 cross-service contention measurement (SAM3+OCR, SAM3+Depth, OCR+Depth, all three).

The default deployment is therefore provisional. The only concurrency evidence is the replica-B
cold-call measurement from the readiness pass (SAM3 1.61×, depth 2.05×, OCR 1.27×) and the E0 smoke
runs below, in which both replicas executed concurrently. No shared physical gate was added.

## 2. E0, the natural hook, deadlines, budgets and the freeze

**Full E0** is 280 rollouts: 30/30/30/30 repetitions plus 20 for the camera tool, on each
replica. The profile adds:
- mean, median, sd, p90 and p95;
- per-replica medians, with comparability required to be within a ratio of 1.25 (otherwise the profile is refused);
- a size model (median per megapixel tercile) where Spearman ρ ≥ 0.5 with n ≥ 15;
- the architecture, so a profile measured on another architecture is refused.

**Natural hook (§24): connected.**
- `natural.run_one(estimates_profile=...)` passes the frozen medians to the B7 Phase-4 plan executor. Tools without a profiled median fall back to the executor's own model.
- The profile fingerprint is in the B7 rollout fingerprint and in every phase4 record.
- B0–B6 have no hook that reads duration estimates, so their fingerprints do not change.
- Regression tests: `tests/parsec_vl/test_agentic_campaign.py`.

**Calibration** (`agentic/calibration.py`) runs on development plans only. The check run used
the pilot profile, so a final calibration still has to be run on the full E0 profile. Its findings:
- **Deadlines:** 16/24 investigations are degenerate (T_opt = T_wait, so speculation cannot help). TIGHT is below T_wait in 8/24. All three levels are distinct only because of the multipliers.
- **Budgets:** in 22/24 investigations all three levels resolve to **one** cap, because the worst-case world requires every action (mandatory = total). In the other 2/24 there are two distinct caps.
- **Consequence:** a rollout's budget identity is now the effective cap. Coinciding levels are executed once and reused: 92 of 144 E04 rollouts in the small campaign, 184 of 288 in the full campaign. E04 reports `budget_distinctness.json`.
- **Decision for the researcher:** with the current rule, E04 is mostly a single condition. The rule was reported, not redefined.

**Freeze** (`agentic/freeze.py`)
- It writes `EXPERIMENT_FREEZE.json` with everything §27 lists. The source fingerprint excludes the git commit, so committing does not change it.
- `--verify` compares a freeze with the current state. A correction creates a new version: `--supersedes <old> --correction "<what and why>"`.
- The wrappers verify the freeze before executing.

## 3. Scientific scope changes

- **B6 added to E01 (§29):** E01 now runs B1, B2, B3, B6 and B7.
- **New E01P, plan-enabled evaluation (§30):** compares B3 (e3: plan protocol, no speculation), B6 (e5) and B7 (e5 + Phase-4).
  - Every method gets the same plan tool and the same plan-encouraging instruction. The instruction contains no answers and no tool outcomes.
  - Records carry `plan_condition = PROMPT_ENABLED`. Natural E01 records are `NATURAL`. The frozen controlled plans are the conditional experiments E02 and E02L.
  - Sizes: small 2 questions per dataset (36 rollouts); full 10 per dataset (180 rollouts, a prospectively declared subset).
- **A9 moved to the principal ablations (§33):** they are now A0–A5 and A9. A8 stays NOT_APPLICABLE.
- **Not done:**
  - the §31 bounded A4/capacity-conditioned investigation;
  - §32 final-answer generation from fixed-plan artifacts.
  - Existing reports already keep evidence completion (`evidence_complete`, joint success) separate from answer correctness, which is scored only in natural experiments.

## 4. Planned rollouts (plan-only previews, 2026-12-06)

| Campaign | New | Reused (identical) | Notes |
|---|---:|---:|---|
| Full E0 stage | 280 | 0 | 140 per replica |
| Main SMALL | 440 | 92 | E00 is in the preview because no frozen profile exists yet. With a profile, E0 is skipped and the physical arms (E02L/E03L/E04L/E08L) are unblocked |
| Main FULL_PLANNED | 2,722 | 184 | E01 has 1,500 rollouts (300 questions × 5 methods); E01P has 180 |
| Supplementary FULL_PLANNED | 3,206 | 0 | E09: 360 rollouts blocked because no second backbone is served |
| FULL_DATASET (main, 5 methods) | 27,390 | — | 5,478 questions |

**Runtime estimate:** none is given yet. It needs throughput measured on natural rollouts; the
progress view computes it live from a rolling window. The E0 smoke ran 10 tool calls on two
replicas in about 40 s of execution, which is too little evidence to extrapolate from.

## 5. Wrappers, OR-Tools and progress

**Wrappers**
- `scripts/parsec_vl/experiments/launchers/run_{main,supplementary}_{small,full}.sh` are thin wrappers over `run_all_*.py`.
- Each step is described in `_common.sh` and in `FINAL_COPY_PASTE_COMMANDS.md`.

**OR-Tools**
- A persistent copy is at `~/.cache/parsec-vl/ortools-9.14.6206`, copied locally rather than downloaded.
- Search order: explicit path, then `PARSEC_ORTOOLS_PATH`, then the persistent copy, then `/tmp`.
- The recovery command is documented and never run automatically.

**Progress** (`progress.py`, `display.py`, `monitor.py`)
- Every experiment script and master runner shows progress automatically:
  - a live panel on a terminal or in tmux;
  - one line per minute in redirected logs.
- The panel covers the overall bar and ETA, each experiment's bar, the job currently running on each replica, and each GPU's role, status, utilization and memory.
- ETA comes from a rolling window of measured rollouts. Experiments without a measurement borrow the rate of their class (live or offline). Concurrent chains take the maximum, not the sum.
- On resume, completed rollouts count as done and elapsed time is carried forward.
- Rich is not installed, so a built-in ANSI renderer is used. No package was installed.

## 6. Verification

- **Tests:** 806 passed in `tests/parsec_vl`: 780 earlier tests plus 26 new ones.
- **Smoke runs** (`progress-smoke-20261206-r1`, `-r2`): E0 smoke on `four_gpu_replicated`.
  - Both replicas executed concurrently.
  - Each run was interrupted with SIGINT and resumed: 6 records merged, 4 new, 0 duplicates, 10/10.
  - The terminal panel (pseudo-terminal), log mode and the monitor were all checked.
  - Strict audit: 20 pass, 0 fail, 0 warn.
  - r1 shows a progress-count bug that was found here and fixed before r2.
- **Wrapper previews:** all four wrappers, plus `--full-dataset`. These validations were confirmed:
  - a pilot profile is rejected;
  - a missing `--main-run` is rejected;
  - `--full-dataset` is refused on the small wrappers.
- **Not verified:** a missing-service refusal in execute mode. The tool call was blocked because it included `--execute`; the code refuses before launching.

## 7. Source changes (uncommitted)

- **New modules:** `agentic/{replicas,progress,display,monitor,calibration,freeze,launch}.py`.
- **New scripts and configs:** `exp01p_plan_enabled_vqa.py`; the four launchers and `_common.sh`; `configs/parsec_vl/experiments/replicas/replica_{a,b}.env`; `tests/parsec_vl/test_agentic_campaign.py`.
- **Modified code:** `scripts/env.sh`; `agentic/{__init__,services,suite,runner,natural,reporting,audit,checkpoints,reference,registry}.py`.
- **Modified configs:** `services.yaml`, `agent_local_tools.yaml`, `baselines.yaml`, `ablations.yaml`, `minor.yaml`, `full.yaml`, `main_paper.yaml`, `campaign_profiles.yaml`.
- **Updated test:** `test_agentic_live_readiness.py`, whose preflight test is now scoped per replica.
- **Unchanged:** frozen research modules and earlier runs.

## 8. Recommended first command

```bash
scripts/parsec_vl/experiments/launchers/run_main_small.sh            # preview
scripts/parsec_vl/experiments/launchers/run_main_small.sh --execute  # E0 full stage -> calibration -> freeze -> SMALL campaign
```

## 9. Service status at hand-off (2026-12-06, 14:42 local)

At 14:41:54, after the smoke runs had finished, every vLLM engine died at the same moment with
`EngineCore died unexpectedly`: Qwen on replicas A and B, and OCR A. The SAM3 and depth servers
also stopped. Only the CPU routers (18103, 18104) are still running.

Another user's process (as8751) now holds memory on all four GPUs, about 42, 24, 22 and 23 GB.
No service was restarted, because a restart would compete with that allocation.

Before any campaign:
1. Check the GPUs with `nvidia-smi`.
2. Restart the services as in Section A of `FINAL_COPY_PASTE_COMMANDS.md`.
3. Confirm with `python -m openvlharness.parsec_vl.agentic.replicas health --deployment four_gpu_replicated`.

The wrappers refuse to execute while any replica is unhealthy.

Run-time estimates for every experiment and campaign are in Section K of
`FINAL_COPY_PASTE_COMMANDS.md`.
