#!/usr/bin/env python3
"""PARSEC-VL offline closeout workflow and component commands."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

from icaps_closeout import DATA, DOC, PUBLICATION, ROOT, identity, read, run_aggregation, run_reference
from openvlharness.parsec_vl.research.recovery_study import run as recovery_run


def smoke(run):
    from openvlharness.parsec_vl.research.closeout import price_bounds

    assert price_bounds(10, 12, 8, 9) == (1, 4)
    subprocess.run([sys.executable, "-m", "pytest", "-q", "tests/parsec_vl/test_closeout.py"],
                   cwd=ROOT, check=True)
    print("Closeout mathematical smoke passed")


def preflight(run):
    out = run / "real_tools/preflight.json"
    if out.exists():
        record = read(out)
        if (record["mode"], record["executed_calls"], record["declared_max_calls"]) != ("validate", 0, 72):
            raise ValueError("Expected an offline preflight")
        return
    subprocess.run([sys.executable, str(ROOT / "scripts/icaps_real_visual.py"), "validate",
                    str(ROOT / "docs/icaps2027/REAL_VISUAL_CONTINUATION.json"),
                    "--image-root", str(DATA / "icaps2027-continuation/fixtures/fixture-images"),
                    "--max-calls", "72", "--policies", "legacy", "protected", "rollout",
                    "--publication-selection", str(PUBLICATION / "preregistration.json"),
                    "--out", str(out)], check=True)


def main(argv=None):
    from icaps_closeout_admission import run_admission
    from icaps_closeout_audit import audit, checkpoints
    from icaps_closeout_certificates import run_certificate_supplement, run_near_certificate_supplement
    from icaps_closeout_exhibits import run_exhibits
    from icaps_closeout_fresh import run_fresh
    from icaps_closeout_portfolio import run_development, run_evaluation
    from icaps_closeout_provenance import inspect
    from icaps_closeout_recovery import run_closure
    from icaps_closeout_routes import run_routes
    from icaps_closeout_traces import run_trace_audit

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("component", choices=("smoke", "pilot", "mandatory", "full", "verify",
        "provenance", "aggregation", "references", "certificates", "admission",
        "portfolio-development", "portfolio-evaluation", "recovery", "information-closure",
        "trace-audit", "fresh", "routes", "audit", "exhibits", "preflight"))
    parser.add_argument("run", type=Path)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args(argv)
    run, workers = args.run.resolve(), args.workers
    run.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", str(run / ".matplotlib"))
    p = read(DOC / "analysis_protocol.json")

    def complete(*components):
        for component in components:
            path = run / component
            if not (path / "results.json").is_file():
                return False
            checkpoints(path)
            sources = read(path / "identity.json").get("sources", {})
            if sources != identity([ROOT / key for key in sources]):
                raise ValueError(f"Source identity changed for {component}. Use a new run.")
        return True

    def resume(action, *components):
        if not complete(*components):
            return action()
        print(f"Verified completed components: {', '.join(components)}", flush=True)

    def recovery():
        for tier in ("analytical", "heldout"):
            recovery_run(run / "recovery", tier, workers)

    def certificates():
        resume(lambda: run_certificate_supplement(run, workers), "certificate_supplement")
        resume(lambda: run_near_certificate_supplement(run, workers), "near_certificate_supplement")

    def development():
        if ((run / "portfolio_selector.json").is_file() and complete("portfolio_development")):
            print("Verified completed portfolio development", flush=True)
        else:
            run_development(run, p)

    steps = {"smoke": lambda: smoke(run), "pilot": development,
            "provenance": lambda: inspect(run), "aggregation": lambda: run_aggregation(run),
            "references": lambda: resume(lambda: run_reference(run, p, workers), "references_heldout", "references_larger"),
            "certificates": certificates,
            "admission": lambda: resume(lambda: run_admission(run, workers), "admission_development",
                                         "admission_heldout", "admission_larger"),
            "portfolio-development": development,
            "portfolio-evaluation": lambda: resume(lambda: run_evaluation(run, p), "portfolio_heldout", "portfolio_larger"),
            "recovery": lambda: resume(recovery, "recovery/analytical", "recovery/heldout"),
            "information-closure": lambda: resume(lambda: run_closure(run, workers), "information_closure"),
            "trace-audit": lambda: run_trace_audit(run),
            "fresh": lambda: resume(lambda: run_fresh(run, p, 1), "structural_generalization"),
            "routes": lambda: resume(lambda: run_routes(run, workers), "supplementary_route_study"),
            "audit": lambda: audit(run), "exhibits": lambda: run_exhibits(run),
            "preflight": lambda: preflight(run)}
    targets = {"mandatory": ("provenance", "aggregation", "references", "certificates", "admission",
               "portfolio-development", "portfolio-evaluation", "recovery", "information-closure",
               "trace-audit", "preflight", "audit", "exhibits"),
               "verify": ("smoke", "audit", "exhibits")}
    targets["full"] = (*targets["mandatory"], "fresh", "routes", "exhibits")
    for name in targets.get(args.component, (args.component,)):
        steps[name]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
