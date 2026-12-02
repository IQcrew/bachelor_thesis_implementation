import unittest

from tsel.modules.code.c_raw.directives import preprocess
from tsel.modules.code.c_raw.lexer import lex


def run(source):
    return preprocess(lex(source)[0])


def code(variant):
    return " ".join(t.text for t in variant if t.kind != "cond")


class DirectivesTest(unittest.TestCase):
    def test_complete_branches_are_all_kept_in_one_variant(self):
        result = run("#if A\nint a;\n#elif B\nint b;\n#else\nint c;\n#endif\n")
        self.assertEqual([code(v) for v in result.variants], ["int a ; int b ; int c ;"])

    def test_if_zero_is_skipped_but_its_else_is_kept(self):
        result = run("#if 0\nint a;\n#define DEAD 1\n#else\nint b;\n#endif\n")
        self.assertEqual(code(result.variants[0]), "int b ;")
        self.assertEqual(result.macros, [])

    def test_incomplete_branches_give_one_variant_each(self):
        result = run("#ifdef T\nint f(int a) {\n#else\nint f(void) {\n#endif\nreturn 0; }\n")
        self.assertEqual([code(v) for v in result.variants],
                         ["int f ( int a ) { return 0 ; }", "int f ( void ) { return 0 ; }"])

    def test_missing_else_of_an_incomplete_branch_is_an_empty_variant(self):
        result = run("x = a\n#ifdef T\n + b\n#endif\n;")
        self.assertEqual([code(v) for v in result.variants], ["x = a + b ;", "x = a ;"])

    def test_cplusplus_guard_is_dropped(self):
        result = run('#ifdef __cplusplus\nextern "C" {\n#endif\nint a;\n'
                     "#ifdef __cplusplus\n}\n#endif\n")
        self.assertEqual([code(v) for v in result.variants], ["int a ;"])

    def test_conditions_stay_as_markers(self):
        a = run("{\n#if X\na();\n#endif\n}").variants[0]
        b = run("{\n#if Y\na();\n#endif\n}").variants[0]
        self.assertNotEqual([t.text for t in a], [t.text for t in b])

    def test_macros_are_recorded(self):
        result = run("#define A 1\n#define F(x, y) ((x) ## y)\n#define V(...) f(__VA_ARGS__)\n"
                     "#ifdef Q\n#define A 2\n#endif\n")
        self.assertEqual([(m.name, m.params) for m in result.macros],
                         [("A", None), ("F", ["x", "y"]), ("V", ["__VA_ARGS__"]), ("A", None)])
        self.assertEqual(" ".join(t.text for t in result.macros[1].body), "( ( x ) ## y )")

    def test_include_guard_is_not_a_macro(self):
        result = run("#ifndef X_H\n#define X_H\n#define KEPT\nint a;\n#endif\n")
        self.assertEqual([m.name for m in result.macros], ["KEPT"])

    def test_unbalanced_conditionals_warn_and_keep_the_code(self):
        for source in ("#endif\nint a;", "#if A\nint a;", "#else\n"):
            self.assertTrue(run(source).warnings, source)
        self.assertEqual(code(run("#if A\nint a;").variants[0]), "int a ;")


if __name__ == "__main__":
    unittest.main()
