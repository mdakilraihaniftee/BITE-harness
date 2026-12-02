#!/usr/bin/env bash
# Advisor demonstration 1: Visual dependency graph (dependency-aware scheduling).
# Default: verified recorded replay (no GPU, model or search). Options are forwarded to
# scripts/advisor_demo.py, e.g. --method raw | --compare raw,e5-further | --live --method e5-further.
set -euo pipefail
exec bash "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)/advisor_demo.sh" --example 1 "$@"
