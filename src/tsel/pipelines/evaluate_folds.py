"""The commits `tsel evaluate` works on, cut in time: the folds (training and held-out samples,
and the simulated changes picked for training) and what is known about the held-out failures."""
import dataclasses
from dataclasses import dataclass
from statistics import median

from ..types import SimulatedChange
from .analysis import parent_of
from .evaluate_settings import SIMULATED
from .samples import Sample, collect
from .simulated import pick_simulated


def split_commits(commits: list, test_share: float) -> tuple[list, list]:
    if not 0 < test_share < 1:
        raise ValueError(f"the held-out share must be between 0 and 1, not {test_share}")
    at = len(commits) - max(1, round(len(commits) * test_share))
    if at < 1:
        raise ValueError(f"{len(commits)} commits with runs are too few to split")
    return commits[:at], commits[at:]


def split_blocks(commits: list, test_share: float, blocks: int) -> list[tuple[list, list]]:
    """The held-out commits cut into `blocks` consecutive parts: (all commits before, the part)."""
    training, held_out = split_commits(commits, test_share)
    if not 1 <= blocks <= len(held_out):
        raise ValueError(f"the blocks must be between 1 and the {len(held_out)} held-out commits, not {blocks}")
    ends = [len(training) + len(held_out) * i // blocks for i in range(blocks + 1)]
    return [(commits[:a], commits[a:b]) for a, b in zip(ends, ends[1:])]


def new_failures(commits: list[dict]) -> list[set]:
    """commits: per commit test -> failed. The failing tests that did not fail at their last run."""
    last, found = {}, []
    for outcomes in commits:
        found.append({test for test, failed in outcomes.items() if failed and not last.get(test)})
        last.update(outcomes)
    return found


@dataclass
class Fold:
    train: list[Sample]
    test: list[Sample]
    picked: dict[float, list[SimulatedChange]]      # simulated share -> those used for training
    full_time: float                        # median time of all tests of a training commit


class Data:
    """The samples: training, held-out and simulated changes, and the folds made of them."""

    def __init__(self, exp, history, simulated, test_share, blocks, progress):
        tools = exp.tools
        records = {r.commit: r for r in history.commits() if r.runs}
        main = tools.vcs.main_commits(tools.main_branch)
        position = {c.sha: i for i, c in enumerate(main)}
        shas = [c.sha for c in main]
        commits = [c for c in main if c.sha in records]
        splits = split_blocks(commits, test_share, blocks)
        # Real runs in time order: the history every held-out change sees.
        self.runs = sorted((dataclasses.replace(run, date=c.date) for c in commits
                            for run in records[c.sha].runs), key=lambda r: r.date)
        picks = [{share: pick_simulated(simulated, {c.sha for c in training}, len(training), share)
                  for share, _ in SIMULATED} for training, _ in splits]
        wanted = {c.sha: c for picked in picks for chosen in picked.values() for c in chosen}
        samples = {}
        for number, commit in enumerate(commits):
            progress(f"inputs of commit {number + 1}/{len(commits)}")
            outcomes = [dataclasses.replace(r, date=commit.date) for r in records[commit.sha].runs]
            samples[commit.sha] = collect(exp, parent_of(commit), commit.sha, outcomes,
                                          shas[:position[commit.sha]])
        self.sim: dict[str, Sample] = {}
        for number, (sha, change) in enumerate(wanted.items()):
            progress(f"inputs of simulated change {number + 1}/{len(wanted)}")
            at = position[change.source_commit]
            date = main[at].date
            outcomes = [dataclasses.replace(r, date=date) for r in change.runs]
            self.sim[sha] = collect(exp, change.parent, sha, outcomes, shas[:at], date=date)
        past = {sha: s.context.change_tags for sha, s in samples.items() if s.context.change_tags}
        for s in [*samples.values(), *self.sim.values()]:       # co-occurrence relevance counts the tags of earlier changes
            s.context = dataclasses.replace(s.context, past_tags=past)
        self.folds = []
        for (training, block), picked in zip(splits, picks):
            train = [samples[c.sha] for c in training]
            self.folds.append(Fold(train, [samples[c.sha] for c in block], picked, median(
                sum(r.duration_s or 0.0 for r in s.outcomes) for s in train)))
        failed = []
        for commit in commits:
            outcomes = {}
            for run in records[commit.sha].runs:
                outcomes[run.test] = outcomes.get(run.test, False) or run.outcome == "failed"
            failed.append(outcomes)
        self.new = dict(zip((c.sha for c in commits), new_failures(failed)))

    def sim_label(self, share: float, weight: float) -> str:
        counts = [len(f.picked[share]) for f in self.folds]
        used = sum(counts) / (sum(counts) + sum(len(f.train) for f in self.folds))
        many = f"{counts[0]}" if len(counts) == 1 else f"{min(counts)} to {max(counts)} per block"
        return f"{share:.0%} asked, {used:.0%} used ({many}), weight {weight:g}"

    def summary(self, budget) -> str:
        test = [s for f in self.folds for s in f.test]

        def failures(samples):
            return sum(r.outcome == "failed" for s in samples for r in s.outcomes)

        if len(self.folds) == 1:
            split = f"{len(self.folds[0].train)} training and {len(test)} held-out commits"
        else:
            split = (f"{len(self.folds)} blocks over the last {len(test)} commits (first one trained on "
                     f"{len(self.folds[0].train)}), failures per block "
                     + " ".join(str(failures(f.test)) for f in self.folds))
        return (f"{split}, {failures(test)} failures held out "
                f"({sum(len(self.new[s.commit]) for s in test)} new), "
                f"{sum(any(r.outcome == 'failed' for r in s.outcomes) for s in test)} failing commits, "
                f"{len(self.sim)} simulated changes; budget {budget:g} % = "
                + " to ".join(dict.fromkeys(
                    f"{t * budget / 100:.3g}" for t in sorted(
                        (min(f.full_time for f in self.folds), max(f.full_time for f in self.folds))))) + " s")
