"""FeatureProvider "static_graph": the inputs from the dependency graph, see README "static_graph".

Each measure is taken per changed entity and test, then summarised as minimum, median and maximum
over the changed entities that reach the test. static_path says whether any of them does. Without
an index every value is missing; without a path all but static_path are.
"""
from statistics import median

from ...types import ChangeContext, CodeIndex, Entity, FeatureTable, TestCase, TestId
from ..code.impact import impact, walk

MEASURES = ("distance", "tree_size", "max_outdegree", "paths", "interface_paths")
SUMMARIES = (("min", min), ("median", median), ("max", max))
MAX_PATHS = 10 ** 15        # path counts grow exponentially; beyond this they say nothing more


class StaticGraph:
    name, version = "static_graph", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable:
        columns = ["static_path"] + [f"{m}_{s}" for m in MEASURES for s, _ in SUMMARIES]
        ids = [test.id for test in tests]
        if ctx.index is None:
            return FeatureTable(columns, ids, [[None] * len(columns) for _ in ids])
        reached: dict[TestId, list[tuple]] = {test: [] for test in ids}
        graphs: dict[int, tuple] = {}
        for entity in {e.key: e for e in ctx.changed}.values():
            index = _graph_of(entity, ctx)
            if id(index) not in graphs:
                graphs[id(index)] = _outgoing(index)
            for test, found in _measure(index, graphs[id(index)], entity, tests).items():
                reached[test].append(found)

        values = []
        for test in ids:
            found = reached[test]
            row = [float(bool(found))]
            for i in range(len(MEASURES)):
                row += [float(summary(f[i] for f in found)) if found else None
                        for _, summary in SUMMARIES]
            values.append(row)
        return FeatureTable(columns, ids, values)


def _graph_of(entity: Entity, ctx: ChangeContext) -> CodeIndex:
    """A removed entity is only linked in the graph from before the change."""
    if ctx.old_index is not None and all(e.key != entity.key for e in ctx.index.entities):
        return ctx.old_index
    return ctx.index


def _outgoing(index: CodeIndex) -> dict[str, int]:
    """Entity -> how many entities it uses (edges of every kind, one per target)."""
    targets: dict[str, set[str]] = {}
    for reference in index.references:
        targets.setdefault(reference.source, set()).add(reference.target)
    return {source: len(found) for source, found in targets.items()}


def _measure(index: CodeIndex, outgoing: dict[str, int], entity: Entity,
             tests: list[TestCase]) -> dict[TestId, tuple]:
    """For the tests that one changed entity reaches: the values of MEASURES."""
    distance = walk(index, [entity.key])
    tree_size = max(0, len(distance) - 1)
    # The largest outdegree on any shortest path from the changed entity to each entity.
    largest = {key: outgoing.get(key, 0) for key in distance}
    for key in sorted(distance, key=distance.get):
        for user in index.referenced_by.get(key, ()):
            if distance[user] == distance[key] + 1:
                largest[user] = max(largest[user], largest[key])

    used: dict[TestId, list[str]] = {}
    for key, found in index.test_map.items():
        if key in distance:
            for test in found:
                used.setdefault(test, []).append(key)
    public = not entity.static

    result = {}
    for test, reach in impact(index, [entity.key]).items():
        nearest = max(largest[k] for k in used[test] if distance[k] == reach.distance)
        paths = min(reach.paths, MAX_PATHS)
        result[test] = (reach.distance, tree_size, nearest, paths, paths if public else 0)
    # The changed code is a test case itself (new or edited): distance 0.
    for test in tests:
        if (test.file, test.name) == (entity.file, entity.name):
            result[test.id] = (0, tree_size, outgoing.get(entity.key, 0), 1, 1 if public else 0)
    return {test.id: result[test.id] for test in tests if test.id in result}
