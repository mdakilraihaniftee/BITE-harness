"""Command line for the offline gated-tail Attempt 1."""

import argparse
import json
import shutil
from pathlib import Path

from openvlharness.parsec_vl.research.experiments import save
from openvlharness.parsec_vl.research.gated_tail_extras import scope_witnesses, wide_scaling
from openvlharness.parsec_vl.research.gated_tail_relaxation import history
from openvlharness.parsec_vl.research.gated_tail_study import DOC, serial, stage

PHASES = ("witnesses","development","falsification","exact_reference","budgeted","hardness","scaling")


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("component",choices=("smoke","pilot","attempt1","attempt2","validate-model","witnesses",
                        "falsify","compare-exact","parametric","budgeted","hardness","historical","scaling",
                        "verify","exhibits","package"))
    parser.add_argument("run",type=Path)
    parser.add_argument("--workers",type=int,default=6)
    args=parser.parse_args(argv)
    if args.component=="attempt2":
        parser.error("Attempt 2 requires a separate authorization after Gate A review.")
    run=args.run.resolve()
    run.mkdir(parents=True,exist_ok=True)
    config=run/"protocol.json"
    if not config.exists():
        shutil.copyfile(DOC/"protocol.json",config)
    p=json.loads(config.read_bytes())

    def scopes():
        file = run/"model_conformance/scope_witnesses.json"
        if not file.is_file():
            save(file, serial(scope_witnesses()))

    def scale():
        stage(run,"scaling",args.workers)
        wide_scaling(run,p)

    action=args.component
    if action=="validate-model":
        scopes()
    elif action=="smoke":
        scopes()
        stage(run,"witnesses",1)
    elif action=="pilot":
        for phase in ("witnesses","development"):
            stage(run,phase,args.workers)
    elif action=="falsify":
        stage(run,"falsification",args.workers)
    elif action=="compare-exact":
        stage(run,"exact_reference",args.workers)
    elif action=="parametric":
        stage(run,"development",args.workers)
    elif action in ("witnesses","budgeted","hardness"):
        stage(run,action,args.workers)
    elif action=="historical":
        history(run,args.workers)
    elif action=="scaling":
        scale()
    elif action=="attempt1":
        scopes()
        for phase in PHASES:
            stage(run,phase,args.workers)
        wide_scaling(run,p)
        history(run,args.workers)
        from gated_tail_publish import publish
        publish(run)
    elif action in ("verify","exhibits"):
        from gated_tail_publish import publish, verify
        (verify if action=="verify" else publish)(run)
    elif action=="package":
        from package_icaps_closure import package
        package(run)
    return 0
