"""How registers, interrupt handlers and test runs are recognised. These are project conventions."""
from fnmatch import fnmatchcase

ISR_PATTERNS = ("*_IRQHandler",)
ISR_WORDS = {"__interrupt", "__irq", "interrupt"}
REGISTER_BLOCK_FORMS = ("cast",)       # cast: ((T *)ADDR)    address: (&object)
TEST_RUN_MACROS = ("RUN_TEST", "T_RUN")     # Unity, the framework of rtdrive

_PRIMITIVE = {"void", "char", "short", "int", "long", "float", "double", "signed", "unsigned"}


def is_isr(name: str, patterns) -> bool:
    return any(fnmatchcase(name, p) for p in patterns)


def is_register_block(body: list, forms) -> bool:
    """body: the tokens of an object-like macro."""
    words = [t.text for t in body]
    if "address" in forms:
        inner = words[1:-1] if words[:1] == ["("] and words[-1:] == [")"] else words
        if len(inner) == 2 and inner[0] == "&" and body[-2 if inner != words else -1].kind == "ident":
            return True
    if "cast" in forms:
        start = 0
        while start < len(words) and words[start] == "(":
            start += 1
        if start == 0 or ")" not in words[start:]:
            return False
        end = words.index(")", start)
        cast = [w for w in words[start:end] if w not in ("const", "volatile")]
        return (end + 1 < len(words) and len(cast) >= 2 and cast[-1] == "*"
                and "(" not in cast and not set(cast) & _PRIMITIVE)
    return False
