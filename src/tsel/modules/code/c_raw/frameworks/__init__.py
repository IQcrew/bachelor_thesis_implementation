"""Test framework adapters. [project] test_frameworks names them; "auto" is every framework
adapter, each of which knows its tests by the framework's own words. "plain" is never automatic."""
from .base import Adapter, Case, Unit
from .check import Check
from .cmocka import Cmocka
from .criterion import Criterion
from .cunit import Cunit
from .plain import Plain
from .run_macro import RunMacro
from .unity import Unity
from .ztest import Ztest

ADAPTERS = {a.name: a for a in (RunMacro, Unity, Ztest, Cunit, Check, Cmocka, Criterion, Plain)}


def create(names, run_macros, plain_pattern="*", plain_folders=()) -> list[Adapter]:
    wanted = set(names)
    if "auto" in wanted:
        wanted = (wanted - {"auto"}) | (set(ADAPTERS) - {"plain"})
    unknown = sorted(wanted - set(ADAPTERS))
    if unknown:
        raise ValueError(f"unknown test framework {unknown[0]!r}; available: auto, {', '.join(ADAPTERS)}")
    made = {"run_macro": lambda: RunMacro(run_macros), "plain": lambda: Plain(plain_pattern, plain_folders)}
    return [made.get(name, ADAPTERS[name])() for name in ADAPTERS if name in wanted]
