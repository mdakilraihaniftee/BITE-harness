# Phase 3 defect and protocol-deviation records (C-11, C-12, PD-1)

These records extend C-1 … C-10 (PHASE2_CORRECTNESS_REPAIRS.md). They were found **during the final run r2**, after
the source identity had been frozen. The frozen sources are therefore not changed in Phase 3. The repair is Phase 4
task P0-1b (PHASE4_HANDOFF.md).

## C-11: non-cooperative time limit in the exact group reference (termination defect, not a soundness defect)

| field | content |
|---|---|
| location | `capacity_joint_reference.search` → `solve` → `batches`; called by `capacity_joint_master.group_values` for X10 |
| defect | `search` checks its budget (`tick`) once per search node. `batches` enumerates **every subset** of the eligible operations inside one node (`combinations(items, k)` for all `k`) before the node returns. With `n` eligible operations, one node costs `2^n` capacity checks, and the budget is never consulted during them |
| observed | on 8 larger historical models (`pub-larger-006, -017, -019, -028, -041, -052, -053, -057`), one X10 group call ran for more than 30 minutes although `METHOD["group_reference_seconds"] = 10`. A profile of `pub-larger-006` shows 4.5 million subset checks in one `batches` call after 90 s |
| effect on values | **none on soundness.** A call that finishes returns the exact restricted optimum. A call that hits the budget between nodes returns a non-OPTIMAL status and the group is skipped (`limits += 1`), which only weakens X10. Every reported X10 is still a valid lower bound |
| effect on termination | the stage runner (`capacity_runner.stage`) has no per-task timeout, so one such task blocks its stage. In r2 the historical stage stopped advancing at 38/57 checkpoints for 31 minutes |
| effect on reproducibility | whether a group call finishes within 10 s depends on machine speed, so X10 can differ between machines on rows where the call is near the budget. This was already listed under P1-2 ("timing-limited rows excepted") and now has a known cause |
| affected populations | historical only. All earlier r2 stages had finished: witness, lambda, gaps, flexible, tiny, development, interaction, broad, the repairs and corruption. Their X10 calls completed (small `n`) |
| repair (Phase 4, P0-1b) | check the budget inside `batches` (for example every 1,024 subsets) and abort the node with a LIMIT status. Add a regression with `n ≥ 25` eligible operations that must return within twice the budget |
| why not repaired now | the repair changes `capacity_joint_reference.py`, which is part of the frozen source identity. Every completed stage would then fail its identity check, and r2 would have to be discarded |

## C-12: reporting type error in the PSPLIB stage job (reporting defect, no bound affected)

| field | content |
|---|---|
| location | `capacity_phase3_study.psplib_job`, the final comparison `out["phase3_lower"] > prior["phase2_lower"]` |
| defect | the retained Phase 2 lower bound is read from JSON, where a fractional value is a string (`"902/17"`). Comparing it with a Fraction raises `TypeError` *after* every bound of the task has been computed. The runner then records the whole task (both overlays) as one ERROR row |
| observed | j3013_6 and j3029_8, the two instances whose Phase 2 lower bound is fractional. Four overlay rows were lost from the stage |
| effect on values | none on the computed bounds; the rows were only not written. The other 92 rows compare integers and are correct |
| supplementary recomputation | `scripts/capacity3_psplib_supplement.py` re-runs the unchanged job for the two tasks, with the Phase 2 prior values parsed as exact rationals. Result: Phase 3 lower = W3 root = Phase 2 lower on all four rows (902/17 and 1145/17); no improvement, no violation. Written to `audits/psplib_supplement.json`; the stage keeps its two ERROR rows |
| audit | the PSPLIB stage-error check passes only if every ERROR row matches the C-12 signature and the supplement covers both overlays without a violation |
| repair (Phase 4, with P0-1b) | parse the prior with `Fraction(...)` before comparing; regression with a fractional retained value |

## Audit-tooling correction (not a research-code defect)

The first audit of r2 failed the check "every CERTIFIED_RATIONAL_BRACKET has 0 < upper − lower = width" on all 9
brackets. The check compared quantities on different scales:

- `X5_upper` and `X5_bracket_width` are on the direct-relaxation scale, without the mandatory base charge;
- `X5 = max(direct lower, X4 − base) + base`.

The check now tests `width > 0` and `X5 ≥ upper − width`, which holds on all 9 brackets. The base-charge offsets range
from 0 to 41.5. EXPECTED_EXACTNESS_STATUS.md notes the scale.

## PD-1: external per-task wall budget for the supporting stages of r2

| field | content |
|---|---|
| deviation | the pending tasks of `historical`, `symbolic`, `scaling` and `psplib` were executed by `scripts/capacity3_task_budget.py` instead of the ordinary stage runner. Each task runs in its own process with an external wall budget of **1,800 s** (180 × `group_reference_seconds`) |
| what is identical | the stage identity (verified equal to the runner's fingerprint before use), the task list, the job function, the frozen sources, the checkpoint format. A task that finishes within the budget produces the same row the runner would write |
| what differs | a task that exceeds the budget is terminated and recorded as `status = LIMIT_EXTERNAL_TASK_BUDGET`, with no bound values and `improves_lower = violation = closes_interval = False`. It is counted as **not evaluated**, never as "no gain" |
| assembly | the unchanged command `phase3 full --out <r2>` then resumed: completed stages were skipped after their identity check, and the supporting stages were assembled from the checkpoints. The `wall_seconds` of those stages therefore measure assembly only; per-task seconds are in the checkpoints and in `logs/task_budget_<stage>.json` |
| r2 process history | the original `full` process was stopped by hand at 16:30 (local time) after 31 minutes without a new historical checkpoint. Its six workers were all inside X10 group calls. No checkpoint was written or removed by hand |
| outcome | historical: 51 of 57 tasks finished within the budget (13 of the 19 re-run tasks, the slowest in 147 s); 6 were limited (pub-larger-006, -017, -019, -028, -041, -052; 3–4 worlds, 28–30 operations), all of them the tasks that had already run more than 30 minutes in the original r2 pool. symbolic: 25/25 finished. scaling and PSPLIB: see `logs/task_budget_scaling.json` and `logs/task_budget_psplib.json` (scaling: 17 of 18 finished, 1 limited (scale3-deep-64-32-2-2, 64 worlds); PSPLIB: 48 of 48 finished, none limited (two tasks raised the C-12 reporting error)). |
| consequence for claims | "no material historical gain" is reported over the **evaluated** historical models only, with the limited models listed. The audit counts LIMIT rows separately from ERROR rows |
