"""Exact gated-tail selection via project-selection closure and integral flow."""

from collections import defaultdict, deque
from dataclasses import dataclass
from fractions import Fraction as Q
from math import lcm
from time import perf_counter

from .gated_tail_model import TailGraph


@dataclass(frozen=True)
class Thresholds:
    world: int
    base: Q
    gated: Q
    groups: tuple[tuple[int, ...], ...]
    benefits: tuple[Q, ...]


def check(graph, variant, *, loose=True):
    if variant not in {"private", "adopted"}:
        raise ValueError(f"Unknown dependency variant {variant}")
    errors = graph.errors(loose=loose)
    if errors:
        raise ValueError(", ".join(errors))


def model_parents(graph, variant):
    ops = graph.operations
    return tuple(tuple(sorted(set(o.parents) | {0})) if variant == "adopted" and any(ops[p].gated for p in o.parents)
                 else o.parents for o in ops)


def earliest(graph, required, released, parents):
    finish = {}
    for i in sorted(required):
        node = graph.operations[i]
        release = graph.tau if node.gated and i not in released else 0
        finish[i] = max(release, max((finish[p] for p in parents[i]), default=0)) + node.duration
    return max(finish.values(), default=0)


def thresholds(graph, variant):
    """Levels after retaining permanently gated releases and adoption edges."""
    parents = model_parents(graph, variant)
    ops = graph.operations
    authorized = {i for i,o in enumerate(ops) if o.early}
    result = []
    for w, (world,p) in enumerate(zip(graph.worlds, graph.probabilities())):
        required = world.required
        base = earliest(graph, required, authorized, parents)
        gated = earliest(graph, required, (), parents)
        tails = {i: ops[i].duration for i in required}
        for i in sorted(required, reverse=True):
            for pre in parents[i]:
                tails[pre] = max(tails[pre], ops[pre].duration + tails[i])
        groups = defaultdict(list)
        for i in sorted(required & authorized):
            height = graph.tau + tails[i]
            if height > base:
                groups[height].append(i)
        heights = sorted(groups, reverse=True)
        benefits = tuple(p * (a - b) for a,b in zip(heights, (*heights[1:], base)))
        if sum(benefits) != p * (gated - base):
            raise AssertionError("Thresholds do not span the removable delay")
        result.append(Thresholds(w, Q(base), Q(gated), tuple(tuple(groups[h]) for h in heights), benefits))
    return tuple(result)


def waste_weights(graph):
    probability = [Q() for _ in graph.operations]
    for world, weight in zip(graph.worlds, graph.probabilities()):
        for i in world.required:
            probability[i] += weight
    return tuple(o.charge * (1 - p) for o,p in zip(graph.operations, probability))


def make_network(graph, levels, penalty, compact):
    positive = sum((sum(world.benefits) for world in levels), Q())
    weights = waste_weights(graph)
    candidates = sorted({i for w in levels for g in w.groups for i in g})
    source, sink = 0, 1
    nodes = {i: j for j,i in enumerate(candidates, 2)}
    level_nodes = {}
    finite = [(node, sink, penalty * weights[i]) for i,node in nodes.items() if penalty * weights[i]]
    implications = []
    for info in levels:
        required = []
        last = None
        for k,(group, benefit) in enumerate(zip(info.groups, info.benefits)):
            node = 2 + len(nodes) + len(level_nodes)
            level_nodes[info.world,k] = node
            finite.append((source,node,benefit))
            required.extend(group)
            implications.extend((node,nodes[i]) for i in (group if compact else required))
            if compact and last is not None:
                implications.append((node,last))
            last = node
    scale = lcm(*(Q(c).denominator for _,_,c in finite))
    high = int(positive * scale) + 1
    edges = [*( (u,v,int(c*scale)) for u,v,c in finite),
             *((u,v,high) for u,v in implications)]
    return nodes, level_nodes, edges, scale, positive


def flow_min_cut(count, edges, source=0, sink=1):
    """Iterative Dinic with arbitrary-size integer capacities and flow witness."""
    adjacency = [[] for _ in range(count)]
    to, residual = [], []
    for u,v,c in edges:
        index = len(to)
        adjacency[u].append(index)
        adjacency[v].append(index+1)
        to.extend((v,u))
        residual.extend((c,0))
    value = 0
    while True:
        level = [-1] * count
        level[source] = 0
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for e in adjacency[u]:
                v = to[e]
                if residual[e] and level[v] < 0:
                    level[v] = level[u] + 1
                    queue.append(v)
        if level[sink] < 0:
            return value, frozenset(j for j,k in enumerate(level) if k >= 0), tuple(residual[1::2])
        cursor = [0] * count
        vertices = [source]
        path = []
        while vertices:
            u = vertices[-1]
            if u == sink:
                delta = min(residual[e] for e in path)
                value += delta
                for e in path:
                    residual[e] -= delta
                    residual[e^1] += delta
                first_full = next(i for i,e in enumerate(path) if residual[e] == 0)
                del vertices[first_full+1:]
                del path[first_full:]
                continue
            while cursor[u] < len(adjacency[u]):
                e = adjacency[u][cursor[u]]
                if residual[e] and level[to[e]] == level[u] + 1:
                    path.append(e)
                    vertices.append(to[e])
                    break
                cursor[u] += 1
            else:
                vertices.pop()
                if path:
                    path.pop()
                    cursor[vertices[-1]] += 1


@dataclass(frozen=True)
class ClosureSolution:
    graph: str
    variant: str
    network: str
    operations: tuple[int, ...]
    levels: tuple[tuple[int, int], ...]
    scale: int
    nodes: int
    edges: tuple[tuple[int, int, int], ...]
    flow: tuple[int, ...]
    source_side: frozenset[int]
    required_charge: Q
    expected_waste: Q
    R: Q
    phi: Q
    cut: Q
    v0: Q
    v1: Q
    w0: Q
    w1: Q
    frontier_benefit: Q
    tail_seconds: float
    network_seconds: float
    flow_seconds: float
    status: str = "EXACT"


def solve(graph: TailGraph, variant="private", *, compact=True, penalty=None, precomputed=None):
    check(graph, variant)
    penalty = Q(graph.charge_weight if penalty is None else penalty)
    if penalty < 0:
        raise ValueError("Charge weight must be nonnegative")
    began = perf_counter()
    levels = thresholds(graph,variant) if precomputed is None else precomputed
    built_tails = perf_counter()
    ops, benefits, edges, scale, total = make_network(graph, levels, penalty, compact)
    count = 2 + len(ops) + len(benefits)
    built_network = perf_counter()
    flow, side, edge_flow = flow_min_cut(count,edges)
    finished = perf_counter()
    selected = tuple(i for i,j in ops.items() if j in side)
    selected_levels = tuple(level for level,node in benefits.items() if node in side)
    weights = waste_weights(graph)
    expected_waste = sum((weights[i] for i in selected), Q())
    required = sum(p * graph.charge(w.required)[0] for p,w in zip(graph.probabilities(),graph.worlds))
    min_cut = Q(flow,scale)
    v0 = penalty * required + sum(p * info.gated for p,info in zip(graph.probabilities(),levels))
    phi = total - min_cut
    return ClosureSolution(graph.name,variant,"compact" if compact else "dense",selected,selected_levels,scale,count,
                           tuple(edges),edge_flow,side,required,expected_waste,total,phi,min_cut,v0,v0-phi,v0,v0-total,
                           phi + penalty * expected_waste,built_tails-began,built_network-built_tails,finished-built_network)
