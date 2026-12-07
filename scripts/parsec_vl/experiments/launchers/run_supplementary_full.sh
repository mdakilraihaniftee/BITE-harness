#!/usr/bin/env bash
# PARSEC-VL supplementary campaign, FULL_PLANNED (mode full). Preview by default; --execute runs it.
# Options: --help. Shared logic: _common.sh. Commands: docs/icaps2027/agentic_experiments/FINAL_COPY_PASTE_COMMANDS.md
KIND=supplementary; SCALE=full; SCALE_TAG=full; MODE=full; SCALE_LABEL=FULL_PLANNED
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/_common.sh"
run_campaign scripts/parsec_vl/experiments/run_all_supplementary.py "$@"
