"""Data classes to JSON values and back."""
import functools
import types
import typing
from dataclasses import MISSING, fields, is_dataclass
from datetime import datetime

from .times import format_time, parse_time, require_aware
from .types import SCHEMA_VERSION


def to_dict(value):
    """A data object, or a list or dict of them, as JSON values."""
    if is_dataclass(value):
        return {f.name: to_dict(getattr(value, f.name)) for f in fields(value)}
    if isinstance(value, list):
        return [to_dict(v) for v in value]
    if isinstance(value, dict):
        return {k: to_dict(v) for k, v in value.items()}
    if isinstance(value, datetime):
        return format_time(value)
    return value


_type_hints = functools.cache(typing.get_type_hints)


def from_dict(cls, data):
    """The reverse of to_dict(). Raises ValueError for data that does not fit cls."""
    if not isinstance(data, dict):
        raise ValueError(f"{cls.__name__}: expected a mapping, got {data!r}")
    if data.get("schema_version", SCHEMA_VERSION) > SCHEMA_VERSION:
        raise ValueError(f"{cls.__name__}: schema version {data['schema_version']} is newer than this tool")
    known = {f.name: f for f in fields(cls)}
    unknown = set(data) - set(known)
    missing = [n for n, f in known.items()
               if n not in data and f.default is MISSING and f.default_factory is MISSING]
    if unknown or missing:
        raise ValueError(f"{cls.__name__}: unknown fields {sorted(unknown)}, missing fields {missing}")
    hints = _type_hints(cls)
    return cls(**{name: _convert(hints[name], v, f"{cls.__name__}.{name}") for name, v in data.items()})


def _convert(kind, value, where):
    origin, args = typing.get_origin(kind), typing.get_args(kind)
    if origin in (typing.Union, types.UnionType):         # X | None
        if value is None:
            return None
        return _convert(next(a for a in args if a is not type(None)), value, where)
    if is_dataclass(kind):
        return from_dict(kind, value)
    if origin is list and isinstance(value, list):
        return [_convert(args[0], v, where) for v in value]
    if origin is dict and isinstance(value, dict):
        return {k: _convert(args[1], v, where) for k, v in value.items()}
    if kind is datetime:
        if isinstance(value, datetime):
            require_aware(value)
            return value
        if isinstance(value, str):
            return parse_time(value)
    if kind is float and type(value) in (int, float):
        return float(value)
    if kind in (str, int, bool) and type(value) is kind:
        return value
    if kind is dict and isinstance(value, dict):
        return value
    raise ValueError(f"{where}: wrong type: {value!r}")
