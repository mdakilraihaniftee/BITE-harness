# PARSEC-VL final campaign: copy-paste commands (refined program, 2026-12-06; corrections 2026-12-07)

> **2026-12-07.** Corrections after the SMALL PILOT (`docs/ICAPS2027_AGENTIC_SMALL_RUN_CORRECTIONS.md`).
> New in this catalog:
> - Section L: reanalysis of the completed small campaign (no new inference);
> - Section F: the essential supplementary option (`--essential`);
> - Section K: run times updated with the rates measured in the small campaign.
>
> The four master wrappers are unchanged in use.

Every command runs from the repository root (`cd ~/BITE-harness`). The four wrappers in
Section F set up the environment themselves. For the individual commands, first run:

```bash
cd ~/BITE-harness && source .venv/bin/activate && source scripts/env.sh
export PYTHONPATH=$PWD:$HOME/.cache/parsec-vl/ortools-9.14.6206
OUT=outputs/parsec_vl/icaps2027-agentic-experiments
D=$(date +%Y%m%d)
```

Scales:

| Scale | Mode | Split | Use |
|---|---|---|---|
| **SMALL (PILOT)** | `minor` | `--split development` | readiness only; every report labelled PILOT; never pooled with confirmatory results |
| **FULL_PLANNED** | `full` | `test` (default) | confirmatory; only after the two-stage freeze |
| **FULL_DATASET** | `full` | `test` | every prepared official item; `--full-dataset` in a full wrapper (Section I) |

The confirmatory order is:

1. E0 profile (Section B);
2. calibration;
3. stage-1 freeze;
4. E1P-F plan generation on the test split;
5. stage-2 freeze;
6. the campaign (Section F).

The wrappers do all of this automatically. Section J covers monitoring and Section K run times.
Every argument shown here was checked against the scripts' `--help` on 2026-12-06.

## A. Environment and services

```bash
python scripts/parsec_vl/experiments/services.py status                      # read-only
python scripts/parsec_vl/experiments/services.py verify --replica A
python scripts/parsec_vl/experiments/services.py verify --replica B
python -m openvlharness.parsec_vl.agentic.replicas health --replica A
python -m openvlharness.parsec_vl.agentic.replicas health --replica B
# start a replica (only on authorized GPUs; refuses GPUs holding another user's process)
python scripts/parsec_vl/experiments/services.py start --replica A --authorize-gpus 2,3
python scripts/parsec_vl/experiments/services.py start --replica B --authorize-gpus 0,1
python -m openvlharness.parsec_vl.agentic.launch ortools-path
# recovery, manual and once only, if OR-Tools is missing:
#   python -m pip install --target ~/.cache/parsec-vl/ortools-9.14.6206 ortools==9.14.6206
```

## B. Calibration: E0 profile, deployment diagnostics, deadlines and budgets, two-stage freeze

```bash
# 1. Full E0 on the deployment that will run the campaign (280 tool calls, 140 per replica; ≈ 9–11 min measured)
python scripts/parsec_vl/experiments/run_all_main_paper.py --mode full --campaign-profile mixed \
  --experiments E00 --run-id e00-full-$D-r1 --deployment four_gpu_replicated --execute
PROF=$OUT/e00-full-$D-r1/main/E00_system_profile/duration_estimates.json
python -m openvlharness.parsec_vl.agentic.launch validate-profile $PROF --deployment four_gpu_replicated
#    If the replica check fails (heavy-tailed grounding latency), the declared remedy is ONE re-profile (-r2);
#    keep both runs and report them. Current development profile:
#    $OUT/e00-dev-20261206-r2/main/E00_system_profile/duration_estimates.json

# 2. Deployment diagnostics (development images; ≈ 2 min each; no OOM risk: one request per service)
python -m openvlharness.parsec_vl.agentic.diagnostics contention --replica A --rounds 4
python -m openvlharness.parsec_vl.agentic.diagnostics throughput --replicas A,B --calls 24 --workers 3

# 3. Development calibration (no model calls; strata, budget anchors, deadline classes; ≈ 1–3 min)
python -m openvlharness.parsec_vl.agentic.calibration --estimates-profile $PROF --calibration-id calib-$D-r1 \
  --mode full --investigations 32
CAL=$OUT/calibration/calib-$D-r1/calibration.json

# 4. Stage-1 (protocol) freeze BEFORE confirmatory plans are generated, then verify it
python -m openvlharness.parsec_vl.agentic.freeze --freeze-id freeze-$D-v1 --estimates-profile $PROF \
  --calibration $CAL --deployment four_gpu_replicated
python -m openvlharness.parsec_vl.agentic.freeze --verify $OUT/freeze/freeze-$D-v1/EXPERIMENT_FREEZE.json
# after a defect fix: --freeze-id freeze-$D-v2 --supersedes freeze-$D-v1 --correction "<what and why>"
```

## C. E1P-F frozen agent-generated plans (principal practical experiment)

```bash
# Plan generation (planner = local Qwen; one attempt per candidate; generations stored and never repeated)
#   FULL, confirmatory test split: 36 candidates x 4 families = 144 planner calls (≈ 12–15 min)
python scripts/parsec_vl/experiments/exp01f_generate_plans.py --split test --cap-per-family 36 \
  --output-dir $OUT/_agent_plans/e01f-test-$D-r1 --estimates-profile $PROF
#   SMALL (PILOT), development split: 4 x 4 = 16 planner calls (≈ 1.5 min)
python scripts/parsec_vl/experiments/exp01f_generate_plans.py --split development --cap-per-family 4 \
  --output-dir $OUT/_agent_plans/e01f-dev-$D-r1 --estimates-profile $PROF
#   candidate manifest only (no model calls):
python scripts/parsec_vl/experiments/exp01f_generate_plans.py --split test --cap-per-family 36 \
  --output-dir $OUT/_agent_plans/e01f-test-$D-candidates --candidates-only
#   versioned re-classification after a harness correction (copies stored generations; no planner calls):
python scripts/parsec_vl/experiments/exp01f_generate_plans.py --split test --cap-per-family 36 \
  --output-dir $OUT/_agent_plans/e01f-test-$D-r2 --estimates-profile $PROF --reuse-generations $OUT/_agent_plans/e01f-test-$D-r1
PLANS=$OUT/_agent_plans/e01f-test-$D-r1

# Plan validation: inventory (every candidate with its disposition) and the hash check of the frozen files
cat $PLANS/inventory.json | python -m json.tool | head -60
python -c "from openvlharness.parsec_vl.agentic.agent_plans import load; i,f=load('$PLANS'); print(len(i),'plans verified', f['summary']['dispositions'])"

# Stage-2 freeze: pins the plan files on top of the verified stage-1 freeze
python -m openvlharness.parsec_vl.agentic.freeze --freeze-id freeze-$D-v1-plans --estimates-profile $PROF \
  --calibration $CAL --deployment four_gpu_replicated --stage1 $OUT/freeze/freeze-$D-v1/EXPERIMENT_FREEZE.json \
  --agent-plans $PLANS
python -m openvlharness.parsec_vl.agentic.freeze --verify $OUT/freeze/freeze-$D-v1-plans/EXPERIMENT_FREEZE.json

# Physical execution of the identical frozen plans (B3,B5,B6,B6R,B6D,B6DR,B7) with final answers
python scripts/parsec_vl/experiments/exp01f_frozen_agent_plans.py --mode full --agent-plans $PLANS \
  --estimates-profile $PROF --deployment four_gpu_replicated --run-id e01f-full-$D-r1 --plan-only
python scripts/parsec_vl/experiments/exp01f_frozen_agent_plans.py --mode full --agent-plans $PLANS \
  --estimates-profile $PROF --deployment four_gpu_replicated --run-id e01f-full-$D-r1 --execute
# SMALL (PILOT):
python scripts/parsec_vl/experiments/exp01f_frozen_agent_plans.py --mode minor --split development \
  --agent-plans $OUT/_agent_plans/e01f-dev-$D-r1 --estimates-profile $PROF --deployment four_gpu_replicated \
  --run-id e01f-dev-$D-r1 --execute
```

## D. Individual main-paper experiments

Each script accepts:

- `--mode {smoke,minor,full}` and `--split {test,development}`;
- `--plan-only` / `--execute`, `--run-id ID`, `--resume`;
- `--estimates-profile $PROF`;
- `--deployment four_gpu_replicated` (or `--gpus 0,1,2,3`) and `--replicas A`;
- `--methods`, `--variants`, `--max-wall-seconds N`.

SMALL = `--mode minor --split development`. FULL = `--mode full`. Below, `X` stands for
`--estimates-profile $PROF --deployment four_gpu_replicated`.

```bash
X="--estimates-profile $PROF --deployment four_gpu_replicated"
# E1 natural applicability (B1,B3,B6,B7; 20 questions x 6 datasets in FULL)
python scripts/parsec_vl/experiments/exp01_natural_vqa.py           --mode full $X --execute
python scripts/parsec_vl/experiments/exp01_natural_vqa.py           --mode minor --split development $X --execute
# E1P-L complete live plan-enabled loop (B3,B6,B6R[NOT_APPLICABLE],B7; 24 questions)
python scripts/parsec_vl/experiments/exp01p_plan_enabled_vqa.py     --mode full $X --execute
# E2 replay (96 plans; B2,B3,B5,B6,B6R,B6D,B6DR,B7) and E2L physical (32 plans; with answers)
python scripts/parsec_vl/experiments/exp02_conditional_execution.py --mode full $X --execute
python scripts/parsec_vl/experiments/exp02_conditional_execution.py --mode full $X --live-counterpart --execute
python scripts/parsec_vl/experiments/exp02_conditional_execution.py --mode minor --split development $X --live-counterpart --execute
# B6R and B6D comparisons only (subset of the E2/E2L arms)
python scripts/parsec_vl/experiments/exp02_conditional_execution.py --mode full $X --live-counterpart --methods B6,B6R,B6D,B7 --execute
# Complete deductions x reservation factorial (cells B6,B6R,B6D,B6DR) + B7, physical and replay
python scripts/parsec_vl/experiments/exp02_conditional_execution.py --mode full $X --live-counterpart --methods B6,B6R,B6D,B6DR,B7 --execute
python scripts/parsec_vl/experiments/exp03_ablation.py              --mode full $X --execute                       # replay: A0-A5,A9 + factorial cells
python scripts/parsec_vl/experiments/exp03_ablation.py              --mode full $X --live-counterpart --execute    # E3L physical
# E3 individual ablations
python scripts/parsec_vl/experiments/exp03_ablation.py              --mode full $X --variants A0,A3 --execute      # deductions/forcing
python scripts/parsec_vl/experiments/exp03_ablation.py              --mode full $X --variants A0,A9 --execute      # reservation
python scripts/parsec_vl/experiments/exp03_ablation.py              --mode full $X --variants A0,A4 --execute      # capacity-conditioned
# E4 budget sensitivity (5 replay levels + infeasible control; physical TIGHT/MODERATE)
python scripts/parsec_vl/experiments/exp04_budget_tradeoff.py       --mode full $X --execute
python scripts/parsec_vl/experiments/exp04_budget_tradeoff.py       --mode full $X --live-counterpart --execute
# E5 retained evidence, E5b exact references and certificates
python scripts/parsec_vl/experiments/exp05_theory_validation.py     --mode full --execute
python scripts/parsec_vl/experiments/exp05b_agent_grounded_reference.py --mode full $X --execute
# E6 applicability and mechanism analysis of a run's records
python scripts/parsec_vl/experiments/exp06_behavior_analysis.py     --mode full --input-run $OUT/<main run> --execute
# E8 replay (48 contention plans) and E8L physical (12 S-CONT plans; A4 activation recorded per plan)
python scripts/parsec_vl/experiments/exp08_resource_contention.py   --mode full $X --execute
python scripts/parsec_vl/experiments/exp08_resource_contention.py   --mode full $X --live-counterpart --execute
# E2F replay fidelity (prospective + retrospective replay of a run's E2L/E4L physical records)
python scripts/parsec_vl/experiments/exp02f_replay_fidelity.py      --mode full $X --input-run $OUT/<run with E02L> --execute
```

## E. Individual supplementary experiments

```bash
python scripts/parsec_vl/experiments/exp04b_deadline_sensitivity.py   --mode full $X --execute     # E4b
python scripts/parsec_vl/experiments/exp07_agent_scaling.py           --mode full $X --execute
python scripts/parsec_vl/experiments/exp10_extended_benchmarks.py     --mode full $X --execute
python scripts/parsec_vl/experiments/exp11_robustness.py              --mode full $X --execute     # E11 latency uncertainty/failures
python scripts/parsec_vl/experiments/exp13_multiseed.py               --mode full $X --execute     # E13 replay seeds
python scripts/parsec_vl/experiments/exp13l_physical_repetitions.py   --mode full $X --execute     # E13L: 12 plans x 3 physical repetitions
python scripts/parsec_vl/experiments/exp09_backbone_generalization.py --mode full --plan-only      # second backbone not served -> blocked
# optional, behind authorization:
python scripts/parsec_vl/experiments/exp10b_search_benchmarks.py      --mode minor --include-optional --allow-external-search --plan-only
python scripts/parsec_vl/experiments/exp12_external_comparators.py    --mode minor --include-optional --plan-only
```

## F. The four master commands

Without `--execute` a wrapper only previews. With `--execute` it asks you to type the run id (or
pass `--yes`), then runs these steps:

1. environment, GPUs and services;
2. E0 profile (given, newest comparable, or a new E0 stage);
3. calibration and the stage-1 freeze;
4. main wrappers with E01F selected: E1P-F plan generation and the stage-2 freeze;
5. the campaign in priority order;
6. reports and the strict audit.

```bash
scripts/parsec_vl/experiments/launchers/run_main_small.sh                       # preview (SMALL PILOT, development split)
scripts/parsec_vl/experiments/launchers/run_main_small.sh --execute             # SMALL PILOT main paper
scripts/parsec_vl/experiments/launchers/run_main_full.sh                        # preview FULL_PLANNED
scripts/parsec_vl/experiments/launchers/run_main_full.sh --execute --profile $PROF   # FULL_PLANNED main paper (confirmatory)
scripts/parsec_vl/experiments/launchers/run_supplementary_small.sh --execute    # SMALL PILOT supplementary (reuses newest main-small)
scripts/parsec_vl/experiments/launchers/run_supplementary_full.sh --execute --main-run main-full-<stamp>
# common options: --run-id --resume --gpus 0,1,2,3|2,3 --replicas A --profile $PROF --freeze <json>
#   --agent-plans <frozen manifest dir> (main: reuse a frozen E1P-F manifest instead of generating one)
#   --priority P0 --experiments E01F,E02L --skip-experiments E08L --max-wall-seconds N --max-workers N
#   --include-optional --allow-external-search (supplementary)  --main-run (supplementary)  --full-dataset (full)
```

The main FULL priority order (`campaign_profiles.yaml` practical) is:

1. E01F;
2. E02L;
3. E03L;
4. E04L;
5. E05b;
6. E01;
7. E08L;
8. E02, E03, E04, E05, E08 (CPU, concurrent);
9. E02F, E06 (after the physical experiments);
10. E01P.

Supplementary workload options (2026-12-07):

```bash
# ESSENTIAL supplementary (ablations, deadlines, capacity, robustness/tool failures, E13L, E13, E06, E05):
scripts/parsec_vl/experiments/launchers/run_supplementary_full.sh --essential                                  # preview
scripts/parsec_vl/experiments/launchers/run_supplementary_full.sh --essential --execute --main-run main-full-<stamp>
# COMPLETE supplementary (adds E10 broader benchmarks, E09 available-backbone arm, optional experiments):
scripts/parsec_vl/experiments/launchers/run_supplementary_full.sh --execute --main-run main-full-<stamp>
# broader benchmarks or the single-backbone E9 arm on their own (separately selectable):
scripts/parsec_vl/experiments/launchers/run_supplementary_full.sh --execute --main-run main-full-<stamp> --experiments E10
scripts/parsec_vl/experiments/launchers/run_supplementary_full.sh --execute --main-run main-full-<stamp> --experiments E09
```

`--essential` selects `campaign_profiles.yaml` profile `supplementary_essential`; `--essential`
and `--experiments` are exclusive. The run ends with the strict audit. A failed audit gives exit
code 1 and the disposition AUDIT_FAILED in `CAMPAIGN_PROGRESS.md`, `run_summary.json` and at the
top of the results files.

## G. Resume

```bash
scripts/parsec_vl/experiments/launchers/run_main_full.sh --execute --resume --run-id main-full-<stamp>
python scripts/parsec_vl/experiments/run_all_main_paper.py --mode full --run-id main-full-<stamp> --resume --execute \
  --estimates-profile $PROF --agent-plans $PLANS --deployment four_gpu_replicated --concurrent-offline
# interrupted plan generation: rerun the same exp01f_generate_plans.py command (stored generations are reused)
```

How resume behaves:

- Completed rollouts are kept, and blocked or NOT_EXECUTED rollouts are retried.
- A frozen plan manifest is reused, never regenerated.
- Resume is refused if the configuration fingerprint, the sample manifest, the freeze or a frozen
  plan file changed.

## H. Statistical analysis, reports and audits (no model calls)

```bash
python scripts/parsec_vl/experiments/aggregate_results.py --run-dir $OUT/<run>   # statistics/PRIMARY_ENDPOINTS.{json,md}
python scripts/parsec_vl/experiments/generate_reports.py  --run-dir $OUT/<run>
python scripts/parsec_vl/experiments/generate_tables.py   --run-dir $OUT/<run>
python scripts/parsec_vl/experiments/generate_figures.py  --run-dir $OUT/<run>
python scripts/parsec_vl/experiments/audit_results.py     --run-dir $OUT/<run> --strict
cat $OUT/<run>/statistics/PRIMARY_ENDPOINTS.md $OUT/<run>/PAPER_RESULTS_INDEX.md
```

```bash
# Strict audit of a finished run: exit 1 on any failed check; prints and records the campaign disposition
python scripts/parsec_vl/experiments/audit_results.py --run-dir $OUT/<run> --strict; echo "exit $?"
grep -m1 disposition $OUT/<run>/CAMPAIGN_PROGRESS.md
```

## I. Full-dataset commands (FULL_DATASET; not the FULL_PLANNED sample)

```bash
python -m openvlharness.parsec_vl.agentic.launch full-dataset-counts \
  --datasets CountQA,FREAK_MCQ,VStarBench,RealWorldQA,SparBench_tiny,MMSIBench_wo_circular --methods B1,B2,B3,B6,B7
scripts/parsec_vl/experiments/launchers/run_main_full.sh --full-dataset                 # counts + preview
scripts/parsec_vl/experiments/launchers/run_main_full.sh --full-dataset --execute       # asks to type FULL_DATASET; ≈ 4.8–12 days
```

There are 5,478 prepared questions (CountQA 1,528; FREAK_MCQ 994; VStarBench 191; RealWorldQA 765;
SparBench_tiny 1,000; MMSIBench_wo_circular 1,000). With five methods that is 27,390 live rollouts.

## J. Monitoring progress from a second terminal

```bash
python -m openvlharness.parsec_vl.agentic.monitor <run-id>               # live view; Ctrl-C quits
python -m openvlharness.parsec_vl.agentic.monitor --latest --once        # print once
cat $OUT/<run>/CAMPAIGN_PROGRESS.md                                     # plain text
tmux new -s campaign 'scripts/parsec_vl/experiments/launchers/run_main_full.sh --execute --yes 2>&1 | tee campaign.log'
```

The view shows:

- the stages (E1P-F plan generation with its eligible count);
- per-experiment completed, remaining, failed and reused rollouts;
- answers generated and answer errors;
- replica utilization and a rolling-window ETA.

`PARSEC_PROGRESS=off` disables the view, although the progress files are still written.
`PARSEC_PROGRESS=log` prints one line per minute.

## K. Estimated run times

### Updated 2026-12-07: rates measured in the SMALL PILOT `main-small-20261207-010840`

This subsection supersedes the older figures below wherever they disagree. The pilot ran for
1 h 48 min on two replicas (`campaign_progress.json`).

| Item | Measured (two replicas) | Rate used for FULL |
|---|---|---|
| Natural agent rollout (E01 48 in 37 m 06 s; E01P 36 in 27 m 20 s) | 46 s wall per rollout | 40 – 55 s per rollout |
| Fixed-plan physical rollout with answer, executed (E02L 84 in 8 m 33 s; E03L 84 executed in 8 m 45 s; E04L 52 executed in 7 m 50 s; E08L 40 in 4 m 04 s; E01F 35 in 1 m 52 s) | 6.6 – 18.7 per minute | 7 – 10 per minute |
| E02F fidelity | 136 pairs in 4 m 33 s (2.0 s per pair) | 2 s per pair |
| Replay / E05b / E05 / E06 | seconds per experiment (CPU, concurrent) | < 5 min in total |

**Natural rollouts are slower than earlier assumed** (46 s against 30 s), so the main FULL
estimate rises.

**Reuse lowers the executed physical count.** With the corrected, outcome-independent reuse:
- E03L reuses B6, B6R, B6D, B6DR and A0 = B7 from E02L, so about 192 of its 352 rollouts execute;
- E04L reuses its TIGHT/MODERATE operating point from E02L, so about 80 of its 240 new rollouts
  execute.

**Previews of 2026-12-07** (plan-only, current code, nothing executed, no plans generated):

| Campaign | New (reused) in preview | Executed estimate | Estimated wall time |
|---|---|---|---|
| **Main FULL** (`run_main_full.sh`) | 5,099 (1,260) + E01F ≤ 672 | physical ≈ 870 (≤ 1,230): E01F ≈ 315 projected, E02L 224, E03L ≈ 192, E04L ≈ 80, E08L 60; natural 552 (E01 480, E01P 72); CPU ≈ 3,670 | **8 – 12 h** (planning 16 min + plan generation 8–12 min + physical 1 h 30 min – 2 h 55 min + natural 6 h 10 min – 8 h 25 min + E02F ≈ 10 min + E05b/E06/reports 10–20 min) |
| **Essential supplementary FULL** (`run_supplementary_full.sh --essential`) | 6,010 (E13L 144 physical; 5,866 CPU) | 144 physical | **40 min – 1 h 10 min** (planning ≈ 16 min + E13L 15–21 min + CPU ≤ 10 min + reports) |
| **Complete supplementary FULL** (`run_supplementary_full.sh`) | 6,736 (+ 360 E09 blocked) | 144 physical + 726 natural (E09 180, E10 546) | **8 h 45 min – 12 h 15 min** (essential + natural 8 h 05 min – 11 h 05 min) |
| Main SMALL (measured) | 1,258 configurations | 858 executed, 348 reused, 52 blocked | **1 h 48 min** measured |

E10 and E09 can each be run separately (Section F) if the complete supplementary time is not
needed.


These are **planning estimates, not measurements of a campaign.** They combine:

- the plan-only previews of the four wrappers (2026-12-07, current code);
- rates measured in the development pilot (PILOT, `docs/ICAPS2027_AGENTIC_DEV_PILOT_REPORT.md`
  §14) on this deployment: Qwen3-VL-8B on L40S, two replicas.

Once a campaign is running, the live ETA in the progress view (Section J) replaces them.

### Measured rates

| Item | Rate used (optimistic – conservative) | Evidence (PILOT) |
|---|---|---|
| Fixed-plan physical rollout with answer generation (E01F, E02L, E03L, E04L, E08L, E13L) | 13 – 10 rollouts/min wall, both replicas | E02L 84 in 8m38s (12.4/min); E08L 40 in 3m43s / 4m10s (12.4 / 11.8/min); E01F 35 in 2m29s / 1m59s (14.3 / 19.1/min); 8.3–8.9 s per rollout per replica |
| Natural agent rollout (E01, E01P, E09, E10) | 30 – 60 s per rollout per replica; 2.0× – 1.6× from two replicas | earlier natural studio and smoke runs (median 26 s, mean 46 s). **Not re-measured in this pilot.** |
| E1P-F plan generation | 3.2 – 5 s per candidate, sequential | 16 candidates: median 3.22 s, max 4.97 s |
| Planning before execution (population description, plan, manifests) | SMALL 12 min, FULL 16 min | wall time of the four plan-only previews, run concurrently |
| E0 full profile (280 calls) | 9 – 15 min | e00-dev r2: 8m45s (r1 similar) |
| E02F fidelity | 3.2 s per physical/replay pair | 84 pairs in 269 s |
| Replay | ≈ 0.011 s per rollout, concurrent on the CPU | 96–340 per experiment in 2–6 s |
| E05b exact reference | 0.03 s typical; 30 s solver limit as the bound | 12 plans in < 1 s, all OPTIMAL |
| Calibration, freezes, reports, audit | 3 – 10 min per campaign | pilot runs |

**Throughput measurement.** One replica against two, on one batch of 24 calls: 36.6 vs 75.1
calls/min (2.05×). This is a single batch, so the conservative figures assume 1.6×.

### Planned configurations (new; reused identical configurations in parentheses)

| Campaign | Fixed-plan physical | Natural live | Replay / reference / analysis | Total new |
|---|---:|---:|---:|---:|
| Main SMALL (`run_main_small.sh`, development split) | 356 + E01F ≤ 84 | 84 | 591 | 1,031 + E01F ≤ 84 (140 reused) |
| Main FULL (`run_main_full.sh`, test split) | 876 + E01F ≤ 672 (pilot rate projects ≈ 308) | 552 | 3,671 | 5,099 + E01F ≤ 672 (1,260 reused) |
| Supplementary SMALL (`run_supplementary_small.sh`) | 48 (E13L) | 96 (E09 36, E10 60) | 1,486 | 1,630 |
| Supplementary FULL (`run_supplementary_full.sh`) | 144 (E13L) | 726 (E09 180, E10 546) | 5,866 | 6,736 |

- **E01F in previews.** E01F shows MISSING_DEPENDENCY in a preview because its plans are generated
  only during an executing run (Section C).
- **Blocked configurations** (not counted):
  - NOT_APPLICABLE arms: E08L dedicated A4, E01P B6R, some E03 and E11 arms;
  - E09's second backbone: 72 configurations in SMALL and 360 in FULL, blocked until a model is
    authorized.

### Per experiment, physical and natural (wall time on two replicas, including answer generation)

| Experiment | Main SMALL n / time | Main FULL n / time |
|---|---|---|
| E1P-F plan generation (+ stage-2 freeze) | 16 candidates / ≈ 1 min | 144 candidates / 8 – 12 min |
| E01F frozen agent plans | ≤ 84 / 7 – 9 min | ≤ 672 / 52 – 67 min (≈ 308 projected / 24 – 31 min) |
| E02L controlled physical | 84 / 7 – 9 min | 224 / 17 – 23 min |
| E03L factorial and ablations, physical | 132 / 10 – 13 min | 352 / 27 – 35 min |
| E04L budget, physical | 100 (+20) / 8 – 10 min | 240 (+80) / 18 – 24 min |
| E08L contention, physical | 40 / 3 – 4 min | 60 / 5 – 6 min |
| E01 natural | 48 / 12 – 30 min | 480 / 2 h – 5 h |
| E01P (E1P-L) natural | 36 / 9 – 23 min | 72 / 18 – 45 min |
| E02F fidelity (E02L + E04L pairs) | ≈ 200 pairs / ≈ 11 min | ≈ 544 pairs / ≈ 29 min |
| E02, E03, E04, E05b, E08, E05, E06 (CPU, concurrent) | 591 / < 5 min | 3,671 / 5 – 50 min (E05b solver bound) |

| Experiment | Supplementary SMALL n / time | Supplementary FULL n / time |
|---|---|---|
| E13L repeated physical timing | 48 / 4 – 5 min | 144 / 11 – 15 min |
| E09 backbone (available arm only) | 36 / 9 – 23 min | 180 / 45 min – 1 h 55 min |
| E10 broader benchmarks | 60 / 15 – 38 min | 546 / 2 h 15 min – 5 h 40 min |
| E03, E04b, E07, E08, E11, E13, E05, E06 (replay) | 1,486 / < 5 min | 5,866 / 2 – 10 min |

### Campaign totals (wall time, two replicas)

| Campaign | Estimated wall time | Composition |
|---|---|---|
| E0 profile (only when no comparable profile is given) | 9 – 15 min | 280 calls |
| **Main SMALL** | **1 h 20 min – 2 h 30 min** | planning 12 min + plans 1 min + physical ≤ 440 (34–44 min) + natural 84 (21–53 min) + E02F 11 min + reports, plus E0 if new |
| **Main FULL** | **5 h – 10 h** | planning 16 min + plans 8–12 min + physical 1,184 (projected) to 1,548 (91–155 min) + natural 552 (2 h 20 min – 5 h 45 min) + E02F 29 min + reports 5–10 min + E0 9–15 min if new |
| **Supplementary SMALL** | **45 min – 1 h 30 min** | planning ≈ 13 min + E13L 4–5 min + natural 96 (24–60 min) + replay |
| **Supplementary FULL** | **3 h 30 min – 8 h 30 min** | planning ≈ 16 min + E13L 11–15 min + natural 726 (3 h – 7 h 35 min) + replay |

**Where the uncertainty lies.**

- **Natural rollouts dominate the uncertainty.** Their per-rollout time was not re-measured in
  this pilot.
- **Fixed-plan physical time is measured.** It depends mainly on how many E1P-F plans are
  eligible.
- **The offline thread** (replay, E05b) runs alongside the physical chain, so it adds to the wall
  time only if it outlasts the chain.

## L. Reanalysis of a completed campaign (no model inference, no physical execution)

```bash
# Versioned reanalysis of the SMALL PILOT under the corrected analysis code (CPU; ≈ 15–25 min, mostly
# rebuilding the declared populations). Writes $OUT/main-small-20261207-010840-reanalysis-v1/; the original
# run is fingerprinted (sha256 of every file) before and after, and is never modified.
python -m openvlharness.parsec_vl.agentic.reanalysis --parent main-small-20261207-010840 --version v1
# audit the corrected small results (strict; exit 1 on any failed check)
python scripts/parsec_vl/experiments/audit_results.py --run-dir $OUT/main-small-20261207-010840-reanalysis-v1 --strict
# what changed and why
cat $OUT/main-small-20261207-010840-reanalysis-v1/REANALYSIS.md
ls  $OUT/main-small-20261207-010840-reanalysis-v1/reanalysis/     # provenance, diff_vs_original, accounting, fidelity, ...
# regenerate reports of the reanalysis (stored records only)
python scripts/parsec_vl/experiments/generate_reports.py --run-dir $OUT/main-small-20261207-010840-reanalysis-v1
```

Each reanalysis version is a new directory. An existing version is refused, so use `--version v2`
for a later one.

