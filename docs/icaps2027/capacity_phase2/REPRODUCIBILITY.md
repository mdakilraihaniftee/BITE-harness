# Reproducing Additional Phase 2

## Environment

* Python is the repository `.venv`.
* OR-Tools is on `PYTHONPATH=/tmp/parsec-budgeted-ortools` (same as Phase 1).
* The system `libz3` is loaded through ctypes.
* Everything runs on the CPU only.
* The PSPLIB J30 archive must be present at
  `/tmp/parsec-capacity-psplib/j30.sm.tgz`. It was verified by sha in Phase 1
  and is not downloaded again. Only the `psplib` stage needs it.
* Historical stages read the earlier-phase archives under `outputs/`, which are
  included in the evidence archive.

```bash
export PYTHONPATH=/tmp/parsec-budgeted-ortools:$PWD OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
P=".venv/bin/python scripts/parsec.py research capacity phase2"
R3=outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r3        # frozen final run (read-only)
OUT=outputs/parsec_vl/icaps2027-capacity/additional-phase2-reproduction      # new directory for reruns
EX=$R3/examples
```

Every stage writes `OUT/<stage>/results.json`, with resumable checkpoints. The
populations are regenerated deterministically from the protocol seeds, and
`OUT/preregistration.json` must have sha256 `5854b604…`. To compare, run
`sha256sum $OUT/preregistration.json $R3/preregistration.json`.

## The 30 commands (task §170)

1. **Starting state:**
   `cat $R3/starting-state.json; git rev-parse HEAD; git rev-parse --abbrev-ref HEAD; test -e .git/MERGE_HEAD && echo MERGE || echo "no MERGE_HEAD"`
2. **Objective-contract regression:** `$P stage regression --out $OUT`
3. **Historical evidence reconciliation:** `$P reconcile --out $OUT --workers 6`
4. **Five-job witness:**
   `.venv/bin/python -c "from openvlharness.parsec_vl.research.capacity_energy import FIVE_JOB as J, FIVE_JOB_CAPACITY as C, separate, endpoint_pairs; print(separate(J,C)['maximum'], separate(J,C)['interval'], endpoint_pairs(J,C,15)['maximum'])"`
5. **Complete energetic separator:** `$P stage interval --out $OUT`
6. **Independent energetic reference:**
   `.venv/bin/python -c "from openvlharness.parsec_vl.research.capacity_energy import FIVE_JOB as J, FIVE_JOB_CAPACITY as C, reference_maximum; print(reference_maximum(J,C))"`.
   Audit C (command 25) adds 300 fresh random cases.
7. **Window-strength ablation:**
   `for L in W0 W1 W2 W3; do $P energy --instance $EX/param-063.json --deadlines=13/3,15,14/3,2,3,7 --level $L | head -3; done`.
   These deadlines are the ray point `t = 4`. W0 and W1 report
   `RELAXATION_FEASIBLE`; W2 and W3 report `ENERGETIC_OVERLOAD` on `[0, 2]`
   with a certificate.
   The population-level table is `tables/T07_window_ablation` (commands 10, 17 and 24).
8. **Common-slope parametric optimization:**
   `$P certify --instance $EX/flex-001.json --objective robust`
9. **Heterogeneous affine parametric optimization:**
   `$P certify --instance $EX/param-063.json --objective robust --offset=-5/3,5,-4/3,-6,-5,5 --slope=3/2,5/2,3/2,2,2,1/2 --certificate /tmp/param-063.cert.json`
10. **Independent parametric reference (S4) and S1 bracket:**
    `$P stage parametric --out $OUT`
11. **Verify scalar certificates:**
    `$P check-certificate --instance $EX/param-063.json --certificate /tmp/param-063.cert.json --objective robust --offset=-5/3,5,-4/3,-6,-5,5 --slope=3/2,5/2,3/2,2,2,1/2`.
    Adding `--level W0` must fail.
12. **Expected deadline-conflict extraction:**
    `$P bounds --instance $EX/fresh-independent-02.json --objective expected`
    reports `X3_core` and X0–X6.
13. **Expected lower-bound optimization (X4–X6) on the development population:**
    `$P stage development --out $OUT`
14. **Flexible shared-capacity original references:**
    `$P stage flexible --out $OUT; $P reference --instance $EX/flex-001.json --objective robust`
15. **Conflict-guided realization:**
    `$P realize --instance $EX/fresh-independent-02.json --objective expected`
16. **Parameter-symbolic verification:** `$P stage symbolic --out $OUT`
17. **Fresh confirmatory population:** `$P stage fresh --out $OUT`
18. **All 348 archived instances:** `$P stage historical --out $OUT`.
    Requires command 3.
19. **The larger historical study** (60 `larger` records within stage 18):
    `.venv/bin/python -c "import json; r=[x for x in json.load(open('$OUT/historical/results.json'))['rows'] if x['population']=='larger']; print(len(r), sum(x['closed'] for x in r), sum(x['new_gap']!=x['old_gap'] for x in r))"`
20. **Previous PSPLIB overlays:** `$P stage psplib --out $OUT`. These are the
    rows with `overlay == phase1_overlay`.
21. **New shared-resource overlays:** the same stage, rows with
    `overlay == shared_overlay`. See `tables/T15_psplib`.
22. **Scaling:** `$P stage scaling --out $OUT`
23. **Figures:** `$P figures --out $OUT`. Figures and tables are regenerated
    together: F01–F17 as SVG and PNG.
24. **Tables:** `$P tables --out $OUT`. Writes 24 tables (T01–T24) as CSV, JSON, MD and
    LaTeX, plus `NUMBERS_FREEZE.json`.
25. **Independent scientific audit (A–H):** `$P audit --out $OUT`. Writes
    `audits/` and `VERIFICATION.md`.
26. **Targeted regression:**
    `.venv/bin/python -m pytest -q tests/parsec_vl/test_capacity_phase2.py tests/parsec_vl/test_capacity_phase1.py`.
    Result in r3: 49 passed.
27. **Full retained suite:** `.venv/bin/python -m pytest -q tests/parsec_vl`.
    Result in r3: 642 passed.
28. **Branch-wide verification:** `.venv/bin/python -m pytest -q tests`
    (offline by `conftest.py`). Result: see `$R3/logs/branch-tests.log`.
29. **Clean archive reproduction:**
    `.venv/bin/python scripts/package_icaps_capacity_phase2.py --out $R3 --verify`.
    This packs the archives, extracts `benchmark-suite.zip` into a fresh
    temporary directory, checks `SHA256SUMS`, and reruns the targeted tests,
    the interval stage and a limited parametric stage there.
30. **Advisor demonstration:** `$P demo --out $R3`. Writes
    `$R3/demo/advisor_demo.md`.

**Everything in one go:**
* `bash scripts/run_icaps_capacity_phase2.sh full` runs freeze, all stages,
  the audit and the exhibits into `$OUT`.
* `bash scripts/run_icaps_capacity_phase2.sh smoke` runs 4 rows per stage into
  `$OUT-smoke`. It was verified end to end on 2026-12-05.

## Determinism

* Generators use the fixed protocol seeds. Floats never enter results; all
  values are exact rationals serialized as strings.
* Regenerating r3's tables with the current exhibit script gives byte-identical
  CSVs and `NUMBERS_FREEZE.json`.
* Wall-clock timings differ between machines and are reported only as
  measurements.
* Each run directory's `source-identity.json` shows no drift of the 30 frozen
  research modules since the r3 freeze.
