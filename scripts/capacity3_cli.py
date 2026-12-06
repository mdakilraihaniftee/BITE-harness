"""Additional Phase 3 capacity research commands.

Invoked as:  python scripts/parsec.py research capacity phase3 <action> [--out RUN] ...

Run actions (need --out): freeze, stage NAME, repairs, development, confirmatory,
retrospective, supporting, full, smoke, audit, verify, tables, figures, report, demo.
Instance actions (need --instance FILE.json with a CapacityProblem or {"problem": ...}):
  engine      conditioned engine summary at --deadlines (levels A-E)
  implications  deadline-conditioned implications / conflict at --deadlines (level --level)
  certify     certificate for one conclusion (--target PRESENT:w:o | INFEASIBLE | SEP:w:v)
  check       verify a stored conditioned certificate (--certificate FILE)
  bounds      Phase 3 hierarchy X6..X11 and ablation levels A-E
  reference   exact original optimum (--objective expected|robust) with replay
"""

import argparse
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

GROUPS = {
    "repairs": ("repair_scalar", "repair_flexible", "repair_fresh", "repair_history", "corruption"),
    "development": ("witness", "lambda", "development"),
    "retrospective": ("gaps", "flexible"),
    "confirmatory": ("tiny", "interaction", "broad"),
    "supporting": ("historical", "psplib", "symbolic", "scaling"),
}
ORDER = ("repairs", "development", "retrospective", "confirmatory", "supporting")


def rational(x):
    return float("inf") if x in ("inf", "+inf") else Q(x)


def vec(values):
    return tuple(rational(x) for v in values for x in str(v).split(",") if x != "")


def load_problem(path):
    from openvlharness.parsec_vl.research.capacity_bounds import read_problem

    raw = json.loads(Path(path).read_text())
    return read_problem(raw.get("problem", raw))


def instance_action(args):
    from openvlharness.parsec_vl.research.capacity_phase2_study import jsonable

    problem = load_problem(args.instance)
    m = len(problem.model.worlds)
    if args.action == "engine":
        from openvlharness.parsec_vl.research.capacity_conditioned import run

        D = vec(args.deadlines)
        out = {lv: run(problem, D, lv).summary() for lv in "ABCDE"}
    elif args.action == "implications":
        from openvlharness.parsec_vl.research.capacity_conditioned import implications

        out = implications(problem, vec(args.deadlines), level=args.level)
    elif args.action == "certify":
        from openvlharness.parsec_vl.research.capacity_conditioned import certificate, implications
        from openvlharness.parsec_vl.research.capacity_conditioned_check import dump, verify

        D = vec(args.deadlines)
        kind, *key = (args.target or "INFEASIBLE").split(":")
        key = tuple(int(x) for x in key)
        if kind == "PRESENT":  # strongest parametric statement (Section 81)
            got = implications(problem, D, level=args.level, certify=True)
            hit = [i for i in got["implications"] if (i["world"], i["identity"]) == key]
            cert = hit[0]["certificate"] if hit else certificate(problem, D, kind, key, level=args.level)
        elif kind == "INFEASIBLE":
            got = implications(problem, D, level=args.level, certify=True)
            cert = got["conflict"]["certificate"] if got["conflict"] else None
        else:
            cert = certificate(problem, D, kind, key, level=args.level)
        if cert is None:
            print(json.dumps({"status": "NO_SUCH_CONCLUSION"}))
            return 1
        out = {"verification": verify(problem, cert), "certificate": dump(cert)}
        if args.certificate:
            Path(args.certificate).write_text(json.dumps(out["certificate"], indent=1, default=str) + "\n")
    elif args.action == "check":
        from openvlharness.parsec_vl.research.capacity_conditioned_check import verify

        out = {"verification": verify(problem, json.loads(Path(args.certificate).read_text()))}
    elif args.action == "bounds":
        from openvlharness.parsec_vl.research.capacity_phase3_cases import PROTOCOL
        from openvlharness.parsec_vl.research.capacity_phase3_study import evaluate

        out = evaluate(problem, PROTOCOL, exact=args.exact, robust=False, validate=args.exact)
    elif args.action == "reference":
        from openvlharness.parsec_vl.research.capacity_joint_reference import search

        out = search(problem, args.objective, seconds=120)
    else:
        raise ValueError(args.action)
    print(json.dumps(jsonable(out), indent=1, default=str))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=(
        "freeze", "stage", *GROUPS, "full", "smoke", "audit", "verify", "tables", "figures", "report", "demo",
        "engine", "implications", "certify", "check", "bounds", "reference"))
    parser.add_argument("name", nargs="?")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--workers", type=int)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--instance", type=Path)
    parser.add_argument("--certificate", type=Path)
    parser.add_argument("--deadlines", nargs="+")
    parser.add_argument("--level", default="E", choices=("A", "B", "C", "D", "E"))
    parser.add_argument("--target")
    parser.add_argument("--objective", default="expected", choices=("expected", "robust", "mean", "min_charge"))
    parser.add_argument("--exact", action="store_true", help="bounds: also run the exact reference")
    args = parser.parse_args(argv)
    if args.action in ("engine", "implications", "certify", "check", "bounds", "reference"):
        if args.instance is None:
            parser.error("Provide --instance")
        if args.action in ("engine", "implications", "certify") and not args.deadlines:
            parser.error("Provide --deadlines")
        if args.action == "check" and args.certificate is None:
            parser.error("Provide --certificate")
        return instance_action(args)
    if args.out is None:
        parser.error("Provide --out")
    from openvlharness.parsec_vl.research.capacity_phase3_study import freeze, run

    if args.action == "freeze":
        freeze(args.out)
        print("frozen", args.out / "preregistration.json")
    elif args.action == "stage":
        r = run(args.name, args.out, workers=args.workers, limit=args.limit)
        print(args.name, r["status"], "errors", r["errors"], "rows", len(r["rows"]))
    elif args.action in GROUPS or args.action in ("full", "smoke"):
        groups = ORDER if args.action in ("full", "smoke") else (args.action,)
        limit = 2 if args.action == "smoke" else args.limit
        for gname in groups:
            for name in GROUPS[gname]:
                r = run(name, args.out, workers=args.workers, limit=limit)
                print(name, r["status"], "errors", r["errors"], "rows", len(r["rows"]), flush=True)
        if args.action in ("full", "smoke"):
            from capacity3_audit import audit
            from capacity3_exhibits import publish

            audit(args.out)
            publish(args.out)
    elif args.action in ("audit", "verify"):
        from capacity3_audit import audit

        return 0 if audit(args.out)["status"] == "PASS" else 1
    elif args.action in ("tables", "figures", "report"):
        from capacity3_exhibits import publish

        publish(args.out)
    elif args.action == "demo":
        from capacity3_demo import demo

        demo(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
