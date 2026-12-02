#!/usr/bin/env python3
"""Recompute the headline certificate and admission arithmetic using only the review ZIP."""

import csv
import json
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path


def verify_review(root):
    for line in (root / "SHA256SUMS").read_text().splitlines():
        expected, key = line.split(maxsplit=1)
        assert sha256((root / key).read_bytes()).hexdigest() == expected, key
    with (root / "tables/instance_certificates.csv").open() as f:
        rows = list(csv.DictReader(f))
    by_population = {}
    for population in ("heldout", "larger"):
        counters = Counter()
        for r in rows:
            if r["population"] != population:
                continue
            na_l, na_u, pi_l, pi_u = (Fraction(r[field + "_fraction"])
                                    for field in ("lower_NA","upper_NA","lower_PI","upper_PI"))
            assert pi_l <= pi_u <= na_u and na_l <= na_u
            lower, upper = max(0, na_l - pi_u), na_u - pi_l
            assert abs(float(lower) - float(r["price_lower"])) < 1e-8
            assert abs(float(upper) - float(r["price_upper"])) < 1e-8
            gap = na_u - na_l
            status = "EXACT_BOUND_MATCH" if not gap else "NEAR_OPTIMAL_CERTIFICATE" if (
                gap <= 100 and gap * 50 <= na_u) else "VALID_NONZERO_GAP"
            assert r["certificate"] == status
            counters[status] += 1
            counters["zero"] += upper == 0
            counters["positive"] += lower > 0
        by_population[population] = dict(counters)
    with (root / "tables/admission_trajectory_matched.csv").open() as handle:
        matched = list(csv.DictReader(handle))
    for record in matched:
        assert sum(int(record[k]) for k in ("TA","FA","FR","TR")) == int(record["proposals"])
    primary = [r for r in matched if r["population"] == "heldout" and r["policy"] in ("robust","summed")]
    assert len(primary) == 2
    for row in primary:
        if row["policy"] == "robust":
            assert row["FR"] == row["FA"] == "0"
    print(json.dumps({"certificates": by_population, "matched_admission": primary}, indent=2))
    return by_population


if __name__ == "__main__":
    verify_review(Path(__file__).resolve().parent)
