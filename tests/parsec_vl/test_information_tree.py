"""Regress false claims and check hierarchy algorithms against independent references."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as Q
from math import inf

import pytest

from openvlharness.parsec_vl.research.information_tree import (
    from_histories,
    from_matrix,
    from_partitions,
    nonanticipative,
)
from openvlharness.parsec_vl.research.normalform_bottleneck import (
    certify_expected,
    expected,
    sweep,
    verify_sweep,
)
from openvlharness.parsec_vl.research.normalform_cases import small, survival
from openvlharness.parsec_vl.research.normalform_model import normalize, oracle, replay
from openvlharness.parsec_vl.research.tree_certificate import (
    certify,
    pack,
    unpack,
    verify,
)
from openvlharness.parsec_vl.research.tree_closure import solve as closure
from openvlharness.parsec_vl.research.tree_deadline import deadline, prepare_tree
from openvlharness.parsec_vl.research.tree_thresholds import solve


def test_weak_sweep_never_certifies_suboptimal_feasible_policy():
    n = normalize(survival())
    row = sweep(n)
    trace = ((0, 10, inf), (0, inf, 10))
    selected = row["selected"] | {
        "original_starts": trace,
        "actual": replay(n.original, trace),
    }
    fake = row | {"objective": 20, "scalar": 20, "selected": selected}
    assert row["objective"] == 11
    assert (
        verify_sweep(n, fake, comprehensive=False)
        == "FEASIBILITY_AND_OBJECTIVE_VERIFIED"
    )
    with pytest.raises(ValueError):
        verify_sweep(n, fake)
    with pytest.raises(ValueError):
        verify_sweep(n, row | {"status": "INFEASIBLE_BUDGET"}, comprehensive=False)
    corrupted = row | {"selected": row["selected"] | {"starts": ((0, 0), (0, 0))}}
    with pytest.raises(ValueError, match="greatest table"):
        verify_sweep(n, corrupted)


def test_expected_wrapper_rejects_99_and_recomputed_outer_claims():
    n = normalize(replace(survival(), budget=None, penalty=Q(1, 2)))
    r = expected(n)
    assert certify_expected(n, r)["original_objective"] == r["objective"]
    n = normalize(replace(survival(), budget=None))
    r = expected(n)
    assert r["objective"] == 10
    with pytest.raises(ValueError, match="Original starts"):
        certify_expected(
            n, r | {"objective": 99, "lower": 99, "starts": ((0, 0, 0), (0, 0, 0))}
        )
    with pytest.raises(ValueError, match="lower bound"):
        certify_expected(n, r | {"lower": 99})


def test_time_zero_and_survival_compatibility():
    histories = (((0, "A"), (1, "X")), ((0, "A"), (2, "X")), ((0, "B"),), ((0, "B"),))
    t = from_histories(histories)
    p = from_partitions(4, ((0, (0, 0, 1, 1)), (1, (0, 2, 1, 1))))
    D = tuple(tuple(t.separation(w, v) for v in range(4)) for w in range(4))
    assert t.active(0, 0) != t.active(2, 0)
    assert t.active(0, Q(1, 2)) == t.active(1, Q(1, 2))
    assert t.active(0, 1) != t.active(1, 1)
    assert t.separation(2, 3) == inf
    assert len(t.split) == 5
    for other in (p, from_matrix(D)):
        assert D == tuple(
            tuple(other.separation(w, v) for v in range(4)) for w in range(4)
        )
    assert not nonanticipative(t, ((0,), (1,), (2,), (2,)))
    assert nonanticipative(t, ((1,), (2,), (inf,), (inf,)))
    assert not nonanticipative(t, ((1,), (2,), (1,), (inf,)))


def test_invalid_refinement_matrix_and_deep_comb():
    with pytest.raises(ValueError, match="refine"):
        from_partitions(3, ((1, (0, 0, 1)), (2, (0, 1, 1))))
    with pytest.raises(ValueError, match="not a refining"):
        from_matrix(((inf, 1, 2), (1, inf, 2), (2, 2, inf)))
    t = from_histories(tuple(((w, "done"),) for w in range(1300)))
    assert len(t.split) == 2599
    assert len(t.order) == 1300
    assert t.separation(1298, 1299) == 1298
    assert len(from_histories(((),)).split) == 1


@pytest.mark.parametrize("idx", range(0, 50, 3))
def test_tree_policy_and_verified_heterogeneous_frontier(idx):
    g, _ = small(idx)
    n = normalize(g)
    t = prepare_tree(g)
    a = tuple(Q(w, 3) for w in range(len(g.worlds)))
    b = tuple(Q(w % 3 + 1, 2) for w in range(len(g.worlds)))
    x = sweep(n, objective="affine_charge", offset=a, slope=b)
    y = solve(t, objective="affine_charge", offset=a, slope=b)
    assert (x["status"], x.get("objective"), x.get("frontier")) == (
        y["status"],
        y.get("objective"),
        y.get("frontier"),
    )
    r = verify(
        g, unpack(pack(certify(g, objective="affine_charge", offset=a, slope=b)))
    )
    assert (r["disposition"] == "OPTIMALITY_PROVED") == ("selected" in y)
    D = tuple(f + 1 for f in t.floors)
    assert oracle(n, D)["starts"] == deadline(t, D)["starts"]


def test_tree_verifier_tampering_and_original_capacity_scope():
    g = survival()
    p = certify(g)
    for field in (
        "tree",
        "observations",
        "release_recurrences",
        "backbone_starts",
        "tails",
    ):
        fake = deepcopy(p)
        fake[field] = ()
        with pytest.raises(ValueError):
            verify(g, fake)
    p["result"]["frontier"] = (p["result"]["frontier"][0],)
    with pytest.raises(ValueError, match="threshold"):
        verify(g, p)
    g = replace(g, workers=1)
    p = certify(g, relax_capacity=True)
    assert verify(g, p)["scope"] == "RELAXED"
    with pytest.raises(ValueError, match="not an original"):
        verify(g, p, require_original_capacity=True)


def test_expected_closure_with_exact_charge_and_baseline():
    g = replace(survival(), budget=None, penalty=Q(3, 4))
    n = normalize(g)
    r = closure(prepare_tree(g))
    assert r["lower"] == expected(n)["objective"]
    assert r["actual"]["paid"] == expected(n)["metrics"]["paid"]
