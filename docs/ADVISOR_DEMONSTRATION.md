# Advisor demonstration guide

Five curated investigations show PARSEC-VL's contributions in the Investigation Studio.
They were chosen for presentation quality: they are demonstrations, not held-out
evaluation. Every number below comes from the recordings in
`outputs/parsec_vl/demos/` (frozen manifest `manifest.json`).

## Start

```bash
bash scripts/advisor_demo.sh --presentation
```

This starts or reuses the Studio on port 8820 and prints a signed link. Recorded
replay needs no GPU, model, search service, or dataset download. The **Advisor
demonstrations** panel at the top lists:

1. Visual Dependency Graph
2. Visual Search and Research
3. Multi-Image Spatial Reasoning
4. Planning and Speculation
5. Multi-Agent Investigation
6. Monte Carlo scaling
7. Performance summary

Choose a demonstration, then a comparison tab, then tick methodologies and select
**Compare selected side by side**, or select **Replay** on one row. Each comparison is
labelled *fixed-workload* (identical actions; only execution differs) or *natural
adaptive* (the model may take different paths, so latency differences are not pure
scheduler effects).

## Individual demonstrations

Each script defaults to its verified recorded replay. Options: `--method M`,
`--compare A,B[,C]`, `--kind K` (comparison tab), `--live`, `--workers N`. Unrecorded
combinations print what is recorded and how to run them live.

```bash
bash scripts/demos/01_visual_dependency.sh
bash scripts/demos/01_visual_dependency.sh --kind fixed --compare sequential,critical-path,e5-further
bash scripts/demos/01_visual_dependency.sh --kind adaptive --compare raw,e5-further
bash scripts/demos/02_visual_search.sh --compare e5-further,e5-further-2w
bash scripts/demos/03_spatial_reasoning.sh --compare raw,e5-further
bash scripts/demos/04_planning_speculation.sh --kind adopt --compare planning,fixed-speculation,e5-further
bash scripts/demos/04_planning_speculation.sh --kind negative --compare raw,fixed-speculation,e5-further
bash scripts/demos/05_multi_agent.sh --kind countqa0211 --compare e5-further-1w,e5-further-2w
bash scripts/advisor_demo.sh --section montecarlo
bash scripts/advisor_demo.sh --section summary
```

Methodologies: `raw` (OFF), `sequential` (E0), `parallel` (E1), `critical-path` (E2),
`planning` (E3), `fixed-speculation` (E4), `e5-baseline`, `e5-optimized`, and
`e5-further`. Raw is this project's original-harness mode, not an untouched upstream
checkout. Further E5 is the latest profile; it is not universally fastest, and each
comparison names its **fastest measured** methodology.

### Live execution

```bash
bash scripts/advisor_demo.sh --check
bash scripts/demos/03_spatial_reasoning.sh --live --method e5-further
```

`--check` probes the services without making paid calls. A live run checks its
services, streams into the Studio (the printed link follows it), is evaluated when it
finishes, and is recorded in `outputs/parsec_vl/demos/live_runs.jsonl`. If a service
is down, the script names the blocker and the replay command. A failed live run is
kept, never replaced by a recording. Demonstration 2 uses paid search: 4 to 15 Serper
calls per run, within the 1,500-call authorization.

### Live runs verified on 2026-12-01

Each script was executed with `--live`. All exited 0 and were evaluated automatically:

| Command | Run | Answer-ready | Evaluation |
|---|---|---:|---|
| `01_visual_dependency.sh --live --method e5-further --kind adaptive` | `live_demo1_e5-further_w1_20261201_074655` | 13.7 s | correct (EXIT 42) |
| `01_visual_dependency.sh --live --method critical-path --kind fixed` | `live_demo1_critical-path_w1_20261201_074710` | 0.35 s | correct |
| `02_visual_search.sh --live --method e5-further` | `live_demo2_e5-further_w1_20261201_074711` | 57.4 s | correct (local Qwen judge) |
| `03_spatial_reasoning.sh --live --method e5-further` | `live_demo3_e5-further_w1_20261201_074813` | 247.7 s | **incorrect** (answered A) |
| `04_planning_speculation.sh --live --method fixed-speculation` | `live_demo4_fixed-speculation_w1_20261201_075229` | 1.09 s | correct (FIXTURE) |
| `05_multi_agent.sh --live --method e5-further --workers 2 --kind countqa0211` | `live_demo5_e5-further_w2_20261201_075231` | 35.3 s | correct: 4 |

The incorrect Demo 3 run is kept as recorded. Use the recorded replay for that
demonstration.

## What to show

**Opening.** Before the demonstrations, open the benchmark explorer below the panel.
It lists the 33 integrated downstream benchmarks across perception, counting,
detection, search, and spatial reasoning.

### 1. Visual Dependency Graph

- **Question.** "What does the sign say?" The scene is a synthetic sign from the
  repository's generator; the reference is the drawn text, EXIT 42.
- **Why it is interesting.** The investigation reads the sign in two ways. Full-image
  OCR runs independently. The crop path is a dependent chain: grounding finds the
  sign, a crop is taken of the grounded box, and OCR reads the crop.
- **Intermediate findings.**
  - Grounding's box over the sign.
  - The crop of that box.
  - Both OCR transcriptions.
  - In the timeline, OCR and grounding overlap, the crop waits for grounding's box,
    and the crop OCR waits for the crop.
- **Mechanism.** Dependency-aware dispatch. In E5 further the crop starts the moment
  grounding's output is privately ready (▲), while full-image OCR is still running.
  The replayed trial has 2 overlapping pairs (mean 1.8 over 5 trials) and 1
  dependency-ready hand-off. Observations are still committed
  in order. The crop OCR then waits for the single OCR slot.
- **Raw versus optimized.** In the **fixed** tab, the same researcher-authored plan
  runs on the real SAM3, PaddleOCR-VL, and crop services. Raw issues one call per
  turn; the others dispatch the plan.
- **Measured result.** Mean answer-ready time over 5 interleaved trials:

  | Method | Mean answer-ready s |
  |---|---:|
  | Sequential plan dispatch | 0.574 ± 0.016 |
  | Raw, one call per turn | 0.549 ± 0.027 |
  | Parallel FIFO | 0.419 ± 0.009 |
  | Critical-path | 0.420 ± 0.015 |
  | E5 further (fastest measured) | 0.412 ± 0.021 |

  E5 further is about 1.39× faster than sequential, but statistically tied with
  Parallel FIFO and Critical-path. All 25 runs answered EXIT 42.
- **Natural investigation (adaptive tab).** Real Qwen3-VL-8B was explicitly asked to
  plan and declared a valid plan itself: OCR ∥ grounding ∥ zoom, then the crop OCR.
  That gives 4 physical calls with 3 overlapping pairs, EXIT 42 correct. Under Raw it
  read the sign with one OCR call (13.7 s versus 15.9 s; both correct).
- **Avoid overclaiming.**
  - The plan was requested or authored, and the 226 natural benchmark investigations
    declared none.
  - The model's own zoom used its own coordinates, not grounding's box.

### 2. Visual Search and Research

VisBrowse-Bench asks that decrypted questions, answers and screenshots not be
published, so this guide describes the run without them. The Studio shows the details
to the presenter.

- **Question.** VisBrowse-Bench #24, a multi-hop visual research question.
- **Why it is interesting.** The answer needs one fact recognized in the image plus
  four dependent web searches.
- **Intermediate findings.** Use the E5 further, one-worker recording (correct,
  51.9 s, 11 model requests, 5 tool calls):
  - The worker recognizes a book title in the image and grounds it by that title.
  - It then chains four text searches, each built from the previous result.
  - The **Search and webpage evidence** panel shows the actual queries and the
    sources the provider returned. The summary is labelled model-generated.
- **Mechanism.** Multi-step tool use with evidence provenance.
  - One worker runs sequentially, because each search needs the previous answer.
  - With two workers, remote searches from different workers overlap (4 overlapping
    pairs). This is concurrency across workers, not a declared plan.
- **Raw versus optimized.** This is a natural adaptive comparison:

  | Run | Answer-ready s | Model requests | Tool calls | Evaluation |
  |---|---:|---:|---:|---|
  | Raw, one worker | 74.8 | 11 | 5 | incorrect |
  | E5 further, one worker | 51.9 | 11 | 5 | correct |
  | E5 further, two workers | 259.5 | 27 | 16 | incorrect |

- **Measured result.** E5 further with one worker is correct in this recording, in
  the reused benchmark recording, and in a fresh live run (57.4 s; local Qwen judge).
- **Avoid overclaiming.**
  - The paths differ, so the latency gaps are not scheduler effects.
  - More workers did not help this question.
  - Reverse image search is disabled, and the search judge is a local Qwen, not GPT-4o.

### 3. Multi-Image Spatial Reasoning

- **Question.** SparBench #974: three ordered views; how does a spatial relation change
  after the observer moves? Correct answer C.
- **Why it is interesting.** It is multi-image 3D reasoning, not counting. The model
  combines camera motion, depth, per-image grounding, and code.
- **Intermediate findings.** Use the Raw recording (correct, 18 model requests, 12 tool
  calls, 273 s):
  - Camera trajectory over all three images.
  - Depth on Image 1.
  - Grounding of the refrigerator and table on Image 1 and of the chair and trash can
    on Image 2. Use the thumbnails: each box stays on its own image.
  - Sandboxed Python computing 3D relations from the recorded evidence.
- **Mechanism.** Spatial tool composition under the runtime's budgets and the
  bubblewrap sandbox. The four groundings are independent, but the model requested
  them one per turn, so they ran sequentially.
- **Raw versus optimized.** Fresh E5 further answered C after a single tool call
  (13.8 s). That latency gap is a difference in work, not scheduling. Reused benchmark
  recordings (OFF, E4, E5 optimized, E5 further) are also available; E4 answered A,
  which is incorrect.
- **Measured result.** Both fresh recordings are correct under rule-based option
  matching.
- **Avoid overclaiming.**
  - No spatial operations overlapped.
  - Natural runs vary. A later live E5 further run of the same question made
    16 model requests and 8 tool calls and answered A, which is incorrect.

### 4. Planning and Speculation (FIXTURE, deterministic)

- **Question.** A sign-reading plan with a primary branch and a fallback branch. The
  plan, the model, and the tools are scripted, with 0.3 s tool delays and 0.6 s for
  full-image OCR. Nothing here is generated by Qwen.
- **Why it is interesting.** No natural Qwen run triggered speculation, so a
  controlled fixture is the honest way to show the mechanism.
- **Intermediate findings.**
  - Planning records: backend, rollouts, stop reason, and candidate estimates.
  - Speculative tasks admitted (dashed), adopted (★), and cancelled (✕).
- **Mechanism.** Monte Carlo plan evaluation and selective speculation.
  - E5 optimized and further stop plan selection after 64 rollouts once the ranking is
    stable, where baseline and E3 run 4,000.
  - For these 2-candidate decisions the measured gate kept planning in-process, the
    right choice for such a small workload.
  - CPU-process parallelism is shown in view 6.
- **Raw versus optimized.** Compare across two scenarios.
- **Measured result.** Scenario A, where the alternative is needed (mean of 3 trials):

  | Method | Mean answer-ready s |
  |---|---:|
  | E4 fixed speculation (fastest measured) | 1.098 |
  | E5 optimized | 1.249 |
  | E5 further | 1.259 |
  | E5 baseline | 1.385 |
  | Raw | 1.672 |
  | E3 planning without speculation | 1.891 |

  The speculative methods started 2 alternative tasks and adopted 1 result.

  Scenario B is the negative control: the primary branch succeeds, so the speculative
  alternative is cancelled and wasted.

  | Method | Mean answer-ready s |
  |---|---:|
  | Raw (fastest) | 0.377 |
  | E3 | 0.541 |
  | E4 | 0.597 |
  | E5 optimized and further | 0.74 |
  | E5 baseline | 0.876 |

  View 6 shows the controlled 6-candidate, 300,000-rollout benchmark: 12.17× at 16
  warm processes (78% efficiency), with identical estimates at every process count.
  Today's verifier re-measured the same benchmark (SYNTHETIC, CPU-bound).
- **Avoid overclaiming.**
  - E5 is not faster than E4 here.
  - Speculation costs time when the alternative is not needed, and E5's selectivity did
    not avoid the wasted call.

### 5. Multi-Agent Investigation

Each tab is one successful question with 1 versus 2 workers (E5 further).

- **Question.** CountQA `countqa_0211_q2` (a count) and SparBench #974.
- **Why it is interesting.** The coordinator assigns sub-tasks, workers share the GPU
  tools, and the coordinator synthesizes the answer.
- **Intermediate findings.**
  - The coordinator's assignments.
  - Each worker's evidence.
  - The grey scheduler queue bars, where workers wait for the single SAM3 slot.
- **Mechanism.** Shared resource limits and budgets across workers.
- **1 versus 2 workers.**
  - **CountQA, contention.** Two workers spent 4.66 s waiting in the scheduler queue,
    with 15 model requests and 4 tool calls. One worker needed 7 model requests and 1
    call. Both answered 4, correct.
  - **SparBench, concurrency.** Two workers made 34 model requests and 17 tool calls,
    with 7 overlapping pairs over 309.8 s. One worker made 7 requests and 1 call in
    13.8 s. Both answered C, correct.
- **Measured result.** Additional workers create real concurrency and real
  contention, at several times the total work.
- **Avoid overclaiming.**
  - More workers is more total work, not a fixed-workload speed-up.
  - MMSI-Bench #222 with two workers answered D, but A is correct, so it is not used.
    The panel lists all three candidate attempts.

## Closing message

The runtime executes declared parallel work correctly and efficiently. The parallel
dispatch, dependency-ready hand-offs, Monte Carlo evaluation and speculation all show in
the fixed-workload and fixture demonstrations. However, the 226 natural Qwen benchmark
investigations declared no action plans and started no speculative work; their only
concurrency came from multiple workers. Exposing parallel work to the model is the open
problem.

## Evidence categories and configuration

| Demonstration | Evidence |
|---|---|
| 1 fixed | CONTROLLED PLAN + REAL TOOLS: a researcher-authored plan on real services |
| 1 adaptive, 2, 3, 5 | REAL: Qwen3-VL-8B on the PARSEC-VL runtime |
| 4 | FIXTURE |
| 6 | SYNTHETIC: CPU-bound Monte Carlo |

- **Fresh recordings** use the corrected coordinator role context: the tool-less
  coordinator no longer receives a misleading "No images are available" tool inventory.
  Reused benchmark recordings predate that fix and are labelled *reused*.
- **Spatial multiple-choice benchmarks** (MMSI, ERQA, EmbSpatial, MindCube) are scored
  here with the evaluators' rule-based option matching. With a judge configured, those
  evaluators let the LLM grade every row, and for MMSI-Bench #222 (two workers) it
  graded the prediction "D" correct against the reference "A". The original
  LLM-judged evaluation is kept under `evaluations/*__llm_judged`. All earlier suite
  evaluations of these benchmarks agreed under both paths.
- **Configuration differences from the paper:**
  - Image Search is withheld.
  - The search judge is a local Qwen3-VL-8B.
  - Qwen is served on one GPU at a 131,072-token context.

## Verification

`python scripts/verify_demo_browser.py` opens every recorded methodology of every
comparison in headless Chrome. It checks identities, metrics, timelines, evaluation
visibility, replay, theme switching, and console errors, and writes 20 screenshots to
`outputs/parsec_vl/demos/browser/screenshots/`. The last run passed 171/171 checks and
34/34 replays.

## Troubleshooting

- **"manifest is missing".** Run `python scripts/advisor_demo.py --freeze`. To
  re-record, run `python scripts/demo_record.py`, then the `--fixed`, `--speculation`,
  and `--evaluate` steps.
- **Port in use.** Add `--port 8830`. The launcher reuses a compatible Studio and never
  stops unrelated processes. To stop one, run
  `python scripts/studio_ctl.py --runs-dir outputs/parsec_vl/demos/runs stop --port 8820`.
- **Live unavailable.** `--check` names the missing service. Use recorded replay
  meanwhile. Each service runs in the foreground of its own terminal; the recordings
  used these settings:

  ```bash
  QWEN_GPUS=2 QWEN_CONTEXT_LENGTH=131072 bash scripts/service.sh qwen
  OCR_GPUS=3 bash scripts/service.sh ocr
  SAM3_GPUS=3 bash scripts/service.sh sam3
  DEPTH_GPUS=3 bash scripts/service.sh depth
  AGENT_CONFIG=configs/benchmarks/paper_tools_no_image_search.yaml bash scripts/service.sh router
  ```

  Choose GPUs that are free; check `nvidia-smi` first.
- **No browser on the host.** Copy the printed link. Over SSH, forward the port first.
