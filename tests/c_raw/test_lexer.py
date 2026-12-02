import unittest

from tsel.modules.code.c_raw.lexer import lex


def texts(source):
    return [t.text for t in lex(source)[0] if t.kind != "directive"]


class LexerTest(unittest.TestCase):
    def test_comments_and_whitespace_are_dropped(self):
        self.assertEqual(texts("a /* x(1) */ + // y\n b"), ["a", "+", "b"])

    def test_strings_and_chars_are_one_token(self):
        self.assertEqual(texts('x = "f(0) /* no */"; c = \'"\';'),
                         ["x", "=", '"f(0) /* no */"', ";", "c", "=", "'\"'", ";"])

    def test_prefixed_literals_and_numbers(self):
        self.assertEqual(texts('L"w" 0x1Fu 1.5e-3f .5'), ['L"w"', "0x1Fu", "1.5e-3f", ".5"])

    def test_longest_punctuator(self):
        self.assertEqual(texts("a->b <<= c ## d ... e++"),
                         ["a", "->", "b", "<<=", "c", "##", "d", "...", "e", "++"])

    def test_line_splicing_joins_tokens_and_directives(self):
        self.assertEqual(texts("ab\\\ncd"), ["abcd"])
        tokens, _ = lex("#define M \\\r\n  115200u\nint x;")
        self.assertEqual(tokens[0].kind, "directive")
        self.assertEqual([t.text for t in tokens[0].sub], ["define", "M", "115200u"])
        self.assertEqual([t.text for t in tokens[1:]], ["int", "x", ";"])

    def test_hash_only_starts_a_directive_at_line_start(self):
        tokens, _ = lex("  # if X\na # b\n")
        self.assertEqual(tokens[0].kind, "directive")
        self.assertEqual([t.text for t in tokens[1:]], ["a", "#", "b"])

    def test_comment_inside_directive_spanning_lines(self):
        tokens, _ = lex("#define A 1 /* one\n two */ + 2\nz")
        self.assertEqual([t.text for t in tokens[0].sub], ["define", "A", "1", "+", "2"])
        self.assertEqual(tokens[1].text, "z")

    def test_paren_adjacent_to_macro_name_is_visible(self):
        tokens, _ = lex("#define F(x) x\n#define G (1)\n")
        self.assertFalse(tokens[0].sub[2].space_before)
        self.assertTrue(tokens[1].sub[2].space_before)

    def test_bad_input_does_not_raise(self):
        for source in ('a "open\nb', "a /* open", "a 'x\n", "\x00\x01 @ `", "#", "\\"):
            tokens, warnings = lex(source)
            self.assertIsInstance(tokens, list)
        self.assertTrue(lex("a /* open")[1])
        self.assertTrue(lex('a "open\nb')[1])


if __name__ == "__main__":
    unittest.main()
