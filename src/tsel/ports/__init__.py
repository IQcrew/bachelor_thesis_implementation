"""Interfaces only, grouped by topic. Pipelines import these and types, never an implementation.

VERSION of a file goes up when its interface changes. Every implementation has
the attributes name (as in workspace.toml) and version, and a class method
from_settings(config, ...) that registry.build() calls.
Failures are raised as the error type of the interface (errors.py).
"""
