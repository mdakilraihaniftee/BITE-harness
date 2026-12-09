"""Safe management of the local model and tool services used by the agentic experiments.

Subcommands (``scripts/parsec_vl/experiments/services.py``):

* ``status``    read-only: ports, owners, health, GPU occupancy, effective GPU assignment;
* ``preflight`` read-only: what ``start`` would do and why it would refuse;
* ``start``     launch missing services in tmux session ``parsec`` through the repository's
                ``scripts/service.sh`` (requires ``--authorize-gpus``), bounded wait;
* ``verify``    functional requests (model text / multimodal / tool call / harness client;
                grounding, OCR, depth, camera trajectory and zoom through the router),
                GPU placement of each process, coexistence and physical concurrency;
* ``stop``      stop only processes this manager launched (recorded pid + command line).

Nothing here kills a process it did not start, restarts the router, or touches GPUs outside
``authorized_gpus``. A service is reported ready only after a functional request succeeds.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import yaml

from .checkpoints import atomic_write_json
from .run_identity import REPO, utc_now

CONFIG = REPO / "configs" / "parsec_vl" / "experiments" / "services.yaml"


# ------------------------------------------------------------------ low-level probes
def load(path: Path = CONFIG) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def dotenv(path: Path | None = None) -> dict[str, str]:
    if path is None and os.environ.get("PARSEC_SPORC") == "1":
        return {}
    try:
        from dotenv import dotenv_values
    except ImportError:  # pragma: no cover
        return {}
    path = Path(path) if path else REPO / ".env"
    if not path.is_absolute():
        path = REPO / path
    return {k: v for k, v in dotenv_values(path).items() if v is not None} if path.is_file() else {}


def replica_services(cfg: dict, replica: str | None) -> list[str] | None:
    """Service names of one replica (None = every service)."""
    if not replica:
        return None
    reps = cfg.get("replicas") or {}
    if replica not in reps:
        raise SystemExit(f"unknown replica {replica!r}; configured: {sorted(reps)}")
    return list(reps[replica]["services"])


def replica_env(cfg: dict, replica: str) -> dict[str, str]:
    """Client-side endpoints of a replica (variables only; .env supplies credentials)."""
    if os.environ.get("PARSEC_SPORC") == "1":
        if replica not in cfg["replicas"]:
            raise ValueError(f"Unknown replica: {replica}")
        overrides = dotenv(Path(os.environ["PARSEC_SPORC_RUNTIME"]) / f"replica_{replica}.env")
        if not overrides.get("MODEL_BASE_URL") or not overrides.get("PARSEC_TOOL_ROUTER_URL"):
            raise RuntimeError(f"Missing job endpoints for replica {replica}")
        return overrides
    return dotenv(REPO / cfg["replicas"][replica]["env_file"])


def role(name: str, s: dict) -> str:
    """qwen/sam3/ocr/depth/router: the service.sh launcher a service uses."""
    return s.get("launcher", name)


def http(url: str, payload: dict | None = None, timeout: float = 5.0) -> tuple[int | None, Any]:
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - localhost only
            body = r.read()
            try:
                return r.status, json.loads(body or b"null")
            except ValueError:
                return r.status, body[:200].decode(errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()[:300].decode(errors="replace")
    except Exception as exc:  # noqa: BLE001
        return None, f"{type(exc).__name__}: {exc}"[:200]


def listeners() -> dict[int, dict]:
    """Listening TCP ports -> {pid, user, cmd} (pid only visible for own processes)."""
    out: dict[int, dict] = {}
    try:
        text = subprocess.run(["ss", "-ltnpH"], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return out
    for line in text.splitlines():
        parts = line.split()
        if len(parts) < 4:
            continue
        try:
            port = int(parts[3].rsplit(":", 1)[1])
        except (IndexError, ValueError):
            continue
        pid = None
        if "pid=" in line:
            try:
                pid = int(line.split("pid=", 1)[1].split(",", 1)[0])
            except ValueError:
                pid = None
        out[port] = {"pid": pid, **(process(pid) if pid else {"user": "unknown (not own process)", "cmd": None})}
    return out


def process(pid: int | None) -> dict:
    if not pid:
        return {}
    try:
        cmd = Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip()
        uid = Path(f"/proc/{pid}").stat().st_uid
        import pwd

        return {"user": pwd.getpwuid(uid).pw_name, "cmd": cmd[:300], "alive": True}
    except (OSError, KeyError):
        return {"alive": False}


def gpus() -> dict[int, dict]:
    """Read-only GPU snapshot: memory and compute processes with owners."""
    if not shutil.which("nvidia-smi"):
        return {}
    q = subprocess.run(["nvidia-smi", "--query-gpu=index,uuid,name,memory.total,memory.used",
                        "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20).stdout
    snap: dict[int, dict] = {}
    by_uuid = {}
    for line in q.strip().splitlines():
        idx, uuid, name, total, used = [x.strip() for x in line.split(",")]
        snap[int(idx)] = {"name": name, "total_mib": int(total), "used_mib": int(used), "processes": []}
        by_uuid[uuid] = int(idx)
    apps = subprocess.run(["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory",
                           "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20).stdout
    for line in apps.strip().splitlines():
        try:
            uuid, pid, mem = [x.strip() for x in line.split(",")]
            info = process(int(pid))
            snap[by_uuid[uuid]]["processes"].append({"pid": int(pid), "used_mib": int(mem),
                                                     "user": info.get("user", "other user"),
                                                     "cmd": (info.get("cmd") or "")[:120]})
        except (ValueError, KeyError):
            continue
    return snap


def descendants(pid: int) -> set[int]:
    found, frontier = set(), [pid]
    while frontier:
        p = frontier.pop()
        try:
            kids = Path(f"/proc/{p}/task/{p}/children").read_text().split()
        except OSError:
            kids = []
        for k in map(int, kids):
            if k not in found:
                found.add(k)
                frontier.append(k)
    return found


# ------------------------------------------------------------------ status / preflight
def effective_gpus(cfg: dict) -> dict[str, dict]:
    env = dotenv()
    out = {}
    for name, s in cfg["services"].items():
        if not s.get("env_var"):
            continue
        # scripts/env.sh applies the replica env file (PARSEC_ENV_OVERRIDE) after .env.
        layered = {**env, **(dotenv(REPO / s["env_file"]) if s.get("env_file") else {})}
        effective = layered.get(s["env_var"], "(service.sh default)")
        out[name] = {"configured": s["gpus"], "effective_from_env": effective, "env_var": s["env_var"],
                     "consistent": str(effective) == str(s["gpus"])}
    return out


def status(cfg: dict | None = None) -> dict:
    cfg = cfg or load()
    ports = listeners()
    state = read_state(cfg)
    services = {}
    for name, s in cfg["services"].items():
        port = s["port"]
        code, _ = http(f"http://127.0.0.1:{port}{s.get('health', '/health')}", timeout=3)
        holder = ports.get(port)
        services[name] = {
            "port": port, "listening": holder is not None, "healthy": code == 200,
            "holder": holder, "managed_by_this_tool": name in state.get("services", {}),
            "expected_process": bool(holder and holder.get("cmd") and s.get("expect_cmd", "") in holder["cmd"]),
        }
    return {"checked_at": utc_now(), "services": services, "gpus": gpus(),
            "gpu_assignment": effective_gpus(cfg), "authorized_gpus": cfg["authorized_gpus"],
            "forbidden_gpus": cfg["forbidden_gpus"], "tmux_session_exists": tmux_has(cfg["tmux_session"])}


def preflight(cfg: dict, authorized: list[int] | None, only: list[str] | None = None) -> dict:
    st = status(cfg)
    plan, refusals = [], []
    for name, s in sorted(cfg["services"].items(), key=lambda kv: kv[1].get("stage", 9)):
        if only and name not in only:
            continue
        sv = st["services"][name]
        if sv["healthy"] and (sv["expected_process"] or sv["holder"] is None or sv["holder"].get("pid") is None):
            plan.append({"service": name, "action": "reuse (already healthy)"})
            continue
        if s.get("reuse_only"):
            refusals.append(f"{name}: not healthy on :{s['port']} and this tool never (re)starts it")
            continue
        if sv["listening"]:
            refusals.append(f"{name}: port {s['port']} is held by {sv['holder']} but not healthy; not touching it")
            continue
        want = [int(x) for x in str(s["gpus"]).split(",") if x != ""]
        assign = st["gpu_assignment"].get(name, {})
        if s.get("env_var") and not assign.get("consistent"):
            refusals.append(f"{name}: effective {assign.get('env_var')}={assign.get('effective_from_env')} (.env"
                            f"{' + ' + s['env_file'] if s.get('env_file') else ''}) differs from the configured GPU "
                            f"{s['gpus']}; scripts/service.sh re-reads them, so fix the file first")
            continue
        bad = [g for g in want if g in cfg["forbidden_gpus"] or g not in cfg["authorized_gpus"]]
        if bad:
            refusals.append(f"{name}: GPU {bad} is not authorized for this project")
            continue
        if authorized is None or any(g not in authorized for g in want):
            refusals.append(f"{name}: needs --authorize-gpus including {want}")
            continue
        if not want:   # CPU-only service (a replica's router)
            plan.append({"service": name, "action": "start (CPU only)"})
            continue
        for g in want:
            info = st["gpus"].get(g)
            if info is None:
                refusals.append(f"{name}: GPU {g} not visible")
                continue
            foreign = [p for p in info["processes"] if p["user"] != os.environ.get("USER", p["user"]) or
                       not any(c.get("expect_cmd", "~") in p["cmd"] for c in cfg["services"].values())]
            if any(p["user"] != os.environ.get("USER", p["user"]) for p in foreign):
                refusals.append(f"{name}: GPU {g} holds another user's process {foreign}; authorization does not "
                                f"override occupancy")
                continue
            free = info["total_mib"] - info["used_mib"]
            plan.append({"service": name, "action": f"start on GPU {g}", "free_mib": free,
                         "foreign_processes": foreign})
    return {"status": st, "plan": plan, "refusals": refusals}


# ------------------------------------------------------------------ start / stop
def tmux_has(session: str) -> bool:
    return subprocess.run(["tmux", "has-session", "-t", session], capture_output=True).returncode == 0


def read_state(cfg: dict) -> dict:
    path = REPO / cfg["state_file"]
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {"services": {}}


def write_state(cfg: dict, state: dict) -> None:
    atomic_write_json(REPO / cfg["state_file"], state)


def start(cfg: dict, authorized: list[int], only: list[str] | None = None) -> dict:
    if os.environ.get("SLURM_JOB_ID"):
        raise SystemExit("Use the SPORC job supervisor for Slurm services")
    pf = preflight(cfg, authorized, only)
    if pf["refusals"]:
        return {"started": [], "refused": pf["refusals"], "plan": pf["plan"]}
    log_dir = REPO / cfg["log_dir"]
    log_dir.mkdir(parents=True, exist_ok=True)
    session = cfg["tmux_session"]
    state = read_state(cfg)
    started, results = [], {}
    stages: dict[int, list[str]] = {}
    for item in pf["plan"]:
        if item["action"].startswith("start"):
            stages.setdefault(cfg["services"][item["service"]].get("stage", 9), []).append(item["service"])
    for stage in sorted(stages):
        # GPU memory left on each target GPU must cover the service's declared need.
        snap = gpus()
        for name in stages[stage]:
            s = cfg["services"][name]
            for g in [int(x) for x in str(s["gpus"]).split(",") if x]:
                free = snap[g]["total_mib"] - snap[g]["used_mib"]
                if free < s.get("min_free_mib", 0):
                    results[name] = {"ready": False, "error": f"GPU {g} has {free} MiB free < {s['min_free_mib']} MiB"}
        launch = [n for n in stages[stage] if n not in results]
        for name in launch:
            s = cfg["services"][name]
            log = log_dir / f"{name}_{time.strftime('%Y%m%dT%H%M%S')}.log"
            extra = " ".join(s.get("extra_args", []))
            envs = " ".join(f"{k}={v}" for k, v in (s.get("env") or {}).items())   # never names a GPU (.env rules)
            if s.get("env_file"):   # replica GPUs/ports/backends, applied by scripts/env.sh after .env
                envs = f"PARSEC_ENV_OVERRIDE={REPO / s['env_file']}" + (f" {envs}" if envs else "")
            cmd = f"cd {REPO} && {envs + ' ' if envs else ''}bash scripts/service.sh {role(name, s)} {extra} > {log} 2>&1"
            if not tmux_has(session):
                subprocess.run(["tmux", "new-session", "-d", "-s", session, "-n", "shell"], check=True)
            subprocess.run(["tmux", "new-window", "-d", "-t", session, "-n", name, cmd], check=True)
            pane = subprocess.run(["tmux", "display-message", "-p", "-t", f"{session}:{name}", "#{pane_pid}"],
                                  capture_output=True, text=True).stdout.strip()
            state["services"][name] = {"pane_pid": int(pane) if pane.isdigit() else None, "log": str(log),
                                       "started_at": utc_now(), "gpus": s["gpus"], "port": s["port"],
                                       "replica": s.get("replica"),
                                       "command": f"{envs + ' ' if envs else ''}bash scripts/service.sh {role(name, s)} {extra}".strip()}
            write_state(cfg, state)
            started.append(name)
        deadline = time.monotonic() + cfg["startup_timeout_seconds"]
        pending = set(launch)
        while pending and time.monotonic() < deadline:
            for name in list(pending):
                s = cfg["services"][name]
                code, _ = http(f"http://127.0.0.1:{s['port']}{s.get('health', '/health')}", timeout=3)
                pane = state["services"][name]["pane_pid"]
                if code == 200:
                    holder = listeners().get(s["port"], {})
                    state["services"][name]["server_pid"] = holder.get("pid")
                    state["services"][name]["server_cmd"] = holder.get("cmd")
                    state["services"][name]["healthy_at"] = utc_now()
                    results[name] = {"ready": True, "pid": holder.get("pid")}
                    pending.discard(name)
                elif pane and not process(pane).get("alive") and not descendants(pane):
                    results[name] = {"ready": False, "error": f"process exited; see {state['services'][name]['log']}"}
                    pending.discard(name)
            write_state(cfg, state)
            if pending:
                time.sleep(cfg["poll_seconds"])
        for name in pending:
            results[name] = {"ready": False, "error": f"not healthy within {cfg['startup_timeout_seconds']} s; "
                                                     f"see {state['services'][name]['log']} (left running for inspection)"}
    return {"started": started, "results": results, "refused": [], "plan": pf["plan"]}


def stop(cfg: dict, only: list[str] | None = None) -> dict:
    if os.environ.get("SLURM_JOB_ID"):
        raise SystemExit("The SPORC job supervisor manages Slurm service cleanup")
    state = read_state(cfg)
    done = {}
    for name, rec in list(state.get("services", {}).items()):
        if only and name not in only:
            continue
        pids = set()
        for key in ("pane_pid", "server_pid"):
            pid = rec.get(key)
            if pid and process(pid).get("alive"):
                pids |= {pid} | descendants(pid)
        expect = cfg["services"].get(name, {}).get("expect_cmd", "")
        server = rec.get("server_pid")
        if server and process(server).get("alive") and expect not in (process(server).get("cmd") or ""):
            done[name] = "refused: recorded pid now runs a different command (pid reuse); nothing killed"
            continue
        own = [p for p in pids if process(p).get("user") == os.environ.get("USER", process(p).get("user"))]
        for p in own:
            try:
                os.kill(p, signal.SIGTERM)
            except OSError:
                pass
        t_end = time.monotonic() + 60
        while time.monotonic() < t_end and any(process(p).get("alive") for p in own):
            time.sleep(1)
        survivors = [p for p in own if process(p).get("alive")]
        for p in survivors:
            try:
                os.kill(p, signal.SIGKILL)
            except OSError:
                pass
        subprocess.run(["tmux", "kill-window", "-t", f"{cfg['tmux_session']}:{name}"], capture_output=True)
        done[name] = f"stopped pids {sorted(own)}" + (f" (SIGKILL {survivors})" if survivors else "")
        state["services"].pop(name, None)
    write_state(cfg, state)
    return done


# ------------------------------------------------------------------ functional verification
def _dev_images(work: Path, count: int = 2) -> tuple[dict[str, str], list[dict]]:
    """Development-block images (never test examples): CountQA dev units, multi-image MMSI for camera."""
    from . import datasets as ds
    from . import sampling
    from .live_tools import example_images

    work.mkdir(parents=True, exist_ok=True)
    dev = sampling.development(["CountQA"], per_dataset=1,
                               orders={"CountQA": sampling.frozen_order("CountQA")})["examples"]
    images, meta = example_images("CountQA", int(dev[0]["row_position"]), work / "countqa")
    ids = [{"dataset": "CountQA", "question_id": dev[0]["question_id"], "row_position": dev[0]["row_position"],
            "prompt_sha256": meta.get("prompt_sha256"), "split": "development"}]
    multi = sampling.development(["MMSIBench_wo_circular"], per_dataset=1,
                                 orders={"MMSIBench_wo_circular": sampling.frozen_order("MMSIBench_wo_circular")})["examples"]
    mimgs, mmeta = example_images("MMSIBench_wo_circular", int(multi[0]["row_position"]), work / "mmsi")
    ids.append({"dataset": "MMSIBench_wo_circular", "question_id": multi[0]["question_id"],
                "row_position": multi[0]["row_position"], "prompt_sha256": mmeta.get("prompt_sha256"),
                "split": "development", "images": len(mimgs)})
    del ds
    return {"single": images["input_image_1"], **{f"multi_{k}": v for k, v in mimgs.items()}}, ids


def call_tool(tools, tool: str, args: dict, images: dict[str, str]) -> dict:
    from openvlharness.contracts import VirtualCall

    from .live_tools import satisfied

    memory = tools.new_memory(images)
    cap = tools.capabilities[tool]
    call = VirtualCall(f"verify-{tool}-{time.monotonic_ns()}", tool, args)
    t0 = time.monotonic()
    prepared = cap.prepare(call, memory)
    t1 = time.monotonic()
    payload = cap.run_backend(call, memory, prepared) if hasattr(prepared, "args") else prepared
    t2 = time.monotonic()
    result = cap.finish(call, payload, memory, prepared) if isinstance(payload, dict) else payload
    data = getattr(result, "data", None) or {}
    expect = {"Visual_Grounding_Tool": "detections", "OCR_Tool": "text", "Camera_Trajectory_Tool": None}.get(tool, "image")
    summary = {k: (v if isinstance(v, (int, float, bool)) or v is None else
                   (f"<{type(v).__name__} len={len(v)}>" if hasattr(v, "__len__") else type(v).__name__))
               for k, v in list(data.items())[:12]}
    return {"tool": tool, "ok": bool(getattr(result, "ok", False)), "expect_satisfied": satisfied(expect, result),
            "error": None if getattr(result, "ok", False) else str(getattr(result, "error", ""))[:300],
            "prepare_s": round(t1 - t0, 4), "service_s": round(t2 - t1, 4), "output_keys": sorted(data)[:20],
            "output_summary": summary,
            "boxes": (data.get("boxes_normalized") or data.get("boxes") or [])[:5] if tool == "Visual_Grounding_Tool" else None,
            "text_preview": str(data.get("text") or "")[:160] if tool in ("OCR_Tool", "Camera_Trajectory_Tool") else None}


def verify_model(cfg: dict, image: str) -> dict:
    import base64

    env = {**dotenv(), **os.environ}
    base = env.get("MODEL_BASE_URL", "http://127.0.0.1:8222/v1").rstrip("/")
    want = cfg["model"]["served_model"]
    out: dict[str, Any] = {"base_url": base}
    code, body = http(base.rsplit("/v1", 1)[0] + "/health", timeout=5)
    out["health"] = code == 200
    code, body = http(base + "/models", timeout=10)
    models = [m.get("id") for m in (body or {}).get("data", [])] if isinstance(body, dict) else []
    out["models"] = models
    out["max_model_len"] = next((m.get("max_model_len") for m in body.get("data", []) if m.get("id") == want), None) \
        if isinstance(body, dict) else None
    out["model_listed"] = want in models
    out["context_consistent"] = out["max_model_len"] == cfg["model"]["agent_max_context_length"]

    def chat(messages, **extra):
        t0 = time.monotonic()
        code, body = http(base + "/chat/completions", {"model": want, "messages": messages, "max_tokens": 64,
                                                       "temperature": 0, **extra}, timeout=180)
        return code, body, round(time.monotonic() - t0, 3)

    code, body, s = chat([{"role": "user", "content": "Reply with the single word: ready"}])
    out["text"] = {"ok": code == 200, "seconds": s,
                   "reply": (body["choices"][0]["message"]["content"] or "")[:80] if code == 200 else str(body)[:200]}
    b64 = base64.b64encode(Path(image).read_bytes()).decode()
    mime = "image/png" if image.lower().endswith(".png") else "image/jpeg"
    code, body, s = chat([{"role": "user", "content": [
        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
        {"type": "text", "text": "In at most ten words, what is in this image?"}]}])
    out["multimodal"] = {"ok": code == 200, "seconds": s,
                         "reply": (body["choices"][0]["message"]["content"] or "")[:120] if code == 200 else str(body)[:200],
                         "prompt_tokens": (body.get("usage") or {}).get("prompt_tokens") if code == 200 else None}
    tool = {"type": "function", "function": {"name": "Zoom_In_Tool", "description": "Zoom into a region of an image.",
                                             "parameters": {"type": "object", "properties": {
                                                 "image_id": {"type": "string"},
                                                 "coords": {"type": "array", "items": {"type": "number"}}},
                                                 "required": ["image_id", "coords"]}}}
    code, body, s = chat([{"role": "user", "content": "Zoom into the top-left quarter of input_image_1 "
                                                      "(coords [0,0,0.5,0.5]). Use the tool."}],
                         tools=[tool], tool_choice="auto")
    calls = (body["choices"][0]["message"].get("tool_calls") or []) if code == 200 else []
    out["tool_call"] = {"ok": code == 200 and bool(calls), "seconds": s,
                        "calls": [c.get("function", {}).get("name") for c in calls],
                        "arguments": [c.get("function", {}).get("arguments") for c in calls][:1]}
    # The inherited OpenVLHarness client (agent profile -> ModelAdapter -> request/parse).
    try:
        from openvlharness.bootstrap import load_agent_config
        from openvlharness.services.models import ModelAdapter

        os.environ.update({k: v for k, v in env.items() if k not in os.environ})
        cwd = os.getcwd()
        os.chdir(REPO)
        try:
            agent_cfg = load_agent_config(cfg.get("agent_config", "configs/parsec_vl/experiments/agent_local_tools.yaml"))
        finally:
            os.chdir(cwd)
        mcfg = dict(agent_cfg["services"]["models"]["orchestrator"])
        mcfg["max_tokens"] = 32
        adapter = ModelAdapter(mcfg, max_context_length=agent_cfg["agent"]["max_context_length"])
        t0 = time.monotonic()
        text = adapter.generate_text([{"role": "user", "content": "Reply with the single word: ready"}], max_tokens=16)
        out["harness_client"] = {"ok": bool(text), "seconds": round(time.monotonic() - t0, 3), "model": adapter.model,
                                 "reply": str(text)[:60]}
    except Exception as exc:  # noqa: BLE001
        out["harness_client"] = {"ok": False, "error": f"{type(exc).__name__}: {exc}"[:300]}
    out["ready"] = all([out["health"], out["model_listed"], out["text"]["ok"], out["multimodal"]["ok"],
                        out["tool_call"]["ok"], out["harness_client"]["ok"]])
    return out


def verify_tools(cfg: dict, images: dict[str, str], agent_config: str) -> dict:
    from .investigations import QUADRANTS
    from .live_tools import LiveTools

    tools = LiveTools(agent_config)
    single = {"input_image_1": images["single"]}
    multi = {k.replace("multi_", ""): v for k, v in images.items() if k.startswith("multi_")}
    requests = {
        "Visual_Grounding_Tool": ({"image_id": "input_image_1", "query": "object"}, single),
        "OCR_Tool": ({"image_id": "input_image_1"}, single),
        "Depth_Estimation_Tool": ({"image_id": "input_image_1"}, single),
        "Camera_Trajectory_Tool": ({"image_ids": sorted(multi)[:2]}, multi),
        "Zoom_In_Tool": ({"image_id": "input_image_1", "coords": QUADRANTS["center"]}, single),
    }
    # OCR needs text in the image: a rendered image with known words (development images may contain none).
    text_img = Path(images["single"]).parent / "ocr_known_text.png"
    if not text_img.is_file():
        from PIL import Image, ImageDraw, ImageFont

        canvas = Image.new("RGB", (900, 260), "white")
        try:
            font = ImageFont.truetype("DejaVuSans-Bold.ttf", 64)
        except OSError:
            font = ImageFont.load_default()
        ImageDraw.Draw(canvas).text((40, 40), "PARSEC SERVICE\nCHECK 2027", fill="black", font=font)
        canvas.save(text_img)
    requests["OCR_Tool"] = ({"image_id": "input_image_1"}, {"input_image_1": str(text_img)})
    out = {}
    for tool, (args, imgs) in requests.items():
        try:
            out[tool] = call_tool(tools, tool, args, imgs)
        except Exception as exc:  # noqa: BLE001
            out[tool] = {"tool": tool, "ok": False, "error": f"{type(exc).__name__}: {exc}"[:300]}
    # Physical concurrency: two simultaneous requests per GPU service vs. one alone.
    conc = {}
    for tool in ("Visual_Grounding_Tool", "OCR_Tool", "Depth_Estimation_Tool"):
        args, imgs = requests[tool]
        if not out[tool].get("ok"):
            continue
        single_s = call_tool(tools, tool, args, imgs)["service_s"]
        spans, errs = [], []

        def one():
            t0 = time.monotonic()
            r = call_tool(tools, tool, args, imgs)
            spans.append((t0, time.monotonic()))
            if not r["ok"]:
                errs.append(r["error"])
        threads = [threading.Thread(target=one) for _ in range(2)]
        t0 = time.monotonic()
        for th in threads:
            th.start()
        for th in threads:
            th.join()
        pair = time.monotonic() - t0
        conc[tool] = {"single_service_s": single_s, "two_concurrent_wall_s": round(pair, 4),
                      "ratio_to_single": round(pair / single_s, 2) if single_s else None, "errors": errs,
                      "interpretation": ("requests overlap (≈1x)" if single_s and pair < 1.4 * single_s else
                                         "requests are serialized by the service (≈2x)")}
    out["_concurrency"] = conc
    if out["OCR_Tool"].get("ok"):
        words = str(out["OCR_Tool"].get("text_preview") or "").upper()
        out["OCR_Tool"]["known_text_recovered"] = all(w in words for w in ("PARSEC", "SERVICE", "CHECK", "2027"))
        out["OCR_Tool"]["expect_satisfied"] = out["OCR_Tool"]["expect_satisfied"] and out["OCR_Tool"]["known_text_recovered"]
    return out


def verify(cfg: dict, work: Path, agent_config: str, replica: str | None = None) -> dict:
    """Functional verification of one replica (default A): its model, router and tools only.

    The replica's client endpoints (model URL, router URL) are taken from its env file, so a
    request can never be answered by the other replica's services.
    """
    replica = replica or ("A" if cfg.get("replicas") else None)
    names = replica_services(cfg, replica) or list(cfg["services"])
    if replica:
        os.environ.update(replica_env(cfg, replica))
    by_role = {role(n, cfg["services"][n]): n for n in names}
    st = status(cfg)
    images, ids = _dev_images(work)
    report: dict[str, Any] = {"checked_at": utc_now(), "replica": replica, "inputs": ids, "gpus_before": st["gpus"],
                              "endpoints": {"model": os.environ.get("MODEL_BASE_URL"),
                                            "router": os.environ.get("PARSEC_TOOL_ROUTER_URL")}}
    state = read_state(cfg)
    placement = {}
    managed_pids: set[int] = set()
    for name, rec in state.get("services", {}).items():
        allp: set[int] = set()
        for p in {rec.get("server_pid"), rec.get("pane_pid")} - {None}:
            allp |= {p} | descendants(p)
        managed_pids |= allp
        on = sorted({g for g, info in st["gpus"].items() for pr in info["processes"] if pr["pid"] in allp})
        want = [int(x) for x in str(cfg["services"].get(name, {}).get("gpus", "")).split(",") if x]
        if name in names:
            placement[name] = {"configured": want, "observed_gpus": on, "correct": on == want}
    report["gpu_placement"] = placement
    report["services"] = {k: {"healthy": v["healthy"], "listening": v["listening"]} for k, v in st["services"].items()
                          if k in names}
    if st["services"][by_role["qwen"]]["healthy"]:
        report["model"] = verify_model({**cfg, "agent_config": agent_config}, images["single"])
    else:
        report["model"] = {"ready": False, "error": "Qwen endpoint not healthy"}
    if st["services"][by_role["router"]]["healthy"]:
        report["tools"] = verify_tools(cfg, images, agent_config)
    else:
        report["tools"] = {"error": "router not healthy"}
    report["gpus_after"] = gpus()
    forbidden = [g for g in cfg["forbidden_gpus"]
                 if any(p["pid"] in managed_pids for p in report["gpus_after"].get(g, {}).get("processes", []))]
    report["forbidden_gpu_used"] = forbidden
    tools_ok = {t: r.get("ok") and r.get("expect_satisfied", True) for t, r in report["tools"].items()
                if not t.startswith("_") and isinstance(r, dict)}
    report["ready"] = {"model": bool(report["model"].get("ready")), **tools_ok,
                       "coexistence": all(report["services"][n]["healthy"] for n in names)}
    return report


# ------------------------------------------------------------------ CLI
def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", help="read-only status of ports, health, GPUs and assignments")
    pf = sub.add_parser("preflight", help="read-only: what start would do, and refusals")
    pf.add_argument("--authorize-gpus", help="comma-separated GPU indices authorized by the researcher")
    pf.add_argument("--only", help="comma-separated services")
    s = sub.add_parser("start", help="start missing services (explicit GPU authorization required)")
    s.add_argument("--authorize-gpus", required=True, help="comma-separated GPU indices, e.g. 2,3")
    s.add_argument("--only", help="comma-separated services (default: all)")
    v = sub.add_parser("verify", help="functional verification of model and tools (makes local requests)")
    v.add_argument("--agent-config", default="configs/parsec_vl/experiments/agent_local_tools.yaml")
    v.add_argument("--output", help="JSON report path")
    t = sub.add_parser("stop", help="stop only services this tool launched")
    t.add_argument("--only", help="comma-separated services")
    for sp in (s, pf, v, t):
        sp.add_argument("--config", default=str(CONFIG))
        sp.add_argument("--replica", help="restrict to one replica's services (A or B; services.yaml replicas)")
    a = p.parse_args(argv)
    cfg = load(Path(getattr(a, "config", CONFIG)))
    only = [x for x in (getattr(a, "only", None) or "").split(",") if x] or \
        (replica_services(cfg, a.replica) if getattr(a, "replica", None) else None)
    auth = [int(x) for x in a.authorize_gpus.split(",")] if getattr(a, "authorize_gpus", None) else None
    if a.cmd == "status":
        out = status(cfg)
        rc = 0
    elif a.cmd == "preflight":
        out = preflight(cfg, auth, only)
        rc = 1 if out["refusals"] else 0
    elif a.cmd == "start":
        out = start(cfg, auth, only)
        rc = 1 if out["refused"] or any(not r.get("ready") for r in out.get("results", {}).values()) else 0
    elif a.cmd == "verify":
        work = REPO / cfg["log_dir"] / "verify"
        out = verify(cfg, work / "_images", a.agent_config, replica=a.replica)
        path = Path(a.output) if a.output else REPO / cfg["log_dir"] / \
            f"verify_{(a.replica or 'A')}_{time.strftime('%Y%m%dT%H%M%S')}.json"
        atomic_write_json(path, out)
        out = {"ready": out["ready"], "gpu_placement": out["gpu_placement"], "report": str(path)}
        rc = 0 if all(out["ready"].values()) else 1
    else:
        out = stop(cfg, only)
        rc = 0
    print(json.dumps(out, indent=1, default=str)[:12000])
    return rc


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
