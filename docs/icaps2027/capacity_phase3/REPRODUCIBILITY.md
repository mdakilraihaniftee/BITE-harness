# Reproducing Additional Phase 3 (task Sections 187, 222, 223)

## Environment (Section 223)

| item | value |
|---|---|
| Python | 3.11.2, repository `.venv` |
| packages | repository requirements (numpy, matplotlib for figures, pytest) |
| CP-SAT | OR-Tools on `PYTHONPATH=/tmp/parsec-budgeted-ortools`, as in Phases 1–2. Used only by inherited Phase 1/2 code paths |
| SMT | system `libz3`, loaded through ctypes (`capacity_reference`) |
| hardware | CPU only. `CUDA_VISIBLE_DEVICES=""`; no GPU, network, paid service, model execution or live tool execution |
| threads | `OMP_NUM_THREADS=1`; solver threads 1; default workers 6 (bounded pool) |
| input archives | PSPLIB J30 at `/tmp/parsec-capacity-psplib/j30.sm.tgz` (sha verified in Phase 1; **not** downloaded again; only the `psplib` stage needs it). Phase 2 run `additional-phase2-20261205-r3` (read-only; populations B, C, H and I are read from it) |
| wall limit | `PARSEC_CAPACITY3_WALL_LIMIT_SECONDS`, default 21600 for `full` |
| output | **always a new directory**. The launcher's default is `additional-phase3-reproduction-<timestamp>-<mode>`; never point `--out` at r1 or r2 |

**Expected dispositions.** A rerun with the same source identity regenerates the populations deterministically:
`preregistration.json` has sha256 `f5cd883c…` when the sources are unchanged. Stage values are exact rationals and
are deterministic, with these exceptions:

- Rows that hit a wall-clock limit (`LIMIT`, `TIME_LIMIT`, `COVER_LIMIT`, `CELL_LIMIT_FALLBACK`,
  `TIME_LIMIT_PARTIAL`) can differ on slower or faster machines. They are reported, never counted as exact.
- Timing columns differ between machines.

```bash
cd <repository root>
export PYTHONPATH=/tmp/parsec-budgeted-ortools:$PWD OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
P=".venv/bin/python scripts/parsec.py research capacity phase3"
R2=outputs/parsec_vl/icaps2027-capacity/additional-phase3-20261205-r2       # frozen final run (read-only)
R3P2=outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r3     # frozen Phase 2 run (read-only)
OUT=outputs/parsec_vl/icaps2027-capacity/additional-phase3-reproduction     # new directory for reruns
I=$R2/instances                                                              # witness instance files (W01 ... W28)
T=tests/parsec_vl/test_capacity_phase3.py
```

## The 50 commands (Section 222)

1. **Starting state:** `cat $R2/starting-state.json; git rev-parse HEAD; git rev-parse --abbrev-ref HEAD; git status --short | wc -l`
2. **Previous run identities:**
   `sha256sum $R3P2/preregistration.json; (cd $R3P2/delivery && sha256sum -c SHA256SUMS); cat $R2/source-identity.json`
3. **Independent diagnostic archive:** `(cd $R2/diagnostics_phase2 && sha256sum -c SHA256SUMS)`. To re-run it against
   the frozen Phase 2 code, extract `$R3P2/delivery/benchmark-suite.zip` into a scratch directory, copy
   `diagnostics_phase2/*.py` there, link `outputs → history/outputs`, and run
   `PYTHONPATH=. python counterexamples.py`. The output recorded before any repair is
   `$R2/counterexamples/phase2_frozen_reproduction.json`.
4. **False scalar certificate (reproduction):** `jq .false_scalar_certificate $R2/counterexamples/phase2_frozen_reproduction.json`
   (v1 accepted 13/3); the corruption class `PREVIOUS_FALSE_SCALAR_ROOT_param063` in `$P stage corruption --out $OUT`
5. **Its repair:** `.venv/bin/python -m pytest -q $T -k false_13_3`, then `$P stage repair_scalar --out $OUT`
   (expect 120/120 verified, 604/604 mutations rejected, forged 13/3 REJECTED)
6. **Strict local-event counterexample:** `.venv/bin/python -m pytest -q $T -k strict_local_event`
7. **Weighted-affine counterexample:** `.venv/bin/python -m pytest -q $T -k weighted_affine`
8. **Lexicographic counterexample:** the same test (it asserts both); `jq .reference_lex $R2/counterexamples/phase2_frozen_reproduction.json`
9. **Objective-scope verification:** `.venv/bin/python -m pytest -q $T -k "53_versus_3 or binds_model"`; `$P stage repair_flexible --out $OUT`
10. **Historical evidence reconciliation:** `$P stage repair_history --out $OUT`; counts:
    `.venv/bin/python scripts/capacity3_manifests.py $OUT` then `cat $OUT/audits/historical_counts.json`
11. **X5 exactness-status regression:** `.venv/bin/python -m pytest -q $T -k x5_exactness`; `$P stage repair_fresh --out $OUT`
12. **Infinity-inference repair:** `.venv/bin/python -m pytest -q $T -k finite_to_infinite`
13. **Three-operation witness:** `$P bounds --instance $I/W01-three-operation.json --exact` (X6 = 6, X7 = LD = LE = X11 = OPT = 19/3)
14. **Resource-order deductions:** `$P engine --instance $I/W01-three-operation.json --deadlines 3,4` (level B and later report `orders`)
15. **Conditioned earliest starts:** the same command; `facts` and the level summaries list EARLIEST values. The `mechanism_*` fields in `$OUT/witness/results.json` give the per-level deltas
16. **Conditioned separation bounds:** `$P certify --instance $I/W01-three-operation.json --deadlines 3,4 --target SEP:0:1`
17. **Verify a separation certificate:** add `--certificate /tmp/sep.json` to 16, then `$P check --instance $I/W01-three-operation.json --certificate /tmp/sep.json`
18. **Additional necessary acquisitions:** `$P certify --instance $I/W01-three-operation.json --deadlines 3,4 --target PRESENT:1:2 --level D`
19. **Iterative propagation:** `$P engine --instance $I/W18-feedback-chain.json --deadlines <D>` (D from `$R2/witness/results.json`, field `LE_point`); compare levels D and E
20. **Joint deadline–acquisition conflicts:** `$P implications --instance $I/W01-three-operation.json --deadlines 3,4 --level D`
21. **Joint deadline–charge conflicts:** `$P implications --instance $I/W01-three-operation.json --deadlines 3,4 --level E` (the `conflict` field; null at this point, and populated at infeasible points, e.g. `--deadlines 2,2`)
22. **Verify joint certificates:** `$P certify ... --target INFEASIBLE --certificate /tmp/c.json` followed by `$P check ... --certificate /tmp/c.json`
23. **New expected relaxation:** `$P bounds --instance <file>` (X7, LD, LE, X10, X11; no reference); `--exact` adds OPT
24. **Fixed-deadline minimum original expenditure:** `$P reference --instance $I/W01-three-operation.json --objective min_charge`. With fixed deadlines it is reached through `capacity_joint_reference.search(problem, "min_charge", deadlines=D)`: `.venv/bin/python -m pytest -q $T -k fixed_deadline`
25. **Strict-below physical queries:** `$P stage symbolic --out $OUT` (V18 rows); `capacity_reference.smt_expected_below` is the API. There is no separate CLI action
26. **Pairwise shared-prefix comparison (B4):** included in `$P stage gaps|tiny|interaction --out $OUT` (fields `B4`, `B4_full_problem`). There is no separate CLI action
27. **Scenario-group bounds:** fields `X10`, `X10_status` in the same stages; `.venv/bin/python -m pytest -q $T -k "group"`
28. **Parameter-symbolic checks:** `$P stage symbolic --out $OUT`
29. **Retained 140-model regression:** `$P stage repair_flexible --out $OUT && $P stage flexible --out $OUT`
30. **29-case substantive gap diagnosis:** `$P stage gaps --out $OUT` (all 40 Population C rows; groups in `gap_group`)
31. **Numerical residual correction:** the same stage (the 10 `residual` rows) and `$P stage repair_fresh --out $OUT`
32. **Fresh tiny references:** `$P stage tiny --out $OUT`
33. **Fresh interaction population:** `$P stage interaction --out $OUT`
34. **Broader sampled population:** `$P stage broad --out $OUT`
35. **Historical original instances:** `$P stage historical --out $OUT`
36. **Unresolved larger historical subset:** the same stage. Filter with `jq '.rows[]|select(.id|startswith("pub-larger"))' $OUT/historical/results.json`
37. **PSPLIB overlays:** `$P stage psplib --out $OUT`
38. **Scaling:** `$P stage scaling --out $OUT`
39. **Tables:** `$P tables --out $OUT` (writes `tables/*.md|.tex|.csv` and `NUMBERS_FREEZE.json`)
40. **Vector figures:** `$P figures --out $OUT` (`figures/*.svg`; same publisher as 39)
41. **Independent numerical audits:** `$P audit --out $OUT` (exit 0 iff `audits/audit.json` status PASS)
42. **Certificate corruptions:** `$P stage corruption --out $OUT`
43. **Targeted regression:** `.venv/bin/python -m pytest -q $T tests/parsec_vl/test_capacity_phase2.py`
44. **Full PARSEC-VL suite:** `.venv/bin/python -m pytest -q tests/parsec_vl`
45. **Full repository suite:** `.venv/bin/python -m pytest -q tests`
46. **Branch-wide verification:** `.venv/bin/python -m pytest -q` (repository root; collects every configured test path)
47. **Delivery archives:** `.venv/bin/python scripts/capacity3_manifests.py $R2 && .venv/bin/python scripts/package_icaps_capacity_phase3.py --out $R2`
48. **Archive checksums:** `(cd $R2/delivery && sha256sum -c SHA256SUMS)`
49. **Clean extraction reproduction:** `.venv/bin/python scripts/package_icaps_capacity_phase3.py --out $R2 --verify` (extracts into a fresh temporary directory; runs import, tests, witness/corruption/gap stages with limit 6, re-audits, regenerates tables, and compares with the frozen numbers)
50. **Advisor demonstration:** `$P demo --out $R2` (writes `demo/advisor_demo.json` and `.md`; read-only with respect to results)

**Complete rerun:** `bash scripts/run_icaps_capacity_phase3.sh full --out $OUT --workers 6`. This runs every stage,
then the audit and the publisher. **Quick check:** `bash scripts/run_icaps_capacity_phase3.sh smoke --out <scratch>`
(limit 2 per stage).

**How r2 was actually completed (PD-1).** Because of C-11 (PHASE3_DEFECTS_AND_DEVIATIONS.md), an unmodified
`full` run can stall in the historical stage. r2 was completed as follows. Each step resumes from checkpoints and
first verifies the stage identity.

```bash
for s in historical symbolic scaling psplib; do
  .venv/bin/python scripts/capacity3_task_budget.py --out $OUT --stage $s --budget 1800 --workers 6
done
bash scripts/run_icaps_capacity_phase3.sh full --out $OUT --workers 6   # assembles, audits and publishes
```

The driver writes `logs/task_budget_<stage>.json`. A task that exceeds the budget is recorded as
`LIMIT_EXTERNAL_TASK_BUDGET` with no value. On another machine, a different set of historical models may hit the
budget.

## Commands that are not separate CLI actions

Items 25, 26 and 27 are evaluated inside the population stages. Item 24 with fixed deadlines is reached through the
Python API and its regression test. No CLI flag exists for these, and none is documented.
