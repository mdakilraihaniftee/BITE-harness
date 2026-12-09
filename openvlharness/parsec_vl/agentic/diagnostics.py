"""Bounded deployment diagnostics (refinement §62-65): cross-tool contention on the shared
perception GPU and one-versus-two-replica throughput.

``resources.yaml`` declares one capacity-1 pool per perception tool, although SAM3, OCR and Depth
of one replica share a physical GPU. This diagnostic measures whether concurrent requests to
*different* tools of one replica slow each other down. It never triggers deliberate OOM: requests
are ordinary development-image calls, at most three concurrent (one per tool), a fixed number of
rounds, on the replica's own services only.

* ``contention`` — per tool, ``rounds`` isolated calls (median service latency), then every pair
  and the triple concurrently for ``rounds`` rounds; reports the per-tool slowdown ratio
  (concurrent / isolated median) and a decision: if any pair's median slowdown exceeds
  ``SLOWDOWN_THRESHOLD`` the shared perception GPU should be modelled as a joint resource group
  (recorded as a recommendation; the scheduler configuration is changed only by the researcher).
* ``throughput`` — a fixed batch of mixed perception calls executed (a) entirely on one replica and
  (b) split between two replicas, each replica in its own process with its own endpoints; reports
  wall time and calls/s. A measured ratio is reported as measured, never asserted as 2x.

Development images only (``services._dev_images``); every result is labelled PILOT/DIAGNOSTIC.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics as st
import subprocess
import sys
import threading
import time
from itertools import combinations
from pathlib import Path
from typing import Any

from .checkpoints import atomic_write_json
from .run_identity import REPO

GPU_TOOLS = ("Visual_Grounding_Tool", "OCR_Tool", "Depth_Estimation_Tool")
SLOWDOWN_THRESHOLD = 1.30   # declared before measurement
LOG_DIR = REPO / "outputs/parsec_vl/_diagnostics"


def _requests(images: dict[str, str]) -> dict[str, tuple[dict, dict]]:
    single = {"input_image_1": images["single"]}
    return {"Visual_Grounding_Tool": ({"image_id": "input_image_1", "query": "object"}, single),
            "OCR_Tool": ({"image_id": "input_image_1"}, single),
            "Depth_Estimation_Tool": ({"image_id": "input_image_1"}, single)}


def _setup(replica: str, agent_config: str, work: Path | None = None):
    from . import services as S
    from .live_tools import LiveTools

    cfg = S.load()
    os.environ.update(S.replica_env(cfg, replica))
    images, ids = S._dev_images(work or REPO / cfg["log_dir"] / "verify" / "_images")
    return LiveTools(agent_config), _requests(images), ids, cfg


def _timed(tools, tool, args, imgs) -> dict:
    from .services import call_tool

    t0 = time.monotonic()
    try:
        r = call_tool(tools, tool, args, imgs)
    except Exception as exc:  # noqa: BLE001
        r = {"ok": False, "error": f"{type(exc).__name__}: {exc}"[:200]}
    r["wall_s"] = time.monotonic() - t0
    return r


def _concurrent(tools, reqs, names) -> dict[str, dict]:
    out: dict[str, dict] = {}

    def one(n):
        out[n] = _timed(tools, n, *reqs[n])
    th = [threading.Thread(target=one, args=(n,)) for n in names]
    for t in th:
        t.start()
    for t in th:
        t.join()
    return out


def contention(replica: str, rounds: int, agent_config: str, *, work: Path | None = None) -> dict[str, Any]:
    tools, reqs, ids, _ = _setup(replica, agent_config, work)
    sampler = _Sampler()
    sampler.start()
    for n in GPU_TOOLS:                       # warm-up (excluded)
        _timed(tools, n, *reqs[n])
    iso = {n: [_timed(tools, n, *reqs[n]) for _ in range(rounds)] for n in GPU_TOOLS}
    iso_med = {n: st.median(r["wall_s"] for r in rs) for n, rs in iso.items()}
    groups = [tuple(c) for k in (2, 3) for c in combinations(GPU_TOOLS, k)]
    conc: dict[str, Any] = {}
    errors = sum(not r.get("ok") for rs in iso.values() for r in rs)
    for g in groups:
        runs = [_concurrent(tools, reqs, g) for _ in range(rounds)]
        errors += sum(not r.get("ok") for run in runs for r in run.values())
        conc["+".join(g)] = {n: {"median_wall_s": round(st.median(run[n]["wall_s"] for run in runs), 4),
                                 "slowdown": round(st.median(run[n]["wall_s"] for run in runs) / iso_med[n], 3)}
                             for n in g}
    sampler.stop.set()
    pair_max = max(v["slowdown"] for k, d in conc.items() if k.count("+") == 1 for v in d.values())
    triple_max = max(v["slowdown"] for k, d in conc.items() if k.count("+") == 2 for v in d.values())
    return {"diagnostic": "cross_tool_contention", "label": "DIAGNOSTIC (development images)", "replica": replica,
            "inputs": ids, "rounds": rounds, "threshold": SLOWDOWN_THRESHOLD,
            "isolated_median_s": {n: round(v, 4) for n, v in iso_med.items()},
            "concurrent": conc, "max_pair_slowdown": pair_max, "max_triple_slowdown": triple_max,
            "errors": errors, "resources": sampler.summary(),
            "memory_safety": "three-tool concurrency = one ordinary request per service (the services preallocate "
                             "their weights); GPU memory is sampled at 1 Hz and reported (gpu_mem_max_mib)",
            "decision": ("SHARED_GPU_GROUP_RECOMMENDED: concurrent different-tool requests on one replica slow "
                         "each other beyond the declared threshold; model the perception GPU as a joint group "
                         "or report the per-tool pools as an approximation") if pair_max > SLOWDOWN_THRESHOLD else
                        ("PER_TOOL_POOLS_ADEQUATE: concurrent different-tool slowdown within the declared "
                         "threshold; independent capacity-1 pools are a defensible approximation"),
            "measured_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}


def batch(replica: str, calls: int, workers: int, agent_config: str) -> dict[str, Any]:
    """Execute ``calls`` mixed perception calls on one replica with ``workers`` threads."""
    tools, reqs, _, _ = _setup(replica, agent_config)
    for n in GPU_TOOLS:
        _timed(tools, n, *reqs[n])
    queue = [GPU_TOOLS[i % len(GPU_TOOLS)] for i in range(calls)]
    lock = threading.Lock()
    res: list[dict] = []

    def worker():
        while True:
            with lock:
                if not queue:
                    return
                n = queue.pop(0)
            r = _timed(tools, n, *reqs[n])
            with lock:
                res.append(r)
    t0 = time.monotonic()
    th = [threading.Thread(target=worker) for _ in range(workers)]
    for t in th:
        t.start()
    for t in th:
        t.join()
    wall = time.monotonic() - t0
    lat = [r["wall_s"] for r in res if r.get("ok")]
    svc = [r.get("service_s") for r in res if r.get("ok") and r.get("service_s") is not None]
    return {"replica": replica, "calls": calls, "workers": workers, "wall_s": round(wall, 3),
            "errors": sum(not r.get("ok") for r in res),
            "call_wall_median_s": round(st.median(lat), 4) if lat else None,
            "service_median_s": round(st.median(svc), 4) if svc else None,
            "client_queue_median_s": round(st.median(a - b for a, b in zip(lat, svc)), 4) if lat and svc else None}


class _Sampler(threading.Thread):
    """1 Hz GPU utilization (nvidia-smi) and CPU load-average samples while a measurement runs."""

    def __init__(self):
        super().__init__(daemon=True)
        self.stop, self.gpu, self.load = threading.Event(), [], []

    def run(self):
        while not self.stop.is_set():
            try:
                out = subprocess.run(["nvidia-smi", "--query-gpu=index,utilization.gpu,memory.used",
                                      "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=5).stdout
                self.gpu.append({int(a): (float(b), float(c)) for a, b, c in
                                 (x.split(",") for x in out.strip().splitlines())})
            except Exception:  # noqa: BLE001 - diagnostic only
                pass
            self.load.append(os.getloadavg()[0])
            self.stop.wait(1.0)

    def summary(self) -> dict:
        gpus = sorted({g for s in self.gpu for g in s})
        return {"samples": len(self.gpu),
                "gpu_util_mean_pct": {g: round(st.mean(s[g][0] for s in self.gpu if g in s), 1) for g in gpus},
                "gpu_mem_max_mib": {g: max(s[g][1] for s in self.gpu if g in s) for g in gpus},
                "cpu_load1_mean": round(st.mean(self.load), 2) if self.load else None,
                "cpu_count": os.cpu_count()}


def _sub(replica: str, calls: int, workers: int, agent_config: str) -> subprocess.Popen:
    return subprocess.Popen([sys.executable, "-m", "openvlharness.parsec_vl.agentic.diagnostics", "batch",
                             "--replica", replica, "--calls", str(calls), "--workers", str(workers),
                             "--agent-config", agent_config], cwd=REPO, stdout=subprocess.PIPE, text=True)


def throughput(replicas: list[str], calls: int, workers: int, agent_config: str) -> dict[str, Any]:
    s1 = _Sampler()
    s1.start()
    one = json.loads(_sub(replicas[0], calls, workers, agent_config).communicate()[0].strip().splitlines()[-1])
    s1.stop.set()
    s2 = _Sampler()
    s2.start()
    t0 = time.monotonic()
    procs = [_sub(r, calls // len(replicas), workers, agent_config) for r in replicas]
    parts = [json.loads(p.communicate()[0].strip().splitlines()[-1]) for p in procs]
    s2.stop.set()
    two_wall = max(p["wall_s"] for p in parts)
    ratio = round(one["wall_s"] / two_wall, 3) if two_wall else None
    return {"diagnostic": "replica_throughput", "label": "DIAGNOSTIC (development images, perception tools only)",
            "calls": calls, "workers_per_replica": workers, "one_replica": one, "split": parts,
            "split_outer_wall_s": round(time.monotonic() - t0, 3),
            "throughput_one_calls_per_s": round(calls / one["wall_s"], 3),
            "throughput_split_calls_per_s": round(calls / two_wall, 3), "measured_speedup": ratio,
            "jobs_per_min_one": round(60 * calls / one["wall_s"], 2), "jobs_per_min_split": round(60 * calls / two_wall, 2),
            "resources_one": s1.summary(), "resources_split": s2.summary(),
            "note": "measured speedup of the perception-tool batch; process start-up excluded from wall_s; "
                    "the model endpoint is not exercised by this batch",
            "measured_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("contention", help="cross-tool contention on one replica's perception GPU")
    c.add_argument("--replica", default="A")
    c.add_argument("--rounds", type=int, default=4)
    t = sub.add_parser("throughput", help="one replica vs split across replicas")
    t.add_argument("--replicas", default="A,B")
    t.add_argument("--calls", type=int, default=24)
    t.add_argument("--workers", type=int, default=3)
    b = sub.add_parser("batch", help="(internal) one replica's batch")
    b.add_argument("--replica", required=True)
    b.add_argument("--calls", type=int, required=True)
    b.add_argument("--workers", type=int, default=3)
    for sp in (c, t, b):
        sp.add_argument("--agent-config", default="configs/parsec_vl/experiments/agent_local_tools.yaml")
    for sp in (c, t):
        sp.add_argument("--output", help="JSON path (default outputs/parsec_vl/_diagnostics/<name>_<time>.json)")
    a = p.parse_args(argv)
    if a.cmd == "batch":
        print(json.dumps(batch(a.replica, a.calls, a.workers, a.agent_config)))
        return 0
    if a.cmd == "contention":
        out = contention(a.replica, a.rounds, a.agent_config)
    else:
        out = throughput([x for x in a.replicas.split(",") if x], a.calls, a.workers, a.agent_config)
    path = Path(a.output) if a.output else LOG_DIR / f"{a.cmd}_{time.strftime('%Y%m%dT%H%M%S')}.json"
    atomic_write_json(path, out)
    print(json.dumps({k: v for k, v in out.items() if k not in ("inputs",)}, indent=1, default=str)[:6000])
    print(f"report: {path}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
