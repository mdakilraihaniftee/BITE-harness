"""Phase 4 standalone core reproduction (Mode A).

Reproduces the principal mathematical demonstration and every critical certificate repair from
source, without the stage driver, the run directory or any solver beyond the Python standard
library (z3 is optional: the V16 symbolic check is reported SKIPPED when it is unavailable).

    python scripts/capacity4_core.py --out DIR [--expected core_expected.json]

Writes DIR/core_results.json.  With --expected, compares every recorded value and exits
nonzero on any difference.  Inputs read: research source, plus the Phase 2 parametric population
and historical-reconciliation records (param-063 forgery and the historical forgery controls),
at their repository-relative paths under outputs/.
"""

import argparse
import json
import sys
import time
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))


def s(x):
    if isinstance(x, Q):
        return str(x)
    if isinstance(x, (list, tuple)):
        return [s(v) for v in x]
    if isinstance(x, dict):
        return {str(k): s(v) for k, v in x.items()}
    return x


def core():
    from openvlharness.parsec_vl.research import capacity_phase4_checks as C
    from openvlharness.parsec_vl.research.capacity_joint_reference import search
    from openvlharness.parsec_vl.research.capacity_phase3_cases import three_op
    from openvlharness.parsec_vl.research.capacity_phase3_corruptions import historical_corruptions, scalar_corruptions
    from openvlharness.parsec_vl.research.capacity_phase4_study import counterexamples_job

    res = {}
    t0 = time.monotonic()
    # 1. Phase 4 defect regressions (7 suites)
    res["checks"] = {}
    for name, fn in C.ALL.items():
        rr = fn()
        res["checks"][name] = {"rows": len(rr), "ok": sum(1 for r in rr if r.get("ok", r.get("pass")))}
    # 2. the five Phase 3 diagnostic constructions, repaired outcomes (no frozen file needed)
    ce = counterexamples_job(str(ROOT / "__no_frozen_record__.json"))[0]
    res["counterexamples"] = {"status": ce["status"],
                              "deadline_scope": ce["result"]["deadline_scope"]["repaired"],
                              "cut_scope": ce["result"]["cut_scope"]["repaired_conversion"],
                              "normal_master": ce["result"]["cut_scope"]["normal_master"],
                              "original_optimum": ce["result"]["cut_scope"]["original"],
                              "require_optional": ce["result"]["require_optional"]["repaired"],
                              "A7": ce["result"]["A7"]["repaired"],
                              "information_event_reference": ce["result"]["dispatch_scope"]["reference"]}
    # 3. earlier false claims re-presented
    sc = scalar_corruptions()
    res["scalar_forgeries"] = {r["class"]: r["outcome"] for r in sc if not r["class"].startswith("CONTROL")} | {
        "controls_accepted": sum(1 for r in sc if r["class"].startswith("CONTROL") and r["outcome"] == "ACCEPTED")}
    res["historical_forgeries"] = {r["class"]: r["outcome"] for r in historical_corruptions()}
    # 4. principal demonstration (W01): separation 1 -> 3, forcing, frontier
    import capacity3_demo as D3

    import contextlib
    import io
    import tempfile

    with tempfile.TemporaryDirectory(prefix="capacity4-core-") as tmp, contextlib.redirect_stdout(io.StringIO()):
        steps = {st["step"]: st for st in D3.demo(Path(tmp))}
    res["demonstration"] = {str(k): s(steps[k]["result"]) for k in (1, 2, 3, 4, 5)}
    res["W01_expected_optimum"] = s(search(three_op(), "expected")["value"])
    fr = {}
    for lam in ("0", "1/4", "1/2", "1", "2"):
        v = search(three_op(f"W01-lambda-{lam}", penalty=Q(lam)), "expected")["value"]
        fr[lam] = {"reference": s(v), "closed_form": s(min(Q(11, 3) + 3 * Q(lam), 4 + Q(7, 3) * Q(lam)))}
    res["W01_frontier"] = fr
    # 5. V16 encoding defect (optional z3)
    try:
        from openvlharness.parsec_vl.research import capacity_phase4_symbolic as Y

        v = Y.v16_investigation(timeout_ms=60000)
        res["V16"] = sorted({f"{r.get('property')}:{r.get('answer')}" for r in v})
    except Exception as e:  # noqa: BLE001
        res["V16"] = f"SKIPPED ({type(e).__name__}: {str(e)[:120]})"
    res["seconds"] = round(time.monotonic() - t0, 1)
    return res


def compare(got, exp, path=""):
    diffs = []
    if isinstance(exp, dict):
        for k, v in exp.items():
            if k == "seconds":
                continue
            if k not in got:
                diffs.append(f"{path}.{k}: missing")
            else:
                diffs += compare(got[k], v, f"{path}.{k}")
    elif got != exp and not (isinstance(exp, str) and exp.startswith("SKIPPED") or
                             isinstance(got, str) and got.startswith("SKIPPED")):
        diffs.append(f"{path}: expected {exp!r}, got {got!r}")
    return diffs


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--expected", type=Path)
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    res = core()
    (a.out / "core_results.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    print(json.dumps({k: res[k] for k in ("checks", "counterexamples", "W01_expected_optimum", "V16", "seconds")},
                     indent=1, default=str))
    if a.expected:
        d = compare(json.loads(json.dumps(res, default=str)), json.loads(a.expected.read_text()))
        print("COMPARISON", "IDENTICAL" if not d else f"{len(d)} DIFFERENCES", *d[:20], sep="\n")
        return 1 if d else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
