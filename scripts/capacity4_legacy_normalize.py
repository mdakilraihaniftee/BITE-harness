"""Correction C-22: reclassify the Phase 3 legacy W01 certificate file.

The Phase 4 legacy_certificates stage (frozen) presented the r2 file
certificates/W01_implication_D34.json directly to the checker and recorded
REJECTED_INVALID_MATHEMATICAL_PROOF ("too many values to unpack").  The file was
written by scripts/capacity3_manifests.py with the *display* serializer
(capacity_phase2_study.jsonable), which renders affine values with Aff.__repr__
("(2+1t)", "3") instead of the checker wire form ([c, k]) produced by
capacity_conditioned_check.dump.  The failure is therefore a serialization
mismatch, not a refuted proof.

This script (outside the frozen identity, read-only on r2):
  1. reproduces the frozen rejection and its exception,
  2. normalizes the display values to wire form with a strict parser (no other field changes),
  3. verifies the normalized certificate with the Phase 4 checker,
  4. re-issues the same target at D = (3, 4) with the Phase 4 engine and verifies it from JSON,
  5. writes RUN/legacy_certificates/normalized.json.

Usage: python scripts/capacity4_legacy_normalize.py --out RUN
"""

import argparse
import json
import re
import sys
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SRC = ROOT / "outputs/parsec_vl/icaps2027-capacity/additional-phase3-20261205-r2/certificates/W01_implication_D34.json"
NUM = r"-?\d+(?:/\d+)?"
AFF = re.compile(rf"^\(({NUM})([+-]{NUM})t\)$")


def wire(v):
    if v is None or v == "None":
        return None
    v = str(v)
    m = AFF.match(v)
    if m:
        return [str(Q(m.group(1))), str(Q(m.group(2)))]
    if re.fullmatch(NUM, v):
        return [str(Q(v)), "0"]
    raise ValueError(f"unparseable display value {v!r}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    out = Path(ap.parse_args(argv).out)
    from openvlharness.parsec_vl.research.capacity_conditioned import implications
    from openvlharness.parsec_vl.research.capacity_conditioned_check import dump, verify
    from openvlharness.parsec_vl.research.capacity_phase3_cases import witnesses

    raw = json.loads(SRC.read_text())
    cert = raw["implication"]["certificate"]
    prob = next(w["problem"] for w in witnesses() if w["id"] == "W01-three-operation")
    res = {"source": str(SRC.relative_to(ROOT)), "correction": "C-22"}
    try:
        verify(prob, cert)
        res["as_stored"] = "ACCEPTED"
    except ValueError as e:
        res["as_stored"] = f"REJECTED:{e}"
    norm = json.loads(json.dumps(cert))
    changed = 0
    for s in norm["steps"]:
        w = wire(s.get("value"))
        if w != s.get("value"):
            changed += 1
        s["value"] = w
        s.pop("conds", None)  # never trusted by the checker (dump drops it too)
    norm["interval"] = [str(norm["interval"][0]), bool(norm["interval"][1])]
    norm["deadlines"] = [x if x == "inf" else str(Q(str(x))) for x in norm["deadlines"]]
    norm["direction"] = [x if isinstance(x, int) else str(x) for x in norm["direction"]]
    res["values_normalized"] = changed
    try:
        res["normalized"] = verify(prob, norm)
    except ValueError as e:
        res["normalized"] = f"REJECTED:{e}"
    g = implications(prob, (Q(3), Q(4)), level="E", certify=True)
    fresh = next(json.loads(json.dumps(dump(it["certificate"]))) for it in g["implications"]
                 if (it["world"], it["identity"]) == (1, 2))
    res["fresh_phase4_reissue"] = verify(prob, fresh)
    res["normalized_equals_fresh_wire_form"] = {k: norm[k] == fresh[k] for k in fresh}
    ok = res["normalized"] == "CONDITIONED_ACQUISITION_NECESSITY_VERIFIED" and all(
        res["normalized_equals_fresh_wire_form"].values())
    res["classification"] = ("VALID_LEGACY_CONTENT_DISPLAY_SERIALIZATION" if ok else
                             "REJECTED_INVALID_MATHEMATICAL_PROOF")
    res["note"] = ("The frozen stage row (REJECTED_INVALID_MATHEMATICAL_PROOF) is retained unchanged; this record "
                   "supersedes its classification for reporting. The stored file is not in checker wire form and "
                   "is not, as stored, a machine-checkable certificate.")
    (out / "legacy_certificates").mkdir(parents=True, exist_ok=True)
    (out / "legacy_certificates" / "normalized.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
