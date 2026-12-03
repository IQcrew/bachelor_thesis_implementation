import unittest

from simulate.faults import apply, find_faults

CODE = '''#include <stdio.h>
#define MASK 0x10u
static int table[2] = { 1, 2 };
int f(int a, int b)
{
    /* a < b in a comment */
    const char *s = "a < b";
    if (a < b && a != 0) {
        g(a, b);
        a += 1;
    }
    return a;
}
'''


def faults(lines=None, code=CODE):
    return find_faults(code, lines)


class FindFaults(unittest.TestCase):
    def new_lines(self, line, operator):
        return [f.text.strip() for f in faults({line}) if f.operator == operator]

    def test_comparison_logic_and_constant(self):
        self.assertIn("if (a <= b && a != 0) {", self.new_lines(8, "relational"))
        self.assertIn("if (a < b || a != 0) {", self.new_lines(8, "logical"))
        self.assertIn("if (a < b && a == 0) {", self.new_lines(8, "equality"))
        self.assertIn("if (a < b && a != 1) {", self.new_lines(8, "constant"))

    def test_call_statements(self):
        self.assertEqual(self.new_lines(9, "drop_statement"), [";"])
        self.assertEqual(self.new_lines(9, "swap_arguments"), ["g(b, a);"])

    def test_compound_assignment(self):
        self.assertIn("a -= 1;", self.new_lines(10, "compound"))

    def test_define_value_is_a_target(self):
        self.assertIn("#define MASK 0x11u", self.new_lines(2, "constant"))

    def test_nothing_in_comments_strings_includes_or_outside_functions(self):
        self.assertEqual(faults({1, 3, 6, 7}), [])

    def test_only_the_asked_lines(self):
        self.assertEqual({f.line for f in faults({10})}, {10})
        self.assertGreater(len({f.line for f in faults()}), 2)

    def test_apply_changes_one_line_and_keeps_line_ends(self):
        code = CODE.replace("\n", "\r\n")
        fault = faults({10}, code)[0]
        changed = apply(code, fault).split("\n")
        original = code.split("\n")
        self.assertEqual([i + 1 for i, (a, b) in enumerate(zip(original, changed)) if a != b], [10])
        self.assertTrue(changed[9].endswith("\r"))


if __name__ == "__main__":
    unittest.main()
