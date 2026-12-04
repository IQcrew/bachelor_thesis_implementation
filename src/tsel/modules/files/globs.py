"""FileLister from the file patterns of workspace.toml."""
from ...patterns import matcher
from ...types import FileList


class Globs:
    name, version = "globs", "1"

    def __init__(self, sources: list[str], tests: list[str]):
        self.is_source, self.is_test = matcher(sources), matcher(tests)

    @classmethod
    def from_settings(cls, config):
        return cls(config.project.sources, config.project.tests)

    def list_files(self, paths: list[str]) -> FileList:
        tests = [p for p in paths if self.is_test(p)]
        return FileList([p for p in paths if self.is_source(p) and not self.is_test(p)], tests)
