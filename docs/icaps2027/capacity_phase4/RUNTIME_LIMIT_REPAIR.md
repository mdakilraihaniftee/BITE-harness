# Runtime-limit and numeric repairs (C-11, C-12, Sections 31–43)

## C-11: cooperative limits

**Phase 3 defect.**
- `capacity_joint_reference.search` enumerated subsets inside one search node without checking the clock.
- The master DFS and the group bound had no budget at all.
- Six historical records (pub-larger-006/017/019/028/041/052) and one scaling layout (scale3-deep-64-32-2-2) were therefore stopped by the *external* per-task process budget (PD-1, `LIMIT_EXTERNAL_TASK_BUDGET`), and their valid partial results were lost.

**Repair.**

| Component | Change |
|---|---|
| `capacity_budget.Budget` (new) | Monotonic-clock time and work counters. `child()` budgets charge their parent. Raises `TimeLimit` / `WorkLimit`. Statuses: EXACT, VALID_LOWER_BOUND, CERTIFIED_BRACKET, FEASIBLE_INCUMBENT, TIME_LIMIT, WORK_LIMIT, PARTIAL_COMPONENTS, UNSUPPORTED, ERROR |
| `capacity_joint_reference.search` | Charges `bud` inside the batch-combination loop and the frontier merge. `tick` raises WorkLimit at `max_states`. A limit returns `{"status": "LIMIT", "disposition": ...}` and never an optimum |
| `capacity_joint_master.solve` | Charges every DFS node. On a limit it returns `MASTER_NODE_LIMIT` with the root bound, which is valid |
| `capacity_joint_master.cut_loop` | Passes the remaining budget (`budget` / `hard_seconds`) to each master solve. On a limit it keeps the last attained iterate, which is a valid bound ≥ the root |
| `group_values` / `group_bound` / `packing_lp` | A child budget per group. Completed groups are kept, because each L_C is individually valid. Returns `group_log`, `completed_groups` |
| `capacity_runner` | Process-level task budget (fork + terminate). A limit becomes an explicit `LIMIT_PROCESS_TASK_BUDGET` row, never a silent omission |
| Phase 4 method | `group_total_seconds = 120`, `cut_hard_seconds = 900`; task allowance 3,000 s for the historical and scaling stages |

**Regression** (`budget_regression`, 7/7):
- work limit inside batch enumeration (5,001 work units, 1 state);
- wall clock 0.5 s (overshoot 0.001 s);
- parent budget propagates;
- child charges parent;
- group-bound total budget (REFERENCE_LIMIT at 1.0 s);
- packing basis enumeration;
- master node budget (root 3 kept; the full optimum 7/2 is not claimed).

**Outcome.**
- All 57 historical open-interval records evaluate, with 0 process limits. The longest record took 138 s.
- The six previously limited records give X11 equal to the archived lower bound; there is no gain.

## C-12: exact rational parsing

**Phase 3 defect.** Two PSPLIB overlay tasks (j3013_6, j3029_8) compared a `Fraction` with a string. The result was `TypeError: '>' not supported between instances of 'Fraction' and 'str'`. Phase 3 kept these as ERROR rows plus a supplementary recomputation.

**Repair.** `capacity_numeric.exact` / `exact_or_none` / `gt`:
- rational strings, integers, `Fraction`, finite decimals and `inf` are parsed exactly;
- `None`, status strings, binary floats (0.1), booleans, NaN and garbage are rejected.

`psplib_job` parses `upper`, `opt` and `phase2_lower` through `exact_or_none`.

**Regression** (`numeric_regression`, 19/19): it includes both former error tasks, compared correctly.

**Outcome.** PSPLIB has 96/96 rows and 0 errors (Phase 3: 94 rows, 2 errors).

## The 1,176 s scaling cut loop (explained)

Phase 3 recorded `cut_loop_seconds = 1175.9` on `scale3-blocks-64-128-4-2` (64 worlds, 128 identities, 4 pools, 2 coordinates) under a 60 s loop limit. Phase 4 reproduces it: 1173.6 s in the stage, 1127.0 s in the profile.

`scripts/capacity4_cutloop_profile.py` replays the frozen scaling-job call exactly (max_iter 5, seconds 60, node limit 200,000, level-E `engine_cuts` oracle) and times each call (`R4/audits/cutloop_profile.json`):

| Call | Seconds | Result |
|---|---|---|
| master solve 1 | 2.19 | MASTER_OPTIMUM 20253/254 |
| oracle (engine_cuts, level E) 1 | 6.40 | 1 new conflict |
| master solve 2 | 5.48 | MASTER_OPTIMUM 20253/254 |
| oracle 2 | **1112.96** | no new cut → NO_VIOLATED_CUT |

**Cause.**
- `cut_loop` checks `seconds` only after a master solve and before the next oracle call.
- The oracle is an external call that is **not interruptible**.
- The second oracle call found no violated cut. It spent its time in the parametric threshold search of the level-E engine on a 25,203-fact model.
- The master was never the bottleneck (7.7 s in total).

**What the C-11 repair does and does not cover.**
- The cooperative budget bounds master solves, reference search and group bounds.
- It does **not** interrupt an oracle call, and the frozen scaling job does not pass `hard_seconds` at all.
- The loop's result is still valid (NO_VIOLATED_CUT, value 20253/254). Only its runtime is unbounded.

This is a remaining limitation (handoff H-11). No hard real-time budget guarantee is claimed.

## Scaling stage outcome

The final scaling numbers (layouts completed, process limits, certificates verified) are in `R4/FINAL_NUMBERS_FREEZE.json: scaling_summary` and `scaling_cut_loop_r2_vs_p4`. They are summarized in the main report, section P.
