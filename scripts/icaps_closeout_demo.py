#!/usr/bin/env python3
"""Print independently cross-checked conclusions for the offline advisor demo."""

import argparse
from pathlib import Path

from icaps_closeout import read


def demo(run):
    summary = read(run / "study_summary.json")
    admission = read(run / "admission_heldout/summary.json")["views"]["trajectory_matched"]
    audit = read(run / "independent-audit.json")
    print("Budget two. Pay for the required probe, then dispatch the observed branch.")
    print("The immediate cap can admit a premature branch and strand the opposite world.")
    print("Scenario-wise protection admits", admission["robust"]["TA"], "affordable offers and",
          admission["robust"]["FA"], "unaffordable offers in the matched replay.")
    for row in summary["populations"]:
        population = row["population"]
        independently = audit[population]
        assert independently["zero_price"] == row["PROVEN_ZERO"]
        assert independently["verified_NA_exact"] == row["na_exact"]
        print(f"{population}: {row['n']} cases, {row['na_exact']} exact NA values, "
              f"{row['PROVEN_ZERO']} zero information prices, "
              f"{row['mean_achievable_headroom']:.2f} ms-equivalent mean achievable headroom.")
    print("Planning-time and physical timing use separate measured units.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    demo(parser.parse_args().run)
