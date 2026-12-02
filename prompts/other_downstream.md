# PARSEC-VL — Full Multi-Benchmark Integration, Downstream Task Expansion, Real Execution, and Investigation Studio Support

## Extending PARSEC-VL Beyond Object Counting to the Complete OpenVLHarness Benchmark Suite

**Project:** PARSEC-VL — Parallel Adaptive Reasoning with Speculative Execution and Constrained Tool Budgets

**Course:** CISC 654 — Parallel Computing

**Repository:** `/home/ai5377/BITE-harness`

**Expected branch:** `icaps_27`

**Coding agent:** Codex

**Task:** Dataset integration, downstream task generalization, real-model execution, official benchmark evaluation, multi-agent compatibility, and comprehensive visualization.

---

# 1. YOUR ROLE AND PRIMARY OBJECTIVE

You are joining an existing research project as a senior AI systems engineer, multimodal evaluation engineer, parallel-computing researcher, and full-stack visualization developer.

You have no previous conversation context.

The existing PARSEC-VL project is a substantially modified version of OpenVLHarness. It already implements multi-agent visual reasoning, dependency-aware parallel scheduling, multicore Monte Carlo planning, budget-aware speculative execution, performance optimization, and an Investigation Studio.

However, the project's real downstream demonstrations and evaluation workflow are currently dominated by object-counting tasks, particularly FSC147.

This is too narrow relative to the original OpenVLHarness research paper.

Your task is to generalize the existing PARSEC-VL implementation so that it can execute, evaluate, inspect, and visualize the full collection of downstream task categories and benchmarks supported by the original framework.

## Main requirements

1. Support every benchmark reported in Table 1 of the original OpenVLHarness paper.
2. Prepare at least five genuine examples for each benchmark.
3. Integrate all benchmark types into the existing multi-agent PARSEC-VL runtime.
4. Execute real-model investigations on those examples.
5. Evaluate predictions using the correct benchmark-specific evaluation procedures.
6. Make every selected example and completed investigation properly visible in the existing Investigation Studio.
7. Support additional officially released benchmarks, including appendix benchmarks.
8. Preserve all existing PARSEC-VL algorithms, performance profiles, correctness guarantees, and historical research results.

Do not stop after adding dataset names to a dropdown menu.

Do not stop after checking whether the original dataset loaders can load data.

The final objective is genuine end-to-end support:

```text
Official benchmark example
        ↓
Correct benchmark-specific input preparation
        ↓
Existing PARSEC-VL multi-agent runtime
        ↓
Actual model and tool execution
        ↓
Recorded observations and evidence
        ↓
Final prediction
        ↓
Official benchmark evaluation
        ↓
Complete Investigation Studio visualization
```

---

# PART I — UNDERSTAND THE ORIGINAL RESEARCH AND CURRENT PROJECT

# 2. ORIGINAL OPENVLHARNESS REFERENCES

The original research paper is:

**OpenVLHarness: Real World Visual Agentic Tool-Use with Multimodal Memory**

Paper:

https://arxiv.org/pdf/2610.26860

HTML version:

https://arxiv.org/html/2610.26860v1

Official GitHub repository:

https://github.com/uclanlp/OpenVLHarness

Official benchmark dataset release:

https://huggingface.co/datasets/uclanlp/OpenVLHarness-Evaluation-Datasets

Read the original paper, particularly:

- Section 2: Harness Design.
- Section 3.1: Tasks, Models, and Baselines.
- Table 1: Main results across 22 benchmarks.
- Appendix B.4: Additional grounded-perception evaluation.
- Appendix B.5: Extended visual search and deep research.
- Appendix C: Harness implementation.
- Appendix D: Benchmarks and evaluation protocols.
- Appendix F: Qualitative examples.

Inspect the official repository's dataset documentation and evaluator implementation.

Use these references to establish the correct benchmark names, task definitions, prompts, evaluation splits, data formats, tools, scoring procedures, and judge requirements.

Do not invent a new benchmark protocol when an official protocol already exists.

---

# 3. EXISTING PARSEC-VL PROJECT BACKGROUND

The current codebase extends OpenVLHarness through three principal parallel-computing mechanisms.

## 3.1 Dependency-aware scheduling

Independent visual operations can execute concurrently.

Dependent operations must wait for valid prerequisite outputs.

The existing scheduler supports:

- E0: Sequential FIFO.
- E1: Parallel FIFO.
- E2: Critical-path priority scheduling.

## 3.2 Multicore Monte Carlo planning

Candidate execution plans can be evaluated through genuine CPU-process parallelism.

The implementation supports:

- Fixed-workload rollouts.
- Reproducible random seeds.
- Shared process pools.
- Measured-cost planning.
- Adaptive rollout evaluation.
- Bounded deadlines.
- Residual computation accounting.

## 3.3 Speculative execution

The system can execute eligible alternative investigations early.

It supports:

- No speculation.
- Fixed-width speculation.
- Selective budget-aware speculation.
- Branch isolation.
- Adoption.
- Pruning.
- Resource protection.
- Global and actor-specific budgets.

## 3.4 Execution modes

Preserve:

```text
OFF
E0
E1
E2
E3
E4
E5
```

The current E5 implementation exposes three performance profiles:

```text
baseline
optimized
further
```

These profiles represent the original implementation, first performance optimization, and final continuation.

Do not change their established meanings merely to integrate more benchmarks.

---

# 4. CURRENT PERFORMANCE AND VERIFICATION STATE

The final PARSEC-VL continuation reported:

- Approximately 1.30–1.31× speedup on a fixed visual-tool plan.
- Approximately 12.14× final-verification Monte Carlo speedup with sixteen warm CPU processes.
- Repeatable 14.2–19.2% four-worker fixture improvements during Course Phase 2.
- Additional 7.0–8.1% improvement on a matched one-worker parallel fixture.
- Dependency-ready crop dispatch reducing enqueue delay from 424 ms to 1.7 ms in a controlled fixture.
- End-to-end fixture latency reduced from 724 ms to 680 ms in the corresponding final-archive experiment.

The final verification reported:

```text
871 Python tests passed
451 subtests passed
351 browser checks passed
27 full-verifier stages passed
```

Preserve this foundation.

## Current real-model limitation

The final real evaluation used twelve held-out FSC147 counting tasks.

| Condition | Mean answer latency | Exact answers |
|---|---:|---:|
| OFF | 6.856 s | 5/12 |
| Optimized E5 | 6.718 s | 6/12 |
| Further E5 | 6.882 s | 6/12 |

No action plans were generated.

Consequently, the optimized parallel-plan, planning, and speculative paths were not exercised.

The real comparison did not establish a speedup.

Expanding to other downstream benchmarks may expose different patterns of tool use and reasoning.

However, this is a hypothesis to investigate, not a guaranteed performance improvement.

Do not force action plans into benchmark prompts to obtain favorable results.

---

# 5. CURRENT CODEBASE LIMITATIONS TO INVESTIGATE

The previously supplied final source archive already contains a broad collection of dataset loaders.

Relevant files include:

```text
evaluation_kit/dataset/__init__.py
evaluation_kit/dataset/README.md
evaluation_kit/dataset/image_base.py
evaluation_kit/dataset/image_mcq.py
evaluation_kit/dataset/image_vqa.py
evaluation_kit/dataset/image_yorn.py
evaluation_kit/dataset/image_shortqa.py
evaluation_kit/dataset/fscd.py
evaluation_kit/dataset/odinw.py
evaluation_kit/dataset/lvis.py
evaluation_kit/dataset/mmsearch.py
evaluation_kit/dataset/mmsearch_plus.py
evaluation_kit/dataset/realxbench.py
evaluation_kit/dataset/browsecomp_vl.py
evaluation_kit/dataset/simplevqa.py
evaluation_kit/dataset/freak.py
evaluation_kit/dataset/embspatialbench.py
evaluation_kit/dataset/erqabench.py
evaluation_kit/dataset/mmsibench.py
evaluation_kit/dataset/sparbench.py
evaluation_kit/dataset/mindcubebench.py
```

Therefore, do not reimplement all benchmark loaders from scratch.

The likely integration gaps occur in the surrounding multi-agent runtime, dataset launcher, reference-answer evaluation, task-specific output handling, and visualization.

Inspect the actual current source before making changes.

## Known source-level limitations

### Dataset launcher

```text
scripts/run_studio_dataset_task.py
```

Previously inspected behavior:

- Defaults to `FSC147_val`.
- Uses the existing `build_dataset()` registry.
- Uses the loader's `build_prompt()`.
- Requires at least one local image and one text item.
- Drops the `answer` column from the dataset before inference.
- Writes label-free dataset task metadata.

Investigate whether these assumptions are sufficient for multi-image, mixed-modality, grounding, grouped, or text-only benchmark inputs.

### Studio command generation

```text
openvlharness/studio/static/app.js
```

The previously inspected `planCommand()` implementation hardcodes:

```bash
./scripts/run_studio_dataset_task.sh FSC147_val <row>
```

This must become benchmark-aware.

### Reference evaluator

```text
openvlharness/studio/reference.py
```

The previously inspected implementation contains:

```python
_RULES = {"FSC147Dataset": (COUNT_RULE, "integer_count")}
```

This provides FSC147-specific reference evaluation.

It must be generalized to support other downstream tasks without replacing the official benchmark evaluation logic.

Also investigate how reference identity verification handles a benchmark's formatted prompt, multiple-choice options, and multiple input images.

A raw question string may not match the complete formatted benchmark prompt.

### Existing launch scripts

Inspect:

```text
scripts/run_studio_dataset_task.sh
scripts/run_with_live_studio.py
scripts/run_custom_inference.sh
scripts/studio.sh
scripts/service.sh
scripts/ensure_local_services.py
scripts/advisor_demo.sh
```

Reuse these interfaces where appropriate.

---

# PART II — COMPLETE BENCHMARK COVERAGE REQUIREMENTS

# 6. MANDATORY BENCHMARKS: TABLE 1

The original OpenVLHarness paper reports 22 benchmarks across four task domains.

Implement and verify all 22.

Each benchmark must have at least five distinct genuine examples from its official evaluation data.

Do not substitute synthetic questions or manually generated approximations for actual benchmark examples.

---

# 7. DOMAIN A — GROUNDED PERCEPTION

Minimum requirement: five examples per benchmark, totaling at least 25 examples.

| Benchmark | Existing dataset identifier | Downstream task |
|---|---|---|
| FSC-147 | `FSC147_val` | Object counting |
| CountQA | `CountQA` | Object counting |
| FSCD-147 | `FSCD_147_bbox_val` | Object localization and detection |
| FSCD-LVIS | `FSCD_LVIS_bbox_val` | Dense object detection |
| ODinW-13-All | `ODinW13_bbox_val_qwen3` | Open-vocabulary multi-category grounding |

## 7.1 FSC-147

The existing object-counting workflow must continue to work.

Select five distinct official validation examples.

Do not only repeat the historical FSC147 row 25.

Preserve:

- Original image.
- Target object description.
- Predicted count.
- Official annotated count.
- Existing count parser.
- Exact-match evaluation.
- Absolute-error evaluation.

## 7.2 CountQA

Integrate the actual benchmark loader.

Support its official question format and count evaluation.

Use the original benchmark data source when required.

Do not treat CountQA as an alias of FSC147.

## 7.3 FSCD-147

This is a bounding-box detection task rather than merely a scalar count.

Support:

- Detection predictions.
- Multiple bounding boxes.
- Official coordinate conventions.
- Box parsing.
- Official COCO-style evaluation.
- Detection confidence modes where applicable.

The Studio must display predicted boxes and evaluator-authorized reference boxes.

Do not reduce the task to object counting simply because the dataset is derived from FSC147.

## 7.4 FSCD-LVIS

Support dense scenes containing many object instances.

The UI must remain responsive when an example has dozens or hundreds of boxes.

Include:

- Bounding-box visibility controls.
- Confidence information when available.
- Zoom and pan.
- Actual image dimensions.
- Correct normalized-to-pixel transformations.

Do not silently truncate official predictions to simplify the visualization.

If the frontend displays only a subset for readability, preserve all predictions in the stored data and explicitly show how many are currently displayed.

## 7.5 ODinW-13-All

Support the paper's multi-category grounding protocol.

Preserve the original list of queried categories and predicted category labels.

For the five-example minimum, sample across multiple ODinW domains where possible.

Prefer broader coverage, such as one or more examples from each of its thirteen domains, if resources permit.

Do not report five examples from selected domains as an official complete thirteen-domain average.

Clearly distinguish:

- Sampled-domain diagnostics.
- Subset AP.
- Full-benchmark AP, which requires the proper complete evaluation scope.

---

# 8. DOMAIN B — VISUAL SEARCH AND DEEP RESEARCH

Minimum requirement: five examples per benchmark, totaling at least 30 examples.

| Benchmark | Existing dataset identifier | Downstream task |
|---|---|---|
| MMSearch | `MMSearch` | Multimodal information retrieval |
| MMSearch-Plus | `MMSearchPlus` | Multi-step visual search and verification |
| RealX-Bench | `RealXBench` | Fine-grained perception and external research |
| FVQA | `FVQA_test` | Fact-based visual question answering |
| HLE-VL | `hle` | Difficult knowledge-intensive multimodal reasoning |
| BrowseComp-VL | `BrowseCompVL` | Multi-hop cross-modal information seeking |

These benchmarks are particularly important because they differ substantially from counting.

They may use:

- Text search.
- Reverse image search.
- Webpage visits.
- Grounding.
- OCR.
- Image crops.
- Multiple search queries.
- Evidence verification.
- Multi-step reasoning.

Do not disable all search capabilities and then claim complete support for the search benchmarks.

## 8.1 MMSearch

Use the paper's intended multimodal end-to-end task.

Preserve the official query and available images.

Record the actual retrieval and answering workflow.

## 8.2 MMSearch-Plus

Support examples containing several input images.

Preserve image order and the relationship between questions, image references, and retrieved evidence.

Do not concatenate multiple images into one image unless the original benchmark explicitly requires it.

The runtime and Studio must understand which original image each tool operation inspected.

## 8.3 RealX-Bench

Select examples covering the available perception and search task types where possible.

Record the task subtype in the benchmark manifest.

Do not apply the same simplified evaluation rule to all RealX-Bench examples if the official evaluator distinguishes subtypes.

## 8.4 FVQA

Support fact-based questions that require knowledge beyond the visible image.

Use the existing official search-enabled benchmark workflow.

Preserve evidence sources and the final answer.

## 8.5 HLE-VL

Support difficult multimodal questions, potentially involving diagrams, mathematics, scientific content, and specialized knowledge.

Do not impose integer-count response formatting.

Preserve the actual benchmark output requirements.

## 8.6 BrowseComp-VL

Support multi-step investigations involving visual clues and external research.

The Studio should make it possible to follow the actual progression from the initial image/question through search results, inspected sources, and final answer.

---

# 9. DOMAIN C — GENERAL VQA AND HALLUCINATION

Minimum requirement: five examples per benchmark, totaling at least 30 examples.

| Benchmark | Existing dataset identifier | Downstream task |
|---|---|---|
| RealWorldQA | `RealWorldQA` | General visual understanding |
| SimpleVQA | `SimpleVQA` | Open-ended visual question answering |
| HallusionBench | `HallusionBench` | Visual hallucination and reasoning evaluation |
| FREAK-VQA | `FREAK_VQA` | Fine-grained visual question answering |
| FREAK-MCQ | `FREAK_MCQ` | Fine-grained multiple-choice reasoning |
| V* | `VStarBench` | Detailed visual search within images |

Support the actual answer formats, including:

- Multiple-choice options.
- Yes/no answers.
- Short free-form answers.
- Fine-grained visual descriptions.
- Open-ended answers evaluated by the existing judge.

## HallusionBench grouping requirement

HallusionBench uses grouped evaluation metrics.

Selecting arbitrary individual rows may break its official grouping semantics.

Choose at least five genuine questions while preserving complete relevant groups where necessary.

The selected subset may therefore contain more than five questions.

Report both:

- Number of selected questions.
- Number of complete evaluation groups.

Do not present subset group metrics as a full official HallusionBench score.

---

# 10. DOMAIN D — SPATIAL REASONING

Minimum requirement: five examples per benchmark, totaling at least 25 examples.

| Benchmark | Existing dataset identifier | Downstream task |
|---|---|---|
| MMSI-Bench | `MMSIBench_wo_circular` | Multi-image spatial understanding |
| ERQA | `ERQA` | Embodied spatial reasoning |
| EmbSpatial-Bench | `EmbSpatialBench` | Egocentric spatial understanding |
| SparBench | `SparBench_tiny` | Spatial, geometric, and multi-view reasoning |
| MindCube | `MindCubeBench_tiny_raw_qa` | Spatial relationships and viewpoint reasoning |

These tasks are especially valuable for evaluating the heterogeneous capabilities of PARSEC-VL.

They may involve:

- Multiple input images.
- Camera viewpoints.
- Object relationships.
- Depth estimation.
- Camera trajectories.
- Grounding.
- Visual geometry.
- Numerical calculations.
- Coding-based reasoning.

## 10.1 Multi-image correctness

The original ordering of input images must remain intact.

If a question refers to:

```text
Image 1
Image 2
Image 3
```

the actual model input and UI image labels must use the correct ordering.

No image may be silently omitted or replaced.

## 10.2 Spatial artifact handling

Support the visualization of actual:

- Grounding outputs.
- Depth maps.
- Camera trajectory results.
- Spatial measurements.
- Coordinate transformations.
- Derived images.
- Code-generated numerical or visual evidence.

Do not create fictional 3D reconstructions when the tool did not produce them.

## 10.3 SparBench task-specific evaluation

SparBench contains multiple task types, including categorical and numerical tasks.

Use the existing benchmark evaluator.

Do not substitute generic exact-match scoring for numerical relative-accuracy metrics.

Five examples cannot represent every SparBench task category.

Where practical, select additional examples covering the different supported task types.

Report which subtypes are represented and which remain untested.

---

# 11. ADDITIONAL OFFICIAL BENCHMARKS

The user wants all downstream tasks available in the codebase.

In addition to the 22 Table 1 benchmarks, integrate the officially released extended benchmark suite.

## 11.1 Extended search benchmarks

| Benchmark | Dataset identifier | Minimum examples |
|---|---|---:|
| MM-BrowseComp | `MMBrowseComp` | 5 |
| VDR-Bench | `VDRBench` | 5 |
| VisBrowse-Bench | `VisBrowseBench` | 5 |
| InfoSeek | `Infoseek_GDM_test` | 5 |
| Encyclopedic-VQA | `EncyclopedicVQA_test` | 5 |

## 11.2 Additional grounded-perception benchmarks

| Benchmark | Dataset identifier | Minimum examples |
|---|---|---:|
| PixmoCount | `PixmoCount_val` | 5 |
| Federated LVIS | `LVIS_bbox_val_federated` | 5 |

For federated LVIS, include both positive and verified-absent category queries where the available official data permits.

An empty predicted box list may be the correct answer.

Do not interpret an empty detection result automatically as execution failure.

LVIS preparation may require external images and annotations beyond the general benchmark release.

Determine its actual requirements before downloading large amounts of data.

## 11.3 Official subset aliases

Also support and verify the smaller released subsets:

```text
FVQA_test_300
Infoseek_GDM_test_300
EncyclopedicVQA_test_300
SimpleVQA_300
```

These are related to parent benchmark releases.

Select five examples for each subset alias where practical.

Use dataset-specific identity tracking to avoid presenting overlapping parent/subset examples as independent evaluation evidence.

## 11.4 Coverage target

The expected minimum coverage is:

```text
22 Table 1 benchmarks × 5 examples = 110

5 extended search benchmarks × 5 examples = 25

PixmoCount and federated LVIS × 5 examples = 10

Minimum distinct benchmark coverage = 145 example selections
```

Including the four named subset variants produces at least 165 example selections, although some may overlap with their parent datasets.

Complete evaluation groups or subtype coverage may increase the required total.

Do not reduce the minimum five-example requirement for a benchmark simply because another benchmark has more examples.

---

# 12. AUDIT ALL OTHER REGISTERED DATASETS

Inspect:

```python
evaluation_kit.dataset.SUPPORTED_DATASETS
```

and the resolution behavior of:

```python
evaluation_kit.dataset.build_dataset()
```

The current repository also inherits additional dataset loaders from VLMEvalKit.

Examples may include:

```text
MMBench
TextVQA
DocVQA
ChartQA
MME
POPE
AMBER
```

The official documentation distinguishes these inherited loaders from the original paper's evaluated benchmark suite.

Do not claim that every registered name has been tested merely because the registry contains it.

Create a complete inventory separating:

### Tier 1

The 22 Table 1 benchmarks.

### Tier 2

The additional published and explicitly supported benchmarks.

### Tier 3

Official subset aliases and alternate evaluation variants.

### Tier 4

Other inherited, legacy, custom, or experimental loaders.

All valid registered datasets should be discoverable through the generalized benchmark interface, with accurate readiness and support status.

For additional inherited datasets:

- Inspect their actual task formats.
- Preserve their supported loading and evaluation behavior.
- Prepare at least five examples wherever data, dependencies, licensing, and resources permit.
- Record any unsupported or blocked variant explicitly.

Do not silently discard an available downstream task.

Do not trigger uncontrolled downloads of every inherited benchmark merely by listing the registry.

A blocked optional loader must not prevent completing the core paper benchmark suite.

---

# PART III — DATASET DISCOVERY AND PREPARATION

# 13. CREATE A UNIFIED BENCHMARK CATALOG

Reuse the current dataset registry.

Add a lightweight benchmark catalog or metadata adapter that describes available datasets without automatically downloading or loading all their contents.

For every benchmark, record:

```text
dataset_id
display_name
domain
task_type
official_split
loader_class
evaluation_method
required_capabilities
optional_capabilities
supports_multiple_images
supports_text_only_inputs
answer_format
dataset_source
license_information
judge_requirement
local_data_status
selected_example_count
completed_run_count
evaluated_run_count
visualization_status
```

Use the actual benchmark configuration and loader semantics.

Do not infer the split by simply extracting the final underscore-separated component of the dataset name.

For example, a suffix such as `qwen3` may describe a prompt variant rather than the dataset split.

The catalog should be available to both the CLI and the existing Studio.

Avoid maintaining separate contradictory lists of benchmark names.

---

# 14. INVENTORY EXISTING LOCAL DATA

Before downloading anything, inspect:

- `$LMUData`.
- Existing Hugging Face cache.
- Existing benchmark TSV files.
- Existing image directories.
- Existing annotation directories.
- Previously prepared FSC147 data.
- Available disk space.
- Existing dataset versions and manifests.

Identify which benchmarks are already:

```text
PREPARED
PARTIALLY_PREPARED
NOT_PRESENT
REQUIRES_ANNOTATIONS
REQUIRES_EXTERNAL_DATA
REQUIRES_AUTHORIZATION
UNSUPPORTED
```

Use existing official data-preparation scripts.

Do not overwrite historical benchmark files or prior research datasets.

---

# 15. PREPARE OFFICIAL BENCHMARK DATA

Prefer the official OpenVLHarness release:

```text
uclanlp/OpenVLHarness-Evaluation-Datasets
```

Reuse the existing loader and preparation logic.

For special datasets, follow their actual upstream preparation requirements.

Examples include:

- CountQA's original Hugging Face release.
- PixmoCount's image sources.
- ODinW evaluation annotations.
- LVIS images and federated evaluation annotations.

## Resource safeguards

Before downloading:

1. Determine the expected download size.
2. Determine whether image archives contain entire datasets.
3. Check available disk capacity.
4. Check whether subset-level preparation is supported.
5. Check dataset licenses and access requirements.
6. Reuse existing caches where possible.

The user needs at least five examples per benchmark, not necessarily every image from every benchmark downloaded immediately.

If the official data format requires full archives, document the storage cost.

Do not invent unsupported partial-download techniques that corrupt the dataset layout.

Small necessary public benchmark acquisitions are part of the requested implementation. For large acquisitions, gated data, paid services, or unusual storage requirements, obtain explicit approval before proceeding.

Do not bypass access restrictions.

---

# 16. CREATE REPRODUCIBLE FIVE-EXAMPLE BENCHMARK COLLECTIONS

Use a reproducible sampling method.

Suggested seed:

```text
654
```

Select at least five distinct official evaluation examples per benchmark.

Where possible, include variation in:

- Number of input images.
- Answer format.
- Task subtype.
- Visual complexity.
- Object density.
- Spatial reasoning requirements.
- External knowledge requirements.

The sample selection must not depend on whether PARSEC-VL answered correctly.

Do not choose the five most successful examples after running inference.

## Preserve group semantics

For datasets requiring grouped evaluation, select complete groups.

For datasets with multiple task subtypes, document coverage.

Do not break official group-level scoring merely to obtain exactly five rows.

## Freeze identities

Record:

```text
dataset_id
dataset_revision
split
official_sample_id
row_position
selection_seed
input_image_hashes
formatted_prompt_hash
task_type
group_id_if_applicable
```

Distinguish official sample ID from local zero-based row position.

The same row position may refer to a different example if a dataset release changes.

---

# 17. DEVELOPMENT EXAMPLES VERSUS EVALUATION EXAMPLES

The primary collection is a benchmark coverage and functionality suite.

Five examples per dataset are sufficient for demonstrating integration, but not for reproducing the original paper's benchmark scores.

If examples are used to debug dataset adapters, fix UI behavior, or tune model-facing instructions, identify them as development examples.

Do not later describe them as untouched held-out performance evidence.

Maintain the existing historical held-out FSC147 evaluation separately.

If a new comparative performance study is conducted, freeze a separate evaluation collection before tuning.

---

# PART IV — GENERALIZE THE EXISTING PARSEC-VL RUNTIME

# 18. CREATE A BENCHMARK-AGNOSTIC TASK CONTRACT

The current task runner should be generalized without replacing the multi-agent orchestrator.

Introduce or extend a typed task description capable of representing:

```text
Single-image counting
Single-image detection
Multi-category grounding
Multiple-choice VQA
Yes/no VQA
Free-form VQA
Multi-image reasoning
Visual search
Deep research
Numerical spatial reasoning
Grouped benchmark questions
Supported text-only examples
```

Use existing repository conventions.

A task should carry:

```text
dataset identity
sample identity
task domain
task type
ordered multimodal input items
public question
formatted benchmark prompt
answer format
eligible capabilities
evaluation protocol identity
```

Ground-truth answers must not be included in the runtime-visible task contract.

---

# 19. PRESERVE OFFICIAL BENCHMARK PROMPTS

Use the existing loader's:

```python
dataset.build_prompt(...)
```

or its official equivalent.

Do not reduce every benchmark to:

```text
How many objects are in the image?
```

Preserve:

- Multiple-choice options.
- Official bounding-box output instructions.
- Yes/no answer constraints.
- Multiple-image references.
- Search task instructions.
- Numerical response requirements.
- Dataset-specific formatting.

The multi-agent coordinator and workers may use their existing orchestration instructions, but the original benchmark task must remain accurately represented.

Do not silently introduce benchmark-specific hints that reveal the answer.

---

# 20. MULTI-IMAGE AND MIXED-MODAL INPUTS

Audit the complete input path:

```text
Dataset loader
    ↓
Runner
    ↓
Coordinator
    ↓
Worker agents
    ↓
Model adapter
    ↓
Tool memory
    ↓
Studio
```

Preserve the ordered sequence of text and image items.

A common bug is to collect all images separately, concatenate the text, and lose the original interleaving that explains the relationship between images.

For each benchmark, verify whether the original ordering matters.

Support legitimate image references including:

- Local cached paths.
- Existing data-URL handling.
- Authorized remote image inputs that have been materialized safely.

Do not pass arbitrary remote URLs through local-path-only code.

Validate the actual input artifact before inference.

Do not require an image for a legitimate supported text-only row.

However, preserve the paper's intended multimodal subset filters, such as excluding non-multimodal rows when the official protocol requires that exclusion.

---

# 21. GENERALIZE COORDINATOR AND WORKER OUTPUT FORMATS

The historical Studio and coordinator behavior includes numeric estimates.

Audit whether counting-specific assumptions appear in:

- Coordinator assignment prompts.
- Worker report prompts.
- Intermediate estimate handling.
- Final synthesis prompts.
- Prediction parsers.
- Worker card rendering.
- Final-answer display.

The final answer must support the task's actual output type.

## Supported prediction types

```text
Integer count
Numeric measurement
Multiple-choice answer
Boolean or yes/no answer
Short text answer
Long-form answer
Structured bounding-box prediction
Category-labeled detections
Supported structured spatial output
```

Do not coerce every result to an integer.

Do not treat a textual answer as an invalid estimate solely because it is not numeric.

For non-counting tasks, the UI should display a current answer, hypothesis, or finding rather than an object-count estimate.

Intermediate predictions must remain blank until an actual recorded update exists.

Do not invent confidence percentages.

The coordinator must still use its existing evidence-driven reasoning and verification process.

---

# 22. PRESERVE ALL PARSEC-VL EXECUTION POLICIES

The generalized benchmark runner must support:

```text
OFF
E0
E1
E2
E3
E4
E5
```

And the three E5 profiles:

```text
baseline
optimized
further
```

Preserve:

- Shared resource capacities.
- Task dependency validation.
- Budget reservation.
- Logical and physical tool-call accounting.
- Actor isolation.
- Speculative branch isolation.
- Planning pool limits.
- Failure propagation.
- Stable memory IDs.
- Dependency-ready crop execution.
- Structural fast paths.

Do not route all new datasets through an unrelated upstream single-agent runner and then display those results as PARSEC-VL multi-agent investigations.

The official single-agent evaluator can be used as a reference and reused for scoring.

The actual new investigations must pass through the existing PARSEC-VL orchestration and event pipeline.

---

# 23. TASK-AWARE CAPABILITY CONFIGURATION

The original OpenVLHarness framework provides nine main capabilities:

```text
Visual Grounding
OCR
Depth Estimation
Camera Trajectory
Zoom-in
Text Search
Image Search
Webpage Visit
Python Coding Agent
```

Audit which capabilities are already implemented, enabled, or disabled in the current project.

Use the existing capability registry and service configuration.

Create compatible task profiles only where necessary.

For example:

| Domain | Potentially useful capabilities |
|---|---|
| Counting | Grounding, Zoom, OCR, numerical computation |
| Detection | Grounding, Zoom, image processing |
| Visual search | Text Search, Image Search, Webpage Visit, grounding, OCR |
| General VQA | Grounding, OCR, Zoom, optional search |
| Spatial reasoning | Grounding, depth, camera trajectory, coding |

These are possible capabilities, not mandatory tool sequences.

The model should decide which authorized tools are actually needed.

Do not force the model to execute every available tool on every benchmark.

Preserve official benchmark restrictions on tool access.

---

# 24. SEARCH SERVICE AND EXTERNAL API SUPPORT

Search and deep-research benchmarks require particular attention.

The existing PARSEC-VL demonstrations largely use local visual services.

Inspect the original OpenVLHarness search configuration.

The upstream framework uses search infrastructure such as:

```text
Serper text/image search
Serper Lens reverse image search
Webpage retrieval
Auxiliary model summarization
Image hosting or signed image URLs
```

Check whether these capabilities remain available in the current code.

## Required audit

Determine:

- Whether the search tools are registered.
- Whether their dependencies are installed.
- Whether required API credentials are configured.
- Whether the auxiliary model service is healthy.
- Whether reverse image search can access the authorized query image.
- Whether webpage extraction works.
- Whether search requests are correctly budgeted.
- Whether degraded search results are reported.

Do not print credentials or store them in public logs.

Do not upload dataset images to external services without checking applicable dataset terms and user authorization.

Do not incur paid search, paid model-judge, or hosting costs without approval.

## Missing search infrastructure

If search services cannot be enabled:

- Complete the benchmark integration and data preparation.
- Test the relevant capability integration with controlled fixtures.
- Record the exact blocker.
- Prepare the command necessary for a real run.
- Mark the corresponding real benchmark runs incomplete.

Do not replace actual search evidence with fabricated search results.

A fixture must never be labeled as a real search investigation.

---

# 25. CODE EXECUTION AND NESTED MODEL REQUESTS

The existing Python Coding Agent may be valuable for spatial reasoning and numerical tasks.

The latest real FSC147 evaluation excluded the nested coding tool to enforce its aggregate request cap.

For the expanded benchmark suite, inspect whether nested model requests and code execution are safely accounted for.

Ensure:

- Nested model requests are included in the applicable computational budget.
- Code execution has an appropriate isolation boundary.
- Dataset reference files are not accessible to inference-generated code.
- Secrets are not exposed to generated code.
- The repository and historical outputs cannot be modified by untrusted generated code.
- Network access is controlled.
- Timeouts and resource limits are enforced.

A subprocess timeout alone is not a secure sandbox.

If safe code execution is unavailable, mark the capability unavailable rather than enabling unrestricted access.

Record any resulting difference from the official paper's configuration.

---

# PART V — EVALUATION CORRECTNESS AND GROUND-TRUTH PROTECTION

# 26. GENERALIZE GROUND-TRUTH SEALING

The current dataset runner drops the `answer` column.

That is not sufficient as a universal benchmark security model.

Different datasets may store sensitive reference information in:

- Answer columns.
- Correct-option indices.
- Explanation fields.
- Bounding-box annotations.
- Segmentation masks.
- Reference text.
- Accepted-answer lists.
- Evidence annotations.
- Separate annotation files.
- Group-specific metadata.

Implement a benchmark-aware public-input allowlist.

Only task-relevant public information should be passed into the inference runtime.

Preserve legitimate multiple-choice options while withholding which option is correct.

Do not remove public information required to answer the benchmark.

## Evaluator-only separation

The evaluator may access official labels after the run terminates.

The model, coordinator, workers, tool execution environment, and search tools must not receive them.

Do not rely solely on hiding a field in the frontend.

Prevent accidental leakage through:

- Run manifests.
- Agent prompts.
- Tool requests.
- Image metadata.
- Public dataset APIs.
- Temporary files.
- Generated code.
- Event streams.
- Search retrieval shortcuts.

Follow the paper's evaluation safeguards against retrieving benchmark answers directly.

---

# 27. REUSE OFFICIAL BENCHMARK EVALUATORS

The existing `evaluation_kit` is the primary evaluation implementation.

Do not invent a universal correctness function.

Integrate the multi-agent predictions into the existing evaluator's expected file and data formats.

The evaluation must preserve the benchmark's real scoring rules.

## 27.1 Counting

Use the existing count parser.

Report supported metrics such as:

- Exact-match accuracy.
- MAE.
- RMSE.
- Relative accuracy where the benchmark defines it.

## 27.2 Bounding-box detection

Use the existing official grounding evaluators.

Support:

- COCO-style AP.
- AP50 and AP75.
- Correct coordinate conversion.
- Category mapping.
- Confidence-score modes.
- Detection sidecars where required.

On five-example subsets, compute only metrics valid for the actual selected image and category scope.

Do not count every unselected ground-truth image as a missed prediction.

Do not silently change the evaluator to manufacture a favorable subset score.

## 27.3 Multiple-choice questions

Use the official option parsing and fallback extraction.

Preserve actual option labels and answer text.

Do not declare correctness from a superficial string comparison if the official evaluator has different normalization rules.

## 27.4 Yes/no and hallucination tasks

Use the corresponding evaluator.

Preserve benchmark-level grouping.

Show per-question diagnostic correctness separately from group-level aggregate scores.

## 27.5 Free-form questions and search tasks

Use the required official judge or a clearly identified alternative configuration.

Record:

```text
judge_model
judge_configuration
judge_prompt_identity
judge_response
evaluation_status
judge_token_usage_if_available
```

Do not describe an alternative local judge as identical to the paper's GPT-4o judging configuration.

## 27.6 Spatial reasoning

Use each benchmark's official numerical or categorical evaluation.

Where the official metric is relative accuracy, preserve that metric.

Do not apply scalar counting accuracy to every numerical spatial question.

---

# 28. EVALUATION BRIDGE FOR PARSEC-VL RUNS

Inspect:

```text
evaluation_kit/dataset/eval_bridge.py
```

and other existing prediction/evaluation interfaces.

Reuse them where appropriate.

The bridge should convert a completed PARSEC-VL multi-agent result into the expected official evaluator input.

Preserve:

- Sample identity.
- Raw prediction.
- Parsed prediction.
- Prediction format.
- Tool-detection sidecars.
- Final answer.
- Trajectory metadata.
- Input image identity.
- Evaluation scope.

The evaluator must use the coordinator's actual final prediction, not the best answer from an individual worker selected after seeing ground truth.

Do not substitute raw tool detections for the model's final predicted boxes unless the official evaluation protocol explicitly specifies that behavior.

Record both separately when they differ.

---

# 29. GENERALIZE THE STUDIO REFERENCE RESOLVER

Extend:

```text
openvlharness/studio/reference.py
```

The existing FSC147-specific rule must be generalized carefully.

Support typed references such as:

```text
integer_count
numeric_measurement
multiple_choice
yes_no
short_text
accepted_answer_list
bounding_boxes
category_labeled_boxes
structured_reference
grouped_reference
```

The resolver should distinguish:

- Reference available.
- Reference sealed.
- Evaluator access denied.
- Reference identity mismatch.
- Evaluation pending.
- Evaluation completed.
- Evaluation failed.
- Judge unavailable.
- No reference available.

## Important distinction

The reference value and the evaluation result are separate objects.

For example:

```text
Reference: Option C
Evaluation: Correct
```

or:

```text
Reference: 12 bounding boxes
Evaluation: Subset grounding metrics available
```

Do not return generic `correct: true` for a detection task merely because its predicted object count matches the reference count.

Prefer reading verified persisted evaluator results rather than re-running expensive judges whenever the browser opens an example.

Preserve backward compatibility with existing FSC147 runs and deterministic fixtures.

---

# PART VI — INVESTIGATION STUDIO: COMPLETE MULTI-BENCHMARK SUPPORT

# 30. MAIN UI OBJECTIVE

Every selected benchmark example must be properly discoverable, inspectable, runnable through the existing approved launcher, and visible in the current Investigation Studio.

Do not build another dashboard.

Extend the existing application.

Preserve:

- Compact horizontal worker architecture.
- One- to four-worker layouts.
- Memory controls.
- Peer communication controls.
- Coordinator investigation story.
- Tool evidence.
- Gantt timeline.
- Plan/DAG visualization.
- Budget and resource views.
- Planning inspection.
- Speculation inspection.
- Live updates.
- Replay.
- Authentication.
- Light and dark themes.

---

# 31. BENCHMARK EXPLORER

Add a compact benchmark explorer or extend the existing dataset/run-selection interface.

Organize available datasets by:

```text
Grounded Perception
Visual Search and Deep Research
General VQA and Hallucination
Spatial Reasoning
Extended Benchmarks
Additional Registered Datasets
```

For each benchmark, show:

```text
Display name
Dataset identifier
Task type
Prepared example count
Completed investigation count
Evaluation status
Required services
Availability status
```

The user should be able to select a benchmark and inspect its five or more prepared examples.

Example conceptual interface:

```text
Benchmark Explorer
────────────────────────────────────────

Domain: Spatial Reasoning

Benchmark: MMSI-Bench

Prepared examples: 5
Completed investigations: 5

Example 1   Multi-image question    Completed
Example 2   Multi-image question    Completed
Example 3   Multi-image question    Completed
Example 4   Multi-image question    Completed
Example 5   Multi-image question    Completed
```

Use actual recorded data.

Do not display fake completion statuses.

---

# 32. REMOVE FSC147 HARDCODING

The current generated command is approximately:

```bash
./scripts/run_studio_dataset_task.sh FSC147_val 0
```

Replace the hardcoded dataset selection with the selected valid benchmark ID.

Allow selection of:

- Dataset.
- Example.
- Worker count.
- Execution mode.
- Optional memory.
- Peer communication.
- Coordinator estimate or hypothesis updates.
- Scheduler policy.
- E5 performance profile.

Generate a valid command using the existing launcher.

The command must use the correct selected example identity and runtime configuration.

Preserve the current security model.

If the browser currently only generates and copies an approved execution command, retain that design.

Do not introduce a general-purpose shell-execution endpoint merely to run benchmarks from the browser.

Validate dataset identifiers and arguments against the catalog.

Prevent command-injection vulnerabilities.

---

# 33. EXAMPLE PREVIEW BEFORE EXECUTION

For every selected example, display:

- Benchmark name.
- Official sample ID.
- Local row position.
- Task category.
- Question.
- Multiple-choice options, if applicable.
- All input images.
- Required answer format.
- Data preparation status.
- Existing recorded runs.

Do not display the ground-truth answer before inference.

Prepared examples with no completed investigation should be labeled:

```text
Ready — not yet executed
```

Do not automatically select an unrelated historical run when a different example is chosen.

---

# 34. MULTI-IMAGE VISUALIZATION

The current counting-focused UI often assumes a single original image.

Extend it to support multiple ordered input images.

The interface should provide:

- Thumbnail navigation.
- Original image numbering.
- Selected-image detail.
- Side-by-side image comparison where appropriate.
- Correct aspect ratios.
- Zoom and pan.
- Per-image tool evidence.

For a question referencing Image 2, the corresponding tool result must be associated with Image 2.

Do not render Image 2's grounding boxes on Image 1.

Preserve exact artifact IDs and original image lineage.

The same requirement applies to:

- Image crops.
- Depth maps.
- Generated visual annotations.
- Camera views.
- Code-generated plots.

---

# 35. TASK-SPECIFIC VISUALIZATION

Use task-appropriate views while preserving the shared investigation layout.

## 35.1 Counting view

Display:

- Original image.
- Grounding detections.
- Worker count estimates.
- Coordinator count revisions.
- Final predicted count.
- Authorized reference count.
- Absolute error.

## 35.2 Detection and grounding view

Display:

- Original image.
- Predicted bounding boxes.
- Predicted categories.
- Confidence values, if available.
- Actual tool detections.
- Authorized reference boxes.
- Per-image matching diagnostics where valid.

Provide toggles such as:

```text
Show final prediction
Show tool detections
Show reference annotations
Show matched boxes
Show unmatched predictions
Show missed reference boxes
```

Clearly distinguish final model predictions from intermediate tool results.

Use different visual treatments for predictions and references.

Reference overlays must only be available to authorized viewers after the terminal state.

## 35.3 Multiple-choice view

Display:

- Question.
- Available options.
- Actual worker hypotheses.
- Final selected option.
- Evaluator-authorized correct option.
- Evaluation result.

Do not highlight the correct option before completion.

## 35.4 Yes/no and hallucination view

Display:

- Question.
- Actual visual evidence.
- Final yes/no prediction.
- Authorized reference.
- Evaluation result.
- Group identity where applicable.

## 35.5 Free-form VQA view

Display:

- Question.
- Relevant images and evidence.
- Worker findings.
- Coordinator answer revisions.
- Final answer.
- Accepted references.
- Judge outcome when available.

Do not force these answers into numeric count cards.

## 35.6 Search and deep-research view

Display:

- Actual search query.
- Search capability used.
- Returned results.
- Source titles and URLs.
- Inspected images.
- Webpage evidence.
- Worker findings.
- Final answer.
- Official evaluation result.

Distinguish actual retrieved sources from model-generated assertions.

If search fails or is degraded, display that state honestly.

Do not generate fictitious citations.

Treat retrieved webpage content as untrusted data.

Sanitize rendered HTML and validate external links.

## 35.7 Spatial reasoning view

Display:

- Ordered source images.
- Actual object grounding.
- Depth visualizations.
- Camera trajectory outputs.
- Coordinate relationships.
- Spatial tool findings.
- Actual numerical calculations.
- Final spatial answer.

Use actual available artifacts.

Do not invent spatial measurements merely to make the visualization more informative.

---

# 36. GENERALIZE THE COORDINATOR AND WORKER CARDS

The current cards should not assume every agent is estimating an object count.

Use task-appropriate labels.

For example:

| Task | Card label |
|---|---|
| Counting | Current count |
| Multiple choice | Current selected option |
| Grounding | Current detection findings |
| Search | Current findings |
| Spatial reasoning | Current spatial hypothesis |
| Free-form VQA | Current answer |

Only display actual recorded updates.

The UI must not infer unsupported estimates or confidence.

Preserve compact card heights and horizontal layouts for one to four worker agents.

For long findings, use expandable details rather than expanding every worker card into a large text block.

---

# 37. INVESTIGATION STORY ACROSS TASKS

The existing human-readable Investigation Story must remain useful for every benchmark type.

Examples of meaningful events:

```text
Worker examines the original image.
Worker locates the relevant object.
Worker reads text from a crop.
Worker compares two camera views.
Worker estimates depth.
Worker searches for external information.
Worker inspects a retrieved webpage.
Worker updates its answer.
Coordinator compares worker findings.
Coordinator produces the final answer.
```

These are illustrative event descriptions.

Render only events supported by the actual execution record.

Do not invent model reasoning.

Avoid cluttering the story with repeated internal bookkeeping events.

Keep detailed scheduler, communication, and planning operations in the Technical Trace.

---

# 38. PARSEC-VL PERFORMANCE VISUALIZATION FOR ALL BENCHMARKS

Every benchmark investigation must retain the existing PARSEC-specific views.

The UI must support:

- Model-request timeline.
- Tool execution timeline.
- Resource-pool occupancy.
- Dependency DAG.
- Planning decisions.
- Speculative execution.
- Budget accounting.
- Early dependency readiness.
- Ordered observation commitment.
- Structural fast paths.
- Residual computation.

If a model produces no action plan, display that honestly.

For example:

```text
No multi-action plan declared during this investigation.

The agent used the original single-action execution protocol.
```

Do not display an empty fake plan diagram.

A benchmark may legitimately complete without tools.

The Studio must still render the actual model investigation and final answer.

---

# 39. BENCHMARK RUN HISTORY AND COMPARISON

The user should be able to browse multiple recorded runs for the same example.

Useful filters:

```text
Benchmark
Sample ID
Task domain
Task type
Run status
Worker count
Scheduler mode
Performance profile
Evidence category
Evaluation status
```

Allow comparison of compatible runs.

Show:

- Final answers.
- Evaluation results.
- Answer-ready latency.
- Resource-drained latency.
- Model requests.
- Tool calls.
- Planning overhead.
- Actual overlap.
- Speculative waste.
- Budget consumption.

Do not directly compare incompatible benchmark metrics.

For example, object detection AP and counting MAE must not appear as if they are the same performance metric.

---

# 40. BENCHMARK COVERAGE OVERVIEW

Add a compact summary showing actual coverage.

For example:

```text
Table 1 benchmark support: 22 / 22

Selected examples: 110
Prepared examples: 110
Real investigations completed: 105
Official evaluations completed: 98
Blocked investigations: 5
Studio visualization verified: 105
```

These numbers are illustrative.

Use actual measured counts.

Distinguish:

- Dataset support.
- Data availability.
- Prepared examples.
- Real execution.
- Evaluation.
- UI verification.

A prepared dataset is not necessarily a completed benchmark investigation.

A completed model response is not necessarily a correct answer.

---

# PART VII — REAL EXECUTION PLAN

# 41. REAL SERVICE READINESS

Inspect the current deployment.

Previously reported environment:

```text
64 logical CPUs
4 NVIDIA L40S GPUs
Qwen3-VL-8B-Instruct
Local vLLM service
SAM3
OCR
Depth Anything 3
Tool router
```

Verify the actual current availability.

Check:

- Qwen model service.
- SAM3.
- OCR.
- Depth estimation.
- Camera trajectory support.
- Tool router.
- Auxiliary search summarization model.
- Text search.
- Reverse image search.
- Webpage retrieval.
- Coding capability.
- Evaluation judges.

A healthy router does not establish that every tool backend is healthy.

Use actual capability-level probes where appropriate.

Preserve existing service processes.

Do not terminate unrelated GPU jobs.

---

# 42. BOUNDED EXECUTION STRATEGY

The user explicitly requests that benchmark examples be implemented and executed.

The minimum Table 1 target alone requires 110 genuine example investigations.

The broader primary collection requires approximately 145 examples, before subset aliases, grouping requirements, and optional inherited datasets.

This is a meaningful inference workload.

Do not immediately run every example under every scheduler mode and worker configuration.

Instead, use a staged execution strategy.

## Stage A — Loader and input verification

For every benchmark:

- Prepare the selected examples.
- Validate their input images.
- Validate prompts.
- Verify task formats.
- Verify reference sealing.
- Verify evaluator availability.

No expensive inference is needed for this stage.

## Stage B — Controlled integration tests

Use representative fixtures for each task type.

Test:

- Runtime integration.
- Artifact handling.
- Structured predictions.
- Evaluator bridge.
- Studio visualization.

These are software correctness tests, not real benchmark results.

## Stage C — One real readiness investigation per benchmark

Execute one selected real example per benchmark where the required services are available.

Verify the complete path.

Resolve integration errors before running the remaining examples.

## Stage D — Complete the five-example collections

Execute the remaining selected examples.

At minimum, aim to complete five genuine real investigations per Table 1 benchmark.

Then complete the additional published benchmark collections.

## Stage E — Optional matched performance comparisons

After basic coverage succeeds, select a small representative subset for comparisons between OFF, E4, optimized E5, and further E5.

Do not multiply the entire collection by every policy unless specifically authorized.

---

# 43. REAL EXPERIMENT RESOURCE BUDGET

Before launching the real suite, produce a bounded execution manifest containing:

```text
Number of benchmarks
Number of selected examples
Maximum real run count
Worker count per run
Maximum model requests per run
Maximum tool calls per run
Maximum search calls per run
Aggregate request cap
Maximum retries
Maximum execution duration
Potential paid service costs
Required GPU services
```

Use available local services and cached models where possible.

Respect the user's request to execute the benchmark collection.

However, obtain additional authorization for:

- Large GPU sweeps beyond the benchmark coverage run.
- Paid search APIs.
- Paid model judging.
- External image hosting.
- Large gated dataset downloads.
- Resource limits exceeding the declared experiment budget.

Continue all unblocked offline and local work.

Do not silently abandon the benchmark suite because one external service is missing.

---

# 44. DEFAULT REAL EXECUTION CONFIGURATION

Use an existing compatible PARSEC-VL configuration.

A reasonable initial reference configuration is:

```text
Model: Existing Qwen3-VL-8B-Instruct
Logical workers: 1
Tool scheduler: E5
Performance profile: further
Plan guidance: unchanged
Memory: existing supported setting
Tool budgets: explicitly recorded
```

This keeps the initial benchmark integration workload bounded.

Also verify that every task type works with the existing multi-worker architecture.

Use representative real investigations with two or more workers where resources permit.

The core requirement is not to make every benchmark use four workers.

It is to establish that the benchmark tasks are compatible with the actual PARSEC-VL multi-agent runtime.

Do not change the default configuration across examples without recording the difference.

Use separate manifests for different execution configurations.

---

# 45. DO NOT FORCE PARALLELISM

The earlier real FSC147 evaluation produced zero declared action plans.

Other downstream tasks may provide more parallelism opportunities, but this remains untested.

Record:

- Number of eligible model decisions.
- Plan proposals.
- Valid plans.
- Invalid plans.
- Independent operations.
- Dependent operations.
- Actual overlapping execution.
- Speculative branch decisions.
- Model-request counts.
- Tool-call counts.

Do not modify benchmark prompts to force the model to generate plans in the primary coverage run.

Do not create controller-generated parallel plans and describe them as model-generated.

If useful plans emerge naturally, preserve their complete traces.

If no plans emerge, report that finding.

A valid benchmark investigation may be entirely sequential.

---

# 46. RUN COMPLETION AND FAILURE HANDLING

Every selected example must have a persistent status.

Use a clear state model such as:

```text
NOT_PREPARED
PREPARED
READY
RUNNING
COMPLETED
FAILED
TIMED_OUT
BUDGET_EXHAUSTED
BLOCKED_BY_SERVICE
BLOCKED_BY_DATA
BLOCKED_BY_AUTHORIZATION
EVALUATION_PENDING
EVALUATED
```

Record failure causes.

Retain partial traces.

Do not hide failed investigations.

Retries must be bounded and recorded separately.

Do not repeatedly retry incorrect answers until the model happens to answer correctly.

If an example fails because its source image is genuinely unavailable, record the excluded sample identity and select a replacement according to the frozen sampling rule.

Do not replace examples merely because they are difficult.

---

# PART VIII — EXPERIMENTAL ANALYSIS

# 47. NEW RESEARCH OPPORTUNITY: COMPARE DOWNSTREAM TASK BEHAVIOR

The expanded benchmark suite provides an opportunity to understand how different visual reasoning workloads interact with PARSEC-VL.

For each domain, measure:

```text
Mean model-request count
Mean logical tool-call count
Mean physical tool-call count
Tool capability distribution
Model-request latency
Tool execution latency
Plan proposal rate
Actual parallel overlap
Dependency-chain length
Planning overhead
Speculative waste
Completion rate
Answer quality
```

The goal is to understand which task domains expose meaningful opportunities for parallel computing.

Do not assume that search and spatial reasoning necessarily produce more parallelism.

Test that hypothesis.

---

# 48. ANALYZE ACTUAL TOOL COMPOSITION

For each benchmark and domain, summarize actual capability use.

For example:

| Capability | Counting | Search | General VQA | Spatial |
|---|---:|---:|---:|---:|
| Grounding | Measured | Measured | Measured | Measured |
| OCR | Measured | Measured | Measured | Measured |
| Zoom | Measured | Measured | Measured | Measured |
| Depth | Measured | Measured | Measured | Measured |
| Camera trajectory | Measured | Measured | Measured | Measured |
| Text search | Measured | Measured | Measured | Measured |
| Image search | Measured | Measured | Measured | Measured |
| Webpage visit | Measured | Measured | Measured | Measured |
| Coding | Measured | Measured | Measured | Measured |

Do not populate the table with expected behavior.

Use actual execution records.

This analysis may reveal that different benchmarks exercise different subsets of the runtime.

---

# 49. IDENTIFY REAL PARALLELISM OPPORTUNITIES

Analyze the actual investigations.

Potential opportunities include:

- Independent image searches.
- Complementary search queries.
- Grounding and OCR on the same image.
- Independent grounding across different input images.
- Depth estimation and object localization.
- Several independent visual observations.
- Alternative retrieval strategies.

Also identify genuinely serial dependencies.

For example:

```text
Grounding
    ↓
Crop
    ↓
OCR
```

or:

```text
Search
    ↓
Select source
    ↓
Visit webpage
```

Do not declare dependent operations independent merely because parallel execution would be faster.

Report the available parallelism and realized overlap.

---

# 50. OPTIONAL MATCHED MULTI-DOMAIN PERFORMANCE STUDY

After the benchmark coverage run, choose a small set of representative tasks spanning the four main domains.

Freeze the selected examples.

Compare:

```text
OFF
E4
E5 optimized
E5 further
```

Keep the same:

- Inputs.
- Official prompts.
- Model settings.
- Eligible tools.
- Worker counts.
- Budgets.
- Evaluation procedures.
- Hardware allocation.

Measure latency and quality.

Use paired task comparisons.

The goal is to determine whether PARSEC-VL's performance characteristics differ across downstream tasks.

Do not claim a pure scheduler speedup when model trajectories differ.

Do not claim statistically significant benchmark-wide improvements from five examples per dataset.

---

# PART IX — REQUIRED COMMAND-LINE WORKFLOWS

# 51. UNIFIED BENCHMARK COMMANDS

Extend existing repository entry points.

Avoid creating numerous unrelated scripts.

Provide a clear workflow for:

1. Listing all supported benchmarks.
2. Inspecting benchmark readiness.
3. Preparing selected examples.
4. Inspecting an example without inference.
5. Running one example.
6. Running a five-example benchmark collection.
7. Running all Table 1 benchmark collections.
8. Running additional official benchmarks.
9. Evaluating completed predictions.
10. Opening the Investigation Studio.
11. Resuming incomplete benchmark runs.
12. Generating coverage and performance reports.

An illustrative CLI design is:

```bash
python scripts/parsec.py benchmarks list

python scripts/parsec.py benchmarks status

python scripts/parsec.py benchmarks prepare \
    --suite table1 \
    --num-examples 5 \
    --seed 654

python scripts/parsec.py benchmarks run \
    --dataset RealWorldQA \
    --num-examples 5 \
    --tool-scheduler e5 \
    --performance-profile further

python scripts/parsec.py benchmarks evaluate \
    --run-dir <run-directory>

python scripts/parsec.py benchmarks report
```

These are proposed interfaces.

Adapt them to the existing CLI.

Do not document flags that have not actually been implemented.

---

# 52. PRESERVE THE EXISTING SINGLE-EXAMPLE RUNNER

The current command should remain usable:

```bash
python scripts/run_studio_dataset_task.py \
    --dataset FSC147_val \
    --row 0 \
    --inspect-only
```

Generalize it so equivalent commands work for other supported datasets.

Examples:

```bash
python scripts/run_studio_dataset_task.py \
    --dataset RealWorldQA \
    --row <prepared-row> \
    --inspect-only
```

```bash
python scripts/run_studio_dataset_task.py \
    --dataset MMSIBench_wo_circular \
    --row <prepared-row> \
    --inspect-only
```

```bash
python scripts/run_studio_dataset_task.py \
    --dataset FSCD_147_bbox_val \
    --row <prepared-row> \
    --inspect-only
```

Use actual prepared sample positions in final documentation.

Preserve `--inspect-only` as a no-inference operation.

---

# 53. BATCH EXECUTION AND RESUME

The benchmark batch runner should support:

- Frozen example manifests.
- Dataset-specific execution profiles.
- Unique run IDs.
- Per-example result directories.
- Bounded concurrency.
- Safe checkpointing.
- Resume of incomplete examples.
- Separate evaluation.
- Persistent failure logs.

Do not overwrite completed historical results.

A resumed benchmark run must verify:

- Source identity.
- Dataset revision.
- Sample manifest.
- Effective runtime configuration.
- Model identity.
- Evaluation configuration.

If an incompatible configuration changes, create a new experiment identity.

Do not merge incompatible outputs into one benchmark result.

---

# PART X — OUTPUT ARTIFACTS AND REPRODUCIBILITY

# 54. BENCHMARK OUTPUT ORGANIZATION

Store generated benchmark runs under the existing ignored output structure.

For example:

```text
outputs/
    parsec_vl/
        benchmarks/
            <suite-id>/
                manifest.json
                coverage.json
                service_readiness.json

                FSC147_val/
                    selected_examples.json
                    predictions.json
                    evaluation/
                    runs/

                CountQA/
                    selected_examples.json
                    predictions.json
                    evaluation/
                    runs/

                RealWorldQA/
                    selected_examples.json
                    predictions.json
                    evaluation/
                    runs/

                ...

                figures/
                screenshots/
                SUMMARY.md
                REPORT.md
```

Adapt this layout to the existing evaluator and Studio run discovery.

Do not maintain multiple unnecessary copies of large images.

Use stable artifact references and existing artifact-storage conventions.

Ensure every completed run is discoverable by the Studio.

---

# 55. PER-EXAMPLE REQUIRED ARTIFACTS

For each completed investigation, preserve the existing applicable artifacts, including:

```text
Label-free input metadata
Input artifact references
Effective configuration
Run manifest
Event stream
Worker trajectories
Coordinator trajectory
Tool observations
Tool output artifacts
Budget ledger
Final prediction
Run completion state
Timing measurements
Evaluation result
```

For appropriate tasks, also preserve:

```text
Detection sidecars
Original and derived images
Depth maps
Camera trajectory data
Retrieved source metadata
Judge evaluation records
```

The stored results must be sufficient to replay the investigation without rerunning the model.

Do not require live inference merely to browse a previously completed benchmark example.

---

# 56. DATA AND ARTIFACT LICENSES

Record the source and license of each benchmark collection.

The ability to download a benchmark does not automatically grant permission to redistribute its images.

Keep data and large generated results outside the tracked source tree.

Do not include restricted dataset contents, model checkpoints, private credentials, or unauthorized images in a public source archive.

Provide manifests and reproducible preparation commands.

A local replay collection can reference authorized local data.

---

# PART XI — SOFTWARE TESTING

# 57. PRESERVE THE EXISTING VERIFICATION FOUNDATION

Before implementation, record the current repository state.

Run appropriate baseline checks.

The previous final implementation passed:

```text
871 Python tests
451 subtests
351 browser checks
27 full-verifier stages
```

Do not remove existing tests merely to simplify benchmark integration.

New tests should increase coverage.

The exact final test count may change.

---

# 58. DATASET REGISTRY TESTS

Verify:

- Every required Table 1 identifier is recognized.
- Additional benchmark identifiers are discoverable.
- Subset aliases resolve correctly.
- Dataset listing does not trigger unwanted downloads.
- Unknown dataset identifiers are handled safely.
- Dataset readiness states are accurate.
- Missing data produces explicit errors.
- Sample identity remains reproducible.
- Group selection preserves required semantics.

---

# 59. BENCHMARK INPUT TESTS

Create representative tests for:

1. Single-image counting.
2. Bounding-box detection.
3. Multi-category grounding.
4. Multiple-choice VQA.
5. Yes/no VQA.
6. Free-form VQA.
7. Multi-image spatial reasoning.
8. Multi-image search.
9. Numerical spatial reasoning.
10. Supported text-only input.
11. Missing or corrupted image.
12. Incorrect image ordering.
13. Empty prompt.
14. Legitimately empty detection output.

Use controlled test fixtures.

Then verify real selected examples through the actual loaders.

---

# 60. EVALUATION TESTS

Verify:

- Correct evaluator selection.
- Count parsing.
- Multiple-choice parsing.
- Yes/no parsing.
- Accepted-answer handling.
- Bounding-box coordinate conversion.
- Category-label mapping.
- Confidence-score modes.
- Correct subset annotation scope.
- Grouped metrics.
- Numerical relative accuracy.
- Judge-unavailable behavior.
- Malformed predictions.
- Failed investigations.

Compare evaluator-bridge outputs against the direct existing evaluator where feasible.

Do not accept a new evaluation implementation that produces incompatible scores for identical inputs.

---

# 61. GROUND-TRUTH SECURITY TESTS

Verify that official answers cannot appear in:

- Model prompts.
- Coordinator assignments.
- Worker messages.
- Tool inputs.
- Runtime metadata.
- Public event streams.
- Public dataset previews.
- Agent-accessible generated code files.

Test authorized post-completion release.

Test unauthorized access rejection.

Test incorrect sample identity.

Test mismatched image hashes.

Test altered dataset revisions.

Test replay before the original answer-release event.

Do not allow a terminal run's reference annotations to appear in an earlier replay state.

---

# 62. MULTI-AGENT AND PARSEC-VL TESTS

Verify representative task types under the existing runtime.

Include:

- One worker.
- Two workers.
- Four workers in controlled fixtures.
- Memory enabled and disabled.
- Peer communication enabled and disabled.
- OFF.
- Sequential scheduler.
- Parallel scheduler.
- E5 further profile.

Use selected representative combinations rather than an unnecessarily large factorial suite.

Require:

- Correct completion.
- No budget violations.
- Correct task context.
- Stable artifact ownership.
- No cross-agent evidence leakage.
- Correct task-specific final output.
- Existing speculation semantics preserved.

Do not require actual plans in tests using a model that chooses not to generate them.

Use controlled plans when testing the scheduler itself.

---

# PART XII — COMPREHENSIVE BROWSER VERIFICATION

# 63. VERIFY EVERY SELECTED EXAMPLE IN THE UI

This is a mandatory requirement.

Do not consider the benchmark integration complete merely because its Python runner works.

Every selected benchmark example must be verified through the actual Investigation Studio.

For prepared examples, verify:

- Benchmark discoverability.
- Correct sample identity.
- Correct question.
- Correct ordered input images.
- Correct task type.
- Correct launch command.
- Ground truth remains sealed.

For every completed real investigation, verify:

- Run discoverability.
- Correct benchmark association.
- Correct example association.
- Actual final answer.
- Complete recorded tool evidence.
- Correct evaluation status.
- Actual reference data where authorized.
- Replay.
- No unexpected console errors.

Use automated browser tests to check the entire selected-example collection.

A screenshot of one example does not establish that every example works.

---

# 64. REQUIRED BROWSER TEST COVERAGE

For every benchmark, verify at least:

1. Dataset selection.
2. Example selection.
3. Input rendering.
4. Multiple-image navigation when applicable.
5. Correct question and answer format.
6. Run selection.
7. Worker/coordinator rendering.
8. Tool evidence.
9. Final prediction.
10. Reference policy.
11. Evaluation display.
12. Replay behavior.

Also verify task-specific views:

### Grounding

Correct box-to-image association and coordinate conversion.

### Search

Correct source rendering, query association, and source links.

### Spatial reasoning

Correct ordered views, depth artifacts, and spatial evidence.

### General VQA

Correct options, text answers, and evaluation state.

---

# 65. TEST RAPID SWITCHING BETWEEN BENCHMARKS

This is important.

A browser user may switch quickly between:

```text
FSC147
    ↓
MMSearchPlus
    ↓
MMSIBench
    ↓
FSCD-LVIS
    ↓
RealWorldQA
```

Verify that asynchronous responses from an earlier selection cannot overwrite the current selection.

Prevent:

- Stale images.
- Stale ground truth.
- Stale tool evidence.
- Incorrect run association.
- Incorrect predicted answers.
- Old bounding boxes on new images.
- Incorrect benchmark metrics.

Use request identity checks and existing stale-response protections.

---

# 66. UI PERFORMANCE AND LARGE COLLECTIONS

The expanded collection may contain hundreds of recorded examples and runs.

The Studio must remain responsive.

Use:

- Pagination or appropriate incremental rendering.
- Lazy artifact loading.
- Thumbnail previews.
- Efficient run indexing.
- Cached public metadata.
- Existing replay mechanisms.

Do not load every large image, trajectory, depth map, or detection overlay simultaneously.

Do not trigger dataset downloads when the user opens the benchmark explorer.

Preserve compatibility with smaller screens and existing compact worker layouts.

---

# 67. SCREENSHOTS AND VISUAL EVIDENCE

Capture verified screenshots of the final Studio.

At minimum, provide:

1. Complete benchmark explorer.
2. Grounded-perception benchmark selection.
3. Counting investigation.
4. Single-category detection investigation.
5. Dense FSCD-LVIS detection.
6. Multi-category ODinW investigation.
7. Visual search investigation with actual source evidence.
8. Multi-image MMSearch-Plus investigation.
9. General multiple-choice VQA investigation.
10. Yes/no hallucination investigation.
11. Free-form VQA investigation.
12. Multi-image spatial reasoning investigation.
13. Actual depth or camera evidence, when generated.
14. PARSEC-VL Gantt timeline.
15. Plan/DAG view for an actual available plan.
16. Benchmark-specific final evaluation.
17. Reference sealed before completion.
18. Authorized reference available after completion.
19. Light theme.
20. Dark theme.

For each benchmark, save at least one representative screenshot.

Generate a browser verification manifest containing the results for every selected example.

If a screenshot represents a controlled fixture, label it FIXTURE.

Do not use a fabricated screenshot as evidence of actual benchmark execution.

---

# PART XIII — REQUIRED EXPERIMENTAL REPORTS

# 68. COMPLETE BENCHMARK COVERAGE MATRIX

Produce a consolidated table covering all 22 Table 1 benchmarks.

Use actual counts.

| Benchmark | Selected | Prepared | Real runs completed | Evaluated | Studio verified | Status |
|---|---:|---:|---:|---:|---:|---|
| FSC147 | Actual | Actual | Actual | Actual | Actual | Actual |
| CountQA | Actual | Actual | Actual | Actual | Actual | Actual |
| FSCD-147 | Actual | Actual | Actual | Actual | Actual | Actual |
| FSCD-LVIS | Actual | Actual | Actual | Actual | Actual | Actual |
| ODinW-13 | Actual | Actual | Actual | Actual | Actual | Actual |
| MMSearch | Actual | Actual | Actual | Actual | Actual | Actual |
| MMSearch-Plus | Actual | Actual | Actual | Actual | Actual | Actual |
| RealX-Bench | Actual | Actual | Actual | Actual | Actual | Actual |
| FVQA | Actual | Actual | Actual | Actual | Actual | Actual |
| HLE-VL | Actual | Actual | Actual | Actual | Actual | Actual |
| BrowseComp-VL | Actual | Actual | Actual | Actual | Actual | Actual |
| RealWorldQA | Actual | Actual | Actual | Actual | Actual | Actual |
| SimpleVQA | Actual | Actual | Actual | Actual | Actual | Actual |
| HallusionBench | Actual | Actual | Actual | Actual | Actual | Actual |
| FREAK-VQA | Actual | Actual | Actual | Actual | Actual | Actual |
| FREAK-MCQ | Actual | Actual | Actual | Actual | Actual | Actual |
| V* | Actual | Actual | Actual | Actual | Actual | Actual |
| MMSI-Bench | Actual | Actual | Actual | Actual | Actual | Actual |
| ERQA | Actual | Actual | Actual | Actual | Actual | Actual |
| EmbSpatial-Bench | Actual | Actual | Actual | Actual | Actual | Actual |
| SparBench | Actual | Actual | Actual | Actual | Actual | Actual |
| MindCube | Actual | Actual | Actual | Actual | Actual | Actual |

Provide corresponding tables for extended, additional, and inherited benchmark coverage.

Do not replace this matrix with a vague statement that all datasets are supported.

---

# 69. PER-BENCHMARK QUALITY AND PERFORMANCE TABLE

For each executed benchmark, report:

```text
Number of distinct examples
Number of completed investigations
Official subset evaluation metric
Observed subset score
Mean answer-ready latency
Latency variability
Mean model-request count
Mean physical tool-call count
Plan proposal count
Executed parallel-plan count
Actual overlapping tool intervals
Speculation count
Evaluation configuration
```

Use appropriate metrics.

Do not calculate a universal accuracy average across incompatible scoring protocols.

Do not present the five-example subset scores as reproduced Table 1 scores.

---

# 70. DOMAIN-LEVEL ANALYSIS

Compare the observed behavior of:

```text
Grounded perception
Visual search and deep research
General VQA and hallucination
Spatial reasoning
```

Explain:

- Which tasks used tools most often?
- Which tasks used multiple capabilities?
- Which tasks used multiple input images?
- Which tasks exposed independent operations?
- Which tasks remained predominantly sequential?
- Which tasks generated action plans?
- Which tasks exercised the optimized planning path?
- Which tasks encountered resource contention?
- Which tasks benefited from speculation?
- Which tasks introduced new integration limitations?

These questions are particularly relevant to the PARSEC-VL research paper.

They help determine whether the earlier lack of real parallel-plan adoption was specific to the counting workload or more general.

Do not assume a conclusion before measuring it.

---

# 71. REQUIRED FIGURES

Generate readable figures from actual results.

Include:

1. Benchmark coverage by domain.
2. Number of prepared versus completed versus evaluated examples.
3. Tool-capability distribution across benchmark domains.
4. Model-request count across task categories.
5. Physical tool-call count across task categories.
6. Plan-adoption rate by benchmark/domain.
7. Actual tool-overlap behavior.
8. Answer-ready latency by task category.
9. Planning and speculation activity.
10. Representative multi-image execution timeline.
11. Representative actual search investigation.
12. Benchmark-specific quality diagnostics.

If comparative performance experiments are authorized and completed, add:

- OFF versus E5 latency comparison.
- Quality versus latency tradeoffs.
- Task-specific speculation benefits and waste.

Label all figures correctly as REAL, FIXTURE, or SYNTHETIC.

Do not fabricate missing empirical figures.

---

# PART XIV — FINAL VERIFICATION AND DELIVERY

# 72. SOURCE SAFETY AND HISTORICAL PRESERVATION

Before editing:

```bash
pwd
git status --short
git branch --show-current
git rev-parse HEAD
```

Preserve a reproducible snapshot of the starting implementation.

Do not:

- Reset the repository.
- Discard existing changes.
- Delete historical experiments.
- Restore unrelated archived BITE research.
- Overwrite prior benchmark results.
- Replace the existing PARSEC-VL implementation with upstream OpenVLHarness.
- Commit or push.

Use upstream source selectively when an existing benchmark adapter requires restoration or correction.

Document any upstream-derived changes.

Preserve license and attribution notices.

---

# 73. FINAL VERIFICATION

After implementation, run:

```bash
bash scripts/verify_parsec.sh --quick
```

and the existing full verifier:

```bash
bash scripts/verify_parsec.sh --full
```

Inspect the scripts before execution.

Use the existing source-identity-checked resumable verification when necessary.

Run the expanded benchmark test suite.

Run all required browser checks.

Verify:

- Python tests.
- PARSEC scheduler tests.
- Monte Carlo tests.
- Speculation tests.
- Dataset registry tests.
- Benchmark evaluator tests.
- Ground-truth security tests.
- Multi-image tests.
- Studio tests.
- JavaScript syntax.
- Python lint.
- Packaging.
- Source export.
- Offline replay.

All final verification stages should refer to the same final source identity.

Do not combine unrelated PASS records from incompatible source states.

---

# 74. ADVISOR DEMONSTRATION

Provide a simple, reliable workflow for demonstrating different downstream tasks to the advisor.

The user should be able to start the Studio and browse the prepared benchmark collection.

The demonstration should include representative examples of:

```text
Object counting
Open-vocabulary grounding
Dense detection
Multiple-choice VQA
Open-ended VQA
Hallucination evaluation
Visual search
Deep research
Multi-image spatial reasoning
```

Provide an offline replay mode using genuine previously recorded investigations.

Do not require every model and search service to be live just to demonstrate the saved results.

Where services are healthy and authorized, provide the exact command for launching a fresh investigation.

The user should be able to switch benchmarks without changing Python source code.

---

# 75. DOCUMENTATION DELIVERABLES

Update the existing README and relevant documentation.

Create one focused multi-benchmark integration document, for example:

```text
docs/BENCHMARKS.md
```

Include:

- Supported benchmark catalog.
- Official data sources.
- Required services.
- Data preparation.
- Five-example manifests.
- Task formats.
- Evaluation rules.
- Single-example execution.
- Batch execution.
- Resume.
- Studio usage.
- Actual verification status.
- Known blockers.

Create a generated benchmark coverage report under `outputs/`.

Avoid excessive documentation files.

---

# 76. REQUIRED FINAL RESPONSE FROM CODEX

Return a comprehensive engineering report organized as follows.

## A. Starting state

- Repository identity.
- Existing dataset loaders.
- Existing runtime limitations.
- Existing Studio limitations.
- Available data and services.

## B. Original paper benchmark coverage

- All 22 Table 1 benchmarks.
- Extended benchmarks.
- Additional grounded-perception benchmarks.
- Subset aliases.
- Other registered loaders.

## C. Data preparation

For every benchmark:

- Official data source.
- Prepared split.
- Number of available examples.
- Selected sample identities.
- Data revision.
- Download or licensing limitations.

## D. Runtime changes

Explain:

- Generalized task contract.
- Multi-image handling.
- Task-aware coordinator behavior.
- Structured prediction support.
- Existing scheduler integration.
- Capability configuration.

## E. Evaluation changes

Explain:

- Official evaluator bridge.
- Task-specific metrics.
- Ground-truth sealing.
- Judge integration.
- Subset and group handling.
- Reference resolver.

## F. Real execution results

Provide the complete benchmark coverage matrix.

State exactly:

- How many distinct real examples ran.
- How many completed.
- How many failed.
- How many were evaluated.
- Which benchmarks remain blocked.

## G. Scientific findings

Summarize:

- Tool-use patterns across domains.
- Action-plan adoption.
- Actual parallel operations.
- Model requests.
- Planning and speculation behavior.
- Real performance observations.
- Remaining limitations.

## H. Investigation Studio

Explain:

- Dataset explorer.
- Example selection.
- Multi-image support.
- Task-specific evidence.
- Search visualization.
- Spatial visualization.
- Reference-answer display.
- Performance visualization.

Provide screenshot paths.

## I. Browser verification

Report:

- Number of benchmarks checked.
- Number of examples checked.
- Number of completed run replays checked.
- Number of browser checks.
- Failures and known limitations.

## J. Automated tests

Report:

- Tests executed.
- Passed.
- Failed.
- Skipped.
- Subtests.
- Lint.
- Packaging.
- Final source identity.

## K. Reproduction commands

Provide exact tested commands for:

1. Listing benchmarks.
2. Preparing all Table 1 collections.
3. Running one selected example.
4. Running five examples from one benchmark.
5. Running all prepared benchmark collections.
6. Evaluating completed runs.
7. Starting Studio.
8. Opening recorded demonstrations.
9. Running full verification.

## L. Remaining blockers

Clearly state:

- Missing dataset access.
- Missing annotations.
- Search API requirements.
- External-service requirements.
- Judge requirements.
- Authorization requirements.
- Incomplete benchmark support.

Do not hide these issues behind an overall PASS label.

---

# 77. FINAL ACCEPTANCE CRITERIA

## Dataset coverage

- [ ] All 22 Table 1 benchmark identifiers available.
- [ ] At least five genuine examples selected per Table 1 benchmark.
- [ ] Official evaluation split and sample identity preserved.
- [ ] Extended search benchmarks integrated.
- [ ] PixmoCount integrated.
- [ ] Federated LVIS integrated or explicitly blocked by data requirements.
- [ ] Official subset aliases supported.
- [ ] Other registered downstream tasks inventoried.
- [ ] No fabricated benchmark examples.

## Runtime integration

- [ ] Counting works.
- [ ] Single-category grounding works.
- [ ] Multi-category grounding works.
- [ ] Multiple-choice VQA works.
- [ ] Yes/no VQA works.
- [ ] Open-ended VQA works.
- [ ] Multi-image inputs work.
- [ ] Search task integration works.
- [ ] Spatial reasoning integration works.
- [ ] Supported numerical predictions work.
- [ ] Original PARSEC-VL policies remain available.
- [ ] No mandatory task information lost.

## Real execution

- [ ] Five genuine real investigations completed per benchmark wherever required services and data are available.
- [ ] Every executed example has a recorded result.
- [ ] No fabricated tool observations.
- [ ] No incorrect results silently removed.
- [ ] Blocked real runs explicitly identified.
- [ ] All experiment budgets respected.

## Evaluation

- [ ] Official benchmark evaluator reused.
- [ ] Correct task-specific metric.
- [ ] Correct sample and annotation scope.
- [ ] Correct handling of grouped benchmarks.
- [ ] Ground-truth data sealed from inference.
- [ ] Authorized post-run reference release.
- [ ] No false correctness labels.

## Investigation Studio

- [ ] All prepared benchmarks discoverable.
- [ ] All selected examples discoverable.
- [ ] Every completed investigation visible.
- [ ] Correct input image association.
- [ ] Multiple-image navigation.
- [ ] Detection overlays.
- [ ] Search evidence.
- [ ] Spatial evidence.
- [ ] Task-appropriate worker cards.
- [ ] Correct final answer rendering.
- [ ] Official evaluation result rendering.
- [ ] Existing timeline and PARSEC views preserved.
- [ ] Replay works.
- [ ] No stale cross-example state.

## Verification

- [ ] Existing tests preserved.
- [ ] New benchmark tests added.
- [ ] Browser checks cover every selected example.
- [ ] Full verifier completed against final source identity.
- [ ] Historical research results preserved.
- [ ] Reproduction commands tested.
- [ ] Documentation updated.
- [ ] No commits or pushes made.

---

# 78. NON-NEGOTIABLE RESTRICTIONS

Do not:

- Change the main PARSEC-VL research methodology.
- Replace the scheduler or planning algorithms.
- Replace Qwen merely to improve benchmark scores.
- Train or fine-tune a new model.
- Convert all downstream tasks into counting tasks.
- Ignore official benchmark prompts.
- Drop multiple input images.
- Lose the original image order.
- Invent datasets, examples, labels, tool results, or citations.
- Substitute synthetic examples for the required genuine benchmark examples.
- Treat a registered loader as a verified working benchmark.
- Force parallel action plans into the primary real benchmark evaluation.
- Claim model-generated parallelism when the controller generated the plan.
- Disable necessary capabilities without disclosure.
- Expose reference answers before completion.
- Allow generated code to access sealed labels.
- Evaluate the best worker retrospectively instead of the actual final prediction.
- Report subset scores as full-benchmark scores.
- Silently remove difficult or incorrect examples.
- Use unsupported metrics.
- Claim a real speedup without matched evidence.
- Claim every benchmark works when some are blocked.
- Fabricate Studio screenshots.
- Build a separate replacement UI.
- Launch uncontrolled inference sweeps.
- Incur unauthorized paid API costs.
- Disclose credentials.
- Delete historical experiments.
- Commit or push.

---

# FINAL INSTRUCTION

The original OpenVLHarness research paper evaluates a broad range of visual reasoning tasks.

PARSEC-VL should not remain limited to demonstrating object counting.

Your task is to transform the existing benchmark-specific execution workflow into a generalized, fully observable, multi-benchmark PARSEC-VL system.

Preserve the original parallel-computing methodology.

Reuse the existing official dataset loaders, evaluation framework, agent runtime, tool services, and Investigation Studio.

Prepare at least five genuine examples for every Table 1 benchmark, then extend coverage to the additional official benchmark collection and other available registered tasks.

Execute real investigations under bounded, authorized resources.

Evaluate each prediction using the correct benchmark protocol.

Ensure every selected example and every completed investigation can be inspected properly in the Studio.

The final system should allow the user to demonstrate:

- Counting.
- Grounding.
- Detection.
- General visual question answering.
- Hallucination evaluation.
- Visual search.
- Deep research.
- Spatial reasoning.
- Multi-image reasoning.
- Actual PARSEC-VL parallel execution wherever the task and model expose it.

The expanded benchmark collection must also provide meaningful research evidence about whether different downstream tasks expose different opportunities for parallel reasoning, planning, and speculation.

**Do not stop at a design document, dataset inventory, or dropdown implementation. Prepare the data, integrate the runtime, execute the benchmark examples, evaluate the predictions, verify the actual visualization, and deliver complete reproducible results.**

If a particular dataset or service remains unavailable, identify the exact blocker and complete all unblocked work.

Do not claim full real benchmark coverage until the evidence supports it.

Do not commit or push changes.