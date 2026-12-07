#!/usr/bin/env bash
# PARSEC-VL supplementary campaign, SMALL PILOT (mode minor, development split; reports labelled PILOT). Preview by default; --execute runs it.
# Options: --help. Shared logic: _common.sh. Commands: docs/icaps2027/agentic_experiments/FINAL_COPY_PASTE_COMMANDS.md
KIND=supplementary; SCALE=small; SCALE_TAG=small; MODE=minor; SCALE_LABEL=SMALL_PILOT
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/_common.sh"
run_campaign scripts/parsec_vl/experiments/run_all_supplementary.py "$@"
