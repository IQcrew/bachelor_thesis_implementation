"""The indexer and the change locator against the golden files of tests/fixtures/mini_c."""
import json
import unittest
from dataclasses import asdict
from pathlib import Path

from tsel import types as t
from tsel.modules.code.by_hash import ByHash
from tsel.modules.code.c_raw import CRawParser
from tsel.modules.code.graph import Graph
from tsel.modules.code.impact import impact

MINI = Path(__file__).parents[1] / "fixtures" / "mini_c"
SOURCES = ["src/uart.h", "src/uart.c", "src/util.c", "src/main.c"]


def expected(name):
    return json.loads((MINI / "expected" / name).read_text(encoding="utf-8"))


def parse(path, source_file=None):
    return CRawParser().parse_file(path, (MINI / (source_file or path)).read_text(encoding="utf-8"))


def with_tests(facts, tests):
    """Test cases put in by hand, to check the indexer without the parser's discovery."""
    found = [t.FoundTest(name, name, "test.c", list(used)) for name, used in (tests or {}).items()]
    return facts + [t.FileFacts("test.c", tests=found)]


def build(sources: dict[str, str], tests=None):
    parser = CRawParser()
    return Graph().build_index(with_tests([parser.parse_file(p, s) for p, s in sources.items()], tests))


def edges(index):
    return {(e.source, e.kind, e.target) for e in index.references}


def diff(*paths):
    return t.Diff("old", "new", [t.FileDiff(p, "modified") for p in paths])


class GoldenTest(unittest.TestCase):
    def setUp(self):
        tests = expected("test_dict.json")["test_to_entities"]
        self.facts = [parse(p) for p in SOURCES]
        self.index = Graph().build_index(with_tests(self.facts, tests))
        self.keys = {e.key for e in self.index.entities}

    def test_no_warnings(self):
        self.assertEqual([w for f in self.facts for w in f.warnings], [])
        self.assertEqual(self.index.warnings, [])

    def test_facts(self):
        for facts in self.facts:
            self.assertEqual(readable(facts), expected(f"facts/{Path(facts.path).name}.json"), facts.path)

    def test_nodes(self):
        got = sorted((n.key, n.kind, n.file) for n in self.index.entities)
        want = sorted((n["key"], n["kind"], n["file"]) for n in expected("graph.json")["nodes"])
        self.assertEqual(got, want)

    def test_edges(self):
        want = {(e["from"], e["kind"], e["to"]) for e in expected("graph.json")["edges"]}
        self.assertEqual(edges(self.index) - want, set(), "extra edges")
        self.assertEqual(want - edges(self.index), set(), "missing edges")

    def test_reverse_graph(self):
        want = {(e["to"], e["from"]) for e in expected("graph.json")["edges"]}
        got = {(used, user) for used, users in self.index.referenced_by.items() for user in users}
        self.assertEqual(got, want)

    def test_unresolved(self):
        got = [{"from": u.source, "kind": "calls", "name": u.name, "why": u.why}
               for u in self.index.unresolved]
        self.assertEqual(got, expected("graph.json")["unresolved"])

    def test_dictionary(self):
        want = expected("test_dict.json")["entity_to_tests"]
        self.assertEqual(self.index.test_map, want)

    def test_impact(self):
        for key, value in expected("impact.json").items():
            if key == "note":
                continue
            self.assertIn(key, self.keys)
            got = {name: r.distance for name, r in impact(self.index, [key]).items()}
            self.assertEqual(got, value["tests"], key)

    def test_changes(self):
        old = [parse("src/uart.c")]
        for name, case in expected("changes.json").items():
            new = [parse(case["replaces"], name)]
            got = [e.key for e in ByHash().changed_entities(old, new, diff("src/uart.c"))]
            self.assertEqual(got, case["changed_entities"], name)


def readable(facts):
    """The golden form of FileFacts: no hashes, no fields left at their default."""
    def short(item):
        return {k: v for k, v in asdict(item).items()
                if k not in ("hash", "schema_version", "file") and v not in (None, False, "", [], 0)
                or k == "params" and v == 0}
    return {"path": facts.path, "entities": [short(e) for e in facts.entities],
            "mentions": [short(m) for m in facts.mentions], "tests": facts.tests,
            "warnings": facts.warnings}


class ResolutionTest(unittest.TestCase):
    def test_static_of_another_c_file_is_not_visible(self):
        index = build({"a.c": "static void h(void) { }", "b.c": "void f(void) { h(); }"})
        self.assertEqual(edges(index), set())
        self.assertEqual([(u.name, u.why) for u in index.unresolved],
                         [("h", "only static in other files")])

    def test_static_in_a_header_is_visible(self):
        index = build({"r.h": "static inline int rd(int *r) { return *r; }",
                       "a.c": "int f(int *p) { return rd(p); }"})
        self.assertIn(("f(int*)", "calls", "r.h::rd(int*)"), edges(index))

    def test_static_in_the_same_file_wins(self):
        index = build({"a.c": "static void h(void) { } void f(void) { h(); }",
                       "b.c": "void h(void) { }"})
        self.assertEqual({t for s, k, t in edges(index) if s == "f(void)"}, {"a.c::h(void)"})

    def test_argument_count_and_variadic(self):
        index = build({"a.c": "void h(void) { } void h(int a) { } void p(char *f, ...) { }\n"
                              "void f(void) { h(1); p(\"\", 1, 2); }"})
        self.assertEqual({t for s, k, t in edges(index) if s == "f(void)"},
                         {"h(int)", "p(char*,...)"})

    def test_no_matching_count_links_all(self):
        index = build({"a.c": "void h(int a) { } void f(void) { h(); }"})
        self.assertIn(("f(void)", "calls", "h(int)"), edges(index))

    def test_enum_constant_leads_to_its_type(self):
        index = build({"a.c": "typedef enum { RED } color_t; int f(void) { return RED; }"})
        self.assertIn(("f(void)", "uses_type", "color_t"), edges(index))

    def test_global_variable_in_a_header_declaration_only(self):
        index = build({"a.h": "extern int g;", "a.c": "int g; void f(void) { g = 1; }"})
        self.assertIn(("f(void)", "writes", "g"), edges(index))

    def test_test_uses_given_as_names(self):
        index = build({"a.c": "void h(int a) { }"}, {"t": ["h"]})
        self.assertEqual(index.test_map, {"h(int)": ["t"]})

    def test_same_key_in_two_files_is_one_node(self):
        index = build({"a.c": "#define N 1\nvoid h(void) { x(); }", "b.c": "#define N 2\n"})
        self.assertEqual([e.file for e in index.entities if e.key == "N"], ["a.c"])


class WalkTest(unittest.TestCase):
    def test_cycle_and_path_count(self):
        index = build({"a.c": "void base(void) { }\n"
                              "void a(void) { base(); b(); } void b(void) { a(); }\n"
                              "void c(void) { base(); } void top(void) { a(); c(); }"},
                      {"t": ["top(void)"]})
        reach = impact(index, ["base(void)"])["t"]
        self.assertEqual((reach.distance, reach.paths), (3, 2))   # the a/b cycle counts once

    def test_unknown_key_reaches_nothing(self):
        index = build({"a.c": "void a(void) { }"}, {"t": ["a(void)"]})
        self.assertEqual(impact(index, ["nothing"]), {})

    def test_long_chain_does_not_recurse(self):
        source = "void f0(void) { }" + "".join(
            f"void f{i}(void) {{ f{i - 1}(); }}" for i in range(1, 3000))
        index = build({"a.c": source}, {"t": ["f2999(void)"]})
        self.assertEqual(impact(index, ["f0(void)"])["t"].distance, 3000)


class ChangeTest(unittest.TestCase):
    def changed(self, old, new, *paths):
        parser = CRawParser()
        found = ByHash().changed_entities(
            [parser.parse_file("a.c", old)], [parser.parse_file("a.c", new)], diff(*paths or ["a.c"]))
        return [(e.key, e.file) for e in found]

    def test_added_removed_modified(self):
        self.assertEqual(
            self.changed("int a = 1; void f(void) { }", "int a = 2; void g(void) { }"),
            [("a", "a.c"), ("f(void)", "a.c"), ("g(void)", "a.c")])

    def test_lines_are_irrelevant(self):
        self.assertEqual(self.changed("int a;\nint b;", "int b;\n\n// x\nint a;"), [])

    def test_only_files_of_the_diff_are_compared(self):
        self.assertEqual(self.changed("int a = 1;", "int a = 2;", "other.c"), [])


if __name__ == "__main__":
    unittest.main()
