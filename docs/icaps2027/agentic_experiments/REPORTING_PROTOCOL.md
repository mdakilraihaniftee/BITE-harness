# Reporting protocol

The implementation is in `reporting.py`, `exhibits.py` and `audit.py`. Reports are generated
from records only. No text is written by hand, and blocked experiments are listed as
blocked.

## 1. Per-experiment outputs (`reporting.finalize`)

| File | Content |
|---|---|
| `REPORT.md` | sections A–J: question; setup and population; execution modes; coverage and dispositions; per-method metrics; paired comparisons with CIs; mechanism evidence; experiment-specific exhibits; limitations; reproduction command |
| `VERIFICATION.md` | verification level and every audit check with pass/fail/warn and detail |
| `PAPER_FINDINGS.md` | research question; evaluated population; comparison; observed effect; exact denominator; uncertainty; mechanism evidence; **negative findings**; **permitted claim**; **unsupported interpretations** |
| `results.csv`, `predictions.jsonl`, `failures.jsonl` | flat results |
| `metrics_by_method.csv`, `metrics_by_dataset.csv` | grouped summaries (`metrics.group_summary`) |
| `paired_comparisons.csv`, `confidence_intervals.json` | treatment vs controls (see STATISTICAL_PROTOCOL) |
| `summary.json` | coverage, by-method metrics, experiment-specific data, verification level |
| `tables/*.{csv,json,md,tex}`, `figures/*.{pdf,png}` | exhibits |
| `audit.json` | audit checks for this experiment |

The treatment is B7 (A0 within E3). The controls are the experiment's configured baselines
(`reporting.CONTROLS`). Records with `population_category = human_diagnostic` are reported
separately as live-path evidence and excluded from metrics and comparisons.

## 2. Run-level aggregation (`reporting.aggregate`)

* `MAIN_PAPER_RESULTS.md`: organized by RQ1–RQ5. For each experiment it gives setup,
  evidence counts, verification level, principal paired comparisons, and pointers to tables,
  figures and findings.
* `SUPPLEMENTARY_RESULTS.md`: the same structure for the supplementary experiments.
* `PAPER_RESULTS_INDEX.md`: every paper exhibit (Table 1–3, Figure 1–2, theory summary,
  supplementary exhibits) with its file path and source experiment.
* `VERIFICATION.md` (run level), `REPRODUCIBILITY.md`, `run_summary.json`, and `tables/`
  (main-paper tables `main_*.{csv,json,md,tex}`). Figures stay in each experiment's
  `figures/` directory.

## 3. Pilot labelling

Smoke and minor runs carry **PILOT (not confirmatory)** in every report header. The audit
checks that this label is present.

## 4. Figures

* Rendered headless (Agg backend), in PDF and PNG.
* Fixed method palette and markers: B7 blue, B3 orange, B6 green, B5 amber, …
* The execution mode is stated on every figure.
* Level plots use **zero-anchored** axes, so that small differences are not exaggerated.
* Timelines are Gantt charts per action, with speculative launches marked.
* When no data exists, a "no data" placeholder is written. A blank chart is never drawn.

## 5. Regeneration

Every report can be regenerated from an existing run without re-execution:

```
python scripts/parsec_vl/experiments/aggregate_results.py --run-dir <run>
python scripts/parsec_vl/experiments/generate_tables.py   --run-dir <run>
python scripts/parsec_vl/experiments/generate_figures.py  --run-dir <run>
python scripts/parsec_vl/experiments/generate_reports.py  --run-dir <run>
python scripts/parsec_vl/experiments/audit_results.py     --run-dir <run> --strict
```

## 6. Independent audit (`audit.py`)

| Check | Rule |
|---|---|
| raw results parse | torn lines reported |
| schema | every record validates |
| manifest coverage | every planned rollout has a record; no record outside the manifest |
| run identity | single configuration fingerprint; records belong to this run |
| labels | no replay or fixture record labelled live; reused records name their origin |
| budget | committed credits recomputed from the timeline (charge per attempt, failed attempts charged, cap) |
| occupancy | pool, global and per-worker capacity respected at all times |
| causality | dependencies complete before start; guards observed before every non-speculative launch |
| timing | start ≤ finish; adoption after the observations; in TRACE_REPLAY, evidence ≤ last completion ≤ drain |
| timeouts | observed elapsed time retained |
| B7 mechanism | every B7 rollout invoked the Phase-4 adapter |
| ablation effect | each ablation changes at least one trace vs A0 (warning otherwise); A8 NOT_APPLICABLE |
| E5b | reference scope and order (LB ≤ OPT ≤ policy) |
| natural scoring | rule re-scoring matches; fixture never scored |
| coverage, tables | stored summaries and tables match the records |
| pilot label | present for smoke and minor |
| run level | source identity unchanged since the run (warning); sample-manifest consistency |
