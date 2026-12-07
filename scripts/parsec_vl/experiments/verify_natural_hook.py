#!/usr/bin/env python
"""Verify the B7 natural-run hook on the REAL agent: one benchmark example (natural, scored)
and one controlled plan-enabled investigation (B6 vs B7) on a development image.

The controlled task is researcher-written (it asks for a declared plan with an alternative
branch); it is never scored and never enters a benchmark population.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic import OUTPUT_ROOT, sampling  # noqa: E402
from openvlharness.parsec_vl.agentic.checkpoints import atomic_write_json  # noqa: E402
from openvlharness.parsec_vl.agentic.live_tools import example_images  # noqa: E402
from openvlharness.parsec_vl.agentic.natural import controlled_plan_run, model_reachable  # noqa: E402
from openvlharness.parsec_vl.agentic.run_identity import REPO, utc_now  # noqa: E402

TASK = ("Read the main printed text or sign in this image. Use Execute_Action_Plan with a main branch that runs "
        "OCR_Tool on input_image_1, and one alternative branch that first zooms into the centre of input_image_1 "
        "(Zoom_In_Tool) and then runs OCR_Tool on the zoomed image. Then answer with the text you found.")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run-id", required=True)
    p.add_argument("--dataset", default="VStarBench", help="development image source (default VStarBench)")
    p.add_argument("--agent-config", default="configs/parsec_vl/experiments/agent_local_tools.yaml")
    p.add_argument("--methods", default="B6,B7")
    a = p.parse_args(argv)
    st = model_reachable()
    if not st["model"]["reachable"]:
        print(f"model endpoint unreachable: {st['model']}"); return 2
    out = REPO / OUTPUT_ROOT / a.run_id / "hook_verification"
    if (out / "hook_verification.json").is_file():
        raise SystemExit(f"{out} already holds a result; use a new --run-id")
    dev = sampling.development([a.dataset], per_dataset=1, orders={a.dataset: sampling.frozen_order(a.dataset)})["examples"][0]
    images, meta = example_images(a.dataset, int(dev["row_position"]), out / "_images")
    rows = {}
    for m in a.methods.split(","):
        r = controlled_plan_run(images["input_image_1"], TASK, m, out / "traces", run_id=f"hook-{m}",
                                agent_config=a.agent_config)
        rows[m] = r
        print(m, json.dumps({k: r.get(k) for k in ("status", "final_answer", "declared_plans", "phase4_events",
                                                    "configured_policy", "tool_calls", "latency_s")}, default=str))
        for rec in r.get("phase4_records") or []:
            print("   phase4:", json.dumps(rec, default=str)[:400])
    atomic_write_json(out / "hook_verification.json", {"created": utc_now(), "task": TASK, "image": {
        "dataset": a.dataset, "question_id": dev["question_id"], "row_position": dev["row_position"],
        "split": "development", "prompt_sha256": meta.get("prompt_sha256")}, "results": rows,
        "label": "PILOT controlled hook verification (real agent, real tools); not a benchmark result"})
    print(f"wrote {out / 'hook_verification.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
