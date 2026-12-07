"""Real-time terminal progress view for PARSEC-VL campaigns (no extra flag needed).

``LiveDisplay`` is started by ``runner.run_experiments`` for every individual experiment
script and every master runner / wrapper:

* interactive terminal (including tmux): a multi-bar panel redrawn in place about once per
  second at the bottom of the output; ordinary prints keep flowing above it (stdout/stderr
  are wrapped so a print first erases the panel, then the panel is redrawn);
* redirected output (``> log``, ``nohup``, ``tee`` into a file, CI): no ANSI codes, one compact
  summary line every ``LOG_INTERVAL`` seconds and a final summary.

The view reads the in-memory campaign document of ``progress`` (no file I/O), and samples the
GPUs with one ``nvidia-smi`` query every ``GPU_INTERVAL`` seconds in its own daemon thread, so
the experiment threads do no extra work. ``PARSEC_PROGRESS=off`` disables the view (progress
files are still written); ``PARSEC_PROGRESS=log`` forces the log form on a terminal.

The same rendering is used by ``python -m openvlharness.parsec_vl.agentic.monitor <run>`` from
another terminal (it reads ``campaign_progress.json``).
"""

from __future__ import annotations

import io
import os
import shutil
import subprocess
import sys
import threading
import time
from typing import Any

from . import progress as P

REFRESH = 1.0
LOG_INTERVAL = 60.0
GPU_INTERVAL = 5.0
BAR = 20
COLORS = {"DONE": "32", "RUNNING": "33", "FAILED": "31", "PARTIAL": "35", "PENDING": "2", "SKIPPED": "2",
          "BUSY": "33", "IDLE": "32", "UNAVAILABLE": "31", "UNUSED": "2"}


# ------------------------------------------------------------------ GPU sampling
def gpu_snapshot() -> list[dict[str, Any]]:
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=index,utilization.gpu,memory.used,memory.total",
                              "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    rows = []
    for line in out.strip().splitlines():
        try:
            i, u, used, total = (x.strip() for x in line.split(","))
            rows.append({"index": int(i), "util": int(u), "mem_used_mb": int(used), "mem_total_mb": int(total)})
        except ValueError:
            continue
    return rows


def gpu_roles(replicas: list[str]) -> dict[int, tuple[str, str]]:
    """GPU index -> (role label, replica) from services.yaml (model vs tools per replica)."""
    try:
        from .services import load

        cfg = load()
    except Exception:  # noqa: BLE001 - informational
        return {}
    roles: dict[int, tuple[str, str]] = {}
    for r in replicas:
        rep = (cfg.get("replicas") or {}).get(r)
        if not rep:
            continue
        for name in rep["services"]:
            s = cfg["services"][name]
            for g in str(s.get("gpus") or "").split(","):
                if g.strip().isdigit():
                    kind = "Model" if s.get("launcher", name) == "qwen" else "Tools"
                    roles.setdefault(int(g), (f"{kind} Replica {r}", r))
    return roles


# ------------------------------------------------------------------ rendering
def _c(text: str, code: str | None, color: bool) -> str:
    return f"\x1b[{code}m{text}\x1b[0m" if color and code else text


def bar(fraction: float, width: int = BAR) -> str:
    fraction = min(max(fraction, 0.0), 1.0)
    full = int(round(fraction * width))
    return "█" * full + "░" * (width - full)


def render_lines(doc: dict, gpus: list[dict] | None = None, *, color: bool = False, width: int = 120) -> list[str]:
    if not doc:
        return ["PARSEC-VL | waiting for campaign progress ..."]
    t = doc.get("totals") or {}
    st = doc.get("experiment_states") or {}
    pct = (t.get("percent") or 0.0) / 100.0
    eta = doc.get("eta_s")
    head = f"PARSEC-VL | {doc.get('title')} | run {doc.get('run_id')}"
    if (doc.get("sessions") or 1) > 1:
        head += f" | session {doc['sessions']} (resumed)"
    if doc.get("finished"):
        head += f" | {doc.get('disposition') or 'EXECUTION_FINISHED'}"
        if doc.get("audit"):
            a = doc["audit"]
            head += f" (audit {a.get('passed')}/{a.get('failed')}/{a.get('warnings')} pass/fail/warn)"
    lines = [_c(head, "1", color), "",
             f"Overall   [{bar(pct)}] {100 * pct:5.1f}%   {t.get('completed', 0)}/{t.get('planned', 0)} rollouts",
             f"Elapsed: {P.fmt_duration(doc.get('elapsed_s'))} | Remaining: "
             + ("—" if doc.get("finished") else (f"~{P.fmt_duration(eta)}" if eta is not None else "Calculating..."))
             + (f" | Est. completion: {doc['estimated_completion']}" if doc.get("estimated_completion") else ""),
             f"Completed: {t.get('completed', 0)}/{t.get('planned', 0)} | Executed: {t.get('new', 0)} | "
             f"Reused: {t.get('reused', 0)} | Resumed: {t.get('skipped_done', 0)} | Success: {t.get('success', 0)} | "
             f"Failed: {t.get('failure', 0)} | Timeout: {t.get('timeout', 0)} | Blocked: {t.get('blocked', 0)}",
             f"Experiments: {st.get('DONE', 0)} done, {st.get('RUNNING', 0)} running, {st.get('PENDING', 0)} pending, "
             f"{st.get('FAILED', 0)} failed, {st.get('SKIPPED', 0)} skipped"
             + (f", {st['PARTIAL']} partial" if st.get("PARTIAL") else ""), ""]
    for eid, e in doc.get("experiments", {}).items():
        planned = e.get("planned") or 0
        frac = e["completed"] / planned if planned else (1.0 if e["state"] in ("DONE", "SKIPPED") else 0.0)
        name = (e.get("name") or "")[:22]
        state = e["state"]
        tail = state
        if state == "RUNNING":
            tail = f"ETA {P.fmt_duration(e.get('eta_s'))}" if e.get("eta_s") is not None else "ETA Calculating..."
        elif state == "PENDING" and e.get("eta_s"):
            tail = f"PENDING (~{P.fmt_duration(e['eta_s'])})"
        lines.append(f"{eid:5s} {name:22s} [{bar(frac)}] {100 * frac:4.0f}% "
                     f"{_c(f'{tail:22s}', COLORS.get(state), color)} {e['completed']}/{planned}")
        if state == "RUNNING":
            cur = " · ".join(_cur(c) for c in e.get("current") or []) or "—"
            lines.append(f"      now: {cur}")
            if e.get("answers"):
                lines.append(f"      answers generated {e['answers']} (errors {e.get('answer_errors', 0)})")
            lines.append(f"      ok {e['success']} | failed {e['failure']} | timeout {e['timeout']} | reused "
                         f"{e['reused']} | resumed {e['skipped_done']} | avg {e.get('avg_rollout_s') or '—'} s/rollout | "
                         f"{e.get('rate_per_min') or '—'} rollouts/min | elapsed {P.fmt_duration(e.get('elapsed_s'))}")
    for name, stg in (doc.get("stages") or {}).items():
        tot = stg.get("total") or 0
        frac = (stg.get("done") or 0) / tot if tot else 0.0
        extra = " | ".join(f"{k} {v}" for k, v in stg.items() if k not in ("done", "total", "updated") and v is not None)
        lines.append(f"stage {name[:28]:28s} [{bar(frac)}] {stg.get('done', 0)}/{tot}" + (f" | {extra}" if extra else ""))
    replicas = doc.get("replicas_configured") or []
    roles = gpu_roles(replicas)
    rep_state = doc.get("replicas") or {}
    if gpus:
        lines.append("")
        live_running = any(e["state"] == "RUNNING" and e.get("class") == "live"
                           for e in doc.get("experiments", {}).values())
        for g in gpus:
            role, r = roles.get(g["index"], ("not used by this campaign", None))
            if r is None:
                status = "UNUSED"
            elif r in rep_state:
                status = rep_state[r].get("status") or "IDLE"
            else:
                status = "BUSY" if live_running and not doc.get("finished") else "IDLE"
            rate = (rep_state.get(r) or {}).get("rate_per_min") if r else None
            jobs = _cur((rep_state.get(r) or {}).get("current")) if r and (rep_state.get(r) or {}).get("current") else ""
            lines.append(f"GPU {g['index']} | {role:22s} | {_c(f'{status:11s}', COLORS.get(status), color)} | "
                         f"util {g['util']:3d}% | mem {g['mem_used_mb'] / 1024:5.1f}/{g['mem_total_mb'] / 1024:4.1f} GB"
                         + (f" | {rate} rollouts/min" if rate else "") + (f" | {jobs}" if jobs and "Model" in role else ""))
    if doc.get("current_blockers"):
        lines += ["", _c(f"Blockers: {doc['current_blockers']}", "31", color)]
    return [ln if len(_strip(ln)) <= width else ln[: width + (len(ln) - len(_strip(ln))) - 1] + "…" for ln in lines]


def _strip(s: str) -> str:
    import re

    return re.sub(r"\x1b\[[0-9;]*m", "", s)


def _cur(c: dict | None) -> str:
    if not c:
        return ""
    what = c.get("dataset") or c.get("plan_id") or c.get("tool") or "?"
    if isinstance(what, str) and len(what) > 28:
        what = what[:27] + "…"
    meth = "/".join(str(x) for x in (c.get("method"), c.get("variant")) if x)
    return f"{c.get('replica')}: {what} {meth}".strip()


def summary_line(doc: dict) -> str:
    t = doc.get("totals") or {}
    running = [f"{eid} {100 * e['completed'] / e['planned']:.0f}%" for eid, e in doc.get("experiments", {}).items()
               if e["state"] == "RUNNING" and e.get("planned")]
    eta = doc.get("eta_s")
    return (f"[progress {time.strftime('%H:%M:%S')}] {doc.get('run_id')} {t.get('percent', 0)}% "
            f"({t.get('completed', 0)}/{t.get('planned', 0)}) | running {', '.join(running) or '—'} | "
            f"executed {t.get('new', 0)} reused {t.get('reused', 0)} failed {t.get('failure', 0)} | elapsed "
            f"{P.fmt_duration(doc.get('elapsed_s'))} | remaining "
            + (f"~{P.fmt_duration(eta)}" if eta is not None else "Calculating..."))


# ------------------------------------------------------------------ live display
class _Proxy(io.TextIOBase):
    """stdout/stderr wrapper: erase the panel before foreign output, redraw it afterwards."""

    def __init__(self, display: "LiveDisplay", stream) -> None:
        self._d, self._s = display, stream

    def write(self, text: str) -> int:
        with self._d.lock:
            self._d._erase()
            n = self._s.write(text)
            self._s.flush()
            if text:
                self._d.at_line_start = text.endswith("\n")
        return n

    def flush(self) -> None:
        self._s.flush()

    def isatty(self) -> bool:
        return self._s.isatty()

    def fileno(self) -> int:
        return self._s.fileno()

    @property
    def encoding(self):  # noqa: D401
        return getattr(self._s, "encoding", "utf-8")

    def __getattr__(self, name):
        return getattr(self._s, name)


class LiveDisplay:
    def __init__(self) -> None:
        setting = os.environ.get("PARSEC_PROGRESS", "auto").lower()
        self.enabled = setting not in ("off", "0", "false", "no")
        self.tty = (setting != "log" and sys.stdout.isatty() and os.environ.get("TERM", "") not in ("", "dumb"))
        self.lock = threading.RLock()
        self.height = 0
        self.at_line_start = True
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._gpus: list[dict] = []
        self._gpu_at = 0.0
        self._out = sys.stdout
        self._err = sys.stderr

    def start(self) -> "LiveDisplay":
        if not self.enabled or self._thread is not None:
            return self
        if self.tty:
            self._out, self._err = sys.stdout, sys.stderr
            sys.stdout, sys.stderr = _Proxy(self, self._out), _Proxy(self, self._err)
        self._thread = threading.Thread(target=self._loop, name="parsec-progress", daemon=True)
        self._thread.start()
        return self

    def stop(self) -> None:
        if self._thread is None:
            return
        self._stop.set()
        self._thread.join(timeout=5)
        self._thread = None
        with self.lock:
            if self.tty:
                self._draw(final=True)
                sys.stdout, sys.stderr = self._out, self._err
            else:
                doc = P.snapshot()
                if doc:
                    print(summary_line(doc), file=self._out, flush=True)

    def __enter__(self):
        return self.start()

    def __exit__(self, *exc):
        self.stop()

    # internal
    def _loop(self) -> None:
        last_log = time.monotonic()
        while not self._stop.wait(REFRESH):
            try:
                if time.monotonic() - self._gpu_at >= GPU_INTERVAL:
                    self._gpus = gpu_snapshot()
                    self._gpu_at = time.monotonic()
                if self.tty:
                    with self.lock:
                        self._draw()
                elif time.monotonic() - last_log >= LOG_INTERVAL:
                    last_log = time.monotonic()
                    doc = P.snapshot()
                    if doc:
                        print(summary_line(doc), file=self._out, flush=True)
            except Exception:  # noqa: BLE001 - the view must never stop a campaign
                pass

    def _erase(self) -> None:
        if self.height:
            self._out.write(f"\x1b[{self.height}F\x1b[J")
            self.height = 0

    def _draw(self, final: bool = False) -> None:
        if not self.at_line_start:
            return
        doc = P.snapshot()
        cols = shutil.get_terminal_size((120, 40)).columns
        rows = shutil.get_terminal_size((120, 40)).lines
        lines = render_lines(doc, self._gpus, color=True, width=max(cols - 1, 40))
        if not final and len(lines) > rows - 2:
            lines = lines[: max(rows - 3, 5)] + ["… (more: see CAMPAIGN_PROGRESS.md)"]
        self._erase()
        self._out.write("\n".join(lines) + "\n")
        self._out.flush()
        self.height = 0 if final else len(lines)
