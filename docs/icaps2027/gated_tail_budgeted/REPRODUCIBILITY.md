# Reproducing the budgeted closure study

Use Python 3.11 and OR-Tools 9.14.6206. Install the pinned comparator in a separate Python environment. Matplotlib is needed only to regenerate figures. Python standard-library arithmetic is sufficient for the physical subset and dynamic reference implementations.

```bash
.venv/bin/python -m pip install --target /tmp/budgeted-comparator ortools==9.14.6206
export PYTHONPATH=/tmp/budgeted-comparator
OUT=/tmp/budgeted-reproduction
bash scripts/run_icaps_budgeted.sh smoke --out "$OUT"
bash scripts/run_icaps_budgeted.sh full --out "$OUT"
bash scripts/run_icaps_budgeted.sh audit --out "$OUT" --check-historical-manifests
bash scripts/run_icaps_budgeted.sh exhibits --out "$OUT"
bash scripts/run_icaps_budgeted.sh verify --out "$OUT"

```

To rebuild the four archives from the audited publication run, use:

```bash
bash scripts/run_icaps_budgeted.sh package --out outputs/parsec_vl/icaps2027-closure/attempt2-20261202-r4
```

The standalone zip has its own entry point and does not require this checkout. It includes a smoke reproduction and complete principal validation instructions. Use its exact run manifest and compare rational objective intervals, decisions and status classes to the shipped references. Timing measures and dynamical search timeouts depend on the host. Wall times from those comparisons are not asserted to be byte-identical.

All original structural hashes and source identities are generated before frozen evaluation. A completed stage resumes only with the same protocol, source files, manifest, OR-Tools release and Python version. A different generation or solution identity uses a different run directory. The raw stage files preserve statuses, incumbents, intervals, attempts and timings. The numerical audit replays physical tiny subsets, verifies strict-loss and zero-charge counts, and checks the historical declarations directly against the three original manifests.

Publication evidence derives from revision r4. The first two executions, development changes and failing stage logs remain in the repository workspace. The final science data preserve the original frozen instances byte for byte. Revisions repaired a dynamic reference adapter and a JSON serialization key type. Neither changed the model, experimental design, resource caps, or seeded allocation.
