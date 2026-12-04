"""FileLister from a JSON file {"sources": [paths], "tests": [paths]}, paths relative to the
repository, e.g. written by a script that reads the build files."""
import json
from pathlib import Path

from ...ports.files import FileListError
from ...serialize import from_dict
from ...types import FileList


class JsonFile:
    name, version = "json", "1"

    def __init__(self, path: Path | str):
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
            if set(data) != {"sources", "tests"}:
                raise ValueError('expected the keys "sources" and "tests"')
            listed = from_dict(FileList, data)
        except (OSError, ValueError, TypeError) as error:
            raise FileListError(f"{path}: {error}") from error
        self.tests = set(listed.tests)
        self.sources = set(listed.sources) - self.tests

    @classmethod
    def from_settings(cls, config):
        return cls(config.resolve(config.project.file_list))

    def list_files(self, paths: list[str]) -> FileList:
        return FileList([p for p in paths if p in self.sources], [p for p in paths if p in self.tests])
