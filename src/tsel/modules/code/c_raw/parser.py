"""One C file -> facts: lexer, preprocessor lines, declarations, bodies, keys."""
import hashlib

from ....types import Entity, FileFacts, Mention
from . import patterns
from .bodies import member_type_refs, scan, type_refs
from .declarations import Decl, split
from .directives import MacroDef, preprocess
from .keys import key, signature
from .lexer import lex


class CRawParser:
    name = "c_raw"
    version = "1"

    def __init__(self, isr_patterns=patterns.ISR_PATTERNS,
                 register_block_forms=patterns.REGISTER_BLOCK_FORMS):
        self.isr_patterns = tuple(isr_patterns)
        self.register_block_forms = tuple(register_block_forms)

    @classmethod
    def from_settings(cls, config):
        return cls(config.project.isr_patterns, config.project.register_block_forms)

    def parse_file(self, path: str, content: str) -> FileFacts:
        """Never raises: a bad file gives the facts that could be read and a warning."""
        facts = FileFacts(path)
        definitions: dict[str, dict[str, tuple]] = {}    # key -> hash -> (entity, refs)
        try:
            tokens, facts.warnings = lex(content)
            source = preprocess(tokens)
            facts.warnings += source.warnings
            for macro in source.macros:
                _add(definitions, self._macro(path, macro))
            for variant in source.variants:
                decls, warnings = split(variant)
                facts.warnings += [w for w in warnings if w not in facts.warnings]
                for decl in decls:
                    try:
                        _add(definitions, self._entity(path, decl))
                    except Exception as error:
                        facts.warnings.append(f"{decl.name}: skipped ({type(error).__name__}: {error})")
        except Exception as error:
            facts.warnings.append(f"not parsed ({type(error).__name__}: {error})")
        for found in definitions.values():
            entity, refs = _merge(list(found.values()))
            facts.entities.append(entity)
            facts.mentions += [Mention(entity.key, *ref) for ref in refs]
        return facts

    def _macro(self, path: str, macro: MacroDef) -> tuple[Entity, list]:
        params = macro.params
        refs, indirect = scan(macro.body, set(params or ()))
        words = [macro.name, "()" if params is not None else "", *(params or ()), "",
                 *(t.text for t in macro.body)]
        entity = Entity(
            key=macro.name, name=macro.name, kind="macro", file=path, hash=_hash(words),
            params=None if params is None else len(params) - ("__VA_ARGS__" in params),
            variadic="__VA_ARGS__" in (params or ()), indirect_calls=indirect,
            register_block=params is None
            and patterns.is_register_block(macro.body, self.register_block_forms))
        return entity, refs

    def _entity(self, path: str, decl: Decl) -> tuple[Entity, list]:
        digest = _hash(t.text for t in decl.tokens)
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


def _hash(words) -> str:
    return hashlib.sha256("\0".join(words).encode("utf-8", "surrogatepass")).hexdigest()[:16]


def _add(definitions: dict, found: tuple[Entity, list]) -> None:
    definitions.setdefault(found[0].key, {}).setdefault(found[0].hash, found)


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
