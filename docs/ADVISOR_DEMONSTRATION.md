# Advisor demonstration guide

## Start

```bash
bash scripts/advisor_demo.sh --presentation
```

This opens the Studio in **Advisor View** and prints a signed link. It uses port 8820,
or the next free port; the printed link is always correct. It replays recordings, so it
needs no GPU, model, search, or dataset download.

To start the replay from the beginning automatically, add `--play`:

```bash
bash scripts/demos/01_visual_dependency.sh --play
```

The **Advisor View | Technical View** switch at the top right toggles between two views:

- **Technical View** is the complete Studio: the run trace, PARSEC panel, benchmark
  explorer, and every table. To open it directly, add `--technical`.
- **Advisor View** has two tabs:
  - **Execution flow** (default) animates the agent framework: coordinator, workers
    (each with model, working memory and tool interface), the model interface, the
    PARSEC-VL execution layer (planning, scheduler, speculation, or "bypassed" for
    Raw), and the tools. Next to it, an evidence drawer shows the result that just
    returned. Below are the recorded timeline, findings and the final answer.
  - **Performance comparison** puts two or three methodologies on one shared time
    scale, with measured means and a researcher explanation computed from the events.

Both tabs, the evidence and the findings follow one replay clock.

## Live comparison with the original (recommended for showing real execution)

`scripts/demos/live_compare.sh` runs an example **now**. Nothing is pre-recorded. It runs the
example twice, one run after the other so the two never compete for the GPU:

- once with the methodology you choose;
- once with the **original runtime** (Raw, OFF: no PARSEC-VL scheduler, one tool call per
  model turn).

Both runs use the same dataset row, model, tools and number of workers.

```bash
bash scripts/demos/live_compare.sh --dataset CountQA --example 315 --method e5-further --workers 2
bash scripts/demos/live_compare.sh --dataset CountQA --sample-id countqa_0211_q2 --method parallel
bash scripts/demos/live_compare.sh --dataset SparBench_tiny --example 974 --method e5-further --trials 3
bash scripts/demos/live_compare.sh --dataset RealWorldQA --example 5 --inspect   # show the task; run nothing
```

| Option | Meaning |
|---|---|
| `--dataset NAME` | Any prepared dataset; `--list-datasets` lists them |
| `--example N` | Zero-based row in the dataset table |
| `--sample-id ID` | Select the row by its official dataset index instead |
| `--method M` | `sequential`, `parallel`, `critical-path`, `planning`, `fixed-speculation`, `e5-baseline`, `e5-optimized`, `e5-further` (default); a comma-separated list (`parallel,e5-further`) or `all` compares several methods with one original run. The Advisor View shows the original and up to 5 methods side by side; `--list-methods` |
| `--workers 1–4` | Workers (agents) in **both** runs |
| `--trials 1–5` | Runs per methodology. The order alternates each trial; results are means |
| `--original-first` | Start with the original run (default: the chosen method first) |
| `--scenario sign-plan\|speculation` | Fixed workload instead of a dataset row: both runs do the same tool calls. `sign-plan` is a 4-action plan on the real OCR and SAM3 tools; `speculation` is the scripted fallback fixture |
| `--image F --question Q` | A custom image instead of a dataset row (not scored) |
| `--allow-search` | Needed for search datasets (paid Serper, within the 1,500-call cap) |
| `--inspect` | Print the question and planned runs, then stop |
| `--sessions` | List earlier sessions |

**What the advisor sees:**

1. The script prints a link that opens **● Live vs original** in the Advisor View. You can
   also open that page first: a session started in the terminal appears there by itself.
2. The first run animates as its events arrive: model processing, tool requests, observations
   and reports. A progress line shows which run is executing and which is waiting its turn.
3. The view then switches to the second run. For the original, the execution layer reads
   "scheduling and planning bypassed". The Performance tab already shows the finished run
   and the running run on one time scale.
4. When both runs are finished and scored, **Compare with the original →** opens the
   comparison:
   - The Performance tab shows both timelines and the measured ratio ("1.4× faster than the
     original").
   - Framework replay can replay either run event by event.
   - Both answers are scored against the sealed reference.

The terminal prints the same comparison table. It is saved in
`outputs/parsec_vl/demos/live_compare/<session>.json`, with logs in
`outputs/parsec_vl/demos/logs/`.

**Honest reading.** Natural runs let the model choose its own actions, so two runs can do
different work. When the tool calls and model turns differ, the page and the terminal say so
and the ratio is not presented as a pure scheduling effect. One run per methodology is noisy;
use `--trials 3` for means.

**Order and caching.** The second run of a pair may benefit from the model server's prefix
cache. By default the chosen method runs first, so any cache advantage goes to the original;
`--trials` alternates the order.

## The five demonstrations

Run them in this order:

```bash
bash scripts/demos/01_visual_dependency.sh      # 1 Dependency-aware execution
bash scripts/demos/04_planning_speculation.sh   # 2 Planning and speculation
bash scripts/demos/monte_carlo.sh               # 3 Multicore Monte Carlo
bash scripts/demos/03_spatial_reasoning.sh      # 4 Multi-image spatial reasoning
bash scripts/demos/05_multi_agent.sh            # 5 Multi-agent resources
bash scripts/demos/02_visual_search.sh          # extra: visual search
```

**Switching methodologies.** Use the *Baseline* and *Comparison* menus, or
*+ third methodology*. Methodologies that were not recorded appear as "not recorded" and
cannot be selected. From the command line:

```bash
bash scripts/demos/01_visual_dependency.sh --compare sequential,e5-further
bash scripts/demos/01_visual_dependency.sh --compare raw,parallel,critical-path
bash scripts/demos/04_planning_speculation.sh --kind negative --compare raw,fixed-speculation,e5-further
```

| Name | Mode |
|---|---|
| `raw` | OFF: bypasses the scheduler, one call per model turn |
| `sequential` | E0 |
| `parallel` | E1 |
| `critical-path` | E2 |
| `planning` | E3 |
| `fixed-speculation` | E4 |
| `e5-baseline`, `e5-optimized`, `e5-further` | the three E5 profiles |

**Replay controls.**

- **Play / Pause, Restart, ◀ and ▶|.** ◀ and ▶| step to the previous or next recorded
  event and pause there, with the event's signal mid-flight.
- **Speed** from 0.25× to 4×.
- **Pacing.**
  - *Presentation pacing* (default) gives every event at least about half a second
    and compresses long model waits. The clock then reads "playback time ≠ recorded
    time".
  - *Recorded time* plays at the measured pace.
  - Durations, order and overlap shown in the timelines are always the recorded ones.
- **Framework replay** chooses which methodology's recording the framework animates.
- **Hidden until reached.** Later events, evidence, the answer and the evaluation stay
  hidden until the replay reaches them.
- **Clicking.**
  - A timeline bar highlights its worker and tool, and shows that operation's evidence.
  - A finding jumps the replay to that event.
  - A worker or tool node lists its recorded activity so far.
  - *Show all events* opens the full trace in Technical View.

**What moves, and why.** Every signal is one recorded event; nothing is decorative.

| Signal | Recorded source |
|---|---|
| Model request/response (blue) | `MODEL_REQUEST_STARTED` / `MODEL_RESPONSE_RECEIVED` |
| Tool request and dispatch (blue) | `SCHEDULER_TASK_FINISHED` records (enqueue → start → finish); Raw uses `TOOL_CALL_STARTED` / `COMPLETED` directly |
| Observation (teal) | `TOOL_CALL_COMPLETED`, at the moment it is committed to the agent |
| Assignment, report, peer message | `MESSAGE_SENT` |
| Private dependency-ready (dashed green, into the scheduler only) | `PLAN_DEPENDENCY_READY` |
| Planning (purple) | `PLAN_EVALUATION_COMPLETED` |
| Speculation | `SPECULATIVE_TASK_ADMITTED` / `RESULT_ADOPTED` (★) / `TASK_CANCEL_REQUESTED` (✕) |
| Memory | `EVIDENCE_OBSERVED`, `MEMORY_WRITTEN`, and `OPTIONAL_MEMORY_WRITTEN` (notebook) |

Event kinds come from the same activity mapper the Technical View uses. No private
reasoning is shown: model processing is the recorded request interval, and action
rationales appear only when the run recorded one.

## What to say

| # | Evidence | Point to | Measured |
|---|---|---|---|
| 1 | CONTROLLED PLAN + REAL TOOLS | Switch *Framework replay* between Sequential and Further E5. In Sequential, Grounding waits in the scheduler while OCR runs. In E5, both run at once, and a dashed private "input ready" signal lets the crop start before grounding's observation reaches the worker. | Sequential 574 ms vs Further E5 412 ms: 1.39× faster (means of 5 trials). Tied with Parallel FIFO (419 ms) and Critical Path (420 ms). |
| 2 | FIXTURE | The decision box shows 2 candidates and the Monte Carlo rollouts (64 to stop plan selection early, plus 4,000 for speculation). The teal alternative branch is adopted (★). In scenario B, the hatched teal work is wasted. | Scenario A: E4 1.10 s is fastest; E5 further 1.26 s; Planning 1.89 s. Scenario B: Raw 377 ms is fastest; speculation costs time. |
| 3 | SYNTHETIC | Measured speed-up against the ideal line on a fixed 300,000-rollout workload, with identical estimates. | 12.17× at 16 warm processes (78% efficiency). Today's re-measurement is kept separately. |
| 4 | REAL | Raw recording. Watch the loop repeat: model → action → tool → observation → next model request. The evidence drawer shows the grounding tool's boxes (dashed magenta) on the original image; the coloured boxes are the benchmark's own. | Raw: correct, 12 tool calls, 273 s. E5 further answered after 1 call. That gap is different work, not scheduling. |
| 5 | REAL | The coordinator assigns both workers. One worker shows WAITING FOR RESOURCE while the other runs Grounding (SAM3, recorded capacity 1). Peer messages and both reports return to the coordinator. | 1 worker: 13.9 s. 2 workers: 34.6 s with 4.66 s queued. Both answered 4 correctly. More workers is more work, not a speed-up. |

**Closing.** The runtime executes declared parallel work efficiently. The 226 natural
Qwen benchmark investigations declared no plans and started no speculation, though:
their only concurrency came from multiple workers. Exposing parallel work to the model
is the open problem.

## Recorded and live

- **Recorded replay** needs nothing. It is the default for every command above.
- **Live** (`--live --method M`, or the *Live* toggle, which shows the exact command)
  needs local services:

  | Demonstrations | Needs |
  |---|---|
  | 1, 4, 5 | Qwen (8222), SAM3 (8086), OCR (8085), depth/camera (8087), and the tool router (18103) |
  | 2 (extra) | Paid Serper search as well |
  | Planning and speculation | Nothing: it is a deterministic fixture |

- `bash scripts/advisor_demo.sh --check` reports readiness without paid calls.
- For a live run that is easy to watch without a GPU, the speculation fixture takes
  `--pace SECONDS` per scripted step. This is a viewing aid; the run ID gets `_paced`.

  ```bash
  bash scripts/demos/04_planning_speculation.sh --live --method e5-further --kind adopt --pace 2
  ```
- In live mode, the Advisor View follows the newest live run of the example while it
  runs. It updates in place every second and animates each event as it arrives. A
  failed live run is kept, never replaced by a recording.

Verified live on 2026-12-01 (all exit 0, all correct):

```bash
bash scripts/demos/04_planning_speculation.sh --live --method e5-further --kind adopt
bash scripts/demos/01_visual_dependency.sh --live --method e5-further --kind fixed
bash scripts/demos/01_visual_dependency.sh --live --method e5-further --kind adaptive
bash scripts/demos/05_multi_agent.sh --live --method e5-further --workers 2 --kind countqa0211
```

An earlier live Further E5 run of the spatial demonstration (`03_spatial_reasoning.sh`)
answered A, which is incorrect. It is kept in `outputs/parsec_vl/demos/live_runs.jsonl`;
present the recorded Raw investigation.

## Honest limits

- **Recorded plans.** Demonstration 1's plan was researcher-authored (fixed tab) or
  explicitly requested from Qwen (natural tab).
- **Adaptive comparisons.** The model chooses different actions under each methodology,
  so latency gaps there are differences in work. The view says so and computes no
  speed-up.
- **Further E5** is not universally fastest. Each comparison names its fastest
  measured methodology.
- **Configuration differences from the paper:**
  - Image search is withheld.
  - The search judge is a local Qwen3-VL-8B.
  - Qwen runs on one GPU at a 131,072-token context.
- **VisBrowse-Bench** asks that decrypted questions not be published, so keep the
  visual-search screens internal.
- **Live mode limits.**
  - A tool request still waiting in the scheduler queue is not visible until it
    starts, because the runtime records no separate "enqueued" event; its waiting time
    appears once it starts.
  - Tool requests from plans dispatched before their public commit appear as
    dispatches; their public request and observation appear at commit time.

## Verification and troubleshooting

`python scripts/verify_demo_browser.py [--live-fixture] [--real-live]` checks both
views in headless Chrome. It writes `outputs/parsec_vl/demos/advisor_flow/` and
`browser_technical/`. The Advisor output includes stage screenshots and GIFs of actual
browser rendering in `recordings/`.

The Advisor checks step each demonstration event by event and assert:

- the signals, worker and tool states, waiting, overlap, private readiness,
  speculation, reports, evidence and sealed answers;
- every replay control.

The live options open the page first, then start a paced fixture run or one bounded
real Qwen run, and assert its intermediate states as they arrive.

Earlier checks in the same suite:

- **Advisor View**, at 1366×768, 1600×900, and 1920×1080 and in the dark theme:
  - drawn intervals against each run's `events.jsonl`;
  - the shared time scale;
  - replay sealing;
  - viewer access;
  - switching between examples.
- **Technical View:** the existing suite.

| Problem | Fix |
|---|---|
| "manifest is missing" | `python scripts/advisor_demo.py --freeze` |
| Port in use | Add `--port 8830`. To stop a Studio: `python scripts/studio_ctl.py --runs-dir outputs/parsec_vl/demos/runs stop --port 8820` |
| Live service down | `--check` names it. Start it with `bash scripts/service.sh <qwen\|sam3\|ocr\|depth\|router>` (see `scripts/service.sh` for GPU variables), and replay meanwhile. |
| Remote host | Forward the port and open the printed link |
