"""Test framework adapters. AdapterContract runs on one sample per adapter."""
import unittest

from tsel.modules.code.c_raw import CRawParser, frameworks
from tsel.modules.code.graph import Graph

# adapter -> (test file, the test names it must find, in order); every test of a sample calls lib()
SAMPLES = {
    "run_macro": ("""
static void a(void) { lib(); }
static void b(void) { lib(); }
static void helper(void) { }
int main(void) { RUN_TEST(a); RUN_TEST(b); return 0; }
""", ["a", "b"]),
    "unity": ("""
TEST_CASE(1)
TEST_CASE(2)
void test_param(int x) { lib(); }
TEST(group, one) { lib(); }
TEST_CASE("starts the timer", "[timer]") { lib(); }
static void helper(void) { }
""", ["test_param", "group.one", "starts the timer"]),
    "ztest": ("""
static void *setup(void) { return 0; }
static void before(void *f) { }
ZTEST_SUITE(s, NULL, setup, before, NULL, NULL);
ZTEST(s, test_a) { lib(); }
ZTEST_USER(s, test_b) { lib(); }
ZTEST_F(s, test_c) { fixture->x = lib(); }
ZTEST_USER_F(s, test_d) { lib(); }
ZTEST_P(s, test_e) { lib(); }
static void helper(void) { }
""", ["s.test_a", "s.test_b", "s.test_c", "s.test_d", "s.test_e"]),
    "cunit": ("""
static void a(void) { lib(); }
static void b(void) { lib(); }
static void c(void) { lib(); }
static void helper(void) { }
static CU_TestInfo table[] = { {"third", c}, CU_TEST_INFO_NULL };
int main(void) {
    CU_ADD_TEST(suite, a);
    CU_add_test(suite, "second", &b);
}
""", ["c", "a", "b"]),
    "check": ("""
START_TEST(test_a)
{
    lib();
}
END_TEST

START_TEST(test_b) { lib(); }
END_TEST

static void helper(void) { }
Suite *make(void) { tcase_add_test(tc, test_a); tcase_add_test(tc, test_b); return 0; }
""", ["test_a", "test_b"]),
    "cmocka": ("""
static int up(void **state) { return 0; }
static void a(void **state) { lib(); }
static void b(void **state) { lib(); }
static void helper(void) { }
int main(void) {
    const struct CMUnitTest tests[] = {
        cmocka_unit_test(a),
        cmocka_unit_test_setup_teardown(b, up, NULL),
    };
    return 0;
}
""", ["a", "b"]),
    "criterion": ("""
Test(s, a) { lib(); }
Test(s, b, .init = setup) { lib(); }
ParameterizedTest(int *p, s, c) { lib(); }
static void helper(void) { }
""", ["s.a", "s.b", "s.c"]),
    "plain": ("""
static void test_a(void) { lib(); }
void test_b(void) { lib(); }
int main(void) { test_a(); test_b(); return 0; }
""", ["test_a", "test_b"]),
}


class AdapterContract(unittest.TestCase):
    def test_every_adapter_has_a_sample(self):
        self.assertEqual(set(SAMPLES), set(frameworks.ADAPTERS))

    def test_each_finds_its_tests_alone_and_the_graph_links_them(self):
        library = CRawParser().parse_file("lib.c", "int lib(void) { return 1; }\n")
        for name, (code, names) in SAMPLES.items():
            with self.subTest(name):
                facts = CRawParser(test_frameworks=[name]).parse_file("test/t.c", code, is_test=True)
                self.assertEqual(facts.warnings, [])
                self.assertEqual([t.name for t in facts.tests], names)
                self.assertEqual([t.id for t in facts.tests], [f"test/t.c::{n}" for n in names])
                self.assertTrue(all(t.file == "test/t.c" and t.uses and t.content_hash for t in facts.tests))
                index = Graph().build_index([library, facts])
                (key,) = [e.key for e in index.entities if e.name == "lib"]
                self.assertEqual(sorted(index.test_map[key]), sorted(t.id for t in facts.tests))

    def test_no_tests_in_a_source_file(self):
        for name, (code, _) in SAMPLES.items():
            with self.subTest(name):
                facts = CRawParser(test_frameworks=[name]).parse_file("a.c", code, is_test=False)
                self.assertEqual(facts.tests, [])

    def test_auto_finds_every_framework_and_no_plain_functions(self):
        for name, (code, names) in SAMPLES.items():
            with self.subTest(name):
                found = CRawParser().parse_file("test/t.c", code, is_test=True).tests
                self.assertEqual([t.name for t in found], [] if name == "plain" else names)

    def test_unknown_adapter(self):
        with self.assertRaises(ValueError):
            CRawParser(test_frameworks=["nose"])


class ZtestTest(unittest.TestCase):
    def test_the_same_name_in_two_files_stays_apart(self):
        code = "ZTEST(s, test_a) { }\n"
        keys = [CRawParser().parse_file(p, code).entities[0].key for p in ("x/main.c", "y/main.c")]
        self.assertEqual(keys, ["x/main.c::s.test_a", "y/main.c::s.test_a"])

    def test_a_test_uses_the_functions_of_its_suite(self):
        uses = CRawParser().parse_file("t.c", SAMPLES["ztest"][0]).tests[0].uses
        self.assertIn("t.c::setup(void)", uses)
        self.assertIn("t.c::before(void*)", uses)
        self.assertFalse([u for u in uses if "helper" in u])


class PlainTest(unittest.TestCase):
    def names(self, code, path="test/t.c", **kw):
        kw.setdefault("test_frameworks", ["auto", "plain"])
        return [t.name for t in CRawParser(**kw).parse_file(path, code, is_test=True).tests]

    def test_every_function_except_main(self):
        code = "void a(void) { }\nstatic void b(void) { }\nint main(void) { }"
        self.assertEqual(self.names(code), ["a", "b"])

    def test_support_functions_are_not_tests(self):
        code = """void setUp(void) { }
void tearDown(void) { }
static void init(void) { }
static void check_value(int x) { }
static int compare(const void *a, const void *b) { return 0; }
void a(void) { init(); check_value(1); qsort(0, 0, 0, compare); }
void again(int n) { if (n) again(n - 1); }
int main(void) { a(); again(1); }"""
        self.assertEqual(self.names(code), ["a", "again"])

    def test_pattern_and_folders(self):
        code = "void test_a(void) { }\nvoid helper(void) { }"
        self.assertEqual(self.names(code, plain_test_pattern="test_*"), ["test_a"])
        self.assertEqual(self.names(code, plain_test_folders=["test/unit"]), [])
        self.assertEqual(self.names(code, "test/unit/t.c", plain_test_folders=["test/unit/"]),
                         ["test_a", "helper"])

    def test_a_program_with_only_main_is_one_test(self):
        self.assertEqual(self.names("int main(void) { return f(); }"), ["main"])

    def test_not_where_a_framework_found_tests(self):
        self.assertEqual(self.names(SAMPLES["run_macro"][0]), ["a", "b"])

    def test_not_in_a_file_of_unknown_role(self):
        found = CRawParser(test_frameworks=["plain"]).parse_file("a.c", "void a(void) { }").tests
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
