#!/usr/bin/env python3
"""CPU-only advisor demonstration for Track A and Track D (about 5-10 minutes to walk through).

    python scripts/icaps_recovery_demo.py RUN_A RUN_D

Every printed number is computed live by the implementations or read from
verified analysis outputs; nothing is hypothetical.
"""

from __future__ import annotations

import json
import sys
import tempfile
from dataclasses import replace
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openvlharness.parsec_vl.research.instances import diagnostic
from openvlharness.parsec_vl.research.recovery import (
    Exact,
    enumerate_viable,
    nonanticipativity_witness,
    per_world_affordable,
    verify,
)
from openvlharness.parsec_vl.research.recovery_admission import (
    CertificateAdmission,
)
from openvlharness.parsec_vl.research.recovery_witnesses import catalogue
from openvlharness.parsec_vl.research.reference import Reference


def title(n, text):
    print(f"\n=== {n}. {text} ===")


def show(cert, indent=2, names=None):
    if cert.get("action") is None:
        print(" " * indent + f"done (worlds {cert['support']})")
        return
    print(" " * indent + f"dispatch {names[cert['action']]} (worlds {cert['support']})")
    for label, child in cert.get("children", {}).items():
        print(" " * (indent + 2) + f"if {names[cert['action']]} = {label}:")
        show(child, indent + 4, names)


def main(run_a, run_d):
    sa = json.loads((Path(run_a) / "analysis/summary.json").read_bytes())
    sd = json.loads((Path(run_d) / "analysis/summary.json").read_bytes())

    title(1, "Fixed-obligation budget starvation")
    inst = diagnostic(1000)
    ref = Reference(inst)
    root = ref.initial()
    for name, batch in (("A1", (1,)), ("B1", (3,))):
        print(f"  speculate {name} with the probe: hard cap allows={ref.fits(root, (0, *batch))}, "
              f"scenario-wise affordable={ref.viable_budget(root, (0, *batch))}")

    title(2, "Scenario-wise protection (exact rule as ground truth)")
    adm = sa["admission_heldout"]["confusion"]
    for rule in ("hard", "expected", "risk_3", "summed", "robust"):
        c = adm[rule]
        print(f"  {rule:9s} unsafe admitted {c['FA']:5d}  affordable rejected {c['FR']:5d}")

    title(3, "Certified versus achievable headroom (Track A, 240 primary)")
    hd = sa["headroom_heldout"]
    print(f"  base classes: {hd['classes_base']['all']}")
    print(f"  mean achievable {hd['achievable_base']['mean']:.1f} ms-eq; mean certified upper {hd['certified_base']['mean']:.1f} ms-eq")

    title(4, "Alternative fulfillment")
    d1 = next(i for i, *_ in catalogue() if i.name == "d1-revelation")
    print("  world A: route a1 (cost 2) or a2 (cost 1); world B: b1 (1) or b2 (3); probe q reveals the world")
    print(f"  exact viability at budget 2: {Exact(d1).solve()[0]}")

    title(5, "Nonanticipativity counterexample (§94)")
    w = nonanticipativity_witness()
    print(f"  per-world affordability: {per_world_affordable(w)[0]}")
    print(f"  exact AND-OR viability: {Exact(w).solve()[0]}; independent enumeration: {enumerate_viable(w)}")

    title(6, "Exact viability and 7. a verified recovery certificate (budget 3)")
    w3 = replace(w, budget=3, actor_budgets=(3,))
    status, cert = Exact(w3).solve()
    names = [o.name for o in w3.ops]
    print(f"  status {status}; verifier: {verify(w3, frozenset(), (0, 1), cert)[:2]}")
    show(cert, names=names)

    title(8, "Safe speculative admission and 9. certificate reuse")
    a = CertificateAdmission(w3)
    a.initialise(frozenset(), (0, 1))
    for batch in ((0,), (0, 1)):
        began = perf_counter()
        label, _ = a.admit(frozenset(), (0, 1), batch)
        print(f"  propose {[names[i] for i in batch]}: {label} in {1000 * (perf_counter() - began):.3f} ms")

    title(10, "Certificate repair and 11. conservative rejection (held-out Track D)")
    c = sd["heldout"]["confusion"]
    print(f"  reuse only: viable rejected {c['reuse'].get('FR', 0)} of {c['reuse'].get('TA', 0) + c['reuse'].get('FR', 0)}")
    print(f"  reuse + repair: viable rejected {c['repair'].get('FR', 0)}; conservative union rejected {c['conservative'].get('FR', 0)}")
    print(f"  fixed-route false-safe {c['fixed_route'].get('FA', 0)}; hard cap false-safe {c['hard'].get('FA', 0)}")

    title(12, "Generic incremental comparison (held-out mean ms per query)")
    for m in ("fresh", "incremental", "hybrid", "repair", "reuse"):
        print(f"  {m:12s} {sd['heldout']['query_ms'][m]['mean']:.3f}")

    title(13, "Actual runtime integration (fixed-obligation production contract, local transports)")
    from openvlharness.parsec_vl.conditional_rollout import Planning
    from openvlharness.parsec_vl.research.continuation_fixture import extended
    from openvlharness.parsec_vl.research.publication_runtime import specifications

    spec = next(s for s in specifications() if s["name"] == "pub-fixture-tight-short")
    with tempfile.TemporaryDirectory() as tmp:
        for policy in ("legacy", "rollout"):
            row = extended(Path(tmp) / policy, spec, policy, planning=Planning(seconds=0.025, bound="resource_union",
                                                                               post_decision=True, anytime=True, gate=True))
            print(f"  {policy:8s} status={row['status']} charged={row['budget']['global']['tool_calls']['used']} "
                  f"evidence-ready={1000 * row['answer_seconds']:.0f} ms")
    print("  (Track D has no production contract; this is the existing fixed-obligation executor.)")

    title(14, "Strongest positive result")
    print("  Exact nonanticipative admission is the only evaluated rule that is both safe and fully permissive under")
    print(f"  alternative fulfillment; two-step rollout under it has {100 * sd['heldout']['opportunity']['rollout2']['mean_relative_regret']:.2f}% "
          f"mean regret vs {100 * sd['heldout']['opportunity']['combined']['mean_relative_regret']:.1f}% for protected greedy.")

    title(15, "Important negative results")
    h = sd["heldout"]["query_ms"]
    print(f"  Certificate reuse/repair does not beat generic memoised search: hybrid {h['hybrid']['mean']:.3f} ms vs "
          f"incremental {h['incremental']['mean']:.3f} ms (preregistered threshold 25%).")
    print(f"  Track A: protected base certified exact/near-optimal on "
          f"{hd['classes_base']['all'].get('EXACTLY CERTIFIED', 0) + hd['classes_base']['all'].get('NEAR-OPTIMAL CERTIFICATE', 0)}/240 primary instances.")


if __name__ == "__main__":
    main(*sys.argv[1:3])
