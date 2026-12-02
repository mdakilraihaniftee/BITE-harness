"""Certificate and interval checks independent of closure construction."""

from fractions import Fraction as Q

from .gated_tail_bruteforce import expected


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_closure(graph, record, traces, penalty=None):
    value = graph.charge_weight if penalty is None else penalty
    nodes, scale, edges, flow = record.nodes, record.scale, record.edges, record.flow
    side = set(record.source_side)
    require(0 in side and 1 not in side and len(edges) == len(flow) and scale > 0,"Malformed cut/flow")
    excess = [0] * nodes
    residual = [[] for _ in range(nodes)]
    capacity = 0
    finite = int(record.R * scale)
    for (u,v,c),f in zip(edges,flow):
        require(0 <= u < nodes and 0 <= v < nodes and 0 <= f <= c, "Invalid flow edge or capacity")
        excess[u] -= f
        excess[v] += f
        if f < c:
            residual[u].append(v)
        if f:
            residual[v].append(u)
        if u in side and v not in side:
            require(c <= finite,"Cut violates implication")
            capacity += c
    require(excess[0] == -capacity and excess[1] == capacity and not any(excess[2:]), "Flow conservation or cut duality failed")
    reachable, waiting = {0}, [0]
    while waiting:
        for v in residual[waiting.pop()]:
            if v not in reachable:
                waiting.append(v)
                reachable.add(v)
    require(reachable == side, "Cut is not the minimal source side")
    require(Q(capacity,scale) == record.cut and record.cut + record.phi == record.R, "Invalid cut decomposition")
    require(record.v0 == record.w0 and record.v0-record.v1 == record.phi and record.w0-record.w1 == record.R
            and record.v1-record.w1 == record.cut, "Incorrect quadrant identities")
    require(len(traces) == len(graph.worlds), "Missing world traces")
    required_charge, extra, time = Q(),Q(),Q()
    for world,p,trace in zip(graph.worlds, graph.probabilities(), traces):
        require(world.required <= set(trace.paid) and set(trace.paid) == set(dict(trace.starts)), "Missing required or paid work")
        actual = {i for i,t in trace.starts if graph.operations[i].gated and t < graph.tau}
        require(actual == set(record.operations), "Selected permissions differ from actual early dispatch")
        union = actual | world.required
        require(set(trace.paid) == union and trace.expenditure == graph.charge(union), "Irreversible identities charged incorrectly")
        required_charge += p*graph.charge(world.required)[0]
        extra += p*(trace.expenditure[0]-graph.charge(world.required)[0])
        time += p*trace.time
    require(time + value*(required_charge+extra) == record.v1 and required_charge == record.required_charge
            and extra == record.expected_waste, "Independent world replay disagrees with objective")
    # Verify the declared level membership and value directly from timing traces
    # using the cumulative delay avoided within each world.
    selected = {i for i in record.operations}
    all_early = {i for i,op in enumerate(graph.operations) if op.early}
    _, gated = expected(graph,(),record.variant)
    _, perfect = expected(graph,all_early,record.variant,known=True)
    require(sum(p*t.time for p,t in zip(graph.probabilities(),gated)) + value*required_charge == record.v0,
            "Independent no-early replay differs")
    require(sum(p*t.time for p,t in zip(graph.probabilities(),perfect)) + value*required_charge == record.w1,
            "Independent perfect-information replay differs")
    require(sum(p*(before.time-after.time) for p,before,after in zip(graph.probabilities(),gated,traces))
            == record.frontier_benefit, "Incorrect selected benefit")
    require(sum(p*(a.time-b.time) for a,b,p in zip(gated,perfect,graph.probabilities())) == record.R,
            "Incorrect total selectable benefit")
    require(selected <= all_early, "Unpermitted speculative selection")


def gain(left, right):
    """Nonnegative left-minus-right interval for a nested pair of classes."""
    l0,u0 = left
    l1,u1 = right
    if not (l0<=u0 and l1<=u1 and l1<=u0):
        raise ValueError("Crossed matched reference intervals")
    return max(Q(),l0-u1),u0-l1


def check_profile(rows):
    for a,b in zip(rows,rows[1:]):
        require(a["phi"] >= b["phi"] and a["cut"] <= b["cut"], "Nonmonotone parametric objective")
        require(set(b["operations"]) <= set(a["operations"]), "Non-nested canonical sets")
    slopes = [(b["phi"]-a["phi"])/(b["penalty"]-a["penalty"]) for a,b in zip(rows,rows[1:])]
    require(slopes == sorted(slopes), "Nonconvex speculation frontier")
