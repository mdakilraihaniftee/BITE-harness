"""Phase 3 compact information-tree optimization and verification CLI."""

import argparse
from dataclasses import fields
from pathlib import Path

from openvlharness.parsec_vl.research.normalform_cases import survival
from openvlharness.parsec_vl.research.normalform_historical import load_archive
from openvlharness.parsec_vl.research.normalform_model import (
    BackboneModel,
    Operation,
    World,
    decode,
    realize_events,
    replay,
)
from openvlharness.parsec_vl.research.progressive_study import numeric, read, write
from openvlharness.parsec_vl.research.tree_certificate import (
    issue,
    pack,
    unpack,
    verify,
)
from openvlharness.parsec_vl.research.tree_closure import solve as expected_closure
from openvlharness.parsec_vl.research.tree_deadline import deadline, prepare_tree
from openvlharness.parsec_vl.research.tree_study import (
    DOC,
    PHASE1,
    PHASE2,
    STAGES,
    historical,
    stage_run,
)
from openvlharness.parsec_vl.research.tree_thresholds import solve

COMPONENTS = (
    "tree_construction",
    "tree_deadlines",
    "tree_floors",
    "tree_thresholds",
    "tree_affine",
    "tree_verification",
    "certificates",
)
INDEPENDENT = (
    "frontiers",
    "fresh_benchmarks",
    "physical_reference",
    "historical_certification",
)
TIERS = {
    "smoke": ("freeze", "certificate_repair", "development", "demo"),
    "mandatory": (
        "freeze",
        *STAGES[:9],
        "historical_certification",
        "historical_reconciliation",
    ),
    "full": ("freeze", *STAGES, "components", "unsupported", "demo", "audit", "report"),
}


def original(path):
    value = read(path)
    if value.get("schema", 2) != 2:
        raise ValueError("Unsupported physical model schema")
    model = value.get("instance", value)
    shape = {f.name for f in fields(BackboneModel)}
    if set(model) - shape - {"schema"}:
        raise ValueError("Out-of-scope original input fields")
    for array, cls in (("operations", Operation), ("worlds", World)):
        recognized = {f.name for f in fields(cls)}
        if any(set(row) - recognized for row in model[array]):
            raise ValueError(f"Out-of-scope {array} fields")
    return decode(model)


def demo(out):
    g = survival()
    t = prepare_tree(g)
    answer = solve(t, proof=True)
    proof = issue(t, result=answer)
    realized = realize_events(t.normalized, answer["selected"]["starts"])
    write(
        out / "demo/result.json",
        pack(
            {
                "instance": g.identity,
                "history": t.normalized.observations,
                "tree": proof["tree"],
                "floor": t.floors,
                "optimization": answer,
                "certificate": verify(g, proof),
                "information_event_replay": replay(
                    g, realized, contract="INFORMATION_EVENT"
                ),
            }
        ),
    )
    write(out / "demo/certificate.json", pack(proof))


def solve_cli(args, parser):
    if args.instance is None:
        parser.error("Provide --instance with an original schema-2 model")
    if args.action == "check-certificate" and args.certificate is None:
        parser.error("Provide --certificate")
    try:
        g = original(args.instance)
        if args.action == "check-certificate":
            payload = verify(
                g,
                unpack(read(args.certificate)),
                require_original_capacity=not args.relax_capacity,
            )
        else:
            data = prepare_tree(g, relax_capacity=args.relax_capacity)
            offset = None if args.offset is None else tuple(map(numeric, args.offset))
            slope = None if args.slope is None else tuple(map(numeric, args.slope))
            if args.action == "deadline":
                if not args.deadlines:
                    parser.error("Provide --deadlines")
                payload = deadline(
                    data, tuple(map(numeric, args.deadlines)), proof=True
                )
            elif args.objective == "expected":
                payload = expected_closure(data)
            else:
                payload = solve(
                    data,
                    objective=args.objective,
                    offset=offset,
                    slope=slope,
                    proof=True,
                )
                if payload["status"] != "INVALID_INPUT":
                    p = issue(
                        data,
                        result=payload,
                        objective=args.objective,
                        offset=offset,
                        slope=slope,
                    )
                    payload["certificate_verification"] = verify(g, p)
                    write(args.out / "certificate.json", pack(p))
    except (TypeError, ValueError, KeyError, ZeroDivisionError) as error:
        payload = {
            "status": "REJECTED"
            if args.action == "check-certificate"
            else "UNSUPPORTED",
            "reason": str(error),
        }
        if str(error) == "INFEASIBLE_PHYSICAL_BACKBONE":
            payload["status"] = "INFEASIBLE_PHYSICAL"
    write(args.out / "solution.json", pack(payload))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=(
            *TIERS,
            "freeze",
            *STAGES,
            *COMPONENTS,
            "verify",
            "components",
            "demo",
            "solve",
            "deadline",
            "check-certificate",
            "check-original",
            "unsupported",
            "audit",
            "report",
            "package",
        ),
    )
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--protocol", type=Path, default=DOC / "protocol.json")
    parser.add_argument("--prior", type=Path, default=PHASE2)
    parser.add_argument("--phase1", type=Path, default=PHASE1)
    parser.add_argument("--instance", type=Path)
    parser.add_argument("--certificate", type=Path)
    parser.add_argument("--archived-id")
    parser.add_argument(
        "--objective",
        choices=("robust", "affine_charge", "lex", "expected"),
        default="robust",
    )
    parser.add_argument("--relax-capacity", action="store_true")
    for field in ("offset", "slope", "deadlines"):
        parser.add_argument(f"--{field}", nargs="+")
    args = parser.parse_args(argv)
    if args.action in ("solve", "deadline", "check-certificate"):
        solve_cli(args, parser)
        return 0
    if args.action == "check-original":
        if not args.archived_id:
            parser.error("Provide --archived-id")
        archive, _ = load_archive()
        prior = {
            r["id"]: r for r in read(args.prior / "historical/results.json")["rows"]
        }
        controls = {
            r["id"]: r
            for r in read(args.prior / "capacity_repair/results.json")["rows"]
        }
        group = archive[args.archived_id]
        verified = historical(
            (
                group[0],
                group[1],
                prior[args.archived_id],
                controls.get(args.archived_id),
            )
        )
        write(args.out / "solution.json", pack(verified[0]))
        return 0
    for action in TIERS.get(args.action, (args.action,)):
        if action == "demo":
            demo(args.out)
        elif action in (
            *COMPONENTS,
            "components",
            "unsupported",
            "report",
            "audit",
            "verify",
            "package",
        ):
            from tree_publish import dispatch

            dispatch(action, args)
        else:
            stage_run(action, args.out, args.protocol, args.prior, args.phase1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
