"""
Acceptance tests of G-V4.CONTEXT, the graph model keeps the header of a context graph: TC-WFM-189 to TC-WFM-191 (REQ-WFM-169 to REQ-WFM-171).

Every check runs on a files store in a new temporary folder, through the real Storage layer and the real Workflow management (TR-CONTEXT-004);
the graph is `ctx.lookup` of prototype round 06 (TR-CONTEXT-002), its budget set to 2000 where the scenario says so. Expected values are exact
(TR-CONTEXT-001).

Run with: python tests/acceptance/test_context_graph_model.py
"""

import copy
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))

from markers import mark                                       # noqa: E402
from context_graphs import CATEGORIES, RELATIONS, files_model, item, lookup   # noqa: E402

HEADER_FIELDS = ("categories", "relations", "budget")


def lookup_2000():
    """ctx.lookup with the budget 2000 of the scenarios of TC-WFM-189 and TC-WFM-190"""
    graph = lookup()
    graph["budget"] = 2000
    return graph


def header_of(store, graph_id, version):
    """the data of the header record of that version, as the Storage layer keeps it"""
    return store.get("graphs", graph_id, version)["doc"]["data"]


class HeaderKeptAndRead(unittest.TestCase):
    """Group HD of G-V4.CONTEXT: the header of a context graph is kept with every version and read with it."""

    @mark.req("REQ-WFM-169")
    def test_the_header_is_kept_with_the_graph(self):
        """TC-WFM-189: a changed budget alone makes version 2 with that budget in its header; version 1 keeps 2000; an unchanged save makes no version.

        Example: ctx.lookup saved with budget 2000, then 1000, then 1000 again -> versions 1 and 2 only, budget 2000 and 1000 in their headers.
        """
        # Given: a throw-away files store with ctx.lookup saved once, budget 2000 (version 1)
        store, model = files_model(self)
        first = model.save_graph(lookup_2000())
        self.assertEqual((first.saved, first.version), (True, 1), first)
        # When: it is saved with budget 1000 and nothing else changed, then saved again unchanged
        changed = lookup_2000()
        changed["budget"] = 1000
        second = model.save_graph(changed)
        third = model.save_graph(copy.deepcopy(changed))
        # Then: version 2 holds budget 1000 in its header and version 1 still holds 2000
        self.assertEqual((second.saved, second.version), (True, 2), second)
        self.assertEqual((header_of(store, "ctx.lookup", 1).get("budget"), header_of(store, "ctx.lookup", 2).get("budget")), (2000, 1000))
        # And: the categories and relations are in the header of both versions
        for version in (1, 2):
            self.assertEqual((header_of(store, "ctx.lookup", version).get("categories"), header_of(store, "ctx.lookup", version).get("relations")),
                               (CATEGORIES, RELATIONS))
        # And: the unchanged save makes no new version
        self.assertEqual((third.saved, third.version, len(store.history("graphs", "ctx.lookup"))), (True, 2, 2))

    @mark.req("REQ-WFM-170")
    def test_the_header_is_read_with_every_version(self):
        """TC-WFM-190: versions 1 and 2 read with budget 2000 and 1000 and with categories and relations at the top; a graph saved without them reads without the three keys.

        Example: read_graph("ctx.lookup", 1)["budget"] == 2000, read_graph("ctx.lookup", 2)["budget"] == 1000.
        """
        # Given: the store of TC-WFM-189 (ctx.lookup at budget 2000, then 1000), and a context graph saved without categories, relations and budget
        store, model = files_model(self)
        model.save_graph(lookup_2000())
        changed = lookup_2000()
        changed["budget"] = 1000
        self.assertEqual(model.save_graph(changed).version, 2)
        bare ={key: value for key, value in lookup("ctx.bare").items() if key not in HEADER_FIELDS}
        bare["nodes"], bare["edges"] = [], []
        self.assertTrue(model.save_graph(bare).saved)
        # When: versions 1 and 2 of ctx.lookup and the second graph are read
        one, two, read_bare = model.read_graph("ctx.lookup", 1), model.read_graph("ctx.lookup", 2), model.read_graph("ctx.bare")
        # Then: version 1 has budget 2000 and version 2 has 1000, both with the categories and relations at the top of the graph
        self.assertEqual([(g.get("budget"), g.get("categories"), g.get("relations")) for g in (one, two)],
                         [(2000, CATEGORIES, RELATIONS), (1000, CATEGORIES, RELATIONS)])
        # And: the second graph has none of the three keys
        self.assertEqual([key for key in HEADER_FIELDS if key in read_bare], [])

    @mark.req("REQ-WFM-171")
    def test_each_step_is_checked_against_its_own_graphs_categories(self):
        """TC-WFM-191: a topic step without its required title is refused by the category rule and nothing is written; with a title the graph is saved.

        Example: ctx.lookup plus {"id": "t.new", "data": {"type": "topic", "source": "x"}} -> refused, rules [category ["t.new"]], no version.
        """
        # Given: ctx.lookup with an added topic step that has a source note but no title, and the same with a title
        store, model = files_model(self)
        without = lookup()
        without["nodes"].append({"id": "t.new", "data": {"type": "topic", "source": "x"}})
        with_title = lookup()
        with_title["nodes"].append({"id": "t.new", "data": {"type": "topic", "source": "x", "title": "ice"}})
        # When: it is saved, then saved again with a title
        refused = model.save_graph(without)
        ids_after_refusal = list(store.ids("graphs"))
        saved = model.save_graph(with_title)
        # Then: the first save is refused with the category rule naming the step and writes no version
        self.assertEqual((refused.saved, refused.version, refused.rules), (False, None, [item("category", ["t.new"])]))
        self.assertNotIn("ctx.lookup", ids_after_refusal)
        # And: the second save writes version 1
        self.assertEqual((saved.saved, saved.version), (True, 1), saved)

if __name__ == "__main__":
    unittest.main()
