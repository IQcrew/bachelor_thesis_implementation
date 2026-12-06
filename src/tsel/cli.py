"""The command line: read the arguments, build the modules, call a pipeline, print what it did."""
import argparse
import sys
from pathlib import Path

from . import llm_server
from .assembly import build_experiment, build_history, build_simulated_changes, build_tools
from .config import load_config
from .pipelines.add_tests import add_tests
from .pipelines.evaluate import EvaluateOptions, evaluate
from .pipelines.explore import estimate
from .pipelines.import_history import import_history
from .pipelines.replay import replay
from .pipelines.results import load_results, write_campaign
from .pipelines.select import select
from .pipelines.train import train
from .pipelines.update_after_merge import update
from .ports.errors import ModuleError
from .types import Round
from .workspace import init_workspace


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "init":
            _init(args.ws, args.repo)
        elif args.command == "llm":
            return _llm(args)
        else:
            _run(args, load_config(args.ws))
    except (ModuleError, ValueError, OSError) as error:
        print(f"tsel: {error}", file=sys.stderr)
        return 1
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tsel", description="Choose tests under a time limit.")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name, text):
        found = commands.add_parser(name, help=text, description=text)
        found.add_argument("--ws", type=Path, required=True, help="workspace folder")
        return found

    command("init", "make a new workspace").add_argument("--repo", type=Path, required=True)
    command("add-tests", "update the test catalog").add_argument("--commit")
    command("import", "record old results").add_argument("--history", type=Path, required=True)

    one = command("select", "choose the tests for a change")
    one.add_argument("--base", required=True)
    one.add_argument("--head", required=True)
    one.add_argument("--budget", type=float, default=None,
                     help="seconds for this change; without it the average mode of [campaign] decides")
    one.add_argument("--recall", action="store_true",
                     help="only predict: the campaign does not decide what runs")
    one.add_argument("--out", type=Path, help="campaign file (default: in <ws>/reports/)")

    one = command("update", "after a merge: catalog, results, model")
    one.add_argument("--commit", required=True)
    one.add_argument("--results", type=Path)
    one.add_argument("--no-train", action="store_true")

    command("train", "fit the model on the stored runs")

    command("exploration", "what the exploration slice found: failures of unchosen tests, estimated recall")

    one = command("replay", "predict and update over old commits")
    one.add_argument("--history", type=Path, required=True)
    one.add_argument("--budget", type=float, default=None,
                     help="seconds per change; without it the average mode of [campaign] decides")
    one.add_argument("--warmup", type=int, default=0, help="first commits that are not predicted")
    one.add_argument("--train-every", type=int, default=1)

    one = command("evaluate", "train on the older commits, compare settings and baselines on the newest")
    one.add_argument("--history", type=Path, required=True)
    one.add_argument("--simulated", type=Path, help="simulated failing changes, for training only")
    one.add_argument("--test-share", type=float, default=0.2, help="held-out share of the commits")
    one.add_argument("--blocks", type=int, default=1,
                     help="cut the held-out part into so many, each trained on all commits before it")
    one.add_argument("--budget", type=float, default=20, help="percent of the full-suite time")
    one.add_argument("--budgets", default="5,10,20,50", help="percents of the budget sweep")
    one.add_argument("--out", type=Path, help="report folder (default: <ws>/reports/evaluation)")

    text = "start, stop or check the local model server"
    one = commands.add_parser("llm", help=text, description=text)
    one.add_argument("action", choices=("start", "stop", "status"))
    one.add_argument("--port", type=int, help=f"default: {llm_server.PORT}")
    one.add_argument("--cpu", action="store_true", help="start: do not use the GPU")
    one.add_argument("--foreground", action="store_true", help="start: run in this window until Ctrl+C")
    one.add_argument("--dry-run", action="store_true", help="start: only show the command")
    return parser


def _llm(args) -> int:
    if args.action == "start":
        return llm_server.start(port=args.port or llm_server.PORT, cpu=args.cpu,
                                foreground=args.foreground, dry_run=args.dry_run)
    if args.action == "stop":
        return llm_server.stop(port=args.port or llm_server.PORT)
    return llm_server.status(port=args.port)


def _init(ws: Path, repo: Path) -> None:
    init_workspace(ws, repo)
    print(f"workspace {ws}: now set sources and tests in workspace.toml, edit "
          "data/catalog/tags.yaml, then run tsel add-tests")


def _evaluate(args, config) -> None:
    try:
        budgets = tuple(float(b) for b in args.budgets.split(","))
    except ValueError:
        raise ValueError(f"--budgets must be numbers with commas, not {args.budgets!r}") from None
    out = args.out or config.workspace / "reports" / "evaluation"
    options = EvaluateOptions(args.test_share, budgets, args.budget, args.blocks,
                              progress=lambda text: print(text, file=sys.stderr))
    simulated = build_simulated_changes(config, args.simulated) if args.simulated else []
    done = evaluate(build_experiment(config), build_history(config, args.history), simulated, out, options)
    print(done)
    print(f"tables in {out / 'results.md'}")


def _run(args, config) -> None:
    if args.command == "evaluate":
        return _evaluate(args, config)
    if args.command == "replay" and args.train_every < 1:
        raise ValueError("--train-every must be 1 or more")
    tools = build_tools(config)
    if args.command == "add-tests":
        change = add_tests(tools, args.commit)
        print(f"{len(tools.store.tests(active_only=True))} active tests "
              f"({len(change.changed)} new or changed, {len(change.inactive)} now inactive)")
    elif args.command == "import":
        imported, skipped = import_history(tools, build_history(config, args.history))
        print(f"{imported} commits imported, {skipped} already there")
    elif args.command == "select":
        rnd = select(tools, args.base, args.head, args.budget, args.recall)
        _print_campaign(rnd, args.out or config.workspace / "reports" / f"campaign-{rnd.commit[:12]}.json")
    elif args.command == "exploration":
        _print_estimate(estimate(tools.store.rounds(), tools.store.runs()))
    elif args.command == "update":
        results = load_results(tools, args.commit, args.results) if args.results else None
        done = update(tools, args.commit, results, training=not args.no_train)
        print(f"{done.commit[:12]}: {done.runs_recorded} runs recorded"
              f"{'' if done.on_main else ' (not on main: provisional)'}, "
              f"model {done.model_version or 'not trained'}")
    elif args.command == "train":
        version = train(tools)
        print(f"model {version}" if version else "no model: no round has results yet")
    elif args.command == "replay":
        done = replay(tools, build_history(config, args.history), args.budget,
                      args.warmup, args.train_every, progress=lambda text: print(text, file=sys.stderr))
        print(f"{done.commits} commits, {done.predicted} predicted, {done.runs} runs recorded")


def _print_campaign(rnd: Round, out: Path) -> None:
    items = rnd.campaign.items
    write_campaign(rnd, out)
    total = sum(i.duration_s for i in items)
    limit = "average mode" if rnd.budget_s is None else f"budget {rnd.budget_s:g} s"
    print(f"{len(items)} of {len(rnd.risks)} tests, {total:.3f} s ({limit}), "
          f"model {rnd.model_version or 'none: fixed score only'}")
    for item in items:
        print(f"  risk {item.risk:.3f}  {item.duration_s:9.3f} s  {ascii(item.test)[1:-1]}")
    if rnd.exploration is not None:
        more = rnd.exploration.items
        print(f"exploration: {len(more)} random tests, {sum(i.duration_s for i in more):.3f} s, "
              f"pick probability {rnd.exploration.probability:.4f} (also run them)")
        for item in more:
            print(f"  explore  risk {item.risk:.3f}  {item.duration_s:9.3f} s  {ascii(item.test)[1:-1]}")
    print(f"written to {out}")


def _print_estimate(found) -> None:
    if not found.changes:
        print("no change with exploration and results yet")
        return
    recall = "none (no failure)" if found.recall is None else f"{found.recall:.1%}"
    print(f"{found.changes} changes with exploration, {found.explored} explored runs, "
          f"{found.explored_failed} of them failed")
    print(f"failures of chosen tests {found.chosen_failed}, estimated failures of unchosen tests "
          f"{found.missed_estimate:.1f}")
    print(f"estimated recall of the campaigns: {recall}")
