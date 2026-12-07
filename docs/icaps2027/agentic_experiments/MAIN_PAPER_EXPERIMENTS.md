# Main-paper experiments

> **Update 2026-12-07 (corrections after the SMALL PILOT).** See
> `docs/ICAPS2027_AGENTIC_SMALL_RUN_CORRECTIONS.md`.
>
> - **Fixed:** factorial survivorship bias, E01P schema, reuse accounting, E05b agent-plan
>   coverage, E06 coverage and ordering, causal starvation accounting, strict-audit disposition.
> - **Corrected small-run analysis:** `main-small-20261207-010840-reanalysis-v2`, strict audit
>   283 pass / 0 fail.
> - **New option:** essential supplementary (`--essential`).
> - **Updated run times:** main FULL 8–12 h.

> **Refinement 2026-12-06 (independent review).** The table in this section supersedes the
> historical counts further below. The principal practical evidence is now **E1P-F**:
> identical frozen agent-generated conditional plans executed physically, with a final answer
> generated from legal evidence.

## Refined main-paper program (planned configurations, from plan-only previews)

The counts come from `execution_plan.json` of `run_all_main_paper.py --plan-only` (2026-12-06).
They are new configurations; reuse of identical configurations is shown separately. Physical
experiments are listed as blocked in a preview without an E0 profile; their counts are populations ×
arms. The order is the priority order of §76.

| Priority | Exp | Population (FULL) | Arms | FULL configs | SMALL (PILOT, development) |
|---|---|---|---|---:|---:|
| 1 | E1P-F (E01F) frozen agent plans, physical + answers | target 96 eligible plans (≤ 36 candidates × 4 families) | B3, B5, B6, B6R, B6D, B6DR, B7 | ≤ 672 | ≤ 84 (12 plans) |
| 2 | E2L controlled conditional, physical + answers | 32 refined plans | B3, B5, B6, B6R, B6D, B6DR, B7 | 224 | 84 |
| 3 | E3L ablations + factorial, physical | 32 | A0–A5, A9, B6, B6R, B6D, B6DR | 352 | 132 |
| 4 | E4L budget, physical | 32 × {TIGHT, MODERATE} | B3, B5, B6, B6R, B7 | ≤ 320 | ≤ 120 |
| 5 | E5b exact references | 96 | reference | 96 | 12 |
| 6 | E1 natural | 120 questions (20 × 6) | B1, B3, B6, B7 | 480 | 48 |
| 6 | E1P-L complete live loop | 24 questions | B3, B6, B6R (NOT_APPLICABLE), B7 | 72 (+24 N/A) | 36 (+12 N/A) |
| 7 | E8L contention, physical | 12 S-CONT plans | B3, B6, B6R, A4, B7 | 60 (+60 N/A dedicated) | 40 |
| — | E2 replay | 96 | 8 arms incl. factorial | 768 | 96 |
| — | E3 replay | 96 | 11 arms | 1,056 | 132 |
| — | E4 replay | 96 × 5 levels + infeasible control (8 plans) | B3, B5, B6, B6R, B7 | 1,260 new (+1,180 reused) | 220 (+120 reused) |
| — | E8 replay | 48 × 2 resource configs | B3, B6, B6R, A4, B7 | 480 | 120 |
| 8 | E2F fidelity, E6 behaviour, E5 retained evidence | records | analysis | 1 + 1 + 9 | 1 + 1 + 9 |
| — | E0 profile (separate stage) | 280 calls | — | 280 | 30 |

Physical total, FULL: about 2,180 configurations. Of these, 1,628 are fixed-plan physical runs
(1,548 new: E04L reuses 80 identical integer conditions)
with answer generation (E01F, E02L, E03L, E04L, E08L; `common.yaml answer_generation`), and 552 are
natural live rollouts (E1, E1P-L). Replay and exact references add about 3,660 new configurations,
which run concurrently on the CPU.

**Pilot caveats** (development, PILOT; `docs/ICAPS2027_AGENTIC_DEV_PILOT_REPORT.md`):

- **E01F.** ≤ 672 assumes 96 eligible plans × 7 arms. The pilot eligibility rate of 31% projects
  about 44 eligible plans (≈ 308 rollouts).
- **E2F.** E2F pairs E02L and E04L records with replay. Prospective replay fidelity was weak in
  the pilot (MdAPE 0.81), so replay latency is model-level evidence only.
- **Possible null results.** The factorial deductions effect and the B7 vs B6R difference were 0
  in the pilot, and A4 activated only at model level. All three are reported as found.

Exhibits, from `refined_reporting.py`:
- per-experiment `{eid}_principal_metrics`, `{eid}_by_stratum`, `{eid}_dispatch_divergence`,
  `{eid}_factorial` (+ `factorial.json`) and `{eid}_infeasible_control`;
- `E01F_candidate_inventory` and `E02F_fidelity`;
- `statistics/PRIMARY_ENDPOINTS.{json,md}` (P1–P3, Holm).

## Historical program (before the refinement)


> **Update 2026-12-06 (live-readiness pass).** The environment blockers described below were resolved; see `docs/ICAPS2027_AGENTIC_LIVE_READINESS_REPORT.md` for the current state. Qwen3-VL-8B (:8222, GPU 2, 131072 context), SAM3 (:8086), OCR (:8085) and Depth/Camera (:8087), all on GPU 3, are running and functionally verified (`scripts/parsec_vl/experiments/services.py`). OR-Tools 9.14.6206 is importable from `/tmp/parsec-budgeted-ortools` (`reference.ensure_ortools()`), and all 780 `tests/parsec_vl` tests pass. The main-paper suite now contains E00, E01, E02, E02L, E03, E03L, E04, E04L, E05, E05b, E06, E08 and E08L. The live counterparts report separately from the replay populations (`configs/parsec_vl/experiments/campaign_profiles.yaml`). The disposition table below is historical.

The selection is `configs/parsec_vl/experiments/main_paper.yaml`: E0, E1, E2, E3, E4, E5,
E5b, E6, E8. The runner is `scripts/parsec_vl/experiments/run_all_main_paper.py`.

Rollout counts below come from the planner's actual execution plans
(`execution_plan.json`, generated with `--mode minor|full` without `--execute`). They count
configurations before cross-experiment reuse. Reuse is resolved during execution (for
example, A0 reuses identical B7 rollouts).

| Exp | Question | Methods | Smoke | Minor | Full |
|---|---|---|---:|---:|---:|
| E0 | Is the system integrated; are scheduling parameters grounded in tool behaviour? | per-tool profiling on development images | 5 | 15 | 140 |
| E1 | Does PARSEC-VL help natural agent execution? | B1, B2, B3, B7 (opt. B0, B4) | 4 | 48 (12 questions) | **1,200** (300 questions = 6 datasets × 50) |
| E2 | Does it improve realistic conditional tool scheduling? | B2, B3, B5, B6, B7 | 10 (+2 live diagnostic) | 60 (12 plans) | **240** (48 plans) |
| E3 | Which components matter? | A0–A5 | 12 | 72 | **144** (24 plans × 6) |
| E4 | Better budget–latency trade-off? | B3, B5, B6, B7 × TIGHT/MODERATE/LOOSE budget | 24 | 144 | **288** |
| E5 | What does the retained theory establish? | retained, checksummed evidence | 9 | 9 | 9 |
| E5b | How close to certified bounds / exact optimum? | B2, B3, B4, B6, B7 vs exact reference | 2 | 12 | 48 |
| E6 | How often do executions offer opportunities; when does the method act? | trace analysis of E1/E2 traces | 1 | 1 | 1 |
| E8 | Does resource-delayed information force early acquisitions; is it exploited? | B3, B6, A4, B7 × C4_shared/C4_dedicated | 16 | 96 | 192 |

The principal raw total (E1 + E2 + E3 + E4) in full mode is
1,200 + 240 + 144 + 288 = **1,872**, which matches the planned campaign scale (§172).

* Main-paper full plan: 952 new conditional, reference and profile rollouts, plus
  1,200 E1 rollouts. E1 is currently blocked because the model endpoint is down.
* Main-paper minor plan: 397 + 48.

## Exhibits generated automatically

| Paper item | Source | Files |
|---|---|---|
| Table 1: natural benchmark performance | E1 | `tables/main_natural_performance.{csv,json,md,tex}` |
| Table 2: conditional scheduling comparison | E2 | `tables/main_conditional_scheduling.*` |
| Table 3: methodological ablation | E3 | `tables/main_ablation.*` |
| Figure 1: budget trade-off | E4 | `main/E04_budget_tradeoff/figures/E04_budget_tradeoff.{pdf,png}` (zero-anchored axes) |
| Figure 2: practical execution timeline | E8 | `main/E08_resource_contention/figures/E08_timeline.{pdf,png}` (preregistered first shared-blocking case at C4_shared) |
| Theoretical summary | E5, E5b | `tables/main_theory_summary.*`, `tables/main_agent_grounded_reference.*` |

`MAIN_PAPER_RESULTS.md` organizes everything by RQ1–RQ5 and is generated from records only.

## Expected output locations

```
outputs/parsec_vl/icaps2027-agentic-experiments/<run-id>/
  main/E0x_*/        raw_results.jsonl, results.csv, predictions.jsonl, failures.jsonl,
                     metrics_*.csv, paired_comparisons.csv, confidence_intervals.json,
                     summary.json, tables/, figures/, execution_traces/,
                     REPORT.md, VERIFICATION.md, PAPER_FINDINGS.md, audit.json
  MAIN_PAPER_RESULTS.md  PAPER_RESULTS_INDEX.md  VERIFICATION.md  REPRODUCIBILITY.md
  tables/  audits/run_audit.json  execution_plan.json  sample_manifest.json
  source_identity.json  starting_state.json  environment.json  resolved_config.yaml
```

## Status (final smoke run `smoke-main-20261206-r3`)

| Exp | Verification level | Evidence |
|---|---|---|
| E0 | IMPLEMENTED_AND_LIVE_SMOKE_VERIFIED (Zoom only) | 1 live Zoom profile completed; 4 GPU tools MISSING_DEPENDENCY |
| E1 | IMPLEMENTED_BUT_EXTERNAL_DEPENDENCY_BLOCKED | model endpoint unreachable; fixture plumbing verified separately (never scored) |
| E2 | IMPLEMENTED_AND_REPLAY_VERIFIED (replay); IMPLEMENTED_AND_LIVE_SMOKE_VERIFIED on the live path (Zoom diagnostic) | 10/10 replay completed; live: 2 diagnostic completed, 10 MISSING_DEPENDENCY (GPU tools down) |
| E3 | IMPLEMENTED_AND_REPLAY_VERIFIED | 12/12; only A1 changes traces on the 2 smoke plans (warning) |
| E4 | IMPLEMENTED_AND_REPLAY_VERIFIED | 24/24 (2 reused) |
| E5 | IMPLEMENTED_AND_REPLAY_VERIFIED (retained evidence) | 9/9 checksummed artefacts |
| E5b | IMPLEMENTED_AND_REPLAY_VERIFIED (exact reference) | 2/2 exact references with certified bounds |
| E6 | IMPLEMENTED_AND_REPLAY_VERIFIED | 1 trace analysis |
| E8 | IMPLEMENTED_AND_REPLAY_VERIFIED | 16/16 |

Every number in that run is **PILOT** evidence (smoke). None of it is a paper result.
