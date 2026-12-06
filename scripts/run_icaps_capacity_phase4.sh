#!/usr/bin/env bash
# Phase 4 launcher (final controlled reproduction).  Implemented interface:
#
#   scripts/run_icaps_capacity_phase4.sh smoke   --out DIR   # Phase 4 tests + fast stages (limit 2)
#   scripts/run_icaps_capacity_phase4.sh repairs --out DIR   # defect regressions: checks, counterexamples, symbolic4
#   scripts/run_icaps_capacity_phase4.sh verify  --out DIR   # smt_strict, legacy certificates, v16 rerun, analysis, audit
#   scripts/run_icaps_capacity_phase4.sh full    --out DIR   # every stage + registers + analysis + demo + audit
#   scripts/run_icaps_capacity_phase4.sh package --out DIR   # delivery archives + clean-extraction verification
#
# Options: --workers N (default 12).  Without --out a NEW timestamped directory is used.
# Refuses the frozen Phase 3 r2 directory.  A directory frozen with a different source
# identity is refused by the stage driver itself (preregistration check).
set -euo pipefail
cd "$(dirname "$0")/.."
CMD="${1:-}"; shift || true
OUT=""; WORKERS=12
while [ $# -gt 0 ]; do
  case "$1" in
    --out) OUT="$2"; shift 2;;
    --workers) WORKERS="$2"; shift 2;;
    *) echo "unknown option $1"; exit 2;;
  esac
done
BASE=outputs/parsec_vl/icaps2027-capacity
[ -n "$OUT" ] || OUT="$BASE/additional-phase4-$(date +%Y%m%d-%H%M%S)"
case "$(realpath -m "$OUT")" in
  "$(realpath -m "$BASE/additional-phase3-20261205-r2")"*) echo "refusing to write into the frozen Phase 3 r2 run"; exit 2;;
esac
export PYTHONPATH="/tmp/parsec-budgeted-ortools:$PWD${PYTHONPATH:+:$PYTHONPATH}"
export OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
PY=.venv/bin/python; [ -x "$PY" ] || PY=python3
R="$PY scripts/capacity4_run.py"
frozen_ce() {  # the frozen counterexample record is an input of the 'counterexamples' stage
  mkdir -p "$OUT/counterexamples"
  local src="$BASE/additional-phase4-20261205-r1/counterexamples/phase3_frozen_counterexamples.json"
  [ -f "$OUT/counterexamples/phase3_frozen_counterexamples.json" ] || { [ -f "$src" ] && cp "$src" "$OUT/counterexamples/"; } || true
}
case "$CMD" in
  smoke)
    $PY -m pytest -q tests/parsec_vl/test_capacity_phase4.py
    frozen_ce
    for st in checks counterexamples symbolic4 legacy_certificates; do $R stage "$st" --out "$OUT" --workers "$WORKERS"; done
    for st in smt_strict witness tiny historical psplib scaling; do $R stage "$st" --out "$OUT" --workers "$WORKERS" --limit 2; done
    ;;
  repairs)
    $PY -m pytest -q tests/parsec_vl/test_capacity_phase4.py
    frozen_ce
    for st in checks counterexamples symbolic4; do $R stage "$st" --out "$OUT" --workers "$WORKERS"; done
    ;;
  verify)
    frozen_ce
    for st in smt_strict legacy_certificates v16_rerun; do $R stage "$st" --out "$OUT" --workers "$WORKERS"; done
    $PY scripts/capacity4_analysis.py --out "$OUT"
    $PY scripts/capacity4_audit.py --out "$OUT"
    ;;
  full)
    frozen_ce
    $R all --out "$OUT" --workers "$WORKERS"
    $PY scripts/capacity4_registers.py --out "$OUT"
    $PY scripts/capacity4_analysis.py --out "$OUT"
    $PY scripts/capacity4_demo.py "$OUT"
    $PY scripts/capacity4_audit.py --out "$OUT"
    ;;
  package)
    $PY scripts/package_icaps_capacity_phase4.py --out "$OUT"
    ;;
  *) sed -n '2,14p' "$0"; exit 2;;
esac
echo "done: $CMD -> $OUT"
