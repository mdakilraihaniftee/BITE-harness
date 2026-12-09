"""Collect node-local TIGRIS ABI evidence from the interpreter used for setup or smoke."""

import argparse
import ctypes
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import sysconfig
from pathlib import Path

LIBRARIES = (
    "libstdc++.so.6", "libgcc_s.so.1", "libGL.so.1", "libEGL.so.1", "libX11.so.6",
    "libglib-2.0.so.0", "libgthread-2.0.so.0", "libcuda.so.1", "libnvidia-ml.so.1",
    "libibverbs.so.1", "libfabric.so.1", "libmlx5.so.1", "libmpi.so.40", "libucp.so.0",
    "libucs.so.0", "libpmix.so.2",
)


def command(*argv):
    if not shutil.which(argv[0]):
        return None
    result = subprocess.run(argv, check=False, capture_output=True, text=True, timeout=15)
    return result.stdout.strip() or result.stderr.strip()


def collect(*, gpu=False):
    libc = os.confstr("CS_GNU_LIBC_VERSION")
    libraries = {}
    for name in LIBRARIES:
        try:
            ctypes.CDLL(name)
        except OSError as exc:
            libraries[name] = {"loadable": False, "detail": str(exc)}
        else:
            libraries[name] = {"loadable": True}
    mapped = {line.split()[-1] for line in Path("/proc/self/maps").read_text().splitlines()}
    cpp = next((name for name in sorted(mapped) if Path(name).name.startswith("libstdc++.so.6")), None)
    versions = command("readelf", "--version-info", cpp) if cpp else ""
    try:
        from packaging.tags import sys_tags
    except ImportError:
        tags = None
    else:
        tags = [str(tag) for tag in sys_tags()]
    report = {
        "node": socket.gethostname(),
        "job_id": os.environ.get("SLURM_JOB_ID"),
        "architecture": platform.machine(),
        "libc": libc,
        "python": platform.python_version(),
        "soabi": sysconfig.get_config_var("SOABI"),
        "wheel_tags": tags,
        "libstdc++": {"path": cpp, "symbols": sorted(set(re.findall(r"(?:GLIBCXX|CXXABI)_[\d.]+", versions or "")))},
        "libraries": libraries,
        "compilers": {tool: command(tool, "--version") for tool in ("cc", "c++", "nvcc", "ninja")},
        "cuda_development": {
            str(path): (path / "include/cuda.h").is_file()
            for path in {Path("/usr/local/cuda"), Path(os.environ.get("CUDA_HOME", "/usr/local/cuda"))}
        },
    }
    if gpu:
        report["nvidia_smi"] = command(
            "nvidia-smi", "--query-gpu=uuid,name,driver_version,memory.total,compute_cap", "--format=csv,noheader",
        )
        report["cuda_driver_api"] = None
        if libraries["libcuda.so.1"]["loadable"]:
            driver = ctypes.CDLL("libcuda.so.1")
            driver_version = ctypes.c_int()
            if driver.cuInit(0) == 0 and driver.cuDriverGetVersion(ctypes.byref(driver_version)) == 0:
                report["cuda_driver_api"] = driver_version.value
    return report


def check_cpu_abi(report):
    if report["architecture"] != "aarch64" or report["python"] != "3.11.18":
        raise RuntimeError("TIGRIS recovery requires native ARM64 CPython 3.11.18")
    if not report["soabi"] or not report["soabi"].startswith("cpython-311-aarch64"):
        raise RuntimeError(f"Unexpected CPython ABI: {report['soabi']}")
    if tuple(map(int, report["libc"].split()[-1].split("."))) < (2, 34):
        raise RuntimeError(f"TIGRIS recovery requires glibc 2.34 or newer: {report['libc']}")
    if not report["wheel_tags"] or "cp311-cp311-manylinux_2_34_aarch64" not in report["wheel_tags"]:
        raise RuntimeError("Native wheel tags did not include CPython 3.11 manylinux_2_34 AArch64")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-cpu", action="store_true")
    parser.add_argument("--gpu", action="store_true")
    args = parser.parse_args()
    report = collect(gpu=args.gpu)
    json.dump(report, sys.stdout, indent=2)
    print()
    if args.check_cpu:
        check_cpu_abi(report)


if __name__ == "__main__":
    main()
