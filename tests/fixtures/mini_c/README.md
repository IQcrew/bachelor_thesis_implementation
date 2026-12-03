# mini_c: fixture for the raw C parser (`c_raw`)

A tiny C project that holds every case the parser must handle. `expected/` is the golden output, written by hand BEFORE the parser existed (except `facts/`); the parser is correct when it produces it. If a rule changes, change the golden files and this README together.

Edges point from the user to the used entity (`A -> B`: A depends on B). The impact walk goes the other way, over the reverse graph.

## Rules shown by the fixture

| Rule | Where |
|---|---|
| Node key: `name(param types)`; parameter names and top-level `const` dropped; `static` adds `file::` | `uart_init(uint32_t)`, `src/uart.c::helper(void)` vs `src/util.c::helper(void)` |
| Two `#if` branches with the same key: one node, both bodies count | `uart_send(uint8_t)` (the DMA branch calls `dma_start`) |
| Branches that open different heads and share the tail: two nodes, state restored at `#else` | `uart_read(uint32_t)` and `uart_read(void)` |
| `#if 0` is dead code, no node | `dead_fn` |
| What stands in an `#if` block (or has a part in one) uses the macros of its condition, an `#else` those of the earlier branches too; include guards excepted. Flags defined nowhere in the project make no edge | `USE_DMA`, `WITH_TIMEOUT` (mentions only) |
| Comments and strings never make edges | `uart_init(1)` in a comment, `uart_send(0)` in a string |
| Line splicing | `UART_MAX_BAUD`, `SQUARE` |
| Header prototypes and include guards are not nodes | `uart.h` |
| Register = `MACRO->FIELD` where the macro is defined as a cast to a struct pointer; one node per field, depends on the macro | `UART0.CTRL`, `UART0.DATA` |
| `|=` is a read and a write; `=` only a write | `uart_init`, `uart_send` |
| ISR = name pattern `*_IRQHandler`; kind `isr` instead of `function` | `UART0_IRQHandler(void)` |
| Function pointer: `refers` where visible; a call through a pointer is a read of the variable | `vectors`, `tick_cb`, `main` |
| Call links by name; with a visible argument count only variants with that count; a static in the same file wins | `uart_read()` -> `uart_read(void)`, `uart_read(5)` -> `uart_read(uint32_t)` |
| Calls to names not defined anywhere go to `unresolved`, not to the graph | `dma_start` |
| Macros are recorded, not expanded: `UART_ENABLE(UART0)` gives only macro uses, no register write from its body | `uart_init` |
| `##` is recorded; the created name is not known; a file-level macro call becomes node `macro_invocation` | `DECLARE_COUNTER(ticks)`, `counter_ticks` is not a node |
| Cycle between functions: the walk stops at visited nodes | `is_odd` / `is_even` |
| Test files are not in the graph; they give the dictionary `test -> entities used directly` | `test/test_uart.c`, `expected/test_dict.json` |

## Files

- `src/`: the project. `test/`: four test cases, started by `RUN_TEST` / `T_RUN` in `main`.
- `expected/facts/`: what the parser says about each source file.
- `expected/graph.json`: nodes, edges, unresolved calls.
- `expected/test_dict.json`: test -> entities and the reverse dictionary.
- `expected/impact.json`: for a changed entity, the tests found and their distance (shortest path to an entity the test uses directly, plus 1).
- `changes/` and `expected/changes.json`: replacements for `src/uart.c`. One changes only comments and spaces (no changed entity), one changes the body of `uart_send` (that node only).

## Open

- Renaming a parameter keeps the node key but changes the body text, so it counts as a change unless parameter names are normalised in the hash. Not decided.
- Entity hashes are not in the golden files: tests check them as properties (same text without spaces and comments: same hash; different body: different hash).
- Node kinds and edge kinds here are the first draft of `EntityKind` and `EdgeKind`.

## Which golden file checks which interface (README ports)

| Interface | Golden | Note |
|---|---|---|
| `SourceParser.parse_file(path, content)` | `expected/facts/<file>.json` | per file: entities (key, kind) and the names they mention, with argument counts; hashes and fields left at their default are left out; `tests` is checked by `tests/c_raw/test_discovery.py`, not here. Written from the parser's output and reviewed, so not written first like the others |
| `CodeIndexer.build_index(facts)` | `graph.json`, `test_dict.json` | name and argument-count resolution, static-in-same-file, `unresolved`, reverse graph and dictionary are done here, not in the parser |
| `ChangeLocator.changed_entities(old, new, diff)` | `changes.json`, `impact.json` (walk from the changed entities) | compares entity hashes of old and new facts; the diff only says which files to look at |
| `CachedParser` | no golden: a test that the cache key (file path, content hash, parser version, config) hits and misses correctly | the path is in the key because `static` keys contain it |
