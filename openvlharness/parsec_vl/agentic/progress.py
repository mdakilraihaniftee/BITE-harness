"""Campaign progress state: ``campaign_progress.json`` / ``CAMPAIGN_PROGRESS.md`` and the live view.

One in-memory campaign document per process, guarded by a lock, is updated by every
experiment (``Progress`` objects; the concurrent offline thread included) and by the
replica controller (from the workers' shard files and ``current.json`` heartbeats). It is
written atomically to the run directory at most every ``INTERVAL`` seconds and at every
experiment boundary, and rendered by ``display.LiveDisplay`` (same process) or by
``python -m openvlharness.parsec_vl.agentic.monitor <run>`` (another terminal).

Remaining-time estimates use only throughput measured in this campaign: a rolling window of
the last ``WINDOW`` executed (not reused) rollouts per experiment. Experiments that have not
yet measured their own rate borrow the measured rate of their execution class (``live``:
model/GPU rollouts; ``offline``: replay, exact references, analysis); without any measurement
the estimate is ``None`` (shown as "Calculating..."). With ``--concurrent-offline`` the live and
offline chains overlap, so the campaign estimate is the larger of the two chains, not the sum.
On resume, completed rollouts already in the checkpoints count as completed, and the elapsed
time of earlier sessions is carried forward.
"""

from __future__ import annotations

import copy
import threading
import time
from collections import Counter, deque
from pathlib import Path
from typing import Any

from .checkpoints import atomic_write_json, atomic_write_text, read_json
from .run_identity import utc_now

INTERVAL = 15.0      # seconds between file writes (display reads memory, not the file)
WINDOW = 50          # executed rollouts in the rolling throughput window
MIN_SAMPLES = 3      # executed rollouts needed before a rate is reported
FAILED = ("PARTIAL", "TOOL_ERROR", "MODEL_ERROR", "INVALID_PLAN", "BUDGET_EXHAUSTED", "CUDA_OOM",
          "SERVICE_UNAVAILABLE", "ROUTER_FAILURE", "TOOL_PROCESS_FAILURE", "UNCLASSIFIED_EXCEPTION")

_LOCK = threading.RLock()
_STATE: dict[str, Any] = {}
_RATES: dict[str, deque] = {}          # eid -> finish times of executed rollouts (monotonic)
_DURS: dict[str, deque] = {}           # eid -> harness seconds per executed rollout
_SESSION = {"started": time.monotonic(), "last_write": 0.0, "path": None}


# ------------------------------------------------------------------ campaign level
def campaign_begin(ctx, plans: dict, skipped: dict, *, title: str | None = None) -> None:
    """Declare every experiment of the campaign (PENDING/SKIPPED) before execution starts."""
    from .registry import EXPERIMENTS

    path = Path(ctx.run_dir) / "campaign_progress.json"
    prior = read_json(path) or {}
    with _LOCK:
        _SESSION.update(started=time.monotonic(), path=path, last_write=0.0)
        _STATE.clear()
        _STATE.update({
            "run_id": Path(ctx.run_dir).name, "title": title or _title(ctx), "mode": ctx.mode,
            "deployment": getattr(ctx, "deployment", None), "replicas_configured": list(getattr(ctx, "replicas", [])),
            "concurrent_offline": bool(getattr(ctx, "concurrent_offline", False)),
            "campaign_started": prior.get("campaign_started") or utc_now(),
            "elapsed_prior_s": float(prior.get("elapsed_s") or 0.0), "sessions": int(prior.get("sessions") or 0) + 1,
            "experiments": {}, "replicas": {}, "current_blockers": [], "finished": False})
        for eid, p in plans.items():
            physical = any(j.key.get("execution_mode") in ("LIVE", "FIXED_PLAN_LIVE") and j.run is not None
                           for j in p["jobs"])
            _STATE["experiments"][eid] = _exp_entry(eid, EXPERIMENTS[eid].title, p["total"], p.get("new", 0),
                                                    "live" if physical else "offline")
        for eid, why in skipped.items():
            e = _exp_entry(eid, EXPERIMENTS[eid].title, 0, 0, "offline")
            e.update(state="SKIPPED", note=why)
            _STATE["experiments"][eid] = e
        _flush(force=True)


def campaign_end(ok: bool = True) -> None:
    with _LOCK:
        if not _STATE:
            return
        _STATE["finished"] = True
        _STATE["finished_ok"] = ok
        _STATE.setdefault("disposition", "EXECUTION_FINISHED" if ok else "EXECUTION_FAILED")
        _flush(force=True)


# Campaign dispositions (2026-12-07 correction). "100%" only means that every configuration reached a
# terminal disposition; whether the campaign is verified is decided by the strict audit.
DISPOSITIONS = ("EXECUTION_FINISHED", "EXECUTION_FAILED", "AUDIT_FAILED", "VERIFIED", "VERIFIED_WITH_WARNINGS")


def audit_disposition(audit: dict | None) -> str:
    if not audit or "failed" not in audit:
        return "EXECUTION_FINISHED"
    if audit.get("failed"):
        return "AUDIT_FAILED"
    return "VERIFIED_WITH_WARNINGS" if audit.get("warnings") else "VERIFIED"


def set_disposition(disposition: str, audit: dict | None = None, run_dir: Path | None = None) -> None:
    """Record the campaign disposition in memory (running campaign) or in the run's progress files
    (stand-alone strict audit after the campaign)."""
    summary = {k: (audit or {}).get(k) for k in ("passed", "failed", "warnings")}
    with _LOCK:
        if _STATE and (run_dir is None or Path(_SESSION.get("path") or "").parent == Path(run_dir)):
            _STATE["disposition"] = disposition
            _STATE["audit"] = summary
            _flush(force=True)
            return
    if run_dir is None:
        return
    path = Path(run_dir) / "campaign_progress.json"
    doc = read_json(path)
    if not doc:
        return
    doc["disposition"] = disposition
    doc["audit"] = summary
    atomic_write_json(path, doc)
    atomic_write_text(path.with_name("CAMPAIGN_PROGRESS.md"), render_markdown(doc))


def experiment_failed(eid: str, exc: BaseException) -> None:
    with _LOCK:
        e = _STATE.get("experiments", {}).get(eid)
        if e is not None:
            e.update(state="FAILED", note=f"{type(exc).__name__}: {exc}"[:300], current=[])
            _flush(force=True)


def set_stage(name: str, done: int, total: int, extra: dict | None = None) -> None:
    """Progress of a non-rollout stage (E1P-F plan generation and eligibility, answer generation, ...).

    Stages appear in the panel and in campaign_progress.json under ``stages``. A stage outside a
    campaign (for example the stand-alone plan preparation) is only kept in memory.
    """
    with _LOCK:
        st = _STATE.setdefault("stages", {})
        st[name] = {"done": int(done), "total": int(total), **(extra or {}), "updated": utc_now()}
        _flush()


def snapshot() -> dict:
    with _LOCK:
        doc = copy.deepcopy(_STATE)
    if doc:
        _derive(doc)
    return doc


def _title(ctx) -> str:
    suite = {"main_paper": "MAIN PAPER", "supplementary": "SUPPLEMENTARY"}.get(ctx.suite or "", "EXPERIMENT")
    scale = {"full": "FULL CAMPAIGN", "minor": "SMALL CAMPAIGN", "smoke": "SMOKE"}.get(ctx.mode, ctx.mode.upper())
    return f"{suite} — {scale}"


def _exp_entry(eid, name, planned, planned_new, klass) -> dict:
    return {"name": name, "state": "PENDING", "class": klass, "planned": planned, "planned_new": planned_new,
            "completed": 0, "new": 0, "reused": 0, "skipped_done": 0, "blocked": 0, "not_executed": 0,
            "success": 0, "failure": 0, "timeout": 0, "elapsed_s": 0.0, "avg_rollout_s": None,
            "rate_per_min": None, "current": [], "started_mono": None, "note": None}


# ------------------------------------------------------------------ experiment level
class Progress:
    """Progress of one experiment inside the campaign document."""

    def __init__(self, ctx, eid: str, planned: dict, *, replicas: list[str] | None = None) -> None:
        from .registry import EXPERIMENTS

        self.ctx, self.eid = ctx, eid
        self.replicas = replicas or list(getattr(ctx, "replicas", ["A"]))
        self.blockers: list[str] = []
        self.counts: Counter = Counter()
        self.status: Counter = Counter()
        with _LOCK:
            target = Path(ctx.run_dir) / "campaign_progress.json"
            if _STATE and _SESSION.get("path") != target:   # another run in this process: start afresh
                _STATE.clear()
            if not _STATE:      # experiment run outside run_experiments (tests, direct execute)
                _STATE.update({"run_id": Path(ctx.run_dir).name, "title": _title(ctx), "mode": ctx.mode,
                               "deployment": getattr(ctx, "deployment", None), "experiments": {}, "replicas": {},
                               "campaign_started": utc_now(), "elapsed_prior_s": 0.0, "sessions": 1,
                               "concurrent_offline": False, "current_blockers": [], "finished": False,
                               "replicas_configured": list(getattr(ctx, "replicas", []))})
                _SESSION.update(path=Path(ctx.run_dir) / "campaign_progress.json", started=time.monotonic())
            e = _STATE["experiments"].get(eid)
            if e is None:
                physical = any(j.key.get("execution_mode") in ("LIVE", "FIXED_PLAN_LIVE") and j.run is not None
                               for j in planned["jobs"])
                e = _exp_entry(eid, EXPERIMENTS[eid].title, planned["total"], planned.get("new", 0),
                               "live" if physical else "offline")
                _STATE["experiments"][eid] = e
            e.update(state="RUNNING", planned=len(planned["jobs"]), started_mono=time.monotonic(), current=[])
            _RATES[eid] = deque(maxlen=WINDOW)
            _DURS[eid] = deque(maxlen=WINDOW)
            _STATE["current_experiment"] = eid
            _flush(force=True)

    # in-process execution
    def start_job(self, job, replica: str | None = None) -> None:
        k = job.key
        with _LOCK:
            _STATE["experiments"][self.eid]["current"] = [_current(k, replica or "local")]

    def tick(self, rec: dict | None, kind: str) -> None:
        self.counts[kind] += 1
        if rec is not None:
            self.status[rec.get("status")] += 1
            if rec.get("answer_generation") and kind == "new":
                self.counts["_answers"] += 1
            if (rec.get("answer_generation") or {}).get("status") not in (None, "OK") and kind == "new":
                self.counts["_answer_errors"] += 1
        with _LOCK:
            if kind == "new":
                _RATES[self.eid].append(time.monotonic())
                w = ((rec or {}).get("timing") or {}).get("wall_seconds_harness")
                if w is not None:
                    _DURS[self.eid].append(float(w))
            self._store()
            _flush()

    # replica controller
    def set_external(self, counts: dict, status: dict, recent_times: list[float], blockers: list[str],
                     per_replica: dict | None = None, current: list[dict] | None = None,
                     durations: list[float] | None = None) -> None:
        keep = {k: v for k, v in self.counts.items() if str(k).startswith("_")}
        self.counts = Counter({**keep, **counts})
        self.status = Counter(status)
        self.blockers = blockers
        with _LOCK:
            _RATES[self.eid] = deque(sorted(recent_times)[-WINDOW:], maxlen=WINDOW)
            if durations:
                _DURS[self.eid] = deque(durations[-WINDOW:], maxlen=WINDOW)
            if per_replica is not None:
                _STATE["replicas"].update(per_replica)
            if current is not None:
                _STATE["experiments"][self.eid]["current"] = current
            _STATE["current_blockers"] = blockers
            self._store()
            _flush()

    def finish(self, counts: dict) -> None:
        keep = {k: v for k, v in self.counts.items() if str(k).startswith("_")}
        self.counts = Counter({**{k: v for k, v in counts.items() if v}, **keep})
        with _LOCK:
            e = _STATE["experiments"][self.eid]
            self._store()
            incomplete = counts.get("not_executed", 0) > 0 or bool(self.blockers)
            e.update(state="PARTIAL" if incomplete else "DONE", current=[])
            for r in _STATE.get("replicas", {}).values():
                r["current"] = None
                if r.get("status") == "BUSY":
                    r["status"] = "IDLE"
            _STATE["current_blockers"] = self.blockers
            _flush(force=True)

    def _store(self) -> None:
        e = _STATE["experiments"][self.eid]
        c, s = self.counts, self.status
        e["answers"] = c.get("_answers", 0)
        e["answer_errors"] = c.get("_answer_errors", 0)
        e.update(completed=sum(v for k, v in c.items() if not str(k).startswith("_")), new=c.get("new", 0), reused=c.get("reused", 0),
                 skipped_done=c.get("skipped_done", 0), blocked=c.get("blocked", 0),
                 not_executed=c.get("not_executed", 0),
                 success=sum(v for k, v in s.items() if str(k).startswith("COMPLETED")),
                 failure=sum(s.get(k, 0) for k in FAILED), timeout=s.get("TIMEOUT", 0))
        if e.get("started_mono"):
            e["elapsed_s"] = round(time.monotonic() - e["started_mono"], 1)
        d = _DURS.get(self.eid)
        e["avg_rollout_s"] = round(sum(d) / len(d), 3) if d else None
        e["rate_per_min"] = _rate(_RATES.get(self.eid))
        # resume: rollouts already completed in earlier sessions need no execution
        e["remaining_new"] = max(e["planned_new"] - e["new"], 0) if e["planned_new"] else \
            max(e["planned"] - e["completed"], 0)


def _current(k: dict, replica: str) -> dict:
    return {"replica": replica, "dataset": k.get("dataset"), "question_id": k.get("question_id"),
            "plan_id": k.get("plan_id"), "method": k.get("method"),
            "variant": None if k.get("variant") in (None, "-") else k.get("variant"),
            "tool": k.get("tool"), "since": utc_now()}


def _rate(times) -> float | None:
    if not times or len(times) < MIN_SAMPLES:
        return None
    span = times[-1] - times[0]
    return round((len(times) - 1) / span * 60, 3) if span > 0 else None


# ------------------------------------------------------------------ derived figures (ETA)
def _derive(doc: dict) -> None:
    exps = doc.get("experiments", {})
    class_rate: dict[str, float] = {}
    for e in exps.values():
        if e.get("rate_per_min"):
            class_rate[e["class"]] = max(class_rate.get(e["class"], 0.0), e["rate_per_min"])
    chains: dict[str, float | None] = {"live": 0.0, "offline": 0.0}
    for e in exps.values():
        if e["state"] in ("DONE", "SKIPPED", "FAILED", "PARTIAL"):
            e["eta_s"] = 0.0 if e["state"] != "FAILED" else None
            continue
        rem = e.get("remaining_new", e.get("planned_new") or 0)
        rate = e.get("rate_per_min") or class_rate.get(e["class"])
        if rem == 0:
            e["eta_s"] = 0.0
        elif rate:
            e["eta_s"] = round(rem / rate * 60, 1)
        else:
            e["eta_s"] = None
        if chains[e["class"]] is not None:
            chains[e["class"]] = None if e["eta_s"] is None else chains[e["class"]] + e["eta_s"]
    if any(v is None for v in chains.values()):
        eta = None
    else:
        eta = max(chains.values()) if doc.get("concurrent_offline") else sum(chains.values())
    planned = sum(e["planned"] for e in exps.values())
    completed = sum(min(e["completed"], e["planned"]) for e in exps.values())
    session = time.monotonic() - _SESSION["started"]
    elapsed = (doc.get("elapsed_prior_s") or 0.0) + session
    doc["totals"] = {
        "planned": planned, "completed": completed, "remaining": max(planned - completed, 0),
        "percent": round(100.0 * completed / planned, 1) if planned else 100.0,
        "new": sum(e["new"] for e in exps.values()), "reused": sum(e["reused"] for e in exps.values()),
        "skipped_done": sum(e["skipped_done"] for e in exps.values()),
        "blocked": sum(e["blocked"] + e["not_executed"] for e in exps.values()),
        "success": sum(e["success"] for e in exps.values()), "failure": sum(e["failure"] for e in exps.values()),
        "timeout": sum(e["timeout"] for e in exps.values())}
    states = Counter(e["state"] for e in exps.values())
    doc["experiment_states"] = {k: states.get(k, 0) for k in ("DONE", "RUNNING", "PENDING", "FAILED", "SKIPPED",
                                                              "PARTIAL")}
    doc["elapsed_s"] = round(elapsed, 1)
    doc["eta_s"] = 0.0 if doc.get("finished") else eta
    doc["estimated_completion"] = (time.strftime("%Y-%m-%d %H:%M", time.localtime(time.time() + eta))
                                   if eta is not None and not doc.get("finished") else None)
    doc["updated"] = utc_now()


def _flush(force: bool = False) -> None:
    now = time.monotonic()
    path = _SESSION.get("path")
    if path is None or (not force and now - _SESSION["last_write"] < INTERVAL):
        return
    _SESSION["last_write"] = now
    doc = copy.deepcopy(_STATE)
    _derive(doc)
    for e in doc.get("experiments", {}).values():
        e.pop("started_mono", None)
    try:
        doc["gpu_assignment"] = _gpu_assignment(doc.get("replicas_configured") or [])
        atomic_write_json(path, doc)
        atomic_write_text(path.with_name("CAMPAIGN_PROGRESS.md"), render_markdown(doc))
    except OSError:
        pass   # progress files are informational; never interrupt the campaign


_GPU_ASSIGNMENT: dict = {}


def _gpu_assignment(replicas: list[str]) -> dict[str, Any]:
    key = ",".join(replicas)
    if key in _GPU_ASSIGNMENT:
        return _GPU_ASSIGNMENT[key]
    try:
        from .services import load

        cfg = load()
        out = {r: {n: cfg["services"][n]["gpus"] for n in cfg["replicas"][r]["services"]}
               for r in replicas if r in (cfg.get("replicas") or {})}
    except Exception:  # noqa: BLE001 - informational
        out = {}
    _GPU_ASSIGNMENT[key] = out
    return out


# ------------------------------------------------------------------ text rendering
def fmt_duration(seconds: float | None) -> str:
    if seconds is None:
        return "Calculating..."
    s = int(round(seconds))
    if s < 60:
        return f"{s}s"
    h, m = divmod(s // 60, 60)
    return f"{h}h {m:02d}m" if h else f"{m}m {s % 60:02d}s"


def render_markdown(doc: dict) -> str:
    t = doc.get("totals") or {}
    st = doc.get("experiment_states") or {}
    L = [f"# Campaign progress — {doc.get('run_id')} ({doc.get('title')})", "",
         f"Updated: {doc.get('updated')} — session {doc.get('sessions')}"
         + (f" — {doc.get('disposition') or 'EXECUTION_FINISHED'}" if doc.get("finished") else ""),
         *([f"Audit: {doc['audit'].get('passed')} pass / {doc['audit'].get('failed')} fail / "
            f"{doc['audit'].get('warnings')} warn"] if doc.get("audit") else []),
         *(["Note: 100% means every configuration reached a terminal disposition (including failures and "
            "not-applicable arms); it does not mean every execution succeeded or that the run is verified."]
           if doc.get("finished") else []),
         f"Overall: {t.get('percent')}% ({t.get('completed')}/{t.get('planned')} rollouts; remaining "
         f"{t.get('remaining')})",
         f"Elapsed: {fmt_duration(doc.get('elapsed_s'))} — remaining: ~{fmt_duration(doc.get('eta_s'))}"
         + (f" — estimated completion {doc['estimated_completion']}" if doc.get("estimated_completion") else ""),
         f"Experiments: done {st.get('DONE')}, running {st.get('RUNNING')}, pending {st.get('PENDING')}, "
         f"failed {st.get('FAILED')}, partial {st.get('PARTIAL')}, skipped {st.get('SKIPPED')}",
         f"Rollouts: executed {t.get('new')}, reused {t.get('reused')}, already done (resume) {t.get('skipped_done')}, "
         f"blocked {t.get('blocked')}, success {t.get('success')}, failure {t.get('failure')}, timeout {t.get('timeout')}",
         f"Deployment: {doc.get('deployment')}; GPU assignment: {doc.get('gpu_assignment')}",
         f"Current blockers: {doc.get('current_blockers') or 'none'}", "",
         "| Experiment | State | Progress | Completed/Planned | Executed | Reused | Failed | Timeout | Avg s/rollout | "
         "Rollouts/min | Elapsed | ETA | Running now |", "|---" * 13 + "|"]
    for eid, e in doc.get("experiments", {}).items():
        pct = 100.0 * e["completed"] / e["planned"] if e["planned"] else 100.0
        cur = "; ".join(_current_label(c) for c in e.get("current") or []) or "—"
        L.append(f"| {eid} {e['name']} | {e['state']} | {pct:.0f}% | {e['completed']}/{e['planned']} | {e['new']} | "
                 f"{e['reused']} | {e['failure']} | {e['timeout']} | {e.get('avg_rollout_s') or '—'} | "
                 f"{e.get('rate_per_min') or '—'} | {fmt_duration(e.get('elapsed_s'))} | "
                 f"{fmt_duration(e.get('eta_s')) if e['state'] not in ('DONE', 'SKIPPED') else '—'} | {cur} |")
    if doc.get("replicas"):
        L += ["", "| Replica | Status | Completed | Rollouts/min | Running now |", "|---|---|---:|---:|---|"]
        for r, v in sorted(doc["replicas"].items()):
            L.append(f"| {r} | {v.get('status')} | {v.get('completed')} | {v.get('rate_per_min') or '—'} | "
                     f"{_current_label(v.get('current')) if v.get('current') else '—'} |")
    L += ["", f"ETA: rolling window of the last {WINDOW} executed rollouts per experiment (class rate before an "
          "experiment's own measurement); 'Calculating...' = not yet measurable.", ""]
    return "\n".join(L) + "\n"


def _current_label(c: dict | None) -> str:
    if not c:
        return "—"
    parts = [c.get("dataset") or c.get("plan_id") or c.get("tool"), c.get("method"), c.get("variant")]
    return f"{c.get('replica')}: " + " / ".join(str(p) for p in parts if p)
