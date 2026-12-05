import difflib
import sys

sys.path.insert(0, "src")
from tsel.modules.llm.llm_tagger import BRACE, FUNCTION, NOT_CODE, _code_only, _diff_text  # noqa: E402

KINDS = ("function", "isr")


def functions(source):
    plain = NOT_CODE.sub(lambda m: " " * len(m[0]), source)
    found = {}
    for hit in FUNCTION.finditer(plain):
        depth, end = 0, len(plain)
        for brace in BRACE.finditer(plain, hit.end() - 1):
            depth += 1 if brace[0] == "{" else -1
            if not depth:
                end = brace.end()
                break
        found.setdefault(hit[1], source[hit.start():end])
    return found


def _files(tools, commit):
    return {f.path: f.content for f in tools.vcs.files_at(commit).files} if commit else {}


def changed_functions(tools, analysis, base):
    old_files, new_files = _files(tools, base), analysis.sources
    result, seen = [], set()
    for entity in analysis.changed:
        if entity.kind not in KINDS or entity.file.endswith(".h") or (entity.name, entity.file) in seen:
            continue
        seen.add((entity.name, entity.file))
        before = functions(old_files.get(entity.file, "")).get(entity.name, "")
        after = functions(new_files.get(entity.file, "")).get(entity.name, "")
        if before != after:
            result.append((entity.name, entity.file, before, after))
    return result


def view_diff(funcs, analysis, limit=16000):
    files = _code_only(analysis.diff.files)
    return "" if files is None else _diff_text(files, limit)[0]


def _rest(analysis, limit):
    files = [f for f in analysis.diff.files if not f.path.endswith(".c")]
    files = _code_only(files) if files else None
    return "" if files is None else "\n=== other changes, as diff\n" + _diff_text(files, limit)[0]


def _marked(before, after, context):
    lines = list(difflib.unified_diff(before.splitlines(), after.splitlines(), "before", "after", n=context, lineterm=""))
    return "\n".join(l for l in lines[2:] if not l.startswith("@@"))


def view_before_after(funcs, analysis, limit=12000):
    text = "".join(f"=== function {n} in {f}\n--- before\n{b or '(did not exist)'}\n--- after\n{a or '(removed)'}\n\n"
                   for n, f, b, a in funcs)
    return (text[:limit] + _rest(analysis, 4000)) if funcs else view_diff(funcs, analysis, limit)


def view_marked(funcs, analysis, limit=12000):
    text = "".join(f"=== function {n} in {f}  (lines starting with - were removed, + were added)\n{_marked(b, a, 1000)}\n\n"
                   for n, f, b, a in funcs)
    return (text[:limit] + _rest(analysis, 4000)) if funcs else view_diff(funcs, analysis, limit)


def view_minimal(funcs, analysis, limit=12000):
    text = "".join(f"=== function {n} in {f}: {((a or b).split('{', 1)[0]).strip()}\n{_marked(b, a, 0)}\n\n"
                   for n, f, b, a in funcs)
    return (text[:limit] + _rest(analysis, 4000)) if funcs else view_diff(funcs, analysis, limit)


VIEWS = {"diff": view_diff, "before_after": view_before_after, "marked": view_marked, "minimal": view_minimal}
