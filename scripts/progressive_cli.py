"""Repository launcher for the fixed-calendar progressive scheduling study."""

import argparse
from pathlib import Path

from openvlharness.parsec_vl.research.progressive_closure import solve
from openvlharness.parsec_vl.research.progressive_model import decode
from openvlharness.parsec_vl.research.progressive_oracle import deadline_oracle
from openvlharness.parsec_vl.research.progressive_study import DOC, PRIOR, main as study, numeric, read, write

TIERS={
    "smoke":("freeze","witnesses"),
    "mandatory":("freeze","development","witnesses","deadline-audit","exhaustive","optimize","unsupported"),
    "full":("freeze","development","witnesses","deadline-audit","exhaustive","optimize","dynamic-reference",
            "compatibility","information","scaling","workflows","unsupported"),
}
STAGES=("freeze","development","witnesses","deadline-audit","exhaustive","optimize","dynamic-reference",
        "compatibility","information","scaling","workflows","unsupported")


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=(*TIERS,*STAGES,"historical","solve","deadline","verify","exhibits","package"))
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--protocol",type=Path,default=DOC/"benchmark_protocol.json")
    parser.add_argument("--prior",type=Path,default=PRIOR)
    parser.add_argument("--instance",type=Path)
    parser.add_argument("--method")
    parser.add_argument("--deadlines",nargs="+")
    args=parser.parse_args(argv)
    if args.action in ("solve","deadline"):
        if args.instance is None or args.action=="deadline" and args.deadlines is None:
            parser.error("Provide an original instance and, for deadline queries, exact deadlines")
        try:
            data=read(args.instance)
            original=data.get("instance",data)
            supported={"identity","operations","worlds","observations","budget","penalty","semantics","information","legality"}
            nested={"operations":{"identity","duration","costs","parents","fixed","adoption"},
                    "worlds":{"mass","required","releases"},"observations":{"probe","blocks"}}
            difference=set(original)-supported
            for array,keys in nested.items():
                difference.update(key for item in original.get(array,()) for key in set(item)-keys)
            if difference:
                write(args.out/"solution.json",{"status":"UNSUPPORTED","reason":"OUTSIDE_FIXED_CALENDAR_SCHEMA",
                                                "unsupported_fields":sorted(difference)})
                return 0
            model=decode(original)
        except (AttributeError,TypeError,ValueError,KeyError,ZeroDivisionError) as e:
            write(args.out/"solution.json",{"status":"INVALID_INPUT","reason":type(e).__name__})
            return 0
        if args.action=="solve":
            result=solve(model,method=args.method or "auto")
        else:
            result=deadline_oracle(model,tuple(map(numeric,args.deadlines)),method=args.method or "direct")
        write(args.out/"solution.json",result)
    elif args.action=="historical":
        from progressive_audit import historical
        historical(args.out)
    elif args.action=="verify":
        from progressive_audit import audit
        audit(args.out)
    elif args.action=="exhibits":
        from progressive_exhibits import render
        render(args.out)
    elif args.action=="package":
        from package_icaps_progressive import package
        package(args.out)
    else:
        for phase in TIERS.get(args.action,(args.action,)):
            study([phase,"--out",str(args.out),"--protocol",str(args.protocol),"--prior",str(args.prior)])
    return 0


if __name__=="__main__":
    main()
