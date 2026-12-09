"""Assemble and verify the TIGRIS recovery delta against the original bundle."""

import argparse
import hashlib
import json
import platform
import re
import subprocess
import sys
from importlib.metadata import distribution
from pathlib import Path
from zipfile import ZipFile

REPO = Path(__file__).resolve().parents[2]
BASE_SHA256 = "c12c6158dee4430aa76d336a791b20269baf8c0e840cbc7b121c192fda2c83e2"
DA3_REVISION = "3d835ec1a5802d64a8b8b15f817a1ab54809bfe4"
SAM3_REVISION = "2345a4ad109ac29c569da749c91d84f10dc08c40"
DA3_WHEEL = "depth_anything_3-0.0.0-py3-none-any.whl"
VLLM_WHEEL = "vllm-0.18.1-cp38-abi3-manylinux_2_31_aarch64.whl"
VLLM_SHA256 = "7e9e16639114760919ca86b74e8ac4be78e2593cd44ff387477e000a25ab5569"
CUSPARSELT_LIBRARY = "nvidia/cusparselt/lib/libcusparseLt.so.0"
CUSPARSELT_DIST_INFO = "nvidia_cusparselt_cu12-0.7.1.dist-info"
CUSPARSELT_TAG_EXCEPTION = {
    "package": "nvidia-cusparselt-cu12",
    "version": "0.7.1",
    "wheel": "nvidia_cusparselt_cu12-0.7.1-py3-none-manylinux2014_aarch64.whl",
    "wheel_sha256": "8878dce784d0fac90131b6817b607e803c36e629ba34dc5b433471382196b6a5",
    "filename_tag": "py3-none-manylinux2014_aarch64",
    "internal_tag": "py3-none-manylinux2014_sbsa",
    "library_sha256": "2c677e678d1955a6dedd66274dfe4cc0f930fea6421f1b8a5ec08cbb1ea18b17",
    "library_build_id": "8ee981059e109c51bd0237483e489caeec9f70e7",
    "uv_warning": "The package `nvidia-cusparselt-cu12` was built for a different platform",
}
PATCHES = {
    "da3-3d835ec-lazy-colmap.patch": "bc055cc0c9682a61331f74b4f67330320c872b25d86149b701b97ab337a61eae",
    "da3-3d835ec-optional-open3d.patch": "f563a7b7afd234acfd50e74f4aba1aed78ab1216f797a4b35a4e548aadbdfb5d",
}
TORCH = {"torch": "2.10.0+cu129", "torchvision": "0.25.0+cu129", "torchaudio": "2.10.0+cu129"}
COMPONENTS = ("vllm", "sam3", "da3", "ortools")
RECOVERY_SCRIPTS = ("recover.sh", "install.sh", "bundle.py", "platform_probe.py", "build_da3.sh")
LOCK_LINE = re.compile(r"([a-z0-9-]+)==(\S+) --hash=sha256:([0-9a-f]{64})")
MANIFEST_LINE = re.compile(r"([0-9a-f]{64})  ((?:[a-zA-Z0-9_.+-]+/)*[a-zA-Z0-9_.+-]+)")


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_json(path):
    return json.loads(path.read_text())


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def manifest(root, expected):
    path = root / "SHA256SUMS"
    require(sha256(path) == expected, f"Unexpected manifest digest at {path}")
    entries = {}
    for line in path.read_text().splitlines():
        match = MANIFEST_LINE.fullmatch(line)
        require(match, f"Malformed entry in {path}: {line}")
        digest, name = match.groups()
        require(name not in entries and not {"..", "."} & set(Path(name).parts), f"Invalid manifest path: {name}")
        entries[name] = digest
    return entries


def verify_files(directory, entries):
    for name, digest in entries.items():
        path = directory / name
        require(path.is_file() and not path.is_symlink() and sha256(path) == digest, f"Changed artifact: {path}")


def read_lock(path):
    pins = {}
    for line in path.read_text().splitlines():
        match = LOCK_LINE.fullmatch(line)
        require(match, f"Invalid hashed requirement in {path}: {line}")
        name, version, digest = match.groups()
        require(name not in pins, f"Duplicate distribution in {path}: {name}")
        pins[name] = (version, digest)
    return pins


def check_installed(uv, wheelhouse, lock, receipt, *, reuse_cusparselt=False):
    result = subprocess.run(
        [uv, "--color", "never", "--quiet", "pip", "check", "--no-config", "--offline",
         "--python", sys.executable],
        check=False, capture_output=True, text=True,
    )
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    if result.returncode == 0:
        require(not reuse_cusparselt, "Cannot skip the cuSPARSELt reinstall without its exact uv warning")
        return

    exception = CUSPARSELT_TAG_EXCEPTION
    warning = exception["uv_warning"]
    if (result.returncode != 1 or result.stdout or result.stderr.splitlines() != ["Found 1 incompatibility", warning]
            or sys.platform != "linux" or platform.machine() != "aarch64"):
        raise SystemExit(result.returncode)

    name, version = exception["package"], exception["version"]
    require(read_lock(lock).get(name) == (version, exception["wheel_sha256"]), "cuSPARSELt exception pin differs")
    wheel = wheelhouse / exception["wheel"]
    require(sha256(wheel) == exception["wheel_sha256"], "cuSPARSELt exception wheel digest differs")
    installed = distribution(name)
    require(installed.version == version, "Installed cuSPARSELt version differs")
    with ZipFile(wheel) as archive:
        for filename in ("WHEEL", "METADATA"):
            member = f"{CUSPARSELT_DIST_INFO}/{filename}"
            require(installed.locate_file(member).read_bytes() == archive.read(member),
                    f"Installed cuSPARSELt {filename} differs from the verified wheel")
    library = installed.locate_file(CUSPARSELT_LIBRARY)
    require(sha256(library) == exception["library_sha256"], "Installed cuSPARSELt library digest differs")
    write_json(receipt, {
        **exception,
        "decision": "accepted NVIDIA SBSA wheel metadata defect on ARM64 Linux",
        "installed_library": str(library),
        "original_uv_diagnostic": result.stderr.strip(),
        "skipped_same_version_reinstall": reuse_cusparselt,
    })


def sync_installed(uv, wheelhouse, lock, receipt, *, check=False):
    command = [uv, "pip", "sync", "--strict", "--require-hashes", "--no-config", "--offline", "--no-index",
               "--find-links", wheelhouse, "--python", sys.executable]
    if lock.stem == "da3" and not check:
        command += ["--reinstall-package", "depth-anything-3"]
    plan = subprocess.run([*command, "--quiet", "--color", "never", "--check", "--output-format", "json", lock],
                          check=False, capture_output=True, text=True)
    reuse_cusparselt = False
    if plan.returncode:
        try:
            report = json.loads(plan.stdout)
            changes = report.get("changes") if report.get("dry_run") is True else None
        except (ValueError, AttributeError):
            changes = None
        exception = CUSPARSELT_TAG_EXCEPTION
        reuse_cusparselt = (
            plan.returncode == 1 and not plan.stderr and sys.platform == "linux" and platform.machine() == "aarch64"
            and changes == [{"name": exception["package"], "version": exception["version"], "action": "reinstalled"}]
        )
        if not reuse_cusparselt:
            if check or plan.returncode != 1 or not isinstance(changes, list) or not changes:
                sys.stdout.write(plan.stdout)
                sys.stderr.write(plan.stderr)
                raise SystemExit(plan.returncode)
            subprocess.run([*command, lock], check=True)
    check_installed(uv, wheelhouse, lock, receipt, reuse_cusparselt=reuse_cusparselt)


def validate_patches():
    for name, digest in PATCHES.items():
        require(sha256(REPO / "scripts/tigris" / name) == digest, f"Unexpected DA3 patch digest: {name}")


def da3_receipt(wheels):
    validate_patches()
    write_json(wheels.parent / "da3-build.json", {
        "source_revision": DA3_REVISION,
        "patches": PATCHES,
        "wheel": DA3_WHEEL,
        "sha256": sha256(wheels / DA3_WHEEL),
    })


def cuda_pins(delta):
    candidates = load_json(delta / "cuda-artifacts.json")
    pins = {}
    for artifact in candidates:
        name, version, filename = (artifact[key] for key in ("package", "version", "filename"))
        digest = artifact["digests"]["sha256"]
        require(name not in pins and (name in TORCH or name.endswith("-cu12")), f"Unexpected CUDA artifact: {name}")
        require(Path(filename).name == filename and filename.endswith("_aarch64.whl"), f"Unexpected wheel: {filename}")
        require(sha256(delta / "wheels" / filename) == digest, f"Published checksum mismatch: {filename}")
        pins[name] = (version, digest)
    require(all(pins.get(name, (None,))[0] == version for name, version in TORCH.items()), "CUDA 12.9 trio is incomplete")
    return pins


def expected_locks(base, delta, cuda):
    build = load_json(delta / "da3-build.json")
    require(build["source_revision"] == DA3_REVISION and build["patches"] == PATCHES, "Unexpected DA3 build inputs")
    da3_digest = sha256(delta / "wheels" / DA3_WHEEL)
    require(build["wheel"] == DA3_WHEEL and build["sha256"] == da3_digest, "Unexpected DA3 build digest")

    locks = {component: read_lock(base / "locks" / f"{component}.txt") for component in COMPONENTS}
    locks["vllm"].update(cuda)
    require(locks["vllm"]["vllm"] == ("0.18.1", VLLM_SHA256), "Unexpected vLLM release wheel")
    del locks["da3"]["open3d"]
    require("pycolmap" not in locks["da3"], "PyCOLMAP entered the TIGRIS DA3 lock")
    locks["da3"]["depth-anything-3"] = ("0.0.0", da3_digest)
    return locks


def stage(base, delta):
    validate_patches()
    manifest(base, BASE_SHA256)
    locks = expected_locks(base, delta, cuda_pins(delta))
    (delta / "locks").mkdir(exist_ok=True)
    for component, pins in locks.items():
        (delta / "locks" / f"{component}.txt").write_text("".join(
            f"{name}=={version} --hash=sha256:{digest}\n" for name, (version, digest) in sorted(pins.items())
        ))
    recovery = REPO / "scripts/tigris"
    (delta / "recover.sh").write_bytes((recovery / "recover.sh").read_bytes())
    write_json(delta / "compatibility.json", {
        "platform": "aarch64-manylinux_2_34",
        "python": "3.11.18",
        "base_manifest_sha256": BASE_SHA256,
        "da3_revision": DA3_REVISION,
        "sam3_revision": SAM3_REVISION,
        "vllm_release_build_cuda": "12.9.1",
        "vllm_wheel_sha256": VLLM_SHA256,
        "torch": TORCH,
        "wheel_tag_exception": CUSPARSELT_TAG_EXCEPTION,
        "driver_validation": "pending TIGRIS GH200 smoke",
        "scripts_sha256": {name: sha256(recovery / name) for name in RECOVERY_SCRIPTS},
    })
    entries = [delta / name for name in ("compatibility.json", "cuda-artifacts.json", "da3-build.json", "recover.sh")]
    entries += sorted((delta / "locks").glob("*.txt"))
    entries += sorted((delta / "wheels").glob("*.whl"))
    (delta / "SHA256SUMS").write_text("".join(
        f"{sha256(path)}  {path.relative_to(delta)}\n" for path in entries
    ))
    print(sha256(delta / "SHA256SUMS"))


def verify(base, delta, delta_digest, wheelhouse):
    validate_patches()
    base_entries = manifest(base, BASE_SHA256)
    delta_entries = manifest(delta, delta_digest)
    verify_files(base, base_entries)
    verify_files(delta, delta_entries)
    required = {"compatibility.json", "cuda-artifacts.json", "da3-build.json", "recover.sh"}
    required.update(f"locks/{component}.txt" for component in COMPONENTS)
    require(required <= delta_entries.keys(), "Incomplete delta manifest")
    compatibility = load_json(delta / "compatibility.json")
    require(compatibility["base_manifest_sha256"] == BASE_SHA256 and compatibility["torch"] == TORCH
            and compatibility["vllm_release_build_cuda"] == "12.9.1"
            and compatibility["da3_revision"] == DA3_REVISION and compatibility["sam3_revision"] == SAM3_REVISION,
            "Unexpected compatibility receipt")
    require(compatibility["wheel_tag_exception"] == CUSPARSELT_TAG_EXCEPTION, "Unexpected wheel tag exception")
    scripts = {name: sha256(REPO / "scripts/tigris" / name) for name in RECOVERY_SCRIPTS}
    require(compatibility["scripts_sha256"] == scripts and delta_entries["recover.sh"] == scripts["recover.sh"],
            "The recovery delta was prepared for different deployment scripts")
    expected = expected_locks(base, delta, cuda_pins(delta))
    wheels = {
        digest: root / name
        for root, entries in ((base, base_entries), (delta, delta_entries))
        for name, digest in entries.items() if name.startswith("wheels/") and name.endswith(".whl")
    }
    selected = {}
    for component, pins in expected.items():
        require(read_lock(delta / "locks" / f"{component}.txt") == pins, f"Changed {component} lock")
        for _, digest in pins.values():
            require(digest in wheels, f"Missing artifact {digest} for {component}")
            path = wheels[digest]
            require(path.name not in selected or selected[path.name] == path, f"Conflicting wheel name: {path.name}")
            selected[path.name] = path
    wheelhouse.mkdir()
    for name, path in selected.items():
        (wheelhouse / name).symlink_to(path)
    return {"delta_sha256": delta_digest, "base_sha256": BASE_SHA256,
            "effective_packages": {name: len(pins) for name, pins in expected.items()},
            "selected_wheels": len(selected), "verified_manifest_entries": len(base_entries) + len(delta_entries)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("check-patches")
    actions.add_parser("da3-receipt").add_argument("wheels", type=Path)
    sync = actions.add_parser("sync-installed")
    sync.add_argument("uv")
    for name in ("wheelhouse", "lock", "receipt"):
        sync.add_argument(name, type=Path)
    sync.add_argument("--check", action="store_true")
    for action in ("stage", "verify"):
        command = actions.add_parser(action)
        command.add_argument("base", type=Path)
        command.add_argument("delta", type=Path)
        if action == "verify":
            command.add_argument("delta_digest")
            command.add_argument("wheelhouse", type=Path)
    args = parser.parse_args()
    if args.action == "check-patches":
        validate_patches()
    elif args.action == "da3-receipt":
        da3_receipt(args.wheels)
    elif args.action == "stage":
        stage(args.base.resolve(), args.delta.resolve())
    elif args.action == "sync-installed":
        sync_installed(args.uv, args.wheelhouse, args.lock, args.receipt, check=args.check)
    else:
        print(json.dumps(verify(args.base.resolve(), args.delta.resolve(), args.delta_digest, args.wheelhouse), indent=2))


if __name__ == "__main__":
    main()
