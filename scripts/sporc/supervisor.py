"""Job-local service startup, endpoint ownership, telemetry and cleanup."""

import base64
import json
import os
import signal
import socket
import subprocess
import sys
import time
from contextlib import ExitStack
from pathlib import Path

from openvlharness.parsec_vl.agentic import services
from openvlharness.parsec_vl.agentic.checkpoints import atomic_write_json
from openvlharness.parsec_vl.agentic.run_identity import REPO, utc_now
from scripts.sporc import assets
from scripts.sporc.gpus import compute_apps

AGENT_CONFIG = "configs/parsec_vl/experiments/agent_local_tools.yaml"
ROLES = ("sam3", "depth", "ocr", "qwen", "router")


def process_group(leader: int) -> set[int]:
    """List processes in a session we created, including descendants of an exited leader."""
    members = set()
    for path in Path("/proc").iterdir():
        if not path.name.isdecimal():
            continue
        try:
            pid = int(path.name)
            if path.stat().st_uid == os.getuid() and os.getsid(pid) == leader and os.getpgid(pid) == leader:
                members.add(pid)
        except (ProcessLookupError, FileNotFoundError, PermissionError):
            continue
    return members


def signal_group(leader: int, sig: int) -> None:
    if process_group(leader):
        try:
            os.killpg(leader, sig)
        except ProcessLookupError:
            pass


def loaded_cuda_libraries(pid: int) -> list[str]:
    prefixes = ("libcuda", "libcublas", "libcudnn", "libcufft", "libcufile", "libcurand", "libcusolver",
                "libcusparse", "libnccl", "libnv", "libtorch_cuda")
    try:
        maps = Path(f"/proc/{pid}/maps").read_text()
    except (FileNotFoundError, PermissionError):
        return []
    paths = {line.split(maxsplit=5)[-1] for line in maps.splitlines()}
    return sorted(path for path in paths if path.startswith("/") and Path(path).name.startswith(prefixes))


class Supervisor:
    def __init__(self, output: Path, runtime: Path, allocation: list[dict], replicas: dict,
                 memory_fractions: dict | None = None) -> None:
        self.output = output
        self.runtime = runtime
        self.allocation = allocation
        self.replicas = replicas
        self.memory_fractions = memory_fractions or {}
        self.cfg = services.load()
        self.processes = {}
        self.service_processes = {}
        self.interrupted = None
        self.last_telemetry = 0.0
        self.placement = {}
        self.environment = {**os.environ, "PARSEC_SPORC_RUNTIME": str(runtime)}
        if os.environ.get("CLUSTER") == "tigris":
            hub = assets.roots()["hub"]
            self.environment.update(
                VLLM_NO_USAGE_STATS="1",
                FLASHINFER_CUBINS_REPOSITORY=(runtime / "offline-cubins").as_uri(),
                HF_MODULES_CACHE=str(runtime / "hf-modules"),
                PARSEC_TIGRIS_QWEN_SNAPSHOT=str(assets.model_snapshot(hub, "qwen")),
                OCR_MODEL_PATH=str(assets.model_snapshot(hub, "ocr")),
            )
            if os.environ.get("PARSEC_TIGRIS_LONG_CONTEXT") == "1":
                for key in (
                    "VLLM_CACHE_ROOT", "TRITON_CACHE_DIR", "TORCH_EXTENSIONS_DIR",
                    "FLASHINFER_WORKSPACE_BASE", "HF_MODULES_CACHE", "CUDA_CACHE_PATH",
                ):
                    directory = runtime / "cold-cache" / key.lower()
                    directory.mkdir(parents=True)
                    self.environment[key] = str(directory)

    def __enter__(self):
        self.handlers = {}
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGUSR1):
            self.handlers[sig] = signal.signal(sig, self.mark_interrupted)
        return self

    def __exit__(self, *unused):
        try:
            leaders = [proc.pid for proc in self.processes.values()]
            for leader in leaders:
                signal_group(leader, signal.SIGTERM)
            deadline = time.monotonic() + 12
            while time.monotonic() < deadline:
                for proc in self.processes.values():
                    proc.poll()
                if not any(process_group(leader) for leader in leaders):
                    break
                time.sleep(0.25)
            for leader in leaders:
                signal_group(leader, signal.SIGKILL)
            for proc in self.processes.values():
                proc.wait(timeout=5)
            remaining = {leader: sorted(members) for leader in leaders if (members := process_group(leader))}
            atomic_write_json(self.output / "cleanup.json", {"at": utc_now(), "remaining_processes": remaining})
            if remaining:
                raise RuntimeError("Job process cleanup left live members")
        finally:
            for sig, handler in self.handlers.items():
                signal.signal(sig, handler)

    def mark_interrupted(self, sig, _frame):
        self.interrupted = self.interrupted or sig

    def spawn(self, name: str, cmd: list[str], env: dict) -> subprocess.Popen:
        print(f"[{utc_now()}] starting {name}", flush=True)
        with (self.output / f"{name}.log").open("a") as logfile:
            process = subprocess.Popen(cmd, cwd=REPO, env=env, stdout=logfile, stderr=subprocess.STDOUT,
                                       start_new_session=True)
        self.processes[name] = process
        return process

    def service_alive(self) -> None:
        for name, (proc, _, _) in self.service_processes.items():
            status = proc.poll()
            if status is not None:
                raise RuntimeError(f"{name} exited ({status}), see {self.output / (name + '.log')}")

    def wait(self, children: list[subprocess.Popen], timeout: int | None = None) -> None:
        deadline = time.monotonic() + timeout if timeout else float("inf")
        grace = None
        while True:
            if self.interrupted is not None and grace is None:
                for child in children:
                    signal_group(child.pid, signal.SIGINT)
                grace = time.monotonic() + 45
            if grace and (all(child.poll() is not None for child in children) or time.monotonic() >= grace):
                raise InterruptedError(f"Received {signal.Signals(self.interrupted).name}")
            for child in children:
                status = child.poll()
                if status not in (None, 0) and grace is None:
                    raise RuntimeError(f"Child {child.pid} exited ({status}), see {self.output}")
            if all(child.poll() is not None for child in children) and grace is None:
                return
            self.service_alive()
            self.telemetry()
            if time.monotonic() >= deadline:
                raise TimeoutError(f"Job command timed out, see {self.output}")
            time.sleep(1)

    def run(self, name: str, cmd: list[str], timeout=None) -> None:
        paths = [str(REPO), self.environment["PARSEC_ORTOOLS_PATH"]]
        env = {**self.environment, "PYTHONPATH": os.pathsep.join(paths)}
        self.wait([self.spawn(name, cmd, env)], timeout)

    def telemetry(self) -> None:
        if not self.allocation or time.monotonic() < self.last_telemetry + 15:
            return
        fields = "uuid,memory.used,memory.total,utilization.gpu"
        raw = subprocess.check_output(
            ["nvidia-smi", f"--query-gpu={fields}", "--format=csv,noheader,nounits"], text=True, timeout=10,
        )
        allowed = {g["uuid"] for g in self.allocation}
        with (self.output / "gpu.jsonl").open("a") as stream:
            for line in raw.splitlines():
                gpu, used, total, utilization = (field.strip() for field in line.split(","))
                if gpu in allowed:
                    stream.write(json.dumps({"at": utc_now(), "uuid": gpu, "used_mib": used,
                                             "total_mib": total, "utilization_pct": utilization}) + "\n")
        self.last_telemetry = time.monotonic()

    def wait_ready(self, names: list[str]) -> None:
        deadline = time.monotonic() + self.cfg["startup_timeout_seconds"]
        pending = set(names)
        while pending:
            if self.interrupted is not None:
                raise InterruptedError(f"Received {signal.Signals(self.interrupted).name}")
            self.service_alive()
            ports = services.listeners()
            for name in sorted(pending):
                proc, port, _ = self.service_processes[name]
                holder = ports.get(port)
                if not holder:
                    continue
                if holder.get("pid") not in process_group(proc.pid):
                    raise RuntimeError(f"Port {port} is held by a process outside the {name} job session")
                if services.http(f"http://127.0.0.1:{port}/health", timeout=3)[0] == 200:
                    self.placement[name].setdefault("ready", utc_now())
                    pending.remove(name)
            self.telemetry()
            if pending and time.monotonic() >= deadline:
                raise TimeoutError(f"Service startup timed out: {sorted(pending)}")
            if pending:
                time.sleep(2)
        atomic_write_json(self.output / "services.json", self.placement)

    def start(self) -> None:
        with ExitStack() as listeners:
            reservations = {}
            for replica in self.replicas:
                for role in ROLES:
                    sock = listeners.enter_context(socket.socket())
                    sock.bind(("127.0.0.1", 0))
                    reservations[replica, role] = (sock, sock.getsockname()[1])
            endpoints = {}
            for replica in self.replicas:
                ports = {role: reservations[replica, role][1] for role in ROLES}
                endpoints[replica] = {
                    "PARSEC_REPLICA": replica,
                    "AGENT_CONFIG": AGENT_CONFIG,
                    "MODEL_BASE_URL": f"http://127.0.0.1:{ports['qwen']}/v1",
                    "AUXILIARY_MODEL_BASE_URL": f"http://127.0.0.1:{ports['qwen']}/v1",
                    "SAM3_SERVER_URL": f"http://127.0.0.1:{ports['sam3']}",
                    "OCR_SERVER_URL": f"http://127.0.0.1:{ports['ocr']}",
                    "DEPTH_ESTIMATION_SERVER_URL": f"http://127.0.0.1:{ports['depth']}",
                    "PARSEC_TOOL_ROUTER_URL": f"http://127.0.0.1:{ports['router']}",
                    "TOOL_SERVER_URL": f"http://127.0.0.1:{ports['router']}",
                    "OCR_HOST": "127.0.0.1",
                    "OCR_PORT": str(ports["ocr"]),
                }
                (self.runtime / f"replica_{replica}.env").write_text(
                    "".join(f"{key}={value}\n" for key, value in endpoints[replica].items()),
                )
            self.environment.update(endpoints["A"])
            for role in ROLES:
                names = []
                for replica, (model, tools) in self.replicas.items():
                    sock, port = reservations[replica, role]
                    name = f"{replica}-{role}"
                    definition = next(
                        self.cfg["services"][n] for n in self.cfg["replicas"][replica]["services"]
                        if services.role(n, self.cfg["services"][n]) == role
                    )
                    args = list(definition.get("extra_args", []))
                    if "--port" in args:
                        idx = args.index("--port")
                        del args[idx:idx + 2]
                    if role in ("qwen", "sam3", "depth"):
                        args += ["--port", str(port)]
                    if role in self.memory_fractions:
                        if "--gpu-memory-utilization" in args:
                            idx = args.index("--gpu-memory-utilization")
                            del args[idx:idx + 2]
                        args += ["--gpu-memory-utilization", str(self.memory_fractions[role])]
                    slot = None if role == "router" else model if role == "qwen" else tools
                    env = {**self.environment, **endpoints[replica], **definition.get("env", {})}
                    if slot is not None:
                        env["PARSEC_SERVICE_GPU"] = str(slot)
                    sock.close()
                    proc = self.spawn(name, ["bash", "scripts/service.sh", role, *args], env)
                    self.service_processes[name] = (proc, port, slot)
                    self.placement[name] = {
                        "pid": proc.pid, "port": port, "logical_gpu": slot, "started": utc_now(),
                        "gpu": self.allocation[slot] if slot is not None else None,
                        "args": args,
                    }
                    names.append(name)
                atomic_write_json(self.output / "services.json", self.placement)
                self.wait_ready(names)

    def verify(self) -> None:
        children = []
        for replica in self.replicas:
            report = self.output / f"verify-{replica}.json"
            children.append(self.spawn(f"verify-{replica}", [
                sys.executable, "-m", "scripts.sporc.supervisor", replica, str(report)
            ], self.environment))
        self.wait(children, timeout=1500)
        self.wait_ready(list(self.service_processes))
        self.verify_placement()

    def verify_placement(self) -> None:
        observed = compute_apps()
        report = {}
        capture_libraries = os.environ.get("CLUSTER") == "tigris" and os.environ.get("PARSEC_TIGRIS_LONG_CONTEXT") == "1"
        for name, (proc, _, slot) in self.service_processes.items():
            members = process_group(proc.pid)
            matches = [{"pid": pid, "uuid": uuid} for pid, uuid in observed if pid in members]
            expected = {self.allocation[slot]["uuid"]} if slot is not None else set()
            report[name] = {"expected": sorted(expected), "app_records": matches, "correct": {
                match["uuid"] for match in matches
            } == expected}
            if capture_libraries:
                report[name]["loaded_cuda_libraries"] = {
                    str(match["pid"]): loaded_cuda_libraries(match["pid"]) for match in matches
                }
        atomic_write_json(self.output / "placement.json", report)
        failed = [name for name, rec in report.items() if not rec["correct"]]
        if failed:
            raise RuntimeError(f"GPU UUID process verification failed for {failed}")


def verify_replica(replica: str, path: Path) -> None:
    from openvlharness.parsec_vl.agentic.diagnostics import contention
    from openvlharness.parsec_vl.agentic.replicas import replica_health

    cfg = services.load()
    os.environ.update(services.replica_env(cfg, replica))
    images, inputs = services._dev_images(path.parent / f"inputs-{replica}")
    model = services.verify_model({**cfg, "agent_config": AGENT_CONFIG}, images["single"])
    tools = services.verify_tools(cfg, images, AGENT_CONFIG)
    health = replica_health(replica)
    report = {"model": model, "tools": tools, "inputs": inputs, "health": health}
    atomic_write_json(path, report)
    if not (model["ready"] and model["context_consistent"] and health["healthy"]):
        raise RuntimeError(f"Model context or readiness check failed for replica {replica}")
    if any(not row["ok"] or not row["expect_satisfied"] for name, row in tools.items()
           if name != "_concurrency") or any(row["errors"] for row in tools["_concurrency"].values()):
        raise RuntimeError(f"Functional tool checks failed for replica {replica}")
    if os.environ.get("CLUSTER") == "tigris" and os.environ.get("PARSEC_TIGRIS_LONG_CONTEXT") == "1":
        from concurrent.futures import ThreadPoolExecutor

        # Exercise the context length and shared-GPU residency while development tool requests run.
        def context_request():
            from transformers import AutoTokenizer

            model_id = cfg["model"]["served_model"]
            tokenizer = AutoTokenizer.from_pretrained(os.environ["PARSEC_TIGRIS_QWEN_SNAPSHOT"], local_files_only=True)
            if len(tokenizer.encode(" a" * 256, add_special_tokens=False)) != 256:
                raise RuntimeError("Qwen tokenizer no longer yields one token per synthetic repeat")
            limit = cfg["model"]["max_model_len"]
            overhead = model["multimodal"]["prompt_tokens"]
            if not isinstance(overhead, int) or not 0 < overhead < limit - 1024:
                raise RuntimeError("Missing prompt token count for the short multimodal request")
            length = limit - overhead - 128
            image = Path(images["single"])
            mime = "image/png" if image.suffix.lower() == ".png" else "image/jpeg"
            encoded = base64.b64encode(image.read_bytes()).decode()
            status, payload = services.http(os.environ["MODEL_BASE_URL"] + "/chat/completions", {
                "model": model_id,
                "messages": [{"role": "user", "content": [
                    {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{encoded}"}},
                    {"type": "text", "text": " a" * length + "\nDescribe this image briefly."},
                ]}],
                "max_tokens": 1,
                "temperature": 0,
            }, timeout=900)
            actual = (payload.get("usage") or {}).get("prompt_tokens") if isinstance(payload, dict) else None
            choices = payload.get("choices", []) if isinstance(payload, dict) else []
            return {"status": status, "prompt_tokens": actual, "model_limit": limit, "modality": "text+image",
                    "ok": status == 200 and bool(choices) and isinstance(actual, int) and limit - 1024 <= actual < limit}

        with ThreadPoolExecutor(max_workers=2) as pool:
            context = pool.submit(context_request)
            report["contention"] = contention(replica, 1, AGENT_CONFIG, work=path.parent / f"inputs-{replica}")
            report["long_context"] = context.result()
        atomic_write_json(path, report)
        if not report["long_context"]["ok"]:
            raise RuntimeError(f"Long-context GH200 inference failed for replica {replica}")
    else:
        report["contention"] = contention(replica, 1, AGENT_CONFIG, work=path.parent / f"inputs-{replica}")
    atomic_write_json(path, report)
    if report["contention"]["errors"]:
        raise RuntimeError(f"Concurrent tool checks failed for replica {replica}")


if __name__ == "__main__":
    verify_replica(sys.argv[1], Path(sys.argv[2]))
