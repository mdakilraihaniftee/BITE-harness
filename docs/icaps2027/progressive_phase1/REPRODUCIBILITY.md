# Reproducing Phase 1

Use Python 3.11 with the pinned CP-SAT stack in requirements-comparator.txt. A clean virtual environment or a separate target directory avoids changing the evaluation environment. Scientific commands run offline after installing dependencies. Matplotlib is needed for figures.

From the repository root, export the comparator path if it was installed separately and run:

    export PYTHONPATH=/tmp/parsec-budgeted-ortools
    OUT=$(mktemp -d /tmp/parsec-progressive.XXXXXX)
    bash scripts/run_icaps_progressive.sh smoke --out "$OUT"
    bash scripts/run_icaps_progressive.sh full --out "$OUT"
    bash scripts/run_icaps_progressive.sh historical --out "$OUT"
    PYTHONPATH=.:/tmp/parsec-budgeted-ortools .venv/bin/python scripts/progressive_support.py "$OUT"
    bash scripts/run_icaps_progressive.sh verify --out "$OUT"
    bash scripts/run_icaps_progressive.sh exhibits --out "$OUT"

Resume refuses a different source, input manifest, protocol, Python or OR-Tools identity. Bounded outcomes may depend on the host. Compare exact objective and feasibility records independently of timing and search traces. The full run keeps a per-graph checkpoint file and an aggregate for each experiment.

The standalone benchmark and anonymous supplement each have portable sources, original input records, an independent audit and a README. They can be extracted without a clone. Use the exact scientific equality comparison after recreating the principal stages. Both packages include the previously frozen single-revelation inputs and recorded objective rows needed for compatibility replay. The original internal historical manifests are needed to independently rerun the historical preflight. The review supplement can verify the archived classifications without accessing those manifests.

The current repository can rebuild the publication artifacts from the completed run:

    bash scripts/run_icaps_progressive.sh package --out outputs/parsec_vl/icaps2027-progressive/phase1-20261203-r3

The main report states the evidence boundary. Per-stage limits, branch-wide verifier output, isolated check transcripts and exact package hashes are in the final run.
