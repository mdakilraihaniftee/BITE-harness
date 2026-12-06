"""Additional Phase 2 capacity research commands.

Invoked as:  python scripts/parsec.py research capacity phase2 <action> --out RUN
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
    "development": ("regression", "interval", "parametric", "development"),
    "heldout": ("flexible", "fresh", "historical", "psplib"),
    "supporting": ("symbolic", "scaling"),
}


def rational(x):
    return float("inf") if x in ("inf", "+inf") else Q(x)


def vec(values):
    """Rational vector from CLI values; '--offset=-5/3,5' allows negative entries."""
    return tuple(rational(x) for v in values for x in str(v).split(",") if x != "")


def load_problem(path):
    from openvlharness.parsec_vl.research.capacity_bounds import read_problem

    raw = json.loads(Path(path).read_text())
    return read_problem(raw.get("problem", raw))


def instance_action(args):
    from openvlharness.parsec_vl.research.capacity_objective import validate
    from openvlharness.parsec_vl.research.capacity_phase2_study import jsonable
    from openvlharness.parsec_vl.research.capacity_windows import prepare

    problem = load_problem(args.instance)
    g = problem.model
    query = {"objective": args.objective}
    if args.offset:
        query["offset"] = vec(args.offset)
    if args.slope:
        query["slope"] = vec(args.slope)
    contract = validate(query, g)
    prep = prepare(problem)
    if args.action == "bounds":
        from openvlharness.parsec_vl.research.capacity_parametric import solve

        out = {"objective": contract.identity()}
        if contract.scalar:
            for lv in ("W0", "W1", "W2", "W3"):
                s = solve(prep, contract, lv, record=False)
                out[lv] = {"root": s.get("scalar"), "objective": s.get("objective"), "status": s["status"]}
        else:
            from openvlharness.parsec_vl.research.capacity_bounds import lower_bounds
            from openvlharness.parsec_vl.research.capacity_expected import hierarchy

            ph = lower_bounds(problem, mode=contract.mode, cp_seconds=0.5)
            h = hierarchy(problem, query, prep=prep, phase1=ph)
            out |= {k: h.get(k) for k in ("X0", "X1", "X2", "X3", "X4", "X5", "X6", "X5_status", "X6_status", "X3_core")}
    elif args.action == "energy":
        from openvlharness.parsec_vl.research.capacity_windows import query as fixed_query

        D = vec(args.deadlines)
        out = fixed_query(prep, D, args.level, certificate=True)
    elif args.action == "certify":
        from openvlharness.parsec_vl.research.capacity_parametric import solve
        from openvlharness.parsec_vl.research.capacity_scalar_certificate import issue, verify

        s = solve(prep, contract, args.level)
        cert = issue(prep, s, contract, args.level)
        out = {"certificate": cert, "verification": verify(problem, query, cert, args.level)}
        if args.certificate:
            from openvlharness.parsec_vl.research.progressive_study import write

            write(args.certificate, jsonable(cert))
    elif args.action == "reference":
        from openvlharness.parsec_vl.research.capacity_flexible import optimum

        out = optimum(problem, query, seconds=60)
    elif args.action == "realize":
        from openvlharness.parsec_vl.research.capacity_parametric import solve
        from openvlharness.parsec_vl.research.capacity_realization import realize

        root = solve(prep, contract if contract.scalar else None, "W3",
                     offset=(0,) * len(g.worlds), slope=(1,) * len(g.worlds)).get("scalar")
        out = realize(problem, query, prep, root=root)
    print(json.dumps(jsonable(out), indent=1, default=str))


def check_certificate(args):
    """Verify a stored scalar certificate against an instance (never trusts the issuer)."""
    from openvlharness.parsec_vl.research.capacity_scalar_certificate import verify

    problem = load_problem(args.instance)
    raw = json.loads(Path(args.certificate).read_text())

    def decode(x):
        if isinstance(x, list):
            return tuple(decode(v) for v in x)
        if isinstance(x, dict):
            return {k: decode(v) for k, v in x.items()}
        if isinstance(x, str) and x not in ("inf",) and (x.lstrip("-").replace("/", "").isdigit()):
            return Q(x)
        if x == "inf":
            return float("inf")
        if x == "-inf":
            return float("-inf")
        return x

    cert = decode(raw)
    cert["coverage"] = list(cert["coverage"])
    query = {"objective": args.objective}
    if args.offset:
        query["offset"] = vec(args.offset)
    if args.slope:
        query["slope"] = vec(args.slope)
    print(verify(problem, query, cert, args.level))


def reconcile(out, workers=None, limit=None):
    """Historical evidence reconciliation (Gate A); writes OUT/historical-reconciliation."""
    from openvlharness.parsec_vl.research.capacity_history import reconcile as rec, summarize, tasks
    from openvlharness.parsec_vl.research.capacity_runner import source_identity, stage

    limits = {"states": 1500000, "seconds": 120}
    items = tasks(limits)
    if limit:
        items = items[:limit]
    res = stage(out, "historical-reconciliation", items, rec,
                identity={"stage": "historical-reconciliation", "limits": limits, "source": source_identity()},
                workers=workers or 6, keys=[x[0]["id"] for x in items])
    print("historical-reconciliation errors", res["errors"],
          summarize([r for r in res["rows"] if r.get("status") != "ERROR"]), flush=True)
    return res


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=(
        "freeze", "stage", "development", "heldout", "supporting", "full", "smoke",
        "audit", "verify", "report", "tables", "figures", "demo", "reconcile",
        "bounds", "energy", "certify", "check-certificate", "reference", "realize"))
    parser.add_argument("name", nargs="?")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--workers", type=int)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--instance", type=Path)
    parser.add_argument("--certificate", type=Path)
    parser.add_argument("--objective", default="robust",
                        choices=("robust", "affine_charge", "lex", "expected", "mean"))
    parser.add_argument("--offset", nargs="+")
    parser.add_argument("--slope", nargs="+")
    parser.add_argument("--deadlines", nargs="+")
    parser.add_argument("--level", default="W3", choices=("W0", "W1", "W2", "W3"))
    args = parser.parse_args(argv)
    if args.action in ("bounds", "energy", "certify", "reference", "realize"):
        if args.instance is None:
            parser.error("Provide --instance")
        if args.action == "energy" and not args.deadlines:
            parser.error("Provide --deadlines")
        return instance_action(args) or 0
    if args.action == "check-certificate":
        if args.instance is None or args.certificate is None:
            parser.error("Provide --instance and --certificate")
        return check_certificate(args) or 0
    if args.out is None:
        parser.error("Provide --out")
    from openvlharness.parsec_vl.research.capacity_phase2_study import freeze, run

    if args.action == "freeze":
        freeze(args.out)
    elif args.action == "stage":
        r = run(args.name, args.out, workers=args.workers, limit=args.limit)
        print(args.name, r["status"], "errors", r["errors"], "rows", len(r["rows"]))
    elif args.action == "reconcile":
        reconcile(args.out, args.workers, args.limit)
    elif args.action in GROUPS or args.action in ("full", "smoke"):
        names = (sum(GROUPS.values(), ()) if args.action in ("full", "smoke") else GROUPS[args.action])
        limit = 4 if args.action == "smoke" else args.limit
        if "historical" in names and not (args.out / "historical-reconciliation/results.json").exists():
            reconcile(args.out, args.workers, limit)
        for name in names:
            r = run(name, args.out, workers=args.workers, limit=limit)
            print(name, r["status"], "errors", r["errors"], "rows", len(r["rows"]), flush=True)
        if args.action in ("full", "smoke"):
            from capacity2_audit import audit
            from capacity2_exhibits import publish

            audit(args.out)
            publish(args.out)
    elif args.action in ("audit", "verify"):
        from capacity2_audit import audit

        audit(args.out)
    elif args.action in ("report", "tables", "figures"):
        from capacity2_exhibits import publish

        publish(args.out)
    elif args.action == "demo":
        from capacity2_demo import demo

        demo(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
