import unittest

from tsel import types as t
from tsel.modules.code.patch import changed_lines, without_comment_lines, without_cosmetic_groups
from tsel.modules.features.change_shape import ChangeShape

from .helpers import A, B, case, context, row

PATCH = """diff --git a/src/motor.c b/src/motor.c
--- a/src/motor.c
+++ b/src/motor.c
@@ -1,4 +1,4 @@
 void motor_fault(void)
 {
-    /* the loop switches the outputs off */
-    pwm_output_enable(false);
+    // nothing to do here
 }
"""


def diff(patch=PATCH, path="src/motor.c"):
    return t.Diff("x", "y", [t.FileDiff(path, "modified", patch=patch)])


def patch(removed, added):
    return "@@ -1 +1 @@\n" + "".join(f"-{x}\n" for x in removed) + "".join(f"+{x}\n" for x in added)


class PatchTest(unittest.TestCase):
    def test_headers_comments_and_blank_lines_are_no_changed_code(self):
        self.assertEqual(changed_lines(PATCH), (["    pwm_output_enable(false);"], []))

    def test_code_that_starts_with_a_star_stays(self):
        self.assertEqual(changed_lines(patch(["* p = 0;", " * a note", " */"], ["*p = 1; /* why */"])),
                         (["* p = 0;"], ["*p = 1; /* why */"]))

    def test_comment_lines_are_taken_out_of_the_text(self):
        text = without_comment_lines(PATCH)
        self.assertNotIn("switches the outputs off", text)
        self.assertNotIn("nothing to do here", text)
        self.assertIn("-    pwm_output_enable(false);", text)
        self.assertIn(" void motor_fault(void)", text)       # context stays


class ChangeShapeTest(unittest.TestCase):
    def compute(self, found=None, changed=()):
        ctx = context(changed=list(changed))
        ctx.diff = found or diff()
        table = ChangeShape().compute(ctx, [case(A), case(B)])
        self.assertEqual(row(table, A), row(table, B))      # a property of the change
        return row(table, A)

    def test_every_column_has_the_prefix(self):
        self.assertTrue(all(name.startswith("chg_") for name in self.compute()))

    def test_sizes(self):
        found = self.compute()
        self.assertEqual((found["chg_lines_removed"], found["chg_lines_added"]), (1, 0))
        self.assertEqual((found["chg_files"], found["chg_directories"]), (1, 1))

    def test_entities_by_kind_and_visibility(self):
        changed = [t.Entity("f", "f", "function", "a.c"), t.Entity("g", "g", "function", "a.c", static=True),
                   t.Entity("M", "M", "macro", "a.h"), t.Entity("h", "h", "isr", "a.c")]
        found = self.compute(changed=changed)
        self.assertEqual([found[f"chg_{k}"] for k in ("function", "macro", "variable", "type", "isr")],
                         [2, 1, 0, 0, 1])
        self.assertEqual((found["chg_public"], found["chg_static"]), (1, 1))

    def kinds(self, removed, added):
        found = self.compute(diff(patch(removed, added)))
        return {k for k in ("condition", "constant", "operator", "call_or_return") if found[f"chg_edits_{k}"]}

    def test_what_was_edited(self):
        self.assertEqual(self.kinds(["if (a)"], ["if (b)"]), {"condition"})
        self.assertEqual(self.kinds(["x = 10;"], ["x = 11;"]), {"constant"})
        self.assertEqual(self.kinds(["x = a + b;"], ["x = a - b;"]), {"operator"})
        self.assertEqual(self.kinds([], ["return x;"]), {"call_or_return"})
        self.assertEqual(self.kinds(["stop();"], []), {"call_or_return"})
        self.assertEqual(self.kinds(["int a;"], ["int b;"]), set())


if __name__ == "__main__":
    unittest.main()


class CosmeticTest(unittest.TestCase):
    def test_parentheses_around_a_whole_expression_are_cosmetic(self):
        for removed, added in [("return RTD_OK;", "return (RTD_OK);"),
                               ("if (a < b) {", "if ((a < b)) {"),
                               ("x = q15_sat(y);", "x = (q15_sat(y));"),
                               ("x   = 1;", "x = 1; /* one */")]:
            with self.subTest(removed=removed):
                self.assertEqual(without_cosmetic_groups(patch([removed], [added])), "")

    def test_changes_of_meaning_stay(self):
        for removed, added in [("x = (a + b) * c;", "x = a + (b * c);"),
                               ("x = a - 1u;", "x = a - 0u;"),
                               ("value = NULL;", ";"),
                               ("f(a);", "f((a), b);"),
                               ("y = (int)x;", "y = x;"),
                               ("#define HALF 16385", "#define HALF 16384")]:
            with self.subTest(removed=removed):
                self.assertIn("+" + added, without_cosmetic_groups(patch([removed], [added])))

    def test_real_change_next_to_cosmetic_one(self):
        text = ("@@ -1,5 +1,5 @@\n a;\n-return 1;\n+return (1);\n b;\n-x -= 1;\n+x += 1;\n c;\n")
        self.assertEqual(without_cosmetic_groups(text),
                         "@@ -1,5 +1,5 @@\n a;\n b;\n-x -= 1;\n+x += 1;\n c;\n")

    def test_hunk_without_change_is_dropped(self):
        text = "diff --git a/a.c b/a.c\n--- a/a.c\n+++ b/a.c\n@@ -1 +1 @@\n-return 1;\n+return (1);\n"
        self.assertEqual(without_cosmetic_groups(text), "diff --git a/a.c b/a.c\n--- a/a.c\n+++ b/a.c")
