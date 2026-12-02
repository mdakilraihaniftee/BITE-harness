# PARSEC-VL downstream benchmark integration

> **Superseded.** This records the earlier fixture-level pass. The current multi-benchmark
> integration, with 182 real investigations across 33 benchmarks, is in [BENCHMARKS.md](BENCHMARKS.md).

## Starting point and coverage

The active checkout was `icaps_27`. Both it and `proj654` pointed to
`17fcdb1ea70a2d2eac12cc3f6b6a9f32b17e6f02`. Existing research artifacts and
the user-provided research brief remained in place. The environment used Python
3.11.2, Node 24, Chrome, and already-running local Qwen3-VL-8B, tool-router,
SAM3, OCR, and Depth Anything endpoints. All five HTTP probes returned 200.
The dataset root was the repository's Git-ignored `data/`. FSC-147 validation
was initially the only locally prepared split. The integration added the
official 4.21 MB FSCD-147 validation TSV after verifying the registered checksum.
Both splits reuse the existing image directory and resolve 1,286 rows each.

The machine-readable [benchmark inventory and coverage record](../outputs/parsec_vl/downstream/coverage.json)
records all 157 identifiers, including 22 main-paper entries, five extended
search appendix entries, 45 additional splits and variants, and 85 inherited
entries without verified support. Of these, 155 lacked a local TSV at the
end of the work. The source for the 22-entry count and four domains is
[OpenVLHarness Table 1 and Appendix D](https://arxiv.org/html/2610.26860v1#S3.T1).
The [dataset release card](https://huggingface.co/datasets/uclanlp/OpenVLHarness-Evaluation-Datasets)
lists original terms and archive locations. For example, RealWorldQA is 184 MB,
ERQA is 122 MB, and MMSI-Bench is 1.06 GB in the release. The integration did
not require these archives for offline runtime verification.

| Main dataset | Domain | Local status and recorded evidence |
|---|---|---|
| `FSC147_val` | Perception | Prepared. Public input, fixture, real execution, official subset evaluation, and Studio verified. |
| `CountQA` | Perception | Missing local TSV and images. |
| `FSCD_147_bbox_val` | Perception | Prepared. Public input, fixture, real execution, official subset evaluation, and Studio verified. One real E5 timeout. |
| `FSCD_LVIS_bbox_val` | Perception | Missing TSV and LVIS images. |
| `ODinW13_bbox_val_qwen3` | Perception | Multi-category fixture and Studio verified. Official TSV, images and GLIP annotations missing. |
| `MMSearch` | Search | Public-prompt fixture. Official TSV, query images, and authorized full search/judge services unverified. |
| `MMSearchPlus` | Search | Missing release TSV and images. Search and judge readiness unverified. |
| `RealXBench` | Search | Missing release TSV and images. Search and judge readiness unverified. |
| `FVQA_test` | Search | Missing release TSV and images. Search and judge readiness unverified. |
| `hle` | Search | Missing release TSV and images. Original access terms and a configured judge apply. |
| `BrowseCompVL` | Search | Public-prompt fixture. Official TSV, images, and authorized search/judge services unverified. |
| `RealWorldQA` | VQA | Multiple-choice fixture and Studio verified. Official embedded-image TSV missing. |
| `SimpleVQA` | VQA | Open-ended fixture and Studio verified. Official TSV and image archive missing. Judge unverified. |
| `HallusionBench` | VQA | Yes/no fixture. Official embedded-image TSV missing. The grouped score requires the full split in the adapter. |
| `FREAK_VQA` | VQA | Missing TSV and images. Judge unverified. |
| `FREAK_MCQ` | VQA | Missing TSV and images. |
| `VStarBench` | VQA | Fine-detail multiple-choice fixture. Official embedded-image TSV missing. |
| `MMSIBench_wo_circular` | Spatial | Two ordered images exercised by fixture and verified in Studio. Official embedded-image TSV missing. |
| `ERQA` | Spatial | Interleaving contract tested. Official embedded-image TSV missing. |
| `EmbSpatialBench` | Spatial | Single-view spatial fixture. Official embedded-image TSV missing. |
| `SparBench_tiny` | Spatial | Missing embedded-image TSV. The adapter dispatches to the native mixed-task evaluator. |
| `MindCubeBench_tiny_raw_qa` | Spatial | Missing TSV and MindCube images. |

All 22 main-paper entries passed a deterministic prompt-builder and runtime fixture. The table highlights where additional checks establish local or browser readiness.

The appendix entries are `MMBrowseComp`, `VDRBench`, `VisBrowseBench`,
`Infoseek_GDM_test`, and `EncyclopedicVQA_test`. Their local datasets are
missing. The inventory also includes the requested 300-row subsets, PixmoCount,
LVIS box and mask variants, ODinW variants, and inherited splits such as
`TextVQA_VAL`, `DocVQA_VAL`, and `ChartQA_TEST`. TextVQA and ChartQA were
exercised with synthetic inputs through their registered prompt builders. The
full list, split names, loader identity, metadata, and status are in the
inventory rather than inferred from the presence of an evaluator class.

## Runtime, evaluator, and Studio

- The runner builds the official prompt from a public row projection. It
  preserves mixed text and image order, options, and loader-specific public
  fields such as ERQA visual indices. It supports local images and embedded
  data, and uses the existing input normalizer for remote images at run time.
  Model requests share the same resolved remote image bytes. Preview reads
  locally and shows a placeholder for remote images.
- Public dataset runs record split, position, stable index, dataset-table
  checksum when available, and a fingerprint of the ordered public prompt.
  The coordinator receives the official output instructions, and the adapter
  preserves text, choice, count, JSON boxes, and other structured predictions.
  Existing PARSEC modes, profiles, budgets, and scheduler settings are forwarded
  by the runner. There is no dataset-name-based planner or tool forcing.
- The existing Python execution subprocess can read local files with its
  process permissions. Dataset-run factories remove local coding capability to
  keep the prepared tables and annotations outside the model's tool access.
  The original custom-inference runtime still offers the coding capability.
  A filesystem-isolated coding backend would be needed to run benchmark coding
  against protected annotations.
- Evaluation loads the official row again after terminal status, verifies its
  identity against the public recording, exports in the registered evaluation
  format, and invokes `dataset.evaluate`. The adapter rejects repeated row
  predictions, labels subset scope, and records missing judges and evaluator
  failures. Detection sidecars include only original-view proposals for
  single-image evaluations. Crop-local proposals are still recorded in traces.
  Judge-based evaluations require an explicit configured judge.
  `--publish-studio` copies the labeled evaluation summary into the
  evaluator-only store and binds it to the public prompt and prediction hashes.
  The official FSCD result was published and tested with evaluator and viewer access.
- Studio adds a local dataset catalog and preview, stable-index selection,
  shell launch commands, typed run headers, an ordered image gallery, and
  predicted-box overlays on supported single-image grounding outputs.
  Authorized FSCD annotations can overlay the matching image. Early replay
  hides predictions and evaluator overlays until the answer event. A viewer
  cannot open evaluator labels. Studio retains the existing tool evidence,
  dependency DAG, execution timeline, and run configuration views. Search
  results and measured depth or camera artifacts require a recorded tool call.

### Capability readiness

| Capability | Configured implementation | Evidence in this work |
|---|---|---|
| Grounding | SAM3 | Health probe and four actual grounding calls across the real smoke attempts |
| OCR | PaddleOCR | Health probe, plus deterministic OCR transport exercised on the actual Zoom crop in Studio |
| Depth | Depth Anything 3 | Service health probe and retained regression checks |
| Camera trajectory | Camera-pose capability on the Depth Anything service | Configured, with no downstream camera invocation recorded |
| Zoom | Built-in crop tool | Executed in the scripted sign fixture with recorded crop provenance |
| Text search | Serper text search | Configured search profile, with provider execution unverified |
| Reverse image search | Serper image search | Configured search profile, with provider execution unverified |
| Webpage visit | Serper-backed page inspection and extraction | Configured search profile, with provider execution unverified |
| Coding | Python Coding Agent and local executor | Retained for custom inference. Dataset runs exclude it while local annotations share process filesystem permissions. |

## Real runs and measured outcomes

The [frozen smoke manifest](../outputs/parsec_vl/downstream/real_smoke/manifest.json)
used one worker and capped each arm at seven model requests, three tool calls,
and 80 seconds. No additional model services were started. The same prepared
row was used between modes. None of the four attempts declared a plan.
Each recorded one physical call to `Visual_Grounding_Tool`, five model-request
starts, and zero overlapping physical tool intervals.

| Dataset and index | Mode | Prediction | Answer-ready / drained | Official evaluator on the one-row subset |
|---|---|---|---:|---|
| FSC-147 `0` | E5 further | `14` | 6.355 s / 6.356 s | 0% exact, MAE 1 |
| FSC-147 `0` | OFF | `14` | 5.305 s / 5.306 s | 0% exact, MAE 1 |
| FSCD-147 `val_1_1` | E5 further | Unavailable | 80 s timeout / unavailable | No terminal prediction |
| FSCD-147 `val_1_1` | OFF | `[[]]` | 51.162 s / 51.163 s | AP, AP50 and AP75 all 0 |

The timed-out trace contains a completed grounding call and an unfinished
coordinator synthesis request. The counting pair is one matched observation.
No cross-domain speedup or quality result is established. The [raw summary](../outputs/parsec_vl/downstream/real_smoke/results.json)
has the actual questions, model tokens, and output locations, and the
[run directory](../outputs/parsec_vl/downstream/real_smoke/runs) retains all four
traces. Historical FSC-147 evidence remains in the
[performance report](PERFORMANCE_OPTIMIZATION.md).

## Deterministic demonstrations and browser evidence

The [demo ledger](../outputs/parsec_vl/downstream/all_main_final/demo.json) contains
24 synthetic benchmark-prompt runs covering all 22 main-paper benchmarks
and two inherited tasks, one scripted OCR/grounding/Zoom plan, and
one scripted run of a real FSC-147 row submitted to its official evaluator.
ERQA and MindCube both retained the sequence text, image, text, image, text.
The FSC-147 fixture intentionally predicts `0`; the official evaluator
reported MAE 13 on that one row. The scripted sign plan produced `EXIT 42`
with four physical fixture calls, one declared plan and one overlapping pair.
The fixture model and service responses are controlled evidence for the
runtime and UI.

The [downstream Chrome report](../outputs/parsec_vl/downstream/all_main_final/browser_verified/browser-downstream-report.json)
recorded 26 passing checks. Representative screenshots are linked below.

- [Dataset catalog and public preview](../outputs/parsec_vl/downstream/all_main_final/browser_verified/dataset-catalog.png)
- [Counting answer](../outputs/parsec_vl/downstream/all_main_final/browser_verified/counting-investigation.png)
- [Predicted grounding boxes](../outputs/parsec_vl/downstream/all_main_final/browser_verified/grounding-predictions.png)
- [Evaluator-authorized grounding](../outputs/parsec_vl/downstream/all_main_final/browser_verified/grounding-authorized-evaluation.png)
- [Multi-category detections](../outputs/parsec_vl/downstream/all_main_final/browser_verified/multi-category-detection.png)
- [Multiple-choice answer](../outputs/parsec_vl/downstream/all_main_final/browser_verified/multiple-choice-vqa.png)
- [Open-ended answer in dark mode](../outputs/parsec_vl/downstream/all_main_final/browser_verified/open-ended-vqa.png)
- [Multi-image spatial views](../outputs/parsec_vl/downstream/all_main_final/browser_verified/multi-image-spatial.png)
- [OCR dependency plan and timeline](../outputs/parsec_vl/downstream/all_main_final/browser_verified/parallel-execution-timeline.png)
- [OCR transcription and its crop](../outputs/parsec_vl/downstream/all_main_final/browser_verified/ocr-crop-evidence.png)
- [Missing search dataset state](../outputs/parsec_vl/downstream/all_main_final/browser_verified/search-data-unavailable.png)

All screenshot runs are deterministic fixtures. The catalog previews the
actual prepared FSC-147 input. Search-provider evidence, camera trajectories,
additional real OCR/depth calls, and official multi-image or mask evaluation
remain unverified in this downstream study.

## Verification

All 27 full-verifier stages passed. The Python regression suite recorded 878 passing tests and 451 passing
subtests, with zero failures or skips. The retained browser suites with the
archived performance trace passed 351 checks across their original execution
and the rerun of the 92-check replay matrix. The original replay matrix exposed
a legacy display regression, which the rerun verified after correction. The
dedicated downstream browser recheck passed 26.
The evaluator authorization tests included an altered prompt identity and
refused to associate the saved score with that run. The source distribution
and wheel built, and an offline wheel install resolved the dataset catalog,
evaluation adapter, and Studio from the installed package.

- [Full verification report](../outputs/parsec_vl/verification/20261130T074139Z_zafvneaz/SUMMARY.md)
- [Python verification output](../outputs/parsec_vl/verification/20261130T074139Z_zafvneaz/04_full_retained_tests.log)
- [Retained Chrome suite results](../outputs/parsec_vl/verification/20261130T074619Z_wwsczkr8/browser_counts.json)
- [Corrected retained replay matrix](../outputs/parsec_vl/downstream/retained_matrix_recheck/browser-matrix-report.json)
- [Final package checksums](../outputs/parsec_vl/downstream/delivery/SHA256SUMS)

## Reproduction

Run discovery, local preparation checks, and public inspection from the
checkout root.

```bash
.venv/bin/python scripts/parsec.py datasets list
.venv/bin/python scripts/parsec.py datasets status --json
.venv/bin/python scripts/parsec.py datasets prepare --dataset FSC147_val
.venv/bin/python scripts/parsec.py datasets inspect --dataset FSCD_147_bbox_val --row 0
.venv/bin/python scripts/parsec.py datasets demo --out outputs/parsec_vl/downstream/reproduction
.venv/bin/python scripts/verify_downstream_browser.py \
  --runs outputs/parsec_vl/downstream/reproduction/runs \
  --out outputs/parsec_vl/downstream/reproduction/browser
```

The CLI and wrapper share the same dataset entry point. Real commands expect
prepared data and healthy local services. Run only the modes and budgets
intended for the experiment.

```bash
bash scripts/run_studio_dataset_task.sh FSC147_val 0 --tool-scheduler e5 --performance-profile further
bash scripts/run_studio_dataset_task.sh FSCD_147_bbox_val 0 --tool-scheduler off
.venv/bin/python scripts/parsec.py datasets evaluate --dataset FSCD_147_bbox_val \
  --run outputs/parsec_vl/downstream/real_smoke/runs/fscd_147_bbox_val_row0_off \
  --out outputs/parsec_vl/downstream/real_smoke/reproduce_fscd_off
```

The identical CLI accepts `RealWorldQA`, `TextVQA_VAL`, `EmbSpatialBench`,
`MMSIBench_wo_circular`, or `MMSearch` in the dataset position after their
data is prepared. Their current real invocations would report missing data.
Use `datasets prepare --download --dataset DATASET` for a specific approved
download. Use a full split or explicitly labeled subset, paired matched
configurations, and an authorized judge when the official evaluator requires
one. Start an existing run in Studio with the repository's launcher.

```bash
.venv/bin/python scripts/studio_ctl.py --runs-dir outputs/parsec_vl/downstream/all_main_final/runs ensure --open
.venv/bin/python -m pytest -q
.venv/bin/python scripts/verify_studio_browser.py
bash scripts/verify_parsec.sh --full
```
