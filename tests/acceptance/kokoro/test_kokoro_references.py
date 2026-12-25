"""TC-KOK-010, TC-KOK-011, TC-KOK-017: MIA after the separation does what she did at the cut (G-V4.KOKORO, A-351; OC-1, HR-015, REQ-KOK-040, 041, 044).
The references were recorded at the cut by `tools/record_kokoro_references.py` (`tests/helpers/kokoro_refs/`, protected); the scenarios are those of
`tests/helpers/kokoro_corpus.py`. The living store's copy (`~/mia-kokoro-ref/live-store.tar`, or MIA_KOKORO_LIVE_TAR) must be the one recorded:
its sha256 is in the reference. Scripted model only.
Red until the owner installs the references at the cut; green right after (same code), and it must stay green after every task of SEAMS and FOLDER.
Run with: python tests/acceptance/kokoro/test_kokoro_references.py"""
import json
import os
import sys
import tarfile
import tempfile
import time
import unittest
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))

import kokoro_core as kc                              # noqa: E402
import kokoro_corpus as corpus                        # noqa: E402
from markers import mark                              # noqa: E402

NO_TEXTS = "texts were not stored for this run"       # how today's replay names a run whose texts are missing (reproduce.py, P3)


def references(test):
    path = os.path.join(corpus.REFERENCES, "references.json")
    kc.need(test, os.path.exists(path), "the references at the cut (tests/helpers/kokoro_refs/)", "A-351, recorded at the cut")
    with open(path, encoding="utf-8") as fp:
        return json.load(fp)


def live(test, refs, work):
    """the living store's copy unpacked into `work`, after checking that it is the copy the references were recorded on"""
    if not os.path.exists(corpus.LIVE_TAR):
        test.skipTest("no copy of the living store on this machine (%s)" % corpus.LIVE_TAR)
    test.assertEqual(corpus.file_sha256(corpus.LIVE_TAR), refs["header"]["live_tar_sha256"], "the living store's copy is not the one recorded at the cut")
    return corpus.live_copy(work)


def differing(expected, found):
    """the keys whose values differ or that one side lacks"""
    return sorted(k for k in set(expected) | set(found) if expected.get(k) != found.get(k))


def unlike_their_files(root):
    """the records of a files store of which some version reads through the storage layer other than its file holds it"""
    layer = corpus.mia_agent.Storage(kc.module("storage_files").FileBackend(root))
    found = []
    for table in sorted(name for name in os.listdir(root) if os.path.isdir(os.path.join(root, name))):
        for record_id in sorted(layer.ids(table)):
            with open(os.path.join(root, table, quote(record_id, safe="") + ".json"), encoding="utf-8") as fp:
                entries = json.load(fp)
            read = [layer.get(table, record_id, version) for version in range(1, len(entries) + 1)]
            if read != entries or layer.get(table, record_id) != entries[-1]:
                found.append("%s/%s" % (table, record_id))
    return found


class SameAsAtTheCut(unittest.TestCase):
    @mark.req("REQ-KOK-040")
    def test_records_written_before_the_separation_are_read_unchanged(self):
        """TC-KOK-010 (REQ-KOK-040): every record of the golden store and of the living store's copy reads as at the cut, and the read writes nothing.
        Example: cp2.multi has 8 versions with the recorded sha256; the files of both stores are byte for byte the same before and after the read."""
        # Given: the references, the golden store as built at the cut and the living store's copy
        refs = references(self)
        with tempfile.TemporaryDirectory(prefix="kok-read-") as work:
            with tarfile.open(os.path.join(corpus.REFERENCES, "golden-store.tar")) as tar:
                tar.extractall(work, filter="data")
            stores = {"golden": os.path.join(work, "golden"), "live": os.path.join(live(self, refs, os.path.join(work, "live")), "db")}
            before = {name: corpus.tree_digest(root) for name, root in stores.items()}
            # When: the core reads every record of both stores
            readings = {name: corpus.store_reading(root) for name, root in stores.items()}
            # Then: each record equals its reference, every version read holds what its file holds, and no file changed
            for name in stores:
                self.assertEqual(differing(refs["store_reading"][name], readings[name]), [], "tables of the %s store that differ" % name)
                self.assertEqual(readings[name], refs["store_reading"][name])
                self.assertEqual(unlike_their_files(stores[name]), [], "records of the %s store read other than stored" % name)
            self.assertEqual({name: corpus.tree_digest(root) for name, root in stores.items()}, before)

    @mark.req("REQ-KOK-041", "REQ-KOK-044")
    def test_recorded_runs_replay_as_at_the_cut(self):
        """TC-KOK-011 (REQ-KOK-041, REQ-KOK-044): every recorded run of MIA's living store replays with the outcome it had at the cut, and a run whose
        texts are missing is named not replayable.
        Example: the 657 runs reproduced at the cut are reproduced again; a review_abstract run without its texts says "texts were not stored for this run"."""
        # Given: the references and the runs and texts of the living store's copy
        refs = references(self)
        with tempfile.TemporaryDirectory(prefix="kok-replay-") as work:
            copy = live(self, refs, work)
            # When: every run is replayed offline on MIA's core
            outcomes = corpus.replay_outcomes(os.path.join(copy, "runs"), os.path.join(copy, "store"))
            # Then: each run has its outcome of the cut
            self.assertEqual(differing(refs["replay"], outcomes), [], "runs whose replay differs from the cut")
            # Given: a run that replayed at the cut, now without its texts
            reproduced = sorted(run for run, outcome in refs["replay"].items() if outcome == "reproduced")
            self.assertTrue(reproduced, "no reproduced run in the reference")
            record = next(r for r in kc.module("run_log").RunLog(os.path.join(copy, "runs"), time.time).read() if r["id"] == reproduced[0])
            empty = kc.module("content_store").ContentStore(os.path.join(work, "empty"), time.time)
            # When: it is replayed / Then: it is not reproduced, and the replay names the missing texts
            result = kc.module("reproduce").reproduce(record, empty, lambda model, tools: corpus.mia_core(os.path.join(work, "core"), model, tools))
            self.assertFalse(result["reproduced"])
            self.assertIn(NO_TEXTS, " ".join(d["what"] for d in result["divergences"]))

    @mark.req("HR-015")
    def test_mia_makes_the_same_model_requests_and_gives_the_same_results(self):
        """TC-KOK-017 (HR-015, OC-1): every scenario of the corpus makes the model requests and gives the results recorded at the cut.
        Example: skill/converted/verify_claim makes 1 model call with the recorded messages, schema and options and answers "supported"."""
        # Given: the references and MIA's conversion records from the living store's copy
        refs = references(self)
        with tempfile.TemporaryDirectory(prefix="kok-corpus-") as work:
            copy = live(self, refs, work)
            # When: the corpus runs on a scripted model
            found = corpus.scenarios(os.path.join(copy, "conversion"))
        # Then: no scenario differs in its requests, tool calls or results
        self.assertEqual(len(found), refs["header"]["scenarios"])
        self.assertEqual(differing(refs["corpus"], found), [], "scenarios that differ from the cut")


if __name__ == "__main__":
    unittest.main()
