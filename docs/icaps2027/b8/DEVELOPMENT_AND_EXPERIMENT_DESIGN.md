# B8 development evidence and proposed confirmation design

## Population and protocol

The CPU study froze 96 development investigations using the existing refined controlled generator, 24 each for grounding/counting, inspection/OCR, spatial/depth, and multi-image reasoning. It used the available PI `e00-dev-20261206-r2` profile with all five tool medians and size-aware estimates where available. Reference times use the same logical tool capacities, four workers, and a per-worker cap of two. The nominal duration vector is deterministic and shared across methods.

At the largest mandatory-world charge for each plan, the TIMED reference found 43 distinct optimal/waiting anchors and 53 coincident anchors. The binding deadline is halfway between the optimal and waiting anchors, floored to milliseconds. Coincident cases use a 50 ms development-only deadline margin. The 43 distinct-anchor cases also receive a slack control at the waiting anchor plus 50 ms. Each of eight methods ran in every declared world at each applicable point, yielding 1,112 plan/method/point records and 2,256 world records. Pure modeled compliance excludes measured Python overhead. The data also retain overhead-inclusive execution results.

## Results

| Method | Joint-anchor robust success | Slack robust success | Mean slack unnecessary credits | Mean joint-anchor scheduler time per world |
| --- | ---: | ---: | ---: | ---: |
| B3 | 45/96 | 43/43 | 0.000 | 0.22 ms |
| B6R | 64/96 | 43/43 | 0.849 | 0.29 ms |
| Historical B7 policy | 68/96 | 43/43 | 0.849 | 15.30 ms |
| B6R-T | 96/96 | 43/43 | 0.000 | 15.86 ms |
| B8 | 96/96 | 43/43 | 0.000 | 20.36 ms |
| B8-LevelB | 96/96 | 43/43 | 0.000 | 17.60 ms |
| B8-NoTimer | 96/96 | 43/43 | 0.000 | 17.17 ms |
| B8-NoWait | 96/96 | 43/43 | 0.132 | 32.20 ms |

Across the 64 jointly successful B8/B6R plans, B8 spent 0.317 fewer expected credits per plan. Across the 68 jointly successful B8/B7 plans, the difference was 0.298. B8 and B6R-T had identical launch timelines on the 96 joint-anchor plans. B8 and B8-LevelB also matched. The timer ablation changed timelines on 31 plans and increased spending on three plans, for a mean difference of 0.022 credits. All methods stayed within the hard budget and recorded zero dispatch refusals in this study. These data support a timed scheduling effect and leave the incremental structural contribution unresolved.

The 193-line B7 comparison receipt contains one unchanged policy-fingerprint field record and 192 world records. Both worktrees produced byte-identical dispositions, costs, launch timelines, and decision codes. Python runtime measurements were outside the equality comparison. The receipt SHA-256 is `c380f723456c3f7a625a5488409cb70ff34a9746ce66aef8521ab814eef02efa`.

The available historical PI small campaign contained 84 non-reused E02L physical rows. Its 66 evidence completions used a median 42.2% of their recorded deadlines. That is a diagnostic from a different campaign than the operator-reported TIGRIS result.

## Duration calibration

The PI warm sequential E0 analysis grouped calls by dataset and recorded input identity before splitting. The evaluation used 206 training calls and 64 held-out calls, with a minimum of eight training samples per cell. The contextual p10–p90 interval achieved 82.8% held-out coverage and a mean width of 0.864 s. The matched tool-only lognormal comparator reached 78.1% and 1.186 s. Contextual median absolute percentage error was 5.53% versus 8.35%. Mean absolute errors were 1.365 s and 1.533 s, respectively, with negative mean signed errors of 1.162 s and 1.304 s in magnitude. The negative bias and long error tail matter when plans contain several calls. This E0 comparison uses different data and intervals from the original reported 16% coverage result.

This calibration only establishes single-call held-out coverage on available PI E0 data. Actual crop dimensions, competing requests, execution backend differences, hardware fingerprints, and joint plan-level coverage require additional measured inputs. A running duration beyond the available empirical support yields an explicit unknown estimate.

## Proposed confirmation

The initial target is 64 previously unexamined investigations, with 16 per family. Select without looking at scheduling or scoring outcomes after the exclusion inventory is complete. A preregistered two-condition physical core with five methods (B3, B6R, B7, B6R-T and B8) gives 640 physical plan/method/point cells before independent repeats or review exclusions. A four-point CPU design with the eight development methods gives 2,048 plan/method/point cells before world expansion. The true world and rollout counts become known after freezing. Each measurement retains separate receipts for reusable physical configurations, exact references, and failed or infeasible controls.

Predeclare robust all-world deadline success, weighted irreversible expenditure among jointly successful matched plans, and physical joint evidence/budget/deadline success. Retain native answer correctness as a secondary endpoint. Pair methods by investigation and operating point. Report clustered intervals grouped by original question or image and separate simulated durations from physical measurements. Record retained rare-world weights independently of the realized tool outcomes. Predeclare operating points, exclusions, multiplicity handling, sample size, and robustness variants before accessing fresh confirmation outcomes.

### Registry coverage

| Requested revision | Current route |
| --- | --- |
| E00-v2 and E00-INTERVAL | Existing E0 receipt plus `b8_calibrate.py`; PI held-out result available |
| E00-COMP and E00-CONT | Existing native diagnostics; new B8 allocation receipts pending |
| E02-v2 and E05b-v2 | Executed CPU development world-complete study and exact conditioned-budget anchors |
| E02L-v2 and E01F-v2 | Existing fixed-plan executors accept explicit B8 methods; native validation and frozen v2 physical anchors pending |
| E03-v2 and E06-v2 | Timed, structural-level, and waiting controls in the CPU study; full independent attribution and physical controls pending |
| E04-v2 and E08-v2 | Core deadline anchoring implemented; complete budget/resource grid and physical v2 campaigns pending |
| E01-v2, E01P-v2 and E02F-v2 | Historical applicability and fidelity retained; revised protocol pending |
| E05 and original supplementary modules | Historical results and commands retained; B8 preregistration, repetitions and follow-on campaigns pending |

The missing historical and accessed-population exports prevent an independent freeze. The reported null structural contrast also prevents a claim of incremental structural benefit. The next physical development study should cover binding deadlines, late and early probes, actual timers, and an independently constructed capacity-conditioned witness favored by the structural deduction only under matched search budgets.
