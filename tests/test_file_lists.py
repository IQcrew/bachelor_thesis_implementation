"""FileLister: which files of a commit are sources and which are tests."""
import json
import tempfile
import unittest
from pathlib import Path

from tsel import types as t
from tsel.modules.files.globs import Globs
from tsel.modules.files.json_file import JsonFile
from tsel.ports.errors import ModuleError

PATHS = ["a.c", "a.h", "readme.md", "test/t.c"]


class FileListerContract(unittest.TestCase):
    def make(self):
        return Globs(["**/*.c", "*.h"], ["test/*.c"])

    def test_splits_the_paths_and_drops_the_rest(self):
        lister = self.make()
        # a test file is not also a source
        self.assertEqual(lister.list_files(PATHS), t.FileList(["a.c", "a.h"], ["test/t.c"]))
        self.assertEqual(lister.list_files(["a.c", "new.txt"]), t.FileList(["a.c"], []))


class JsonFileTest(FileListerContract):
    def make(self, content=None):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "files.json"
        path.write_text(content or json.dumps(
            {"sources": ["a.c", "a.h", "test/t.c", "gone.c"], "tests": ["test/t.c"]}), encoding="utf-8")
        return JsonFile(path)

    def test_a_bad_file(self):
        for content in ("{", '{"sources": []}', '{"sources": "a.c", "tests": []}'):
            with self.subTest(content), self.assertRaises(ModuleError):
                self.make(content)


if __name__ == "__main__":
    unittest.main()
