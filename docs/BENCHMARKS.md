# Downstream benchmarks in PARSEC-VL

PARSEC-VL runs the complete OpenVLHarness benchmark suite through its multi-agent
runtime, scores predictions with the official evaluators, and shows every prepared
example and recorded investigation in the Investigation Studio. This document covers
the catalog, data, task formats, evaluation rules, commands, Studio use, recorded
results, and known blockers. Generated reports live under
`outputs/parsec_vl/benchmarks/<suite-id>/` (Git-ignored).

## Benchmark catalog

`evaluation_kit/dataset/benchmark_catalog.py` is the single source of benchmark
metadata used by the CLI, the batch runner, the evaluator bridge, and the Studio. It
records each benchmark's tier, domain, task type, official split (explicit, never
parsed from the name: `ODinW13_bbox_val_qwen3` is the val split with the Qwen3 prompt
variant), answer format, evaluator, metrics, judge requirement, capabilities, source,
and license. Listing never loads a dataset or touches the network.

| Tier | Benchmarks |
|---|---|
| 1 · Table 1 (22) | Grounded perception: FSC-147 `FSC147_val`, CountQA `CountQA`, FSCD-147 `FSCD_147_bbox_val`, FSCD-LVIS `FSCD_LVIS_bbox_val`, ODinW-13-All `ODinW13_bbox_val_qwen3`. Visual search and deep research: MMSearch `MMSearch`, MMSearch-Plus `MMSearchPlus`, RealX-Bench `RealXBench`, FVQA `FVQA_test`, HLE-VL `hle`, BrowseComp-VL `BrowseCompVL`. General VQA and hallucination: RealWorldQA `RealWorldQA`, SimpleVQA `SimpleVQA`, HallusionBench `HallusionBench`, FREAK-VQA `FREAK_VQA`, FREAK-MCQ `FREAK_MCQ`, V* `VStarBench`. Spatial reasoning: MMSI-Bench `MMSIBench_wo_circular`, ERQA `ERQA`, EmbSpatial-Bench `EmbSpatialBench`, SparBench `SparBench_tiny`, MindCube `MindCubeBench_tiny_raw_qa`. |
| 2 · Extended (7) | Appendix B.5 search: MM-BrowseComp `MMBrowseComp`, VDR-Bench `VDRBench`, VisBrowse-Bench `VisBrowseBench`, InfoSeek `Infoseek_GDM_test`, Encyclopedic-VQA `EncyclopedicVQA_test`. Appendix B.4 grounding: PixmoCount `PixmoCount_val`, federated LVIS `LVIS_bbox_val_federated`. |
| 3 · Subset aliases (4) | `FVQA_test_300`, `Infoseek_GDM_test_300`, `EncyclopedicVQA_test_300`, `SimpleVQA_300`. |
| 4 · Inherited (124) | VLMEvalKit loaders (MMBench, TextVQA, DocVQA, ChartQA, MME, POPE, AMBER, …) are listed with their local data status. They are discoverable in the Studio but **not** part of the verified suite, because the paper did not evaluate them and their data was not prepared. `WorldVQA_300` is in the release but has no registered loader. |

`python scripts/parsec.py benchmarks list` prints all 157 registered datasets;
`--tier` and `--domain` filter them.

## Data preparation

The official release `uclanlp/OpenVLHarness-Evaluation-Datasets` is pinned to revision
`112b13bb35ae8c792b4252395a569711573ff09c`. `benchmarks prepare` copies the TSVs and
extracts only missing image archives into `$LMUData` (default `data/`). It never
overwrites a local TSV that differs from the release (`LOCAL_DIFFERS`) and rejects unsafe
archive members. The prepared data occupies 6.9 GB. Full SparBench (2.5 GB) and
OmniSpatial (1.7 GB) are not downloaded; the paper's Table 1 uses `SparBench_tiny`.

- CountQA and PixmoCount use the release's packaged TSV and images (CC BY 4.0 and
  ODC-BY with Flickr image licenses). The registered loaders can instead rebuild them
  from `Jayant-Sravan/CountQA` and `allenai/pixmo-count`.
- ODinW evaluation uses the release's `GLIP.zip` COCO ground truth.
- Federated LVIS is not in the release. `prepare` downloads the official
  `lvis_v1_val.json` (201 MB) and builds `LVIS_bbox_val_federated.tsv` with the
  repository script (256,352 rows, 70,139 positive), matching the script's validation
  counts. Selected rows' COCO images are fetched individually by their official
  `coco_url` when absent; all selected images were already in the release's LVIS
  folder.
- MMSearch-Plus, MM-BrowseComp, and VisBrowse-Bench are decrypted in memory by the
  loaders. Their authors ask that decrypted text not be published, and HLE's terms
  forbid redistribution. Their questions stay in local outputs only.

Readiness states: `PREPARED`, `PARTIALLY_PREPARED`, `NOT_PRESENT`,
`REQUIRES_ANNOTATIONS`, `REQUIRES_EXTERNAL_DATA`, `REQUIRES_AUTHORIZATION`,
`UNSUPPORTED`, and `LOCAL_DIFFERS`.

## Frozen example selection

`benchmarks select` freezes a suite before any inference. Candidate order is a
seeded permutation (seed 654) with stratified round-robin over each benchmark's
subtype column. Selection never depends on outcomes.

- At least five examples per benchmark. ODinW samples one image from each of its 13
  domains. SparBench samples 10 of its 20 task types, and the remaining types are
  listed as untested.
- HallusionBench selects complete `(l2-category, set_id)` sets, which keep both its
  figure groups (fAcc) and question groups (qAcc) intact. The suite has 6 questions
  in 2 complete sets.
- Multi-image benchmarks whose first five rows are single-image receive the next
  multi-image row in the same frozen order, labelled `multi_image_coverage`.
- Each example records the official sample ID, local row position, the SHA-256
  hashes of its input images, the hash of the formatted prompt, interleaving, task
  type, answer format, and group or subtype. Rows whose input cannot be materialized
  are excluded in frozen order with the reason recorded. No row in suite `bm654` was
  excluded.
- Every candidate must produce an official prompt from its public projection that is
  identical to the prompt built from the complete row. That check proves no
  label-bearing column feeds the prompt.

These are development and coverage examples, not held-out performance evidence. The
historical held-out FSC-147 evaluation remains in
[PERFORMANCE_OPTIMIZATION.md](PERFORMANCE_OPTIMIZATION.md).

## Runtime integration

`scripts/run_studio_dataset_task.py` builds the task contract from a public-column
allowlist: index, question, images, options, hint, and the fields the loader's own
prompt builder needs, such as ODinW's category list or ERQA's visual indices. The
contract preserves the official `build_prompt` output, its interleaving and its
image order (`input_image_1…N`). It carries the answer format, evaluation protocol
and eligible capabilities. Labels, accepted-answer lists, explanations,
annotations, and group metadata never enter the runtime, run manifests, event
streams, or tool inputs. A run refuses to start when the rebuilt prompt hash differs
from the frozen identity.

The coordinator receives the benchmark's own output instructions and synthesizes the
final answer. Worker and coordinator labels in the Studio follow the task: count,
selected option, detection findings, findings, spatial hypothesis, or answer. The
scheduler, Monte Carlo planning, speculation, budgets, and E5 profiles are unchanged.
No benchmark prompt mentions plans, and no plan is generated by the controller.

Tool profile: every benchmark uses
[`configs/benchmarks/paper_tools_no_image_search.yaml`](../configs/benchmarks/paper_tools_no_image_search.yaml),
the paper's single nine-capability toolset minus Image Search. Serper Lens needs a
public image URL, and this host has no tunnel. The user approved a tunnel, but
installing `cloudflared` was blocked, so the user chose to run without image search.
[`paper_tools.yaml`](../configs/benchmarks/paper_tools.yaml) is the complete
nine-tool profile for hosts with a public image host.

Generated Python code runs in a bubblewrap sandbox (`OPENVLHARNESS_PYTHON_SANDBOX=required`).
The interpreter and system are read-only, and the repository, home, data, outputs,
`.env`, and network are absent. A private `/tmp`, a 4 GB address-space limit, and the
executor timeout also apply. Without bubblewrap the coding tool is removed, never run
unsandboxed. Code generation's nested model request is charged to the actor's
model-request budget before dispatch. If that budget is exhausted, the tool-call
charge is refunded and the call is denied.

## Evaluation

`benchmarks evaluate` passes each example's actual final run — the last attempt that
reached a final state — to the dataset's registered `evaluate()`. Failed, timed-out,
and budget-exhausted investigations count as failed predictions. The runner never
selects the best worker. Detection sidecars hold only original-image tool proposals
and are kept separate from the coordinator's final boxes.

- Metrics are subset diagnostics on the selected rows. The detection evaluators limit
  ground truth to the evaluated images or pairs. ODinW reports per-domain AP and a
  sampled-domain mean, not the 13-domain benchmark score.
- HallusionBench is scored only over complete groups.
- Judges use `configs/benchmarks/judge_local_qwen.yaml`, a local Qwen3-VL-8B-Instruct
  with no paid API. The paper used this model for SimpleVQA and FREAK-VQA and as the
  option and yes/no extractor. On MMSearch, MMSearch-Plus, RealX-Bench, FVQA, HLE-VL,
  BrowseComp-VL, and the appendix search benchmarks, the paper used GPT-4o. Every
  summary records `judge_model`, the configuration and its hash, and
  `judge_matches_paper`.
- `--publish-studio` binds each row's result to the run ID, prompt hash, and
  prediction hash in the evaluator-only store `runs/.references/`. The Studio shows it
  only to evaluators, only after the run is terminal, and only at replay positions
  after the answer.

## Commands

```bash
python scripts/parsec.py benchmarks list [--tier TABLE1|EXTENDED|SUBSET|INHERITED] [--json]
python scripts/parsec.py benchmarks status [--suite-id bm654]
python scripts/parsec.py benchmarks prepare --suite all [--download]
python scripts/parsec.py benchmarks readiness          # one real call per capability (2 paid search calls)
python scripts/parsec.py benchmarks select --suite all --suite-id bm654 --seed 654 --search-call-cap 1500
python scripts/parsec.py benchmarks inspect --dataset FSCD_147_bbox_val --row 922
python scripts/parsec.py benchmarks run --suite-id bm654 [--dataset RealWorldQA] [--max-runs N]
python scripts/parsec.py benchmarks run-one --dataset MMSIBench_wo_circular --row 222 --num-agents 2 \
    --tool-scheduler e5 --performance-profile further --agent-config configs/benchmarks/paper_tools_no_image_search.yaml
python scripts/parsec.py benchmarks evaluate --suite-id bm654 --publish-studio
python scripts/parsec.py benchmarks report --suite-id bm654 [--extra-suite bm654w2]
python scripts/run_studio_dataset_task.py --dataset FSC147_val --row 0 --inspect-only
python scripts/studio_ctl.py --runs-dir outputs/parsec_vl/benchmarks/bm654/runs ensure --open
python scripts/benchmark_demo.py                       # advisor demo: offline replay links
python scripts/verify_benchmark_browser.py --suite-id bm654   # --jobs N Chrome shards (default 4)
```

`run` resumes: examples in a final state are skipped. A changed agent or
multi-agent configuration, or a changed frozen selection, is refused and requires a
new suite ID. Each example runs in its own subprocess with a 900 s wall clock.
Infrastructure errors get at most one recorded retry; wrong answers are never
retried. Before each launch, the runner compares the suite's paid-search cap with
the calls recorded in its runs. If the remaining allowance is smaller than one run's
maximum, the example is marked `BLOCKED_BY_AUTHORIZATION`. Example states are
`READY`, `RUNNING`, `COMPLETED`, `FAILED`, `TIMED_OUT`, `BUDGET_EXHAUSTED`,
`BLOCKED_BY_SERVICE`, `BLOCKED_BY_DATA`, and `BLOCKED_BY_AUTHORIZATION`. Every attempt
stays in `<dataset>/status.json`.

## Investigation Studio

- **Benchmark explorer** groups benchmarks into six domains and shows coverage
  counts. Each benchmark lists its paginated examples with official ID, row, subtype,
  image count, state ("Ready — not yet executed" until a run exists) and recorded
  runs. An example's preview shows the public prompt, options, and every input image
  in order, with ground truth sealed. The panel generates a launch command for the
  selected benchmark, row, worker count, scheduler, E5 profile, memory, peer
  communication, and coordinator updates. Inputs are validated against the catalog,
  and the browser never executes the command.
- **Run history and comparison** filters by benchmark, domain, task type, status,
  worker count, and scheduler. It compares only runs of the same benchmark: final
  answers, answer-ready and drained latency, model requests, tool calls, and plans.
- **Input images and visual evidence** shows numbered thumbnails, a zoom-and-pan
  detail view, and toggles for final predicted boxes, the tool detections recorded on
  that original image, and evaluator-authorized reference boxes. It shows displayed
  and total counts, and per-image tool evidence (grounding, OCR, depth, crops,
  camera). Tool boxes are drawn only on the original image they were requested on;
  crop-local results stay in the tool evidence.
- **Search and webpage evidence** lists each recorded query or visited URL, the
  sources as returned by the provider (validated `http(s)` links), and the
  auxiliary-model summary, labelled as model-generated rather than a source.
  Degraded or failed calls are shown as such.
- **Answer strip**: the official per-row result and subset metrics appear only to
  evaluators, after completion. Rapid switching between runs or benchmarks discards
  stale responses.
- The PARSEC panel states "No multi-action plan declared during this investigation"
  when a model declared none.

## Recorded results (suite `bm654`)

Configuration: Qwen3-VL-8B-Instruct served on one L40S GPU at a 131,072-token
context. GPU 1, and at times GPU 0, were occupied by another user's jobs, so the
documented two-GPU, 168k deployment was unavailable. Each run used one worker, E5
with the further profile, optional memory on, coordinator updates on, and the
8-tool paper profile with sandboxed coding. Budgets are those of
`configs/multi_agent.yaml`: 12 tool calls and 20 model requests per worker, 8 for
the coordinator, and global caps of 40 and 80. Runs executed one at a time.

| | Selected | Real runs completed | Failed or timed out | Blocked | Evaluated |
|---|---:|---:|---:|---:|---:|
| Table 1 (22 benchmarks) | 125 | 125 | 0 | 0 | 22 of 22 benchmarks |
| Extended (7) | 37 | 37 | 0 | 0 | 7 of 7 |
| Subset aliases (4) | 20 | 20 | 0 | 0 | 4 of 4 |
| **Total** | **182** | **182** | **0** | **0** | **33 of 33** |

These 182 selections are 181 distinct official questions: `fvqa_test_1497` is in
both FVQA and FVQA-300. The suite recorded 213 paid search calls against its cap of
1,500. The readiness probe made 2 more, and the two-worker and comparison suites
are reported separately. `outputs/parsec_vl/benchmarks/bm654/REPORT.md` holds the
full coverage matrix, the per-benchmark quality and behavior table, and the
figures.

### Official subset diagnostics

Each score comes from the benchmark's own evaluator, applied to its 5–13 selected
rows, and labels follow each evaluator's own metric names. These numbers are not
comparable with Table 1, and they are not comparable across benchmarks. "Judge" is
the judge or extractor actually used; "paper" marks where the paper used GPT-4o
instead.

| Benchmark | Rows | Observed (subset) | Judge or extractor |
|---|---:|---|---|
| FSC-147 | 5 | MAE 9.8, RMSE 13.3, exact 0/5 | rule-based |
| CountQA | 5 | accuracy 60%, RA@5% 60% | rule-based |
| FSCD-147 | 5 | AP 17.5, AP50 24.6 | rule-based (tool scores as confidence) |
| FSCD-LVIS | 5 | AP 22.7, AP50 31.4 | rule-based |
| ODinW-13-All | 13 (1 per domain) | sampled-domain mean AP 56.2 (not the 13-domain benchmark AP) | rule-based |
| MMSearch | 5 | judged accuracy 0.4, F1 0.4 | local Qwen (paper: GPT-4o) |
| MMSearch-Plus | 6 | judged accuracy 0.0 | local Qwen (paper: GPT-4o) |
| RealX-Bench | 5 | judged accuracy 0.2 | local Qwen (paper: GPT-4o) |
| FVQA | 5 | 0.2 | local Qwen (paper: GPT-4o) |
| HLE-VL | 5 | 0.0 | local Qwen (paper: GPT-4o) |
| BrowseComp-VL | 5 | 2/5 correct | local Qwen (paper: GPT-4o) |
| RealWorldQA | 5 | 5/5 | option parser + Qwen fallback |
| SimpleVQA | 5 | 0.2 | local Qwen (as in paper) |
| HallusionBench | 6 (2 complete sets) | aAcc 50, fAcc 50, qAcc 0 | yes/no parser + Qwen fallback |
| FREAK-VQA | 5 | 20% | local Qwen (as in paper) |
| FREAK-MCQ | 5 | 40% | option parser + Qwen fallback |
| V* | 5 | 0.6 | option parser + Qwen fallback |
| MMSI-Bench | 5 | 20% | option parser |
| ERQA | 5 | 60% | option parser |
| EmbSpatial-Bench | 5 | 80% | option parser |
| SparBench | 10 (10 of 20 task types) | overall 57 (task accuracy and MRA) | rule-based |
| MindCube | 5 | 40% | option parser |
| MM-BrowseComp | 6 | 16.7% | local Qwen (paper: GPT-4o) |
| VDR-Bench | 5 | judged accuracy 0.0 | local Qwen (paper: GPT-4o) |
| VisBrowse-Bench | 6 | 2/6 correct | local Qwen (paper: GPT-4o) |
| InfoSeek | 5 | 0.6 | local Qwen (paper: GPT-4o) |
| Encyclopedic-VQA | 5 | 0.2 | local Qwen (paper: GPT-4o) |
| PixmoCount | 5 | exact 5/5 | rule-based |
| LVIS federated (3 positive, 2 verified-absent) | 5 | AP 21.8 | rule-based; both absent queries correctly answered with no boxes |
| FVQA-300 / InfoSeek-300 / Enc-VQA-300 / SimpleVQA-300 | 5 each | 0.4 / 0.0 / 0.2 / 20% | local Qwen |

### Runtime behavior across domains (182 single-worker runs)

| Domain | Runs | Mean tool calls | Mean model requests | Median answer-ready s | Runs with ≥2 capabilities | Multi-image runs | Capabilities used (physical calls) |
|---|---:|---:|---:|---:|---:|---:|---|
| Grounded perception | 43 | 1.42 | 7.4 | 19.1 | 2 | 0 | grounding 57, zoom 2, coding 1, text search 1 |
| Visual search and deep research | 73 | 3.01 | 9.2 | 34.4 | 44 | 3 | text search 127, webpage visit 51, grounding 26, zoom 7, OCR 6, coding 3 |
| General VQA and hallucination | 36 | 2.28 | 8.3 | 18.5 | 16 | 0 | grounding 38, text search 23, webpage visit 11, zoom 6, OCR 2, depth 1, coding 1 |
| Spatial reasoning | 30 | 2.43 | 8.5 | 15.6 | 11 | 17 | coding 31, grounding 20, depth 11, camera trajectory 6, zoom 5 |

Findings:

- **No action plans in any domain.** Across all 226 real runs (the main suite, 12
  two-worker runs, and 32 policy-comparison runs), the model declared no
  multi-action plan. It never issued more than one tool call in a turn
  (`multi_call_turns = 0`) and admitted no speculative task. Single-worker ideal
  available parallelism was 1.0 in all 182 runs. The earlier FSC-147 result was
  therefore not specific to counting: search and spatial tasks used more tools and
  more capabilities, but always one dependent call per turn. Search was always
  search, then select a source, then visit the page. Spatial was often grounding or
  depth, then sandboxed coding over the bindings.
- **Parallelism appeared only across workers.** Every overlapping tool interval
  came from the two-worker suite `bm654w2`. Remote search I/O overlapped between
  workers: 10 overlapping pairs on the two MMSearch runs. Local GPU tools
  serialized, because SAM3 has a capacity of 1, with scheduler queue waits of
  1.6–16 s per run.
- **The coordinator overrode its worker once.** The tool-less coordinator receives
  the image-memory notice "No images are available…". On FSC-147 row 1151 the
  worker's grounded count of 22 matched the reference, but the coordinator judged
  it unverifiable and answered 0. That is 1 of 41 runs audited at that point, and
  the notice appeared in all of them. These suites were recorded before the fix and
  are kept unchanged. Since then a tool-less coordinator no longer receives the
  tool-call image inventory, and its system prompt says that missing images in its
  own context are not evidence against workers' grounded findings. Runs recorded
  after the fix (the advisor demonstrations) use it; no suite has been re-run.
- **LLM grading of spatial multiple choice.** With a judge configured, the MMSI,
  ERQA, EmbSpatial and MindCube evaluators let the LLM grade every row. All suites
  above give identical scores under rule-based option matching, but in a later
  two-worker MMSI-Bench #222 run the judge graded "D" correct against the reference
  "A". The advisor demonstrations therefore score these four benchmarks rule-based.
- **Heavy-tailed latency.** One SparBench run took 566 s, inside the 900 s limit.
  Means are reported with standard deviations, medians above.

### Matched policy comparison

Eight frozen examples, two per domain, ran under OFF, E4, E5-optimized, and
E5-further, interleaved per example, with identical inputs, model, profile, and
budgets ([COMPARISON.md](../outputs/parsec_vl/benchmarks/comparison/COMPARISON.md)).

| Policy | Mean answer-ready s | Median s | Paired Δ vs OFF s | Mean model requests | Mean tool calls | Plans | Same request and tool counts as OFF |
|---|---:|---:|---:|---:|---:|---:|---:|
| OFF | 56.3 | 23.2 | 0 | 9.9 | 3.4 | 0 | 8/8 |
| E4 (further) | 60.7 | 34.6 | +4.4 | 9.4 | 3.4 | 0 | 3/8 |
| E5 optimized | 45.0 | 35.3 | −11.3 | 9.1 | 3.1 | 0 | 2/8 |
| E5 further | 39.9 | 22.3 | −16.4 | 7.9 | 1.9 | 0 | 3/8 |

No policy received a plan, and most examples followed different model trajectories
under different policies. The latency differences therefore reflect fewer or more
model and tool calls in sampled trajectories, not scheduler speedup. With eight
examples none of them is statistically meaningful.

## Known blockers and differences from the paper

- **Image Search is withheld** on every benchmark: no public image host is
  reachable, and the `cloudflared` download was blocked by the session's permission
  policy. Visual search benchmarks therefore ran without reverse image search, which
  plausibly lowers their scores.
- **Judging:** a local Qwen3-VL-8B-Instruct replaced GPT-4o on the search and
  deep-research benchmarks. That configuration is an alternative and is labelled in
  every summary.
- **Deployment:** Qwen runs on one GPU at a 131,072-token context; the documented
  setup is two GPUs at 168,000. The agent profile's context limit matches.
- **Scope:** ODinW samples 1 image in each of 13 domains, SparBench 10 of 20 task
  types, and HallusionBench 2 complete sets. Every score is a subset diagnostic.
- **Inherited loaders:** the 124 Tier 4 loaders are inventoried, not prepared, run,
  or verified. A download probe on 2026-12-01 (`outputs/parsec_vl/benchmarks/_tier4_probe.json`,
  no data fetched) found the following:
  - **Expired certificate (48 loaders):** these point at `opencompass.openxlab.space`, whose
    TLS certificate expired on 2026-04-16. This covers the spec's examples MMBench, TextVQA,
    DocVQA, ChartQA, MME and POPE. Certificate verification was not disabled to work around it.
  - **No download URL (38 loaders):** they have no registered URL.
  - **Hugging Face (38 loaders):** these use Hugging Face URLs and would each need sizing and
    approval. AMBER alone is a single 6.2 GB TSV.
- **WorldVQA_300** has release data but no loader.
- The full SparBench and OmniSpatial archives were not downloaded.

## Verification

Browser verification (headless Chrome, `python scripts/verify_benchmark_browser.py`).
It loads `.env` itself, refuses to start when a dataset preview fails (for example
when `LMUData` is unset), and splits the benchmarks across `--jobs` Chrome instances.
Each shard adds one catalog-load check, which is why the totals below exceed the
earlier single-instance counts (3,338 and 247). bm654 takes about 3.5 minutes with 4
shards.

| Suite | Benchmarks | Examples verified | Runs verified | Checks |
|---|---:|---:|---:|---:|
| `bm654` | 33 | 182 / 182 | 182 / 182 | 3,341 / 3,341 (4 shards) |
| `bm654w2` | 6 | 12 / 12 | 12 / 12 | 249 / 249 (3 shards) |
| Retained Studio suites (`scripts/verify_studio_browser.py` with the archived performance trace) | — | — | — | 351 / 351 |
| Advisor demonstrations, Advisor View with animated framework and 2 live runs (`scripts/verify_demo_browser.py --live-fixture --real-live`) | 5 demos + extra | — | — | 313 / 313 |
| Advisor demonstrations, Technical View (same command; 34 methodology replays) | 5 demos | — | 34 / 34 | 169 / 169 |

Every selected example is checked through the explorer for discoverability, its
official sample ID, ordered images, prompt identity and format, the launch command,
sealed ground truth, and console errors. Every final run is checked in the run
view. It must show the right benchmark and example, the actual final answer, the
ordered gallery, and search sources and fetched URLs matching the recorded calls.
The story and PARSEC panels must render, and evaluator release and the official
result must appear. Early replay must seal the answer, reference, and overlays.
For box benchmarks, the drawn reference boxes must equal the authorized reference
count. One completed run per benchmark is also opened as a viewer to confirm the
reference is denied. Rapid switching across runs of five benchmarks, and across
benchmarks in the explorer, keeps only the last selection. The explorer must not
scroll horizontally at phone width. Per-example records are in
`outputs/parsec_vl/benchmarks/<suite>/browser/browser-benchmark-report.json`.

Screenshots of real runs, none of them fixtures, are in
`outputs/parsec_vl/benchmarks/bm654/browser/screenshots/`:

- 01 explorer, 02 grounded-perception selection
- 03 counting, 04 single-category detection, 05 dense FSCD-LVIS, 06 ODinW multi-category
- 07 search sources, 08 multi-image MMSearch-Plus
- 09 multiple-choice VQA, 10 yes/no hallucination, 11 free-form VQA
- 12 multi-image spatial, 13 depth or camera evidence, 14 PARSEC Gantt timeline
- 16 benchmark-specific evaluation, 17 reference sealed before completion,
  18 authorized reference after completion
- 19 light theme, 20 dark theme, 21 phone width

No screenshot 15 exists: no real run executed a model-declared plan, so there is
no real plan DAG to show. The Studio states this in the PARSEC panel.

## Integration into the `icaps_27` branch

The suite was built and run on `proj654`. Both `proj654` and `icaps_27` branch from
`17fcdb1`. `icaps_27` adds the ICAPS conditional-scheduling research and an earlier,
fixture-level downstream pass (`docs/DOWNSTREAM_TASKS.md`). The two lines were merged
without committing (`git merge --no-commit proj654`) as follows:

- **Conflicting files:** `proj654` superseded the earlier downstream pass in all 13, so
  its version was taken.
- **`scripts/parsec.py`:** combines `proj654`'s `benchmarks`/`datasets` passthrough with
  `icaps_27`'s `research {headroom,recovery,publication,final,continuation}` routing.

### Does the merged runtime still match the recorded runs?

`icaps_27` also modifies these runtime files:

- `multi_agent/budget.py`, plus the new `multi_agent/obligations.py`
- `parsec_vl/scheduler.py`, `parsec_vl/resources.py`, `parsec_vl/harness.py`, `parsec_vl/montecarlo.py`

The additions are tool-obligation contracts and contingent execution. They take effect
only after a caller registers a contract (`BudgetManager.begin_tool_contract`).
Benchmark runs never do. For tasks without a contract:

- `BudgetManager.reserve` and `settle` behave as before.
- The scheduler's dispatch refactor (`_start`) keeps the same state transitions.

The recorded `bm654` runs therefore stand for the merged source's default path.

### Real smoke on the merged source (suite `icaps27m`)

Services were restarted on the authorized GPUs: Qwen on GPU 2 at 131,072 tokens;
OCR, SAM3 and depth on GPU 3. The existing tool router on port 18101 was reused.
Capability readiness matched the `bm654` freeze: eight capabilities healthy, and
image search blocked (no public image host).

One example per domain was frozen with seed 654. All four are the same official
samples, with identical prompt hashes, as in `bm654`. The configuration was also the
same: one worker, E5 `further`, and `paper_tools_no_image_search`.

| Benchmark | Sample | `bm654` answer (ready s) | `icaps27m` answer (ready s) | Official subset result (`icaps27m`) |
|---|---|---|---|---|
| FSCD-147 | `val_923_1` | `[[]]` (74.7) | 108 boxes (125.6) | AP 30.7, AP50 67.6 |
| MMSearch | `anime_3` | Skull Knight JSON (84.5) | "near Exit 2 of the Shibuya station" (93.8), 9 search calls | judged correct (local Qwen judge) |
| RealWorldQA | `212` | C (28.7) | A (18.6) | incorrect |
| MMSI-Bench (6 images) | `222` | C (35.6) | A (55.0) | correct |

All four completed and were evaluated and published to the evaluator-only store.
The answers differ between suites because Qwen samples its trajectories. These
pairs show that the merged runtime works end to end. They are not a speedup or
quality comparison.

### Re-verification on the merged source

- **Browser suites:** `bm654` passed 3,341/3,341 checks (182/182 examples, 182/182
  runs). `bm654w2` passed 250/250 and `icaps27m` passed 102/102. The earlier
  `proj654`-source reports are preserved in `bm654/browser_proj654/` and
  `bm654w2/browser_proj654/`.
- **Browser timing fix:** the first `bm654` attempt failed five preview checks for MMSI
  row 222. The first preview of a dataset parses its table, which takes 13 s alone
  for the 1 GB MMSI TSV and more while three other shards parse theirs. The Studio
  caches only six tables. `studio_benchmark_browser.mjs` now allows 120 s for the
  first preview of each dataset; later previews keep the 30 s limit.
- **Logs:** quick and full verifier logs are
  `outputs/parsec_vl/benchmarks/verify_{quick,full}_icaps27_merge.log`.
