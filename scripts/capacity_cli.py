"""Finite-capacity research, certificate and publication command group."""

import argparse
import sys
from dataclasses import asdict
from pathlib import Path

from openvlharness.parsec_vl.research.capacity_bounds import (
    energy_query,
    read_problem,
    verify_interval,
)
from openvlharness.parsec_vl.research.capacity_certificate import (
    issue,
    relaxation,
    verify_interval_certificate,
)
from openvlharness.parsec_vl.research.capacity_psplib import DATA, OPT, cases, inputs
from openvlharness.parsec_vl.research.capacity_study import DOC, STAGES, run, smoke
from openvlharness.parsec_vl.research.causal_capacity import (
    dispatch_policy,
    verify_policy,
)
from openvlharness.parsec_vl.research.normalform_study import wire_json
from openvlharness.parsec_vl.research.progressive_study import numeric, read, write
from openvlharness.parsec_vl.research.tree_deadline import prepare_tree

GROUPS = {
    "lower-bounds": ("analytical", "tiny"),
    "realization": ("tiny", "historical"),
    "information-energy": ("analytical", "tiny", "symbolic"),
    "theorems": ("analytical", "symbolic", "optional-information"),
}


def instance_command(args):
    p = read_problem(read(args.instance))
    query = {"objective": args.objective}
    if args.offset is not None:
        query["offset"] = tuple(map(numeric, args.offset))
    if args.slope is not None:
        query["slope"] = tuple(map(numeric, args.slope))
    if args.action == "bounds":
        result = relaxation(p, query)
    elif args.action == "energy":
        D = tuple(map(numeric, args.deadlines))
        if len(D) != len(p.model.worlds):
            raise ValueError("One deadline per supported world is required")
        result = energy_query(
            p, prepare_tree(p.model, relax_capacity=True), D, exhaustive=args.exhaustive
        )
        if result["status"] == "COMPULSORY_INTERVAL_INFEASIBLE":
            verify_interval(p, D, result)
    elif args.action == "check-certificate":
        data = read(args.certificate)
        from capacity_audit import table

        canonical = issue(p, query, table(data["starts"]))
        if wire_json(canonical) != data:
            raise ValueError(
                "Expected model, query, physical schedule or bound differs"
            )
        result = verify_interval_certificate(p, query, canonical)
    else:
        found = dispatch_policy(p, order=args.order)
        result = found
        if found["status"] == "CANDIDATE":
            result = verify_policy(
                p,
                found["starts"],
                mode=query["objective"],
                offset=query.get("offset"),
                slope=query.get("slope"),
            )
            write(
                args.out / "certificate.json",
                wire_json(issue(p, query, found["starts"])),
            )
    write(args.out / "solution.json", wire_json(result))
    print(result.get("disposition", result.get("status", result.get("verification"))))


def external_preflight(out, directory):
    record = {
        "data_url": DATA,
        "optimum_url": OPT,
        "dataset": "Official J30 single mode",
        "selection": "48 originals, one per parameter group, instance = 1 + (7p + 4) mod 10",
        "status": "FILES_REQUIRED" if directory is None else "PASSED",
    }
    if directory is not None:
        record["files"] = inputs(directory)
        record["instances"] = [
            {"id": row[0].name, "bytes_sha256": row[3], "published_optimum": row[4]}
            for row in cases(directory)
        ]
    write(out / "external-preflight.json", record)
    print(record["status"])


def main(argv=None):
    command = sys.argv[1:] if argv is None else list(argv)
    if command[:1] == ["phase2"]:
        # Additional Phase 2 commands (scripts/capacity2_cli.py).
        from capacity2_cli import main as phase2

        return phase2(command[1:])
    if command[:1] == ["phase3"]:
        # Additional Phase 3 commands (scripts/capacity3_cli.py).
        from capacity3_cli import main as phase3

        return phase3(command[1:])
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=(
            "freeze",
            "smoke",
            "full",
            "demo",
            "audit",
            "verify",
            "report",
            "figures",
            "tables",
            "external-preflight",
            "bounds",
            "energy",
            "realize",
            "check-certificate",
            *STAGES,
            *GROUPS,
        ),
    )
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--protocol", type=Path, default=DOC / "protocol.json")
    parser.add_argument("--psplib", type=Path)
    parser.add_argument("--instance", type=Path)
    parser.add_argument("--certificate", type=Path)
    parser.add_argument(
        "--objective",
        choices=("robust", "affine_charge", "lex", "expected", "mean"),
        default="robust",
    )
    parser.add_argument("--offset", nargs="+")
    parser.add_argument("--slope", nargs="+")
    parser.add_argument("--deadlines", nargs="+")
    parser.add_argument("--exhaustive", action="store_true")
    parser.add_argument(
        "--order",
        choices=("protected", "mandatory", "critical", "latest", "informed"),
        default="critical",
    )
    args = parser.parse_args(argv)
    if args.action in ("bounds", "energy", "realize", "check-certificate"):
        if args.instance is None:
            parser.error("Provide --instance")
        if args.action == "energy" and args.deadlines is None:
            parser.error("Provide --deadlines")
        if args.action == "check-certificate" and args.certificate is None:
            parser.error("Provide --certificate")
        instance_command(args)
    elif args.action == "external-preflight":
        external_preflight(args.out, args.psplib)
    elif args.action in ("smoke", "demo"):
        smoke(args.out)
        if args.action == "demo":
            from openvlharness.parsec_vl.research.capacity_cases import shared_witness

            write(args.out / "demo/instance.json", wire_json(asdict(shared_witness())))
            rows = read(args.out / "smoke/results.json")["rows"]
            write(args.out / "demo/certificate.json", rows[-1]["certificate"])
            summary = args.out / "NUMBERS_FREEZE.json"
            if summary.exists():
                print("Historical and held-out comparisons", read(summary)["headline"])
    elif args.action in ("audit", "verify"):
        from capacity_audit import audit

        audit(args.out, args.psplib)
    elif args.action in ("report", "figures", "tables"):
        from capacity_exhibits import publish

        publish(args.out, args.action)
    elif args.action == "freeze":
        run("freeze", args.out, args.protocol, args.psplib)
    else:
        stages = (
            STAGES if args.action == "full" else GROUPS.get(args.action, (args.action,))
        )
        if args.action == "full":
            smoke(args.out)
        run("freeze", args.out, args.protocol, args.psplib)
        for stage in stages:
            if stage == "external" and args.psplib is None and args.action == "full":
                external_preflight(args.out, None)
            else:
                run(stage, args.out, args.protocol, args.psplib)
        if args.action == "full":
            from capacity_audit import audit
            from capacity_exhibits import publish

            audit(args.out, args.psplib)
            publish(args.out, "report")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
