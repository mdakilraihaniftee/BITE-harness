"""Portable commands for the exact budgeted scheduling research artifact."""

import argparse
import json
from pathlib import Path

from openvlharness.parsec_vl.research.gated_tail_budget_benchmarks import from_record
from openvlharness.parsec_vl.research.gated_tail_budget_certificate import canonical_json, verify
from openvlharness.parsec_vl.research.gated_tail_budget_study import HISTORY, PROTOCOL, main as study
from openvlharness.parsec_vl.research.gated_tail_budgeted import prepare, solve_budgeted

TIERS = {
    "smoke":("freeze","witnesses"),
    "development":("development",),
    "mandatory":("freeze","witnesses","primary","dynamic","scaling","controls","historical","workflows"),
    "full":("development","freeze","witnesses","primary","dynamic","scaling","controls","historical","workflows"),
    "validate":("primary",),
    "dynamic-reference":("dynamic",),
    "information":("primary",),
}
PHASES=("freeze","witnesses","dynamic","primary","scaling","controls","historical","workflows")


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=(*TIERS,*PHASES,"solve","audit","exhibits","verify","package"))
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--protocol",type=Path,default=PROTOCOL)
    parser.add_argument("--history",type=Path,default=HISTORY)
    parser.add_argument("--instance",type=Path)
    parser.add_argument("--semantics",choices=("private","adopted"),default="private")
    parser.add_argument("--method",default="auto")
    parser.add_argument("--check-historical-manifests",action="store_true")
    args=parser.parse_args(argv)
    args.out.mkdir(parents=True,exist_ok=True)
    action=args.action
    if action=="solve":
        if args.instance is None:
            parser.error("solve requires --instance")
        try:
            encoded = json.loads(args.instance.read_text())
            row = encoded.get("instance", encoded) if isinstance(encoded, dict) else encoded
            model = from_record(row) if isinstance(row, dict) and "operations" in row else row
        except (KeyError, TypeError, ValueError, ZeroDivisionError) as error:
            result = {"status":"INVALID_INPUT", "limitations":[f"Invalid original-instance record ({type(error).__name__})"]}
        else:
            result = solve_budgeted(model,args.semantics,method=args.method)
        if "objective" in result:
            p = prepare(model,args.semantics)
            evidence=verify(model,args.semantics,result,p.loose,include=True,require_proof=False)
            result["physical_and_root_cut_certificate"]=evidence
            result["certificate_verified"]=evidence["verification_status"] in {
                "OPTIMALITY_PROVED","OPTIMALITY_INDEPENDENTLY_CONFIRMED"}
        (args.out/"solution.json").write_text(canonical_json(result)+"\n")
    elif action in ("audit","verify","exhibits","package"):
        if action=="audit":
            from gated_tail_budgeted_audit import audit
            audit(args.out,history=args.check_historical_manifests)
        elif action=="exhibits":
            from gated_tail_budgeted_exhibits import exhibits
            exhibits(args.out)
        elif action=="verify":
            from gated_tail_budgeted_verify import verify_artifacts
            verify_artifacts(args.out)
        else:
            from package_icaps_budgeted import package
            package(args.out)
    else:
        for phase in TIERS.get(action,(action,)):
            study([phase,"--out",str(args.out),"--protocol",str(args.protocol),"--history",str(args.history)])
    return 0


if __name__=="__main__":
    main()
