"""What a test case of one file uses. Which functions are test cases is up to the adapters in
frameworks/."""


def reached(name: str, by_name: dict[str, list[str]], names_in: dict[str, list[str]]) -> list[str]:
    """Keys of the file's own definitions of name and of all that they mention, directly or through
    each other. by_name: name -> keys of this file; names_in: key -> names it mentions."""
    found: dict[str, None] = {}
    waiting = list(by_name.get(name, ()))
    while waiting:
        key = waiting.pop()
        if key not in found:
            found[key] = None
            for used in names_in.get(key, ()):
                waiting += by_name.get(used, ())
    return sorted(found)
