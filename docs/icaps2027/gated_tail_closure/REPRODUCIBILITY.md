# Attempt 1 reproduction

All theorem validation and timing in Attempt 1 ran offline on CPU. The mandatory root/worker validation does not need external services. Parent and spawned worker source identities are checked from a new extraction.

```bash
run=outputs/parsec_vl/icaps2027-closure/attempt1-20261202
.venv/bin/python scripts/parsec.py research closure --help
bash scripts/run_icaps_closure.sh smoke "$run"
bash scripts/run_icaps_closure.sh verify "$run"
bash scripts/reproduce_icaps_closure.sh "$run/delivery"
```

To execute a new study, select a fresh output path and run `bash scripts/run_icaps_closure.sh attempt1 "$new"`. The full historical stage requires the checked publication manifests and closeout certificate table with the precise expected repository-relative paths. The internal evidence archive includes those files. Individual commands expose model validation, witnesses, falsification, dynamic reference comparison, parametric checks, budgeted and hardness cases, historical analysis, and scaling.

Existing results resume only with identical code and input identities. Limits remain unknown. The archival science check compares regenerated tables, plots and summaries against recorded digests. Repeating timing measurements produces a separate result and can change the number of completed dynamic searches. The anonymous supplement includes standard-library source and an independent subset and event reference driver. Run `python verify.py` after extracting it.

The branch-wide offline verifier is separate from the mathematical study. Its output includes existing repository fixture runs and the full Python regression. The review package omits internal run logs and account-specific data. Attempt 2 requires a separate user decision after Gate A.
