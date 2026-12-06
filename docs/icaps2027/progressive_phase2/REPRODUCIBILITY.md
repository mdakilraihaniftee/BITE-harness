# Reproduce the Phase 2 study

Use Python 3.11 and the pinned [dependencies](requirements-comparator.txt). From the repository root run the versioned launcher with an empty output directory. The stages are resumable only when the frozen source and manifest identities match.

~~~sh
export PYTHONPATH=.
.venv/bin/python scripts/parsec.py research normalform --help
scripts/run_icaps_normalform.sh smoke --out /tmp/parsec-normalform-smoke
scripts/run_icaps_normalform.sh full --out /tmp/parsec-normalform-full
.venv/bin/python scripts/parsec.py research normalform audit --out /tmp/parsec-normalform-full
~~~

The repository study reads earlier archived manifests, exact references and Phase 1 outputs. The benchmark and review archives supply those inputs with a portable launcher. Refer to the archive README for independent replay, parent and worker import checks and exhibit regeneration. The environment needs no GPU, model services, external trace endpoints or paid calls. Machine-dependent timing and bounded-search outcomes may vary.

Per-case optimization uses exact rational arithmetic. Serialization writes rational values as fraction strings and infinite unexecuted starts as JSON null. This encoding is part of the v2 instance and result contract.
