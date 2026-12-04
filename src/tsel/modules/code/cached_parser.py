"""SourceParser around another one: the facts of a file are computed once and kept in the cache,
under its path, content, the parser's version and the parser's settings. It carries the name and
version of the parser it wraps."""
import json

from ...hashing import cache_key, content_hash
from ...ports.code import SourceParser
from ...ports.store import CacheStore
from ...serialize import from_dict, to_dict
from ...types import FileFacts


class CachedParser:
    def __init__(self, parser: SourceParser, cache: CacheStore, settings: dict):
        self.parser, self.cache, self.settings = parser, cache, settings
        self.name, self.version = parser.name, parser.version

    def parse_file(self, path: str, content: str, is_test: bool | None = None) -> FileFacts:
        digest = content_hash(content.encode("utf-8", "surrogatepass"))
        key = "facts:" + cache_key(digest, f"{self.name}@{self.version}", {**self.settings, "path": path, "is_test": is_test})
        kept = self.cache.get(key)
        if kept is not None:
            try:
                return from_dict(FileFacts, json.loads(kept))
            except ValueError:
                pass                            # a damaged entry: parse again
        facts = self.parser.parse_file(path, content, is_test)
        self.cache.put(key, json.dumps(to_dict(facts)).encode("utf-8"))
        return facts
