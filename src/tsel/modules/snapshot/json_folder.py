"""RunSnapshots "json_folder": one folder per run, one readable JSON file per step.

<root>/<start time, UTC>-<command>/run.json, 01_<step>.json, 02_<step>.json, ...

A step file holds the value as serialize.to_dict() gives it, so serialize.from_dict() reads it
back. Only the newest `keep` runs stay; keep = 0 writes and deletes nothing.
"""
import dataclasses
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ...ports.snapshot import SnapshotError, SnapshotRun
from ...serialize import to_dict
from ...times import format_time

NAME = re.compile(r"[0-9A-Za-z_-]+")
RUN_FOLDER = re.compile(r"\d{8}T\d{6}\.\d{6}Z-[0-9A-Za-z_-]+")
WIDTH = 100         # a value that fits is written on one line


class JsonFolder:
    name, version = "json_folder", "1"

    def __init__(self, root: Path | str, keep: int = 10):
        if keep < 0:
            raise ValueError(f"the number of runs to keep cannot be negative: {keep}")
        self.root, self.keep = Path(root), keep
        self._last = None

    @classmethod
    def from_settings(cls, config):
        return cls(config.resolve(config.snapshots.path), config.snapshots.keep)

    def start(self, command: str, info: dict | None = None):
        _check_name(command)
        if not self.keep:
            return _Off()
        try:
            folder, started = self._new_folder(command)
            run = _Run(folder, command, _plain(info or {}), started)
        except OSError as error:
            raise SnapshotError(f"{self.root}: {error}") from error
        self._delete_old(folder)
        return run

    def _new_folder(self, command: str) -> tuple[Path, datetime]:
        """Names sort by start time, also for runs that start within one tick of the clock."""
        self.root.mkdir(parents=True, exist_ok=True)
        now = datetime.now(timezone.utc)
        newest = max((p.name[:23] for p in self._folders()), default="")
        while True:
            stamp = now.strftime("%Y%m%dT%H%M%S.%fZ")
            if stamp > newest:
                folder = self.root / f"{stamp}-{command}"
                try:
                    folder.mkdir()
                    return folder, now
                except FileExistsError:
                    pass
            now += timedelta(microseconds=1)

    def _folders(self) -> list[Path]:
        """The run folders, oldest first. Only what this module wrote counts."""
        return sorted(p for p in self.root.iterdir()
                      if RUN_FOLDER.fullmatch(p.name) and (p / "run.json").is_file())

    def _delete_old(self, current: Path) -> None:
        """A run that cannot be deleted (a file is open) stays until a later run."""
        others = [p for p in self._folders() if p != current]
        for folder in others[:max(0, len(others) - (self.keep - 1))]:
            try:
                for file in sorted(folder.iterdir(), key=lambda p: p.name == "run.json"):
                    file.unlink()       # run.json last: it marks the folder as a run
                folder.rmdir()
            except OSError:
                pass


class _Run(SnapshotRun):
    def __init__(self, folder: Path, command: str, info: dict, started: datetime):
        self.folder = folder
        self.meta = {"command": command, "info": info, "started": format_time(started),
                     "finished": None, "status": "running", "error": None, "steps": []}
        self._save()

    def step(self, name, value):
        _check_name(name)
        steps = self.meta["steps"]
        file = f"{len(steps) + 1:02d}_{name}.json"
        try:
            size = _write(self.folder / file, _plain(value))
            steps.append({"file": file, "step": name, "type": _type_name(value), "bytes": size})
            self._save()
        except OSError as error:
            raise SnapshotError(f"{self.folder / file}: {error}") from error
        return value

    def __exit__(self, kind, error, trace):
        self.meta["finished"] = format_time(datetime.now(timezone.utc))
        self.meta["status"] = "ok" if error is None else "failed"
        self.meta["error"] = None if error is None else f"{kind.__name__}: {error}"
        try:
            self._save()
        except OSError as failure:
            if error is None:                   # never hide the error of the run itself
                raise SnapshotError(f"{self.folder}: {failure}") from failure

    def _save(self) -> None:
        _write(self.folder / "run.json", self.meta)


class _Off(SnapshotRun):
    """keep = 0."""

    def step(self, name, value):
        return value

    def __exit__(self, kind, error, trace):
        pass


def _numbers(value) -> bool:
    return isinstance(value, list) and all(v is None or isinstance(v, (int, float)) for v in value)


def _check_name(name: str) -> None:
    if not NAME.fullmatch(name):
        raise SnapshotError(f"not usable in a file name: {name!r}")


def _plain(value):
    """JSON values. A model file (bytes) is only noted by its size."""
    if dataclasses.is_dataclass(value):
        return _plain(to_dict(value))
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if isinstance(value, datetime):
        return format_time(value)
    if isinstance(value, bytes):
        return {"binary_bytes": len(value)}
    if value is None or isinstance(value, (str, int, float)):
        return value
    raise SnapshotError(f"not plain data: {type(value).__name__}")


def _type_name(value) -> str:
    if isinstance(value, list) and value:
        return f"list[{type(value[0]).__name__}]"
    return type(value).__name__


def _write(path: Path, value) -> int:
    data = (_layout(value, 0) + "\n").encode("utf-8", "replace")
    path.write_bytes(data)
    return len(data)


def _layout(value, indent: int) -> str:
    """Indented JSON, but what fits on a line stays there, and a row of numbers always does."""
    flat = json.dumps(value, ensure_ascii=False)
    if (not value or not isinstance(value, (dict, list)) or indent + len(flat) <= WIDTH
            or _numbers(value)):
        return flat
    inner = " " * (indent + 2)
    if isinstance(value, dict):
        parts = [f"{inner}{json.dumps(str(k), ensure_ascii=False)}: {_layout(v, indent + 2)}"
                 for k, v in value.items()]
        opening, closing = "{", "}"
    else:
        parts = [inner + _layout(v, indent + 2) for v in value]
        opening, closing = "[", "]"
    return opening + "\n" + ",\n".join(parts) + "\n" + " " * indent + closing
