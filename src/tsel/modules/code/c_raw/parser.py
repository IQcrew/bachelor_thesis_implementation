"""One C file -> facts: lexer, preprocessor lines, declarations, bodies, keys, test cases."""
import hashlib

from ....types import Entity, FileFacts, FoundTest, Mention
from . import frameworks, patterns
from .bodies import Ref, member_type_refs, scan, type_refs
from .declarations import Decl, split
from .directives import MacroDef, preprocess
from .discovery import reached
from .keys import key, signature
from .lexer import lex


class CRawParser:
    name = "c_raw"
    version = "4"

    def __init__(self, isr_patterns=patterns.ISR_PATTERNS,
                 register_block_forms=patterns.REGISTER_BLOCK_FORMS,
                 test_run_macros=patterns.TEST_RUN_MACROS, test_frameworks=("auto",),
                 plain_test_pattern="*", plain_test_folders=()):
        self.isr_patterns = tuple(isr_patterns)
        self.register_block_forms = tuple(register_block_forms)
        self.adapters = frameworks.create(test_frameworks, test_run_macros,
                                          plain_test_pattern, plain_test_folders)

    @classmethod
    def from_settings(cls, config):
        project = config.project
        return cls(project.isr_patterns, project.register_block_forms, project.test_run_macros,
                   project.test_frameworks, project.plain_test_pattern, project.plain_test_folders)

    def parse_file(self, path: str, content: str, is_test: bool | None = None) -> FileFacts:
        """Never raises: a bad file gives the facts that could be read and a warning.
        is_test: whether the file list calls it a test file; None = not known. No test cases are
        looked for in a source file; "plain" needs a file known to be a test file."""
        facts = FileFacts(path)
        definitions: dict[str, dict[str, tuple]] = {}    # key -> hash -> (entity, refs)
        cases: dict[str, frameworks.Case] = {}           # test name -> case, in order
        plain: dict[str, frameworks.Case] = {}           # used if no framework found one
        noise = {word for adapter in self.adapters for word in adapter.noise}
        try:
            tokens, facts.warnings = lex(content)
            source = preprocess(tokens)
            facts.warnings += source.warnings
            for macro in source.macros:
                _add(definitions, self._macro(path, macro))
            for variant in source.variants:
                if noise:
                    variant = [t for t in variant if t.text not in noise]
                decls, warnings = split(variant)
                facts.warnings += [w for w in warnings if w not in facts.warnings]
                for decl in decls:
                    self._name_test(decl)
                if is_test is not False:
                    unit = frameworks.Unit(path, [t for t in variant if t.kind != "cond"], decls)
                    for adapter in self.adapters:
                        if adapter.name != "plain":
                            for case in adapter.cases(unit):
                                cases.setdefault(case.name, case)
                        elif is_test:
                            plain.update({case.name: case for case in adapter.cases(unit)})
                for decl in decls:
                    try:
                        entity, refs = self._entity(path, decl)
                        under = (name for token in decl.tokens for name in token.under)
                        _add(definitions, (entity, refs + _flags(under, {entity.name})))
                    except Exception as error:
                        facts.warnings.append(f"{decl.name}: skipped ({type(error).__name__}: {error})")
        except Exception as error:
            facts.warnings.append(f"not parsed ({type(error).__name__}: {error})")
        for found in definitions.values():
            entity, refs = _merge(list(found.values()))
            facts.entities.append(entity)
            facts.mentions += [Mention(entity.key, *ref) for ref in refs]
        _add_tests(facts, list((cases or plain).values()))
        return facts

    def _name_test(self, decl: Decl) -> None:
        """A definition such as ZTEST(suite, name) { } is a function called after the test, seen
        by its file only: other files may hold the same name."""
        if decl.what != "function":
            return
        arguments = ["".join(t.text for t in p) for p in decl.params]
        for adapter in self.adapters:
            name = adapter.definition(decl.name, arguments)
            if name:
                decl.macro, decl.name, decl.static = decl.name, name, True
                return

    def _macro(self, path: str, macro: MacroDef) -> tuple[Entity, list]:
        params = macro.params
        refs, indirect = scan(macro.body, set(params or ()))
        refs += _flags(macro.under, {macro.name, *(params or ())})
        words = [macro.name, "()" if params is not None else "", *(params or ()), "",
                 *(t.text for t in macro.body)]
        entity = Entity(
            key=macro.name, name=macro.name, kind="macro", file=path, hash=_hash(words),
            params=None if params is None else len(params) - ("__VA_ARGS__" in params),
            variadic="__VA_ARGS__" in (params or ()), indirect_calls=indirect,
            register_block=params is None
            and patterns.is_register_block(macro.body, self.register_block_forms))
        return entity, refs

    def _test(self, path: str, decl: Decl, digest: str) -> tuple[Entity, list]:
        arguments = {t.text for p in decl.params for t in p if t.kind == "ident"}
        refs = type_refs(decl.head, {decl.name}) + [Ref(decl.macro, "type")]
        for part in decl.params:
            if len(part) > 1:                       # a declared parameter, not just a name
                refs += type_refs(part, {part[-1].text})
        if decl.macro.startswith("ZTEST") and decl.macro.endswith("_F"):
            refs.append(Ref(f"{decl.name.split('.')[0]}_fixture", "type"))
        used, indirect = scan(decl.code, arguments)
        return Entity(key=f"{path}::{decl.name}", name=decl.name, kind="function", file=path,
                      hash=digest, static=True, indirect_calls=indirect), refs + used

    def _entity(self, path: str, decl: Decl) -> tuple[Entity, list]:
        digest = _hash(t.text for t in decl.tokens)
        if decl.macro:
            return self._test(path, decl, digest)
        if decl.what == "function":
            text, names, count, variadic = signature(decl.params)
            refs = type_refs(decl.head, {decl.name} | names)
            for param in decl.params:
                refs += type_refs(param, names)
            used, indirect = scan(decl.code, names)
            isr = decl.interrupt or patterns.is_isr(decl.name, self.isr_patterns)
            return Entity(
                key=key(decl.name, path, decl.static, text), name=decl.name,
                kind="isr" if isr else "function", file=path, hash=digest, static=decl.static,
                params=count, variadic=variadic, indirect_calls=indirect), refs + used
        if decl.what == "invocation":
            refs, indirect = scan(decl.code)
            arguments = ",".join("".join(t.text for t in p) for p in decl.params)
            return Entity(
                key=f"{path}::{decl.name}({arguments})", name=decl.name, kind="macro_invocation",
                file=path, hash=digest, static=True, indirect_calls=indirect), refs
        if decl.what == "type" and any(t.text == "{" for t in decl.head) and not decl.constants:
            refs = member_type_refs(decl.head)
        else:
            refs = type_refs(decl.head, {decl.name})
        used, indirect = scan(decl.code)
        return Entity(
            key=key(decl.name, path, decl.static), name=decl.name, kind=decl.what, file=path,
            hash=digest, static=decl.static, constants=decl.constants,
            indirect_calls=indirect), refs + used


def _add_tests(facts: FileFacts, cases) -> None:
    """A test uses the definitions of this file that it runs; what they use outside the file is in
    their mentions, which the CodeIndexer links."""
    by_name: dict[str, list[str]] = {}
    for entity in facts.entities:
        by_name.setdefault(entity.name, []).append(entity.key)
    names_in: dict[str, list[str]] = {}
    for mention in facts.mentions:
        names_in.setdefault(mention.source, []).append(mention.name)
    hashes = {e.key: e.hash for e in facts.entities}
    for case in cases:
        name = case.name
        uses = sorted({key for used in (case.runs, *case.also) for key in reached(used, by_name, names_in)})
        digest = _hash(f"{key}:{hashes[key]}" for key in uses) if uses else ""
        if not uses:
            facts.warnings.append(f"test {name}: not defined in this file")
        facts.tests.append(FoundTest(f"{facts.path}::{name}", name, facts.path, uses or [case.runs], digest))


def _flags(names, skip: set[str]) -> list[Ref]:
    """The conditions an entity stands under, as references. "type": a macro or an enum constant."""
    return [Ref(name, "type") for name in dict.fromkeys(names) if name not in skip]


def _hash(words) -> str:
    return hashlib.sha256("\0".join(words).encode("utf-8", "surrogatepass")).hexdigest()[:16]


def _add(definitions: dict, found: tuple[Entity, list]) -> None:
    entity, refs = found
    same = definitions.setdefault(entity.key, {}).setdefault(entity.hash, found)
    if same is not found:
        same[1].extend(refs)            # the same text again, maybe under other conditions


def _merge(found: list[tuple[Entity, list]]) -> tuple[Entity, list]:
    """Several definitions of one key (other #if branches): all of them count."""
    first, refs = found[0]
    if len(found) > 1:
        first.hash = _hash(sorted(e.hash for e, _ in found))
        for other, more in found[1:]:
            refs = refs + more
            first.indirect_calls += other.indirect_calls
            first.constants += [c for c in other.constants if c not in first.constants]
            first.register_block |= other.register_block
            first.variadic |= other.variadic
            if first.params != other.params:
                first.params = None
    return first, list(dict.fromkeys(refs))
