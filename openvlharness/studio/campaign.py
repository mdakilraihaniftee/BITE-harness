"""Read-only Investigation Studio adapter for the frozen BICAS-VL campaign."""

from __future__ import annotations

import base64
import hashlib
import io
import json
import math
import mimetypes
import re
import string
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile

from .replay import annotated_events, artifact_file, read_json, read_jsonl

REVISION = "ac55de934d034a0e5a0491fc35410fb186875c59"
SETTINGS = {
    "development": ("Development · declared plans", "physical"),
    "held-out": ("Independent held-out · declared plans", "physical"),
    "elicited": ("Agent-generated plans · physical execution", "physical"),
    "eligibility": ("Agent-generated plans · eligibility", "declaration"),
    "autonomous": ("Fully autonomous trajectories", "physical"),
    "modeled": ("Modeled duration stress", "modeled"),
    "cpu-gate": ("Modeled elastic diagnostics", "modeled"),
    "shadow": ("Elastic live-executor shadow · modeled tools", "shadow"),
}
METHODS = {
    "B3": "Ready-action", "B6R": "Protected-greedy", "B7": "Dynamic speculation",
    "B8": "Protected verified execution", "B9-EarlyCommit": "EarlyCommit", "B9": "BICAS-VL",
    "B1": "Original single agent", "B9-ReleaseOnly": "BICAS-VL · release only",
    "B9-AdvanceOnly": "BICAS-VL · advancement", "B9-TranslateOnly": "BICAS-VL · translation",
    "B8-EarlyCommit": "Protected verified EarlyCommit", "VTO-Elastic": "VTO-Elastic",
}
AUTONOMOUS_METHODS = {
    **METHODS, "B3": "Multi-agent plan tool (e3)", "B7": "Natural Phase-4 plan executor",
}
CROP = re.compile(r"input_image_[1-9][0-9]*\Z")
HIDDEN = {"reasoning", "reasoning_content", "thinking", "chain_of_thought", "internal_reasoning",
          "hidden_reasoning", "analysis", "raw_message", "raw_response", "response_body"}
IMAGE_TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
               ".webp": "image/webp", ".gif": "image/gif"}
PRIVATE_TEXT = re.compile(r"<(thinking|reasoning|analysis|think)\b[^>]*>[\s\S]*?(?:</\1\s*>|\Z)", re.IGNORECASE)


def method_name(setting, method):
    return (AUTONOMOUS_METHODS if setting == "autonomous" else METHODS).get(method, method)


def pick(record, *keys):
    return {key: record[key] for key in keys if key in record}


def available_label(value):
    return value is not None and str(value).strip().lower() not in {"", "nan", "none", "<na>"}


def single_agent_events(trajectory):
    events = []
    for turn in trajectory:
        if not isinstance(turn, dict):
            continue
        assistant = turn.get("assistant") or {}
        calls = [{"function": call.get("function"), "id": call.get("id")}
                 for call in assistant.get("tool_calls") or [] if isinstance(call, dict)]
        for event_type, summary, payload in (
            ("TOOL_CALL_REQUESTED", "Tool requests", {"tool_calls": calls} if calls else {}),
            ("AGENT_ANSWER_RECORDED", "Answer declaration",
             {"content": str(assistant.get("content")).split("<answer>", 1)[1].split("</answer>", 1)[0]}
             if "<answer>" in str(assistant.get("content")) else {}),
        ):
            if payload:
                events.append({"sequence": len(events), "event_type": event_type, "agent_id": "agent",
                               "summary": summary, "payload": payload})
    return events


def observable(value):
    """Preserve recorded values while removing hidden model output and credentials."""
    if isinstance(value, dict):
        return {key: observable(item) for key, item in value.items()
                if key.lower() not in HIDDEN and not re.search(
                    r"(api[_-]?key|password|authorization|secret|credential|access[_-]?token)", key, re.IGNORECASE)}
    if isinstance(value, list):
        return [observable(item) for item in value]
    if isinstance(value, str):
        return PRIVATE_TEXT.sub("", value)
    return value


def json_lines(path):
    """Yield record offsets and one-based lines without retaining payloads."""
    with path.open("rb") as stream:
        line = 0
        while raw := stream.readline():
            line += 1
            offset = stream.tell() - len(raw)
            try:
                row = json.loads(raw)
            except (ValueError, UnicodeError):
                continue
            if isinstance(row, dict):
                yield offset, line, row


def trace_key(row):
    return tuple(row.get(key) for key in ("plan_id", "point", "condition", "world", "method"))


def within(root: Path, *parts) -> Path:
    path = root.joinpath(*parts).resolve()
    if not path.is_relative_to(root):
        raise KeyError("Path outside archive root")
    return path


def asset_type(path):
    return IMAGE_TYPES.get(path.suffix.lower())


def root_schedule(summary, decisions):
    """Recover a root table only if its exact rows match the frozen witness identity."""
    identity = (summary or {}).get("identity")
    if not identity:
        return None
    decision = next((item for item in decisions if (item.get("elastic") or {}).get("receipts")), None)
    if decision is None:
        return None
    elastic = decision["elastic"]
    first = elastic["receipts"][0]
    history = first.get("history") or {}
    if history.get("starts") or history.get("outcomes") or (first.get("checks") or {}).get("cancelled"):
        return None
    records = first.get("rows") or []
    if not records or [world for world, _ in records] != list(range(len(records))):
        return None
    try:
        now = Fraction(history.get("now", "0"))
        if first.get("kind") == "LATENESS_ABSORBED":
            events = elastic.get("events", []) + (summary or {}).get("events", [])
            delay = next((event["lateness_s"] for event in events
                          if event.get("event") == "LATENESS_ABSORBED"
                          and event.get("history_version") == first.get("history_version")), None)
            # Before any dispatch, lateness equals the difference between the
            # epoch and the earliest root date. Archived root dates use the ms grid.
            if delay is None:
                delay = now
            shift = Fraction(math.ceil(Fraction(str(delay)) * 1000), 1000)
        elif first.get("kind") == "RECERTIFIED":
            shift = Fraction(0)
        else:
            return None
        rows = [[None if date is None else str(Fraction(date) - shift) for date in dates]
                for _, dates in records]
        material = json.dumps(rows, separators=(",", ":"), ensure_ascii=False).encode()
        if hashlib.sha256(material).hexdigest()[:24] == identity:
            return {"identity": identity, "basis": "Reconstructed from the first continuation receipt and verified against the recorded root fingerprint",
                    "rows": [[index, dates] for index, dates in enumerate(rows)]}
    except (TypeError, ValueError, ZeroDivisionError, OverflowError):
        return None
    return None


def episode_details(episodes):
    result = []
    for episode in episodes:
        scheduling = episode.get("scheduling") or {}
        witness = scheduling.get("initial_witness")
        restored = root_schedule({**witness, "events": (scheduling.get("elastic") or {}).get("events", [])},
                                 episode.get("decisions") or []) if isinstance(witness, dict) else None
        result.append({**episode, "root_schedule": restored} if restored else episode)
    return observable(result)


class Campaign:
    def __init__(self, root: Path, dataset_loader):
        self.root = root.resolve()
        self.load_dataset = dataset_loader
        self._array = lru_cache(maxsize=1)(self._array)
        self._cases = lru_cache(maxsize=1)(self._cases)
        self._index = lru_cache(maxsize=8)(self._index)
        self._modeled_index = lru_cache(maxsize=2)(self._modeled_index)
        self._plans = lru_cache(maxsize=1)(self._plans)
        self._candidates = lru_cache(maxsize=1)(self._candidates)
        self._curated_task = lru_cache(maxsize=12)(self._curated_task)
        self._dataset_task = lru_cache(maxsize=4)(self._dataset_task)
        self._autonomous_population = lru_cache(maxsize=1)(self._autonomous_population)

    def sources(self, setting):
        patterns = {
            "development": ("native/runs/main-final/results.json",),
            "held-out": ("independent/runs/confirmation/merged/results.json",),
            "elicited": ("agents/expB/runs/*/results-*.jsonl",),
            "autonomous": ("agents/expA/runs/*/results-*.jsonl",),
            "eligibility": ("agents/expB/plans/inventory.json",),
            "modeled": ("results/modeled-v1/world_records.jsonl",),
            "cpu-gate": ("results/cpu-gate-modeled-*/world_records.jsonl",),
            "shadow": ("results/live-shadow-v1/records.jsonl",),
        }
        return [p for pattern in patterns[setting] for p in sorted(self.root.glob(pattern))
                if p.is_file() and p.resolve().is_relative_to(self.root)]

    def populations(self):
        return [{"id": key, "label": label, "execution": execution, "available": bool(self.sources(key))}
                for key, (label, execution) in SETTINGS.items()]

    def _array(self, path):
        value = read_json(path, [])
        return value.get("candidates", []) if isinstance(value, dict) else value or []

    def _cases(self):
        return (read_json(within(self.root, "qualitative_cases/evidence_manifest.json"), {}) or {}).get("cases", {})

    @staticmethod
    def _match(setting, row):
        if setting not in {"development", "held-out", "elicited", "modeled", "cpu-gate", "shadow"}:
            return None
        limits = row.get("limits") or {}
        key = (
            row.get("dataset"), row.get("dataset_revision"), str(row.get("question_id")), row.get("plan_id"),
            row.get("operating_point", row.get("point")), limits.get("budget_cap", row.get("budget")),
            limits.get("deadline_s", row.get("deadline_s")), row.get("condition"), row.get("world"),
            row.get("resource_config"), row.get("workers"), row.get("variant"), row.get("perturbation"),
            row.get("seed"), row.get("backbone"), row.get("model_fingerprint"), row.get("tool_fingerprint"),
        )
        return key if key[3] is not None and key[4] is not None and key[5] is not None and key[6] is not None else None

    def _index(self, setting):
        entries, matches = {}, defaultdict(list)
        case_keys = {}
        for name, case in self._cases().items():
            for row in case.get("runs", {}).values():
                source = row.get("source") or {}
                if row.get("rollout_key"):
                    case_keys[row["rollout_key"]] = name
                if "line" in source:
                    case_keys[(Path(source["path"]).name, source["line"])] = name
            if case.get("event_path"):
                case_keys[Path(case["event_path"]).parent.name] = name
        for file_id, path in enumerate(self.sources(setting)):
            line_records = path.suffix == ".jsonl"
            records = json_lines(path) if line_records else (
                (i, i, row) for i, row in enumerate(self._array(path)) if isinstance(row, dict))
            for offset, line, row in records:
                key = f"{setting}.{file_id}.{line}"
                method = row.get("method")
                candidate = self._candidates().get(row.get("plan_id"), {}) if setting == "elicited" else {}
                case = case_keys.get(row.get("rollout_key") or row.get("run_id"))
                if line_records and case is None:
                    case = case_keys.get((path.name, line))
                match = self._match(setting, row)
                if match is not None:
                    matches[match].append(key)
                entries[key] = (
                    {"id": key, "dataset": row.get("dataset"), "question": row.get("question_id", candidate.get("question_id")),
                     "plan_id": row.get("plan_id"),
                     "method": method, "method_name": method_name(setting, method),
                     "point": row.get("operating_point", row.get("point")), "condition": row.get("condition"),
                     "world": row.get("world"), "status": row.get("status", row.get("disposition")),
                     "candidate": row.get("candidate_id"), "case": case, "trajectory": row.get("run_id")
                     if setting == "autonomous" else None},
                    path, offset, match,
                )
        return entries, matches

    def catalog(self, setting, *, dataset="", method="", search="", featured=False, offset=0, limit=30):
        entries, _ = self._index(setting)
        rows = [entry[0] for entry in entries.values()]
        selected = [row for row in rows if (not dataset or dataset == row["dataset"])
                    and (not method or method == row["method"]) and (not featured or row["case"])
                    and (not search or search.casefold() in " ".join(str(v) for v in row.values()).casefold())]
        return {
            "total": len(selected), "records": selected[offset:offset + limit],
            "datasets": sorted({row["dataset"] for row in rows if row["dataset"]}),
            "methods": {key: method_name(setting, key) for key in sorted({row["method"] for row in rows if row["method"]})},
        }

    def _entry(self, uid):
        setting = uid.partition(".")[0]
        if setting not in SETTINGS:
            raise KeyError(uid)
        info, path, offset, match = self._index(setting)[0][uid]
        if path.suffix == ".jsonl":
            with path.open("rb") as stream:
                stream.seek(offset)
                row = json.loads(stream.readline())
        else:
            row = self._array(path)[offset]
        return setting, info, path, row, match

    def _zip_json(self, archive, member):
        with ZipFile(within(self.root, "archives", archive)) as zipped:
            return json.loads(zipped.read(member))

    def _physical_trace(self, row):
        run_id, trace = row.get("run_id"), row.get("trace_path")
        if not isinstance(run_id, str) or not isinstance(trace, str):
            return {}, None
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", run_id) or Path(trace).is_absolute():
            raise KeyError("Malformed execution trace reference")
        local_root = within(self.root, "b9-checkout/outputs/parsec_vl/icaps2027-agentic-experiments", run_id)
        path = within(local_root, trace)
        value = read_json(path)
        if isinstance(value, dict):
            return value, path.relative_to(self.root).as_posix()
        name = "BICAS-VL-ICAPS2027-FINAL-COMPACT-EVIDENCE"
        for group in ("06_NATIVE_QUALIFICATION_AND_MAIN", "07_INDEPENDENT_CONFIRMATION"):
            member = f"{name}/{group}/execution_traces/{run_id}/{trace}"
            try:
                return self._zip_json("BICAS-VL-ICAPS2027-FINAL-COMPACT-SCIENTIFIC-EVIDENCE.zip", member), member
            except (FileNotFoundError, KeyError):
                continue
        return {}, None

    def _modeled_index(self, path):
        return {trace_key(row): (offset, line) for offset, line, row in json_lines(path)}

    def _modeled_trace(self, path, row):
        trace = path.with_name("traces.jsonl")
        index = self._modeled_index(trace) if trace.is_file() else {}
        entry = index.get(trace_key(row))
        if entry is None:
            return {}, None
        offset, line = entry
        with trace.open("rb") as stream:
            stream.seek(offset)
            return json.loads(stream.readline()), f"{trace.relative_to(self.root)}:{line}"

    def _plans(self):
        plans = {}
        for pattern in ("native/inventories/main/*/plans/*.json", "independent/plans/*.json",
                        "agents/expB/plans/plans/*.json"):
            for path in sorted(self.root.glob(pattern)):
                row = read_json(within(self.root, path))
                if isinstance(row, dict) and row.get("plan_id"):
                    plans[(pattern.split("/")[0], row["plan_id"])] = path
        return plans

    def _plan(self, setting, row):
        family = {"held-out": "independent", "elicited": "agents", "eligibility": "agents"}.get(setting, "native")
        path = self._plans().get((family, row.get("plan_id")))
        return (read_json(path, {}), path.relative_to(self.root).as_posix()) if path else ({}, None)

    def _candidates(self):
        path = within(self.root, "agents/expB/plans/inventory.json")
        rows = (read_json(path, {}) or {}).get("candidates", [])
        return {row["plan_id"]: row for row in rows if row.get("plan_id")}

    def _agent_path(self, path, row):
        run_id = row.get("run_id")
        arm = row.get("method")
        if not isinstance(run_id, str) or not isinstance(arm, str):
            return None
        base = within(self.root, path.parent, "traces", arm, run_id)
        if base.parent.parent != path.parent / "traces" or base.name != run_id:
            return None
        if base.is_dir():
            return base
        single = base.with_suffix(".json")
        return single if single.is_file() else None

    def _generation(self, candidate):
        if not candidate or not re.fullmatch(r"q[0-9]+", candidate.get("candidate_id", "")):
            return None
        path = within(self.root, "agents/expB/plans/generation", candidate["candidate_id"] + ".json")
        row = read_json(path, {}) or {}
        return pick(row, "model", "parsed_plan", "parse_error", "generation_seconds", "raw_sha256",
                    "planner_prompt_sha256", "question_prompt_sha256")

    def _dataset_task(self, dataset, position, index, revision, fingerprints=()):
        from evaluation_kit.dataset.parsec import build_public_task, dataset_root

        if dataset is None or position is None or not (revision or fingerprints):
            return {}, {}, None
        try:
            loaded = self.load_dataset(dataset)
            parts, task = build_public_task(loaded, dataset, int(position))
            if (str(task["dataset_index"]) != str(index)
                    or (revision and task["dataset_revision"] != revision)
                    or (fingerprints and tuple(meta["identity"].removeprefix("sha256:")
                                               for meta in task["images"]) != fingerprints)):
                return {"unavailable": "Local benchmark input differs from the archived record."}, {}, None
            images = {}
            sources = (part["value"] for part in parts if part["type"] == "image")
            paths = {}
            root = dataset_root()
            for meta, source in zip(task["images"], sources):
                if source.startswith("data:image/"):
                    paths[meta["alias"]] = source
                elif not source.startswith(("http://", "https://")):
                    local = Path(source).resolve()
                    if local.is_relative_to(root) and asset_type(local):
                        paths[meta["alias"]] = local
                images[meta["alias"]] = {**meta, "available": meta["alias"] in paths}
            task["images"] = list(images.values())
            row = loaded.data.iloc[int(position)]
            task["choices"] = {key: str(value) for key, value in row.items()
                               if re.fullmatch(r"[A-Z]", str(key)) and isinstance(value, str) and value.strip()}
            target = row.get("answer")
            if dataset == "FREAK_MCQ":
                if not available_label(target):
                    target = row.get("mcq_GT")
                try:
                    choices = json.loads(row.get("choices") or "[]")
                    task["choices"].update(dict(zip(string.ascii_uppercase, choices)))
                except (TypeError, ValueError):
                    pass
            return task, paths, str(target) if available_label(target) else None
        except (OSError, ValueError, KeyError, TypeError, IndexError, AssertionError) as exc:
            return {"unavailable": f"Local benchmark input unavailable ({type(exc).__name__})."}, {}, None

    def _autonomous_population(self):
        path = within(self.root, "agents/expA/POPULATION.json")
        rows = (read_json(path, {}) or {}).get("population", [])
        return {(row["dataset"], str(row["question_id"])): row for row in rows}

    def _curated_task(self, case_name, dataset, index, revision):
        from evaluation_kit.dataset.parsec import benchmark, dataset_root

        case = self._cases().get(case_name, {})
        sample = case.get("benchmark") or {}
        if (not revision or str(sample.get("question_id")) != str(index)
                or sample.get("dataset_revision") != revision or not dataset):
            return {}, {}, None
        images, sources = [], {}
        for item in case.get("images", []):
            alias = item.get("alias", "")
            if not CROP.fullmatch(alias) or not item.get("path", "").startswith("data/"):
                continue
            path = within(dataset_root(), item["path"].removeprefix("data/"))
            digest = item["sha256"]
            try:
                with path.open("rb") as stream:
                    verified = asset_type(path) and hashlib.file_digest(stream, "sha256").hexdigest() == digest
            except OSError:
                verified = False
            if verified:
                sources[alias] = path
            images.append({**pick(item, "alias", "width", "height"), "identity": f"sha256:{digest}", "available": bool(verified)})
        if not images:
            return {}, {}, None
        spec = benchmark(dataset)
        task = {
            "dataset": dataset, "display_name": spec.display_name, "dataset_index": index,
            "dataset_revision": revision, "row_position": sample.get("position"),
            "question": sample.get("question"), "choices": sample.get("choices"), "image_count": len(images),
            "images": images, "input_source": "qualitative_cases/evidence_manifest.json",
            "evaluation_protocol": spec.evaluation_method, "official_metrics": spec.official_metrics,
        }
        return task, sources, sample.get("target")

    def _task(self, setting, path, row, plan):
        agent_path = self._agent_path(path, row) if setting == "autonomous" else None
        recorded = read_json(agent_path / "inputs/dataset_task.json", {}) if agent_path and agent_path.is_dir() else {}
        source = recorded or plan.get("source") or row
        dataset, index = source.get("dataset"), source.get("dataset_index", source.get("question_id"))
        frozen = self._autonomous_population().get((dataset, str(index)), {}) if setting == "autonomous" else {}
        fingerprints = tuple(frozen.get("original_image_sha256", [])) if not recorded else ()
        revision = source.get("dataset_revision")
        found = next((name for name, case in self._cases().items()
                      if str((case.get("benchmark") or {}).get("question_id")) == str(index)
                      and Path((case.get("benchmark") or {}).get("path", "")).stem == dataset), None)
        if found is not None and dataset in {"MMSIBench_wo_circular", "MindCubeBench_tiny_raw_qa"}:
            task, images, reference = self._curated_task(found, dataset, index, revision)
            if images:
                return {**recorded, **task}, images, agent_path, reference
        task, images, reference = self._dataset_task(dataset, source.get("row_position"), index,
                                                     revision, fingerprints)
        if found is not None and (not task.get("images") or not images):
            alternate, files, target = self._curated_task(found, dataset, index, revision)
            if files:
                task, images, reference = alternate, files, target
        return {**recorded, **task}, images, agent_path, reference

    def _agent(self, path):
        if path is None:
            return {}, []
        if path.is_file():
            row = read_json(path, {}) or {}
            extra = row.get("extra_records") or {}
            trajectory = (extra.get("trajectory") or {}).get("chat_history") or []
            return {"single": pick(row, "prediction", "tool_calls", "final_answer", "time_cost"),
                    "events": single_agent_events(trajectory),
                    "actors": {"agent": {"role": "single agent"}}}, []
        manifest = read_json(path / "run_manifest.json", {}) or {}
        events, _ = annotated_events(path.parent, path.name)
        visible = []
        for event in events:
            if event["event_type"] == "MODEL_RESPONSE_RECEIVED":
                event = {**event, "payload": pick(event.get("payload") or {}, "model", "usage", "finish_reason")}
            visible.append(pick(event, "event_type", "agent_id", "summary", "status", "event_id", "sequence",
                                "timestamp", "payload", "artifact_refs", "tool_name", "parent_event_id", "causal_refs"))
        registry = read_json(path / "artifacts.json", {}) or {}
        artifacts = [
            {"id": key, **pick(value, "source_agent_id", "source_event_id", "source_image_id", "artifact_type",
                              "transform_metadata", "width", "height", "content_digest"), "available": self._exists(path, key)}
            for key, value in registry.get("artifacts", {}).items()
        ]
        final = read_json(path / "final_result.json", {}) or {}
        return {
            "actors": {k: pick(v, "role", "model", "agent_id") for k, v in manifest.get("actors", {}).items()
                       if isinstance(v, dict)},
            "events": visible, "artifacts": artifacts, "aliases": registry.get("aliases", {}),
            "budgets": read_json(path / "budgets.json", {}),
            "final": pick(final, "final_answer", "run_status", "performance"),
        }, episode_details(read_jsonl(path / "verified_episodes.jsonl"))

    @staticmethod
    def _exists(path, key):
        try:
            asset, _ = artifact_file(path.parent, path.name, key)
            return asset_type(asset) is not None
        except (KeyError, OSError, ValueError):
            return False

    @staticmethod
    def _crop_box(action, width, height):
        from openvlharness.services.tools.image_utils import coerce_xyxy

        args = action.get("arguments") or {}
        coords, padding = args.get("coords"), args.get("padding", 50)
        if action.get("tool") != "Zoom_In_Tool" or not isinstance(coords, list) or len(coords) != 4:
            return None
        try:
            x1, y1, x2, y2 = map(float, coords)
            padding = float(padding)
            if padding < 50:
                return None
            return coerce_xyxy([x1 - padding, y1 - padding, x2 + padding, y2 + padding],
                               width, height, "normalized_xyxy")
        except (TypeError, ValueError, OverflowError):
            return None

    def _crops(self, plan, task, timeline):
        actions = {action["id"]: action for action in plan.get("actions", [])}
        images = {item["alias"]: item for item in task.get("images", []) if item.get("available")}
        crops = []
        for attempt in timeline:
            key = attempt.get("action")
            action = actions.get(key, {})
            image = images.get((action.get("arguments") or {}).get("image_id"))
            if not image or attempt.get("ok") is not True or attempt.get("timing_censored"):
                continue
            if (attempt.get("input_count", 1) != 1 or attempt.get("input_kind", "original") != "original"
                    or attempt.get("input_pixels", image["width"] * image["height"]) != image["width"] * image["height"]):
                continue
            box = self._crop_box(action, image["width"], image["height"])
            if box and not any(crop["action"] == key for crop in crops):
                crops.append({"action": key, "source": image["alias"], "box": box, "id": f"crop-{key}"})
        return crops

    def detail(self, uid, evaluator=False):
        setting, info, path, row, match = self._entry(uid)
        plan, plan_path = self._plan(setting, row)
        task, _, agent_path, reference = self._task(setting, path, row, plan)
        plan_source = None
        trace, trace_source = {}, None
        generation, candidate, agent, episodes = None, None, {}, []
        execution = SETTINGS[setting][1]
        if setting in {"development", "held-out"}:
            trace, trace_source = self._physical_trace(row)
            plan_source = "Benchmark-grounded declared template"
        elif setting in {"modeled", "cpu-gate"}:
            trace, trace_source = self._modeled_trace(path, row)
            plan_source = "Declared plan under a modeled duration condition"
        elif setting == "shadow":
            plan_source = "Live executor with modeled tool responses"
        elif setting in {"elicited", "eligibility"}:
            candidate = row if setting == "eligibility" else self._candidates().get(row.get("plan_id"))
            generation = self._generation(candidate)
            if setting == "elicited":
                trace = row
            plan_source = "Elicited agent declaration"
        else:
            agent, episodes = self._agent(agent_path)
            trace_source = agent_path.relative_to(self.root).as_posix() if agent_path else None
            plan_source = "Spontaneous agent declaration, when recorded"
        if not task.get("question") and plan.get("question"):
            task = {**task, "question": plan["question"], "dataset": info["dataset"]}
        timeline = trace.get("timeline", []) or []
        cost = row.get("cost", {}) or {}
        limits = row.get("limits", {}) or {}
        outcome = {
            **pick(row, "status", "failure_reason", "final_answer", "budget_respected", "deadline_met",
                   "deadline_met_with_compute", "joint_success", "evidence_complete", "evidence_ready_s",
                   "completion_with_compute_s", "latency_s", "deadline_s", "measured_outcomes", "realized_world",
                   "legal_evidence", "fallback", "fallback_status", "declared_plans", "conditional_plans",
                   "completion_s", "root_preparation_s", "scheduler_s", "verify_seconds", "invalidation",
                   "elastic_counters", "elastic_status", "timer_delays", "witness_status", "audits", "ledger",
                   "resources", "initial_witness", "scheduling", "timed_mode", "unnecessary_credits",
                   "speculative_credits", "retry_credits", "capacity_violations"),
            "budget": limits.get("budget_cap", row.get("budget", cost.get("budget_cap"))),
            "deadline_s": limits.get("deadline_s", row.get("deadline_s")),
            "committed": cost.get("committed_credits", row.get("paid_credits", row.get("paid"))),
            "cost": cost, "attribution": row.get("attribution", {}), "timing": row.get("timing", {}),
            "timing_answer": row.get("timing_answer", {}),
        }
        decisions = trace.get("decisions", []) or []
        scheduling = outcome.get("scheduling") or {}
        witness = scheduling.get("initial_witness") or outcome.get("initial_witness")
        if isinstance(witness, dict):
            outcome["root_schedule"] = root_schedule({**witness, "events": (scheduling.get("elastic") or {}).get("events", [])},
                                                     decisions)
        if evaluator:
            outcome.update(pick(row, "correct", "official_score", "scoring", "correct_within_limits"))
            if outcome.get("final_answer") is not None and reference is not None:
                outcome["reference"] = reference
            case = self._cases().get(info.get("case"), {})
            benchmark = case.get("benchmark", {})
            if (str(benchmark.get("question_id")) == str(info["question"]) and
                    benchmark.get("dataset_revision") == task.get("dataset_revision") and
                    outcome.get("final_answer") is not None and available_label(benchmark.get("target"))):
                outcome["reference"] = benchmark.get("target")
        comparisons = self._index(setting)[1].get(match, []) if match is not None else []
        return observable({
            "schema": "studio.bicas-campaign.v1", "record": info, "setting": SETTINGS[setting][0],
            "execution": execution, "plan_source": plan_source, "task": task, "plan": plan,
            "timeline": timeline, "decisions": decisions, "outcome": outcome,
            "candidate": candidate, "generation": generation, "agent": agent, "episodes": episodes,
            "crops": self._crops(plan, task, timeline) if execution == "physical" else [],
            "matches": [self._index(setting)[0][key][0] for key in comparisons],
            "provenance": {"revision": REVISION, "summary": f"{path.relative_to(self.root)}#{uid.rpartition('.')[2]}",
                           "trace": trace_source, "plan": plan_path, "schema": row.get("schema")},
        })

    def asset(self, uid, asset_id):
        setting, _, path, row, _ = self._entry(uid)
        plan, _ = self._plan(setting, row)
        if asset_id.startswith("artifact_") and setting == "autonomous":
            agent_path = self._agent_path(path, row)
        else:
            agent_path = None
        if agent_path and agent_path.is_dir() and asset_id.startswith("artifact_"):
            file, _ = artifact_file(agent_path.parent, agent_path.name, asset_id)
            media = asset_type(file)
            if media:
                return file, media
        task, sources, _, _ = self._task(setting, path, row, plan)
        if CROP.fullmatch(asset_id) and asset_id in sources:
            return self._image(sources[asset_id])
        if asset_id.startswith("crop-") and setting in {"development", "held-out", "elicited"}:
            trace = row if setting == "elicited" else self._physical_trace(row)[0]
            crop = next((item for item in self._crops(plan, task, trace.get("timeline", []))
                         if item["id"] == asset_id), None)
            if crop:
                from PIL import Image

                payload, _ = self._image(sources[crop["source"]])
                stream = io.BytesIO(payload) if isinstance(payload, bytes) else payload
                with Image.open(stream) as image:
                    result = io.BytesIO()
                    image.crop(crop["box"]).save(result, format="PNG")
                return result.getvalue(), "image/png"
        raise KeyError(asset_id)

    @staticmethod
    def _image(source):
        if isinstance(source, Path):
            return source, mimetypes.guess_type(source)[0] or "application/octet-stream"
        header, payload = source.split(",", 1)
        return base64.b64decode(payload, validate=True), header.removeprefix("data:").split(";")[0]
