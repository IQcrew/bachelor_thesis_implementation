"""The six store interfaces (ports/store.py) in plain files under one folder:

state.json, catalog/tests.yaml, catalog/tags.yaml, test_runs.jsonl,
rounds/<commit>.json, models/<version>.bin and .json, cache/<xx>/<hash>

For one process at a time. Files are replaced atomically; runs are only appended.
"""
import dataclasses
import functools
import json
import os
import re
import tempfile
from datetime import datetime
from pathlib import Path

from ...hashing import content_hash
from ...ports.store import StoreError
from ...serialize import from_dict, to_dict
from ...times import require_aware
from ...types import SCHEMA_VERSION, ModelMeta, Round, State, Tag, TagSet, TestCase, TestId, TestRun

SAFE_NAME = re.compile(r"[0-9A-Za-z_-]+")


def _store_errors(method):
    """Errors of the file system leave the store as StoreError."""
    @functools.wraps(method)
    def wrapped(*args, **kwargs):
        try:
            return method(*args, **kwargs)
        except OSError as error:
            raise StoreError(str(error)) from error
    return wrapped


def _write(path: Path, data: bytes) -> None:
    """Temporary file, then rename: a reader never sees half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "wb") as file:
            file.write(data)
        os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)


def _write_json(path: Path, value) -> None:
    _write(path, (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))


def _read_json(path: Path, cls):
    try:
        return from_dict(cls, json.loads(path.read_text(encoding="utf-8-sig")))
    except ValueError as error:
        raise StoreError(f"{path}: {error}") from error


class LocalFiles:
    name, version = "local_files", "1"

    def __init__(self, path: Path | str):
        self.root = Path(path)
        self._runs: list[TestRun] = []
        self._runs_stamp = None

    @classmethod
    def from_settings(cls, config):
        return cls(config.resolve(config.store.path))

    # Catalog and tags (YAML)

    @_store_errors
    def tests(self, active_only: bool = False) -> list[TestCase]:
        found = sorted(self._read_yaml("tests", TestCase), key=lambda x: x.id)
        return [x for x in found if x.active or not active_only]

    @_store_errors
    def get_test(self, test: TestId) -> TestCase | None:
        return next((x for x in self.tests() if x.id == test), None)

    @_store_errors
    def mark_inactive(self, tests: list[TestId]) -> None:
        entries = {x.id: x for x in self.tests()}
        unknown = [x for x in tests if x not in entries]
        if unknown:
            raise StoreError(f"not in the catalog: {unknown}")
        if tests:
            self.put_tests([dataclasses.replace(entries[x], active=False) for x in tests])

    @_store_errors
    def put_tests(self, tests: list[TestCase]) -> None:
        merged = {x.id: x for x in self.tests()}
        merged.update({x.id: x for x in tests})
        self._write_yaml("tests", [merged[i] for i in sorted(merged)])

    @_store_errors
    def tagset(self) -> TagSet:
        return TagSet(self._read_yaml("tags", Tag))

    @_store_errors
    def put_tagset(self, tagset: TagSet) -> None:
        self._write_yaml("tags", tagset.tags)

    def _read_yaml(self, name: str, cls) -> list:
        """catalog/<name>.yaml: {schema_version, <name>: [entries]}."""
        import yaml
        path = self.root / "catalog" / f"{name}.yaml"
        if not path.exists():
            return []
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8-sig")) or {}
            version = data.get("schema_version", SCHEMA_VERSION)
            if version > SCHEMA_VERSION:
                raise ValueError(f"schema version {version} is newer than this tool")
            return [from_dict(cls, entry) for entry in data.get(name) or []]
        except (yaml.YAMLError, ValueError, TypeError, AttributeError) as error:
            raise StoreError(f"{path}: {error}") from error

    def _write_yaml(self, name: str, entries: list) -> None:
        """Keeps the comment block at the top of the file; other comments are lost."""
        import yaml
        path = self.root / "catalog" / f"{name}.yaml"
        header = ""
        if path.exists():
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                if line.strip() and not line.startswith("#"):
                    break
                header += line + "\n"
        rows = [to_dict(entry) for entry in entries]
        for row in rows:
            del row["schema_version"]                  # once at the top is enough
        body = yaml.safe_dump({"schema_version": SCHEMA_VERSION, name: rows},
                              sort_keys=False, allow_unicode=True, width=100)
        _write(path, (header + body).encode("utf-8"))

    # Test runs (JSON Lines)

    @_store_errors
    def runs(self, before: datetime | None = None, after: datetime | None = None,
             test: TestId | None = None, commit: str | None = None,
             provisional: bool | None = False,
             selected_by_tool: bool | None = None) -> list[TestRun]:
        require_aware(before)
        require_aware(after)
        return [dataclasses.replace(r) for r in self._all_runs()
                if (before is None or r.date < before)
                and (after is None or r.date > after)
                and (test is None or r.test == test)
                and (commit is None or r.commit == commit)
                and (provisional is None or r.provisional == provisional)
                and (selected_by_tool is None or r.selected_by_tool == selected_by_tool)]

    def _all_runs(self) -> list[TestRun]:
        """All runs ordered by date, read again only when the file has changed."""
        path = self.root / "test_runs.jsonl"
        if not path.exists():
            return []
        info = path.stat()
        stamp = (info.st_mtime_ns, info.st_size)
        if stamp != self._runs_stamp:
            runs = []
            with path.open(encoding="utf-8-sig") as file:
                for number, line in enumerate(file, 1):
                    if line.strip():
                        try:
                            runs.append(from_dict(TestRun, json.loads(line)))
                        except ValueError as error:
                            raise StoreError(f"{path} line {number}: {error}") from error
            self._runs, self._runs_stamp = sorted(runs, key=lambda r: r.date), stamp
        return self._runs

    @_store_errors
    def add_runs(self, runs: list[TestRun]) -> None:
        if not runs:
            return
        path = self.root / "test_runs.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        data = "".join(json.dumps(to_dict(r), ensure_ascii=False) + "\n" for r in runs).encode("utf-8")
        with path.open("a+b") as file:
            if file.seek(0, os.SEEK_END):
                file.seek(-1, os.SEEK_END)
                if file.read(1) != b"\n":
                    data = b"\n" + data
            file.write(data)
        self._runs_stamp = None

    # Rounds

    def _round_path(self, commit: str) -> Path:
        if not SAFE_NAME.fullmatch(commit):
            raise StoreError(f"not a commit id: {commit!r}")
        return self.root / "rounds" / f"{commit}.json"

    @_store_errors
    def put_round(self, rnd: Round) -> None:
        _write_json(self._round_path(rnd.commit), to_dict(rnd))

    @_store_errors
    def get_round(self, commit: str) -> Round | None:
        path = self._round_path(commit)
        return _read_json(path, Round) if path.exists() else None

    @_store_errors
    def rounds(self) -> list[Round]:
        found = [_read_json(path, Round) for path in (self.root / "rounds").glob("*.json")]
        return sorted(found, key=lambda r: (r.date, r.commit))

    # Models: numbered versions, never overwritten

    def _model_path(self, version: str, suffix: str) -> Path:
        return self.root / "models" / f"{version}{suffix}"

    @_store_errors
    def versions(self) -> list[str]:
        return sorted((p.stem for p in (self.root / "models").glob("*.bin") if p.stem.isdecimal()), key=int)

    @_store_errors
    def latest(self) -> str | None:
        return next(reversed(self.versions()), None)

    @_store_errors
    def get_model(self, version: str) -> bytes | None:
        return self._model_path(version, ".bin").read_bytes() if version in self.versions() else None

    @_store_errors
    def meta(self, version: str) -> ModelMeta | None:
        if version not in self.versions():
            return None
        return _read_json(self._model_path(version, ".json"), ModelMeta)

    @_store_errors
    def put_model(self, blob: bytes, meta: ModelMeta) -> str:
        folder = self.root / "models"
        used = [int(p.stem) for p in folder.glob("*") if p.stem.isdecimal()]
        version = f"{max(used, default=0) + 1:04d}"
        _write_json(self._model_path(version, ".json"), to_dict(meta))
        _write(self._model_path(version, ".bin"), blob)      # last: the model exists once this is there
        return version

    # Cache

    def _cache_path(self, key: str) -> Path:
        name = content_hash(key.encode("utf-8"))
        return self.root / "cache" / name[:2] / name

    @_store_errors
    def get(self, key: str) -> bytes | None:
        path = self._cache_path(key)
        return path.read_bytes() if path.exists() else None

    @_store_errors
    def put(self, key: str, value: bytes) -> None:
        path = self._cache_path(key)
        if not path.exists():
            _write(path, value)

    # State

    @_store_errors
    def state(self) -> State:
        path = self.root / "state.json"
        return _read_json(path, State) if path.exists() else State()

    @_store_errors
    def set_state(self, state: State) -> None:
        _write_json(self.root / "state.json", to_dict(state))
