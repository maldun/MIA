"""
Acceptance tests of G-V4.REVIEWCTX, the review's own graph in the editor and in a run: TC-RCX-002 (REQ-RCX-004, REQ-RCX-005, REQ-RCX-013). The store is a
real graph model over a throw-away files store (TR-RCX-004: nothing of the checkout or the owner's data is touched); the run goes through `Core` on the real
`skills/` and `library/` of the checkout with a scripted model, so the run check is red until the new versions exist. The editor half uses what exists
today (the save path, the restore, the rules of the context kind).
Run with: python tests/acceptance/test_reviewctx_editor.py
"""
import copy
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))

from markers import mark                                        # noqa: E402
import core_stores                                              # noqa: E402
import graph_api_v2                                             # noqa: E402
import graph_model                                              # noqa: E402
import reviewctx_fixtures as fx                                 # noqa: E402
from storage import Storage                                     # noqa: E402


class ReviewGraphInTheEditor(unittest.TestCase):
    """TC-RCX-002"""

    def setUp(self):
        self.storage = Storage(core_stores.fresh_backend("files", self))
        self.model = graph_model.GraphModel(self.storage, author="owner")
        first = self.model.save_graph(fx.review_graph())
        self.assertEqual((first.saved, first.version), (True, 1), first)

    def changed(self):
        """ctx.review with one more confirmed item"""
        graph = copy.deepcopy(fx.review_graph())
        graph["nodes"].append(fx.item("r3", "REVIEWRULE-2 exclude retracted work"))
        return graph

    @mark.req("REQ-RCX-004")
    def test_a_kept_change_is_a_new_version_and_a_restore_gives_the_earlier_text(self):
        """TC-RCX-002: a kept change is version 2; the restore of version 1 is version 3 whose text equals version 1.
        Example: save with REVIEWRULE-2 added -> versions 1, 2; restore of 1 -> version 3 equal to version 1 (nothing deleted)."""
        # Given a store holding version 1 of ctx.review
        # When the owner's change is kept, then version 1 is restored
        kept = self.model.save_graph(self.changed())
        restored = graph_api_v2.restore_version(self.storage, "ctx.review", 1, "owner", "back to the first text")
        # Then there are three versions: the change is version 2 and the restore is a new version 3, nothing is deleted
        self.assertEqual((kept.saved, kept.version), (True, 2), kept)
        self.assertEqual((restored["version"], restored["restored"], restored["changed"]), (3, 1, True))
        self.assertEqual([v["version"] for v in self.model.graph_versions("ctx.review")], [1, 2, 3])
        # And the newest text equals version 1, byte for byte
        text = lambda version: json.dumps(self.model.read_graph("ctx.review", version), sort_keys=True)      # noqa: E731
        self.assertEqual(text(3), text(1))
        self.assertNotEqual(text(2), text(1))

    @mark.req("REQ-RCX-005")
    def test_a_change_that_breaks_a_rule_is_refused_and_names_the_rule(self):
        """TC-RCX-002: removing a source note is refused with the rule `source_note`, and the versions stay.
        Example: ctx.review with the source of REVIEWRULE-1 removed -> saved False, rule source_note named, still one version."""
        # Given a store holding version 1 of ctx.review
        broken = copy.deepcopy(fx.review_graph())
        del broken["nodes"][0]["data"]["source"]
        # When the change is attempted
        result = self.model.save_graph(broken)
        # Then it is refused with the rule named, and the versions are unchanged
        self.assertFalse(result.saved)
        self.assertIn("source_note", [item["rule"] for item in (result.rules or [])], result)
        self.assertEqual([v["version"] for v in self.model.graph_versions("ctx.review")], [1])

    @mark.req("REQ-RCX-013")
    def test_a_read_without_a_version_gives_the_newest_version(self):
        """TC-RCX-002: the read stage with no version in its descriptor gives the items of the newest version.
        Example: versions 1 and 2 stored -> read of ctx.review without a version names version 2 and holds REVIEWRULE-2."""
        # Given two stored versions of ctx.review
        self.model.save_graph(self.changed())
        # When the read stage reads it with no version in the descriptor
        import context_builder as cb
        got = cb.read_context(cb.StoredContexts(self.model), {"graph": "ctx.review", "budget": 800}, "retracted work")
        # Then it names version 2 and gives the item that only version 2 has
        self.assertEqual((got["event"]["graph"], got["event"]["version"]), ("ctx.review", 2))
        self.assertIn("REVIEWRULE-2", got["text"])

    @mark.req("REQ-RCX-013")
    def test_a_run_reads_the_newest_version_of_the_review_graph(self):
        """TC-RCX-002: after a second version is kept, a review run reads version 2 of ctx.review.
        Example: review_full after the change -> the first read of the record is (ctx.review, 2) and REVIEWRULE-2 is in the prompt."""
        # Given a real store with two versions of ctx.review (the other graphs are not there: their reads end in an empty paragraph)
        self.model.save_graph(self.changed())
        model = fx.Model()
        core = fx.make_core(self.model, model)
        # When review_full runs
        result = fx.run_consumer(core, "review_full", fx.Q_OPT)
        # Then it is done and its first read names ctx.review at version 2, and the prompt holds the item of version 2
        self.assertEqual((result.status, result.error), ("done", None))
        events = fx.read_events(fx.last_record(core))
        self.assertTrue(events and events[0], events)
        self.assertEqual(events[0][:2], ("ctx.review", 2))
        self.assertIn("REVIEWRULE-2", fx.paragraph(model.prompts[-1], fx.H_REVIEW))

    @mark.req("REQ-RCX-013")
    def test_no_review_pipeline_names_a_version(self):
        """TC-RCX-002: the descriptor of the read of ctx.review in the five changed pipelines has no `version`.
        Example: review.full's new version -> {"graph": "ctx.review", "budget": 800} and nothing else about a version."""
        for name in ("review_abstract", "review_full", "review_section", "review_keywords", "research"):
            with self.subTest(skill=name):
                # Given the pipeline the skill file names now
                header = fx.skill_header(fx.own_file("skills/%s.md" % name))
                pipeline = json.loads(fx.own_file(fx.pipeline_path(*fx.pipeline_ref(header))))
                # When its read nodes are listed
                reads = [n["wire"]["descriptor"] for n in fx.read_nodes(pipeline) if n["wire"]["descriptor"].get("graph") == "ctx.review"]
                # Then ctx.review is read once, with no version in the descriptor
                self.assertEqual(len(reads), 1)
                self.assertNotIn("version", reads[0])


if __name__ == "__main__":
    unittest.main()
