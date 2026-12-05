"""Small in-memory implementations of every interface, for contract and pipeline tests."""
from tsel import types as t
from tsel.hashing import content_hash
from tsel.ports.history import HistoryError
from tsel.ports.store import StoreError
from tsel.ports.vcs import VcsError
from tsel.serialize import from_dict, to_dict
from tsel.times import require_aware


class Fake:
    name, version = "fake", "1"


class FakeVcs(Fake):
    def __init__(self, snapshots):
        """snapshots: [(sha, date, {path: text})], one line of commits, oldest first."""
        self.snapshots = snapshots

    def _index(self, sha):
        shas = [s for s, _, _ in self.snapshots]
        if sha not in shas:
            raise VcsError(f"unknown revision {sha!r}")
        return shas.index(sha)

    def _files(self, sha):
        return self.snapshots[self._index(sha)][2] if sha else {}

    def commit(self, sha):
        i = self._index(sha)
        parents = [self.snapshots[i - 1][0]] if i else []
        return t.CommitInfo(sha, parents, self.snapshots[i][1], sha)

    def commits(self, base, head):
        start = self._index(base) + 1 if base else 0
        return [self.commit(s) for s, _, _ in self.snapshots[start:self._index(head) + 1]]

    def main_commits(self, until):
        return self.commits("", until)

    def is_on_main(self, commit):
        self._index(commit)
        return True

    def diff(self, base, head):
        old, new = self._files(base), self._files(head)
        files = []
        for path in sorted(old.keys() | new.keys()):
            if old.get(path) != new.get(path):
                status = "added" if path not in old else "deleted" if path not in new else "modified"
                files.append(t.FileDiff(path, status))
        return t.Diff(base, head, files)

    def files_at(self, commit):
        return t.SourceTree(commit, [t.SourceFile(p, s, content_hash(s.encode("utf-8")))
                                     for p, s in sorted(self._files(commit).items())])


class FakeParser(Fake):
    """One entity per file: the whole file. A file under test/ is also one test using it."""

    def parse_file(self, path, content, is_test=None):
        entity = t.Entity(path, path, "function", path, content_hash(content.encode("utf-8")))
        tests = []
        if path.startswith("test/"):
            tests = [t.FoundTest(f"{path}::all", "all", path, [path], content_hash(content.encode("utf-8")))]
        return t.FileFacts(path, [entity], tests=tests)


class FakeIndexer(Fake):
    def build_index(self, facts):
        references = [t.Reference(m.source, m.name, m.usage) for f in facts for m in f.mentions]
        reverse, test_map = {}, {}
        for r in references:
            reverse.setdefault(r.target, []).append(r.source)
        for test in (x for f in facts for x in f.tests):
            for entity in test.uses:
                test_map.setdefault(entity, []).append(test.id)
        return t.CodeIndex([e for f in facts for e in f.entities], references, reverse, test_map)


class FakeLocator(Fake):
    def changed_entities(self, old, new, diff):
        paths = {f.path for f in diff.files}
        found = {e.name: e for f in old + new for e in f.entities if e.file in paths}
        return [found[name] for name in sorted(found)]


class FakeLlm(Fake):
    def complete(self, prompt):
        return prompt[:20]


class FakeTagger(Fake):
    def tag_change(self, diff, tagset, impact=None):
        return t.ChangeTags([tag.name for tag in tagset.tags][:1], not diff.files)

    def tag_test(self, test, source, tagset):
        return t.TestTags([tag.name for tag in tagset.tags if tag.name in source])


class FakeDrafter(Fake):
    def draft_tagset(self, sources):
        return t.TagSet([t.Tag("code", "all code")])


class FakeRater(Fake):
    def rate(self, diff, test, source):
        return 0.5 if diff.files else 0.0


class FakeCatalogUpdater(Fake):
    def __init__(self, store):
        self.store = store

    def update(self, found, before):
        old = {x.id: x.content_hash for x in before}
        changed = [t.TestCase(x.id, x.name, x.file) for x in found if old.get(x.id) != x.content_hash]
        gone = sorted(set(old) - {x.id for x in found})
        self.store.put_tests(changed)
        self.store.mark_inactive([i for i in gone if self.store.get_test(i)])
        return t.CatalogChange(changed, gone)


class FakeFeatures(Fake):
    @classmethod
    def from_settings(cls, config):
        return cls()

    def compute(self, ctx, tests):
        return t.FeatureTable(["changed"], [test.id for test in tests],
                              [[float(len(ctx.changed))] for _ in tests])


class FakeInputBuilder(Fake):
    def join(self, groups):
        return t.FeatureTable([c for g in groups for c in g.columns], groups[0].tests,
                              [sum(rows, []) for rows in zip(*(g.values for g in groups))])


class FakeDurations(Fake):
    def durations(self, tests, runs):
        found = {r.test: r.duration_s for r in runs if r.duration_s is not None}
        return {test: found.get(test, 1.0) for test in tests}


class FakeHistoryGate(Fake):
    def __init__(self, min_failures=0):
        self.min_failures = min_failures

    def enough_failures(self, runs):
        return sum(r.outcome == "failed" for r in runs) >= self.min_failures

    def split(self, tests, runs):
        known = {r.test for r in runs if not r.selected_by_tool}
        return [x for x in tests if x in known], [x for x in tests if x not in known]


class FakeMerger(Fake):
    def merge(self, with_history, without):
        return {**with_history, **without}


class FakeRisk(Fake):
    """The model is the weighted failure fraction of the training labels, as text."""
    feature_names = ["changed"]

    def train(self, rows, labels, weights, base=None):
        total = sum(weights)
        return str(sum(w for x, w in zip(labels, weights) if x) / total if total else 0.0).encode()

    def predict(self, model, rows):
        return {test: float(model) for test in rows.tests}


class FakeColdStart(Fake):
    def risk(self, rows):
        return {test: 0.5 for test in rows.tests}


class FakeTrainingSet(Fake):
    def build(self, rounds, runs):
        failed = {(r.commit, r.test): r.outcome == "failed" for r in runs if not r.provisional}
        rows, labels = t.FeatureTable(), []
        for rnd in rounds:
            if rnd.features:
                rows.columns = rnd.features.columns
                for test, values in zip(rnd.features.tests, rnd.features.values):
                    if (rnd.commit, test) in failed:
                        rows.tests.append(test)
                        rows.values.append(values)
                        labels.append(failed[rnd.commit, test])
        return t.TrainingSet(rows, labels, [1.0] * len(labels))


class FakeChangeGate(Fake):
    def no_functional_change(self, changed, change_tags):
        return not changed and (change_tags is None or change_tags.no_functional_change)


class FakeCampaign(Fake):
    """Greedy by efficiency within the budget; enough to check the contract."""

    def build(self, risks, durations, budget_s, settings):
        items, used = [], 0.0
        for test in sorted(risks, key=lambda x: (-risks[x] / durations[x], x)):
            r, d = risks[test], durations[test]
            if r >= settings.theta_hi or (r >= settings.theta_lo and used + d <= budget_s):
                items.append(t.CampaignItem(test, r, d, r / d))
                used += d
        return t.Campaign(items, budget_s)


class FakeEvaluator(Fake):
    def evaluate(self, campaign, outcomes):
        chosen = {item.test for item in campaign.items}
        ran = [r for r in outcomes if r.test in chosen]
        caught = sum(r.outcome == "failed" for r in ran)
        failed = sum(r.outcome == "failed" for r in outcomes)
        recall = caught / failed if failed else None
        precision = caught / len(ran) if ran else None
        f1 = 2 * caught / (len(ran) + failed) if ran and failed else None
        return t.Metrics(caught, failed - caught, recall, precision, f1,
                         sum(r.duration_s or 0.0 for r in ran))


class FakeBaseline(Fake):
    def choose(self, ctx, tests, durations, budget_s):
        items, used = [], 0.0
        for test in sorted(tests, key=lambda x: durations[x.id]):
            if used + durations[test.id] <= budget_s:
                used += durations[test.id]
                items.append(t.CampaignItem(test.id, 0.0, durations[test.id], 0.0))
        return t.Campaign(items, budget_s)


class FakeReport(Fake):
    def write(self, results, folder):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "results.txt").write_text(f"{len(results)}\n", encoding="utf-8")


def _copy(obj):
    """Stored values are copies, so a caller cannot change them afterwards."""
    return from_dict(type(obj), to_dict(obj))


class FakeStore(Fake):
    """All six store interfaces."""

    def __init__(self):
        self._tests, self._tags, self._runs = {}, t.TagSet(), []
        self._rounds, self._models, self._cache = {}, {}, {}
        self._state = t.State()

    def tests(self, active_only=False):
        return [_copy(x) for _, x in sorted(self._tests.items()) if x.active or not active_only]

    def get_test(self, test):
        return _copy(self._tests[test]) if test in self._tests else None

    def put_tests(self, tests):
        self._tests.update({x.id: _copy(x) for x in tests})

    def mark_inactive(self, tests):
        unknown = [x for x in tests if x not in self._tests]
        if unknown:
            raise StoreError(f"not in the catalog: {unknown}")
        for test in tests:
            self._tests[test].active = False

    def tagset(self):
        return _copy(self._tags)

    def put_tagset(self, tagset):
        self._tags = _copy(tagset)

    def add_runs(self, runs):
        self._runs.extend(_copy(r) for r in runs)

    def runs(self, before=None, after=None, test=None, commit=None, provisional=False,
             selected_by_tool=None):
        require_aware(before)
        require_aware(after)
        found = [r for r in self._runs
                 if (before is None or r.date < before)
                 and (after is None or r.date > after)
                 and (test is None or r.test == test)
                 and (commit is None or r.commit == commit)
                 and (provisional is None or r.provisional == provisional)
                 and (selected_by_tool is None or r.selected_by_tool == selected_by_tool)]
        return [_copy(r) for r in sorted(found, key=lambda r: r.date)]

    def put_round(self, rnd):
        self._rounds[rnd.commit] = _copy(rnd)

    def get_round(self, commit):
        return _copy(self._rounds[commit]) if commit in self._rounds else None

    def rounds(self):
        return [_copy(r) for r in sorted(self._rounds.values(), key=lambda r: (r.date, r.commit))]

    def put_model(self, blob, meta):
        version = f"{len(self._models) + 1:04d}"
        self._models[version] = (bytes(blob), _copy(meta))
        return version

    def get_model(self, version):
        return self._models[version][0] if version in self._models else None

    def meta(self, version):
        return _copy(self._models[version][1]) if version in self._models else None

    def versions(self):
        return sorted(self._models)

    def latest(self):
        return max(self._models, default=None)

    def get(self, key):
        return self._cache.get(key)

    def put(self, key, value):
        self._cache.setdefault(key, bytes(value))

    def state(self):
        return _copy(self._state)

    def set_state(self, state):
        self._state = _copy(state)


class FakeHistory(Fake):
    def __init__(self, records=()):
        self.records = list(records)

    @classmethod
    def from_settings(cls, config, records=()):
        return cls(records)

    def commits(self):
        if any(not r.commit for r in self.records):
            raise HistoryError("a record without a commit")
        return [_copy(r) for r in self.records]
