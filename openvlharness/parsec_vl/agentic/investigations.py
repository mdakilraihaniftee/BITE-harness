"""Conditional multi-action investigations: plan schema, generation, validation,
model applicability and conversion to the final mathematical model.

An *investigation* is a frozen action plan for one benchmark question:

* actions — stable tool invocations (tool, arguments, input artifacts) with explicit
  ``depends_on`` (data dependencies, ``$<id>.<path>`` bindings), a worker
  assignment, a resource pool, a local-credit charge, a duration *estimate*
  (development profile; never a confirmatory measurement), and
* ``probe`` actions — observations whose operational outcome (``ok``/``failed``,
  decided by the declared ``expect`` rule on the actual tool result) distinguishes
  declared worlds; probes are required in every world (the mandatory observation
  backbone),
* ``guards`` — an action is *required* in a world iff every guard (probe, outcome)
  holds there; unguarded actions are required everywhere,
* ``speculative_ok`` — the action may be launched before its guards are resolved
  (only side-effect-free perception tools whose inputs exist before the guard
  resolves), and
* worlds — declared prior configurations of probe outcomes with integer weights
  (the scheduler sees weights and the observed outcomes, never the realized world).

Plan categories are kept apart in every report: ``controlled_benchmark_grounded``
(generated here from a benchmark example and a declared structure template),
``human_diagnostic`` (researcher-authored witnesses) and ``agent_generated``
(converted from a worker's ``Execute_Action_Plan``; see ``from_agent_plan``).
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field, replace
from fractions import Fraction
from typing import Any

from .run_identity import fingerprint

TOOLS = {
    "Visual_Grounding_Tool": {"pool": "gpu_sam3", "expect": "detections", "speculation_safe": True},
    "OCR_Tool": {"pool": "gpu_ocr", "expect": "text", "speculation_safe": True},
    "Depth_Estimation_Tool": {"pool": "gpu_depth", "expect": "image", "speculation_safe": True},
    "Zoom_In_Tool": {"pool": "cpu_local", "expect": "image", "speculation_safe": True},
    "Camera_Trajectory_Tool": {"pool": "gpu_depth", "expect": None, "speculation_safe": True},
}
BINDING = re.compile(r"^\$([A-Za-z][\w-]{0,31})\.([\w.]+)$")
STRUCTURES = (
    "independent_parallel", "observation_dependent", "multi_conditional", "binding_budget",
    "shared_resource_competition", "resource_delayed_observation", "useful_speculation",
    "harmful_speculation", "waiting_preferable", "no_improvement_possible",
)
NEGATIVE_CONTROLS = ("no_improvement_possible", "waiting_preferable", "harmful_speculation", "independent_parallel")
FAMILIES = {
    "grounding_counting": ("CountQA", "FSC147_val"),
    "inspection_ocr": ("VStarBench", "FREAK_MCQ"),
    "spatial_depth": ("SparBench_tiny", "ERQA"),
    "multi_image": ("MMSIBench_wo_circular", "MindCubeBench_tiny_raw_qa"),
}
# Twelve cases per family: every structure once, then the two mechanism-relevant ones again
# (the second resource-delayed case uses the shared-blocking variant of research witness W14).
FAMILY_SCHEDULE = STRUCTURES + ("resource_delayed_observation:shared_blocking", "useful_speculation")


@dataclass(frozen=True)
class Action:
    id: str
    tool: str
    arguments: dict
    depends_on: tuple = ()
    worker: str = "worker_1"
    probe: bool = False
    guards: tuple = ()                 # ((probe_id, "ok"|"failed"), ...)
    speculative_ok: bool = False
    estimate: float = 1.0              # seconds (development estimate)
    charge: int = 1                    # local tool credits per committed call
    pool: str = "cpu_local"
    expect: str | None = None

    def bindings(self) -> list[tuple[str, str, str]]:
        out = []
        for key, value in self.arguments.items():
            match = BINDING.match(value) if isinstance(value, str) else None
            if match:
                out.append((key, match.group(1), match.group(2)))
        return out


@dataclass(frozen=True)
class World:
    name: str
    weight: int
    outcomes: dict                     # probe_id -> "ok" | "failed"


@dataclass
class Investigation:
    investigation_id: str
    family: str
    structure: str
    category: str                      # controlled_benchmark_grounded | human_diagnostic | agent_generated
    source: dict                       # dataset, question_id, row_position, images
    question: str
    actions: list
    worlds: list
    notes: str = ""
    estimates_source: str = ""
    extra: dict = field(default_factory=dict)

    # ---- derived ---------------------------------------------------------------------------
    def by_id(self) -> dict[str, Action]:
        return {a.id: a for a in self.actions}

    def probes(self) -> list[Action]:
        return [a for a in self.actions if a.probe]

    def required(self, world: World) -> frozenset:
        return frozenset(a.id for a in self.actions
                         if all(world.outcomes.get(p) == v for p, v in a.guards))

    def total_charge(self) -> int:
        return sum(a.charge for a in self.actions)

    def mandatory_charge_worst(self) -> int:
        return max(sum(self.by_id()[i].charge for i in self.required(w)) for w in self.worlds)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["plan_id"] = self.plan_id
        return d

    @property
    def plan_id(self) -> str:
        body = {k: v for k, v in asdict(self).items() if k not in ("notes", "extra")}
        return f"plan-{fingerprint(body, 12)}"

    @classmethod
    def from_dict(cls, raw: dict) -> "Investigation":
        actions = [Action(**{**a, "depends_on": tuple(a.get("depends_on", ())),
                             "guards": tuple(tuple(g) for g in a.get("guards", ()))}) for a in raw["actions"]]
        worlds = [World(**w) for w in raw["worlds"]]
        fields_ = {k: raw[k] for k in ("investigation_id", "family", "structure", "category", "source", "question")}
        return cls(**fields_, actions=actions, worlds=worlds, notes=raw.get("notes", ""),
                   estimates_source=raw.get("estimates_source", ""), extra=raw.get("extra", {}))


# ---------------------------------------------------------------- validation
class PlanInvalid(ValueError):
    pass


def validate(inv: Investigation, *, max_actions: int = 8, max_depth: int = 3) -> None:
    """Structural validity (the live executor additionally validates tool schemas)."""
    ids = [a.id for a in inv.actions]
    if not inv.actions or len(set(ids)) != len(ids):
        raise PlanInvalid("empty plan or duplicate action ids")
    if len(inv.actions) > max_actions:
        raise PlanInvalid(f"more than {max_actions} actions")
    by = inv.by_id()
    probes = {a.id for a in inv.probes()}
    for a in inv.actions:
        if a.tool not in TOOLS:
            raise PlanInvalid(f"{a.id}: unsupported tool {a.tool}")
        if a.estimate <= 0 or a.charge < 0:
            raise PlanInvalid(f"{a.id}: estimate must be positive and charge nonnegative")
        for d in a.depends_on:
            if d not in by:
                raise PlanInvalid(f"{a.id}: unknown dependency {d}")
        for _, producer, _ in a.bindings():
            if producer not in a.depends_on:
                raise PlanInvalid(f"{a.id}: binding to ${producer} without depends_on")
        for p, v in a.guards:
            if p not in probes or v not in ("ok", "failed"):
                raise PlanInvalid(f"{a.id}: guard must reference a probe with outcome ok/failed")
        if a.probe and (a.guards or any(d not in probes for d in a.depends_on)):
            raise PlanInvalid(f"{a.id}: probes are unguarded and depend only on probes")
        if a.speculative_ok and (not TOOLS[a.tool]["speculation_safe"] or not a.guards):
            raise PlanInvalid(f"{a.id}: only guarded speculation-safe actions may be speculative")
        if a.speculative_ok and any(d in probes and any(g[0] == d for g in a.guards) for d in a.depends_on):
            raise PlanInvalid(f"{a.id}: a speculative action cannot consume its own guard's observation")
    order = topological(inv)
    depth: dict[str, int] = {}
    for aid in order:
        depth[aid] = 1 + max((depth[d] for d in by[aid].depends_on), default=0)
    if max(depth.values()) > max_depth:
        raise PlanInvalid(f"dependency chains longer than {max_depth}")
    if not inv.worlds or any(w.weight <= 0 or set(w.outcomes) != probes or
                             set(w.outcomes.values()) - {"ok", "failed"} for w in inv.worlds):
        raise PlanInvalid("every world needs a positive weight and an outcome for every probe")
    seen = set()
    for w in inv.worlds:
        key = tuple(sorted(w.outcomes.items()))
        if key in seen:
            raise PlanInvalid("duplicate world outcome configuration")
        seen.add(key)
        req = inv.required(w)
        for aid in req:
            if set(by[aid].depends_on) - req:
                raise PlanInvalid(f"world {w.name}: required action {aid} has a non-required prerequisite")


def topological(inv: Investigation) -> list[str]:
    by = inv.by_id()
    order: list[str] = []
    state: dict[str, int] = {}

    def visit(aid: str) -> None:
        if state.get(aid) == 2:
            return
        if state.get(aid) == 1:
            raise PlanInvalid("dependency cycle")
        state[aid] = 1
        for d in by[aid].depends_on:
            visit(d)
        state[aid] = 2
        order.append(aid)

    # Probes first (stable), then the rest in declaration order.
    for a in sorted(inv.actions, key=lambda x: (not x.probe, inv.actions.index(x))):
        visit(a.id)
    return order


# ---------------------------------------------------------------- applicability
def applicability(inv: Investigation, *, durations_estimated: bool = True) -> dict[str, Any]:
    """Which mathematical statements apply to this plan (never claim exactness beyond scope)."""
    try:
        validate(inv)
    except PlanInvalid as exc:
        return {"class": "INVALID_PLAN", "reasons": [str(exc)]}
    reasons = []
    try:
        problem = to_capacity_problem(inv, capacities={"gpu_sam3": 1}, workers=4)
        errors = problem.model.errors()
    except (ValueError, KeyError) as exc:
        return {"class": "UNSUPPORTED_MATHEMATICAL_SCOPE", "reasons": [f"conversion failed: {exc}"]}
    if errors:
        return {"class": "UNSUPPORTED_MATHEMATICAL_SCOPE", "reasons": list(errors)}
    if inv.category == "agent_generated":
        reasons.append("worlds and outcome weights are declared priors, not observed counterfactuals")
    if durations_estimated:
        reasons.append("durations are development estimates; live durations are stochastic")
    pools = {a.pool for a in inv.actions}
    shared = any(sum(1 for a in inv.actions if a.pool == p) > 1 for p in pools)
    if inv.category == "agent_generated":
        cls = "APPROXIMATE_MODEL_ONLY"
    elif shared:
        cls = "FINITE_CAPACITY_NECESSARY_BOUNDS_SUPPORTED"
        reasons.append("finite shared capacity: necessary bounds and windows apply; capacity-free exact "
                       "normal-form theorems do not")
    else:
        cls = "EXACT_MODEL_SUPPORTED"
        reasons.append("dedicated pools: capacity-free exact characterization applies to the declared model")
    return {"class": cls, "reasons": reasons}


# ---------------------------------------------------------------- conversion
def _q(seconds: float) -> Fraction:
    return Fraction(max(1, round(seconds * 1000)), 1000)


def to_capacity_problem(inv: Investigation, *, capacities: dict[str, int], workers: int,
                        per_worker: int | None = None, budget: int | None = None,
                        dispatch: str = "LOCAL_COMPLETION_EVENT", durations: dict | None = None,
                        charges: dict | None = None, worlds: list | None = None,
                        exclude: frozenset = frozenset()):
    """CapacityProblem of the final method (normalform BackboneModel + renewable resources).

    Resources: one per declared pool (capacity from ``capacities``, default 1), one
    global worker-slot resource, and optionally one per agent worker (``per_worker``
    concurrent calls). Demands are 0/1. Times are exact rationals (ms resolution).
    """
    from ..research.capacity_bounds import CapacityProblem
    from ..research.normalform_model import BackboneModel, Operation, World as MWorld

    order = [a for a in topological(inv) if a not in exclude]
    by = inv.by_id()
    index = {aid: i for i, aid in enumerate(order)}
    probes = {a.id for a in inv.probes()}
    durations = durations or {}
    charges = charges or {}
    pools = sorted({by[a].pool for a in order})
    agents = sorted({by[a].worker for a in order})
    ops = []
    for aid in order:
        a = by[aid]
        guard = tuple((index[p], v) for p, v in a.guards if p in index)
        ops.append(Operation(aid, (charges.get(aid, a.charge),), tuple(index[d] for d in a.depends_on if d in index),
                             guard, a.speculative_ok or not a.guards, aid not in probes, 0))
    use_worlds = worlds if worlds is not None else inv.worlds
    mworlds = []
    for w in use_worlds:
        req = frozenset(index[i] for i in inv.required(w) if i in index)
        mworlds.append(MWorld(w.weight, req, tuple(_q(durations.get(aid, by[aid].estimate)) for aid in order),
                              tuple(w.outcomes[aid] if aid in probes else "x" for aid in order),
                              tuple(0 for _ in order)))
    model = BackboneModel(inv.investigation_id, tuple(ops), tuple(mworlds),
                          frozenset(index[p] for p in probes if p in index),
                          None if budget is None else (budget,))
    caps = [max(1, int(capacities.get(p, 1))) for p in pools] + [workers]
    if per_worker:
        caps += [per_worker] * len(agents)
    demands = []
    for aid in order:
        row = [int(by[aid].pool == p) for p in pools] + [1]
        if per_worker:
            row += [int(by[aid].worker == g) for g in agents]
        demands.append(tuple(row))
    return CapacityProblem(model, tuple(caps), tuple(demands), dispatch)


# ---------------------------------------------------------------- generation
_COUNT = re.compile(r"how many\s+([a-z][a-z \-]{1,40}?)(?:\s+(?:are|is|can|do|does|in|on|of|there|visible)\b|[?.,]|$)", re.I)
QUADRANTS = {"top_left": [0, 0, 520, 520], "top_right": [480, 0, 1000, 520], "bottom_left": [0, 480, 520, 1000],
             "bottom_right": [480, 480, 1000, 1000], "center": [250, 250, 750, 750], "top_half": [0, 0, 1000, 520],
             "bottom_half": [0, 480, 1000, 1000]}


def grounding_query(question: str, family: str) -> str:
    """Declared query rule: uses only the public question text, never the answer."""
    if family == "inspection_ocr":
        return "text"
    match = _COUNT.search(question or "")
    if match:
        return match.group(1).strip()[:40]
    return "main object"


def _template(structure: str, family: str, query: str, image_count: int, est: dict,
              variant: str = "") -> tuple[list, list, str]:
    """Declared structure templates. Returns (actions, worlds, note)."""
    img1 = "input_image_1"
    img2 = "input_image_2" if image_count >= 2 else "input_image_1"
    side = {"grounding_counting": "Visual_Grounding_Tool", "inspection_ocr": "OCR_Tool",
            "spatial_depth": "Depth_Estimation_Tool", "multi_image": "Depth_Estimation_Tool"}[family]
    side_args = {"image_id": img1} if side != "Visual_Grounding_Tool" else {"image_id": img1, "query": "object"}
    # Recovery tool used on a crop when the full-resolution observation fails (declared per family).
    rec = {"grounding_counting": "Depth_Estimation_Tool", "inspection_ocr": "OCR_Tool",
           "spatial_depth": "Depth_Estimation_Tool", "multi_image": "Depth_Estimation_Tool"}[family]

    def A(i, tool, args, deps=(), worker="worker_1", probe=False, guards=(), spec=False, charge=1):
        return Action(i, tool, dict(args), tuple(deps), worker, probe, tuple(guards), spec,
                      float(est[tool]), charge, TOOLS[tool]["pool"], TOOLS[tool]["expect"])

    G, O, Z, D = "Visual_Grounding_Tool", "OCR_Tool", "Zoom_In_Tool", "Depth_Estimation_Tool"
    ok, failed = ("p", "ok"), ("p", "failed")
    probe = A("p", G, {"image_id": img1, "query": query}, probe=True)
    if structure == "independent_parallel":
        acts = [A("a", G, {"image_id": img1, "query": query}), A("b", side, side_args, worker="worker_2"),
                A("c", Z, {"image_id": img2, "coords": QUADRANTS["center"]}, worker="worker_3"),
                A("d", G, {"image_id": img2, "query": query}, worker="worker_3")]
        return acts, [World("only", 1, {})], "No conditional work: ordinary parallelism is the only opportunity."
    if structure == "observation_dependent":
        acts = [probe, A("z", Z, {"image_id": img1, "coords": "$p.boxes_normalized.0"}, ["p"], guards=[ok]),
                A("v", side if side != D else G, {"image_id": "$z.image", **({"query": query} if side in (G, D) else {})},
                  ["z"], guards=[ok]),
                A("w", D, {"image_id": img2}, worker="worker_2")]
        return acts, [World("found", 3, {"p": "ok"}), World("absent", 1, {"p": "failed"})], \
            "Conditional work consumes the probe's own output: it cannot be speculated."
    if structure == "multi_conditional":
        q = A("q", side if side != G else O, {"image_id": img2}, worker="worker_2", probe=True)
        acts = [probe, q,
                A("za", Z, {"image_id": img1, "coords": QUADRANTS["top_half"]}, guards=[failed], spec=True),
                A("ga", rec, {"image_id": "$za.image"}, ["za"], guards=[failed], spec=True),
                A("zb", Z, {"image_id": img2, "coords": QUADRANTS["bottom_half"]}, worker="worker_2",
                  guards=[("q", "failed")], spec=True),
                A("gb", rec, {"image_id": "$zb.image"}, ["zb"], worker="worker_2",
                  guards=[("q", "failed")], spec=True)]
        worlds = [World("both_ok", 4, {"p": "ok", "q": "ok"}), World("p_fail", 2, {"p": "failed", "q": "ok"}),
                  World("q_fail", 2, {"p": "ok", "q": "failed"}), World("both_fail", 1, {"p": "failed", "q": "failed"})]
        return acts, worlds, "Two observations, each gating its own speculatable recovery chain."
    if structure == "binding_budget":
        acts = [probe,
                A("z1", Z, {"image_id": img1, "coords": QUADRANTS["top_left"]}, guards=[failed], spec=True),
                A("g1", rec, {"image_id": "$z1.image"}, ["z1"], guards=[failed], spec=True, charge=2),
                A("z2", Z, {"image_id": img1, "coords": QUADRANTS["bottom_right"]}, worker="worker_2", guards=[failed],
                  spec=True),
                A("g2", rec, {"image_id": "$z2.image"}, ["z2"], worker="worker_2", guards=[failed],
                  spec=True, charge=2),
                A("f", side, side_args, worker="worker_3")]
        return acts, [World("found", 1, {"p": "ok"}), World("absent", 1, {"p": "failed"})], \
            "Two expensive recovery chains; under the TIGHT budget speculating both forfeits mandatory work."
    if structure == "shared_resource_competition":
        acts = [probe, A("r1", G, {"image_id": img2, "query": "object"}, worker="worker_2"),
                A("r2", G, {"image_id": img1, "query": "person"}, worker="worker_3"),
                A("zc", Z, {"image_id": img1, "coords": QUADRANTS["center"]}, guards=[failed], spec=True),
                A("gc", G, {"image_id": "$zc.image", "query": query}, ["zc"], guards=[failed], spec=True)]
        return acts, [World("found", 2, {"p": "ok"}), World("absent", 1, {"p": "failed"})], \
            "Observation and mandatory work compete for one grounding service."
    if structure == "resource_delayed_observation" and variant == "shared_blocking":
        # Research witness W14 (capacity_phase3_cases) mapped to tools: a mandatory chain
        # grounding -> depth-of-rendering competes with the grounding probe for the single SAM3
        # service. For deadlines below the probe-first schedule, the chain must start first, the
        # observation is delayed by the shared service, and the OCR needed only in the "found"
        # world must be launched before the observation (capacity-conditioned forcing; level E
        # derives it, level B with normalized information timing does not).
        acts = [probe,
                A("j", G, {"image_id": img2, "query": "object"}, worker="worker_2"),
                A("j2", D, {"image_id": "$j.rendered_image"}, ["j"], worker="worker_2"),
                A("k", O, {"image_id": img1}, worker="worker_3", guards=[ok], spec=True)]
        return acts, [World("found", 1, {"p": "ok"}), World("absent", 2, {"p": "failed"})], \
            "Shared-blocking witness (W14 pattern): a mandatory chain delays the observation on a shared service."
    if structure == "resource_delayed_observation":
        # Capacity-witness pattern (capacity_cases.observation_delay mapped to tools): an ordinary
        # observation and the distinguishing observation share one service; recovery work is on
        # another pool. Under a tight deadline the delayed distinction forces early acquisitions.
        acts = [A("o", G, {"image_id": img2, "query": "object"}, probe=True, worker="worker_2"),
                probe,
                A("ra", side if side != G else D, {"image_id": img1}, guards=[ok], spec=True, charge=1),
                A("rb", Z if side == G else O if side == O else D,
                  {"image_id": img2, **({"coords": QUADRANTS["center"]} if side == G else {})},
                  worker="worker_3", guards=[failed], spec=True, charge=1)]
        return acts, [World("found", 1, {"o": "ok", "p": "ok"}), World("absent", 1, {"o": "ok", "p": "failed"})], \
            "Distinguishing observation shares its service with an ordinary observation (capacity-delayed information)."
    if structure == "useful_speculation":
        acts = [probe, A("zs", Z, {"image_id": img1, "coords": QUADRANTS["center"]}, guards=[failed], spec=True),
                A("gs", rec, {"image_id": "$zs.image"}, ["zs"], guards=[failed], spec=True),
                A("e", side, side_args, worker="worker_2")]
        return acts, [World("found", 1, {"p": "ok"}), World("absent", 3, {"p": "failed"})], \
            "Recovery is likely needed and runs on a free path: speculation should help."
    if structure == "harmful_speculation":
        acts = [probe, A("zh", Z, {"image_id": img1, "coords": QUADRANTS["center"]}, guards=[failed], spec=True),
                A("dh", rec, {"image_id": "$zh.image"}, ["zh"], guards=[failed], spec=True, charge=3),
                A("gh", G, {"image_id": "$zh.image", "query": query}, ["zh"], guards=[failed], spec=True, charge=3)]
        return acts, [World("found", 9, {"p": "ok"}), World("absent", 1, {"p": "failed"})], \
            "Recovery is rarely needed and expensive: speculation mostly wastes credits."
    if structure == "waiting_preferable":
        acts = [probe, A("gw", G, {"image_id": img1, "query": "object"}, guards=[failed], spec=True, charge=2),
                A("e", side, side_args, worker="worker_2")]
        return acts, [World("found", 4, {"p": "ok"}), World("absent", 1, {"p": "failed"})], \
            "The recovery competes with the probe for its own service: waiting is preferable."
    if structure == "no_improvement_possible":
        acts = [probe, A("z", Z, {"image_id": img1, "coords": "$p.boxes_normalized.0"}, ["p"]),
                A("v", G, {"image_id": "$z.image", "query": query}, ["z"])]
        return acts, [World("only", 1, {"p": "ok"})], "A single dependent chain: no scheduling freedom (negative control)."
    raise ValueError(f"unknown structure {structure}")


def generate(family: str, structure: str, case: int, example: dict, estimates: dict,
             estimates_source: str) -> Investigation:
    structure, _, variant = structure.partition(":")
    query = grounding_query(example.get("question", ""), family)
    acts, worlds, note = _template(structure, family, query, int(example.get("image_count", 1)), estimates, variant)
    inv = Investigation(
        investigation_id=f"{family}-{case:02d}-{structure}" + (f"-{variant}" if variant else ""),
        family=family, structure=structure, category="controlled_benchmark_grounded",
        source={k: example.get(k) for k in ("dataset", "question_id", "row_position", "image_count", "dataset_revision")},
        question=example.get("question", "")[:500], actions=acts, worlds=worlds,
        notes=note + " Controlled benchmark-grounded workload (declared template); not natural agent behaviour.",
        estimates_source=estimates_source, extra={"variant": variant} if variant else {})
    validate(inv)
    return inv


def diagnostic_witness(estimates: dict, estimates_source: str) -> Investigation:
    """Human-authored diagnostic: the Phase 3 three-operation witness mapped to tools."""
    G, O = "Visual_Grounding_Tool", "OCR_Tool"
    acts = [Action("p", G, {"image_id": "input_image_1", "query": "sign"}, (), "worker_1", True, (), False,
                   estimates[G], 1, TOOLS[G]["pool"], "detections"),
            Action("k", O, {"image_id": "input_image_1"}, (), "worker_2", False, (("p", "failed"),), True,
                   estimates[O], 1, TOOLS[O]["pool"], "text")]
    return Investigation("diagnostic-00-witness", "diagnostic", "resource_delayed_observation", "human_diagnostic",
                         {"dataset": None, "question_id": None}, "What does the sign say?", acts,
                         [World("found", 1, {"p": "ok"}), World("absent", 1, {"p": "failed"})],
                         notes="Researcher-authored diagnostic witness; excluded from confirmatory populations.",
                         estimates_source=estimates_source)


def from_agent_plan(plan: dict, *, investigation_id: str, estimates: dict, p_ok: float = 0.8,
                    source: dict | None = None, question: str = "") -> Investigation:
    """Agent-generated ``Execute_Action_Plan`` (canonical form) -> investigation.

    The primary branch's goal action becomes the probe (outcome = its declared
    ``expect`` check); every alternative branch is guarded on the probe failing.
    Worlds use the declared prior ``p_ok`` (development estimate), never the run's
    realized outcome. Unsupported shapes raise PlanInvalid.
    """
    actions_raw = plan.get("actions") or []
    if not actions_raw:
        raise PlanInvalid("agent plan has no actions")
    goal = plan.get("goal") or actions_raw[-1]["id"]
    acts = []
    for item in actions_raw:
        tool = item["tool"]
        if tool not in TOOLS:
            raise PlanInvalid(f"unsupported tool {tool}")
        acts.append(Action(item["id"], tool, dict(item.get("arguments", {})), tuple(item.get("depends_on", ())),
                           "worker_1", item["id"] == goal, (), False, float(estimates.get(tool, 1.0)), 1,
                           TOOLS[tool]["pool"], item.get("expect") or TOOLS[tool]["expect"]))
    probe_deps = set()
    for a in acts:
        if a.probe:
            probe_deps |= set(a.depends_on)
    # Probes may depend only on probes; prerequisites of the goal become probes with a
    # degenerate single outcome when needed (declared, recorded in notes).
    acts = [replace(a, probe=True) if a.id in probe_deps else a for a in acts]
    worlds_ok = {a.id: "ok" for a in acts if a.probe}
    for index, alt in enumerate(plan.get("alternatives") or [], 1):
        local = {item["id"] for item in alt.get("actions") or []}

        def rename(value, _local=local, _index=index):
            # "$z.image" inside alternative k refers to that alternative's own action z.
            match = BINDING.match(value) if isinstance(value, str) else None
            if match and match.group(1) in _local:
                return f"$alt{_index}_{match.group(1)}.{match.group(2)}"
            return value
        for item in alt.get("actions") or []:
            tool = item["tool"]
            if tool not in TOOLS:
                raise PlanInvalid(f"unsupported tool {tool}")
            deps = tuple(item.get("depends_on", ()))
            spec = TOOLS[tool]["speculation_safe"] and not any(BINDING.match(str(v)) and v.split(".")[0][1:] == goal
                                                                 for v in item.get("arguments", {}).values())
            acts.append(Action(f"alt{index}_{item['id']}", tool,
                               {k: rename(v) for k, v in (item.get("arguments") or {}).items()},
                               tuple(f"alt{index}_{d}" for d in deps), f"worker_{1 + index}", False,
                               ((goal, "failed"),), spec, float(estimates.get(tool, 1.0)), 1, TOOLS[tool]["pool"],
                               item.get("expect") or TOOLS[tool]["expect"]))
    weight_ok = max(1, round(p_ok * 10))
    worlds = [World("goal_ok", weight_ok, dict(worlds_ok))]
    if plan.get("alternatives"):
        failed = dict(worlds_ok)
        failed[goal] = "failed"
        worlds.append(World("goal_failed", 10 - weight_ok, failed))
    inv = Investigation(investigation_id, "agent_generated", "agent_plan", "agent_generated", source or {}, question,
                        acts, worlds, notes=f"Converted agent plan; worlds use declared prior p_ok={p_ok}.",
                        estimates_source="declared prior")
    validate(inv)
    return inv


# ---------------------------------------------------------------- declared references
def reference_times(inv: Investigation, *, capacities: dict, workers: int, per_worker: int | None,
                    seconds: float = 30.0) -> dict:
    """Declared deadline references from the plan and development estimates only:

    * ``T_opt``  — exact robust optimum (min over original policies of the worst-world
      evidence-ready time) of the declared model, from the frozen independent reference
      ``capacity_flexible.optimum`` (automatic, complete action enumeration);
    * ``T_wait`` — worst declared world under ordinary ready-action parallel execution (B3).
    No hidden realized outcome or measured confirmatory duration is read.
    """
    from .policies import BASELINES
    from .replay import ReplaySettings, run
    from .reference import exact_optimum

    est = {a.id: a.estimate for a in inv.actions}
    settings = ReplaySettings(capacities, workers, per_worker)
    wait = max(run(inv, BASELINES["B3"], settings, world=i, durations=est)["timing"]["evidence_ready_s"]
               for i in range(len(inv.worlds)))
    problem = to_capacity_problem(inv, capacities=capacities, workers=workers, per_worker=per_worker)
    ref = exact_optimum(problem, {"objective": "robust"}, seconds=seconds)
    if ref["status"] == "OPTIMAL":
        opt, source = float(ref["value"]), "exact_robust_optimum"
    else:
        spec = max(run(inv, BASELINES["B5"], settings, world=i, durations=est)["timing"]["evidence_ready_s"]
                   for i in range(len(inv.worlds)))
        opt, source = min(spec, wait), f"eager_reference ({ref['status']})"
    return {"T_opt": round(opt, 6), "T_wait": round(max(wait, opt), 6), "T_opt_source": source}


def deadline_for(level: str, refs: dict, levels: dict) -> float | None:
    if level in (None, "NONE"):
        return None
    spec = levels[level]
    lo, hi = refs["T_opt"], refs["T_wait"]
    return round((lo + spec["fraction"] * (hi - lo)) * spec.get("multiplier", 1.0) + spec.get("slack_s", 0.0), 6)


def budget_for(level: str, inv: Investigation, levels: dict) -> int | None:
    if level in (None, "NONE"):
        return None
    mand, total = inv.mandatory_charge_worst(), inv.total_charge()
    spec = levels[level]
    return int(mand + round(spec["fraction"] * (total - mand)) + spec.get("offset", 0))
