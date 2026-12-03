"""Walk the reverse graph of a CodeIndex from changed entities to the tests that reach them.

Not a module of its own: the static_graph feature provider is built on it.
"""
from collections import deque
from dataclasses import dataclass

from ...types import CodeIndex, TestId


@dataclass
class Reach:
    distance: int          # entities on the shortest path: 1 = the test uses the changed one
    paths: int             # different paths; a cycle counts as one point


def walk(index: CodeIndex, changed: list[str]) -> dict[str, int]:
    """The changed entities (distance 1) and all that depend on them -> entities on the shortest path."""
    known = {e.key for e in index.entities}
    distance = {k: 1 for k in changed if k in known}
    queue = deque(distance)
    while queue:
        key = queue.popleft()
        for user in index.referenced_by.get(key, ()):
            if user not in distance:
                distance[user] = distance[key] + 1
                queue.append(user)
    return distance


def impact(index: CodeIndex, changed: list[str]) -> dict[TestId, Reach]:
    """The tests that reach any of the changed entities (keys)."""
    distance = walk(index, changed)
    starts = [k for k, d in distance.items() if d == 1]
    component, order = _components(distance, index.referenced_by)
    paths = [0] * len(order)
    for key in starts:
        paths[component[key]] = 1
    for number in reversed(range(len(order))):      # Tarjan finds users first: go from the changes
        targets = {component[u] for k in order[number] for u in index.referenced_by.get(k, ())}
        for target in targets - {number}:
            paths[target] += paths[number]

    used: dict[TestId, list[str]] = {}
    for key, tests in index.test_map.items():
        for test in tests:
            used.setdefault(test, []).append(key)
    result = {}
    for test, keys in used.items():
        hit = [k for k in keys if k in distance]
        if hit:
            result[test] = Reach(min(distance[k] for k in hit),
                                 sum(paths[component[k]] for k in hit))
    return result


def _components(keys, edges) -> tuple[dict[str, int], list[list[str]]]:
    """Strongly connected components (Tarjan, without recursion), sinks first."""
    number: dict[str, int] = {}
    low: dict[str, int] = {}
    component: dict[str, int] = {}
    order: list[list[str]] = []
    stack: list[str] = []
    for root in keys:
        if root in number:
            continue
        work = [(root, iter(edges.get(root, ())))]
        number[root] = low[root] = len(number)
        stack.append(root)
        while work:
            key, successors = work[-1]
            successor = next(successors, None)
            if successor is not None:
                if successor not in number:
                    number[successor] = low[successor] = len(number)
                    stack.append(successor)
                    work.append((successor, iter(edges.get(successor, ()))))
                elif successor not in component:
                    low[key] = min(low[key], number[successor])
                continue
            work.pop()
            if work:
                low[work[-1][0]] = min(low[work[-1][0]], low[key])
            if low[key] == number[key]:
                members = []
                while not members or members[-1] != key:
                    members.append(stack.pop())
                    component[members[-1]] = len(order)
                order.append(members)
    return component, order
