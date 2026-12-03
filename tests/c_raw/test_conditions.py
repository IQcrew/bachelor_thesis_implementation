"""What stands inside an #if block depends on the macros of its condition."""
import unittest

from tsel.modules.code.c_raw import CRawParser
from tsel.modules.code.graph import Graph


def facts(source, path="a.c"):
    return CRawParser().parse_file(path, source)


def flags(source):
    """(user, flag) pairs of the graph."""
    index = Graph().build_index([facts(source)])
    return {(r.source, r.target) for r in index.references if r.kind == "uses_macro"}


class ConditionsTest(unittest.TestCase):
    def test_entities_wrapped_in_a_block(self):
        source = ("#define USE_X 1\n#ifdef USE_X\nvoid f(void) { }\nint v;\n"
                  "typedef int t;\n#define M 2\n#endif\nvoid g(void) { }\n")
        self.assertEqual(flags(source), {(key, "USE_X") for key in ("f(void)", "v", "t", "M")})

    def test_every_form_of_condition(self):
        for condition in ("#ifndef A", "#if A", "#if defined(A)", "#if !defined A && 1"):
            with self.subTest(condition):
                self.assertEqual(flags(f"#define A 1\n{condition}\nvoid f(void) {{ }}\n#endif\n"),
                                 {("f(void)", "A")})

    def test_later_branches_depend_on_the_earlier_conditions_too(self):
        source = ("#define A 1\n#define B 1\n#if A\nvoid f(void) { }\n#elif B\nvoid g(void) { }\n"
                  "#else\nvoid h(void) { }\n#endif\n")
        self.assertEqual(flags(source), {("f(void)", "A"), ("g(void)", "A"), ("g(void)", "B"),
                                         ("h(void)", "A"), ("h(void)", "B")})

    def test_nested_blocks(self):
        source = ("#define A 1\n#define B 1\n#if A\n#if B\nvoid f(void) { }\n#endif\n#endif\n")
        self.assertEqual(flags(source), {("f(void)", "A"), ("f(void)", "B")})

    def test_part_of_an_entity_in_a_block(self):
        source = ("#define A 1\n#define B 1\ntypedef struct {\n#if A\nint x;\n#endif\n} s_t;\n"
                  "int table[] = {\n#if B\n1,\n#endif\n0};\n")
        self.assertEqual(flags(source), {("s_t", "A"), ("table", "B")})

    def test_identical_definitions_in_two_blocks_keep_both_conditions(self):
        source = ("#define A 1\n#define B 1\n#if A\nvoid f(void) { }\n#endif\n"
                  "#if B\nvoid f(void) { }\n#endif\n#if A\n#define M 1\n#endif\n"
                  "#if B\n#define M 1\n#endif\n")
        self.assertEqual(flags(source), {("f(void)", "A"), ("f(void)", "B"), ("M", "A"), ("M", "B")})

    def test_branches_that_are_fragments(self):
        source = ("#define T 1\n#ifdef T\nint f(int a) {\n#else\nint f(void) {\n#endif\n"
                  "return 0; }\n")
        self.assertEqual(flags(source), {("f(int)", "T"), ("f(void)", "T")})

    def test_include_guard_is_not_a_flag(self):
        found = facts("#ifndef X_H\n#define X_H\n#define N 1\nstatic int v;\n#endif\n", "x.h")
        self.assertNotIn("X_H", {m.name for m in found.mentions})

    def test_a_default_value_does_not_depend_on_itself(self):
        found = facts("int a;\n#ifndef SIZE\n#define SIZE 4\n#endif\n")
        self.assertNotIn("SIZE", {m.name for m in found.mentions})

    def test_the_condition_is_not_part_of_what_follows_the_block(self):
        source = "#define A 1\n#if A\nint x;\n#endif\nvoid f(void) { }\n"
        self.assertEqual(flags(source), {("x", "A")})


if __name__ == "__main__":
    unittest.main()
