#!/usr/bin/env bash
# Advisor demonstration: multicore Monte Carlo plan evaluation (SYNTHETIC CPU benchmark).
# Shows the recorded strong-scaling experiment (fixed 300,000-rollout workload); no GPU needed.
set -euo pipefail
exec bash "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)/advisor_demo.sh" --section montecarlo "$@"
