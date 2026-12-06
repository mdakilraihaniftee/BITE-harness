# Reproduction

Use Python 3.11 with the pinned independent comparator dependencies. Repository commands from the root are:

~~~sh
export PYTHONPATH=.
.venv/bin/python scripts/parsec.py research tree --help
scripts/run_icaps_tree_final.sh smoke --out /tmp/tree-smoke
scripts/run_icaps_tree_final.sh full --out /tmp/tree-reproduction
.venv/bin/python scripts/parsec.py research tree check-original --archived-id pub-heldout-000 --out /tmp/tree-original
~~~

The benchmark and review archives include prior manifests used by the reproduction. Verify outer and inner SHA256SUMS, install the pinned requirements, put the extraction on PYTHONPATH and run the archive's reproduction script. It validates parent and spawned worker imports, tests, a fresh smoke study and the independently read retained scientific data. Scalar values use exact fractions. Host timings and bounded solver statuses can vary. No model or paid services are required.
