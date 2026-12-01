"""Benchmark explorer data for the Studio: catalog, frozen suite examples, coverage.

Everything returned here is label-free. Reference values, per-row correctness and
aggregate scores are never included; they stay behind the evaluator-only reference
endpoint. Listing never loads datasets or triggers downloads; only an explicit preview
loads one local dataset (cached, local-only).
"""

from __future__ import annotations

import json
import threading
import time
from pathlib import Path
from typing import Any

from .replay import list_runs, read_json

_EXAMPLE_FIELDS = (
    "row_position", "official_sample_id", "image_count", "task_type", "answer_format", "subtype",
    "group_id", "added_for", "interleaving", "formatted_prompt_hash",
)
_RUN_FINAL = {"COMPLETED", "FAILED", "BUDGET_EXHAUSTED", "TIMED_OUT", "CANCELLED"}


class BenchmarkIndex:
    """Suite-aware explorer index for one Studio runs directory."""

    def __init__(self, runs_root: Path, dataset_loader=None, ttl: float = 5.0) -> None:
        self.root = runs_root
        manifest = runs_root.parent / "manifest.json"
        self.suite_root = runs_root.parent if manifest.is_file() else None
        self.loader = dataset_loader
        self.ttl = ttl
        self._lock = threading.Lock()
        self._catalog: tuple[float, list[dict[str, Any]]] | None = None
        self._datasets: dict[str, Any] = {}

    # ---- suite -----------------------------------------------------------------------
    def manifest(self) -> dict[str, Any] | None:
        if self.suite_root is None:
            return None
        data = read_json(self.suite_root / "manifest.json", None)
        return data if isinstance(data, dict) and data.get("schema_version") == "parsec.benchmark-suite.v1" else None

    def _selection(self, dataset: str) -> dict[str, Any] | None:
        if self.suite_root is None:
            return None
        return read_json(self.suite_root / dataset / "selected_examples.json", None)

    def _status(self, dataset: str) -> dict[str, Any]:
        if self.suite_root is None:
            return {"examples": {}}
        return read_json(self.suite_root / dataset / "status.json", None) or {"examples": {}}

    def _evaluation_status(self, dataset: str) -> str:
        if self.suite_root is None:
            return "NOT_EVALUATED"
        summary = read_json(self.suite_root / dataset / "evaluation" / "summary.json", None)
        return summary.get("status", "NOT_EVALUATED") if isinstance(summary, dict) else "NOT_EVALUATED"

    def _runs_by_example(self) -> dict[tuple[str, int], list[dict[str, Any]]]:
        index: dict[tuple[str, int], list[dict[str, Any]]] = {}
        for run in list_runs(self.root):
            task = run.get("dataset_task") or {}
            if task.get("dataset") is None or task.get("row_position") is None:
                continue
            config = run.get("effective_config") or {}
            scheduler = (config.get("tool_scheduler") or {}) if isinstance(config.get("tool_scheduler"), dict) else {}
            index.setdefault((task["dataset"], int(task["row_position"])), []).append({
                "run_id": run["run_id"], "status": run["status"], "created_at": run.get("created_at"),
                "workers": run.get("worker_count"), "scheduler": scheduler.get("policy", "off"),
                "evidence_category": task.get("evidence_category"),
                "answer_ready_seconds": run.get("answer_ready_seconds"),
            })
        return index

    # ---- catalog ---------------------------------------------------------------------
    def benchmarks(self) -> dict[str, Any]:
        with self._lock:
            if self._catalog is not None and time.monotonic() - self._catalog[0] < self.ttl:
                return {"suite": self._suite_info(), "benchmarks": self._catalog[1]}
        from evaluation_kit.dataset.parsec import catalog

        manifest = self.manifest() or {"datasets": {}}
        runs = self._runs_by_example()
        records = []
        for row in catalog():
            name = row["dataset_id"]
            record = {key: row.get(key) for key in (
                "dataset_id", "display_name", "display_tier", "tier_label", "research_domain", "domain_label",
                "task_type", "split", "answer_format", "official_metrics", "judge_requirement",
                "service_dependencies", "required_capabilities", "optional_capabilities",
                "supports_multiple_images", "local_data_status", "license_information", "parent", "source")}
            selection = self._selection(name) if name in manifest["datasets"] else None
            status = self._status(name)
            examples = selection["examples"] if selection else []
            states = [status["examples"].get(str(e["row_position"]), {}).get("state", "READY") for e in examples]
            completed = sum(1 for e in examples if any(
                r["status"] == "COMPLETED" for r in runs.get((name, int(e["row_position"])), [])))
            record.update(
                in_suite=selection is not None,
                selected_example_count=len(examples),
                prepared_example_count=len(examples) if row.get("local_data_status") in {"PREPARED", "REQUIRES_EXTERNAL_DATA"} else 0,
                completed_run_count=sum(1 for key, items in runs.items() if key[0] == name
                                        for item in items if item["status"] == "COMPLETED"),
                completed_example_count=completed,
                example_states={s: states.count(s) for s in sorted(set(states))},
                evaluation_status=self._evaluation_status(name) if selection else "NOT_IN_SUITE",
                availability=("READY" if row.get("local_data_status") in {"PREPARED", "REQUIRES_EXTERNAL_DATA"}
                              else row.get("local_data_status")),
            )
            records.append(record)
        with self._lock:
            self._catalog = (time.monotonic(), records)
        return {"suite": self._suite_info(), "benchmarks": records}

    def _suite_info(self) -> dict[str, Any] | None:
        manifest = self.manifest()
        if manifest is None:
            return None
        repository = Path(__file__).resolve().parents[2]
        runs_dir = str(self.root.relative_to(repository)) if self.root.is_relative_to(repository) else str(self.root)
        return {"suite_id": manifest["suite_id"], "suite": manifest.get("suite"), "runs_dir": runs_dir,
                "run_config": manifest.get("run_config"), "search_call_cap": manifest.get("search_call_cap"),
                "created_at": manifest.get("created_at")}

    def examples(self, dataset: str) -> dict[str, Any]:
        selection = self._selection(dataset)
        if selection is None:
            return {"dataset": dataset, "in_suite": False, "examples": []}
        status = self._status(dataset)
        runs = self._runs_by_example()
        examples = []
        for example in selection["examples"]:
            row = int(example["row_position"])
            entry = {key: example.get(key) for key in _EXAMPLE_FIELDS if key in example}
            history = status["examples"].get(str(row), {})
            recorded = sorted(runs.get((dataset, row), []), key=lambda r: r.get("created_at") or "")
            entry["state"] = history.get("state", "READY")
            entry["state_label"] = ("Ready — not yet executed" if entry["state"] == "READY" and not recorded
                                    else entry["state"].replace("_", " ").capitalize())
            entry["attempts"] = len({a.get("run_id") for a in history.get("attempts", []) if a.get("run_id")})
            entry["runs"] = recorded
            examples.append(entry)
        return {
            "dataset": dataset, "in_suite": True, "display_name": selection.get("display_name"),
            "selection_rule": selection.get("selection_rule"), "selection_seed": selection.get("selection_seed"),
            "complete_group_count": selection.get("complete_group_count"),
            "subtypes_represented": selection.get("subtypes_represented"),
            "subtypes_untested": selection.get("subtypes_untested"),
            "multi_image_coverage": selection.get("multi_image_coverage"),
            "examples": examples,
        }

    def coverage(self) -> dict[str, Any]:
        data = self.benchmarks()
        suite = [b for b in data["benchmarks"] if b["in_suite"]]
        by_tier: dict[str, dict[str, int]] = {}
        for item in suite:
            tier = by_tier.setdefault(item["display_tier"], {
                "benchmarks": 0, "selected": 0, "prepared": 0, "completed_examples": 0,
                "evaluated_benchmarks": 0, "blocked_examples": 0})
            tier["benchmarks"] += 1
            tier["selected"] += item["selected_example_count"]
            tier["prepared"] += item["prepared_example_count"]
            tier["completed_examples"] += item["completed_example_count"]
            tier["evaluated_benchmarks"] += item["evaluation_status"] == "EVALUATED"
            tier["blocked_examples"] += sum(v for k, v in item["example_states"].items() if k.startswith("BLOCKED"))
        return {"suite": data["suite"], "tiers": by_tier,
                "registered_datasets": len(data["benchmarks"]),
                "table1_supported": sum(1 for b in suite if b["display_tier"] == "TABLE1")}

    # ---- previews --------------------------------------------------------------------
    def dataset(self, name: str):
        with self._lock:
            if name in self._datasets:
                return self._datasets[name]
        from evaluation_kit.dataset.parsec import load_local_dataset

        loaded = (self.loader or load_local_dataset)(name)
        with self._lock:
            if len(self._datasets) >= 6:
                self._datasets.pop(next(iter(self._datasets)))
            self._datasets[name] = loaded
        return loaded


def to_json(value: Any) -> str:
    return json.dumps(value, default=str)
