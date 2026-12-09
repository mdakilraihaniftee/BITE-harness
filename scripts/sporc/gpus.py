"""Resolve service slots against Slurm's CUDA mask and check the CUDA runtimes."""

import ctypes
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEVICE_ID = re.compile(r"(?:0|[1-9][0-9]*|GPU-[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12})")
GPU_TARGETS = {"sporc": ((2, 4), "A100", [8, 0]), "tigris": ((1,), "GH200", [9, 0])}
TORCH_PROBE = """
import ctypes, json, os, torch
out = []
for i in range(torch.cuda.device_count()):
    device = torch.device('cuda', i)
    x = torch.ones((64, 64), device=device, dtype=torch.bfloat16)
    assert (x @ x).float().sum().item() == 64 ** 3
    torch.cuda.synchronize(i)
    props = torch.cuda.get_device_properties(i)
    out.append(dict(name=props.name, memory=props.total_memory, capability=[props.major, props.minor]))
report = dict(torch=torch.__version__, cuda=torch.version.cuda, devices=out)
if os.environ.get("CLUSTER") == "tigris":
    from scripts.sporc.gpus import probe_cusparselt

    runtime = ctypes.CDLL("libcudart.so.12")
    version = ctypes.c_int()
    code = runtime.cudaRuntimeGetVersion(ctypes.byref(version))
    if code:
        raise RuntimeError(f"Cannot query loaded CUDA runtime: error {code}")
    report["cuda_runtime_api"] = version.value
    report["torch_cxx11_abi"] = torch.compiled_with_cxx11_abi()
    report["cusparselt"] = probe_cusparselt()
print(json.dumps(report))
"""


def probe_cusparselt() -> dict:
    from importlib.metadata import distribution

    from scripts.tigris.bundle import CUSPARSELT_LIBRARY, CUSPARSELT_TAG_EXCEPTION

    package = distribution(CUSPARSELT_TAG_EXCEPTION["package"])
    if package.version != CUSPARSELT_TAG_EXCEPTION["version"]:
        raise RuntimeError(f"Unexpected cuSPARSELt package version {package.version}")
    path = package.locate_file(CUSPARSELT_LIBRARY)
    library = ctypes.CDLL(str(path))
    # The pinned 0.7.1 header declares a 1024-byte opaque handle.
    handle = (ctypes.c_uint64 * 128)()
    version = ctypes.c_int()
    library.cusparseLtInit.argtypes = (ctypes.c_void_p,)
    library.cusparseLtGetVersion.argtypes = (ctypes.c_void_p, ctypes.POINTER(ctypes.c_int))
    library.cusparseLtDestroy.argtypes = (ctypes.c_void_p,)
    status = library.cusparseLtInit(handle)
    if status:
        raise RuntimeError(f"cuSPARSELt initialization failed with status {status}")
    status = library.cusparseLtGetVersion(handle, ctypes.byref(version))
    destroyed = library.cusparseLtDestroy(handle)
    if status or destroyed:
        raise RuntimeError(f"cuSPARSELt version query status {status}, destroy status {destroyed}")
    return {"library": str(path), "runtime_version": version.value}


def allocation(mask: str | None, expected: int, *, cluster: str = "sporc") -> tuple[str, ...]:
    devices = tuple((mask or "").split(","))
    if expected not in GPU_TARGETS[cluster][0] or len(devices) != expected:
        raise ValueError(f"Expected an explicit Slurm CUDA mask for {expected} GPUs, got {mask!r}")
    if any(not DEVICE_ID.fullmatch(device) for device in devices) or len(set(devices)) != expected:
        raise ValueError(f"Invalid or duplicate entries in Slurm CUDA mask {mask!r}")
    return devices


def job_allocation() -> tuple[str, ...]:
    if not os.environ.get("SLURM_JOB_ID") or os.environ.get("SLURM_JOB_NUM_NODES") != "1":
        raise ValueError("A one-node Slurm allocation is required")
    return allocation(os.environ.get("CUDA_VISIBLE_DEVICES"), int(os.environ["RC_EXPECTED_GPUS"]),
                      cluster=os.environ.get("CLUSTER", "sporc"))


def device_at(devices: tuple[str, ...], slot: int) -> str:
    if not 0 <= slot < len(devices):
        raise ValueError(f"Logical GPU {slot} is outside mask {devices}")
    return devices[slot]


def cuda_uuids() -> list[str]:
    from uuid import UUID

    driver = ctypes.CDLL("libcuda.so.1")

    def check(code):
        if code:
            raise RuntimeError(f"CUDA driver error {code}")

    count = ctypes.c_int()
    check(driver.cuInit(0))
    check(driver.cuDeviceGetCount(ctypes.byref(count)))
    uuids = []
    for slot in range(count.value):
        device = ctypes.c_int()
        raw = (ctypes.c_ubyte * 16)()
        check(driver.cuDeviceGet(ctypes.byref(device), slot))
        check(driver.cuDeviceGetUuid(ctypes.byref(raw), device))
        uuids.append(f"GPU-{UUID(bytes=bytes(raw))}")
    return uuids


def compute_apps() -> list[tuple[int, str]]:
    raw = subprocess.check_output(
        ["nvidia-smi", "--query-compute-apps=pid,gpu_uuid", "--format=csv,noheader,nounits"],
        text=True, timeout=20,
    )
    rows = []
    for line in raw.splitlines():
        pid, uuid = (field.strip() for field in line.split(","))
        rows.append((int(pid), uuid))
    return rows


def probe(devices: tuple[str, ...]) -> dict:
    model = GPU_TARGETS[os.environ.get("CLUSTER", "sporc")][1]
    uuids = cuda_uuids()
    if len(uuids) != len(devices) or len(set(uuids)) != len(devices):
        raise RuntimeError(f"Slurm mask {devices} resolves to CUDA devices {uuids}")
    for slot, token in enumerate(devices):
        result = subprocess.check_output(
            [sys.executable, __file__, "uuids"],
            env={**os.environ, "CUDA_VISIBLE_DEVICES": token}, text=True, timeout=30,
        )
        if json.loads(result) != [uuids[slot]]:
            raise RuntimeError(f"Mask token {token} does not resolve to allocation slot {slot}")
    gpu_rows = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=index,uuid,name,memory.total,driver_version",
         "--format=csv,noheader,nounits"], text=True, timeout=30,
    )
    gpu_info = {}
    for line in gpu_rows.splitlines():
        index, gpu_uuid, name, mib, driver = (col.strip() for col in line.split(","))
        gpu_info[gpu_uuid] = {"physical_index": int(index), "name": name, "memory_mib": int(mib), "driver": driver}
    mapping = []
    for slot, gpu_uuid in enumerate(uuids):
        info = gpu_info[gpu_uuid]
        if model not in info["name"]:
            raise RuntimeError(f"Expected {model} for slot {slot}, observed {info['name']}")
        mapping.append({**info, "slot": slot, "mask_token": devices[slot], "uuid": gpu_uuid})
    if occupied := [(pid, uuid) for pid, uuid in compute_apps() if uuid in uuids]:
        raise RuntimeError(f"Allocated GPUs already contain compute processes: {occupied}")
    return {"mapping": mapping, "slurm_gres": os.environ.get("SLURM_STEP_GPUS") or os.environ.get("SLURM_JOB_GPUS")}


def torch_probes(devices: tuple[str, ...]) -> dict:
    _, model, capability = GPU_TARGETS[os.environ.get("CLUSTER", "sporc")]
    root = Path(os.environ["PARSEC_SERVICE_ENVS"])
    out = {}
    for component in ("vllm", "sam3", "da3"):
        raw = subprocess.check_output(
            [str(root / component / "bin/python"), "-c", TORCH_PROBE], text=True, timeout=180,
        )
        out[component] = json.loads(raw)
        observed = out[component]["devices"]
        if len(observed) != len(devices) or any(d["capability"] != capability for d in observed):
            raise RuntimeError(f"{component} did not run CUDA computation on the expected {model} devices")
    return out


if __name__ == "__main__":
    if sys.argv[1] == "uuids":
        print(json.dumps(cuda_uuids()))
    elif sys.argv[1] == "device":
        print(device_at(job_allocation(), int(sys.argv[2])))
    else:
        raise SystemExit("Usage: gpus.py uuids | device LOGICAL_INDEX")
