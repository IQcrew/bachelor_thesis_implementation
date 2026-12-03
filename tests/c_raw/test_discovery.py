"""Test cases: what a run macro starts, and what the graph then says each of them uses."""
import json
import unittest
from pathlib import Path

from tsel.modules.code.c_raw import CRawParser
from tsel.modules.code.graph import Graph
from tsel.modules.code.impact import impact

MINI = Path(__file__).parents[1] / "fixtures" / "mini_c"
SOURCES = ["src/uart.h", "src/uart.c", "src/util.c", "src/main.c"]

LIB = """
static int hidden(int x) { return x; }
int public_fn(void) { return hidden(1); }
void other(void) { }
"""
TEST = """
#include "../lib.c"
static int s_value;
static void helper(void) { s_value = hidden(2); }
static void first(void) { helper(); }
static void second(void) { public_fn(); }
static void never_run(void) { other(); }
int main(void) {
    RUN_TEST(first);
    RUN_TEST(second, 12);
    // RUN_TEST(never_run);
#if 0
    RUN_TEST(never_run);
#endif
    return 0;
}
"""


def parse(path, code, **kw):
    return CRawParser(**kw).parse_file(path, code)


def build(*files):
    return Graph().build_index([parse(path, code) for path, code in files])


def used_by(index, test):
    return sorted(key for key, tests in index.test_map.items() if test in tests)


class FoundTest(unittest.TestCase):
    def test_the_run_macro_is_the_signal(self):
        facts = parse("test/t.c", TEST)
        self.assertEqual([(x.id, x.name, x.file) for x in facts.tests],
                         [("test/t.c::first", "first", "test/t.c"), ("test/t.c::second", "second", "test/t.c")])
        self.assertEqual(facts.warnings, [])

    def test_names_alone_make_no_test(self):
        self.assertEqual(parse("a.c", "void test_f(void) { }\nvoid RUN_TEST(int x);").tests, [])

    def test_macros_come_from_the_settings(self):
        code = "static void a(void) { }\nint main(void) { CHECK(a); RUN_TEST(a); }"
        self.assertEqual([x.name for x in parse("t.c", code, test_run_macros=["CHECK"]).tests], ["a"])
        self.assertEqual(parse("t.c", code, test_run_macros=[]).tests, [])

    def test_run_twice_is_one_test(self):
        code = "static void a(void) { }\nint main(void) { T_RUN(a); T_RUN(a); }"
        self.assertEqual(len(parse("t.c", code).tests), 1)

    def test_uses_hold_the_code_of_the_file_that_the_test_runs(self):
        first, second = parse("t.c", TEST).tests
        self.assertEqual(first.uses, ["t.c::first(void)", "t.c::helper(void)", "t.c::s_value"])
        self.assertEqual(second.uses, ["t.c::second(void)"])

    def test_the_hash_follows_the_test_and_its_helpers(self):
        def hashes(code):
            return [x.content_hash for x in parse("t.c", code).tests]

        first, second = hashes(TEST)
        self.assertEqual(hashes(TEST.replace("static void first", "\n// x\nstatic void first")), [first, second])
        changed = hashes(TEST.replace("hidden(2)", "hidden(3)"))
        self.assertNotEqual(changed[0], first)
        self.assertEqual(changed[1], second)

    def test_defined_somewhere_else(self):
        facts = parse("t.c", "int main(void) { RUN_TEST(far_away); }")
        self.assertEqual([(x.name, x.uses) for x in facts.tests], [("far_away", ["far_away"])])
        self.assertTrue(facts.warnings)


class TestMapTest(unittest.TestCase):
    def setUp(self):
        self.index = build(("lib.c", LIB), ("test/t.c", TEST))

    def test_used_directly_or_through_helpers_of_the_file(self):
        self.assertEqual(used_by(self.index, "test/t.c::first"),
                         ["lib.c::hidden(int)", "test/t.c::first(void)", "test/t.c::helper(void)",
                          "test/t.c::s_value"])
        self.assertEqual(used_by(self.index, "test/t.c::second"), ["public_fn(void)", "test/t.c::second(void)"])

    def test_static_of_an_included_c_file(self):
        reach = impact(self.index, ["lib.c::hidden(int)"])
        self.assertEqual((reach["test/t.c::first"].distance, reach["test/t.c::second"].distance), (1, 2))

    def test_test_code_is_not_part_of_the_graph(self):
        self.assertEqual([r for r in self.index.references if r.source.startswith("test/")], [])
        self.assertEqual(self.index.referenced_by["lib.c::hidden(int)"], ["public_fn(void)"])
        self.assertEqual(impact(self.index, ["lib.c::hidden(int)"])["test/t.c::first"].paths, 1)

    def test_changed_test_code_reaches_its_test(self):
        reach = impact(self.index, ["test/t.c::helper(void)"])
        self.assertEqual({test: r.distance for test, r in reach.items()}, {"test/t.c::first": 1})

    def test_other_code_does_not_see_statics(self):
        index = build(("lib.c", LIB), ("b.c", "void f(void) { hidden(1); }"))
        self.assertNotIn("f(void)", index.referenced_by.get("lib.c::hidden(int)", []))


class MiniTest(unittest.TestCase):
    def setUp(self):
        facts = [parse(p, (MINI / p).read_text(encoding="utf-8")) for p in SOURCES + ["test/test_uart.c"]]
        self.index = Graph().build_index(facts)

    def expected(self, name):
        return json.loads((MINI / "expected" / name).read_text(encoding="utf-8"))

    def test_dictionary(self):
        want = self.expected("test_dict.json")["test_to_entities"]
        for name, entities in want.items():
            with self.subTest(name):
                used = [k for k in used_by(self.index, f"test/test_uart.c::{name}")
                        if not k.startswith(("test_", "test/"))]
                self.assertEqual(used, sorted(entities))

    def test_impact(self):
        for key, found in self.expected("impact.json").items():
            if key != "note":
                with self.subTest(key):
                    got = {test.split("::")[1]: r.distance for test, r in impact(self.index, [key]).items()}
                    self.assertEqual(got, found["tests"])


if __name__ == "__main__":
    unittest.main()
