"""Production fixtures and scope controls through the common contingent host."""

from dataclasses import replace
from itertools import product

from ..conditional_rollout import select
from .continuation_fixture import extended
from .final_study import reference_fixture

ARMS = ("legacy", "wait", "protected", "lookahead", "conventional", "structured", "selected")


def specifications():
    for index, (kind, speed) in enumerate(product(
        ("matched", "tight", "artifact", "reuse", "mandatory", "no_speculation"),
        ("short", "medium", "long")
    )):
        yield {"name": f"pub-fixture-{kind}-{speed}", "kind": kind, "speed": speed,
               "world": 2 if kind == "tight" else index % 4, "capacity": 1 + index % 2,
               "scale": (0.35, 0.85, 1.75)[index % 3], "width": 1 + index % 3}


def run_case(spec, out, config, repeats):
    from ..fixture import SIGN_TEXT

    rows = []
    for repeat in range(repeats):
        offset = (repeat + spec["width"]) % len(ARMS)
        for arm in (*ARMS[offset:], *ARMS[:offset]):
            path = out / spec["name"] / f"{repeat}-{arm}"
            knobs = replace(config, seconds=0.025)
            if arm == "conventional":
                knobs = replace(knobs, generator="conventional", bound="none", post_decision=False, anytime=False, gate=False)
            elif arm == "structured":
                knobs = replace(knobs, anytime=False, gate=False)
            elif arm == "protected":
                knobs = replace(knobs, evaluate=False)
            policy = "rollout" if arm in ("conventional", "structured", "selected") else arm
            row = extended(path, spec, policy, planning=knobs)
            if row["status"] == "completed" and any(text != SIGN_TEXT for actor in row["bound_text"].values()
                                                     for text in actor.values()):
                raise AssertionError("Adopted crop did not bind to actor-local OCR")
            if arm in ("selected", "structured", "conventional", "protected"):
                cap = spec["capacity"]
                ref = reference_fixture(row, spec["name"])
                ref = ref.view(replace(ref.instance, workers=2 + cap, capacities=(1, 1, cap)))
                state, batches = ref.initial(), []
                while not ref.complete(state):
                    batch = select(ref, state, knobs).batch
                    if not batch and not state.running:
                        break
                    batches.append(batch)
                    state = next(s for _, s in ref.advance(state, batch) if spec["world"] in s.support)
                row["model"] = {"batches": batches, "time_ms": state.time, "complete": ref.complete(state),
                                "charges": ref.vector(ref.dispatched(state))[0]}
            rows.append({"policy": arm, "repeat": repeat, **row})
    errors = {}
    if spec["kind"] == "tight" and spec["speed"] == "short":
        for name, flags in (("omitted_world", {"supported_worlds": (0, 1)}), ("backend_failure", {"fail_backend": True})):
            errors[name] = extended(out / spec["name"] / name, spec, "rollout", planning=config, **flags)
        if errors["omitted_world"]["status"] != "observation_outside_support" or errors["backend_failure"]["status"] == "completed":
            raise AssertionError("Unexpected runtime outcome escaped the supported contract")
    return {**spec, "rows": rows, "support_controls": errors}
