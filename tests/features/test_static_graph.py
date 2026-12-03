import unittest

from tsel import types as t
from tsel.modules.code.c_raw import CRawParser
from tsel.modules.code.graph import Graph
from tsel.modules.features.static_graph import StaticGraph

from .helpers import A, B, C, case, context, row

CODE = """
void base(void) { }
static void inner(void) { base(); }
void left(void) { inner(); }
void right(void) { inner(); extra(); }
void extra(void) { }
void lone(void) { }
"""
MEASURES = ("distance", "tree_size", "max_outdegree", "paths", "interface_paths")


def build(code, tests):
    found = [t.FoundTest(test, test.split("::")[1], test.split("::")[0], uses) for test, uses in tests.items()]
    return Graph().build_index([CRawParser().parse_file("a.c", code), t.FileFacts("test/a.c", tests=found)])


def entity(index, key):
    return next(e for e in index.entities if e.key == key)


class StaticGraphTest(unittest.TestCase):
    def setUp(self):
        self.index = build(CODE, {A: ["left(void)", "right(void)"], B: ["base(void)"], C: ["lone(void)"]})

    def compute(self, *keys, tests=(A, B, C), **kw):
        changed = [entity(self.index, k) for k in keys]
        ctx = context(changed=changed, index=self.index, **kw)
        return StaticGraph().compute(ctx, [case(x) for x in tests])

    def test_columns(self):
        self.assertEqual(self.compute().columns,
                         ["static_path"] + [f"{m}_{s}" for m in MEASURES for s in ("min", "median", "max")])

    def test_one_changed_entity(self):
        found = row(self.compute("base(void)"), A)
        self.assertEqual(found["static_path"], 1.0)
        self.assertEqual(found["distance_min"], 3.0)         # base <- inner <- left <- test
        self.assertEqual(found["tree_size_max"], 3.0)        # inner, left, right
        self.assertEqual(found["max_outdegree_max"], 2.0)    # right, on one shortest path, uses two
        self.assertEqual(found["paths_max"], 2.0)
        self.assertEqual(found["interface_paths_max"], 2.0)

    def test_outdegree_of_any_entity_on_a_shortest_path(self):
        found = row(self.compute("extra(void)"), A)
        self.assertEqual((found["distance_min"], found["max_outdegree_max"]), (2.0, 2.0))   # right uses two

    def test_static_is_not_interface(self):
        found = row(self.compute("a.c::inner(void)"), A)
        self.assertEqual((found["paths_max"], found["interface_paths_max"]), (2.0, 0.0))

    def test_summary_over_the_changed_entities_that_reach_the_test(self):
        table = self.compute("base(void)", "a.c::inner(void)", "extra(void)", "lone(void)")
        found = row(table, A)
        self.assertEqual((found["distance_min"], found["distance_median"], found["distance_max"]),
                         (2.0, 2.0, 3.0))
        direct = row(table, B)                               # only base reaches it
        self.assertEqual((direct["distance_min"], direct["distance_max"]), (1.0, 1.0))

    def test_not_reached(self):
        found = row(self.compute("base(void)"), C)
        self.assertEqual(found.pop("static_path"), 0.0)
        self.assertEqual(set(found.values()), {None})

    def test_nothing_changed(self):
        self.assertEqual(row(self.compute(), A)["static_path"], 0.0)

    def test_no_index_means_all_missing(self):
        table = StaticGraph().compute(context(), [case(A)])
        self.assertEqual(set(table.values[0]), {None})

    def test_removed_entity_is_followed_in_the_old_graph(self):
        old = build("void gone(void) { }\nvoid f(void) { gone(); }", {A: ["f(void)"]})
        new = build("void f(void) { gone(); }", {A: ["f(void)"]})
        ctx = context(changed=[entity(old, "gone(void)")], index=new, old_index=old)
        self.assertEqual(row(StaticGraph().compute(ctx, [case(A)]), A)["distance_min"], 2.0)

    def test_the_changed_code_of_the_test_itself(self):
        own = t.Entity("one(void)", "one", "function", "test/a.c")
        ctx = context(changed=[own], index=self.index)
        table = StaticGraph().compute(ctx, [case(A), case(B)])
        self.assertEqual((row(table, A)["static_path"], row(table, A)["distance_min"]), (1.0, 0.0))
        self.assertEqual(row(table, B)["static_path"], 0.0)

    def test_cycle(self):
        index = build("void base(void) { }\nvoid a(void) { base(); b(); } void b(void) { a(); }",
                      {A: ["b(void)"]})
        ctx = context(changed=[entity(index, "base(void)")], index=index)
        found = row(StaticGraph().compute(ctx, [case(A)]), A)
        self.assertEqual((found["distance_min"], found["paths_max"], found["tree_size_max"]), (3.0, 1.0, 2.0))


if __name__ == "__main__":
    unittest.main()
