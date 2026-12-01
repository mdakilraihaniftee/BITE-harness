"""Small independent exhaustive reference over per-scenario schedules.

Uses bit masks for dispatch, checks constraints directly from scheduled jobs,
and scans integer ticks to identify each scenario's next public observation.
This intentionally shares neither transitions nor legality checks with the DP.
"""

from fractions import Fraction

from .reference import Instance


def exhaustive(instance: Instance, *, adopted=False, supported_guards=False, stats=None) -> Fraction | None:
    ops = instance.operations
    worlds = instance.scenarios
    horizon = sum(max(w.durations[i] for w in worlds) for i in range(len(ops)))

    def active(index, outcomes):
        if any(j in outcomes and outcomes[j] != value for j, value in ops[index].when):
            return False
        return True if all(j in outcomes for j, _ in ops[index].when) else None

    def search(time, starts, observed, support):
        if stats is not None:
            stats["states"] = stats.get("states", 0) + 1

        def activation(i):
            value = active(i, observed)
            if value is None and supported_guards and all(
                any(worlds[w].outcomes[probe] != result for probe, result in ops[i].when) for w in support
            ):
                return False
            return value

        if all(activation(i) is False or (
            activation(i) is True and i in observed
            and (observed[i] != "failed" or not op.must_succeed)
        ) for i, op in enumerate(ops)):
            return Fraction(time + instance.cost_weight * sum(ops[i].cost for i in starts))
        running = set(starts) - observed.keys()
        best = None
        for mask in range(1 << len(ops)):
            new = {i for i in range(len(ops)) if (mask >> i) & 1}
            if new & starts.keys() or any(
                activation(i) is False or (activation(i) is None and not ops[i].speculative)
                or any(dep not in observed or (observed[dep] == "failed"
                          and (not supported_guards or ops[dep].must_succeed)) for dep in ops[i].dependencies)
                or (adopted and any(activation(dep) is not True for dep in ops[i].dependencies))
                for i in new
            ):
                continue
            busy = running | new
            if not busy or len(busy) > instance.workers or any(
                sum(ops[i].pool == j for i in busy) > cap for j, cap in enumerate(instance.capacities)
            ):
                continue
            paid = starts.keys() | new
            if sum(ops[i].cost for i in paid) > instance.budget or any(
                sum(ops[i].cost for i in paid if ops[i].actor == actor) > cap
                for actor, cap in enumerate(instance.actor_budgets)
            ):
                continue
            dispatched = starts | dict.fromkeys(new, time)
            if stats is not None:
                stats["actions"] = stats.get("actions", 0) + 1
            groups = {}
            for world in support:
                for tick in range(time + 1, horizon + 1):
                    events = tuple((i, worlds[world].outcomes[i]) for i in sorted(busy)
                                   if dispatched[i] + worlds[world].durations[i] == tick)
                    if events:
                        groups.setdefault((tick, events), []).append(world)
                        break
                else:
                    raise AssertionError("A running action must finish within the serial horizon")
            score = Fraction()
            for (next_time, events), subset in groups.items():
                value = search(next_time, dispatched, observed | dict(events), subset)
                if value is None:
                    break
                score += sum(worlds[w].weight for w in subset) * value
            else:
                score /= sum(worlds[w].weight for w in support)
                if best is None or score < best:
                    best = score
        return best

    return search(0, {}, {}, list(range(len(worlds))))
