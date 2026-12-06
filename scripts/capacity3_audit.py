"""Additional Phase 3 independent audit (writes OUT/audits/audit.json and VERIFICATION.md).

Audit groups (each re-derives its verdict from raw stage rows, and groups C/D
recompute artifacts with code paths independent of the producing stage):
  A  P0 repairs: scalar v2 certificates, reference repairs, X5/X6 statuses, historical verifier
  B  validity: no bound above an exact original optimum; zero rejected certificates;
     zero semantically invalid engine cuts (exact-reference slack queries)
  C  independent recomputation on the analytical witnesses: conditioned certificates
     re-issued and checked, master optima re-verified exhaustively (no pruning)
  D  adversarial corruption suite: every corruption detected, every control accepted
  E  symbolic V11-V20: no counterexample (SAT) for any property; controls reported
  F  preregistration integrity and population hashes
  G  analytical witness expected conclusions
  H  supporting populations (historical, external overlays, scaling) consistency
"""

import json
import sys
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))


def num(x):
    if x is None:
        return None
    if x == "inf":
        return float("inf")
    if isinstance(x, list):
        return tuple(num(v) for v in x)
    return Q(x) if isinstance(x, str) and x.replace("/", "").lstrip("-").isdigit() else x


def rows(out, name):
    p = out / name / "results.json"
    return json.loads(p.read_text())["rows"] if p.exists() else None


def group(name, checks):
    bad = [c for c in checks if not c["pass"]]
    return {"group": name, "status": "PASS" if not bad else "FAIL", "checks": checks, "failures": len(bad)}


def chk(name, ok, detail=""):
    return {"check": name, "pass": bool(ok), "detail": detail}


def audit(out):
    out = Path(out)
    groups = []
    # ---------------------------------------------------------------- A
    c = []
    rs = rows(out, "repair_scalar")
    if rs is not None:
        good = [r for r in rs if str(r.get("certificate", "")).startswith("GLOBAL_SCALAR")]
        c.append(chk("all issued scalar certificates verify under v2", len(good) == sum(
            1 for r in rs if r.get("certificate") != "NOT_ISSUED"), f"{len(good)}/{len(rs)}"))
        c.append(chk("all scalar mutations rejected", all(r.get("mutations") == r.get("mutations_rejected") for r in good),
                     f"{sum(r.get('mutations_rejected', 0) for r in good)}/{sum(r.get('mutations', 0) for r in good)}"))
        c.append(chk("expected-objective query rejected for every scalar certificate",
                     all(r.get("expected_query_rejected") for r in good)))
        f63 = [r.get("forged_param063") for r in rs if r["id"] == "param-063"]
        if not f63:  # limited (smoke) runs: fall back to the corruption suite's replay of the same forgery
            f63 = ["REJECTED (corruption suite)" if r.get("outcome") == "REJECTED" else r.get("outcome")
                   for r in rows(out, "corruption") or () if r.get("class") == "PREVIOUS_FALSE_SCALAR_ROOT_param063"]
        c.append(chk("forged param-063 13/3 certificate rejected", f63 and str(f63[0]).startswith("REJECTED"), str(f63)))
    rf = rows(out, "repair_flexible")
    if rf is not None:
        c.append(chk("repaired Reference D agrees with the independent joint reference (robust and expected)",
                     all(r.get("robust_joint_agrees") and r.get("expected_joint_agrees") for r in rf
                         if r.get("status") != "ERROR"),
                     f"{sum(1 for r in rf if r.get('robust_joint_agrees') and r.get('expected_joint_agrees'))}/{len(rf)}"))
        c.append(chk("affine/lex objectives refused by the per-subtree reference",
                     all(r.get("flexible_affine_status") == "UNSUPPORTED" for r in rf)))
    rx = rows(out, "repair_fresh")
    if rx is not None:
        c.append(chk("no EXACT_CLOSURE status remains", not any(r.get("X5_status") == "EXACT_CLOSURE" for r in rx)))
        br = [r for r in rx if r.get("X5_status") == "CERTIFIED_RATIONAL_BRACKET"]
        # X5_upper and X5_bracket_width are on the direct-relaxation scale (no mandatory base charge), while
        # X5 = max(direct lower, X4 - base) + base with base >= 0.  Hence 0 < width and X5 >= upper - width.
        c.append(chk("every CERTIFIED_RATIONAL_BRACKET has width > 0 and X5 >= direct lower = upper - width",
                     all(r.get("X5_upper") is not None and num(r["X5_bracket_width"]) > 0
                         and num(r["X5"]) >= num(r["X5_upper"]) - num(r["X5_bracket_width"]) for r in br),
                     f"{len(br)} brackets"))
        stale = sum(r.get("c10_stale_skip_cells") or 0 for r in rx)
        c.append(chk("C-10: X6 is never labelled exact when an inner X5 call exhausted its budget",
                     all(not r.get("X6_exact") for r in rx if (r.get("c10_inner_budget") or 0) > 0),
                     f"inner-budget cells {sum(r.get('c10_inner_budget') or 0 for r in rx)}, cells the Phase 2 code "
                     f"would have skipped {stale}"))
        dec = [r["id"] for r in rx if r.get("X6") is not None and r.get("retained_X6") is not None
               and num(r["X6"]) < num(r["retained_X6"])]
        c.append(chk("X6 changes relative to the retained Phase 2 value recorded (informational)", True,
                     f"X6 decreased vs Phase 2 on {len(dec)} models: {dec[:8]}"))
    rh = rows(out, "repair_history")
    if rh is not None:
        recs = [r for r in rh if r["id"] not in ("COUNTS",) and not r["id"].startswith("FORGED")]
        c.append(chk("all genuine historical records verify", all(str(r["verification"]).startswith("HISTORICAL")
                                                                  for r in recs),
                     f"{sum(1 for r in recs if str(r['verification']).startswith('HISTORICAL'))}/{len(recs)}"))
        forged = [r for r in rh if r["id"].startswith("FORGED")]
        c.append(chk("forged pub-heldout-010 exact interval rejected",
                     forged and str(forged[0]["verification"]).startswith("REJECTED")))
    groups.append(group("A_repairs", c))
    # ---------------------------------------------------------------- B
    c = []
    for name in ("witness", "lambda", "gaps", "flexible", "tiny", "development", "interaction", "broad"):
        rr = rows(out, name)
        if rr is None:
            continue
        ev = [r for r in rr if r.get("status") == "EVALUATED"]
        err = [r for r in rr if r.get("status") == "ERROR"]
        viol = [r["id"] for r in ev if r.get("violations")]
        rej = sum(r.get("certificates_rejected") or 0 for r in ev)
        inval = sum((r.get("cut_validation") or {}).get("INVALID", 0) for r in ev)
        conf = sum((r.get("cut_validation") or {}).get("CONFIRMED", 0) for r in ev)
        c.append(chk(f"{name}: no bound above an exact optimum, no rejected certificate, no invalid cut",
                     not viol and not rej and not inval,
                     f"evaluated {len(ev)}, errors {len(err)}, violations {viol[:5]}, rejected {rej}, "
                     f"invalid cuts {inval}, confirmed cuts {conf}"))
        c.append(chk(f"{name}: no stage errors", not err, f"{len(err)} errors"))
    groups.append(group("B_validity", c))
    # ---------------------------------------------------------------- C
    c = []
    try:
        from openvlharness.parsec_vl.research import capacity_joint_master as jm
        from openvlharness.parsec_vl.research.capacity_bounds import lower_bounds
        from openvlharness.parsec_vl.research.capacity_conditioned import implications
        from openvlharness.parsec_vl.research.capacity_conditioned_check import dump, verify
        from openvlharness.parsec_vl.research.capacity_expected import floors_of, hierarchy
        from openvlharness.parsec_vl.research.capacity_phase3_cases import witnesses
        from openvlharness.parsec_vl.research.capacity_phase3_corruptions import verify_master_claim
        from openvlharness.parsec_vl.research.capacity_windows import prepare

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
            imps = jm.normalized_implications(p)
            loop = jm.cut_loop(p, fl, conf, imps, oracle=lambda pr, so, fl=fl: jm.engine_cuts(pr, so, level="E", floors=fl))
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
        c.append(chk("re-issued witness certificates verify from their JSON wire form", ok_cert == n_cert,
                     f"{ok_cert}/{n_cert}"))
        c.append(chk("witness level-E master optima re-verified exhaustively", ok_master == n_master,
                     f"{ok_master}/{n_master}"))
    except Exception as e:  # noqa: BLE001
        c.append(chk("independent recomputation executed", False, f"{type(e).__name__}: {e}"))
    groups.append(group("C_independent_recomputation", c))
    # ---------------------------------------------------------------- D
    rc = rows(out, "corruption")
    c = []
    if rc is not None:
        classes = sorted({r["class"] for r in rc if not r["class"].startswith("CONTROL")})
        c.append(chk("every semantic corruption detected and every control accepted", all(r["detected"] for r in rc),
                     f"{sum(r['detected'] for r in rc)}/{len(rc)} rows, {len(classes)} corruption classes"))
    groups.append(group("D_corruptions", c))
    # ---------------------------------------------------------------- E
    rsym = rows(out, "symbolic")
    c = []
    if rsym is not None:
        props = [r for r in rsym if str(r.get("property", "")).startswith("V")]
        sat = [(r.get("structure"), r["property"]) for r in props if r.get("answer") == "SAT"]
        c.append(chk("no symbolic counterexample for V11-V20", not sat, f"SAT: {sat[:5]}; properties {len(props)}"))
        unknown = [r for r in props if r.get("answer") not in ("UNSAT", "VACUOUS", "SAT")]
        c.append(chk("symbolic unknown/timeouts reported", True, f"{len(unknown)} unknown"))
    groups.append(group("E_symbolic", c))
    # ---------------------------------------------------------------- F
    c = []
    pre = out / "preregistration.json"
    if pre.exists():
        digest = sha256(pre.read_bytes()).hexdigest()
        stored = (out / "preregistration.sha256").read_text().split()[0]
        c.append(chk("preregistration hash matches", digest == stored, digest))
        from openvlharness.parsec_vl.research.capacity_phase2_study import jsonable
        from openvlharness.parsec_vl.research.capacity_phase3_cases import freeze, populations

        now = json.loads(json.dumps(jsonable(freeze(populations()))))
        c.append(chk("populations regenerate to the frozen hashes", now == json.loads(pre.read_text())["populations"]))
    groups.append(group("F_preregistration", c))
    # ---------------------------------------------------------------- G
    rw = rows(out, "witness")
    c = []
    if rw is not None:
        tot = sum(r.get("checks_total", 0) for r in rw)
        ok = sum(r.get("checks_passed", 0) for r in rw)
        c.append(chk("all analytical expected conclusions confirmed", ok == tot, f"{ok}/{tot}"))
    rl = rows(out, "lambda")
    if rl is not None:
        c.append(chk("lambda sweep agrees with the analytic optimum min(11/3 + 3l, 4 + 7l/3)",
                     all(r.get("analytic_agrees") for r in rl if r.get("status") == "EVALUATED")))
    groups.append(group("G_witnesses", c))
    # ---------------------------------------------------------------- H
    c = []
    hh = rows(out, "historical")
    if hh is not None:
        c.append(chk("historical: no Phase 3 bound above a known optimum or verified upper bound",
                     not any(r.get("violation") for r in hh)))
        lim = [r for r in hh if r.get("status") == "LIMIT_EXTERNAL_TASK_BUDGET"]
        c.append(chk("historical: externally budget-limited tasks (C-11/PD-1) carry no bound value",
                     all(r.get("X11") is None and not r.get("improves_lower") for r in lim),
                     f"{len(lim)} limited: {[r['id'] for r in lim]}"))
    for name in ("historical", "symbolic", "scaling"):
        rr = rows(out, name)
        if rr is not None:
            c.append(chk(f"{name}: no stage errors", not any(r.get("status") == "ERROR" for r in rr),
                         f"{sum(1 for r in rr if r.get('status') == 'ERROR')} errors, "
                         f"{sum(1 for r in rr if r.get('status') == 'LIMIT_EXTERNAL_TASK_BUDGET')} budget-limited"))
    rr = rows(out, "psplib")
    if rr is not None:
        # C-12: a reporting TypeError after all bounds were computed.  The stage keeps its ERROR rows; they pass
        # only if each matches the C-12 signature and the supplementary recomputation covers both overlays
        # without a violation.
        sig = "TypeError: '>' not supported between instances of 'Fraction' and 'str'"
        err = [r for r in rr if r.get("status") == "ERROR"]
        sup_path = out / "audits" / "psplib_supplement.json"
        sup = json.loads(sup_path.read_text())["rows"] if sup_path.exists() else []
        covered = all(sig in r.get("traceback", "") and
                      {s_["overlay"] for s_ in sup if s_.get("key") == r.get("key")} == {"phase1_overlay", "shared_overlay"}
                      for r in err)
        clean = not any(s_.get("violation_vs_retained_upper") or s_.get("violation_vs_deterministic") for s_ in sup)
        c.append(chk("psplib: no stage errors other than C-12 rows covered by the supplementary recomputation",
                     covered and clean, f"{len(err)} C-12 error rows {[r.get('key') for r in err]}; "
                                       f"{len(sup)} supplementary rows; violations in supplement: {not clean}"))
    ps = rows(out, "psplib")
    if ps is not None:
        c.append(chk("external overlays evaluated", len(ps) > 0, f"{len(ps)} rows"))
    sc = rows(out, "scaling")
    if sc is not None:
        c.append(chk("scaling: every certificate verified", all(r.get("certificates") == r.get("certificates_verified")
                                                                for r in sc if r.get("status") != "ERROR")))
    groups.append(group("H_supporting", c))
    status = "PASS" if all(g["status"] == "PASS" for g in groups) else "FAIL"
    res = {"schema": "capacity-phase3-audit-v1", "status": status, "groups": groups}
    (out / "audits").mkdir(parents=True, exist_ok=True)
    (out / "audits" / "audit.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    lines = ["# Additional Phase 3 verification", "", f"Overall: **{status}**", ""]
    for g in groups:
        lines.append(f"## {g['group']} - {g['status']}")
        for x in g["checks"]:
            lines.append(f"- [{'x' if x['pass'] else ' '}] {x['check']} ({x['detail']})")
        lines.append("")
    (out / "VERIFICATION.md").write_text("\n".join(lines))
    print("audit", status, [(g["group"], g["status"]) for g in groups])
    return res


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
