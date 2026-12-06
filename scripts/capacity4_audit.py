"""Additional Phase 4 independent reproducibility audit (Section 107).

Usage: python scripts/capacity4_audit.py --out RUN

Each group derives its verdict by RE-EXECUTING code or recomputing from raw rows; stored
"status" fields are never taken as evidence on their own.  Every previously discovered false
mathematical claim is re-presented to the current (Phase 4) code and must be rejected.

  A  Source and model identity: source hashes, preregistration hash, populations equal the r2 freeze
  B  Mathematical counterexamples (live): forged DEADLINE, EARLIEST->cut conversion, require-optional,
     A7 zero duration, forged param-063 13/3, forged historical exact interval, wrong known optimum,
     V16 frozen encoding (SAT) vs repaired (UNSAT)
  C  Certificate semantics (live): deadline controls, 45-row conversion matrix, witness certificates
     re-issued and checked from JSON, master optima re-verified exhaustively, corruption suite rows,
     legacy-certificate classification recomputed
  D  Original reference scope (live): reference contract controls, semantic capability controls
  E  Numerical evidence: no bound above an exact optimum, strict-below SMT queries, budget and rational
     regressions (live), confirmatory arms identical to r2 (recomputed field by field)
  F  Historical and external reconciliation: no violations, previously limited records now evaluated,
     PSPLIB rows complete and below known values
  G  Reproduction: frozen-number file regenerates, launcher refuses the r2 directory, delivery manifests
     (when present) match file hashes
  H  Publication claims: claim manifest fields, categories, evidence paths, freeze-bound numbers,
     prohibitions, human-review status
The Phase 3 audit groups are also re-run on this directory (audits/audit_phase3_groups.json).
"""

import argparse
import json
import subprocess
import sys
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
R2 = ROOT / "outputs/parsec_vl/icaps2027-capacity/additional-phase3-20261205-r2"

CATEGORIES = {"PROVED_WITHIN_DECLARED_SCOPE", "INDEPENDENTLY_VALIDATED_INSTANCE_RESULT", "EXACT_RELAXATION_RESULT",
              "CERTIFIED_ORIGINAL_LOWER_BOUND", "REPLAYED_ORIGINAL_FEASIBLE_POLICY", "ARCHIVAL_PROVENANCE",
              "EMPIRICAL_OBSERVATION", "NEGATIVE_RESULT", "UNSUPPORTED", "OPEN", "HUMAN_REVIEW_PENDING"}
CLAIM_FIELDS = ("id", "wording", "category", "source", "model_scope", "objective_scope", "assumptions",
                "proof_location", "independent_verification", "raw_evidence", "denominator",
                "known_counterexamples", "limitation", "closest_prior_art", "human_review", "permitted_use")


def rows(out, name):
    p = Path(out) / name / "results.json"
    return json.loads(p.read_text())["rows"] if p.exists() else None


def q(x):
    if x is None or x == "inf":
        return x
    try:
        return Q(str(x))
    except (ValueError, ZeroDivisionError):
        return x


def chk(name, ok, detail=""):
    return {"check": name, "pass": bool(ok), "detail": str(detail)[:600]}


def group(name, checks):
    bad = [c for c in checks if not c["pass"]]
    return {"group": name, "status": "PASS" if checks and not bad else "FAIL", "checks": checks, "failures": len(bad)}


def guarded(name, fn):
    try:
        return fn()
    except Exception as e:  # noqa: BLE001
        return [chk(f"{name} executed", False, f"{type(e).__name__}: {e}")]


def rej(fn):
    try:
        fn()
        return "ACCEPTED"
    except (ValueError, AssertionError, KeyError) as e:
        return f"REJECTED:{e}"


# ------------------------------------------------------------------------------------------------ A
def group_a(out):
    from openvlharness.parsec_vl.research import capacity_phase4_study as S4
    from openvlharness.parsec_vl.research.capacity_phase2_study import jsonable
    from openvlharness.parsec_vl.research.capacity_phase3_cases import freeze, populations

    c = []
    sid = json.loads((out / "source-identity.json").read_text())
    now = S4.source_identity()
    c.append(chk("Phase 4 source identity unchanged since the freeze", now == sid,
                 f"{len(sid)} files" if now == sid else
                 [k for k in set(sid) | set(now) if sid.get(k) != now.get(k)][:8]))
    pre = out / "preregistration.json"
    digest = sha256(pre.read_bytes()).hexdigest()
    c.append(chk("preregistration hash matches", digest == (out / "preregistration.sha256").read_text().split()[0],
                 digest))
    p4 = json.loads(pre.read_text())
    p3 = json.loads((R2 / "preregistration.json").read_text())
    c.append(chk("populations identical to the Phase 3 r2 freeze", p4["populations"] == p3["populations"]))
    regen = json.loads(json.dumps(jsonable(freeze(populations()))))
    c.append(chk("populations regenerate from source to the frozen hashes", regen == p4["populations"]))
    r2_pre = sha256((R2 / "preregistration.json").read_bytes()).hexdigest()
    c.append(chk("Phase 3 r2 preregistration untouched", r2_pre == (R2 / "preregistration.sha256").read_text().split()[0],
                 r2_pre))
    return c


# ------------------------------------------------------------------------------------------------ B
def group_b(out):
    from dataclasses import replace
    from math import inf

    from openvlharness.parsec_vl.research import capacity_phase4_checks as C
    from openvlharness.parsec_vl.research import capacity_phase4_symbolic as Y
    from openvlharness.parsec_vl.research.capacity_conditioned import certificate
    from openvlharness.parsec_vl.research.capacity_conditioned_check import verify
    from openvlharness.parsec_vl.research.capacity_joint_master import from_certificate, normalized_implications, solve
    from openvlharness.parsec_vl.research.capacity_joint_reference import search
    from openvlharness.parsec_vl.research.capacity_phase3_cases import op, problem, three_op, world
    from openvlharness.parsec_vl.research.capacity_phase3_corruptions import historical_corruptions, scalar_corruptions

    c = []
    p, _, forged = C.forged_w03()
    got = rej(lambda: verify(p, forged))
    c.append(chk("C-13: forged DEADLINE certificate for an optional identity rejected (live)",
                 got.startswith("REJECTED:DEADLINE_REQUIRES_MANDATORY_MEMBERSHIP"), got))
    p4 = replace(p, model=replace(p.model, penalty=Q(4)))
    ce = certificate(p4, (inf, inf), "EARLIEST", (1, 1), level="A")
    got = rej(lambda: from_certificate(p4, ce))
    c.append(chk("C-14: EARLIEST certificate cannot be converted into a master cut (live)",
                 got.startswith("REJECTED:CONVERSION_UNSUPPORTED_TARGET"), got))
    m = solve(p4, (Q(3), Q(2)), [], normalized_implications(p4))["value"]
    o = search(p4, "expected")["value"]
    c.append(chk("C-14: master with valid cuts is <= the exact original optimum (11/2)", q(m) <= q(o) == Q(11, 2),
                 f"master {m}, original {o}; frozen invalid cut gave 13/2 > 11/2"))
    qq = problem("require-optional", [op("H", 0), op("X", 1)], [world(1, {0}, (2, 1), ("x", "x"))], {0}, (2,),
                 [(1,), (1,)])
    r = search(qq, "min_charge", deadlines=(Q(2),), require=((0, 1),))
    c.append(chk("C-15: required optional pair is OPTIMAL value 1 (frozen reference said INFEASIBLE_PROVEN)",
                 r["status"] == "OPTIMAL" and q(r.get("value")) == 1, [r["status"], str(r.get("value")),
                                                                        r.get("actions")]))
    t = three_op()
    z = replace(t, model=replace(t.model, worlds=(replace(t.model.worlds[0], durations=(Q(0), Q(2), Q(1))),
                                                  t.model.worlds[1])))
    got = rej(z.validate)
    c.append(chk("A7: zero-duration model rejected before any rule fires", got.startswith("REJECTED"), got))
    sc = scalar_corruptions()
    f63 = [x for x in sc if x["class"] == "PREVIOUS_FALSE_SCALAR_ROOT_param063"]
    c.append(chk("Theorem P: forged param-063 scalar root 13/3 rejected (live)",
                 f63 and all(x["outcome"] == "REJECTED" for x in f63), f63[0]["detail"] if f63 else "missing"))
    c.append(chk("scalar corruption controls accepted and corruptions rejected (live)",
                 all(x["detected"] for x in sc), f"{sum(x['detected'] for x in sc)}/{len(sc)}"))
    hc = historical_corruptions()
    c.append(chk("forged historical exact interval and wrong known optimum rejected; control accepted (live)",
                 all(x["detected"] for x in hc), [(x["class"], x["outcome"]) for x in hc]))
    v = Y.v16_investigation(timeout_ms=60000)
    by = Counter((x.get("property"), x.get("answer")) for x in v)
    frozen_sat = by[("V16_FROZEN_ENCODING", "SAT")]
    repaired_sat = by[("V16_REPAIRED_ENCODING", "SAT")]
    c.append(chk("C-18: frozen V16 encoding admits a violating original policy (SAT on >= 1 structure)",
                 frozen_sat >= 1, dict(by)))
    c.append(chk("C-18: repaired V16 encoding has no counterexample on the investigation structures",
                 repaired_sat == 0, dict(by)))
    return c


# ------------------------------------------------------------------------------------------------ C
def group_c(out):
    from openvlharness.parsec_vl.research import capacity_joint_master as jm
    from openvlharness.parsec_vl.research import capacity_phase4_checks as C
    from openvlharness.parsec_vl.research.capacity_bounds import lower_bounds
    from openvlharness.parsec_vl.research.capacity_conditioned import implications
    from openvlharness.parsec_vl.research.capacity_conditioned_check import dump, verify
    from openvlharness.parsec_vl.research.capacity_expected import floors_of, hierarchy
    from openvlharness.parsec_vl.research.capacity_phase3_cases import witnesses
    from openvlharness.parsec_vl.research.capacity_phase3_corruptions import verify_master_claim
    from openvlharness.parsec_vl.research.capacity_windows import prepare

    c = []
    for name in ("deadline_controls", "conversion_matrix", "master_regression"):
        rr = C.ALL[name]()
        bad = [x["id"] for x in rr if not x.get("ok", x.get("pass"))]
        c.append(chk(f"{name}: every row as expected (live)", not bad, f"{len(rr) - len(bad)}/{len(rr)} {bad[:5]}"))
    ok_cert = ok_master = n_cert = n_master = 0
    for w in witnesses():
        p = w["problem"]
        if p.model.public_releases:
            continue
        prep = prepare(p)
        ph = lower_bounds(p, mode="expected", cp_seconds=0)
        h = hierarchy(p, {"objective": "expected"}, prep=prep, phase1=ph)
        fl = floors_of(prep, ph.get("floors"))
        conf = jm.phase2_conflicts(h, len(p.model.worlds)) + jm.x5_conflicts(h)
        loop = jm.cut_loop(p, fl, conf, jm.normalized_implications(p),
                           oracle=lambda pr, so, fl=fl: jm.engine_cuts(pr, so, level="E", floors=fl))
        if loop["point"] is None:
            continue
        D = tuple(x for x, _ in loop["point"])
        got = implications(p, D, level="E", certify=True)
        for it in got["implications"] + ([got["conflict"]] if got["conflict"] else []):
            n_cert += 1
            try:
                verify(p, json.loads(json.dumps(dump(it["certificate"]))))
                ok_cert += 1
            except ValueError:
                pass
        n_master += 1
        try:
            verify_master_claim(p, fl, loop["conflicts"], loop["implications"],
                                {"value": loop["value"], "point": loop["point"], "z": loop["z"]})
            ok_master += 1
        except ValueError:
            pass
    c.append(chk("witness certificates re-issued under Phase 4 rules verify from JSON", ok_cert == n_cert > 0,
                 f"{ok_cert}/{n_cert}"))
    c.append(chk("witness level-E master optima re-verified exhaustively", ok_master == n_master > 0,
                 f"{ok_master}/{n_master}"))
    rc = rows(out, "corruption")
    if rc is not None:
        ctl = [r for r in rc if r["class"].startswith("CONTROL")]
        bad = [r for r in rc if not r["class"].startswith("CONTROL")]
        c.append(chk("corruption suite: every corruption rejected and every control accepted",
                     all(r["outcome"] == r["expected"] for r in rc),
                     f"{sum(r['outcome'] == 'REJECTED' for r in bad)}/{len(bad)} corruptions rejected, "
                     f"{sum(r['outcome'] == 'ACCEPTED' for r in ctl)}/{len(ctl)} controls accepted"))
    import capacity4_legacy_normalize as LN

    with __import__("contextlib").redirect_stdout(__import__("io").StringIO()):
        LN.main(["--out", str(out)])
    nl = json.loads((out / "legacy_certificates" / "normalized.json").read_text())
    c.append(chk("C-22: legacy W01 file rejected as stored, normalized content verifies and equals the Phase 4 "
                 "re-issue (live)", nl["as_stored"].startswith("REJECTED") and
                 nl["normalized"] == "CONDITIONED_ACQUISITION_NECESSITY_VERIFIED" and
                 all(nl["normalized_equals_fresh_wire_form"].values()), nl["classification"]))
    lc = rows(out, "legacy_certificates")
    if lc is not None:
        cls = Counter(r.get("classification") for r in lc)
        c.append(chk("legacy Phase 3 certificates: each classified, none silently relabelled as Phase 4 evidence",
                     all(r.get("classification") for r in lc), dict(cls)))
    return c


# ------------------------------------------------------------------------------------------------ D
def group_d(out):
    from openvlharness.parsec_vl.research import capacity_phase4_checks as C

    c = []
    for name in ("reference_controls", "semantic_controls"):
        rr = C.ALL[name]()
        bad = [x["id"] for x in rr if not x.get("ok", x.get("pass"))]
        c.append(chk(f"{name}: every contract row as expected (live)", not bad,
                     f"{len(rr) - len(bad)}/{len(rr)} {bad[:5]}"))
    from openvlharness.parsec_vl.research.capacity_semantics import CAPABILITIES

    ie = CAPABILITIES.get("INFORMATION_EVENT dispatch", {})
    exact_info = [i for i, d in ie.items() if d == "EXACT" and i != "original_replay"]  # replay = the semantics
    c.append(chk("INFORMATION_EVENT: no deduction/optimization interface declares EXACT; references REJECT",
                 ie and not exact_info and
                 ie.get("exact_reference") == "REJECTED", ie))
    from dataclasses import replace

    from openvlharness.parsec_vl.research.capacity_joint_reference import search
    from openvlharness.parsec_vl.research.capacity_phase3_cases import three_op

    st = search(replace(three_op(), dispatch="INFORMATION_EVENT"), "robust")["status"]
    c.append(chk("INFORMATION_EVENT: exact reference returns UNSUPPORTED (live)", st == "UNSUPPORTED", st))
    return c


# ------------------------------------------------------------------------------------------------ E
def group_e(out):
    from openvlharness.parsec_vl.research.capacity_phase3_study import CONFIRMATORY
    from openvlharness.parsec_vl.research import capacity_phase4_checks as C

    c = []
    arms = ("X6", "X7", "X9", "X10", "X11", "B4", "expected_optimum", "robust_optimum")
    diff, n, viol, err = [], 0, [], []
    for s in CONFIRMATORY:
        old = {r["id"]: r for r in rows(R2, s)}
        for r in rows(out, s):
            n += 1
            if r.get("status") == "ERROR":
                err.append(r["id"])
            if r.get("violations"):
                viol.append(r["id"])
            o = old.get(r["id"], {})
            if r.get("status") != o.get("status"):
                diff.append((r["id"], "status"))
                continue
            for k in arms:
                if q(r.get(k)) != q(o.get(k)):
                    diff.append((r["id"], k))
            ex = q(r.get("expected_optimum"))
            for k in ("X6", "X7", "X9", "X10", "X11"):
                if isinstance(ex, Q) and isinstance(q(r.get(k)), Q) and q(r[k]) > ex:
                    viol.append(f"{r['id']}:{k}")
    c.append(chk("confirmatory: no bound above an exact original optimum (recomputed)", not viol, viol[:6]))
    c.append(chk("confirmatory: no stage errors", not err, err[:6]))
    c.append(chk("confirmatory: every arm value identical to Phase 3 r2 (recomputed field by field)",
                 not diff, f"{n} records, {len(diff)} differing fields {diff[:6]}"))
    ss = rows(out, "smt_strict")
    if ss is not None:
        ans = Counter()
        for r in ss:
            ans[r.get("expected")] += 1
            ans[r.get("robust")] += 1
        c.append(chk("strict-below SMT: every one of the 2 x 318 queries UNSAT (no original policy strictly below "
                     "the claimed optimum)", len(ss) == 318 and ans == Counter({"UNSAT": 2 * len(ss)}), dict(ans)))
    for name in ("budget_regression", "numeric_regression"):
        rr = C.ALL[name]()
        bad = [x["id"] for x in rr if not x.get("ok", x.get("pass"))]
        c.append(chk(f"{name} (C-11/C-12): every row as expected (live)", not bad,
                     f"{len(rr) - len(bad)}/{len(rr)} {bad[:5]}"))
    return c


# ------------------------------------------------------------------------------------------------ F
def group_f(out):
    c = []
    hh = rows(out, "historical")
    old = {r["id"]: r for r in rows(R2, "historical")}
    viol = []
    for r in hh:
        lo, up, kn = q(r.get("X11")), q(r.get("upper")), q(r.get("known"))
        for ref in (up, kn):
            if isinstance(lo, Q) and isinstance(ref, Q) and lo > ref:
                viol.append(r["id"])
    c.append(chk("historical: no Phase 4 lower bound above a verified upper bound or known optimum (recomputed)",
                 not viol, viol[:6]))
    lim2 = [i for i, r in old.items() if str(r.get("status", "")).startswith("LIMIT")]
    now = {r["id"]: r.get("status") for r in hh}
    c.append(chk("historical: the six previously budget-limited records are now evaluated",
                 len(lim2) == 6 and all(now.get(i) == "EVALUATED" for i in lim2), {i: now.get(i) for i in lim2}))
    c.append(chk("historical: 57 open-interval records attempted, 0 errors", len(hh) == 57 and not any(
        r.get("status") == "ERROR" for r in hh), f"{len(hh)} rows"))
    ps = rows(out, "psplib")
    err = [r.get("key") for r in ps if r.get("status") == "ERROR"]
    pv = []
    for r in ps:
        for k in ("lower_B", "lower_E", "phase3_lower", "root_W3"):
            lo = q(r.get(k))
            for ref in ("retained_upper", "deterministic_optimum"):
                u = q(r.get(ref))
                if isinstance(lo, Q) and isinstance(u, Q) and lo > u:
                    pv.append((r.get("key"), k, ref))
    c.append(chk("PSPLIB: 96 overlays, 0 errors (C-12 repaired)", len(ps) == 96 and not err, f"{len(ps)} rows {err}"))
    c.append(chk("PSPLIB: no bound above a retained upper bound or deterministic optimum (recomputed)", not pv,
                 f"{len(ps)} rows checked; violations {pv[:6]}"))
    imp = [r.get("id") for r in ps if isinstance(q(r.get("lower_E")), Q) and isinstance(q(r.get("phase2_lower")), Q)
           and q(r["lower_E"]) > q(r["phase2_lower"])]
    c.append(chk("PSPLIB: improvements over the strongest Phase 2 bound recomputed (reported, expected 0)",
                 not imp, f"{len(imp)}/96 {imp[:5]}"))
    return c


# ------------------------------------------------------------------------------------------------ G
def group_g(out):
    c = []
    fr = out / "FINAL_NUMBERS_FREEZE.json"
    if fr.exists():
        stored = json.loads(fr.read_text())
        import capacity4_analysis as A

        regen = json.loads(json.dumps(A.aggregate(out), default=str))
        c.append(chk("aggregate numbers regenerate from raw rows", regen == stored.get("aggregate"),
                     "identical" if regen == stored.get("aggregate") else "DIVERGENT"))
    else:
        c.append(chk("FINAL_NUMBERS_FREEZE.json present", False))
    sh = ROOT / "scripts/run_icaps_capacity_phase4.sh"
    p = subprocess.run(["bash", str(sh), "smoke", "--out", str(R2)], capture_output=True, text=True, timeout=60)
    c.append(chk("launcher refuses to write into the frozen Phase 3 r2 directory", p.returncode == 2 and
                 "refusing" in p.stdout, p.stdout.strip()[-200:]))
    man = out / "delivery" / "SHA256SUMS"
    if man.exists():
        bad = []
        for line in man.read_text().splitlines():
            h, name = line.split(None, 1)
            f = out / "delivery" / name.strip()
            if not f.exists() or sha256(f.read_bytes()).hexdigest() != h:
                bad.append(name)
        c.append(chk("delivery archives match SHA256SUMS", not bad, bad[:5]))
        ver = out / "delivery" / "extraction_verification.json"
        if ver.exists():
            v = json.loads(ver.read_text())
            c.append(chk("every archive verified after clean extraction", v.get("status") == "PASS",
                         {k: x.get("status") for k, x in v.get("archives", {}).items()}))
    return c


# ------------------------------------------------------------------------------------------------ H
def group_h(out):
    c = []
    cp = out / "FINAL_CLAIMS.json"
    if not cp.exists():
        return [chk("FINAL_CLAIMS.json present", False)]
    claims = json.loads(cp.read_text())["claims"]
    miss = [(x.get("id"), [f for f in CLAIM_FIELDS if f not in x]) for x in claims if any(f not in x for f in CLAIM_FIELDS)]
    c.append(chk("every claim carries all Section 131 fields", not miss, miss[:5]))
    badcat = [(x["id"], x["category"]) for x in claims if x.get("category") not in CATEGORIES]
    c.append(chk("every claim uses a permitted category", not badcat, badcat[:5]))
    gone = []
    for x in claims:
        for e in x.get("raw_evidence") or []:
            path = (out / e) if not e.startswith(("docs/", "openvlharness/", "scripts/", "outputs/")) else (ROOT / e)
            if not path.exists():
                gone.append((x["id"], e))
    c.append(chk("every claim's raw evidence path exists", not gone, gone[:6]))
    fr = out / "FINAL_NUMBERS_FREEZE.json"
    N = json.loads(fr.read_text()) if fr.exists() else {}

    def walk(d, path):
        for k in path.split("."):
            d = d[int(k)] if isinstance(d, list) else d[k]
        return d

    mism = []
    for x in claims:
        for path, val in (x.get("numbers") or {}).items():
            try:
                got = walk(N, path)
            except (KeyError, IndexError, TypeError, ValueError):
                got = "<missing>"
            if str(got) != str(val):
                mism.append((x["id"], path, val, got))
    c.append(chk("every claim-bound number equals the frozen value", not mism, mism[:6]))
    proof = [x for x in claims if x["category"] == "PROVED_WITHIN_DECLARED_SCOPE"]
    c.append(chk("every proved claim records HUMAN_REVIEW_PENDING (no human review claimed)",
                 all(x.get("human_review") == "HUMAN_REVIEW_PENDING" for x in proof), f"{len(proof)} proved claims"))
    pr = json.loads((out / "prohibitions.json").read_text())
    pro = pr["prohibitions"] if isinstance(pr, dict) else pr
    pro = [p_ if isinstance(p_, str) else p_.get("statement", "") for p_ in pro]
    positive = [x for x in claims if x["category"] not in ("NEGATIVE_RESULT", "UNSUPPORTED", "OPEN")]
    texts = " ".join(x["wording"].lower() for x in positive)
    hits = [p_ for p_ in pro if p_.split(" (")[0].lower().rstrip(".") in texts]
    c.append(chk("no positive claim repeats a prohibited statement", not hits,
                 f"{len(pro)} prohibitions, {len(positive)} positive claims; hits {hits[:5]}"))
    hs = (ROOT / "docs/icaps2027/capacity_phase4/HUMAN_REVIEW_STATUS.md").read_text()
    c.append(chk("human review status remains pending; no author approval recorded",
                 "REVIEWED |" not in hs and "NOT GIVEN" in hs))
    return c


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    out = Path(a.out)
    import capacity3_audit

    p3 = capacity3_audit.audit(out)  # writes audits/audit.json + VERIFICATION.md; renamed below
    (out / "audits" / "audit.json").rename(out / "audits" / "audit_phase3_groups.json")
    groups = []
    for key, title, fn in (("A", "source_and_model_identity", group_a), ("B", "mathematical_counterexamples", group_b),
                           ("C", "certificate_semantics", group_c), ("D", "original_reference_scope", group_d),
                           ("E", "numerical_evidence", group_e), ("F", "historical_and_external", group_f),
                           ("G", "reproduction", group_g), ("H", "publication_claims", group_h)):
        groups.append(group(f"{key}_{title}", guarded(title, lambda fn=fn: fn(out))))
        print(groups[-1]["group"], groups[-1]["status"], flush=True)
    status = "PASS" if all(g["status"] == "PASS" for g in groups) and p3["status"] == "PASS" else "FAIL"
    res = {"schema": "capacity-phase4-audit-v1", "status": status, "groups": groups,
           "phase3_groups_rerun": {g["group"]: g["status"] for g in p3["groups"]}}
    (out / "audits" / "audit.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    lines = ["# Additional Phase 4 verification", "",
             f"Overall: **{status}** (Phase 4 groups A-H re-execute every check; Phase 3 groups re-run: "
             f"{p3['status']})", ""]
    for g in groups:
        lines.append(f"## {g['group']} - {g['status']}")
        lines += [f"- [{'x' if x['pass'] else ' '}] {x['check']} ({x['detail']})" for x in g["checks"]]
        lines.append("")
    lines += ["## Phase 3 audit groups re-run on this directory", ""]
    for g in p3["groups"]:
        lines.append(f"### {g['group']} - {g['status']}")
        lines += [f"- [{'x' if x['pass'] else ' '}] {x['check']} ({x['detail']})" for x in g["checks"]]
        lines.append("")
    lines += ["Automated audit only. It is not human mathematical review (status: HUMAN_REVIEW_PENDING).", ""]
    (out / "VERIFICATION.md").write_text("\n".join(lines))
    print("audit", status)
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
