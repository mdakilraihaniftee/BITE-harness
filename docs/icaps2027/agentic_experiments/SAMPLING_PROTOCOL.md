# Sampling protocol

The implementation is in `openvlharness/parsec_vl/agentic/sampling.py`, plus the
population builders in `suite.py`. Manifests are written by
`scripts/parsec_vl/experiments/prepare_manifests.py --mode {smoke,minor,full}` to
`outputs/parsec_vl/icaps2027-agentic-experiments/_manifests/<mode>/`. Every run also writes
its own `sample_manifest.json` with a `manifest_fingerprint`.

## 1. Frozen, outcome-blind order

* The order comes from `evaluation_kit.dataset.benchmark_suite.candidate_order` with seed
  **654**: stratified round-robin over the catalog's subtype column.
* HallusionBench is drawn as complete (l2-category, figure-set) groups, and ODinW is
  stratified by domain.
* Nothing in sampling reads answers, model outputs, scheduler outcomes or speed-ups.

## 2. Nesting

| Mode | Units taken |
|---|---|
| full | first N units of each dataset's order (per-experiment target) |
| minor | first k units of the **same** order, so minor ⊂ full |
| smoke | first 1–2 units of selected datasets, so smoke ⊂ minor |
| development | units from the block after position 60 (`FULL_BLOCK`), **disjoint** from every confirmatory population |

`prepare_manifests.py` verifies that the development set is disjoint from the full E1
population. Both smoke and minor reported `development disjoint from full E01: True`.
Profiling (E0) and live diagnostics use development examples only.

## 3. Conditional investigations

There are four families. Each draws benchmark examples from two datasets:

| Family | Datasets |
|---|---|
| grounding_counting | CountQA, FSC147_val |
| inspection_ocr | VStarBench, FREAK_MCQ |
| spatial_depth | SparBench_tiny, ERQA |
| multi_image | MMSIBench_wo_circular, MindCubeBench_tiny_raw_qa |

Case *c* of a family uses the declared structure `FAMILY_SCHEDULE[c mod 12]`:

* the ten structure classes: independent_parallel, observation_dependent,
  multi_conditional, binding_budget, shared_resource_competition,
  resource_delayed_observation, useful_speculation, harmful_speculation,
  waiting_preferable, no_improvement_possible;
* plus resource_delayed_observation:shared_blocking and a second useful_speculation case.

E2 uses `per_family` cases per family:

| Mode | Cases per family | Plans |
|---|---:|---:|
| smoke | 1 (2 families, 2 structures) | 2 |
| minor | 3 | 12 |
| full | 12 | 48 |

## 4. Prospective subset rule (E3, E4, E4b, E5b, E7, E8, E11, E12, E13)

The k-th selected investigation is structure case `k mod 12` of family
`(k + floor(k/12)) mod 4`.

* The first 12 cover all twelve structures, each family three times.
* Each further block of 12 rotates the family, so 24 investigations cover every structure
  twice with two different families. Up to 48 are all distinct.
* Minor (12) is a prefix of full (24).

The rule is declared in code (`suite.selection_population`) and consults no result. A
regression test asserts 24 distinct plans and the prefix property. This replaced an
earlier `k mod 4` rule that repeated investigation k at k+12. That bug was found while
previewing the full plan, before any minor or full run.

## 5. Grouping and seeds

* **Statistical group:** (dataset, `group_id` or `question_id`, `plan_id`). HallusionBench
  figure sets form one group.
* **Pairing key:** dataset, question, plan, budget level, deadline level, resource
  configuration, workers, perturbation and seed. Methods are paired on the same seed, which
  gives the same duration draws and realized world.
* **Replay seeds:** `[0]` by default. E13 uses `[42, 43, 44]` in minor and full, and
  `--seeds` overrides.

## 6. Distinct-identity reporting

The execution plan reports, per experiment:

* distinct examples or plans;
* method configurations;
* new rollouts;
* reused rollouts;
* already-done rollouts;
* blocked dispositions.

These are the counts required by §173.

## 7. Confirmatory procedure (live-readiness pass, 2026-12-06)

The minor population is a prefix of the full population, so a configuration chosen by
looking at minor outcomes would make the minor examples non-independent evidence. The chosen
procedure combines both safeguards of the design (§28):

1. **Separate development population for every pilot.** All pilots, calibration runs and
   diagnostics use `--split development`, meaning units from position 60 (`FULL_BLOCK`)
   onward of each dataset's frozen order. The largest confirmatory population takes
   50 units (full E1). Development and confirmatory units are therefore disjoint. A test
   (`test_development_split_is_disjoint_from_confirmatory_examples`) and the smoke records
   confirm it: the natural smoke examples CountQA `countqa_0170_q0` and VStarBench
   question 0 both sit at unit index 60.
2. **Configurations frozen before the minor run.** Scheduler, budget, deadline and
   resource configurations, and the frozen E0 development profile
   (`--estimates-profile`), are fixed before `--mode minor`. Each run records
   `source_identity.json` (content hashes of the framework and of the research modules it
   uses), `resolved_config.yaml` and the profile fingerprint. The audit reports any later
   source change (`source identity unchanged since the run`).
3. **Minor is readiness verification only.** Minor results check that the campaign runs end
   to end. They are not independent confirmatory evidence and are never pooled with the full
   run. If a configuration changes after the minor run, record it as a deviation and treat
   the full run as the confirmatory result.

Frozen diagnostic plan sets come from development examples only, with a recorded
`--selection-note`, and are excluded from confirmatory populations:
`_plans/mechanism-diagnostic-dev-20261206{,-b,-c}`. They were selected after a replay survey
on development plans, to find plans where a mechanism or an ablation can make a difference.
That selection is diagnostic and never confirmatory. The method was not tuned on any
benchmark outcome.

## 8. Refinement (2026-12-06): populations, strata and identity separation

**E1P-F frozen agent plans** (`agent_plans.py`):

* **Candidates.** The first `cap` units of each family dataset's frozen order: inspection =
  VStarBench, counting = CountQA, spatial = SparBench_tiny, multi-image = MMSIBench_wo_circular.
  Full scale uses 36 candidates per family; the target is 24 eligible plans per family (96 in
  total). The small pilot uses 4 candidates and a target of 3. The test split starts at offset 0;
  the development split starts at offset 60 (`sampling.FULL_BLOCK`), so the two splits never
  share an identity.
* **Generation and freezing.** The planner (Qwen, frozen prompt, temperature 0, seed 0) gets one
  attempt per candidate; only transport errors are retried, at most twice. Every candidate stays
  in the inventory with its disposition:
  - ELIGIBLE;
  - GENERATION_FAILED, MALFORMED or INVALID;
  - NOT_PHYSICALLY_EXECUTABLE or UNSUPPORTED_MODEL;
  - TOO_FEW_ACTIONS or NOT_CONDITIONAL.

  The plans are frozen (`FROZEN.json`, sha256 per file) before any scheduler runs.
* **Selection.** Execution uses the first 24 eligible plans per family, in candidate order. This
  selection is outcome-blind: no method result is consulted, plans are never regenerated, and
  the prompt is not changed to raise the frequency of conditional plans. A shortfall is reported
  as a shortfall.
* **Planner protocol v2** (`agent_plans.PLANNER_PROTOCOL_VERSION = 2`). The planner receives the
  deployed tool schemas (OCR, grounding, zoom, depth) alongside the plan schema. A plan whose
  actions use unknown argument names, or miss required fields, is NOT_PHYSICALLY_EXECUTABLE.
  This was a defect fix: under v1 the planner invented arguments, and every development rollout
  failed. The question prompt and the instructions did not change. The protocol version and
  the schemas are part of the prompt identity, so a resume never mixes v1 and v2 generations.
* **PILOT finding** (development, 16 candidates, v2): 5/16 eligible (31%).
  - By family: inspection 2/4, counting 3/4, spatial 0/4, multi-image 0/4.
  - Every eligible plan has 2 actions with mandatory = union charge.
  - At the 36-candidate cap this projects about 11 eligible plans per family, short of the
    24-per-family target. The full run reports the realized count; the cap was not raised after
    observing the rate.

**Refined conditional workloads** (`workloads.py`, generator `refined_v2`):

* Plans are built from the family's development or test examples with declared structure
  schedules. REFINED_SCHEDULE has 24 cases per family. The first 8 cases per family form the
  32-plan physical population (E2L/E3L/E4L), and all 24 cases form the 96-plan replay population
  (E2/E3/E4/E4b/E5b).
* CONTENTION_SCHEDULE has 12 cases per family: 48 replay plans (E8) and the first 3 cases per
  family as 12 physical plans (E8L).
* Structures are assigned by case index before execution. They never depend on outcomes.

**Structural strata** (`workloads.strata`; computed before execution and written to
`population.json`):

| Stratum | Definition | Basis |
|---|---|---|
| S-BUD | union charge > worst-case mandatory charge | exact |
| S-SPEC | T_opt < T_wait (speculation can help under the robust objective) | exact when T_opt is the exact optimum, otherwise heuristic |
| S-WAIT | T_opt = T_wait (waiting is optimal) | same |
| S-PAR | single world, no guarded speculation, antichain ≥ 2 | exact |
| S-CONT | a mandatory unguarded action shares a unit-capacity pool with a probe | exact |

* Physical quotas (`common.yaml workloads.quotas`): S-BUD ≥ 12, S-SPEC ≥ 8, S-WAIT ≥ 8,
  S-PAR ≥ 4; contention: S-CONT ≥ 6.
* Quotas are checked and reported before execution. Plans are never added or removed because of
  method performance.

**Development pilot vs confirmatory.** Small campaigns (`--split development`) use only
development identities and are labelled PILOT. Confirmatory runs use the test split, after the
two-stage freeze. Development results are never pooled with confirmatory results.
