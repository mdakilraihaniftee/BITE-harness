# Offline closeout reproduction

The closeout uses the retained publication and headroom evidence, regenerated sequential recovery cases, and newly frozen development and structural protocols. The stage identities record exact inputs. The historical Track A archive retains the original execution fingerprints and nearest delivered source. Its three unmatched file identities are explicitly documented.

From the repository root, set the Python interpreter and run directory.

```bash
py=.venv/bin/python
run=outputs/parsec_vl/icaps2027-closeout/run-20261202
"$py" scripts/parsec.py research closeout --help
"$py" scripts/parsec.py research closeout verify "$run"
"$py" scripts/icaps_closeout_demo.py "$run"
```

Use a new output directory to rerun experiments with source changes or to obtain new timings. The `pilot` tier evaluates the 72 development cases. The `mandatory` tier runs the publication-critical experiments. The `full` tier adds the structural factorial and route-aware supplement. Live services require the brief’s external gates and are outside these offline tiers. Invoke the delivery script from the original repository with the frozen run and final regression transcript present.

```bash
new=outputs/parsec_vl/icaps2027-closeout/reproduction-run
bash scripts/run_icaps_closeout.sh mandatory "$new" --workers 8
bash scripts/run_icaps_closeout.sh full "$new" --workers 8
"$py" scripts/package_icaps_closeout.py "$run"
bash scripts/reproduce_icaps_closeout.sh "$run/delivery"
```

The shared CLI also accepts `provenance`, `aggregation`, `references`, `certificates`, `admission`, `portfolio-development`, `portfolio-evaluation`, `recovery`, `information-closure`, `trace-audit`, `fresh`, `routes`, `preflight`, `audit`, and `exhibits`. The mathematical smoke tier uses only bounded local tests.

The isolated script checks the internal and anonymous archive checksums, extracts into a new temporary directory, verifies parent and spawned worker import paths, runs the mathematical tests, reconstructs the numerical audit, regenerates the figures and tables, runs the advisor demo and verifies the extracted anonymous material. It reuses installed dependencies through the supplied Python interpreter. Historical real-agent logs are represented by the aggregate trace evidence in the package. Running the trace-audit command requires the original local logs.

The final report and figures refer to the exact rational results and scoped timing evidence. Wall-clock planning durations, deadline-dependent decisions, logs and PDF metadata can vary in a new execution. A fresh source or protocol identity requires another output directory. A changed final freeze requires an explicit revision.

The older branch-wide verifier was rerun as a separate attempt. Its early targeted collection failed during a transient test typo, while the remaining offline stages ran successfully. The final retained regression and isolated checks ran on the corrected tests. Browser evidence is inherited from the existing merge because this closeout does not change Studio source.

The environment’s declared devices are Qwen on GPU 2 and OCR, SAM3 and depth on GPU 3. The closeout verified parsed assignments without starting the services. The external router remains untouched. The previous credential fragment requires rotation by its owner.
