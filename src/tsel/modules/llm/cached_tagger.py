"""Tagger around another one: the same question is answered from the cache, so the language model
is asked once per change and per test. It carries the name and version of the tagger it wraps."""
import json

from ...hashing import cache_key, content_hash
from ...ports.llm import Tagger
from ...ports.store import CacheStore
from ...serialize import from_dict, to_dict
from ...types import ChangeLabels, ChangeTags, Diff, TagSet, TestCase, TestTags


class CachedTagger:
    def __init__(self, tagger: Tagger, cache: CacheStore, settings: dict):
        """settings: what else decides the answer, e.g. the model."""
        self.tagger, self.cache, self.settings = tagger, cache, settings
        self.name, self.version = tagger.name, tagger.version

    def tag_change(self, diff: Diff, tagset: TagSet, impact: list[str] | None = None) -> ChangeTags:
        question = [[f.path, f.old_path, f.status, f.patch] for f in diff.files] + [impact or []]
        return self._answer(ChangeTags, question, tagset,
                            lambda: self.tagger.tag_change(diff, tagset, impact))

    def classify_change(self, diff: Diff) -> ChangeLabels:
        question = [[f.path, f.old_path, f.status, f.patch] for f in diff.files]
        return self._answer(ChangeLabels, question, TagSet(), lambda: self.tagger.classify_change(diff))

    def tag_test(self, test: TestCase, source: str, tagset: TagSet) -> TestTags:
        question = [test.name, test.file, source]
        return self._answer(TestTags, question, tagset,
                            lambda: self.tagger.tag_test(test, source, tagset))

    def _answer(self, kind, question: list, tagset: TagSet, ask):
        digest = content_hash(json.dumps([kind.__name__, question]).encode("utf-8"))
        key = "tags:" + cache_key(digest, f"{self.name}@{self.version}",
                                  {**self.settings, "tagset": to_dict(tagset)})
        kept = self.cache.get(key)
        if kept is not None:
            try:
                return from_dict(kind, json.loads(kept))
            except ValueError:
                pass
        answer = ask()
        self.cache.put(key, json.dumps(to_dict(answer)).encode("utf-8"))
        return answer
