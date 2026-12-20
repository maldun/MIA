"""The log of the runs (run_log.py, ui/REQUIREMENTS_CORE.md 9, EL1): clipping, the run record, feedback and signals joined by read(), the counts per rule.
Characterization tests written before the module moved to the quality standard (G-V4.KOKORO.FOLDER T-12). Run with: python tests/test_run_log.py"""
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from run_log import MAX_TEXT, RunLog, utc_stamp      # noqa: E402

NOW = 1_750_000_000.0          # 2025-06-15T15:06:40Z


class Helpers(unittest.TestCase):
    def test_utc_stamp_formats_a_time_and_defaults_to_now(self):
        """Example: utc_stamp(0) -> 1970-01-01T00:00:00Z; utc_stamp() is a stamp of the same shape."""
        self.assertEqual(utc_stamp(0), "1970-01-01T00:00:00Z")
        self.assertEqual(utc_stamp(NOW), "2025-06-15T15:06:40Z")
        self.assertRegex(utc_stamp(), r"\A\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ\Z")


class Records(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="run-log-")
        self.addCleanup(shutil.rmtree, self.folder, True)
        self.log = RunLog(self.folder, clock=lambda: NOW)

    def test_a_started_run_has_its_identity_and_is_written_only_when_finished(self):
        """Example: start(...) -> record with id r-20250615150640-xxxx, the fields handed in, no file; finish -> one line with status, output, seconds."""
        # Given: a run started with every field
        run = self.log.start("chat", "chat", 2, pipeline="chat.single", pipeline_version=5, model="m1", input={"text": "hi"}, uses=["a@1", "b@2"])
        # Then: the record has them and nothing is on disk
        self.assertRegex(run.id, r"\Ar-20250615150640-[0-9a-f]{4}\Z")
        record = run.record
        self.assertEqual((record["kind"], record["created"], record["task"], record["skill"], record["skill_version"]), ("run", "2025-06-15T15:06:40Z", "chat", "chat", 2))
        self.assertEqual((record["pipeline"], record["pipeline_version"], record["model"], record["input"], record["uses"]), ("chat.single", 5, "m1", {"text": "hi"}, ["a@1", "b@2"]))
        self.assertFalse(os.path.exists(self.folder) and os.listdir(self.folder))
        # When: it ends
        run.event({"node": "n", "text": "x"})
        run.finish("ok", {"answer": "yes"}, seconds=1.23456, error=None)
        # Then: one line in the file of the month
        with open(os.path.join(self.folder, "runs-2025-06.jsonl"), encoding="utf-8") as fp:
            lines = fp.read().splitlines()
        written = json.loads(lines[0])
        self.assertEqual(len(lines), 1)
        self.assertEqual((written["status"], written["output"], written["seconds"], written["error"], written["events"]), ("ok", {"answer": "yes"}, 1.235, None, [{"node": "n", "text": "x"}]))

    def test_long_texts_are_cut_and_other_values_become_text(self):
        """Example: a text of MAX_TEXT + 5 characters -> cut with a note; a tuple -> list; a set -> its text; None, bool, numbers stay."""
        run = self.log.start("t", input={"long": "x" * (MAX_TEXT + 5), "pair": (1, "a"), "flag": True, "none": None, "num": 2.5, 3: "key", "odd": {1}})
        recorded = run.record["input"]
        self.assertEqual(recorded["long"], "x" * MAX_TEXT + "…[+5 characters]")
        self.assertEqual((recorded["pair"], recorded["flag"], recorded["none"], recorded["num"], recorded["3"], recorded["odd"]), ([1, "a"], True, None, 2.5, "key", "{1}"))

    def test_read_joins_feedback_and_signals_to_their_runs_oldest_first(self):
        """Example: two runs, a note on the first, a penalty on the second, a note for an unknown run -> joined as "feedback" and "signals"; limit keeps the newest."""
        first, second = self.log.start("a"), self.log.start("b")
        first.finish("ok")
        second.finish("ok")
        self.log.add_feedback(first.id, "thumb", "up", note="good")
        self.log.add_feedback("r-unknown", "thumb", "down")
        self.log.add_signal(second.id, "rule.x", node="n1", detail="d", span=[1, 2])
        runs = self.log.read()
        self.assertEqual([r["task"] for r in runs], ["a", "b"])
        self.assertEqual([(f["type"], f["value"], f["note"]) for f in runs[0]["feedback"]], [("thumb", "up", "good")])
        signal = runs[1]["signals"][0]
        self.assertEqual((signal["rule"], signal["sign"], signal["node"], signal["detail"], signal["span"]), ("rule.x", "penalty", "n1", "d", [1, 2]))
        self.assertNotIn("signals", runs[0])
        self.assertEqual([r["task"] for r in self.log.read(limit=1)], ["b"])

    def test_signals_are_counted_per_rule_and_run(self):
        """Example: 2 penalties and 1 reward for rule.a over 2 runs, 1 reward for rule.b -> {"rule.a": penalty 2, reward 1, runs 2, "rule.b": ...}."""
        one, two = self.log.start("a"), self.log.start("b")
        self.log.add_signal(one.id, "rule.a")
        self.log.add_signal(one.id, "rule.a", sign="reward")
        self.log.add_signal(two.id, "rule.a")
        self.log.add_signal(two.id, "rule.b", sign="reward")
        self.assertEqual(self.log.signals_by_rule(), {"rule.a": {"penalty": 2, "reward": 1, "runs": 2}, "rule.b": {"penalty": 0, "reward": 1, "runs": 1}})

    def test_an_empty_or_missing_folder_reads_as_nothing(self):
        """Example: no folder yet -> read() [] and signals_by_rule() {}."""
        self.assertEqual((self.log.read(), self.log.signals_by_rule()), ([], {}))

    def test_a_half_written_line_and_other_files_do_not_hide_the_rest(self):
        """Example: a broken JSON line and notes.txt in the folder -> the good runs are still read and counted."""
        run = self.log.start("a")
        run.finish("ok")
        self.log.add_signal(run.id, "rule.a")
        with open(os.path.join(self.folder, "runs-2025-06.jsonl"), "a", encoding="utf-8") as fp:
            fp.write('{"kind": "run", "id": "half\n')
        with open(os.path.join(self.folder, "notes.txt"), "w", encoding="utf-8") as fp:
            fp.write("{}")
        self.assertEqual([r["id"] for r in self.log.read()], [run.id])
        self.assertEqual(self.log.signals_by_rule()["rule.a"]["penalty"], 1)

    def test_files_are_named_by_the_month_of_the_clock(self):
        """Example: clock in 2025-06 then 2025-07 -> runs-2025-06.jsonl and runs-2025-07.jsonl."""
        times = iter([NOW, NOW, NOW + 40 * 86400, NOW + 40 * 86400])
        log = RunLog(self.folder, clock=lambda: next(times))
        log.start("a").finish("ok")
        log.start("b").finish("ok")
        self.assertEqual(sorted(os.listdir(self.folder)), ["runs-2025-06.jsonl", "runs-2025-07.jsonl"])


if __name__ == "__main__":
    unittest.main()
