"""One-observation ranking for independent speculative prefixes."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Prospect:
    key: int
    pool: int
    duration: float
    cost: int
    lead: float
    needed: frozenset[int]


def rank_prefixes(
    candidates: Sequence[Prospect],
    support: tuple[int, ...],
    weights: Sequence[int],
    call_penalty: float,
    *,
    next_probe: tuple[float, Mapping[int, str]] | None = None,
    slots: Mapping[int, int],
) -> tuple[int, ...]:
    """Rank by reusable lead and call cost, optionally waiting one observation.

    Compare the best immediate prefix in each contended pool with the
    expected best prefix after the next observable probe. This is a local
    score, with no claim of exact policy improvement.
    """
    def mean(candidate: Prospect, worlds: tuple[int, ...], wait: float) -> float:
        gain = min(candidate.duration, max(0.0, candidate.lead - wait))
        loss = call_penalty * candidate.cost
        total = sum(weights[w] for w in worlds)
        return sum(weights[w] * (gain if w in candidate.needed else -loss) for w in worlds) / total

    partition: dict[str, list[int]] = {}
    if next_probe is not None:
        for world in support:
            partition.setdefault(next_probe[1][world], []).append(world)

    excluded: set[int] = set()
    for pool, free in slots.items():
        group = [item for item in candidates if item.pool == pool]
        if next_probe is None or free != 1 or len(group) < 2 or len(partition) < 2:
            continue
        immediate = max(0.0, *(mean(item, support, 0.0) for item in group))
        waiting = sum(
            sum(weights[w] for w in worlds) * max(0.0, *(mean(item, tuple(worlds), next_probe[0]) for item in group))
            for worlds in partition.values()
        ) / sum(weights[w] for w in support)
        if waiting > immediate:
            excluded.add(pool)

    gains = [(mean(item, support, 0.0), item.key) for item in candidates if item.pool not in excluded]
    return tuple(key for gain, key in sorted(gains, key=lambda pair: (-pair[0], pair[1])) if gain > 0)


def probe_prediction(
    probes: Sequence[int], support: tuple[int, ...],
    outcomes: Callable[[int, int], str],
    remaining: Callable[[int], float],
) -> tuple[float, dict[int, str]] | None:
    """Pick the earliest expected informative pending completion."""
    informative = []
    for probe in probes:
        partition = {world: outcomes(world, probe) for world in support}
        eta = remaining(probe)
        if len(set(partition.values())) > 1:
            informative.append((eta, probe, partition))
    if not informative:
        return None
    eta, _, partition = min(informative, key=lambda item: (item[0], item[1]))
    return eta, partition
