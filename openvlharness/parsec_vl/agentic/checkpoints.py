"""Atomic persistence, append-only result logs, resume compatibility and exact reuse.

Every rollout record is appended (and fsynced) to ``raw_results.jsonl`` the moment
it finishes; an interrupted experiment loses at most the rollout in flight. The
checkpoint file holds the experiment's *configuration fingerprint*; resuming into a
directory whose fingerprint differs is refused (no silent merging of incompatible
results). Reuse across experiments is allowed only for byte-identical rollout
configuration fingerprints and is recorded with REUSED_FROM provenance.
"""

from __future__ import annotations

import json
import os
import tempfile
import threading
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from .run_identity import canonical, utc_now

_lock = threading.Lock()


def atomic_write_text(path: Path, text: str) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def atomic_write_json(path: Path, value: Any) -> None:
    atomic_write_text(path, json.dumps(json.loads(canonical(value)), indent=1, ensure_ascii=False) + "\n")


def read_json(path: Path, default: Any = None) -> Any:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def append_jsonl(path: Path, record: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    line = (canonical(record) + "\n").encode()
    with _lock, path.open("a+b") as stream:
        if stream.tell():
            stream.seek(-1, os.SEEK_END)
            if stream.read(1) != b"\n":
                stream.write(b"\n")
        stream.write(line)
        stream.flush()
        os.fsync(stream.fileno())


def read_jsonl(path: Path) -> list[dict]:
    path = Path(path)
    if not path.is_file():
        return []
    rows = []
    for number, line in enumerate(path.read_bytes().splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except (ValueError, UnicodeDecodeError):
            # A torn final line from an interrupted write is ignored (and reported).
            rows.append({"_corrupt_line": number})
    return rows


class IncompatibleResume(RuntimeError):
    pass


class Checkpoint:
    """Per-experiment checkpoint: configuration identity + completed rollout keys."""

    def __init__(self, directory: Path, config_fingerprint: str, *, resume: bool, identity: dict) -> None:
        self.directory = Path(directory)
        self.path = self.directory / "checkpoints" / "checkpoint.json"
        self.results = self.directory / "raw_results.jsonl"
        stored = read_json(self.path)
        if stored is not None:
            if not resume:
                raise IncompatibleResume(
                    f"{self.directory} already holds results; pass --resume to continue it or choose a new --run-id")
            if stored.get("config_fingerprint") != config_fingerprint:
                raise IncompatibleResume(
                    f"refusing to resume {self.directory}: configuration fingerprint "
                    f"{stored.get('config_fingerprint')} != {config_fingerprint} (create a new run)")
            for key in ("dataset_revisions", "sample_manifest", "source_practical_aggregate"):
                if key in identity and key in stored.get("identity", {}) and stored["identity"][key] != identity[key]:
                    raise IncompatibleResume(f"refusing to resume {self.directory}: {key} changed")
        self.config_fingerprint = config_fingerprint
        self.identity = identity
        self.done: dict[str, dict] = {}
        from .result_schema import scientific_terminal

        # Only executed outcomes are final; blocked dispositions (missing service,
        # authorization, priority, wall budget) are attempted again on resume.
        for row in read_jsonl(self.results):
            if "rollout_key" in row and scientific_terminal(row):
                self.done[row["rollout_key"]] = row
        self._write("RUNNING")

    def _write(self, state: str) -> None:
        atomic_write_json(self.path, {"config_fingerprint": self.config_fingerprint, "identity": self.identity,
                                      "state": state, "completed_rollouts": len(self.done), "updated": utc_now()})

    def completed(self, rollout_key: str) -> bool:
        return rollout_key in self.done

    def record(self, row: dict) -> None:
        from .result_schema import scientific_terminal

        append_jsonl(self.results, row)
        if scientific_terminal(row):
            self.done[row["rollout_key"]] = row
        self._write("RUNNING")

    def close(self, state: str) -> None:
        self._write(state)


class ReuseIndex:
    """Rollout-fingerprint index over every experiment directory of one run.

    Outcome-independent (2026-12-07 correction): every executed configuration with a terminal
    *scientific* disposition is reusable, failures included (PARTIAL, TIMEOUT, a tool's own failed
    result, ...). Before the correction only successes were indexed, so an identical configuration
    that had failed was executed again in the next experiment while an identical success was copied:
    a selection asymmetry in favour of success. Infrastructure failures (``result_schema.
    INFRASTRUCTURE_FAILURE_CLASSES``) are still not reused, exactly like resume.
    """

    def __init__(self, run_dir: Path, *, source: Path | None = None, shard: str | None = None) -> None:
        self.run_dir = Path(run_dir)
        self.source = Path(source) if source is not None else self.run_dir
        self.shard = shard
        self.rows: dict[str, dict] = {}
        self.refresh()

    @staticmethod
    def reusable(row: dict) -> bool:
        from .result_schema import scientific_terminal

        return not row.get("reused_from") and "rollout_fingerprint" in row and scientific_terminal(row)

    def refresh(self) -> "ReuseIndex":
        """Re-read the run's records (records merged from replica workers since the last read)."""
        paths = [path for root in dict.fromkeys((self.run_dir, self.source)) for path in root.glob("*/*/raw_results.jsonl")]
        if self.shard:
            paths.extend(self.run_dir.glob(f"*/*/shards/{self.shard}/raw_results.jsonl"))
        for path in paths:
            self.add(read_jsonl(path))
        return self

    def find(self, rollout_fingerprint: str) -> dict | None:
        return self.rows.get(rollout_fingerprint)

    def add(self, rows: Iterable[dict]) -> None:
        for row in rows:
            if self.reusable(row):
                self.rows.setdefault(row["rollout_fingerprint"], row)
