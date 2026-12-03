"""CodeIndexer: link the per-file facts into a dependency graph, its reverse and the map from
entities to tests. Edges point from the user to the used entity.

Test code (a file with test cases) is not part of the graph: its entities are listed, but what
they use goes into the map, test -> entities used directly or through the test's own code. Such a
file may include a .c file, so it also sees statics that nothing else in the project shows."""
import dataclasses
import hashlib

from ...types import CodeIndex, Entity, FileFacts, Mention, Reference

_HEADERS = (".h", ".hpp", ".inc")
_SYMBOLS = ("function", "isr", "variable")


class Graph:
    name = "graph"
    version = "2"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def build_index(self, facts: list[FileFacts]) -> CodeIndex:
        index = CodeIndex()
        facts = sorted(facts, key=lambda f: f.path)
        tables = _Tables()
        nodes: dict[str, Entity] = {}
        hashes: dict[str, set[str]] = {}
        for file in facts:
            for entity in file.entities:
                tables.add(entity)
                hashes.setdefault(entity.key, set()).add(entity.hash)
                node = nodes.get(entity.key)
                if node is None:
                    nodes[entity.key] = dataclasses.replace(entity)     # the facts stay as they are
                    continue
                if node.kind != entity.kind:
                    if {node.kind, entity.kind} == {"function", "isr"}:
                        node.kind = "isr"
                    else:
                        index.warnings.append(f"{entity.key}: both {node.kind} and {entity.kind}")
                node.indirect_calls += entity.indirect_calls
        for key, found in hashes.items():
            if len(found) > 1:
                nodes[key].hash = hashlib.sha256("\0".join(sorted(found)).encode()).hexdigest()[:16]

        edges: set[tuple[str, str, str]] = set()
        unresolved: dict[tuple[str, str], Mention] = {}
        test_files = {f.path for f in facts if f.tests}
        defined: dict[str, set[str]] = {}
        for file in facts:
            for entity in file.entities:
                defined.setdefault(entity.key, set()).add(file.path)
        test_code = {key for key, paths in defined.items() if paths <= test_files}
        for file in facts:
            own = {e.key: e for e in file.entities}
            included = test_files if file.path in test_files else None
            for mention in file.mentions:
                found = _link(nodes, tables, edges, own[mention.source], mention, included)
                if not found and mention.usage == "call":
                    why = ("only static in other files" if mention.name in tables.symbols
                           else "defined nowhere in the project")
                    unresolved[mention.source, mention.name] = dataclasses.replace(mention, why=why)
        index.entities = list(nodes.values())
        index.references = [Reference(source, target, kind) for source, kind, target in sorted(edges)
                            if source not in test_code]
        used_by_test_code: dict[str, list[str]] = {}
        for source, _, target in sorted(edges):
            if source in test_code:
                used_by_test_code.setdefault(source, []).append(target)
        index.unresolved = [unresolved[key] for key in sorted(unresolved)]
        for reference in index.references:
            users = index.referenced_by.setdefault(reference.target, [])
            if reference.source not in users:
                users.append(reference.source)

        for file in facts:
            for test in file.tests:
                for used in test.uses:
                    # a key as it is; a bare name means every entity of that name
                    keys = [used] if used in nodes else [k for k, n in nodes.items() if n.name == used]
                    for key in [k for key in keys for k in (key, *used_by_test_code.get(key, ()))]:
                        tests = index.test_map.setdefault(key, [])
                        if test.id not in tests:
                            tests.append(test.id)
        return index


def _link(nodes, tables, edges, entity: Entity, mention: Mention, included: set[str] | None) -> bool:
    """Add the edges of one mention; False if the name means nothing in the project.
    included: for a mention in a test file, the test files; statics of other files then count if
    nothing else has the name."""
    def edge(kind, target, source=entity.key):
        if source != target or kind == "calls":
            edges.add((source, kind, target))

    name, usage = mention.name, mention.usage
    if mention.member and name in tables.register_blocks:
        register = f"{name}.{mention.member}"
        nodes.setdefault(register, Entity(register, register, "register", tables.register_blocks[name]))
        edge("uses_macro", name)
        edge("uses_macro", name, register)
        edge({"read": "reads", "write": "writes"}.get(usage, "refers"), register)
        return True

    found = False
    if usage != "type":
        symbols = tables.visible(name, entity.file)
        if not symbols and included is not None:
            symbols = [s for s in tables.symbols.get(name, ()) if s.file not in included]
        if usage == "call" and mention.args is not None:
            matching = [f for f in symbols if f.kind != "variable"
                        and (f.params is None or f.params == mention.args
                             or (f.variadic and mention.args >= f.params))]
            if matching:
                symbols = matching + [s for s in symbols if s.kind == "variable"]
        for symbol in symbols:
            found = True
            if symbol.kind != "variable":
                edge("calls" if usage == "call" else "refers", symbol.key)
            elif usage == "write":
                edge("writes", symbol.key)
            elif usage == "address" or entity.kind == "variable":
                edge("refers", symbol.key)
            else:
                edge("reads", symbol.key)
    for key in tables.macros.get(name, ()):
        found = True
        edge("uses_macro", key)
    for key in tables.types.get(name, ()):
        found = True
        edge("uses_type", key)
    return found


class _Tables:
    def __init__(self):
        self.symbols: dict[str, list[Entity]] = {}
        self.macros: dict[str, dict[str, None]] = {}
        self.types: dict[str, dict[str, None]] = {}           # names and enum constants
        self.register_blocks: dict[str, str] = {}             # macro -> its file

    def add(self, entity: Entity) -> None:
        if entity.kind in _SYMBOLS:
            self.symbols.setdefault(entity.name, []).append(entity)
        elif entity.kind == "macro":
            self.macros.setdefault(entity.name, {})[entity.key] = None
            if entity.register_block:
                self.register_blocks.setdefault(entity.name, entity.file)
        elif entity.kind == "type":
            for name in (entity.name, *entity.constants):
                self.types.setdefault(name, {})[entity.key] = None

    def visible(self, name: str, path: str) -> list[Entity]:
        """A static of the same file wins; statics of other .c files cannot be seen."""
        found = self.symbols.get(name, [])
        own = [e for e in found if e.static and e.file == path]
        return own or [e for e in found if not e.static or e.file.endswith(_HEADERS)]
