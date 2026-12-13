"""Stores and data of the checks of G-V4.GRAPHSTORE.MIGRATION (test requirements TR-MIGRATION-002, -004, -005, -006, -011; protected once installed).

- review_document(): the old `review` as the extension writes it, built at test time from extensions/review/review_entry.review_workflow(), with the
  counts of TR-MIGRATION-002 asserted (17 steps = 8 process + 9 data, 16 connections), so a changed extension fails the check instead of moving with it.
- write_old(backend, table, id, doc, author, time): one old version written straight through the backend, below the save path, with a chosen
  author and time (the move must carry both into its `migrate` entry; a rule-breaking document such as a `loop` step can only get in this way).
- review_store(backend): `workflows/review` in one version by `library` at STAMPS[0]: the store whose fingerprint is computed by hand (FINGERPRINT,
  CANONICAL; TR-MIGRATION-004). three_versions_store(backend): `review` in three versions (library, owner, owner) (TC-WFM-200; A-247: no context graph,
  an old context graph is never moved and would stop the move, see context_store and TC-WFM-221).
- old_rows(backend), canonical(rows): the rows of TR-MIGRATION-004 read straight from the backend and their canonical JSON (hashlib and json only).
- derived_document(skill, pipeline): a document of the form sync_skills writes (a `skill` key): listed by the move, never moved (REQ-WFM-204).
- stored(backend, graph, author): a graph saved through CORE's save path; simple_graph(graph_id, description): a sound graph data -> step -> data.
- plant_cycle_version(backend, graph_id): a new version of a stored graph whose steps run in a circle, written below the save path (TC-WFM-213).
- assert_throw_away(test, *places): the guard of TR-MIGRATION-011: fails when a folder lies inside the checkout's data/ folder (also the main
  checkout's, from a worktree) or when MIA_DATABASE_URL names a database other than the throw-away one.
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
for _path in (REPO, os.path.join(REPO, "extensions", "review"), os.path.join(REPO, "tests", "helpers")):
    if _path not in sys.path:
        sys.path.append(_path)

from mia_agent import Storage                     # noqa: E402
from graph_model import GraphModel              # noqa: E402
import core_stores                              # noqa: E402

OLD_TABLES = ("workflows", "context_graphs")
STAMPS = ("2026-10-28T09:00:00", "2026-11-02T10:00:00", "2026-11-05T11:00:00")
REVIEW_AUTHORS = ("library", "owner", "owner")

# TR-MIGRATION-004: the old rows of review_store() in canonical JSON (sorted keys, separators "," and ":"), written out so a reader can recompute
# the fingerprint; computed once outside the code under test by a script that uses only hashlib and json (sha256 of the UTF-8 text below).
FINGERPRINT = "71e2bfe309c19f6ccc7c5cd4bd5ecab1dff85eaeb6924f91a10d8320213afa3b"
CANONICAL = ('[["workflows","review",1,{"edges":[{"from":"question","to":"keywords"},{"from":"keywords","to":"keyword_set"},{"from":"keyword_set","to":"search"},{"f'
             'rom":"search","to":"records"},{"from":"records","to":"collect"},{"from":"collect","to":"works"},{"from":"works","to":"abstract_screening"},{"from":"ab'
             'stract_screening","to":"abstract_judgements"},{"from":"abstract_judgements","to":"checkpoint"},{"from":"checkpoint","to":"approved"},{"from":"approved'
             '","to":"full_text_screening"},{"from":"full_text_screening","to":"full_judgements"},{"from":"full_judgements","to":"keyword_extension"},{"from":"keywo'
             'rd_extension","to":"extended_keywords"},{"from":"extended_keywords","to":"summary"},{"from":"summary","to":"report"}],"implemented_by":"review_chat.ru'
             'n_review","nodes":[{"id":"question","kind":"data","note":"the research question, optionally with a cut-off (/review question until DATE)"},{"id":"keyw'
             'ords","kind":"process","note":"skill review_keywords@2: concepts, keywords and the written criteria; the user may replace the keywords (review_chat.ke'
             'ywords_prompt)"},{"id":"keyword_set","kind":"data","note":"the keywords the user agreed to"},{"id":"search","kind":"process","note":"scholar.Scholar.s'
             'earch once per keyword (OpenAlex, Crossref, PubMed, arXiv), cut-off and retraction check"},{"id":"records","kind":"data","note":"the records found, pe'
             'r keyword"},{"id":"collect","kind":"process","note":"review_stages.collect: de-duplicate, keywords per work, drop what is after the cut-off or retract'
             'ed and say why"},{"id":"works","kind":"data","note":"the collected works and the drop list"},{"id":"abstract_screening","kind":"process","note":"skill'
             ' review_abstract@1 per work: relevance grade 0 to 3 and eligibility include/maybe/exclude with a reason code, quote checked by code"},{"id":"abstract_'
             'judgements","kind":"data","note":"two judgements per work"},{"id":"checkpoint","kind":"process","note":"the user decides whether the full texts are re'
             'ad (review_chat.checkpoint_prompt, REQ-WFM-019); also asked when a limit is used up"},{"id":"approved","kind":"data","note":"the works whose full text'
             ' may be read"},{"id":"full_text_screening","kind":"process","note":"fulltext.FullTextSource (open access only, PDF inside the wall), skills review_sec'
             'tion@1 per section and review_full@2 for the decision"},{"id":"full_judgements","kind":"data","note":"section grades, fit with the conclusion, final e'
             'ligibility"},{"id":"keyword_extension","kind":"process","note":"review_stages.propose_terms: terms in at least 3 screened works are proposed; only app'
             'roved terms are searched, in a new round of search to full text screening (REQ-WFM-027)"},{"id":"extended_keywords","kind":"data","note":"the approved'
             ' new keywords"},{"id":"summary","kind":"process","note":"skill review_summary@1: what was found, coverage, gaps; figures and level by code, cited work'
             's checked by code; a person has to check it"},{"id":"report","kind":"data","note":"the report: keywords and queries, flow count, notes per work, dropp'
             'ed works, summary (review_chat.format_report)"}],"title":"Literature review"},"library","2026-10-28T09:00:00"]]')


def review_document():
    """the old `review` as the extension writes it (TR-MIGRATION-002), with the counts asserted"""
    from review_entry import review_workflow
    doc = review_workflow()
    kinds = [n["kind"] for n in doc["nodes"]]
    counts = (len(kinds), kinds.count("process"), kinds.count("data"), len(doc["edges"]))
    if counts != (17, 8, 9, 16):
        raise AssertionError("the review document has %d steps (%d process, %d data) and %d connections, not 17 (8, 9) and 16 (TR-MIGRATION-002)" % counts)
    return doc


def write_old(backend, table, record_id, doc, author, time):
    """the next version of an old row, straight through the backend (no rule of the save path), with this author and time; returns its number"""
    version = len(backend.versions(table, record_id)) + 1
    backend.append(table, record_id, {"id": record_id, "version": version, "author": author, "time": time, "doc": doc})
    return version


def review_versions():
    """three versions of `review`: as the extension writes it, then the note of `search` changed, then the title changed"""
    first = review_document()
    second = json.loads(json.dumps(first))
    next(n for n in second["nodes"] if n["id"] == "search")["note"] = "scholar.Scholar.search once per keyword, also Semantic Scholar"
    third = dict(json.loads(json.dumps(second)), title="Literature review (owner's copy)")
    return [first, second, third]


# an old context graph: its document form cannot meet the rules of the context kind (`category`, `source_note`), so the move refuses it (A-247, D-583)
CTX_DOC = {"nodes": [{"id": "topic", "kind": "data", "note": "what the conversation is about"}], "edges": [], "title": "context of a chat"}


def review_store(backend):
    """`workflows/review` in one version by `library` at STAMPS[0]: the store of FINGERPRINT"""
    write_old(backend, "workflows", "review", review_document(), "library", STAMPS[0])
    return backend


def three_versions_store(backend):
    """`review` in three versions by library, owner, owner (TC-WFM-200); no context graph, which the move refuses (A-247)"""
    for doc, author, time in zip(review_versions(), REVIEW_AUTHORS, STAMPS):
        write_old(backend, "workflows", "review", doc, author, time)
    return backend


def context_store(backend):
    """`review` in one version by library and the old context graph `ctx` in one version by owner: the store the move refuses (TC-WFM-221, A-247)"""
    review_store(backend)
    write_old(backend, "context_graphs", "ctx", CTX_DOC, "owner", STAMPS[1])
    return backend


def old_rows(backend):
    """the sorted [table, id, version, data, author, time] of every entry of the old tables, as the backend holds them (TR-MIGRATION-004)"""
    rows = []
    for table in OLD_TABLES:
        for record_id in backend.ids(table):
            for n, entry in enumerate(backend.versions(table, record_id), start=1):
                rows.append([table, record_id, n, entry["doc"], entry["author"], entry["time"]])
    return sorted(rows, key=lambda row: json.dumps(row, sort_keys=True))


def canonical(rows):
    return json.dumps(rows, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def derived_document(skill, pipeline):
    """a document of the form run_workflow.workflow_of_skill writes: input -> one process step -> its output, with the `skill` key"""
    return {"skill": skill, "pipeline": pipeline, "title": skill,
            "nodes": [{"id": "input", "kind": "data"}, {"id": "answer", "kind": "process", "note": "the pipeline"}, {"id": "answer_out", "kind": "data"}],
            "edges": [{"from": "input", "to": "answer"}, {"from": "answer", "to": "answer_out"}]}



def plain_document(title, note="in"):
    """a small old graph a -> p -> b that converts cleanly (A-244): the title, one note on `a`, `implemented_by` x.run"""
    return {"nodes": [{"id": "a", "kind": "data", "note": note}, {"id": "p", "kind": "process"}, {"id": "b", "kind": "data"}],
            "edges": [{"from": "a", "to": "p"}, {"from": "p", "to": "b"}], "title": title, "implemented_by": "x.run"}

def simple_graph(graph_id, description="", tool="tool.v1"):
    """a sound stored graph: data -> transform -> data"""
    return {"id": graph_id, "context_graph_id": "", "testbench_id": "", "description": description,
            "nodes": [{"id": "var.in", "data": {"type": "data"}}, {"id": "step.do", "data": {"type": "transform", "toolbox_id": tool}},
                      {"id": "var.out", "data": {"type": "data"}}],
            "edges": [{"id": "e1", "from": "var.in", "to": "step.do", "data": {}}, {"id": "e2", "from": "step.do", "to": "var.out", "data": {}}]}


def stored(backend, graph, author="owner"):
    """the graph saved through CORE's save path; returns its version"""
    result = GraphModel(Storage(backend), author=author).save_graph(graph)
    if not result.saved:
        raise AssertionError("the graph %s was not saved: %s" % (graph["id"], result.rules or result.rule))
    return result.version


def content(graph):
    """a stored graph without its ID: what a restore or a move must give back"""
    return {k: v for k, v in graph.items() if k != "id"}


def plant_cycle_version(backend, graph_id, author="planted", time=STAMPS[2]):
    """a new header version of a stored graph naming two new steps d1 -> t1 -> d1, written below the save path: it breaks `cycle` under today's
    rules; returns the new version number"""
    d1, t1 = "%s/d1" % graph_id, "%s/t1" % graph_id
    write_old(backend, "graph_nodes", d1, {"id": d1, "data": {"type": "data"}}, author, time)
    write_old(backend, "graph_nodes", t1, {"id": t1, "data": {"type": "transform", "toolbox_id": "tool.t"}}, author, time)
    for local, a, b in (("e1", d1, t1), ("e2", t1, d1)):
        cid = "%s/%s" % (graph_id, local)
        write_old(backend, "graph_edges", cid, {"id": cid, "from": a, "to": b, "data": {}}, author, time)
    pins = lambda table, ids: [{"id": i, "version": len(backend.versions(table, i))} for i in ids]      # noqa: E731
    header = {"id": graph_id, "data": {"kind": "workflow", "context_graph_id": "", "testbench_id": "", "description": "a circle",
                                       "nodes": pins("graph_nodes", [d1, t1]), "edges": pins("graph_edges", ["%s/e1" % graph_id, "%s/e2" % graph_id])}}
    return write_old(backend, "graphs", graph_id, header, author, time)


def _data_folders():
    """the checkout's data/ folder, and the main checkout's when this is a worktree"""
    folders = {os.path.realpath(os.path.join(REPO, "data"))}
    found = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=REPO, capture_output=True, text=True)
    if found.returncode == 0 and found.stdout.strip():
        common = os.path.realpath(os.path.join(REPO, found.stdout.strip()))
        folders.add(os.path.join(os.path.dirname(common), "data"))
    return folders


def assert_throw_away(test, *places):
    """TR-MIGRATION-011: every folder (or FileBackend) lies outside the checkout's data/ folder, and no database other than the throw-away one is
    named in the environment"""
    for place in places:
        folder = getattr(place, "root", place)
        if folder is None or not isinstance(folder, str):
            continue
        real = os.path.realpath(folder)
        for data in _data_folders():
            test.assertFalse(real == data or real.startswith(data + os.sep), "%s lies inside the checkout's data folder %s (TR-MIGRATION-011)" % (real, data))
    url = os.environ.get("MIA_DATABASE_URL")
    throw_away = core_stores._server.get("url", "")
    test.assertTrue(url is None or (throw_away and url.startswith(throw_away.rsplit("/", 1)[0])),
                    "MIA_DATABASE_URL names a database that is not the throw-away one (TR-MIGRATION-011)")


FIXTURE_COMMIT = "45260553"                # the fixtures converted with the skill's budget (A-242, D-574)


def fixture_at_commit(graph_id):
    """a graph of tests/fixtures/graphs, after the check of TR-MIGRATION-003: the file is tracked and unchanged against FIXTURE_COMMIT"""
    relative = os.path.join("tests", "fixtures", "graphs", graph_id + ".json")
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", relative], cwd=REPO, capture_output=True, text=True)
    same = subprocess.run(["git", "diff", "--quiet", FIXTURE_COMMIT, "--", relative], cwd=REPO, capture_output=True, text=True)
    if tracked.returncode != 0 or same.returncode != 0:
        raise AssertionError("the fixture %s differs from %s or is not tracked (TR-MIGRATION-003)" % (relative, FIXTURE_COMMIT))
    return core_stores.fixture_graph(graph_id)
