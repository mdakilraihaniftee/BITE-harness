"""Run or reproduce the mandatory-backbone scheduling study."""

import argparse
from pathlib import Path

from openvlharness.parsec_vl.research.normalform_bottleneck import (
    critical_budgets,
    expected,
    sweep,
)
from openvlharness.parsec_vl.research.normalform_model import decode, normalize, oracle
from openvlharness.parsec_vl.research.normalform_study import (
    DOC,
    PRIOR,
    numeric,
    read,
    wire_json,
    write,
)
from openvlharness.parsec_vl.research.normalform_study import main as study

STAGES = (
    "freeze",
    "development",
    "witnesses",
    "normalization",
    "deadline-audit",
    "hardness",
    "bottleneck",
    "phase1-regression",
    "historical",
    "repair",
    "information",
    "dynamic-reference",
    "scaling",
)
TIERS = {
    "smoke": ("freeze", "witnesses", "timing"),
    "mandatory": (*STAGES[:10], "frontier", "central-audit"),
    "full": STAGES + ("frontier", "workflows", "verify", "exhibits"),
}


def solve_action(args, parser):
    if args.instance is None or args.action == "deadline" and not args.deadlines:
        parser.error("Provide --instance and, for deadline queries, --deadlines")
    try:
        row = read(args.instance)
        original = row.get("instance", row)
        supported = {
            "identity",
            "operations",
            "worlds",
            "backbone",
            "budget",
            "penalty",
            "adoption",
            "public_releases",
            "declared_start_independence",
            "workers",
            "capacities",
            "schema",
        }
        if row.get("schema", original.get("schema", 2)) != 2:
            return {"status": "UNSUPPORTED", "reason": "UNKNOWN_NORMALFORM_SCHEMA"}
        unknown = set(original) - supported
        for key, names in (
            (
                "operations",
                {
                    "identity",
                    "costs",
                    "parents",
                    "guard",
                    "speculative",
                    "must_succeed",
                    "pool",
                },
            ),
            ("worlds", {"mass", "required", "durations", "outcomes", "releases"}),
        ):
            unknown.update(
                f"{key}.{field}"
                for record in original.get(key, ())
                for field in set(record) - names
            )
        if unknown:
            return {"status": "UNSUPPORTED", "fields": sorted(unknown)}
        model = decode(original)
        tuple_of = lambda xs: None if xs is None else tuple(map(numeric, xs))
    except (
        AttributeError,
        TypeError,
        ValueError,
        KeyError,
        ZeroDivisionError,
    ) as error:
        return {"status": "INVALID_INPUT", "reason": type(error).__name__}
    try:
        normal = normalize(
            model, relax_capacity=args.relax_capacity, information=args.information
        )
        if args.action == "deadline":
            return oracle(
                normal, tuple_of(args.deadlines), method=args.method or "direct"
            )
        if args.objective == "expected":
            return expected(normal, method=args.method or "auto")
        if args.objective == "critical":
            return critical_budgets(
                model, offsets=tuple_of(args.offset), slopes=tuple_of(args.slope)
            )
        return sweep(
            normal,
            objective=args.objective,
            offset=tuple_of(args.offset),
            slope=tuple_of(args.slope),
        )
    except (TypeError, ValueError, ZeroDivisionError) as error:
        if str(error) == "INFEASIBLE_PHYSICAL_BACKBONE":
            return {"status": "INFEASIBLE_PHYSICAL", "reason": str(error)}
        return {"status": "UNSUPPORTED", "reason": str(error)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=(
            *TIERS,
            *STAGES,
            "solve",
            "deadline",
            "timing",
            "frontier",
            "workflows",
            "audit",
            "verify",
            "exhibits",
            "package",
        ),
    )
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--protocol", type=Path, default=DOC / "protocol.json")
    parser.add_argument("--prior", type=Path, default=PRIOR)
    parser.add_argument("--instance", type=Path)
    parser.add_argument(
        "--objective",
        default="expected",
        choices=("expected", "robust", "affine_charge", "lex", "critical"),
    )
    parser.add_argument(
        "--information",
        default="progressive",
        choices=("progressive", "final", "perfect"),
    )
    parser.add_argument("--relax-capacity", action="store_true")
    parser.add_argument("--method")
    for option in ("deadlines", "offset", "slope"):
        parser.add_argument(f"--{option}", nargs="+")
    args = parser.parse_args(argv)
    if args.action in ("solve", "deadline"):
        write(args.out / "solution.json", wire_json(solve_action(args, parser)))
        return 0
    for stage in TIERS.get(args.action, (args.action,)):
        if stage == "workflows":
            from normalform_support import historical_timing, produce

            produce(args.out)
            historical_timing(args.out)
        elif stage == "timing":
            from normalform_support import boundary

            write(args.out / "timing/results.json", {"rows": wire_json(boundary())})
        elif stage == "frontier":
            from normalform_support import verify_frontiers

            verify_frontiers(args.out)
        elif stage == "central-audit":
            from normalform_audit import corruptions, load_archive

            archive, _ = load_archive()
            write(
                args.out / "central_audit.json",
                {"corruptions_rejected": corruptions(archive)},
            )
        elif stage in ("audit", "verify"):
            from normalform_audit import audit

            audit(args.out)
        elif stage == "exhibits":
            from normalform_exhibits import render

            if not (args.out / "CLAIMS.json").exists():
                from normalform_publish import publish

                publish(args.out)
            render(args.out)
        elif stage == "package":
            from package_icaps_normalform import package

            package(args.out)
        else:
            study(
                [
                    stage,
                    "--out",
                    str(args.out),
                    "--protocol",
                    str(args.protocol),
                    "--prior",
                    str(args.prior),
                ]
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
