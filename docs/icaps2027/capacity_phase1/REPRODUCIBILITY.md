# Reproducing Additional Research Phase 1

Use Python 3.11, system libz3, and the pinned packages in requirements-comparator.txt. The launcher uses .venv/bin/python by default, with PARSEC_PYTHON as an override. The benchmark commands are offline except the explicitly optional authorized acquisition. Keep published outputs immutable by using a new OUT for a new run. Reusing a directory requires an identical frozen scientific source and manifest.

~~~sh
export PYTHONPATH=.:scripts
export MPLCONFIGDIR=/tmp/parsec-capacity-matplotlib
python -m pip install -r docs/icaps2027/capacity_phase1/requirements-comparator.txt
EVIDENCE=outputs/parsec_vl/icaps2027-capacity/additional-phase1-20261205-r4
OUT=outputs/parsec_vl/icaps2027-capacity/reproduction-local
git branch --show-current
git rev-parse HEAD
git status --short
cat "$EVIDENCE/starting-state.json"
(cd "$EVIDENCE" && sha256sum -c preregistration.sha256)
bash scripts/run_icaps_capacity_phase1.sh smoke --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh theorems --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh lower-bounds --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh realization --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh information-energy --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh optional-information --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh symbolic --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh historical --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh development --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh heldout --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh scaling --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh workflows --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh external-preflight --out "$OUT"
~~~

Run this acquisition separately when permitted. The local phase run obtained both files from these official endpoints.

~~~sh
PSPLIB_DIR=/tmp/parsec-capacity-psplib
mkdir -p "$PSPLIB_DIR"
curl --fail --location --max-time 30 --max-filesize 1500000 \
  'https://www.om-db.wi.tum.de/psplib/download_dataset.php?set=j30&mode=sm&format=tgz' \
  --output "$PSPLIB_DIR/j30.sm.tgz"
curl --fail --location --max-time 30 --max-filesize 250000 \
  'https://www.om-db.wi.tum.de/psplib/download_solution.php?set=j30&mode=sm&type=opt' \
  --output "$PSPLIB_DIR/j30opt.sm"
bash scripts/run_icaps_capacity_phase1.sh external-preflight --out "$OUT" --psplib "$PSPLIB_DIR"
bash scripts/run_icaps_capacity_phase1.sh external --out "$OUT" --psplib "$PSPLIB_DIR"
~~~

The full launcher combines the stages and audit. With a frozen output directory, the launcher verifies the identity before resuming completed stages. The official inputs are optional for offline non-external stages. To verify previously recorded official outcomes without the original archive bytes, the offline audit clearly records that it did not recheck those bytes.

~~~sh
bash scripts/run_icaps_capacity_phase1.sh full --out "$OUT" --psplib "$PSPLIB_DIR"
bash scripts/run_icaps_capacity_phase1.sh figures --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh tables --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh audit --out "$OUT" --psplib "$PSPLIB_DIR"
bash scripts/run_icaps_capacity_phase1.sh verify --out "$OUT" --psplib "$PSPLIB_DIR"
python -m pytest -q tests/parsec_vl/test_capacity_phase1.py tests/parsec_vl/test_information_tree.py \
  tests/parsec_vl/test_normalform.py tests/parsec_vl/test_progressive.py
python -m pytest -q tests
bash scripts/verify_parsec.sh --full
~~~

The branch verifier resets PYTHONPATH for its children. Install comparators into the selected Python environment or expose them through that interpreter's own site-packages. The retained fixture suite requires local loopback sockets and runs without external services.

## Advisor demonstration and external query binding

~~~sh
bash scripts/run_icaps_capacity_phase1.sh demo --out "$OUT"
bash scripts/run_icaps_capacity_phase1.sh energy --instance "$OUT/demo/instance.json" \
  --deadlines 7/2 7/2 --exhaustive --out "$OUT/advisor-energy"
bash scripts/run_icaps_capacity_phase1.sh bounds --instance "$OUT/demo/instance.json" \
  --objective robust --out "$OUT/advisor-bounds"
bash scripts/run_icaps_capacity_phase1.sh check-certificate --instance "$OUT/demo/instance.json" \
  --certificate "$OUT/demo/certificate.json" --objective robust --out "$OUT/advisor-verification"
~~~

Read smoke/results.json in order. The first entry records the dedicated probe and an exact interval. The second gives actual delayed observation and a causal policy. The third exhibits the three-way conflict and a sufficient test that leaves two worlds indistinguishable. The last transfers a forced interval to a single pool shared by the probe and both possible branches. The shared witness has normalized and per-world lower endpoints 2, verified resource infeasibility at 7/2, and original optimum 4. Compare the official original outputs and the separate overlay interval table. Then review the largest study improvement in tables/larger_previous_intervals.csv, using its paired earlier strongest interval.

## Clean extraction and publication package

~~~sh
PACKAGE="$(realpath "$EVIDENCE/delivery")"
(cd "$PACKAGE" && sha256sum -c --quiet SHA256SUMS)
CLEAN="$(mktemp -d /tmp/parsec-capacity-clean.XXXXXX)"
unzip -q "$PACKAGE/source.zip" -d "$CLEAN"
(cd "$CLEAN" && sha256sum -c --quiet SHA256SUMS && \
  PYTHONPATH=.:scripts python scripts/capacity_reproduce.py --psplib "$PSPLIB_DIR")
~~~

The clean reproduction verifies local import paths for parent and spawned worker, re-runs the witness, small exact references, all optional matrices and bounded SMT queries, validates historical upper endpoints, compares regenerated table bytes and generates vector PDFs. CLI actions can also run from the standalone extraction using python scripts/capacity_cli.py. The official bulk data are obtained separately and therefore do not appear in the review package. Machine-readable rational values use numerator/denominator strings where needed.
