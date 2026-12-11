"""TIGRIS logic exercised without Slurm or GPU resources."""

import json
import os
import subprocess
import sys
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
from scripts.sporc import run as deployment_run
from scripts.sporc.gpus import allocation
from scripts.sporc.run import SERVICE_IMPORTS, check_cpu
from scripts.tigris import bundle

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


def test_tigris_smoke_requests_three_e0_repetitions_and_rejects_priors(tmp_path, monkeypatch):
    from openvlharness.parsec_vl.agentic.live_tools import LIVE_TOOLS

    monkeypatch.setattr(deployment_run, "ROOT", tmp_path)
    profile = tmp_path / "test-smoke-e0" / deployment_run.PROFILE_PATH

    def run(name, command, *, timeout):
        assert name == "smoke-e0"
        assert command[command.index("--samples-per-dataset") + 1] == "3"
        profile.parent.mkdir(parents=True)
        profile.write_text(json.dumps({"estimates": {
            tool: {"source": "prior (montecarlo.PROBE_PRIORS)", "n": 0, "median_s": None} for tool in LIVE_TOOLS
        }}))

    with pytest.raises(RuntimeError, match="lacks positive measured warm durations"):
        deployment_run.smoke(SimpleNamespace(run=run), "tigris_gh200_colocated", tmp_path,
                             SimpleNamespace(run_id="test-smoke", resume=False),
                             {"cluster": "tigris", "fingerprint": "test", "commit": "test"})


def test_b8_smoke_uses_timed_methods_only_in_fixed_rollouts(tmp_path, monkeypatch):
    from openvlharness.parsec_vl.agentic import result_schema
    from openvlharness.parsec_vl.agentic.live_tools import LIVE_TOOLS

    monkeypatch.setattr(deployment_run, "ROOT", tmp_path)
    monkeypatch.setattr(result_schema, "validate_record", lambda row: [])
    label = "b8-smoke"
    measured = {tool: {"source": "development_profile", "n": 2, "median_s": 1} for tool in LIVE_TOOLS}

    def run(name, argv, **kwargs):
        def write(path, contents):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(contents)

        if name == "smoke-e0":
            assert argv[argv.index("--samples-per-dataset") + 1] == "3"
            write(tmp_path / f"{label}-e0" / deployment_run.PROFILE_PATH, json.dumps({"estimates": measured}))
        elif name == "smoke-plan":
            selection = argv[argv.index("--selection-note") + 1]
            index = {"split": "development", "selection": selection, "plans": [{
                "structure": deployment_run.TIGRIS_SMOKE_STRUCTURE,
                "source": {"question_id": deployment_run.TIGRIS_SMOKE_EXAMPLE},
            }]}
            write(tmp_path / label / "development-plan/index.json", json.dumps(index))
        elif name == "smoke-natural":
            assert argv[argv.index("--methods") + 1] == "B7"
            row = {"method": "B7", "status": "COMPLETED", "final_answer": "1", "official_score": 0.0}
            write(tmp_path / label / "main/E01_natural_vqa/raw_results.jsonl", json.dumps(row) + "\n")
        elif name == "smoke-fixed":
            methods = argv[argv.index("--methods") + 1].split(",")
            assert methods == ["B3", "B6R", "B7", "VTO", "B8", "B8-EarlyCommit"]
            rows = [{"method": m, "status": "COMPLETED", "final_answer": "1", "official_score": 0.0,
                     "scheduling": {"timed_mode": "VERIFIED_WAITING"} if m in ("VTO", "B8", "B8-EarlyCommit") else {}}
                    for m in methods]
            write(tmp_path / f"{label}-fixed/main/E02L_conditional_execution_live/raw_results.jsonl",
                  "".join(json.dumps(row) + "\n" for row in rows))

    deployment_run.smoke(SimpleNamespace(run=run), "two_gpu_shared", tmp_path,
                         SimpleNamespace(run_id=label, resume=False, b8_pilot=True),
                         {"cluster": "sporc", "fingerprint": "test", "commit": "test"})
    assert json.loads((tmp_path / "smoke-passed.json").read_text())["b8_pilot"] is True


@pytest.mark.parametrize("invalid", [{"n": 0}, {"median_s": 0}, {"median_s": float("inf")}, {"source": "prior"}])
def test_tigris_smoke_requires_warm_measurements_for_every_tool(invalid):
    from openvlharness.parsec_vl.agentic.live_tools import LIVE_TOOLS

    measured = {"source": "development_profile", "n": 2, "median_s": 0.25}
    estimates = {tool: measured for tool in LIVE_TOOLS}
    deployment_run.require_tigris_smoke_profile(estimates)
    estimates["OCR_Tool"] = {**measured, **invalid}
    with pytest.raises(RuntimeError, match="OCR_Tool"):
        deployment_run.require_tigris_smoke_profile(estimates)


@pytest.mark.parametrize("outcome,branch", [("ok", "ra"), ("failed", "rb")])
def test_tigris_smoke_positive_control_executes_guarded_image_actions(outcome, branch):
    from openvlharness.parsec_vl.agentic.investigations import TOOLS
    from openvlharness.parsec_vl.agentic.live_tools import run_live, satisfied
    from openvlharness.parsec_vl.agentic.replay import ReplaySettings
    from openvlharness.parsec_vl.agentic.workloads import generate_refined

    example = {"dataset": "CountQA", "question_id": deployment_run.TIGRIS_SMOKE_EXAMPLE, "row_position": 260,
               "question": "How many vents are there? Your final answer should be a single integer."}
    inv = generate_refined("grounding_counting", deployment_run.TIGRIS_SMOKE_STRUCTURE, 0, example,
                           dict.fromkeys(TOOLS, 1.0), "development profile")
    assert {action.tool for action in inv.actions} == {"Visual_Grounding_Tool", "Depth_Estimation_Tool", "Zoom_In_Tool"}
    assert not satisfied("text", SimpleNamespace(ok=True, data={"text": "  "}))

    def backend(call, memory, prepared):
        if "query" in prepared.args:
            boxes = [[100, 100, 900, 900]] if prepared.args["query"] == "object" or outcome == "ok" else []
            data = {"boxes_normalized": boxes}
        else:
            data = {"image": "artifact"}
        return SimpleNamespace(ok=True, data=data)

    capability = SimpleNamespace(prepare=lambda call, memory: SimpleNamespace(args=call.arguments), run_backend=backend)
    tools = SimpleNamespace(capabilities=dict.fromkeys(TOOLS, capability), new_memory=lambda _: None)
    settings = ReplaySettings(capacities=dict.fromkeys((action.pool for action in inv.actions), 1),
                              workers=4, per_worker_cap=1, budget_cap=3)
    for method in ("B3", "B6R", "B7"):
        _, _, policy = suite.method_config(method)
        result = run_live(inv, policy, settings, tools=tools, images={})
        assert result["status"] == "COMPLETED", (method, result["failure_reason"])
        assert result["budget_respected"] and result["measured_outcomes"]["p"] == outcome
        assert set(result["legal_evidence"]) == {"o", "p", branch}


def test_tigris_compiler_overrides_site_shim_and_verifies_both_drivers(monkeypatch):
    flags = {"-dumpfullversion": "12.3.1\n", "-dumpmachine": "aarch64-unknown-linux-gnu\n"}
    seen = []

    def version(argv, *, text, timeout):
        seen.append(tuple(argv))
        return flags[argv[1]]

    monkeypatch.setattr(deployment_run.subprocess, "check_output", version)
    monkeypatch.setenv("CC", "/tools/bin/blindfold/gcc")
    monkeypatch.setenv("CXX", "/tools/bin/blindfold/g++")
    identity = deployment_run.tigris_compiler()
    assert identity["spack_hash"] == "py4r4jm"
    assert identity["CC"] == os.environ["CC"] == str(deployment_run.TIGRIS_GCC_BIN / "gcc")
    assert identity["CXX"] == os.environ["CXX"] == str(deployment_run.TIGRIS_GCC_BIN / "g++")
    assert set(seen) == {(identity[name], flag) for name in ("CC", "CXX") for flag in flags}
    flags["-dumpmachine"] = "x86_64-pc-linux-gnu\n"
    with pytest.raises(RuntimeError, match="target: expected aarch64"):
        deployment_run.tigris_compiler()


@pytest.mark.parametrize("count", [1, 2, 3, 4, 5])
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
    third = tmp_path / "3"
    third.write_text(json.dumps({**documents[0], "allocation": {"node": "gh-03"}}))
    receipt = distributed.compare_profiles([*paths, third])
    assert receipt["passed"] and len(receipt["nodes"]) == 3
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


@pytest.mark.parametrize("name", bundle.PATCHES)
def test_recovery_rejects_changed_da3_patches(tmp_path, monkeypatch, name):
    source = ROOT / "scripts/tigris"
    target = tmp_path / "scripts/tigris"
    target.mkdir(parents=True)
    for patch_name in bundle.PATCHES:
        (target / patch_name).write_bytes((source / patch_name).read_bytes())
    monkeypatch.setattr(bundle, "REPO", tmp_path)
    bundle.validate_patches()
    (target / name).write_bytes(b"modified")
    with pytest.raises(ValueError, match=name):
        bundle.validate_patches()


@pytest.mark.parametrize("failure", [None, "extra diagnostic", "wheel digest", "installed metadata", "installed library"])
def test_cusparselt_tag_exception_is_checksum_bound(tmp_path, monkeypatch, failure):
    from zipfile import ZipFile

    exception = bundle.CUSPARSELT_TAG_EXCEPTION.copy()
    wheel = tmp_path / exception["wheel"]
    receipt = tmp_path / "receipt.json"
    lock = tmp_path / "da3.txt"
    library = tmp_path / bundle.CUSPARSELT_LIBRARY
    library.parent.mkdir(parents=True)
    library.write_bytes(b"original library")
    metadata_dir = tmp_path / bundle.CUSPARSELT_DIST_INFO
    metadata_dir.mkdir()
    with ZipFile(wheel, "w") as archive:
        for member, data in (("WHEEL", b"Tag: py3-none-manylinux2014_sbsa\n"), ("METADATA", b"Version: 0.7.1\n")):
            (metadata_dir / member).write_bytes(data)
            archive.writestr(f"{bundle.CUSPARSELT_DIST_INFO}/{member}", data)
    exception["library_sha256"] = bundle.sha256(library)
    exception["wheel_sha256"] = bundle.sha256(wheel)
    lock.write_text(f"{exception['package']}=={exception['version']} --hash=sha256:{exception['wheel_sha256']}\n")
    monkeypatch.setattr(bundle, "CUSPARSELT_TAG_EXCEPTION", exception)
    monkeypatch.setattr(bundle.platform, "machine", lambda: "aarch64")
    monkeypatch.setattr(bundle, "distribution", lambda _: SimpleNamespace(
        version=exception["version"], locate_file=tmp_path.joinpath,
    ))
    diagnostics = f"Found 1 incompatibility\n{exception['uv_warning']}\n"
    if failure == "extra diagnostic":
        diagnostics += "Another package is incompatible\n"
    monkeypatch.setattr(subprocess, "run", lambda *_, **__: subprocess.CompletedProcess([], 1, "", diagnostics))

    if failure == "extra diagnostic":
        with pytest.raises(SystemExit) as exc:
            bundle.check_installed("uv", tmp_path, lock, receipt)
        assert exc.value.code == 1
    elif failure:
        {"wheel digest": wheel, "installed metadata": metadata_dir / "METADATA",
         "installed library": library}[failure].write_bytes(b"changed")
        with pytest.raises(ValueError, match="differs"):
            bundle.check_installed("uv", tmp_path, lock, receipt)
    else:
        bundle.check_installed("uv", tmp_path, lock, receipt)
        result = json.loads(receipt.read_text())
        assert result["original_uv_diagnostic"] == diagnostics.strip()
        assert result["library_sha256"] == exception["library_sha256"]
    assert receipt.exists() is (failure is None)


@pytest.mark.parametrize("other_change", [False, True])
def test_cusparselt_sync_check_reuses_only_the_exact_reinstall(tmp_path, monkeypatch, other_change):
    exception = bundle.CUSPARSELT_TAG_EXCEPTION
    changes = [{"name": exception["package"], "version": exception["version"], "action": "reinstalled"}]
    if other_change:
        changes.append({"name": "another-package", "version": "1.0", "action": "removed"})
    monkeypatch.setattr(bundle.platform, "machine", lambda: "aarch64")
    calls = []

    def run(command, **kwargs):
        calls.append(command)
        return subprocess.CompletedProcess([], 1, json.dumps({"dry_run": True, "changes": changes}), "")

    monkeypatch.setattr(subprocess, "run", run)
    accepted = []
    monkeypatch.setattr(bundle, "check_installed", lambda *_, reuse_cusparselt: accepted.append(reuse_cusparselt))
    options = ("uv", tmp_path, tmp_path / "vllm.txt", tmp_path / "receipt.json")
    if other_change:
        with pytest.raises(SystemExit) as exc:
            bundle.sync_installed(*options, check=True)
        assert exc.value.code == 1
    else:
        bundle.sync_installed(*options, check=True)
    assert len(calls) == 1 and "--check" in calls[0]
    assert accepted == ([] if other_change else [True])


def test_tigris_cpu_readiness_checks_all_services_and_optional_export(tmp_path, monkeypatch):
    from scripts.sporc import assets

    monkeypatch.setenv("CLUSTER", "tigris")
    monkeypatch.setenv("PARSEC_SERVICE_ENVS", str(tmp_path))
    monkeypatch.delenv("RC_TIGRIS_COLMAP_SHA256", raising=False)
    monkeypatch.setattr(assets, "roots", lambda: {"hub": tmp_path / "hub"})
    monkeypatch.setattr(assets, "selected_paths", lambda _: {})
    probes = {}

    def run(cmd, *, check, timeout):
        assert check and timeout > 0
        probes[Path(cmd[0]).parent.parent.name] = cmd[2]

    monkeypatch.setattr(subprocess, "run", run)
    check_cpu(tmp_path, checksums=False)
    assert probes.keys() == SERVICE_IMPORTS.keys()
    assert "snapshots/0c351dd01ed87e9c1b53cbc748cba10e6187ff3b" in probes["vllm"]
    assert "snapshots/2a4195faa5e7914c12f2fc601d72c81caf8d2da5" in probes["vllm"]
    assert "import torch, torchvision, depth_anything_3.api" in probes["da3"]
    assert 'export(object(), "colmap", ".")' in probes["da3"]
    assert "COLMAP export requires the optional pycolmap package" in probes["da3"]
    assert "DA3 benchmarks must report a missing optional Open3D" in probes["da3"]


@pytest.mark.skipif(not os.environ.get("BITE_TEST_DA3_WHEEL"), reason="needs the staged wheel and a DA3 interpreter")
def test_patched_da3_wheel_serves_depth_and_ordered_camera_without_optional_packages(tmp_path):
    from zipfile import ZipFile

    wheel = tmp_path / "wheel"
    with ZipFile(os.environ["BITE_TEST_DA3_WHEEL"]) as archive:
        archive.extractall(wheel)
    script = """
import asyncio
import sys
from tempfile import SpooledTemporaryFile
from unittest.mock import patch

import numpy as np
from PIL import Image
from fastapi import UploadFile

from scripts.tigris.compare_da3 import HideOptionalPackages
sys.meta_path.insert(0, HideOptionalPackages())
from depth_anything_3.api import DepthAnything3

calls = []
class Model:
    def to(self, device):
        return self

    def inference(self, images, *, process_res):
        calls.append(([im.size for im in images], process_res))
        views = len(images)
        from types import SimpleNamespace
        return SimpleNamespace(depth=np.ones((views, 2, 3)),
                               intrinsics=np.tile(np.eye(3), (views, 1, 1)),
                               extrinsics=np.tile(np.eye(4)[:3], (views, 1, 1)))

with patch.object(DepthAnything3, "from_pretrained", return_value=Model()):
    from openvlharness.services.tools.depth_estimation import server

def image(size):
    buf = SpooledTemporaryFile(max_size=1024 * 1024)
    Image.new("RGB", size).save(buf, format="PNG")
    buf.seek(0)
    return UploadFile(buf, filename="image.png")

depth = asyncio.run(server.depth(image((19, 31)), colormap="inferno"))
pose = asyncio.run(server.pose([image((18, 24)), image((32, 25))]))
assert depth["depth_shape"] == [2, 3] and depth["depth_map_base64"]
assert pose["num_images"] == 2 and pose["image_sizes"] == [[24, 18], [25, 32]]
assert calls == [([(19, 31)], 31), ([(18, 24), (32, 25)], 32)]
assert {"open3d", "pycolmap"}.isdisjoint(sys.modules)
from depth_anything_3.utils.export import export
try:
    export(object(), "colmap", ".")
except RuntimeError as exc:
    assert "optional pycolmap package" in str(exc)
else:
    raise AssertionError("COLMAP unexpectedly ran")
try:
    import depth_anything_3.bench
except RuntimeError as exc:
    assert "optional Open3D package" in str(exc)
else:
    raise AssertionError("DA3 benchmark unexpectedly loaded")
"""
    subprocess.run(
        [os.environ.get("BITE_TEST_DA3_PYTHON", sys.executable), "-u", "-c", script],
        check=True, cwd=ROOT, timeout=60,
        env={**os.environ, "PYTHONPATH": f"{wheel}:{ROOT}", "CUDA_VISIBLE_DEVICES": "",
             "MPLCONFIGDIR": str(tmp_path / "matplotlib"), "HF_HUB_OFFLINE": "1",
             "DEPTH_ESTIMATION_DEVICE": "cpu", "OMP_NUM_THREADS": "2", "OPENBLAS_NUM_THREADS": "2"},
    )
