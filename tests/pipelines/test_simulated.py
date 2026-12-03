"""Simulated failing changes as extra training rows."""
import json
import tempfile
import unittest
from pathlib import Path

from tsel import types as t
from tsel.modules.history.simulated_json import SimulatedJson
from tsel.modules.risk.from_rounds import FromRounds
from tsel.pipelines.tools import Simulated
from tsel.pipelines.train import train
from tsel.pipelines.update_after_merge import update
from tsel.ports.history import HistoryError

from .. import fakes
from ..contract.helpers import day
from .test_pipelines import A, FILES, make_tools, make_vcs, results


class Recording(fakes.FakeRisk):
    def train(self, rows, labels, weights, base=None):
        self.seen = (rows, labels, weights)
        return super().train(rows, labels, weights, base)


def change(sha, source):
    return t.SimulatedChange(sha, source, source, [t.TestRun(A, sha, day(0), "failed", 1.0)])


class TrainWithSimulatedTest(unittest.TestCase):
    def setUp(self):
        files = FILES + [{"a.c": "broken", "test/a.c": "a"}] * 2
        self.tools = make_tools(make_vcs(files))
        self.tools.training_set, self.tools.risk = FromRounds(), Recording()
        self.tools.risk_by_name = lambda name: self.tools.risk
        # c4 was made from the recorded c1, c5 from c3, of which nothing is recorded
        self.tools.simulated = Simulated([change("c4", "c1"), change("c5", "c3")], 0.5, 0.25)
        update(self.tools, "c1", results((A, "passed")), training=False)

    def test_rows_of_changes_made_from_recorded_commits_are_added_with_their_weight(self):
        train(self.tools)
        rows, labels, weights = self.tools.risk.seen
        self.assertEqual((rows.tests, labels, weights), ([A, A], [False, True], [1.0, 0.25]))

    def test_simulated_runs_are_no_history(self):
        train(self.tools)
        self.assertEqual([r.commit for r in self.tools.store.runs(provisional=None)], ["c1"])
        self.assertEqual([r.commit for r in self.tools.store.rounds()], ["c1"])

    def test_the_inputs_of_a_simulated_change_are_built_once(self):
        asked = []
        diff = self.tools.vcs.diff
        self.tools.vcs.diff = lambda base, head: asked.append(head) or diff(base, head)
        train(self.tools)
        train(self.tools)
        self.assertEqual(asked, ["c4"])


class SimulatedJsonTest(unittest.TestCase):
    def test_reads_the_generator_format(self):
        entry = {"sha": "s", "parent": "p", "date": "2030-01-01T00:00:00Z", "full_run": True,
                 "runs": [{"test": A, "outcome": "failed"}], "simulated": {"source_commit": "p"}}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sim.json"
            path.write_text(json.dumps({"commits": [entry]}), encoding="utf-8")
            found, = SimulatedJson(path).changes()
            self.assertEqual((found.sha, found.parent, found.source_commit, found.runs[0].outcome),
                             ("s", "p", "p", "failed"))
            del entry["parent"]
            path.write_text(json.dumps({"commits": [entry]}), encoding="utf-8")
            with self.assertRaises(HistoryError):
                SimulatedJson(path)


if __name__ == "__main__":
    unittest.main()
