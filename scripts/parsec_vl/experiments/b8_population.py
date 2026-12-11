#!/usr/bin/env python3
"""Freeze a candidate population against a reviewed exclusion ledger."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.confirmation import freeze


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", required=True, type=Path)
    parser.add_argument("--exclusions", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--seed", required=True)
    parser.add_argument("--per-family", default=16, type=int)
    parser.add_argument("--per-dataset", default=8, type=int)
    args = parser.parse_args(argv)
    receipt = freeze(args.candidates, args.exclusions, args.output, seed=args.seed, per_family=args.per_family, per_dataset=args.per_dataset)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
