from typing import Protocol

from ..types import FileList
from .base import Module
from .errors import ModuleError

VERSION = 1


class FileListError(ModuleError):
    """The list of source and test files cannot be read."""


class FileLister(Module, Protocol):
    """Say which files of the project are sources and which are tests. A build system reader
    (CMake, Makefile) is another implementation of this."""

    def list_files(self, paths: list[str]) -> FileList:
        """paths: files of one commit. A test file is not listed as a source; other files are left out."""
