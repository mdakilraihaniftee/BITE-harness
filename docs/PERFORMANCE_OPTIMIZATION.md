# PARSEC-VL Course Phase 2

## Starting state and measurements

The baseline was the clean `proj654` checkout at
`8ec0d33581e2630ed7c358786454a906b17e6c2e`. Its checksummed source archive and
dependency inventory are in [the frozen baseline](../outputs/parsec_vl/phase2_frozen_x7WGAa42/).
The isolated baseline test run passed 854 tests and 451 subtests. The initial
run from the extraction picked up the workspace's editable install in child
processes. Setting the extraction as `PYTHONPATH` corrected the import path.

The workspace ran Python 3.11.2 and Node 24.16.0 with CPU affinity to 64 logical
CPUs. Outside the sandbox the host exposed four L40S devices. The configured
Qwen, SAM3, OCR and depth ports refused connections during a read-only health
check. The tool router accepted a connection. The controlled suite used CPU
fixtures and synthetic simulations.

## What limited latency

| Observation | Evidence | Implementation and impact |
|---|---|---|
| Model requests dominated most recorded real runs | Seven runs of FSC147 row 25 had mean model interval-union occupancy of 75.8% and tool occupancy of 34.5% | Model service requests and tool executions sometimes overlapped. Client timings combine queueing, inference, transport, and retries. |
| Cold planner startup exceeded short deadlines | Forced pool starts overran 5, 30, and 100 ms budgets by roughly 305, 300, and 241 ms at the median | The original evaluator waits for pool warmup before checking its deadline. |
| Ordered publication delayed Zoom in the slow-OCR fixture | The worst backend-to-dependent-enqueue interval in each of five traces was 115–123 ms | Plan actions commit in declared topological order. Grounding can finish before earlier OCR has published. |
| Shared-service capacity limited makespan | Controlled capacity sweep and recorded service probes showed different behavior by service | One slot serializes requests to that backend. Scheduler occupancy alone cannot establish GPU utilization. |
| Some requests repeated an identifiable input | Across seven recorded runs, 34 of 40 logical calls identified a single original artifact and backend. There were 10 distinct trace keys and 24 repeats, including 14 within an actor and 10 across actors | 29.15 aggregate call-seconds form an upper bound on repeat work over those trajectories. Independent verification and exact backend checkpoint identity still matter. |

The existing DAG scheduler and coordinator retain their execution roles. The
new trace measures backend execution separately from dispatch, checks known
tool dependency edges, and reports answer-ready and tracked-resource-drained
latency. Model response parsing, plan validation, publication, coordination
rounds, and logging have recording points. An investigation round includes
worker execution. Backend queue time, TTFT, server-side cancellation, and a
complete causal chain through coordinator decisions are unavailable in the
recordings. Historical runs without a drain marker leave drain latency unknown.
The full-OCR publication barrier remains because releasing image-dependent
work early requires preserving stable memory IDs, evidence visibility, and
failure behavior. Request coalescing remains disabled.

## Runtime and planning architecture

- The scheduler can update an execution-time estimate by public operation and
  resource pool. The bounded moving average samples physical execution and
  records the estimate, observation, and sample count. The E2 priority rule
  still uses bottom levels. Shared physical limits can be set through
  `execution.scheduler.pool_overrides` and `capacities`. Per-server limits
  remain the default. Historical SAM3 results favor capacity one. OCR,
  depth and cross-service GPU group settings remain provisional without fresh
  matched probes.
- The measured gate checks comparative usefulness, estimated rollout work,
  warm/cold costs, the planning allowance, and pool contention. It keeps
  the original heuristic, sequential, and multicore paths. Costs start from
  priors and update from completed samples with bounded influence. Parallel
  admission is bounded within an evaluator. The legacy gate and fixed-work
  path remain available.
- Adaptive sampling compares equal contiguous seed prefixes and stops on a
  conservative marginal score separation, deadline, or maximum. The repeated
  uncertainty check is a stopping heuristic. The exact seed and sample
  endpoints can be replayed. Fixed-work estimates match across process counts.
  Detached process batches remain accounted for during drain.
- Calibrated S2 simulation models scheduler and resource headroom. Admission
  also protects primary paths from speculative roots that can take their
  only service slot. Queued withdrawals and started work retain the existing
  budget rules. The incremental model-request credit is zero for a fallback
  declared in both arms, since either arm can execute it without a new model
  decision. No positive incremental credit has been established.
- The original plan schema and single-action path remain available. The
  optional guidance flag describes useful predeclared chains and prompts the
  model to wait when an intermediate result requires interpretation. Scripted,
  controller, and model provenance remains visible.

The [regularized development outcome model](../outputs/parsec_vl/phase2_frozen_x7WGAa42/development-outcome-model.json)
uses operational observations only. It has 30 grounding, four Zoom, five
coding, and one OCR observations. The lone OCR sample leaves the default prior
in place. Selecting only executed calls makes these conditional sample
frequencies. They were kept out of the optimized preset and held-out claims.

## Integrated evidence

The [full experimental artifact](../outputs/parsec_vl/performance/20261127T183844Z_26bab0ba/)
contains randomized trial orders, matched seeds, effective configs, trace
files, planner measurements, and generated figures. The fixture mean and
sample standard deviation use five trials per setting.

| FIXTURE team | Original E5 answer-ready s | Optimized E5 s | Reduction | Original OFF s | Exact answers | Physical calls |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0.404 ± 0.009 | 0.398 ± 0.013 | 1.4% | 0.324 ± 0.005 | 5/5 in both arms | 4 in both arms |
| 2 | 0.658 ± 0.043 | 0.601 ± 0.099 | 8.6% | 0.544 ± 0.022 | 5/5 in both arms | 8 in both arms |
| 3 | 1.014 ± 0.117 | 0.938 ± 0.023 | 7.5% | 0.817 ± 0.024 | 5/5 in both arms | 12 in both arms |
| 4 | 1.490 ± 0.104 | 1.204 ± 0.123 | 19.2% | 0.953 ± 0.150 | 5/5 in both arms | 16 in both arms |

At four workers, the ablation went from 1.490 s to 1.437 s with duration
feedback, 1.269 s with the measured gate, 1.283 s with adaptive sampling,
and 1.204 s with calibrated speculation. The optional guidance run measured
1.220 s and used a scripted policy. This provides no adoption estimate for Qwen.
Planning busy time fell from 0.405 s to 0.118 s. The one-worker E5 difference
is small relative to trial variability. E4 and OFF both beat optimized E5 on
this short-tool fallback fixture.

An independent full repeat produced 1.360 ± 0.125 s for original four-worker
E5 and 1.167 ± 0.193 s for optimized E5, a 14.2% reduction. The two- and
three-worker reductions also repeated. One-worker optimized E5 was 0.406 s
versus 0.403 s for original E5 in the repeat. Single-worker timing remains
inconclusive. [Repeated experiment artifacts](../outputs/parsec_vl/performance/20261127T185018Z_13452187/)

In the fixed four-worker team, the observed peak active workers matched the
configured 1, 2, 3 and 4 in all five trials. Mean answer-ready latency was
1.724, 1.278, 1.237 and 1.078 s respectively. The shipped real configuration
allows two active workers. The fixture result does not establish a higher
optimal setting for GPU-backed workloads.

| FIXTURE matched workload | A individual s | B plan + serial s | C plan + parallel s | Requests avoided A → B |
|---|---:|---:|---:|---:|
| Independent plus crop chain | 0.763 | 0.584 | 0.523 | 3 |
| Serial grounding, crop and OCR | 0.612 | 0.493 | 0.516 | 2 |
| Declared fallback | 0.743 | 0.588 | 0.572 | 3 |
| Single useful action | 0.339 | 0.345 | 0.335 | 0 |

Each arm preserved the operations, budget charges and answer for that
workload. The injected delay was 50 ms per scripted request. The largest
fixture gain from declaring the plan was on the independent workload.
Parallel dispatch further helped there. The serial chain had no tool overlap
opportunity. The fallback comparison credits declaration for the avoided
requests in both dispatch variants.

On six synthetic candidates, warm four-process evaluation took about 2.29 s
for 50,000 draws per candidate compared with 8.12 s in-process, or 3.54× at
about 89% efficiency relative to the in-process reference. One measured cold
warmup cost 0.338 s, shifting the crossover. The adaptive reference comparison
stopped after 11,264 samples per candidate, used about 23% of the fixed run's
time and chose the same simulated winner. The median bounded overshoot was
under 0.32 ms in the tested 5–100 ms cold deadline cases. Bounded tests could
leave more detached batches than the original path because they start sampling
while the cold worker processes initialize. The measured gate normally avoids
a cold path whose predicted startup cannot fit.

The independent waiting workload took 1.604 s with one scheduler slot and
0.404 s with four in one representative trial, or 3.97× speedup and 99%
slot efficiency. The serial control took about 0.805 s at either capacity.
The mixed DAG approached its measured 0.800 s span with four slots. In a
capacity sweep over emulated services, four slots and service capacity two
halved the 0.903 s capacity-one makespan. Capacity four produced little
additional gain at these scheduler limits. These are scheduler measurements.
In the misestimated DAG, independent calibration lowered median four-slot E2
makespan from 1.004 s to 0.802 s in a two-trial follow-up. The separate serial
calibration run cost about 2 s. That demonstration establishes the potential
value of better inputs to E2, while online duration feedback can require
several calls to correct an initial estimate.

In the frequent-fallback scenario, S1 reduced mean answer-ready latency from
0.392 to 0.298 s at 0.2 unused calls per trial. With a shared capacity-one
service, it increased mean latency from 0.387 to 0.459 s and wasted 2.4
calls per trial. The first calibrated S2 run avoided waste but still took
0.456 s. A follow-up moved the capacity and budget checks before simulation.
Calibrated S2 then matched S0 at 0.387 s and original S2 remained at 0.456 s.
Under deliberately wrong outcome priors, calibrated S2's waste matched both
original S2 and S1. In the fast-success residual control, speculative arms
left a median of about 0.198 s of tracked tool execution after the decision.
These controlled outcomes show when fixed or selective policies can help
and where their costs dominate. [Speculation follow-up](../outputs/parsec_vl/performance/20261127T185443Z_ee69dae4/)

Previous real traces show one explicitly prompted `EXIT 42` sign plan with
four physical calls and two overlapping pairs. All seven row-25 FSC147 repeats
answered 46 against 38 and proposed no plans. Historical natural-task probes
recorded zero first-decision plans in 20 requests. These records establish
integration on one explicitly prompted case. The current phase has no
comparative real-model latency, plan adoption, or answer-quality estimate.

## Studio and regression evidence

All six browser suites passed, with 351 checks. The screenshots preserve
the existing evidence and replay views while exposing the new fields.

| View | Recording |
|---|---|
| E5 comparison in light theme | [Baseline and optimized](../outputs/parsec_vl/verification/20261127T184852Z_7r293y01/parsec/performance-01-comparison-light.png) |
| Tool path and drain markers in dark theme | [Timeline](../outputs/parsec_vl/verification/20261127T184852Z_7r293y01/parsec/performance-02-critical-path-dark.png) |
| Predictions, measured planning and branch decisions | [Plan inspectors](../outputs/parsec_vl/verification/20261127T184852Z_7r293y01/parsec/performance-03-planning-and-speculation-dark.png) |
| Budget and resource usage | [Resource view](../outputs/parsec_vl/verification/20261127T184852Z_7r293y01/parsec/performance-04-resources-dark.png) |
| Previously recorded real visual evidence | [Derived-image detection](../outputs/parsec_vl/verification/20261127T184852Z_7r293y01/visual/visual-real-run-derived-detection.png) |

[Browser counts and failures](../outputs/parsec_vl/verification/20261127T184852Z_7r293y01/browser_counts.json)
and [quick-verifier summary](../outputs/parsec_vl/verification/20261127T185056Z_97v7zfl2/SUMMARY.md)
record exactly which checks ran.
The [full-tier verification index](../outputs/parsec_vl/verification/course_phase2_20261127/SUMMARY.md)
links the passing benchmark stages and the final 865-test, 451-subtest run.
The single full invocation started after the corrections was interrupted
during Monte Carlo. The index links the separately completed benchmark stages.
There were zero failed or skipped tests in the final test run. Python lint,
JavaScript syntax, source archive, wheel, and source distribution checks passed.

## Reproduction

From the repository root with the project environment installed:

```bash
bash scripts/verify_parsec.sh --quick
bash scripts/verify_parsec.sh --full
.venv/bin/python scripts/parsec.py profile --include-fixtures --runs-dir outputs/parsec_vl/performance/20261127T183844Z_26bab0ba/runs --out outputs/course_phase2_profile
.venv/bin/python scripts/parsec.py performance --quick --section planner
.venv/bin/python scripts/parsec.py performance --quick --section speculation
.venv/bin/python scripts/parsec.py performance --full
.venv/bin/python scripts/parsec.py performance --from-results outputs/parsec_vl/performance/20261127T183844Z_26bab0ba/results.json --out outputs/course_phase2_figures
PARSEC_PERFORMANCE_RESULTS=outputs/parsec_vl/performance/20261127T183844Z_26bab0ba .venv/bin/python scripts/verify_studio_browser.py
```

For example, if a deployment shares one physical service across OCR and
grounding, the run YAML can declare a shared group:

```yaml
multi_agent:
  execution:
    scheduler:
      pool_overrides:
        OCR_Tool: service:shared-vision
        Visual_Grounding_Tool: service:shared-vision
      capacities:
        service:shared-vision: 1
    planning:
      plan_guidance: false
```

For a real run with healthy local services and explicit authorization, the
Python dataset runner exposes `--tool-scheduler e5 --performance-profile
baseline|optimized`. Freeze the task identities, inputs, model settings, and
aggregate budget before launching either condition. The shipped default and
the original results in [the course report](REPORT.md) remain the reference for
the earlier implementation.

## Continuation

The continuation froze the existing optimized worktree in a checksummed source
archive. The original E5 and first-round optimized presets remain selectable.
The explicit `further` preset includes dependency-ready crop dispatch and
structural fast paths. It retains the existing adaptive rollout policy.
The fixed-rollout candidate reduced batching cost in the isolated
six-candidate test and was slower in several integrated fallback
conditions. The continuation keeps both comparisons.
[Optimized starting snapshot](../outputs/parsec_vl/phase2_continuation_start_rZEgMymg/)

### Dependency readiness and structural paths

The controller originally waited for the first unfinished action in its
topological observation order before committing any later result. In the
slow-OCR case that blocked Zoom even after grounding returned a usable box.
The opt-in path validates the native grounding result and retains only
immutable normalized coordinates in the current plan. The crop uses a
concrete, already-resident image in the same frame. The shared scheduler
still grants resources and charges the budget. Readiness telemetry contains
no unpublished coordinates. The crop request and observation are published
after grounding in the original order, preserving image IDs and replay
visibility. The optimization declines cases with uncertain budget headroom,
alternate branches, a pending goal prerequisite, lazy images, or unsupported
capabilities. Crop OCR continues to wait for the mutable image registry to
publish the actual crop.

With 500 ms injected original-image OCR, grounding-to-Zoom enqueue wait fell
from 436 ms to about 2 ms. Mean answer readiness fell from 0.731 s to 0.672 s
over ten matched trials, with the same four operations and exact sign answer.
The zero-delay control had no early crops. Its timing difference did not
establish a benefit. Single-action and pure chains use the same scheduler and
finish path with a cursor and without the comparative controller calls.
At ten trials, mean answer readiness moved from 53.9 to 51.8 ms for a
declared single call and 126.7 to 122.9 ms for the chain. These small
differences should be interpreted alongside the trial variability.
[Readiness traces and figures](../outputs/parsec_vl/performance/continuation_readiness_20261127/rendered/REPORT.md) ·
[Fast-path trials](../outputs/parsec_vl/performance/continuation_fastpath_20261127/rendered/REPORT.md)

### Planning contention and uncertainty

The bounded evaluator already charged detached running batches against its
admission gate. Completed detached futures accumulated until drain. The
continuation reaps their payloads at the next admission and retains aggregate
counts and CPU time. The burst test submitted 960 requests to shared
two-process evaluators across one, two, and four callers. At most two futures
were retained at a time. The busy outcome is immediate fallback. The
experiment does not establish FIFO fairness under sustained demand.

The six-candidate warm two-process median was 0.134 s for fixed evaluation
and 0.211 s with adaptive sampling at a 1,000-rollout maximum. Both agreed
with the declared reference in all five trials. Passive E2 duration
feedback paid off from the second repeated misestimated DAG. Reusable
calibration cost 2.016 s and remained marginally behind the declared
estimates after ten repetitions. Per-run calibration was the slowest arm.

The conservative uncertainty screen suppressed one wasted call per trial
under the deliberately wrong prior. It also gave up about 38 ms of
calibrated S2 benefit in the frequent-fallback condition. It remains
experimental. Model-turn savings from declaring a fallback remain assigned
to plan declaration.
[Sustained planner stress](../outputs/parsec_vl/performance/continuation_paced_stress_20261127/REPORT.md) ·
[Adaptive ablation and calibration](../outputs/parsec_vl/performance/continuation_adaptive_20261127/rendered/REPORT.md) ·
[Speculation uncertainty](../outputs/parsec_vl/performance/continuation_uncertainty_20261127/rendered/REPORT.md)

### Controlled crossover and real development

The first crossover sweep used the fixed-rollout candidate. At zero
injected model latency, OFF or E4 generally beat E5 on the fallback
fixture. At 50 ms per request on the one-worker fixture, candidate E5
averaged 0.629 s and OFF averaged 0.706 s. E4 still averaged 0.518 s. The
declared protocol avoids model round trips. The crossover does not imply
the planner itself produced the gain.
[Controlled crossover](../outputs/parsec_vl/performance/continuation_crossover_20261127/REPORT.md)

After separate approval, the existing router was reused and local Qwen,
SAM3, PaddleOCR and depth backends became healthy. The real development
pilot completed all eight runs across four distinct FSC147 rows, with
41 charged model requests and nine tool calls. Both profiles used the
same team, tool availability, budgets, and decoding. The nested Python
coding capability was omitted in both arms to enforce the cap on model
requests. Transport retries were zero. The pilot yielded no model-generated
plans. Both arms exactly counted one of four rows. Their trajectories
differed on row 25. The pilot used the frozen fixed-rollout candidate.
It exhibited no plan evaluations under either profile. Pilot latency
and answer differences are descriptive.
[Authorized manifest](../outputs/parsec_vl/phase2_continuation_start_rZEgMymg/real-development-pilot.json) ·
[Post-run pilot evaluation](../outputs/parsec_vl/phase2_continuation_start_rZEgMymg/real-pilot/evaluated.json) ·
[Separate evaluation preregistration](../outputs/parsec_vl/phase2_continuation_start_rZEgMymg/real-evaluation-design/manifest.json)

### Continuation reproduction

```bash
bash scripts/verify_parsec.sh --quick
bash scripts/verify_parsec.sh --full
.venv/bin/python scripts/parsec.py performance --full --section readiness
.venv/bin/python scripts/parsec.py performance --full --section fastpath
.venv/bin/python scripts/parsec.py performance --full --section stress
.venv/bin/python scripts/parsec.py performance --full --section adaptive
.venv/bin/python scripts/parsec.py performance --full --section uncertainty
.venv/bin/python scripts/parsec.py performance --full --section crossover
.venv/bin/python scripts/parsec.py performance --full --section integrated
.venv/bin/python scripts/parsec.py performance --from-results outputs/parsec_vl/performance/continuation_readiness_20261127/results.json
PARSEC_CONTINUATION_RESULTS=outputs/parsec_vl/performance/continuation_readiness_20261127 .venv/bin/python scripts/verify_studio_browser.py
PARSEC_CROSSOVER_RESULTS=outputs/parsec_vl/performance/continuation_crossover_20261127 bash scripts/advisor_demo.sh --quick
```

The verifier records source, configuration and environment identities
before execution. `--max-stages N` bounds each invocation and `--resume`
reuses only the passing prefix with matching artifact checksums, identity,
and commands. The import stage verifies the checkout from the interpreter,
a spawned process, and a child interpreter. A stage interrupted during
execution retains its checkpoint and log.
