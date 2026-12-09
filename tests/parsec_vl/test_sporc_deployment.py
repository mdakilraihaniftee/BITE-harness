"""CPU coverage for SPORC allocation mapping, isolation, and resume provenance."""

import json
import os
import signal
import subprocess
import sys
from pathlib import Path

import pytest

from openvlharness.parsec_vl.agentic import services
from openvlharness.parsec_vl.agentic.checkpoints import Checkpoint, ReuseIndex
from openvlharness.parsec_vl.agentic.run_identity import (
    profile_fingerprint,
    profile_hardware_error,
)
from scripts.sporc.gpus import allocation, device_at
from scripts.sporc.supervisor import Supervisor, process_group


@pytest.mark.parametrize("mask, expected", [
    ("7,1,12,4", ("7", "1", "12", "4")),
    ("GPU-aaaabbbb-cccc-dddd-eeee-111111111111,GPU-11112222-3333-4444-5555-666666666666",
     ("GPU-aaaabbbb-cccc-dddd-eeee-111111111111", "GPU-11112222-3333-4444-5555-666666666666")),
])
def test_map_exact_slurm_tokens(mask, expected):
    devices = allocation(mask, len(expected))
    assert tuple(device_at(devices, n) for n in range(len(expected))) == expected
    with pytest.raises(ValueError, match="outside"):
        device_at(devices, -1)
    with pytest.raises(ValueError, match="outside"):
        device_at(devices, len(expected))


@pytest.mark.parametrize("mask", [None, "", "1,1", "1,none", "1,2,", "1", "1,2,3,4", "7, 3"])
def test_reject_ambiguous_slurm_mask(mask):
    with pytest.raises(ValueError):
        allocation(mask, 2)


def test_service_launcher_narrows_mask_on_slurm(tmp_path, monkeypatch):
    root = Path(services.REPO)
    main = Path(sys.prefix)
    service_root = tmp_path / "services"
    python = service_root / "vllm" / "bin" / "python"
    python.parent.mkdir(parents=True)
    python.write_text('#!/bin/bash\nprintf "%s\\n" "$CUDA_VISIBLE_DEVICES"\n')
    python.chmod(0o755)
    monkeypatch.chdir(root)
    env = {**os.environ, "PARSEC_MAIN_ENV": str(main), "PARSEC_SERVICE_ENVS": str(service_root),
           "VIRTUAL_ENV": str(main), "PATH": f"{main}/bin:{os.environ['PATH']}",
           "PARSEC_SPORC": "1", "PARSEC_SPORC_RUNTIME": str(tmp_path),
           "SLURM_JOB_ID": "42", "SLURM_JOB_NUM_NODES": "1", "RC_EXPECTED_GPUS": "4",
           "CUDA_VISIBLE_DEVICES": "6,1,8,3", "PARSEC_SERVICE_GPU": "2", "QWEN_GPUS": "0"}
    result = subprocess.run(["bash", "scripts/service.sh", "qwen"], env=env, text=True,
                            capture_output=True, check=True, timeout=10)
    assert result.stdout.strip() == "8"


def test_job_clients_are_given_only_their_endpoint(tmp_path, monkeypatch):
    monkeypatch.setenv("PARSEC_SPORC", "1")
    monkeypatch.setenv("PARSEC_SPORC_RUNTIME", str(tmp_path))
    cfg = services.load()
    env = tmp_path / "replica_B.env"
    env.write_text("MODEL_BASE_URL=http://127.0.0.1:35001/v1\nPARSEC_TOOL_ROUTER_URL=http://127.0.0.1:35002\n")
    assert services.replica_env(cfg, "B")["MODEL_BASE_URL"] == "http://127.0.0.1:35001/v1"
    with pytest.raises(RuntimeError, match="Missing job endpoints"):
        services.replica_env(cfg, "A")


def test_hardware_profile_matches_only_equivalent_allocations(tmp_path, monkeypatch):
    path = tmp_path / "hardware.json"
    path.write_text(json.dumps({"fingerprint": "a100-cu128", "node": "first"}))
    monkeypatch.setenv("PARSEC_SPORC_HARDWARE", str(path))
    actual = {"estimates": {"tool": {"median_s": 1}}, "hardware": {"fingerprint": "a100-cu128", "node": "second"}}
    legacy = {"estimates": actual["estimates"]}
    assert profile_hardware_error(actual) is None
    assert "no compatible SPORC" in profile_hardware_error(legacy)
    assert profile_fingerprint(actual) != profile_fingerprint(legacy)
    changed = {**actual, "hardware": {"fingerprint": "a100-other-driver"}}
    assert profile_hardware_error(changed)
    assert profile_fingerprint(actual) != profile_fingerprint(changed)
    monkeypatch.delenv("PARSEC_SPORC_HARDWARE")
    assert profile_hardware_error(legacy) is None
    assert profile_hardware_error(actual)


def test_supervisor_refuses_foreign_listener_and_cleans_its_own_group(tmp_path, monkeypatch):
    foreign = subprocess.Popen(["sleep", "60"], start_new_session=True)
    try:
        with Supervisor(tmp_path, tmp_path, [], {}) as sup:
            child = sup.spawn("test-service", ["sleep", "60"], os.environ)
            sup.service_processes["test-service"] = (child, 8123, None)
            monkeypatch.setattr(services, "listeners", lambda: {8123: {"pid": foreign.pid}})
            with pytest.raises(RuntimeError, match="outside"):
                sup.wait_ready(["test-service"])
        assert child.poll() == -signal.SIGTERM
        assert not process_group(child.pid)
        assert foreign.poll() is None
        assert json.loads((tmp_path / "cleanup.json").read_text())["remaining_processes"] == {}
    finally:
        foreign.terminate()
        foreign.wait(timeout=5)


def test_supervisor_interrupts_campaign_child_and_reaps_it(tmp_path):
    with Supervisor(tmp_path, tmp_path, [], {}) as sup:
        child = sup.spawn("campaign", ["sleep", "60"], os.environ)
        sup.mark_interrupted(signal.SIGUSR1, None)
        with pytest.raises(InterruptedError, match="SIGUSR1"):
            sup.wait([child])
    assert child.poll() == -signal.SIGINT


def test_reuse_consults_explicit_source_and_ignores_infrastructure_failures(tmp_path):
    source = tmp_path / "main"
    target = tmp_path / "supplement"
    result = source / "main" / "experiment" / "raw_results.jsonl"
    result.parent.mkdir(parents=True)
    rows = [
        {"run_id": "main", "rollout_fingerprint": "same-profile", "status": "COMPLETED"},
        {"run_id": "main", "rollout_fingerprint": "failed", "status": "MISSING_DEPENDENCY"},
    ]
    result.write_text("".join(json.dumps(row) + "\n" for row in rows))
    assert ReuseIndex(target).find("same-profile") is None
    reuse = ReuseIndex(target, source=source)
    assert reuse.find("same-profile") == rows[0]
    assert reuse.find("failed") is None
    assert reuse.find("other-profile") is None


def test_resume_retries_infrastructure_failures_without_discarding_records(tmp_path):
    cp = Checkpoint(tmp_path, "config", resume=False, identity={})
    cp.record({"rollout_key": "gpu-failure", "status": "TOOL_ERROR", "failure_class": "CUDA_OOM"})
    cp.record({"rollout_key": "scientific-result", "status": "BUDGET_EXHAUSTED"})
    cp.close("INTERRUPTED")

    resumed = Checkpoint(tmp_path, "config", resume=True, identity={})
    assert not resumed.completed("gpu-failure")
    assert resumed.completed("scientific-result")
    resumed.record({"rollout_key": "gpu-failure", "status": "COMPLETED"})
    assert resumed.completed("gpu-failure")
    assert len(resumed.results.read_text().splitlines()) == 3
