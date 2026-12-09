"""TIGRIS logic exercised without Slurm or GPU resources."""

import json
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from openvlharness.parsec_vl.agentic import distributed, runner, suite
from openvlharness.parsec_vl.agentic.checkpoints import (
    Checkpoint,
    append_jsonl,
    read_jsonl,
)
from openvlharness.parsec_vl.agentic.replicas import deployment, deployment_for_gpus
from openvlharness.parsec_vl.agentic.run_identity import fingerprint
from scripts.sporc.gpus import allocation
from scripts.sporc.run import SERVICE_IMPORTS, check_cpu

ROOT = Path(__file__).resolve().parents[2]


def test_gh200_deployment_preserves_existing_gpu_choices():
    assert allocation("GPU-aaaabbbb-cccc-dddd-eeee-111111111111", 1, cluster="tigris") == (
        "GPU-aaaabbbb-cccc-dddd-eeee-111111111111",
    )
    with pytest.raises(ValueError):
        allocation("0,1", 2, cluster="tigris")
    assert deployment_for_gpus([0]) == "tigris_gh200_colocated"
    assert deployment_for_gpus([2, 3]) == "two_gpu_shared"
    assert deployment_for_gpus([0, 1, 2, 3]) == "four_gpu_replicated"
    assert deployment("tigris_gh200_colocated")["architecture"] != deployment("two_gpu_shared")["architecture"]


@pytest.mark.parametrize("count", [1, 2, 4])
def test_assignment_stable_with_matched_arms_reuse_and_independent_repeat_ids(count):
    def job(key, question, config):
        return SimpleNamespace(rollout_key=key, rollout_fingerprint=config, key={"question_id": question})

    jobs = [job("b3", "q1", "c1"), job("b7", "q1", "c2"), job("from-another-eid", "q2", "c2"),
            job("repeat-1", "q3", "repeat1"), job("repeat-2", "q3", "repeat2"), job("independent", "q4", "c3")]
    mapping = distributed.allocate(jobs, count)
    assert mapping == distributed.allocate(list(reversed(jobs)), count)
    assert len(mapping) == len(jobs)
    assert mapping["b3"] == mapping["b7"] == mapping["from-another-eid"]
    assert mapping["repeat-1"] == mapping["repeat-2"]
    assert set(mapping.values()) <= set(range(count))


def test_tigris_comparability_uses_full_profiles_on_distinct_nodes(tmp_path):
    hardware = {"cluster": "tigris", "deployment": "tigris_gh200_colocated", "fingerprint": "class"}
    documents = [
        {"hardware": hardware, "allocation": {"node": "gh-01"}, "pilot": False, "replicas": ["A"],
         "estimates": {"depth": {"median_s": 1.0}}},
        {"hardware": hardware, "allocation": {"node": "gh-02"}, "pilot": False, "replicas": ["A"],
         "estimates": {"depth": {"median_s": 1.3}}},
    ]
    paths = [tmp_path / str(i) for i in range(2)]
    for path, doc in zip(paths, documents, strict=True):
        path.write_text(json.dumps(doc))
    assert not distributed.compare_profiles(paths)["passed"]
    documents[1]["estimates"]["depth"]["median_s"] = 1.2
    paths[1].write_text(json.dumps(documents[1]))
    assert distributed.compare_profiles(paths)["passed"]
    with pytest.raises(RuntimeError, match="different compute nodes"):
        distributed.compare_profiles([paths[0], paths[0]])


def test_manifest_invocation_and_tamper_check(tmp_path):
    run = tmp_path / "campaign"
    run.mkdir()
    doc = {"schema": 1, "run": run.name, "suite": "main_paper", "argv": ["--execute", "--dispatch", "prepare"]}
    path = run / distributed.MANIFEST
    path.write_text(json.dumps({**doc, "fingerprint": fingerprint(doc, 64)}))
    command = distributed.invocation(run, "worker", 2)
    assert command[2:] == ["--execute", "--dispatch", "worker", "--resume", "--shard-index", "2"]
    path.write_text(path.read_text().replace("prepare", "cpu"))
    with pytest.raises(RuntimeError, match="invalid TIGRIS dispatch"):
        distributed.manifest(run)


def test_merge_refuses_incomplete_and_duplicate_workers_then_keeps_scientific_failure(tmp_path, monkeypatch):
    exp_dir = tmp_path / "main" / "live"
    source = exp_dir / "shards" / "tigris-0" / "raw_results.jsonl"
    ctx = SimpleNamespace(run_dir=tmp_path, suite="main_paper", config={"_fingerprint": "cfg"}, resume=True)
    doc = {"jobs": {"E02L": [{"key": "k", "config": "cfg-k", "physical": True}]},
           "count": 1, "assignment": {"k": 0}, "fingerprint": "manifest"}
    monkeypatch.setattr(suite, "experiment_dir", lambda *_: exp_dir)
    monkeypatch.setattr(suite, "prepare_experiment",
                        lambda *_: (exp_dir, Checkpoint(exp_dir, "cfg", resume=True, identity={})))
    monkeypatch.setattr(runner, "run_experiments", lambda *args, **kwargs: 0)
    row = {"rollout_key": "k", "rollout_fingerprint": "cfg-k", "status": "TOOL_ERROR",
           "failure_class": "MODEL_UNAVAILABLE"}
    append_jsonl(source, row)
    with pytest.raises(RuntimeError, match="require resume"):
        distributed.merge(ctx, doc, {"E02L": {}}, ["E02L"])
    append_jsonl(source, {**row, "status": "BUDGET_EXHAUSTED", "failure_class": None})
    assert distributed.merge(ctx, doc, {"E02L": {}}, ["E02L"]) == 0
    assert read_jsonl(exp_dir / "raw_results.jsonl")[0]["status"] == "BUDGET_EXHAUSTED"
    append_jsonl(source, {**row, "status": "COMPLETED", "failure_class": None})
    with pytest.raises(RuntimeError, match="duplicate"):
        distributed.merge(ctx, doc, {"E02L": {}}, ["E02L"])


def test_jsonl_append_preserves_next_record_after_torn_utf8(tmp_path):
    path = tmp_path / "record.jsonl"
    path.write_bytes(b'{"answer":"\xe2')
    append_jsonl(path, {"answer": "next"})
    assert read_jsonl(path) == [{"_corrupt_line": 1}, {"answer": "next"}]


def test_installer_rejects_a_changed_da3_patch_before_build(tmp_path):
    source = ROOT / "scripts/tigris"
    install = tmp_path / "install.sh"
    shutil.copyfile(source / install.name, install)
    patch = tmp_path / "da3-3d835ec-lazy-colmap.patch"
    patch.write_bytes((source / patch.name).read_bytes() + b"modified")

    result = subprocess.run(
        ["bash", str(install), "unused-uv", str(tmp_path), "--preflight"],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode != 0
    assert f"{patch}: FAILED" in result.stdout


def test_tigris_cpu_readiness_checks_all_services_and_optional_export(tmp_path, monkeypatch):
    from scripts.sporc import assets

    monkeypatch.setenv("CLUSTER", "tigris")
    monkeypatch.setenv("PARSEC_SERVICE_ENVS", str(tmp_path))
    monkeypatch.delenv("RC_TIGRIS_COLMAP_SHA256", raising=False)
    monkeypatch.setattr(assets, "roots", dict)
    monkeypatch.setattr(assets, "selected_paths", lambda _: {})
    probes = {}

    def run(cmd, *, check, timeout):
        assert check and timeout > 0
        probes[Path(cmd[0]).parent.parent.name] = cmd[2]

    monkeypatch.setattr(subprocess, "run", run)
    check_cpu(tmp_path, checksums=False)
    assert probes.keys() == SERVICE_IMPORTS.keys()
    assert "import torch, torchvision, depth_anything_3.api" in probes["da3"]
    assert 'export(object(), "colmap", ".")' in probes["da3"]
    assert "COLMAP export requires the optional pycolmap package" in probes["da3"]
