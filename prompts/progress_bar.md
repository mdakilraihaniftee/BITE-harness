# PARSEC-VL — Real-Time Experiment Progress and ETA Tracking

Implement a clean, real-time terminal progress monitoring system for all PARSEC-VL experiments, including individual experiments and the four master runners (main small, main full, supplementary small, supplementary full).

Use `rich` or `tqdm`, preferably Rich for its multi-progress-bar support.

## 1. Overall campaign progress

Display:

- Overall completion percentage and progress bar.
- Experiments completed, running, pending, failed and skipped.
- Total completed and remaining rollouts.
- Elapsed time.
- Estimated remaining time (ETA).
- Estimated completion date and time.

## 2. Individual experiment progress

For each experiment, display:

- Experiment ID and name.
- Individual progress bar and completion percentage.
- Completed versus total examples and rollouts.
- Currently running dataset, method and ablation.
- Successful, failed, timed-out and reused results.
- Average execution time per rollout.
- Elapsed time and estimated remaining time.

## 3. Multi-GPU monitoring

Display:

- GPU assignments and active execution replicas.
- GPU utilization and memory consumption.
- Currently executing jobs per replica.
- Throughput per replica.
- Idle, busy or unavailable status.

## 4. Example terminal layout

```text
PARSEC-VL | MAIN PAPER — FULL CAMPAIGN

Overall   [████████░░░░░░░░░░░░] 40%
Elapsed: 4h 20m | Remaining: ~6h 30m
Completed: 904/2262 | Failed: 3 | Reused: 120

E00 Profiling       [████████████████████] 100% DONE
E01 Natural VQA     [████████████░░░░░░░░]  60% ETA 2h 15m
E02 Conditional     [████████░░░░░░░░░░░░]  40% ETA 35m
E03 Ablations       [░░░░░░░░░░░░░░░░░░░░]   0% PENDING
E04 Budget          [░░░░░░░░░░░░░░░░░░░░]   0% PENDING
E05 Theory          [████████████████████] 100% DONE

GPU 0 | Model Replica B  | BUSY | 91%
GPU 1 | Tools Replica B  | BUSY | 78%
GPU 2 | Model Replica A  | BUSY | 94%
GPU 3 | Tools Replica A  | BUSY | 82%
```

## 5. Implementation requirements

- Calculate ETA dynamically from actual measured throughput, preferably using a rolling average.
- Account for parallel GPU execution, different experiment durations and reused results.
- Display `Calculating...` when insufficient timing evidence exists.
- Restore accurate progress when resuming interrupted experiments.
- Save progress periodically to `campaign_progress.json` and `CAMPAIGN_PROGRESS.md`.
- Support terminal, tmux and redirected log execution without excessive output.
- Ensure monitoring introduces negligible execution overhead.
- Preserve existing experiment logic, configurations, results and checkpoints.

Integrate this monitoring automatically into every individual experiment and all four master runners. No additional flag should be necessary to enable terminal progress.

Verify using one or two smoke examples, including concurrent execution and resume behavior. Do not launch the full experimental campaign.

Finally, provide the exact commands for launching experiments and monitoring their progress from a separate terminal.