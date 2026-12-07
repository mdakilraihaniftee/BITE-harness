"""Final-answer generation and native scoring for fixed-plan physical executions (refinement §37-39).

After a FIXED_PLAN_LIVE execution has collected its evidence, one answer is generated with:

* the original public benchmark question and its original images (``datasets.public_example``:
  ground truth sealed),
* ONLY the evidence legally collected *and adopted* by that execution: completed actions whose
  guards hold under the observed outcomes, where a speculative output counts only after its guard
  resolved in its favour (unadopted speculation and unexecuted branches are never shown),
* one fixed answer prompt (``ANSWER_PROMPT``; its hash is frozen), and
* the same backbone, decoding configuration (temperature 0, fixed seed) and evidence limits for
  every method.

The answer model never receives the scheduler or ablation identity, the ground truth, results of
another method, or future observations. Scoring uses the repository's rule evaluators
(``scoring.rule_score``) after the answer exists; judge-only formats stay unscored.

Replay records never receive an answer: replay cannot know what a model would answer from
evidence that was never produced (``REPLAY_ANSWER_POLICY``).
"""

from __future__ import annotations

import hashlib
import json
import time
import urllib.request
from typing import Any

ANSWER_PROMPT = (
    "You answer a visual question. You are given the question, its image(s), and evidence that tools "
    "already gathered for this question (crops, detections, recognized text, depth maps). Use the images and "
    "the evidence. Do not ask for more tools. Reply with the final answer only, in exactly the format the "
    "question asks for.")
ANSWER_DECODING = {"temperature": 0.0, "top_p": 1.0, "seed": 0, "max_tokens": 256}
EVIDENCE_LIMITS = {"max_text_chars_per_action": 1500, "max_images_total": 6}
REPLAY_ANSWER_POLICY = ("replay records carry no answer and no answer correctness: replay cannot predict what a model "
                        "would answer from evidence that was never produced; physical answers are never copied "
                        "across arms")


def prompt_identity() -> str:
    body = json.dumps({"prompt": ANSWER_PROMPT, "decoding": ANSWER_DECODING, "limits": EVIDENCE_LIMITS},
                      sort_keys=True)
    return hashlib.sha256(body.encode()).hexdigest()


# ---------------------------------------------------------------- model client
def endpoint() -> tuple[str, str, str]:
    """(base URL, API key, served model id) of this replica's backbone (local vLLM)."""
    from .live_tools import _env

    env = _env()
    base = (env.get("MODEL_BASE_URL") or "").rstrip("/")
    key = env.get("MODEL_API_KEY") or "EMPTY"
    if not base:
        raise RuntimeError("MODEL_BASE_URL is not set (model endpoint unavailable)")
    model = env.get("PARSEC_SERVED_MODEL") or _served_model(base, key)
    return base, key, model


_SERVED: dict[str, str] = {}


def _served_model(base: str, key: str) -> str:
    if base not in _SERVED:
        req = urllib.request.Request(base + "/models", headers={"Authorization": f"Bearer {key}"})
        with urllib.request.urlopen(req, timeout=10) as r:  # noqa: S310 - local endpoint
            _SERVED[base] = json.loads(r.read())["data"][0]["id"]
    return _SERVED[base]


def chat(messages: list[dict], *, tools: list | None = None, tool_choice: Any = None, decoding: dict,
         timeout: float = 300.0) -> dict[str, Any]:
    """One chat completion against the local backbone. Returns message, usage and wall seconds."""
    base, key, model = endpoint()
    body: dict[str, Any] = {"model": model, "messages": messages, **decoding}
    if tools:
        body["tools"] = tools
        if tool_choice is not None:
            body["tool_choice"] = tool_choice
    req = urllib.request.Request(base + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - local endpoint
        out = json.loads(r.read())
    return {"message": out["choices"][0]["message"], "usage": out.get("usage") or {},
            "finish_reason": out["choices"][0].get("finish_reason"), "seconds": round(time.monotonic() - t0, 6),
            "model": model}


def image_part(path: str) -> dict:
    from openvlharness.media import local_image_to_data_url

    return {"type": "image_url", "image_url": {"url": local_image_to_data_url(str(path))}}


def question_parts(items: list[dict]) -> list[dict]:
    """Public prompt items (images + question text, ground truth sealed) -> chat content parts."""
    parts = []
    for it in items:
        if it.get("type") == "image":
            parts.append(image_part(it["value"]))
        elif it.get("type") == "text":
            parts.append({"type": "text", "text": str(it["value"])})
    return parts


# ---------------------------------------------------------------- legal evidence
def legal_evidence(inv, status: dict, speculative_launch: dict, adopted: set, outcomes: dict) -> list[str]:
    """Action ids whose outputs may be shown to the answer model (plan order).

    An output is legal evidence iff the action completed, every guard holds under the *observed*
    outcomes (actions of an unrealized branch never qualify), and, if it was launched
    speculatively, it was adopted after its guard resolved.
    """
    out = []
    for a in inv.actions:
        if status.get(a.id) != "done":
            continue
        if not all(outcomes.get(p) == v for p, v in a.guards):
            continue
        if speculative_launch.get(a.id) and a.id not in adopted:
            continue
        out.append(a.id)
    return out


def render_evidence(inv, legal: list[str], results: dict) -> list[dict]:
    """Chat parts for the legal evidence (identical rendering and limits for every method)."""
    by = inv.by_id()
    parts: list[dict] = []
    images = 0
    for k, aid in enumerate(legal, 1):
        a = by[aid]
        res = results.get(aid)
        if res is None:
            continue
        args = {key: v for key, v in a.arguments.items()}
        head = f"[Evidence {k}] {a.tool} {json.dumps(args, sort_keys=True)}"
        texts, imgs = [], []
        for part in getattr(res, "evidence", None) or []:
            kind = part.get("type")
            if kind == "text":
                texts.append(str(part.get("text") or part.get("value") or ""))
            elif kind == "image_url":
                imgs.append({"type": "image_url", "image_url": part["image_url"]})
            elif kind == "image" and part.get("value"):
                url = str(part["value"])
                imgs.append({"type": "image_url", "image_url": {"url": url}} if url.startswith("data:")
                            else image_part(url))
        if not texts and getattr(res, "data", None):
            data = {k2: v2 for k2, v2 in res.data.items() if k2 not in ("image", "rendered_image") and
                    not (isinstance(v2, str) and len(v2) > 400)}
            texts.append(json.dumps(data, default=str)[:EVIDENCE_LIMITS["max_text_chars_per_action"]])
        text = "\n".join(t for t in texts if t)[:EVIDENCE_LIMITS["max_text_chars_per_action"]]
        parts.append({"type": "text", "text": f"{head}\n{text}".strip()})
        for im in imgs:
            if images >= EVIDENCE_LIMITS["max_images_total"]:
                break
            parts.append(im)
            images += 1
    return parts


def generate_answer(dataset: str, row_position: int, image_dir, evidence_parts: list[dict]) -> dict[str, Any]:
    """Answer from the public question, its images and the legal evidence parts."""
    from . import datasets as ds

    items, meta = ds.public_example(dataset, int(row_position), image_dir)
    content = question_parts(items)
    if evidence_parts:
        content.append({"type": "text", "text": "Tool evidence gathered for this question:"})
        content += evidence_parts
    else:
        content.append({"type": "text", "text": "No tool evidence is available for this question."})
    messages = [{"role": "system", "content": ANSWER_PROMPT}, {"role": "user", "content": content}]
    try:
        r = chat(messages, decoding=ANSWER_DECODING)
    except Exception as exc:  # noqa: BLE001 - recorded disposition
        return {"status": "MODEL_ERROR", "error": f"{type(exc).__name__}: {exc}"[:300], "answer": None}
    return {"status": "OK", "answer": (r["message"].get("content") or "").strip(), "seconds": r["seconds"],
            "usage": r["usage"], "finish_reason": r["finish_reason"], "model": r["model"],
            "prompt_sha256": prompt_identity(), "evidence_items": sum(1 for p in evidence_parts if p["type"] == "text"),
            "evidence_images": sum(1 for p in evidence_parts if p["type"] == "image_url"),
            "question_prompt_sha256": meta.get("prompt_sha256")}


def score(dataset: str, row_position: int, answer: str | None) -> dict[str, Any]:
    """Native rule scoring (ground truth read only here, after the answer exists)."""
    from . import datasets as ds
    from .scoring import rule_score

    row = ds.metadata_frame(dataset).iloc[int(row_position)].to_dict()
    return rule_score(dataset, row, answer)


def answer_fields(rec: dict, answer: dict | None, sc: dict | None, *, planning_seconds: float | None = None) -> dict:
    """Answer-level record fields; evidence completeness and answer correctness stay distinct.

    Joint success (declared before execution): evidence complete AND budget respected AND the
    tool-evidence-ready deadline met AND the native score marks the answer correct. A correct
    answer from incomplete evidence is reported (``partial_evidence_correct``) but never counts as
    a successful investigation.
    """
    timing = rec.get("timing") or {}
    ev = timing.get("evidence_ready_s")
    drain = timing.get("drain_s")
    ans_s = (answer or {}).get("seconds")
    # The answer is generated after the execution has drained (in-flight speculation finishes first).
    answer_ready = None if ans_s is None or drain is None else round(drain + ans_s, 6)
    out = {"final_answer": (answer or {}).get("answer"), "answer_generation": answer,
           "timing_answer": {"planning_s": planning_seconds, "evidence_ready_s": ev, "drain_s": drain,
                             "answer_generation_s": ans_s, "answer_ready_s": answer_ready,
                             "question_to_answer_s": None if answer_ready is None else
                             round(answer_ready + (planning_seconds or 0.0), 6),
                             "deadline_definition": "tool-evidence-ready (declared); answer-ready and question-to-"
                                                    "answer latencies are reported, not deadline-checked"}}
    complete = bool(rec.get("evidence_complete"))
    constraints_failed = not complete or rec.get("budget_respected") is False or rec.get("deadline_met") is False
    if sc is not None:
        correct = sc.get("correct")
        out.update(correct=correct, official_score=sc.get("score"), scoring=sc,
                   partial_evidence_correct=bool(correct) and not complete,
                   joint_success_answer=(False if constraints_failed else None) if correct is None else bool(
                       correct and complete and rec.get("budget_respected") and rec.get("deadline_met") is not False))
    elif constraints_failed:
        # 2026-12-07 correction: without a scored answer joint success is still known to be false when the
        # evidence, budget or deadline conjunct already failed (the run must not leave the denominator).
        out["joint_success_answer"] = False
    return out
