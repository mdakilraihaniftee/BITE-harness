# Scoring protocol

The implementation is in `openvlharness/parsec_vl/agentic/scoring.py`.

## 1. Natural runs (E1, E9, E10, E10b, E13b)

**Official scorer (authoritative).** `scoring.official(dataset, run_dirs, output,
judge_config=)` calls the repository's `evaluation_kit.dataset.parsec_evaluate.evaluate_runs`.
That function applies the registered dataset evaluator, for example `CountQA.evaluate`,
`ImageMCQDataset.evaluate`, or `ImageYORNDataset.evaluate` + `Hallusion_rating`.

* A subset evaluation is labelled partial.
* Evaluator exceptions become dispositions, never zero scores.
* Datasets whose judge requirement is `required` return `AUTHORIZATION_REQUIRED` unless a
  judge configuration is supplied.

**Per-record rule score (for paired statistics).** `scoring.rule_score(dataset, row,
prediction)` reproduces the deterministic part of each official evaluator:

| Answer format | Rule |
|---|---|
| integer_count | `parse_count` (strict count parse), exact match |
| multiple_choice | option extraction (`can_infer` / `can_match_option`) |
| yes_no | `YOrN_Extraction` |
| mixed (SparBench) | numeric fill via mean relative accuracy (MRA); otherwise option extraction |
| short_text, judge-required | `JUDGE_REQUIRED` (not scored without authorization) |
| boxes (FSCD-LVIS, ODinW) | `NOT_SCORABLE` per record; COCO AP only through the official evaluator |

When an optional judge fallback would be needed (an unparseable option), the record is left
unscored rather than guessed. The audit re-scores natural records with `rule_score` and
fails on mismatches.

## 2. Conditional investigations (E2–E4b, E7, E8, E11–E13)

These rollouts gather evidence; they do not answer questions. The recorded outcomes are:

* `evidence_complete`: every action the realized world requires completed, and the result
  satisfies its declared rule;
* `budget_respected`: committed credits ≤ cap, recomputed by the audit from the timeline;
* `deadline_met`: evidence-ready time ≤ deadline;
* `joint_success = evidence_complete AND budget_respected AND deadline_met`. The basis is
  written into every record (`joint_success_basis`).

`correct` and `official_score` stay `null`. In TRACE_REPLAY, "correctness" means evidence
completeness and nothing more.

## 3. Fixture runs

`FIXTURE_TEST` records are never scored (`correct = null`). A test asserts this, and the
audit fails if a fixture record carries a score.

## 4. Exact references (E5b)

`exact_reference` records report:

* the policy objective, replayed with `_q`-rounded estimates on the problem's millisecond
  grid;
* the exact robust optimum;
* the best certified lower bound (combined; the augmented value when OPTIMAL);
* the gap.

The comparison uses a 1 µs tolerance.
