"""IF-203 v4, stored graphs in snapshots (G-V4.GRAPHSTORE.MIGRATION, A-240; golden 17 by A-244): golden 13 to 17 against the mock (stage 1) and the real Workflow
management (stage 2, red until MIGRATION's snapshot task builds it). Protected after the Plan gate. The v2 and v3 rows
(test_if_203_v2_snapshots.py) stay as they are: v4 adds, it changes nothing for the library kinds (TR-MIGRATION-010).
The v2 suite already uses the numbers TC-IF-203-10 to 17, so the rows here are TC-IF-203-18 to 22 (D-571), marked "(v4)".
Golden 16 needs the context graph header of IF-301 v6 (G-V4.CONTEXT); it is skipped, on both sides, until the rule set has the context rule
`source_note` (found by the feature, not by a version text).

Each provider gives the library operations of IF-203 and a test side for the stored graphs: save_graph, plant_version (a version below the save
path), read_graph, graph_versions, change (the record of changes), put_snapshot (a snapshot record with a chosen item order) and moved (the state
after the move and the removal of one old record: the stored version, its `migrate` record of IF-302 v16, the old record gone) and retired (an
old record removed without a move, as the removal does with a derived document; A-244). On the real side
that is CORE's GraphModel and the backend, in a new files store.
Run with: python tests/acceptance/contract/test_if_203_v4_graph_snapshots.py"""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers", "mocks"))
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers", "mocks"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))

from contract import contract, each_provider                    # noqa: E402
from markers import mark                                        # noqa: E402
from errors import ServiceError                                 # noqa: E402
from if_203_graph_snapshots import GraphSnapshotLibraryMock     # noqa: E402

IF = "IF-203"
OWNER = "anna"
_folders = []


def tearDownModule():
    for folder in _folders:
        shutil.rmtree(folder, True)


def context_rules_of_v6():
    """True once the rule set checks context graphs as IF-301 v6 does (the rule `source_note` of G-V4.CONTEXT)"""
    import graph_rule_set
    return "source_note" in graph_rule_set.kinds().get("context", {}).get("rules", [])


class RealGraphLibrary:
    """IF-203 v4 on the real WorkflowLibrary over a new files store, its errors as ServiceError; the stored graphs through CORE's GraphModel and,
    below the save path, the backend itself"""

    def __init__(self):
        from mia_agent import Storage
        from storage_files import FileBackend
        from workflow_library import WorkflowLibrary, WorkflowLibraryError
        folder = tempfile.mkdtemp(prefix="if203-v4-")
        _folders.append(folder)
        self.backend = FileBackend(folder)
        self.storage = Storage(self.backend)
        self._library_error = WorkflowLibraryError
        self._library = WorkflowLibrary(self.storage, is_owner=lambda account: account == OWNER, pins={"MP-light": "gemma4:12b-it-qat"})

    def __getattr__(self, name):
        method = getattr(self._library, name)

        def call(*args, **kwargs):
            try:
                return method(*args, **kwargs)
            except self._library_error as err:
                raise ServiceError(err.code, rule=err.rule, detail=err.detail) from err
        return call

    def _model(self, author=OWNER):
        from graph_model import GraphModel
        return GraphModel(self.storage, author)

    def save_graph(self, graph, author):
        result = self._model(author).save_graph(graph)
        if not result.saved:
            raise AssertionError("the graph %s was not saved: %s" % (graph["id"], result.rules or result.rule))
        return result.version

    def _append(self, table, record_id, doc, author="planted"):
        version = len(self.backend.versions(table, record_id)) + 1
        self.backend.append(table, record_id, {"id": record_id, "version": version, "author": author, "time": "2026-11-28T12:00:00", "doc": doc})
        return version

    def plant_version(self, graph):
        """the graph as a new version, written straight through the backend: members first, then the header, no rule checked"""
        context = graph.get("kind") == "context"
        tables = ("context_nodes", "context_edges") if context else ("graph_nodes", "graph_edges")
        scoped = lambda local: "%s/%s" % (graph["id"], local)      # noqa: E731
        pins = {"nodes": [], "edges": []}
        for node in graph["nodes"]:
            pins["nodes"].append({"id": scoped(node["id"]), "version": self._append(tables[0], scoped(node["id"]), dict(node, id=scoped(node["id"])))})
        for edge in graph["edges"]:
            doc = dict(edge, id=scoped(edge["id"]), **{"from": scoped(edge["from"]), "to": scoped(edge["to"])})
            pins["edges"].append({"id": scoped(edge["id"]), "version": self._append(tables[1], scoped(edge["id"]), doc)})
        header = {k: v for k, v in graph.items() if k not in ("id", "kind", "nodes", "edges")}
        return self._append("graphs", graph["id"], {"id": graph["id"], "data": dict(header, kind="context" if context else "workflow", **pins)})

    def read_graph(self, graph_id, version=None):
        return self._model().read_graph(graph_id, version)

    def graph_versions(self, graph_id):
        try:
            return [v["version"] for v in self._model().graph_versions(graph_id)]
        except Exception:      # not_found: no version
            return []

    def change(self, graph_id, version):
        return self.storage.get("graph_changes", "%s/%d" % (graph_id, version))["doc"]

    def put_snapshot(self, doc):
        self.storage.put("snapshots", doc["name"], doc, doc["author"])

    def moved(self, kind, record_id, version, graph):
        number = self.save_graph(graph, "migration")
        self._append("graph_changes", "%s/%d" % (graph["id"], number), {
            "graph": graph["id"], "version": number, "from_version": number - 1, "kind": "migrate",
            "entries": [{"n": 1, "op": "migrate", "source_table": kind, "source_id": record_id, "source_version": version,
                         "source_author": "library", "source_time": "2026-10-28T09:00:00"}]}, author="migration")
        self.backend.remove(kind, record_id)

    def retired(self, kind, record_id):
        self.backend.remove(kind, record_id)


def make(kind):
    return GraphSnapshotLibraryMock(owner=OWNER) if kind == "mock" else RealGraphLibrary()


def graph(graph_id, description="", tool="tool.v1"):
    """a sound workflow graph of the stored form: data -> transform -> data"""
    return {"id": graph_id, "context_graph_id": "", "testbench_id": "", "description": description,
            "nodes": [{"id": "var.in", "data": {"type": "data"}}, {"id": "step.do", "data": {"type": "transform", "toolbox_id": tool}},
                      {"id": "var.out", "data": {"type": "data"}}],
            "edges": [{"id": "e1", "from": "var.in", "to": "step.do", "data": {}}, {"id": "e2", "from": "step.do", "to": "var.out", "data": {}}]}


def cycle(graph_id):
    """d1 -> t1 -> d1: breaks `cycle` under today's rules"""
    return {"id": graph_id, "context_graph_id": "", "testbench_id": "", "description": "a circle",
            "nodes": [{"id": "d1", "data": {"type": "data"}}, {"id": "t1", "data": {"type": "transform", "toolbox_id": "tool.t"}}],
            "edges": [{"id": "e1", "from": "d1", "to": "t1", "data": {}}, {"id": "e2", "from": "t1", "to": "d1", "data": {}}]}


def content(stored):
    return {k: v for k, v in stored.items() if k != "id"}


def outcome(call):
    """the answer of a call, or ("error", code, rule, detail): a wrong error then fails the comparison instead of stopping the test"""
    try:
        return call()
    except ServiceError as err:
        return ("error", err.code, err.rule, err.detail)


def restore_entry(target, name):
    return {"n": 1, "op": "restore", "target": target, "before": None, "after": None, "reason": "restore of %s" % name}


@contract
class GraphSnapshotsContract(unittest.TestCase):
    @mark.req("IF-203", "REQ-WFM-222", "REQ-WFM-223")
    @each_provider(IF, make)
    def test_a_snapshot_names_each_stored_graph_and_a_restore_adds_a_version(self, lib):
        """TC-IF-203-18 (v4) golden 13: g1 (version 3) and g2 (version 1); snapshot s has {graphs, g1, 3} and {graphs, g2, 1}; g1 saved twice more;
        the restore gives g1 version 6 with the content of version 3 and a restore record g1/6 targeting 3; g2 gets no version.
        Example: change("g1", 6) == {"graph": "g1", "version": 6, "from_version": 5, "kind": "restore", "entries": [{"n": 1, "op": "restore", "target": 3, ...}]}."""
        # Given g1 in three versions and g2 in one
        for n in (1, 2, 3):
            lib.save_graph(graph("g1", "version %d" % n), OWNER)
        lib.save_graph(graph("g2", "only"), OWNER)
        # When the owner takes s, g1 is saved twice more and s is restored
        lib.snapshot("s", OWNER)
        items = sorted((i for i in lib.read_snapshot("s")["items"] if i["kind"] == "graphs"), key=lambda i: i["id"])
        for n in (4, 5):
            lib.save_graph(graph("g1", "version %d" % n), OWNER)
        answer = outcome(lambda: lib.restore_snapshot("s", OWNER))
        # Then the snapshot names both graphs with their newest versions
        self.assertEqual(items, [{"kind": "graphs", "id": "g1", "version": 3}, {"kind": "graphs", "id": "g2", "version": 1}])
        # And g1 version 6 has the content of version 3 with one restore entry; g2 has no new version
        self.assertEqual(answer, {"kept_as": "before restore of s"})
        self.assertEqual((lib.graph_versions("g1"), lib.graph_versions("g2")), ([1, 2, 3, 4, 5, 6], [1]))
        self.assertEqual(content(lib.read_graph("g1", 6)), content(lib.read_graph("g1", 3)))
        self.assertEqual(lib.change("g1", 6), {"graph": "g1", "version": 6, "from_version": 5, "kind": "restore", "entries": [restore_entry(3, "s")]})

    @mark.req("IF-203", "REQ-WFM-224")
    @each_provider(IF, make)
    def test_a_version_that_breaks_a_rule_puts_every_graph_back(self, lib):
        """TC-IF-203-19 (v4) golden 14: the snapshot names g2 version 1, then g1 version 2, which breaks `cycle` today; the restore is invalid with rule
        cycle and detail {graph: g1, version: 2}, and g2's newest content equals its content before the call.
        Example: ("error", "invalid", "cycle", {"graph": "g1", "version": 2})."""
        # Given g2 in two versions, g1 sound in version 1 and with a cycle in version 2 (below the save path), and the snapshot s naming g2@1, g1@2
        lib.save_graph(graph("g2", "A"), OWNER)
        lib.save_graph(graph("g2", "B"), OWNER)
        lib.save_graph(graph("g1", "sound"), OWNER)
        self.assertEqual(lib.plant_version(cycle("g1")), 2)
        lib.put_snapshot({"name": "s", "time": 1.0, "author": OWNER, "items": [{"kind": "graphs", "id": "g2", "version": 1},
                                                                              {"kind": "graphs", "id": "g1", "version": 2}], "pins": {}, "format": 1})
        before = content(lib.read_graph("g2"))
        # When the owner restores s
        answer = outcome(lambda: lib.restore_snapshot("s", OWNER))
        # Then invalid, naming the rule, the graph and the version
        self.assertEqual(answer, ("error", "invalid", "cycle", {"graph": "g1", "version": 2}))
        # And g2's newest content is its content before the call
        self.assertEqual(content(lib.read_graph("g2")), before)

    @mark.req("IF-203", "REQ-WFM-225")
    @each_provider(IF, make)
    def test_an_old_item_restores_the_stored_version_its_migrate_record_names(self, lib):
        """TC-IF-203-20 (v4) golden 15: a snapshot with {workflows, review, 1} taken before the move; after the move, the removal of the old record and
        an edit of review, the restore makes a version with the content of the stored version whose migrate record names workflows, review, 1.
        Example: review versions [1, 2, 3]; content of version 3 == content of version 1."""
        # Given the old review in the library and the snapshot s of it
        lib.save("workflows", "review", {"nodes": [{"id": "q", "kind": "data"}, {"id": "p", "kind": "process"}, {"id": "r", "kind": "data"}],
                                         "edges": [{"from": "q", "to": "p"}, {"from": "p", "to": "r"}]}, OWNER)
        lib.snapshot("s", OWNER)
        self.assertIn({"kind": "workflows", "id": "review", "version": 1}, lib.read_snapshot("s")["items"])
        # And the state after the move and the removal of the old record, then an edit of the stored review
        lib.moved("workflows", "review", 1, graph("review", "moved"))
        lib.save_graph(graph("review", "edited"), OWNER)
        # When the owner restores s
        answer = outcome(lambda: lib.restore_snapshot("s", OWNER))
        # Then review gets version 3 with the content of version 1, the one the migrate record names
        self.assertEqual(answer, {"kept_as": "before restore of s"})
        self.assertEqual(lib.graph_versions("review"), [1, 2, 3])
        self.assertEqual(content(lib.read_graph("review", 3)), content(lib.read_graph("review", 1)))

    @mark.req("IF-203", "REQ-WFM-225")
    @each_provider(IF, make)
    def test_old_items_the_move_did_not_keep_restore_or_are_skipped(self, lib):
        """TC-IF-203-22 (v4, A-244) golden 17: a snapshot names review version 2, whose content equals version 1, and the derived document
        verify_claim; after the move (only review version 1 has a migrate record), the removal of both old records and an edit of review, the
        restore gives review a version with the content of the stored version of review version 1 and names verify_claim as skipped.
        Example: review versions [1, 2, 3]; content of 3 == content of 1; {"kept_as": "before restore of s", "skipped": [{workflows, verify_claim, 1}]}."""
        # Given review in two equal versions, the derived document verify_claim, and the snapshot s of them
        doc = {"nodes": [{"id": "q", "kind": "data"}, {"id": "p", "kind": "process"}, {"id": "r", "kind": "data"}],
               "edges": [{"from": "q", "to": "p"}, {"from": "p", "to": "r"}]}
        lib.save("workflows", "review", doc, OWNER)
        lib.save("workflows", "review", doc, OWNER)
        lib.save("workflows", "verify_claim", dict(doc, skill="verify_claim", pipeline="verify.single@1"), OWNER)
        lib.snapshot("s", OWNER)
        named = [{"kind": "workflows", "id": "review", "version": 2}, {"kind": "workflows", "id": "verify_claim", "version": 1}]
        self.assertTrue(all(item in lib.read_snapshot("s")["items"] for item in named))
        # And the state after the move (version 2 not kept), the removal of both old records, then an edit of the stored review
        lib.moved("workflows", "review", 1, graph("review", "moved"))
        lib.retired("workflows", "verify_claim")
        lib.save_graph(graph("review", "edited"), OWNER)
        # When the owner restores s
        answer = outcome(lambda: lib.restore_snapshot("s", OWNER))
        # Then review gets version 3 with the content of version 1, and verify_claim is skipped with a note
        self.assertEqual(answer, {"kept_as": "before restore of s", "skipped": [named[1]]})
        self.assertEqual(lib.graph_versions("review"), [1, 2, 3])
        self.assertEqual(content(lib.read_graph("review", 3)), content(lib.read_graph("review", 1)))

    @mark.req("IF-203", "REQ-WFM-222", "REQ-WFM-223", "REQ-WFM-224")
    @each_provider(IF, make)
    def test_a_context_graph_header_is_restored_whole_and_an_old_context_graph_is_refused(self, lib):
        """TC-IF-203-21 (v4) golden 16: ctx version 1 has the categories topic and claim and budget 800; version 2 adds a category and budget 1200;
        the restore gives version 3 with exactly the categories, relations and budget of version 1. A context graph stored before IF-301 v6 (no
        categories, a step without a source note) breaks category and the restore is refused as in golden 14. Skipped until IF-301 v6.
        Example: version 3 categories [topic, claim], budget 800; the old one -> ("error", "invalid", "category", {"graph": "old.ctx", "version": 1})."""
        if not context_rules_of_v6():
            raise unittest.SkipTest("needs the context graph header and rules of IF-301 v6 (G-V4.CONTEXT, A-225): the rule set has no `source_note` yet")
        # Given ctx with two categories and budget 800, then a third category and budget 1200 (version 2), and the snapshot s of version 1
        topic = {"id": "topic", "fields": [{"name": "title", "input": "text", "required": True}]}
        claim = {"id": "claim", "fields": [{"name": "text", "input": "text", "required": True}]}
        person = {"id": "person", "fields": [{"name": "name", "input": "text", "required": True}]}
        about = {"name": "about", "from": ["claim"], "to": ["topic"]}
        ctx = {"id": "ctx", "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "", "categories": [topic, claim],
               "relations": [about], "budget": 800,
               "nodes": [{"id": "t1", "data": {"type": "topic", "title": "water", "source": "book p. 3"}},
                         {"id": "c1", "data": {"type": "claim", "text": "boils at 100 C", "source": "book p. 4"}}],
               "edges": [{"id": "e1", "from": "c1", "to": "t1", "data": {"relation": "about", "source": "own note"}}]}
        lib.save_graph(ctx, OWNER)
        lib.snapshot("s", OWNER)
        lib.save_graph(dict(ctx, categories=[topic, claim, person], budget=1200), OWNER)
        # When the owner restores s
        answer = outcome(lambda: lib.restore_snapshot("s", OWNER))
        # Then version 3 has exactly the header of version 1
        self.assertEqual(answer, {"kept_as": "before restore of s"})
        restored = lib.read_graph("ctx", 3)
        self.assertEqual((restored["categories"], restored["relations"], restored["budget"]), ([topic, claim], [about], 800))
        # And a context graph from before IF-301 v6 is refused as in golden 14
        lib.plant_version({"id": "old.ctx", "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "",
                           "nodes": [{"id": "n1", "data": {"type": "note", "text": "ctx"}}], "edges": []})
        lib.put_snapshot({"name": "old", "time": 2.0, "author": OWNER, "items": [{"kind": "graphs", "id": "old.ctx", "version": 1}], "pins": {}, "format": 1})
        self.assertEqual(outcome(lambda: lib.restore_snapshot("old", OWNER)), ("error", "invalid", "category", {"graph": "old.ctx", "version": 1}))


if __name__ == "__main__":
    unittest.main()
