"""Compact refining information histories with exact timestamp boundaries."""

from collections import defaultdict
from dataclasses import dataclass
from math import inf

from .progressive_model import EXACT


@dataclass(frozen=True)
class InformationTree:
    parent: tuple
    children: tuple
    split: tuple
    entry: tuple
    depth: tuple
    interval: tuple
    order: tuple
    terminal: tuple
    members: tuple
    jumps: tuple

    def active(self, world, time):
        """Find the highest ancestor whose next split is strictly after time."""
        node = self.terminal[world]
        for level in reversed(self.jumps):
            candidate = level[node]
            if self.split[candidate] > time:
                node = candidate
        return node

    def separation(self, left, right):
        a, b = self.terminal[left], self.terminal[right]
        if self.depth[a] < self.depth[b]:
            a, b = b, a
        difference = self.depth[a] - self.depth[b]
        for k, level in enumerate(self.jumps):
            if difference & (1 << k):
                a = level[a]
        if a == b:
            return self.split[a]
        for level in reversed(self.jumps):
            if level[a] != level[b]:
                a, b = level[a], level[b]
        return self.split[self.parent[a]]

    def topology(self):
        """Portable proof representation. Jump tables are derived, never trusted."""
        return (
            self.children,
            self.split,
            self.interval,
            self.order,
            self.terminal,
            self.members,
        )


def _assemble(children, split, members, count):
    if count <= 0:
        raise ValueError("Information support is empty")
    parent = [0] * len(children)
    entry = [-inf] * len(children)
    depth = [0] * len(children)
    intervals = [None] * len(children)
    terminal = [None] * count
    order = []
    tasks = [(0, False)]
    while tasks:
        node, leaving = tasks.pop()
        if leaving:
            intervals[node] = (intervals[node], len(order))
            continue
        intervals[node] = len(order)
        if children[node]:
            tasks.append((node, True))
            for child in reversed(children[node]):
                parent[child] = node
                entry[child] = split[node]
                depth[child] = depth[node] + 1
                tasks.append((child, False))
        else:
            for world in members[node]:
                terminal[world] = node
                order.append(world)
            intervals[node] = (intervals[node], len(order))
    jumps = [tuple(parent)]
    for _ in range(1, max(depth).bit_length()):
        level = jumps[-1]
        jumps.append(tuple(level[j] for j in level))
    return InformationTree(
        tuple(parent),
        tuple(map(tuple, children)),
        tuple(split),
        tuple(entry),
        tuple(depth),
        tuple(intervals),
        tuple(order),
        tuple(terminal),
        tuple(members),
        tuple(jumps),
    )


def _date(t):
    if type(t) not in EXACT or t < 0:
        raise ValueError("Observation date must be a nonnegative exact rational")


def from_histories(histories):
    """Build from timestamped observation tuples, including implicit survival.

    Only worlds that emit records are visited during a split. The silent block
    keeps its mutable handle and membership set. Topology and final memberships
    are then frozen without copying descendant sets onto ancestors.
    """
    m = len(histories)
    if not m:
        raise ValueError("Information support is empty")
    dates = defaultdict(lambda: defaultdict(list))
    for world, history in enumerate(histories):
        for t, *observation in history:
            _date(t)
            dates[t][world].append(tuple(observation))
    children, split = [[]], [inf]
    # A block handle identifies a mutable (current node, current members).
    root = [0, set(range(m))]
    handles = [root] * m
    for t, by_world in sorted(dates.items()):
        affected = {}
        for w, batch in by_world.items():
            block = handles[w]
            groups = affected.setdefault(block[0], (block, defaultdict(list)))[1]
            groups[tuple(sorted(batch))].append(w)
        for node, (block, groups) in affected.items():
            emitted = sum(map(len, groups.values()))
            remaining = emitted < len(block[1])
            if len(groups) + remaining == 1:
                continue
            split[node] = t
            for batch, worlds in sorted(groups.items()):
                index = len(children)
                children[node].append(index)
                children.append([])
                split.append(inf)
                new = [index, set(worlds)]
                for w in worlds:
                    handles[w] = new
                    block[1].remove(w)
            if remaining:
                block[0] = len(children)
                children[node].append(block[0])
                children.append([])
                split.append(inf)
    members = [()] * len(children)
    for w, block in enumerate(handles):
        if not members[block[0]]:
            members[block[0]] = tuple(sorted(block[1]))
    return _assemble(children, split, members, m)


def from_partitions(world_count, partitions):
    """Read explicit successive refining partitions in their input order."""
    if world_count <= 0:
        raise ValueError("Information support is empty")
    children, split, members = [[]], [inf], [()]
    current = [0] * world_count
    previous = -inf
    for t, labels in partitions:
        _date(t)
        if t <= previous or len(labels) != world_count:
            raise ValueError("Partition dates or dimensions invalid")
        previous = t
        groups = defaultdict(lambda: defaultdict(list))
        owners = {}
        for w, (node, label) in enumerate(zip(current, labels)):
            if owners.setdefault(label, node) != node:
                raise ValueError("Information partitions must refine")
            groups[node][label].append(w)
        for node, parts in groups.items():
            if len(parts) == 1:
                continue
            split[node] = t
            for worlds in parts.values():
                child = len(children)
                children[node].append(child)
                children.append([])
                split.append(inf)
                members.append(())
                for w in worlds:
                    current[w] = child
    final = defaultdict(list)
    for w, node in enumerate(current):
        final[node].append(w)
    for node, worlds in final.items():
        members[node] = tuple(worlds)
    return _assemble(children, split, members, world_count)


def from_matrix(matrix):
    """Compatibility input. Descending union reconstructs an ultrametric tree."""
    m = len(matrix)
    if not m or any(len(row) != m for row in matrix):
        raise ValueError("Invalid separation matrix dimensions")
    edges = defaultdict(list)
    for w in range(m):
        if matrix[w][w] != inf:
            raise ValueError("World must remain indistinguishable from itself")
        for v in range(w):
            t = matrix[w][v]
            if t != matrix[v][w]:
                raise ValueError("Separation must be symmetric")
            if t != inf:
                _date(t)
            edges[t].append((w, v))
    rep = list(range(m))
    sizes = [1] * m

    def find(v):
        while rep[v] != v:
            rep[v] = rep[rep[v]]
            v = rep[v]
        return v

    def union(x, y):
        x, y = find(x), find(y)
        if x != y:
            if sizes[x] < sizes[y]:
                x, y = y, x
            rep[y] = x
            sizes[x] += sizes[y]

    for x, y in edges.pop(inf, ()):
        union(x, y)
    terminals = defaultdict(list)
    for w in range(m):
        terminals[find(w)].append(w)
    live = {key: (inf, (), tuple(ids)) for key, ids in terminals.items()}
    for t, edges_at_t in sorted(edges.items(), reverse=True):
        leaders = {find(w) for pair in edges_at_t for w in pair}
        for x, y in edges_at_t:
            union(x, y)
        parts = defaultdict(list)
        for leader in sorted(leaders):
            parts[find(leader)].append(live.pop(leader))
        for key, nodes in parts.items():
            live[key] = nodes[0] if len(nodes) == 1 else (t, tuple(nodes), ())
    (root,) = live.values()
    children, split, members = [[]], [root[0]], [root[2]]
    todo = [(0, root)]
    while todo:
        node, (_, descendants, _) = todo.pop()
        for child in descendants:
            index = len(children)
            children[node].append(index)
            children.append([])
            split.append(child[0])
            members.append(child[2])
            todo.append((index, child))
    tree = _assemble(children, split, members, m)
    if any(tree.separation(w, v) != matrix[w][v] for w in range(m) for v in range(w)):
        raise ValueError("Separation matrix is not a refining information structure")
    return tree


def extrema(tree, values):
    """Minimum and maximum at each node, with a separate linear checker usable for releases."""
    if len(values) != len(tree.order):
        raise ValueError("Incorrect number of world values")
    lower, upper = [inf] * len(tree.split), [-inf] * len(tree.split)
    for node in reversed(range(len(tree.split))):
        children = tree.children[node]
        if children:
            lower[node] = min(lower[j] for j in children)
            upper[node] = max(upper[j] for j in children)
        else:
            lower[node] = min(values[w] for w in tree.members[node])
            upper[node] = max(values[w] for w in tree.members[node])
    return lower, upper


def nonanticipative(tree, table):
    if len(table) != len(tree.order) or any(len(row) != len(table[0]) for row in table):
        raise ValueError("Invalid table dimensions")
    for values in zip(*table):
        lo, hi = extrema(tree, values)
        if any(a != b and a < t for a, b, t in zip(lo, hi, tree.split)):
            return False
    return True


def outside_max(tree, leaves, transfer):
    """Compute subtree maximum and inherited contributions from sibling regions."""
    size = len(tree.split)
    inside = list(leaves)
    outside = [-inf] * size
    leaders = [None] * size
    for node in reversed(range(size)):
        kids = tree.children[node]
        if not kids:
            continue
        winner = kids[0]
        second = -inf
        for child in kids[1:]:
            if inside[child] > inside[winner]:
                second = inside[winner]
                winner = child
            else:
                second = max(second, inside[child])
        inside[node] = inside[winner]
        leaders[node] = (winner, second)
    for node in range(size):
        if not tree.children[node]:
            continue
        winner, second = leaders[node]
        for child in tree.children[node]:
            sibling = second if child == winner else inside[node]
            outside[child] = max(outside[node], transfer(sibling, tree.split[node]))
    return inside, outside


def possible_until(tree, worlds, count):
    """Last separation from any world requiring each identity (infinite for terminal needs)."""
    columns = []
    for i in range(count):
        leaves = [-inf] * len(tree.split)
        for w, world in enumerate(worlds):
            if i in world.required:
                leaves[tree.terminal[w]] = 0
        inside, outside = outside_max(
            tree, leaves, lambda x, t: -inf if x == -inf else t
        )
        columns.append(
            tuple(
                inf if inside[node] != -inf else outside[node] for node in tree.terminal
            )
        )
    return tuple(zip(*columns)) if columns else ((),) * len(worlds)
