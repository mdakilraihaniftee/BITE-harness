"""Phase 4 final controlled reproduction campaign.

The Phase 3 populations and per-case jobs are reused unchanged (identical
population digests are enforced against the retained Phase 3 r2
preregistration); the source identity is the corrected Phase 4 freeze
(PHASE4_SOURCES).  Phase 4 changes to the method are ONLY the cooperative
budgets of C-11 (METHOD_OVERRIDES), applied in place to the Phase 3 METHOD
dict inside every worker before a job runs, and recorded in the
preregistration.

Stages:
  checks, counterexamples, symbolic4, v16_rerun, smt_strict, legacy_certificates   (new)
  + every Phase 3 stage (capacity_phase3_study.STAGES), with a process-level
    per-task budget as defense in depth (``TASK_SECONDS``).
"""

import json
from hashlib import sha256
from pathlib import Path

from . import capacity_phase3_study as S3
from .capacity_phase2_study import environment, jsonable
from .capacity_phase3_cases import PROTOCOL, digest, freeze as freeze_ids, populations
from .capacity_phase3_method import METHOD
from .capacity_runner import stage
from .progressive_study import read, write

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
RUNS = ROOT / "outputs/parsec_vl/icaps2027-capacity"
R2 = RUNS / "additional-phase3-20261205-r2"

PHASE4_SOURCES = S3.PHASE3_SOURCES + (
    "capacity_budget.py", "capacity_numeric.py", "capacity_semantics.py", "capacity_phase4_checks.py",
    "capacity_phase4_symbolic.py", "capacity_phase4_study.py", "capacity_runner.py", "capacity_symbolic.py",
)
METHOD_OVERRIDES = {"schema": "capacity-phase4-method-v1", "group_total_seconds": 120, "cut_hard_seconds": 900}
TASK_SECONDS = {"historical": 3000, "scaling": 3000}
DEFAULT_TASK_SECONDS = 2400
NEW_STAGES = ("checks", "counterexamples", "symbolic4", "v16_rerun", "smt_strict", "legacy_certificates")
STAGES = NEW_STAGES + S3.STAGES


def source_identity():
    return {n: sha256((HERE / n).read_bytes()).hexdigest() for n in PHASE4_SOURCES if (HERE / n).exists()}


def method():
    return dict(METHOD) | METHOD_OVERRIDES


def freeze(out):
    out = Path(out)
    path = out / "preregistration.json"
    pops = populations()
    ids = jsonable(freeze_ids(pops))
    p3 = read(R2 / "preregistration.json")
    if json.loads(json.dumps(ids)) != p3["populations"]:
        raise ValueError("Phase 4 populations differ from the retained Phase 3 r2 preregistration")
    if path.exists():
        stored = read(path)
        if stored["source_identity"] != source_identity():
            raise ValueError("Phase 4 source differs from the frozen preregistration; use a new run directory")
        return pops
    for name, rows in pops.items():
        write(out / "populations" / f"{name}.json", jsonable(rows))
    pre = {
        "schema": "capacity-phase4-preregistration-v1",
        "purpose": "verification of the corrected final research version, not discovery of new favorable results",
        "protocol": PROTOCOL,
        "method": method(),
        "method_changes_vs_phase3": METHOD_OVERRIDES,
        "populations": ids,
        "populations_identical_to_phase3_r2": True,
        "phase3_r2_preregistration_sha256": (R2 / "preregistration.sha256").read_text().strip(),
        "source_identity": source_identity(),
        "material_criterion": PROTOCOL["material_rule"],
        "primary_metric": "X11 = max(X6, X9, X10) vs X6 against the exact original expected optimum (unchanged)",
        "task_seconds": TASK_SECONDS | {"default": DEFAULT_TASK_SECONDS},
        "baselines_to_preserve": {"LE>X10": "20/165", "X10>LE": "30/165", "LE>B4": "28/165", "B4>LE": "14/165"},
        "new_stages": list(NEW_STAGES),
    }
    write(path, pre)
    (out / "preregistration.sha256").write_text(sha256(path.read_bytes()).hexdigest() + "\n")
    write(out / "source-identity.json", source_identity())
    return pops


# ------------------------------------------------------------- new jobs
def checks_job(task):
    from . import capacity_phase4_checks as C

    name = task
    rows = C.ALL[name]()
    return [{"key": name, "id": name, "status": "PASS" if all(r["ok"] for r in rows) else "FAIL",
             "rows": rows, "n": len(rows), "failures": sum(1 for r in rows if not r["ok"])}]


def counterexamples_job(task):
    """Repaired outcomes of the five independent Phase 3 diagnostic constructions."""
    from dataclasses import replace
    from fractions import Fraction as Q
    from math import inf

    from . import capacity_phase4_checks as C
    from .capacity_conditioned import certificate
    from .capacity_conditioned_check import verify
    from .capacity_joint_master import from_certificate, normalized_implications, solve
    from .capacity_joint_reference import search
    from .capacity_phase3_cases import op, problem, three_op, world

    frozen_path = Path(task)
    frozen = read(frozen_path) if frozen_path.exists() else {}
    out = {}
    p, D, forged = C.forged_w03()
    out["deadline_scope"] = {"frozen": frozen.get("deadline_scope", {}).get("forged"),
                             "repaired": C._reject(lambda: verify(p, forged)),
                             "expected": "REJECTED:DEADLINE_REQUIRES_MANDATORY_MEMBERSHIP"}
    p4 = replace(p, model=replace(p.model, penalty=Q(4)))
    c = certificate(p4, (inf, inf), "EARLIEST", (1, 1), level="A")
    imps = normalized_implications(p4)
    out["cut_scope"] = {"frozen_master": frozen.get("cut_scope", {}).get("forged_master", {}).get("value"),
                        "repaired_conversion": C._reject(lambda: from_certificate(p4, c)),
                        "normal_master": str(solve(p4, (Q(3), Q(2)), [], imps)["value"]),
                        "original": str(search(p4, "expected")["value"]),
                        "expected": "REJECTED:CONVERSION_UNSUPPORTED_TARGET:EARLIEST"}
    q = problem("require-optional", [op("H", 0), op("X", 1)], [world(1, {0}, (2, 1), ("x", "x"))], {0}, (2,),
                [(1,), (1,)])
    r = search(q, "min_charge", deadlines=(Q(2),), require=((0, 1),))
    out["require_optional"] = {"frozen": frozen.get("require_optional", {}).get("default", {}).get("status"),
                               "repaired": [r["status"], str(r.get("value")), r.get("actions")],
                               "expected": ["OPTIMAL", "1", "ALL_LEGAL"]}
    t = three_op()
    z = replace(t, model=replace(t.model, worlds=(replace(t.model.worlds[0], durations=(Q(0), Q(2), Q(1))),
                                                  t.model.worlds[1])))
    out["A7"] = {"frozen": frozen.get("A7"), "repaired": C._reject(z.validate), "expected": "REJECTED (validate)"}
    info = replace(t, dispatch="INFORMATION_EVENT")
    ci = certificate(info, (Q(3), Q(4)), "PRESENT", (1, 2), level="D")
    out["dispatch_scope"] = {"frozen": frozen.get("dispatch_scope"), "repaired": verify(info, ci),
                             "reference": search(info, "robust")["status"],
                             "decision": "Outcome B: necessary deductions valid (INFORMATION_EVENT policies are "
                                         "TIMED policies); exact reference and flexible reference reject"}
    ok = (out["deadline_scope"]["repaired"] == out["deadline_scope"]["expected"]
          and out["cut_scope"]["repaired_conversion"] == out["cut_scope"]["expected"]
          and out["cut_scope"]["normal_master"] == out["cut_scope"]["original"] == "11/2"
          and out["require_optional"]["repaired"] == out["require_optional"]["expected"]
          and out["A7"]["repaired"].startswith("REJECTED")
          and out["dispatch_scope"]["reference"] == "UNSUPPORTED")
    return [{"key": "all", "id": "counterexamples", "status": "PASS" if ok else "FAIL", "result": out}]


def symbolic4_job(task):
    from . import capacity_phase4_symbolic as Y

    fn = {"equality_control": Y.equality_control, "defect_checks": Y.defect_checks,
          "v16_investigation": Y.v16_investigation}[task]
    rows = fn()
    return [{"key": task, "id": task, "rows": rows}]


def v16_rerun_job(task):
    row, _ = task
    from .capacity_bounds import read_problem
    from .capacity_phase4_symbolic import v16_rerun

    return v16_rerun([read_problem(row["problem"])])


def smt_strict_job(task):
    from fractions import Fraction as Q
    from math import inf

    from .capacity_bounds import read_problem
    from .capacity_joint_reference import smt, smt_expected_below, smt_robust_below

    row, retained = task
    p = read_problem(row["problem"])
    out = {"id": row["id"], "model_sha256": sha256(json.dumps(row["problem"], sort_keys=True).encode()).hexdigest()}
    for mode, fn in (("expected", smt_expected_below), ("robust", smt_robust_below)):
        b = Q(retained[mode + "_optimum"])
        out[mode + "_bound"] = str(b)
        out[mode] = smt(p, (inf,) * len(p.model.worlds), [fn(p, b)], timeout_ms=8000)
    return [out]


def legacy_certificates_job(task):
    from .capacity_conditioned_check import verify
    from .capacity_phase3_cases import witnesses

    path = Path(task)
    cert = json.loads(path.read_text())
    probs = {x["id"]: x["problem"] for x in witnesses()}
    row = {"id": path.name, "path": str(path.relative_to(ROOT))}
    if "implication" in cert and isinstance(cert["implication"], dict):  # Phase 3 exhibit wrapper
        row["wrapper"] = {k: cert[k] for k in cert if k != "implication"}
        cert = cert["implication"].get("certificate", {})
    try:
        from dataclasses import asdict

        from .gated_tail_budget_certificate import fingerprint

        match = [k for k, p in probs.items() if fingerprint(asdict(p)) == cert.get("model")]
        if not match:
            return [row | {"classification": "REJECTED_MISSING_BINDING", "reason": "model fingerprint not found"}]
        row["model"] = match[0]
        if cert.get("schema") != "capacity-conditioned-deduction-v1":
            return [row | {"classification": "REJECTED_SCHEMA_VERSION"}]
        row["scope"] = verify(probs[match[0]], cert)
        row["classification"] = "VALID_LEGACY_CERTIFICATE"
    except ValueError as e:
        row["classification"] = "REJECTED_INVALID_MATHEMATICAL_PROOF"
        row["reason"] = str(e)
    return [row]


# ------------------------------------------------------------- tasks
def _confirmatory_items():
    items = []
    for s in S3.CONFIRMATORY:
        rr = {r["id"]: r for r in read(R2 / s / "results.json")["rows"] if r.get("status") == "EVALUATED"}
        items.extend((r, rr[r["id"]]) for r in read(R2 / "populations" / f"{s}.json") if r["id"] in rr)
    return items


def stage_tasks(name, out, pops):
    if name == "checks":
        from .capacity_phase4_checks import ALL

        return list(ALL), checks_job, list(ALL)
    if name == "counterexamples":
        return [str(Path(out) / "counterexamples/phase3_frozen_counterexamples.json")], counterexamples_job, ["all"]
    if name == "symbolic4":
        ks = ["equality_control", "defect_checks", "v16_investigation"]
        return ks, symbolic4_job, ks
    if name == "v16_rerun":
        rows = [r for r in pops["symbolic"]]
        return [(r, PROTOCOL) for r in rows], v16_rerun_job, [r["id"] for r in rows]
    if name == "smt_strict":
        items = _confirmatory_items()
        return items, smt_strict_job, [r["id"] for r, _ in items]
    if name == "legacy_certificates":
        paths = sorted(str(p) for p in (R2 / "certificates").glob("*.json"))
        return paths, legacy_certificates_job, [Path(p).stem for p in paths]
    return S3.stage_tasks(name, out, pops)


class Job4:
    """Applies the Phase 4 method overrides in the worker, then runs the job."""

    def __init__(self, fn):
        self.fn = fn

    def __call__(self, task):
        from .capacity_phase3_method import METHOD as M

        M.update(METHOD_OVERRIDES)
        return jsonable(self.fn(task))


def _limit_row(name):
    def row(key, task):
        r = {"key": key, "id": key, "reason": "C-11 defense in depth: process-level per-task budget"}
        if name == "historical":
            rec = task[0]
            r.update(id=rec["id"], population=rec.get("population"), known=rec.get("known_optimal_value"),
                     improves_lower=False, violation=False, closes_interval=False)
        return r

    return row


def run(name, out, *, workers=None, limit=None):
    out = Path(out)
    pops = freeze(out)
    tasks, fn, keys = stage_tasks(name, out, pops)
    if limit is not None:
        tasks, keys = tasks[:limit], (keys[:limit] if keys else None)
    identity = {"stage": name, "protocol": PROTOCOL, "method": method(), "sources": source_identity(),
                "populations": digest(jsonable(freeze_ids(pops))), "limit": limit, "phase": 4}
    ts = TASK_SECONDS.get(name, DEFAULT_TASK_SECONDS)
    return stage(out, name, tasks, Job4(fn), identity=identity, workers=workers or PROTOCOL["workers"], keys=keys,
                 task_seconds=ts, limit_row=_limit_row(name))


def run_all(out, *, workers=None, only=None):
    out = Path(out)
    freeze(out)
    if not (out / "environment.json").exists():
        write(out / "environment.json", environment())
    done = {}
    for name in STAGES:
        if only and name not in only:
            continue
        r = run(name, out, workers=workers)
        done[name] = {"rows": len(r["rows"]), "errors": r["errors"], "status": r["status"],
                      "process_limited": r.get("process_limited")}
        print(name, done[name], flush=True)
    return done


__all__ = ["STAGES", "run", "run_all", "freeze", "source_identity"]
