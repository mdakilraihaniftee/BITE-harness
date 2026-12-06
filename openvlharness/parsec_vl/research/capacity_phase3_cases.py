"""Additional Phase 3 populations (generated and hashed before any evaluation).

A  analytical witnesses with hand-derived expected conclusions (WITNESSES)
B  the 140 retained Phase 2 flexible models (read from the frozen r3 run)
C  29 substantive + 10 residual expected gaps and 6 robust gaps (ids below)
D  fresh tiny independent-reference models
E  development models (method selection only; never confirmatory)
F  fresh frozen information-capacity-charge interaction models
G  broader independently sampled models (Phase 1 families, small sizes)
J  symbolic structures (witness structures + tiny interaction structures)
K  scaling layouts (worlds 4-64, identities 8-128, pools 1-4, coordinates 1-4)

Every expected conclusion in WITNESSES was derived by hand from the original
semantics (derivations: docs/icaps2027/capacity_phase3/ANALYTICAL_WITNESSES.md)
before the study evaluated it.
"""

from dataclasses import asdict, replace
from fractions import Fraction as Q
from math import inf
from random import Random

from .capacity_bounds import CapacityProblem
from .capacity_phase2_cases import digest, share_backbone, tiny_base
from .normalform_model import BackboneModel, Operation, World

PROTOCOL = {
    "schema": "capacity-phase3-protocol-v1",
    "seed": 20270931,
    "development_seed": 20270917,
    "tiny_cases": 100,
    "development_cases": 48,
    "interaction_cases": 144,
    "broad_cases": 80,
    "symbolic_cases": 24,
    "scaling_cases": 18,
    "workers": 6,
    "solver_threads": 1,
    "reference_seconds": 30,
    "reference_states": 400000,
    "cp_seconds": 0.25,
    "expected_seconds": 20,
    "symbolic_timeout_ms": 30000,
    "material_reduction": "1/2",
    "material_rule": ("a positive old gap g_old = O - X6 is MATERIALLY reduced when the "
                      "Phase 3 bound X11 satisfies (g_old - g_new)/g_old >= 1/2 with exact "
                      "rational arithmetic; CLOSED when g_new == 0"),
    "isolation": "CPU only; no GPU, network, paid service or live tool execution.",
}

PHASE2_RUN = "outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r3"
GAPS_SUBSTANTIVE = ("flex-003", "flex-004", "flex-005", "flex-016", "flex-019", "flex-023", "flex-027",
                    "flex-028", "flex-034", "flex-040", "flex-043", "flex-052", "flex-064", "flex-070",
                    "flex-076", "flex-079", "flex-083", "flex-084", "flex-088", "flex-100", "flex-106",
                    "flex-112", "flex-113", "flex-119", "flex-124", "flex-127", "flex-131", "flex-136",
                    "flex-139")
GAPS_RESIDUAL = ("flex-001", "flex-013", "flex-015", "flex-036", "flex-048", "flex-049", "flex-051",
                 "flex-060", "flex-072", "flex-120")
GAPS_ROBUST = ("flex-019", "flex-043", "flex-070", "flex-099", "flex-131", "flex-139")


# ------------------------------------------------------------ constructors
def op(name, cost=1, parents=(), guard=(), speculative=True, costs=None):
    return Operation(name, costs if costs is not None else (cost,), parents=tuple(parents),
                     guard=tuple(guard), speculative=speculative)


def world(mass, required, durations, outcomes, releases=None):
    n = len(durations)
    return World(mass, frozenset(required), tuple(Q(d) for d in durations), tuple(outcomes),
                 tuple(releases) if releases is not None else (0,) * n)


def problem(name, ops, worlds, backbone, caps, demands, *, budget=None, penalty=1, dispatch="TIMED"):
    g = BackboneModel(name, tuple(ops), tuple(worlds), frozenset(backbone), budget, penalty=Q(penalty))
    return CapacityProblem(g, tuple(caps), tuple(tuple(d) for d in demands), dispatch)


# ------------------------------------------------- Population A witnesses
def three_op(name="W01-three-operation", penalty=1, cap=2, third=None, jcost=1):
    ops = [op("H"), op("J", jcost), op("K", parents=(1,))]
    ws = [world(1, {0, 1, 2}, (1, 2, 1), ("same", "x", "x")),
          world(2, {0, 1}, (2, 2, 1), ("same", "x", "x"))]
    dem = [(1,), (2,), (1,)]
    caps = (cap,)
    if third is not None:
        # third world: distinguished by outcome at H's completion; its long private job L
        # (zero charge, own pool) keeps its deadline slack, so it cannot force H early.
        ops.append(op("L", 0))
        ws = [world(w.mass, w.required, w.durations + (10,), ("ab", "x", "x", "x")) for w in ws]
        ws.append(world(third, {0, 3}, (1, 2, 1, 10), ("c", "x", "x", "x")))
        dem = [d + (0,) for d in dem] + [(0, 1)]
        caps = (cap, 1)
    return problem(name, ops, ws, {0}, caps, dem, penalty=penalty)


def release_order(name, *, budget=None, extra_b=False, actor=False, caps=(2,), dem=None):
    """H (release 1) after an exclusive common J at tight deadlines; K private to A."""
    c = (lambda a, b: (a, b)) if actor else (lambda a, b: (a,))
    ops = [Operation("H", c(0, 0)), Operation("J", c(0, 0)), Operation("K", c(1, 1) if not actor else (0, 1))]
    n = 3 + extra_b
    if extra_b:
        ops.append(Operation("L", c(1, 1) if not actor else (0, 1)))
    rel = (1,) + (0,) * (n - 1)
    dur_a = (1, 2, 1) + ((1,) if extra_b else ())
    dur_b = (2, 2, 1) + ((1,) if extra_b else ())
    ws = [world(1, {0, 1, 2}, dur_a, ("same",) + ("x",) * (n - 1), rel),
          world(2, {0, 1} | ({3} if extra_b else set()), dur_b, ("same",) + ("x",) * (n - 1), rel)]
    dem = dem or [(1,), (2,), (1,)] + ([(1,)] if extra_b else [])
    return problem(name, ops, ws, {0}, caps, dem, budget=budget)


def witnesses():
    """List of (id, problem, expected-checks, description)."""
    W = []

    def add(i, p, checks, text):
        W.append({"id": i, "problem": p, "checks": checks, "description": text})

    # 1 mandatory three-operation witness (task Section 49)
    add("W01-three-operation", three_op(), [
        ("optimum", "expected", Q(19, 3)), ("optimum", "robust", Q(4)), ("bound", "X6", "==", Q(6)),
        ("bound", "LC", "==", Q(6)), ("bound", "LD", "==", Q(19, 3)), ("bound", "LE", "==", Q(19, 3)),
        ("implication", (3, 4), "E", 1, 2, Q(1), False),
        ("implication", (Q(7, 2), 4), "E", 1, 2, Q(1, 2), False),
        ("no_implication", (4, 4), "E", 1, 2)],
        "T_A < 4 forces K into P_B through the delayed observation; X6 = 6 < 19/3.")
    # 2 resource delay without additional acquisition
    ops = [op("H", 0), op("J", 0)]
    ws = [world(1, {0, 1}, (1, 3), ("same", "x"), (1, 0)), world(1, {0, 1}, (2, 3), ("same", "x"), (1, 0))]
    add("W02-delay-no-acquisition", problem("W02", ops, ws, {0}, (1,), [(1,), (1,)], penalty=0), [
        ("optimum", "expected", Q(9, 2)), ("engine", (4, 5), "B", "orders", ">=", 1),
        ("engine", (4, 5), "B", "stronger_earliest", ">=", 1),
        ("engine", (4, 5), "E", "extra_acquisitions", "==", 0), ("bound", "X6", "==", "opt")],
        "Resource ordering delays the observation (J before H) but no world-specific work exists.")
    # 3 additional acquisition already forced by normalized information
    ops = [op("H", 0), op("K", 1)]
    ws = [world(1, {0, 1}, (2, 3), ("a", "x")), world(1, {0}, (2, 3), ("b", "x"))]
    add("W03-normalized-forcing", problem("W03", ops, ws, {0}, (1, 1), [(1, 0), (0, 1)]), [
        ("optimum", "expected", Q(7, 2)), ("bound", "X6", "==", Q(7, 2)), ("bound", "LE", "==", Q(7, 2)),
        ("engine_present", (3, 2), "A", 1, 1, True)],
        "Normalized separation already forces K into world B for T_A < 5; nothing new to find.")
    # 4 resource-induced extra acquisition (release-induced order)
    add("W04-resource-extra-acquisition", release_order("W04"), [
        ("optimum", "expected", Q(13, 3)), ("bound", "X6", "<", "opt"), ("bound", "LC", "<", "opt"),
        ("bound", "LD", "==", Q(13, 3)), ("implication", (3, 4), "D", 1, 2, Q(1), False)],
        "J must precede the released observation; separation moves from 2 to 3; T_A < 4 => K in P_B.")
    # 5 resource-induced global-budget infeasibility
    add("W05-global-budget", release_order("W05", budget=(1,), extra_b=True), [
        ("optimum", "expected", Q(5)), ("bound", "X6", "<", "opt"), ("bound", "LD", "==", Q(5)),
        ("engine", (3, 4), "D", "status", "==", "INFEASIBLE"), ("engine", (3, 4), "D", "rule", "==", "BUDGET"),
        ("engine", (3, 4), "C", "status", "==", "NO_CONTRADICTION")],
        "The forced purchase of K in world B exceeds B's unit budget together with L.")
    # 6 per-actor budget infeasibility (second coordinate)
    add("W06-actor-budget", release_order("W06", budget=(5, 1), extra_b=True, actor=True), [
        ("optimum", "expected", Q(4)), ("bound", "X6", "<", "opt"), ("bound", "LD", "==", Q(4)),
        ("engine", (3, 4), "D", "rule", "==", "BUDGET")],
        "Same structure; only the second (actor) coordinate is binding.")
    # 7 / 8 multiple and alternative distinguishing observations
    for k, (i, d2) in enumerate((("W07-multiple-observations", 3), ("W08-alternative-first-event", 2))):
        ops = [op("J", 0), op("H1", 0), op("H2", 0)]
        rel = (0, 1, 0)
        ws = [world(1, {0, 1, 2}, (2, 1, d2), ("x", "a", "a"), rel), world(1, {0, 1, 2}, (2, 1, d2), ("x", "b", "b"), rel)]
        p = problem(i, ops, ws, {1, 2}, (2, 1), [(2, 0), (1, 0), (0, 1)], penalty=0)
        sep = Q(3) if d2 == 3 else Q(2)
        add(i, p, [("engine", (3, 3), "A", "sep0", "==", Q(2)), ("engine", (3, 3), "C", "sep", "==", sep)],
            "Two distinguishing observations; the conditioned separation is the minimum over both channels."
            if k == 0 else "The undelayed alternative channel distinguishes at 2, so delaying H1 changes nothing.")
    # 9 timing-only, 10 outcome-only, 11 survival
    ops = [op("H", 0), op("K", 1)]
    ws = [world(1, {0, 1}, (1, 2), ("same", "x")), world(1, {0}, (3, 2), ("same", "x"))]
    add("W09-timing-only", problem("W09", ops, ws, {0}, (1, 1), [(1, 0), (0, 1)]), [
        ("engine", (inf, inf), "A", "sep0", "==", Q(1))], "Durations 1 vs 3, identical outcomes: separation at 1.")
    ws = [world(1, {0, 1}, (2, 2), ("a", "x")), world(1, {0}, (2, 2), ("b", "x"))]
    add("W10-outcome-only", problem("W10", ops, ws, {0}, (1, 1), [(1, 0), (0, 1)]), [
        ("engine", (inf, inf), "A", "sep0", "==", Q(2))], "Equal durations, different outcomes: separation at 2.")
    ops = [op("H", 0), op("L", 1)]
    ws = [world(1, {0}, (1, 2), ("same", "x")), world(1, {0, 1}, (3, 2), ("same", "x"))]
    add("W11-survival", problem("W11", ops, ws, {0}, (1, 1), [(1, 0), (0, 1)]), [
        ("optimum", "expected", Q(5, 2)), ("engine_present", (1, 3), "E", 0, 1, False)],
        "World B learns at time 1 that its observation survives; L launched at 1 is not common.")
    # 12 simultaneous observation and dispatch (equality is post-observation)
    ops = [op("H", 0), op("K", 1)]
    ws = [world(1, {0, 1}, (2, 1), ("a", "x")), world(1, {0}, (2, 1), ("b", "x"))]
    add("W12-simultaneous", problem("W12", ops, ws, {0}, (1, 1), [(1, 0), (0, 1)]), [
        ("engine_present", (3, 2), "E", 1, 1, False), ("engine_present", (Q(5, 2), 2), "E", 1, 1, True)],
        "A launch exactly at the distinction date is not forced; strictly earlier is.")
    # 13 permanent indistinguishability
    ops = [op("H", 0), op("K", 1)]
    ws = [world(1, {0, 1}, (1, 1), ("same", "x")), world(1, {0}, (1, 1), ("same", "x"))]
    add("W13-permanent", problem("W13", ops, ws, {0}, (1, 1), [(1, 0), (0, 1)]), [
        ("optimum", "expected", Q(2)), ("bound", "LA", "==", Q(2)), ("engine_present", (10, 10), "A", 1, 1, True)],
        "Worlds are never distinguished, so every action of A is executed in B.")
    # 14 shared-resource blocking by a mandatory chain; 15 dedicated control
    for i, dedicated in (("W14-shared-blocking", False), ("W15-dedicated-control", True)):
        ops = [op("H", 0), op("J", 0), op("J2", 0, parents=(1,)), op("K", 1)]
        ws = [world(1, {0, 1, 2, 3}, (1, 2, 2, 2), ("a", "x", "x", "x")),
              world(2, {0, 1, 2}, (1, 2, 2, 2), ("b", "x", "x", "x"))]
        dem = [(0, 0, 0, 1), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0)] if dedicated else \
            [(1, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]
        caps = (1, 1, 1, 1) if dedicated else (1, 1, 1)
        p = problem(i, ops, ws, {0}, caps, dem)
        checks = ([("optimum", "expected", Q(14, 3)), ("bound", "X6", "<", "opt"), ("bound", "LD", "==", Q(14, 3))]
                  if not dedicated else
                  [("optimum", "expected", Q(13, 3)), ("bound", "X6", "==", "opt"),
                   ("engine", (4, 4), "E", "extra_acquisitions", "==", 0)])
        add(i, p, checks, "The common chain J->J2 must start at 0 and blocks the observation (T_A < 5 => K in P_B)."
            if not dedicated else "Same model with a dedicated observation pool: no delay, no gap.")
    # 16 non-unit demands, 17 multiple simultaneous resources
    add("W16-non-unit-demands", release_order("W16", caps=(3,), dem=[(2,), (2,), (1,)]), [
        ("optimum", "expected", Q(13, 3)), ("bound", "X6", "<", "opt"), ("bound", "LD", "==", Q(13, 3))],
        "Incompatibility exists only through demands 2+2 > 3; K is compatible with everything.")
    add("W17-two-resources", release_order("W17", caps=(1, 1), dem=[(1, 1), (1, 0), (0, 0)]), [
        ("optimum", "expected", Q(13, 3)), ("bound", "LD", "==", Q(13, 3))],
        "H needs both pools; J and H conflict on pool 0 only.")
    # 18 shared predecessor chain needing two ordering rounds (D vs E)
    ops = [op("H"), op("J1"), op("J2", parents=(1,)), op("K", parents=(2,))]
    ws = [world(1, {0, 1, 2, 3}, (1, 1, 1, 1), ("same", "x", "x", "x")),
          world(2, {0, 1, 2}, (2, 1, 1, 1), ("same", "x", "x", "x"))]
    add("W18-feedback-chain", problem("W18", ops, ws, {0}, (2,), [(1,), (2,), (2,), (1,)]), [
        ("optimum", "expected", Q(22, 3)), ("bound", "LD", "<", "opt"), ("bound", "LE", "==", Q(22, 3))],
        "J1 < H gives E(H) >= 1, then J2 < H needs a second ordering round: only level E closes it.")
    # 19 cost trade-off (lambda = 1/4) and 20 zero acquisition weight
    add("W19-cost-tradeoff", three_op("W19", penalty=Q(1, 4)), [
        ("optimum", "expected", Q(53, 12)), ("bound", "X6", "==", Q(51, 12)), ("bound", "LD", "==", Q(53, 12))],
        "Below lambda = 1/2 the early speculative policy is optimal; the forced charge still binds.")
    add("W20-zero-weight", three_op("W20", penalty=0), [
        ("optimum", "expected", Q(11, 3)), ("bound", "X6", "==", Q(11, 3)), ("bound", "LE", "==", Q(11, 3))],
        "Without an acquisition weight the forced purchase is free: no gap.")
    # 21 / 22 zero-charge dispatch-enabling operation; strict local-event counterexample
    ops = (Operation("probe", (1,)), Operation("A", (1,), guard=((0, "A"),), speculative=False),
           Operation("B", (1,)), Operation("tick", (0,)))
    ws = (World(1, frozenset({0, 1}), (1, 10, 10, 1), ("A", "x", "x", "x"), (0, 0, 0, 0)),
          World(1, frozenset({0, 2}), (2, 10, 10, 1), ("B", "x", "x", "x"), (0, 0, 0, 0)))
    for i, disp in (("W21-tick-timed", "TIMED"), ("W22-strict-local-event", "LOCAL_COMPLETION_EVENT")):
        p = CapacityProblem(BackboneModel(i, ops, ws, frozenset({0}), (2,)), (3,), ((1,),) * 4, disp)
        add(i, p, [("optimum", "robust", Q(11))] + ([("reference_required_only", "robust", Q(12))]
                                                    if disp != "TIMED" else []),
            "TIMED decides at the survival epoch 1 anyway." if disp == "TIMED" else
            "Planner counterexample: the zero-charge tick creates a local completion event at 1 (11, not 12).")
    # 23 scenario-group improvement (ambiguous ordering + slack third world)
    amb_ops = [op("H", 0), op("J", 0), op("K", 1)]
    amb_ws = [world(1, {0, 1, 2}, (1, 2, 2), ("ab", "x", "x")), world(2, {0, 1}, (2, 2, 2), ("ab", "x", "x"))]
    ops3 = amb_ops + [op("L", 0)]
    ws3 = [world(w.mass, w.required, w.durations + (10,), w.outcomes + ("x",)) for w in amb_ws] + \
        [world(1, {0, 3}, (1, 2, 2, 10), ("c", "x", "x", "x"))]
    p = problem("W23", ops3, ws3, {0}, (2, 1), [(1, 0), (2, 0), (1, 0), (0, 1)])
    add("W23-group-improvement", p, [("optimum", "expected", Q(6)), ("bound", "X10", "==", Q(6)),
                                     ("bound", "LE", "<", "opt")],
        "Both orders of J relative to K force K into B, but by different reasons: no single deduction; "
        "the exact restricted-support group {A,B} sees the charge coupling (deadline-only B4 cannot).")
    p2 = problem("W23b-ambiguous-two-world", amb_ops, amb_ws, {0}, (2,), [(1,), (2,), (1,)])
    add("W23b-ambiguous-order-control", p2, [("optimum", "expected", Q(14, 3)), ("bound", "LE", "<", "opt")],
        "Negative control: resource ordering is ambiguous, the engine must not claim the purchase.")
    # 24 pairwise (deadline-only) insufficiency
    add("W24-pair-insufficient", three_op("W24", third=1, jcost=0), [
        ("optimum", "expected", Q(27, 4)), ("bound", "X6", "==", Q(13, 2)), ("bound", "B4", "<", "opt"),
        ("bound", "LD", "==", Q(27, 4))],
        "Deadline-only pair coupling cannot see the charge coupling of the three-operation witness.")
    # 25 nonpreemptive packing obstruction (robust)
    ops = [op("H", 0), op("X", 0), op("Y", 0), op("Z", 0)]
    ws = [world(1, {0, 1, 2, 3}, (1, 2, 3, 1), ("a", "x", "x", "x")),
          world(1, {0, 1, 2, 3}, (1, 2, 3, 1), ("b", "x", "x", "x"))]
    add("W25-packing", problem("W25", ops, ws, {0}, (2, 1), [(0, 1), (1, 0), (1, 0), (2, 0)], penalty=0), [
        ("optimum", "robust", Q(4)), ("engine", (4, 4), "E", "extra_acquisitions", "==", 0)],
        "Energy 7 on capacity 2 suggests 3.5; nonpreemptive packing needs 4; acquisition mechanism inactive.")
    # 26 circular inference control
    ops = [op("H", 0), op("K", 1)]
    ws = [world(1, {0, 1}, (1, 2), ("a", "x")), world(1, {0}, (1, 2), ("b", "x"))]
    add("W26-circular-control", problem("W26", ops, ws, {0}, (1,), [(1,), (1,)]), [
        ("optimum", "expected", Q(5, 2)), ("engine_present", (3, 1), "E", 1, 1, False)],
        "Buying K in B would delay H in B and 'justify' itself; no valid deduction may claim it.")
    # 27 ample capacity control
    add("W27-ample-capacity", three_op("W27", cap=3), [
        ("optimum", "expected", Q(14, 3)), ("bound", "X6", "==", "opt"), ("bound", "LE", "==", "opt")],
        "With capacity 3, H runs beside J: the obstruction disappears.")
    # 28 objective-specific reference (planner lex / affine counterexample)
    ops = (Operation("H", (0,)), Operation("H2", (0,), parents=(0,)), Operation("A", (1,)), Operation("B", (1,)),
           Operation("C", (0,)))
    ws = tuple(World(1, frozenset({0, 1, 2 + w}), (1, 2, 2, 2, 10), (("AB" if w < 2 else "C"), str(w), "x", "x", "x"),
                     (0, 0, 1, 1, 0)) for w in range(3))
    p = CapacityProblem(BackboneModel("W28", ops, ws, frozenset({0, 1}), None, penalty=1), (5,), ((1,),) * 5)
    add("W28-objective-reference", p, [("frontier_affine", "<=", Q(32, 3)), ("frontier_lex", "<=", (Q(10), Q(2, 3))),
                                       ("flexible_affine_unsupported",)],
        "Weighted-affine and lexicographic optima do not decompose over subtrees; read them off the frontier.")
    return W


# ------------------------------------------------ fresh generator (D/E/F)
FAMILIES3 = ("blocked_observation", "multi_distinguishing", "competing_chains", "shared_vs_dedicated",
             "high_demand_mandatory", "tight_private", "overlapping_private", "forced_purchase",
             "cost_magnitude", "binding_budget", "actor_budget", "progressive_stages", "timing_dependent",
             "common_commitment", "sufficiency_change", "optional_dispatch")


def p3_model(kind, i, seed, *, worlds=None, prefix="p3"):
    """Small original physical model emphasising information-capacity-charge interaction.

    Fractional-factorial controls (by i): worlds 2/3/4, observation release,
    dispatch, penalty level, resource count.  Exact references stay tractable
    (<= 4 worlds, <= 8 identities).
    """
    rng = Random(f"{seed}-{kind}-{i}")
    m = worlds or (2, 3, 4, 2, 3)[i % 5]
    ops, backbone = [], set()
    two_obs = kind in ("multi_distinguishing", "progressive_stages", "competing_chains") or i % 7 == 3
    actor = kind == "actor_budget"
    cvec = (lambda a: (a, rng.randrange(0, 2))) if actor else (lambda a: (a,))
    ops.append(Operation("obs-0", cvec(0)))
    backbone.add(0)
    if two_obs:
        par = (0,) if kind == "progressive_stages" else ()
        ops.append(Operation("obs-1", cvec(0), parents=par))
        backbone.add(1)
    nb = len(ops)
    # common work, possibly a chain, on the observation pool
    ops.append(Operation("common", cvec(0)))
    common = [len(ops) - 1]
    if kind in ("competing_chains", "blocked_observation", "common_commitment") or i % 3 == 0:
        ops.append(Operation("common-2", cvec(0), parents=(common[0],)))
        common.append(len(ops) - 1)
    # private obligations (overlapping subsets of worlds)
    mag = (1, 2, 5)[i % 3] if kind == "cost_magnitude" else 1
    private = []
    for k in range(2 if kind in ("overlapping_private", "tight_private") else 1 + (i % 2)):
        parent = (common[-1],) if kind in ("forced_purchase", "competing_chains") or rng.random() < 0.4 else ()
        ops.append(Operation(f"priv-{k}", cvec(mag * rng.randrange(1, 3)), parents=parent))
        private.append(len(ops) - 1)
    if kind == "optional_dispatch":
        ops.append(Operation("tick", cvec(0)))
    n = len(ops)
    labels = [chr(65 + w) for w in range(m)]
    timing = kind in ("timing_dependent", "sufficiency_change")
    rdur = {j: Q(rng.randrange(1, 4)) for j in range(nb, n)}
    rows = []
    for w in range(m):
        durs, outs = [], []
        for j in range(nb):
            durs.append(Q(1 + w) if timing and j == 0 else Q(rng.randrange(1, 3)) if j else Q(1 + (w % 2)))
            outs.append("same" if timing and j == 0 else labels[w] if j == 0 else labels[w % 2])
        durs += [rdur[j] for j in range(nb, n)]
        outs += ["x"] * (n - nb)
        req = set(backbone) | set(common)
        for k, j in enumerate(private):
            if (w + k) % 2 == 0 or (kind == "overlapping_private" and (w + k) % 3 == 0):
                req.add(j)
                req |= set(ops[j].parents)
        rel = [0] * n
        if kind in ("blocked_observation", "high_demand_mandatory") or i % 4 == 1:
            rel[0] = 1
        rows.append(World(1 + (w % 2 == 0) * (i % 3), frozenset(req), tuple(durs), tuple(outs), tuple(rel)))
    if all(r.required == rows[0].required for r in rows):  # ensure at least one world-specific obligation
        r0 = rows[0]
        rows[0] = replace(r0, required=frozenset(r0.required | {private[0]} | set(ops[private[0]].parents)))
        rows[-1] = replace(rows[-1], required=frozenset(rows[-1].required - {private[0]}))
    budget = None
    if kind in ("binding_budget", "actor_budget") or i % 6 == 5:
        top = [max(sum(ops[j].costs[k] for j in r.required) for r in rows) for k in range(len(ops[0].costs))]
        budget = tuple(t + rng.randrange(0, 2) for t in top)
    penalty = (Q(0), Q(1, 2), Q(1), Q(2))[i % 4] if kind != "cost_magnitude" else Q(1)
    g = BackboneModel(f"{prefix}-{kind}-{i:03}", tuple(ops), tuple(rows), frozenset(backbone), budget, penalty=penalty)
    dedicated = kind == "shared_vs_dedicated" and i % 2 == 1
    two_res = i % 5 == 4 or kind == "high_demand_mandatory"
    cap = 2 if not two_res else 3
    dem = []
    for j in range(n):
        if j in backbone:
            d = (0, 1) if dedicated else (1, 0)
        elif j in common:
            d = (cap if kind in ("high_demand_mandatory", "blocked_observation") or j == common[0] else 1, 0)
        else:
            d = (1, 0)
        dem.append(d if (two_res or dedicated) else (d[0],))
    caps = (cap, 1) if (two_res or dedicated) else (cap,)
    dispatch = "LOCAL_COMPLETION_EVENT" if (kind == "optional_dispatch" or i % 4 == 3) else "TIMED"
    return CapacityProblem(g, caps, tuple(dem), dispatch)


def tiny_cases(seed, count):
    rows = []
    for i in range(count):
        if i % 2:
            p = p3_model(FAMILIES3[(i // 2) % len(FAMILIES3)], i, seed + 1, prefix="tiny")
            origin = "structured"
        else:
            k = i
            p = tiny_base(k, seed + 2, shared=True)
            while p.model.public_releases:
                k += 1
                p = tiny_base(k, seed + 2, shared=True)
            p = replace(p, dispatch="LOCAL_COMPLETION_EVENT" if i % 8 == 6 else "TIMED")
            origin = "sampled"
        p = replace(p, model=replace(p.model, identity=f"tiny-{i:03}"))
        rows.append({"id": f"tiny-{i:03}", "origin": origin, "problem": asdict(p)})
    return rows


def development_cases(seed, count):
    rows = []
    for i in range(count):
        p = p3_model(FAMILIES3[i % len(FAMILIES3)], i, seed, prefix="dev3")
        rows.append({"id": f"dev3-{i:03}", "origin": "structured", "family": FAMILIES3[i % len(FAMILIES3)],
                     "problem": asdict(p)})
    return rows


def interaction_cases(seed, count):
    """Balanced: every family x 9 fractional-factorial settings (i mod 5/4/3 vary)."""
    rows = []
    per = count // len(FAMILIES3)
    for f in FAMILIES3:
        for k in range(per):
            i = 100 + 7 * k + FAMILIES3.index(f)
            p = p3_model(f, i, seed + 3, prefix="int")
            rows.append({"id": f"int-{f}-{k:02}", "origin": "structured", "family": f, "problem": asdict(p)})
    return rows[:count]


def broad_cases(seed, count):
    from .capacity_cases import FAMILIES, sized

    rows = []
    i = 0
    while len(rows) < count:
        f = FAMILIES[i % len(FAMILIES)]
        m, n = (2, 3, 4, 3)[i % 4], (4, 5, 6, 7)[(i // 4) % 4]
        p = sized(f, 1 + i % 4, m, n, seed + 4 + i)
        if i % 3 == 0:
            p = share_backbone(p, 2 + i % 2, 1)
        if p.dispatch == "INFORMATION_EVENT":
            p = replace(p, dispatch="TIMED")
        p = replace(p, model=replace(p.model, identity=f"broad-{f}-{i:03}"))
        rows.append({"id": f"broad-{f}-{i:03}", "origin": "sampled", "family": f, "problem": asdict(p)})
        i += 1
    return rows


def symbolic_cases(seed, count):
    rows = []
    for w in witnesses():
        p = w["problem"]
        if p.dispatch == "TIMED" and len(p.model.worlds) <= 3 and len(p.model.operations) <= 5:
            rows.append({"id": f"sym3-{w['id']}", "origin": "witness", "problem": asdict(p)})
    i = 0
    while len(rows) < count:
        p = p3_model(FAMILIES3[i % len(FAMILIES3)], i, seed + 5, worlds=2 + i % 2, prefix="sym3")
        if p.dispatch == "TIMED" and len(p.model.operations) <= 6:
            rows.append({"id": f"sym3-{i:03}", "origin": "structured", "problem": asdict(p)})
        i += 1
    return rows[:count]


def scaling_layout(m, n, pools, coords, topology, seed):
    rng = Random(f"{seed}-{m}-{n}-{pools}-{coords}-{topology}")
    ops, backbone = [], []
    if topology == "balanced":
        bits = max(1, (m - 1).bit_length())
        for b in range(bits):
            ops.append(Operation(f"obs-{b}", (0,) * coords))
            backbone.append(b)
        out = lambda w, j: str((w >> j) & 1)  # noqa: E731
    elif topology == "deep":
        for b in range(min(m - 1, 12)):
            ops.append(Operation(f"obs-{b}", (0,) * coords, parents=(b - 1,) if b else ()))
            backbone.append(b)
        out = lambda w, j: "hit" if w == j else ("miss" if w > j else "x")  # noqa: E731
    elif topology == "wide":
        ops.append(Operation("obs-0", (0,) * coords))
        backbone.append(0)
        out = lambda w, j: f"o{w}"  # noqa: E731
    else:  # permanently indistinguishable blocks of 4
        ops.append(Operation("obs-0", (0,) * coords))
        backbone.append(0)
        out = lambda w, j: f"b{w // 4}"  # noqa: E731
    nb = len(ops)
    for k in range(n - nb):
        par = (nb + rng.randrange(k),) if k and rng.random() < 0.3 else ()
        ops.append(Operation(f"r{k}", tuple(rng.randrange(0, 3) for _ in range(coords)), parents=par))
    rows = []
    for w in range(m):
        req = set(backbone)
        for j in range(nb, n):
            if rng.random() < 0.35:
                req.add(j)
                stack = [j]
                while stack:
                    x = stack.pop()
                    for p in ops[x].parents:
                        if p not in req:
                            req.add(p)
                            stack.append(p)
        durs = [Q(1 + (w + j) % 3) if j in backbone else Q(1 + (j * 7) % 4) for j in range(n)]
        outs = [out(w, j) if j in backbone else "x" for j in range(n)]
        rows.append(World(1 + w % 3, frozenset(req), tuple(durs), tuple(outs), (0,) * n))
    g = BackboneModel(f"scale3-{topology}-{m}-{n}-{pools}-{coords}", tuple(ops), tuple(rows), frozenset(backbone),
                      None, penalty=Q(1))
    caps = tuple(2 + r for r in range(pools))
    dem = tuple(tuple(int(r == (j % pools)) for r in range(pools)) for j in range(n))
    return CapacityProblem(g, caps, dem, "TIMED")


def scaling_cases(seed, count):
    grid = [(4, 8, 1, 1, "balanced"), (4, 16, 2, 1, "deep"), (8, 16, 1, 2, "wide"), (8, 32, 2, 2, "balanced"),
            (8, 32, 4, 1, "blocks"), (16, 32, 1, 1, "balanced"), (16, 64, 2, 4, "deep"), (16, 64, 4, 2, "wide"),
            (32, 64, 2, 1, "balanced"), (32, 64, 1, 2, "blocks"), (32, 128, 4, 4, "balanced"), (64, 64, 2, 1, "wide"),
            (64, 128, 1, 1, "balanced"), (64, 128, 4, 2, "blocks"), (4, 128, 2, 1, "deep"), (16, 128, 1, 4, "balanced"),
            (64, 32, 2, 2, "deep"), (32, 32, 4, 1, "wide")]
    return [{"id": f"scale3-{t}-{m}-{n}-{r}-{c}", "worlds": m, "identities": n, "pools": r, "coords": c,
             "topology": t, "problem": asdict(scaling_layout(m, n, r, c, t, seed))}
            for m, n, r, c, t in grid[:count]]


def witness_rows():
    return [{"id": w["id"], "origin": "witness", "problem": asdict(w["problem"]),
             "checks": w["checks"], "description": w["description"]} for w in witnesses()]


def populations(protocol=PROTOCOL):
    s, d = protocol["seed"], protocol["development_seed"]
    return {
        "witness": witness_rows(),
        "tiny": tiny_cases(s, protocol["tiny_cases"]),
        "development": development_cases(d, protocol["development_cases"]),
        "interaction": interaction_cases(s, protocol["interaction_cases"]),
        "broad": broad_cases(s, protocol["broad_cases"]),
        "symbolic": symbolic_cases(s, protocol["symbolic_cases"]),
        "scaling": scaling_cases(s, protocol["scaling_cases"]),
    }


def freeze(pops):
    return {name: {"count": len(rows), "sha256": digest(rows), "ids": [r["id"] for r in rows]}
            for name, rows in pops.items()}
