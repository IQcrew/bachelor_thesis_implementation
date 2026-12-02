from typing import Protocol


class Module(Protocol):
    """What every module has."""

    name: str       # as in workspace.toml
    version: str
