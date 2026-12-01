"""Run bounded, labeled downstream fixtures through the normal dataset runner."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd
from run_studio_dataset_task import main as run_task

from evaluation_kit.dataset.parsec import LOADERS, benchmark, load_local_dataset
from openvlharness.multi_agent.testing import (
    LARGE_OBJECTS,
    SCENE_SIZE,
    ScriptedAgentBuilder,
    _answer,
    _text_of,
    create_scene,
)

MULTI_IMAGE = frozenset({'MMSIBench_wo_circular', 'MMSearchPlus', 'ERQA', 'MindCubeBench_tiny_raw_qa'})


def _box(index):
    return [round(value * 1000 / SCENE_SIZE[axis % 2]) for axis, value in enumerate(LARGE_OBJECTS[index])]


CASES = (
    ("FSC147_val", "How many colored circles are clearly visible? Answer with an integer.", "4", {}),
    ("FSCD_147_bbox_val", "Locate the green circle. Return bounding boxes in 0–1000 xyxy.", [_box(0)], {}),
    ("ODinW13_bbox_val_qwen3", "Return detections of the green and blue circles as JSON.", [
        {"bbox_2d": _box(0), "label": "green circle"},
        {"bbox_2d": _box(1), "label": "blue circle"},
    ], {}),
    ("VStarBench", "Which circle is the leftmost?", "A", {"A": "Green", "B": "Blue"}),
    ("RealWorldQA", "Which color is visible?", "B", {"A": "Black", "B": "Green"}),
    ("HallusionBench", "Is there a green circle? Answer yes or no.", "Yes", {}),
    ("SimpleVQA", "Describe the highlighted shapes.", "Colored circles.", {}),
    ("EmbSpatialBench", "Where is the green circle relative to the blue circle?", "A", {"options": '["left", "right"]'}),
    ("MMSIBench_wo_circular", "Which view has a blue background?", "B", {"A": "View 1", "B": "View 2"}),
    ("TextVQA_VAL", "Read the first word of the scene caption.", "Deterministic", {}),
    ("ChartQA_TEST", "How many colored markers are shown? Answer with a number.", "4", {}),
    ("MMSearch", "Name a green object in the image.", "Circle", {}),
    ("BrowseCompVL", "Identify the leftmost shape in the supplied scene.", "Circle", {}),
    ("CountQA", "How many clearly colored circles are there?", "4", {}),
    ("FSCD_LVIS_bbox_val", "Locate each yellow circle. Output a JSON array of 0–1000 boxes.", [_box(2)], {}),
    ("MMSearchPlus", "Compare the two views. Which object shape occurs in both?", "Circle", {}),
    ("RealXBench", "What shape appears repeatedly in the image?", "Circle", {}),
    ("FVQA_test", "How many sides does a circle have?", "No straight sides", {}),
    ("hle", "Which common geometric shape appears throughout the scene?", "Circle", {}),
    ("FREAK_VQA", "Describe the leftmost shape.", "A green circle", {"prompt": "Describe the leftmost shape."}),
    ("FREAK_MCQ", "Which shape is visible?", "A", {"prompt": "Which shape is visible? A. Circle B. Square"}),
    ("ERQA", "Compare these views. Which is bluer? A. First B. Second", "B", {"visual_indices": [7, 20]}),
    ("SparBench_tiny", "Estimate the distance in meters between the marked objects.", "2.5", {"task": "distance_infer_center_oo"}),
    ("MindCubeBench_tiny_raw_qa", "Which view is tinted blue?", "B",
     {"input_prompt": "First view <image> Second view <image> Which view is tinted blue? A. First B. Second. Answer with the letter."}),
)


class AnswerBuilder(ScriptedAgentBuilder):
    def __init__(self, image, prediction):
        super().__init__(image)
        self.prediction = prediction if isinstance(prediction, str) else json.dumps(prediction)

    def __call__(self, config, actor_id, tool_access):
        agent = super().__call__(config, actor_id, tool_access)
        policy = self.policies[actor_id]

        def requester(payload):
            messages = payload.get("messages", [])
            text = "\n".join(_text_of(m.get("content")) for m in messages if m.get("role") == "user")
            if actor_id == "coordinator" and "Decompose the immutable original task" in text:
                return policy(payload)
            policy.requests.append(payload)
            return _answer(self.prediction)

        agent.adapter.requester = requester
        return agent


def fixture_dataset(name, image, alternate, question, fields):
    cls = LOADERS[name]
    dataset = cls.__new__(cls)
    dataset.dataset_name = name
    dataset.img_root = str(image.parent)
    dataset.meta_only = True
    images = [str(image), str(alternate)] if name in MULTI_IMAGE else str(image)
    dataset.data = pd.DataFrame([{
        "index": "synthetic-1", "image_path": images, "question": question,
        "answer": "sealed fixture label", "gold_evidence": "sealed fixture evidence", **fields,
    }])
    if name == "ERQA":
        dataset.data["image"] = [images]
    return dataset


def run_demo(output: Path | None) -> int:
    from PIL import Image, ImageEnhance

    from openvlharness.parsec_vl.fixture import run_plan_fixture

    output = (output or Path("outputs/parsec_vl/downstream") /
              f"demo_{datetime.now(UTC):%Y%m%dT%H%M%S}_{uuid4().hex[:6]}").resolve()
    output.mkdir(parents=True, exist_ok=False)
    runs = output / "runs"
    source = create_scene(output / "inputs" / "scene.png")
    alternate = source.with_name("second-view.png")
    with Image.open(source) as image:
        Image.blend(ImageEnhance.Color(image).enhance(.8), Image.new("RGB", image.size, "#153cbf"), .4).save(alternate)
    results = []
    for dataset, question, prediction, fields in CASES:
        run_id = f"fixture_{dataset.lower()}"
        def loader(name, question=question, fields=fields):
            return fixture_dataset(name, source, alternate, question, fields)
        builder = AnswerBuilder(source, prediction)
        try:
            status = run_task(["--dataset", dataset, "--num-agents", "1", "--run-id", run_id, "--output-dir", str(runs),
                               "--tool-scheduler", "e5", "--performance-profile", "further",
                               "--planning-processes", "0", "--no-estimate-updates"],
                              factory=builder.factory(), dataset_loader=loader, evidence_category="FIXTURE")
            if status == 0:
                reference = runs / ".references" / f"{run_id}.json"
                reference.parent.mkdir(exist_ok=True, mode=0o700)
                info = benchmark(dataset)
                reference.write_text(json.dumps({
                    "schema_version": "studio.reference.v1", "run_id": run_id,
                    "reference": prediction, "dataset": dataset,
                    "answer_type": info.answer_type, "reference_source": "Synthetic fixture label",
                    **({"normalization_rule": "fsc147_parse_count_exact_match"}
                       if info.answer_type == "integer_count" else {}),
                    **({"coordinate_frame": "normalized_xyxy_1000", "image_ref": "input_image_1"}
                       if info.answer_type == "boxes" else {}),
                }))
            record = json.loads((runs / run_id / "final_result.json").read_text())
            public = json.loads((runs / run_id / "inputs" / "original_task.json").read_text())
            order = [item["type"] for item in public["input"]]
            if order.count("image") != (2 if dataset in MULTI_IMAGE else 1):
                raise ValueError(f"Unexpected official prompt image count: {order}")
            results.append({"dataset": dataset, "run_id": run_id, "status": record["run_status"],
                            "prediction": record["final_answer"], "fixture": True, "item_order": order})
        except (SystemExit, OSError, ValueError, KeyError) as exc:
            results.append({"dataset": dataset, "run_id": run_id, "status": "FAILED", "reason": str(exc), "fixture": True})
    profile = runs / "fixture_ocr_plan"
    run_plan_fixture(runs, run_id=profile.name, policy="e5", plan="parallel", workers=1,
                     tool_delay=.01, reference=False, planning_processes=0, rollouts=64)
    plan = json.loads((profile / "final_result.json").read_text())
    results.append({"run_id": profile.name, "status": plan["run_status"], "prediction": plan["final_answer"], "fixture": True})
    try:
        dataset = load_local_dataset("FSC147_val")
        image = Path(dataset.build_prompt(0)[0]["value"])
        run_task(["--dataset", "FSC147_val", "--row", "0", "--num-agents", "1", "--no-estimate-updates",
                  "--run-id", "official_fsc147_fixture_model", "--output-dir", str(runs)],
                 factory=AnswerBuilder(image, "0").factory(), evidence_category="FIXTURE")
        from evaluation_kit.dataset.parsec_evaluate import evaluate_runs

        evaluation = evaluate_runs("FSC147_val", [runs / "official_fsc147_fixture_model"], output / "fsc147_evaluation")
        results.append({"dataset": "FSC147_val", "run_id": "official_fsc147_fixture_model", "fixture": True,
                        **evaluation})
    except (SystemExit, OSError, ValueError, KeyError) as exc:
        results.append({"dataset": "FSC147_val", "status": "BLOCKED", "reason": str(exc), "fixture": True})
    (output / "demo.json").write_text(json.dumps(results, indent=2, default=str) + "\n")
    print(f"Fixture report: {output / 'demo.json'}")
    return int(any(row["status"] == "FAILED" for row in results))
