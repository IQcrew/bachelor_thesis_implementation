import unittest

from tsel.modules.code.c_raw.declarations import split
from tsel.modules.code.c_raw.directives import preprocess
from tsel.modules.code.c_raw.lexer import lex


def decls(source):
    found = split(preprocess(lex(source)[0]).variants[0])[0]
    return [(d.what, d.name) for d in found]


class DeclarationsTest(unittest.TestCase):
    def test_function_definitions_and_prototypes(self):
        self.assertEqual(decls("void a(void); static int *b(int x) { return 0; }"),
                         [("function", "b")])

    def test_function_head_wrapped_in_macros_and_attributes(self):
        self.assertEqual(decls("CJSON_PUBLIC(const char *) get(void) { }\n"
                               "static void * CJSON_CDECL alloc(size_t n) { }\n"
                               "void h(void) __attribute__((interrupt)) { }\n"
                               "CJSON_PUBLIC(void) proto(void);"),
                         [("function", "get"), ("function", "alloc"), ("function", "h")])

    def test_variables(self):
        self.assertEqual(decls("static int a, b[2] = {1, 2}, *c = &a; extern int d; extern int e = 1;"),
                         [("variable", "a"), ("variable", "b"), ("variable", "c"), ("variable", "e")])

    def test_function_pointers(self):
        self.assertEqual(decls("void (*cb)(void) = f; static int (*table[4])(int) = { f };\n"
                               "typedef void (*handler_t)(void);\n"
                               "void *(CJSON_CDECL *alloc_fn)(size_t sz);"),
                         [("variable", "cb"), ("variable", "table"), ("type", "handler_t"),
                          ("variable", "alloc_fn")])

    def test_types(self):
        self.assertEqual(decls("typedef struct node { struct node *next; } node_t;\n"
                               "typedef struct cJSON { int x; } cJSON;\n"
                               "struct s { int a; }; struct fwd;\n"
                               "enum { RED, GREEN = 2 };\n"
                               "typedef unsigned int u32, *pu32;"),
                         [("type", "node"), ("type", "node_t"), ("type", "cJSON"), ("type", "s"),
                          ("type", "enum{RED}"), ("type", "u32"), ("type", "pu32")])

    def test_type_and_variable_in_one_declaration(self):
        self.assertEqual(decls("static struct pos { int x; } origin = { 0 };"),
                         [("type", "pos"), ("variable", "origin")])

    def test_file_level_macro_calls(self):
        self.assertEqual(decls("DECLARE(ticks); REGISTER(a, b)\nstatic int x;\n"
                               "ISR(TIMER_vect) { x = 1; }"),
                         [("invocation", "DECLARE"), ("invocation", "REGISTER"),
                          ("variable", "x"), ("function", "ISR")])

    def test_extern_c_is_transparent(self):
        self.assertEqual(decls('extern "C" { void a(void) { } }'), [("function", "a")])

    def test_bad_code_warns_and_keeps_what_it_can(self):
        found, warnings = split(preprocess(lex("int ok; } void f(void) { if (1) {")[0]).variants[0])
        self.assertEqual([d.name for d in found], ["ok", "f"])
        self.assertTrue(warnings)
        for junk in ("{{{{", ")))) ;", "= = ;", "typedef ;", "struct { ", "((((", "int f( {"):
            split(preprocess(lex(junk)[0]).variants[0])


if __name__ == "__main__":
    unittest.main()
