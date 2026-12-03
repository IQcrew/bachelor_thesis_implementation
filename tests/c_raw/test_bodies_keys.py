"""Bodies (references) and keys, through the parser."""
import unittest

from tsel.modules.code.c_raw import CRawParser


def facts(source, path="a.c", **settings):
    return CRawParser(**settings).parse_file(path, source)


def entity(source, key, **settings):
    found = {e.key: e for e in facts(source, **settings).entities}
    return found[key]


def mentions(source, key, **settings):
    return [m for m in facts(source, **settings).mentions if m.source == key]


def refs(source, key="f(void)"):
    return {(r.name, r.usage, r.args, r.member) for r in mentions(source, key)}


def keys(source):
    return [e.key for e in facts(source).entities]


class KeysTest(unittest.TestCase):
    def test_parameter_names_and_top_level_const_are_ignored(self):
        self.assertEqual(keys("void f(const int a, const char * const s, int const *p) { }"),
                         ["f(int,const char*,int const*)"])

    def test_arrays_equal_pointers(self):
        self.assertEqual(keys("void f(int a[], char *b[4], int m[2][3]) { }"),
                         ["f(int*,char**,int(*)[3])"])

    def test_empty_and_void_parameters(self):
        self.assertEqual(keys("void f() { } void g(void) { }"), ["f(void)", "g(void)"])

    def test_unnamed_function_pointer_and_variadic(self):
        self.assertEqual(keys("void f(void (*cb)(int x), struct s *, unsigned long, ...) { }"),
                         ["f(void(*)(int),struct s*,unsigned long,...)"])

    def test_static_gets_the_file(self):
        self.assertEqual(keys("static int x; static void f(void) { } int y;"),
                         ["a.c::x", "a.c::f(void)", "y"])

    def test_isr_patterns_and_attributes(self):
        source = "void X_IRQHandler(void) { } void gpio_isr(void) { } __interrupt void t(void) { }"
        kinds = [e.kind for e in facts(source).entities]
        self.assertEqual(kinds, ["isr", "function", "isr"])
        kinds = [e.kind for e in facts(source, isr_patterns=["*_isr"]).entities]
        self.assertEqual(kinds, ["function", "isr", "isr"])


class BodiesTest(unittest.TestCase):
    def test_calls_with_argument_count(self):
        self.assertEqual(refs("void f(void) { g(); h(1, (2, 3), k(4, 5)); }"),
                         {("g", "call", 0, None), ("h", "call", 3, None), ("k", "call", 2, None)})

    def test_reads_writes_and_addresses(self):
        self.assertEqual(
            refs("void f(void) { a = b; c += 1; d++; --e; g[h] = 0; use(&i); j == 1; }")
            - {("use", "call", 1, None)},
            {("a", "write", None, None), ("b", "read", None, None), ("c", "read", None, None),
             ("c", "write", None, None), ("d", "read", None, None), ("d", "write", None, None),
             ("e", "read", None, None), ("e", "write", None, None), ("g", "write", None, None),
             ("h", "read", None, None), ("i", "address", None, None), ("j", "read", None, None)})

    def test_member_access(self):
        self.assertEqual(
            refs("void f(void) { P->CTRL |= 1; x = PIT0->CH[i].TCTRL; use(&G->PDDR); s.a.b = 0; }")
            - {("use", "call", 1, None), ("x", "write", None, None), ("i", "read", None, None)},
            {("P", "read", None, "CTRL"), ("P", "write", None, "CTRL"),
             ("PIT0", "read", None, "CH.TCTRL"), ("G", "address", None, "PDDR"),
             ("s", "write", None, "a.b")})

    def test_parameters_and_locals_are_not_references(self):
        source = ("void f(int p, char *q) { int a = 0, *b = NULL; size_t n; node_t *c; "
                  "for (int i = 0; i < p; i++) { a = i + n; b = c; q = 0; } }")
        names = {r.name for r in mentions(source, "f(int,char*)")}
        self.assertEqual(names, {"NULL", "size_t", "node_t"})

    def test_casts_sizeof_labels_and_keywords(self):
        found = refs("void f(void) { again: x = (T *)sizeof(U); if (x) goto again; return; }")
        self.assertEqual({name for name, *_ in found}, {"x", "T", "U"})

    def test_call_through_pointer_member_is_counted(self):
        e = entity("void f(void) { hooks.alloc(1); table[0](2); (*fp)(3); }", "f(void)")
        self.assertEqual(e.indirect_calls, 3)

    def test_macro_bodies(self):
        found = mentions("#define M(u) ((u)->CTRL |= BIT(1) | t_##u)\n", "M")
        self.assertEqual({(r.name, r.usage, r.args) for r in found}, {("BIT", "call", 1)})

    def test_register_block_macros_are_marked(self):
        source = ("#define A ((T *)0x1000u)\n#define B (&rtd_b)\n#define C ((int)4)\n"
                  "#define D ((volatile struct t * const)BASE)\n")
        self.assertEqual([e.register_block for e in facts(source).entities],
                         [True, False, False, True])
        found = facts(source, register_block_forms=["cast", "address"]).entities
        self.assertEqual([e.register_block for e in found], [True, True, False, True])


    def test_member_names_of_a_type_are_not_references(self):
        found = mentions("struct s { T a; U *b, c[N]; int (*cb)(V); W d : 3; };", "s")
        self.assertEqual({r.name for r in found}, {"T", "U", "N", "V", "W"})


    def test_compiler_attributes_are_not_references(self):
        m = mentions('#define P(t) __declspec(dllexport) t __attribute__((visibility("x"))) S\n', "P")
        self.assertEqual({r.name for r in m}, {"S"})

    def test_words_after_the_function_head(self):
        found = facts("void f(void) NORETURN { g(); }\nvoid t(void) interrupt 1 { }\nint x;")
        self.assertEqual([(e.key, e.kind) for e in found.entities],
                         [("f(void)", "function"), ("t(void)", "isr"), ("x", "variable")])
        self.assertEqual(found.warnings, [])

    def test_block_that_is_not_understood_warns_and_spares_the_rest(self):
        found = facts("what is { g(); }\nint x;")
        self.assertEqual([e.key for e in found.entities], ["x"])
        self.assertTrue(found.warnings)


class HashTest(unittest.TestCase):
    def hashes(self, source):
        return {e.key: e.hash for e in facts(source).entities}

    def test_spaces_comments_and_position_do_not_matter(self):
        a = self.hashes("void f(void) { x = 1; }")
        b = self.hashes("\n\n/* c */ void  f(void)\n{ x=1; /* d */ }")
        self.assertEqual(a, b)

    def test_body_change_changes_only_that_entity(self):
        a = self.hashes("void f(void) { x = 1; } void g(void) { }")
        b = self.hashes("void f(void) { x = 2; } void g(void) { }")
        self.assertNotEqual(a["f(void)"], b["f(void)"])
        self.assertEqual(a["g(void)"], b["g(void)"])

    def test_condition_inside_a_body_counts(self):
        a = self.hashes("void f(void) {\n#ifdef A\nx = 1;\n#endif\n}")
        b = self.hashes("void f(void) {\n#ifdef B\nx = 1;\n#endif\n}")
        self.assertNotEqual(a, b)

    def test_same_key_in_two_branches_is_one_entity(self):
        found = facts("#ifdef A\nvoid f(void) { g(); }\n#else\nvoid f(void) { h(); }\n#endif\n")
        self.assertEqual([e.key for e in found.entities], ["f(void)"])
        self.assertEqual({m.name for m in found.mentions}, {"g", "h", "A"})

    def test_macro_hash(self):
        a = self.hashes("#define N 1\n")
        self.assertEqual(a, self.hashes("#define   N   1  // one\n"))
        self.assertNotEqual(a, self.hashes("#define N 2\n"))
        self.assertNotEqual(a, self.hashes("#define N(x) 1\n"))


class RobustnessTest(unittest.TestCase):
    def test_bad_files_never_raise(self):
        for source in ("", "{", "}", "void f(", "void f(void) {", "#define", "#if\n#if\n", '"',
                       "/*", "int x = {", "typedef struct {", ")(" * 200, "{" * 5000,
                       "\x00\xff�" * 50, "#define A(", "f(void) { a->; b.; c[ }"):
            result = facts(source)
            self.assertEqual(result.path, "a.c")

    def test_internal_error_becomes_a_warning(self):
        result = CRawParser().parse_file("a.c", None)
        self.assertEqual(result.entities, [])
        self.assertTrue(result.warnings)


if __name__ == "__main__":
    unittest.main()
