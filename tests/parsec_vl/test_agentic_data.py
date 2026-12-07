"""Dataset registry, deterministic sampling and rule scoring for the agentic experiments."""

from __future__ import annotations

from pathlib import Path
import pytest

from openvlharness.parsec_vl.agentic import datasets as ds
from openvlharness.parsec_vl.agentic import sampling
from openvlharness.parsec_vl.agentic.scoring import JUDGE_REQUIRED, rule_score

PREPARED = ds.registry_entry("VStarBench")["preparation_status"] == "PREPARED"
needs_data = pytest.mark.skipif(not PREPARED, reason="local benchmark TSVs not prepared")


def test_registry_covers_every_role():
    rows = ds.registry(with_counts=False)
    assert {r["role"] for r in rows} == {"main", "supplementary", "search"}
    assert len([r for r in rows if r["role"] == "main"]) == 6
    assert all(r["release_revision"] for r in rows)


@needs_data
def test_sample_identity_is_stable_and_deterministic():
    a = sampling.population(["VStarBench", "CountQA"], 3)
    b = sampling.population(["VStarBench", "CountQA"], 3)
    assert a["manifest_fingerprint"] == b["manifest_fingerprint"]
    assert [(e["dataset"], e["question_id"]) for e in a["examples"]] == \
        [(e["dataset"], e["question_id"]) for e in b["examples"]]


@needs_data
def test_minor_is_a_prefix_subset_of_full_and_development_is_disjoint():
    full = sampling.population(["VStarBench"], 50)["examples"]
    minor = sampling.population(["VStarBench"], 2)["examples"]
    assert [e["question_id"] for e in minor] == [e["question_id"] for e in full[:2]]
    dev = sampling.development(["VStarBench"], 4)["examples"]
    assert not {e["question_id"] for e in dev} & {e["question_id"] for e in full}


@needs_data
@pytest.mark.skipif(ds.registry_entry("HallusionBench")["preparation_status"] != "PREPARED",
                    reason="HallusionBench not prepared")
def test_grouped_sampling_keeps_whole_groups():
    pop = sampling.population(["HallusionBench"], 3)["examples"]
    groups = {}
    for e in pop:
        groups.setdefault(e["group_id"], []).append(e)
    order = sampling.frozen_order("HallusionBench")
    sizes = {u["group_id"]: len(u["rows"]) for u in order}
    assert all(len(v) == sizes[g] for g, v in groups.items())


def test_count_scoring():
    assert rule_score("CountQA", {"answer": "18"}, "There are \\boxed{18} items.")["correct"] is True
    assert rule_score("CountQA", {"answer": "18"}, "about 17")["correct"] is False
    assert rule_score("CountQA", {"answer": "18"}, "")["correct"] is False


def test_multiple_choice_scoring():
    row = {"answer": "B", "A": "red", "B": "blue", "C": "green", "D": "white"}
    assert rule_score("VStarBench", row, "The answer is (B) blue.")["correct"] is True
    assert rule_score("VStarBench", row, "A")["correct"] is False


def test_yes_no_and_numeric_and_judge_scoring():
    assert rule_score("HallusionBench", {"answer": "Yes"}, "Yes, it is.")["correct"] is True
    fill = rule_score("SparBench_tiny", {"answer": "0.9", "format_type": "fill"}, "about 0.88 m")
    assert fill["scorer"].endswith("MRA") and fill["score"] > 0.5
    assert rule_score("FREAK_VQA", {"answer": "a cat"}, "a cat")["scorer"] == JUDGE_REQUIRED


def test_prospective_selection_has_no_duplicates_beyond_twelve():
    from openvlharness.parsec_vl.agentic.config import load_config
    from openvlharness.parsec_vl.agentic.suite import Context, selection_population

    ctx = Context(run_dir=Path("/nonexistent"), mode="full", suite=None, config=load_config("full"))
    invs = selection_population(ctx, 24)
    assert len(invs) == 24
    assert len({i.investigation_id + i.family for i in invs}) == 24
    assert len({i.plan_id for i in invs}) == 24
    first = selection_population(ctx, 12)
    assert [i.plan_id for i in invs[:12]] == [i.plan_id for i in first]   # minor is a prefix of full
